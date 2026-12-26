import io
import json
import os
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import update_instagram as instagram
import update_youtube as youtube


NOW = datetime(2026, 12, 26, 12, tzinfo=UTC)


def post(post_id, when, tags, caption="caption"):
    return {
        "id": str(post_id),
        "permalink": f"https://www.instagram.com/p/post{post_id}/",
        "timestamp": when.isoformat(),
        "caption": caption,
        "media_type": "IMAGE",
        "hashtags": tags,
    }


class InstagramTests(unittest.TestCase):
    def test_merge_deduplicates_sorts_and_applies_both_limits(self):
        old = post(1, NOW - timedelta(days=31), ["jmascis"])
        boundary = post(2, NOW - timedelta(days=30), ["jmascis"])
        first = post(3, NOW - timedelta(hours=2), ["jmascis"])
        duplicate = post(3, NOW - timedelta(hours=2), ["sebadoh"], "updated")
        newest = post(4, NOW - timedelta(hours=1), ["sebadoh"])
        result = instagram.merge_posts([old, boundary, first], [duplicate, newest], NOW, 30, 3)
        self.assertEqual([item["id"] for item in result], ["4", "3", "2"])
        self.assertEqual(result[1]["hashtags"], ["jmascis", "sebadoh"])
        self.assertEqual(result[1]["caption"], "updated")
        self.assertEqual(len(instagram.merge_posts([], result, NOW, 30, 2)), 2)

    def test_fetch_paginates_and_normalizes(self):
        item = post(123, NOW - timedelta(hours=1), ["ignored"])
        with patch.object(instagram, "graph_request", side_effect=[
            {"data": [{"id": "42"}]},
            {"data": [item], "paging": {"next": "https://graph.facebook.com/next"}},
            {"data": []},
        ]) as request:
            results = instagram.fetch_hashtag("jmascis", "17", "secret")
        self.assertEqual(results[0]["hashtags"], ["jmascis"])
        self.assertEqual(request.call_count, 3)

    def test_archive_caps_at_3000_newest_posts(self):
        posts = [post(number, NOW - timedelta(seconds=number), ["jmascis"]) for number in range(3001)]
        result = instagram.merge_posts([], posts, NOW, 30, 3000)
        self.assertEqual(len(result), 3000)
        self.assertEqual(result[0]["id"], "0")
        self.assertEqual(result[-1]["id"], "2999")

    def test_request_sends_token_in_header_and_strips_paging_token(self):
        response = io.BytesIO(b'{"data":[]}')
        with patch.object(instagram, "urlopen", return_value=response) as urlopen:
            instagram.graph_request("https://graph.facebook.com/next?after=abc&access_token=secret", "secret")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "https://graph.facebook.com/next?after=abc")
        self.assertEqual(request.get_header("Authorization"), "Bearer secret")
        with self.assertRaises(ValueError):
            instagram.graph_request("https://evil.example/next", "secret")

    def test_render_escapes_caption_and_rejects_bad_permalink(self):
        item = post(123, NOW, ["jmascis"], '<script>alert("x")</script>')
        html = instagram.render_instagram_html({"posts": [item]})
        self.assertNotIn("<script>alert", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("https://www.instagram.com/p/post123/embed/", html)
        item["permalink"] = "https://evil.example/p/post123/"
        with self.assertRaises(ValueError):
            instagram.render_instagram_html({"posts": [item]})

    def test_api_errors_show_codes_without_exposing_token(self):
        error = HTTPError(
            "https://graph.facebook.com/?access_token=secret", 400, "Bad Request", {},
            io.BytesIO(b'{"error":{"code":190,"error_subcode":463,"message":"secret"}}'),
        )
        with patch.object(instagram, "urlopen", side_effect=error):
            with self.assertRaises(RuntimeError) as raised:
                instagram.graph_request("https://graph.facebook.com/next", "secret")
        self.assertIn("Meta error 190, subcode 463", str(raised.exception))
        self.assertNotIn("secret", str(raised.exception))

    def test_failed_fetch_does_not_change_archive_or_pages(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in ("scripts", "config", "data", "docs"):
                (root / directory).mkdir()
            (root / "config" / "searches.json").write_text(json.dumps({
                "instagram": {"hashtags": ["jmascis", "sebadoh"], "retention_days": 30, "max_results": 3000}
            }), encoding="utf-8")
            archive = root / "data" / "instagram_latest.json"
            archive.write_text('{"posts": []}', encoding="utf-8")
            page = root / "docs" / "instagram.html"
            page.write_text("unchanged", encoding="utf-8")
            with patch.object(instagram, "__file__", str(root / "scripts" / "update_instagram.py")), \
                 patch.dict(os.environ, {"INSTAGRAM_ACCESS_TOKEN": "secret", "INSTAGRAM_USER_ID": "42"}), \
                 patch.object(instagram, "fetch_hashtag", side_effect=[[], RuntimeError("API failed")]):
                with self.assertRaisesRegex(RuntimeError, "API failed"):
                    instagram.main()
            self.assertEqual(archive.read_text(encoding="utf-8"), '{"posts": []}')
            self.assertEqual(page.read_text(encoding="utf-8"), "unchanged")

    def test_youtube_index_reads_instagram_archive_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "instagram_latest.json"
            archive.write_text(json.dumps({
                "fetched_at_utc": "2026-12-26 12:00 UTC",
                "fetched_at_iso": "2026-12-26T12:00:00Z",
                "posts": [post(1, NOW, ["jmascis"])],
            }), encoding="utf-8")
            html = youtube.render_index_html(None, None, None, None, 0, 0, **youtube.instagram_index_metadata(archive))
            self.assertIn('href="instagram.html"', html)
            self.assertIn('href="privacy.html"', html)
            self.assertIn("2026-12-26T12:00:00Z", html)
            self.assertIn("Results: 1", html)

    def test_successful_run_writes_archive_and_both_pages(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in ("scripts", "config", "data", "docs"):
                (root / directory).mkdir()
            (root / "config" / "searches.json").write_text(json.dumps({
                "instagram": {"hashtags": ["jmascis", "sebadoh"], "retention_days": 30, "max_results": 3000}
            }), encoding="utf-8")
            for name, key in (("youtube_latest.json", "videos"), ("youtube_playlists_latest.json", "playlists")):
                (root / "data" / name).write_text(json.dumps({
                    "fetched_at_utc": "previous", "fetched_at_iso": "2026-12-01T00:00:00Z", key: []
                }), encoding="utf-8")
            recent = datetime.now(UTC) - timedelta(minutes=1)
            with patch.object(instagram, "__file__", str(root / "scripts" / "update_instagram.py")), \
                 patch.dict(os.environ, {"INSTAGRAM_ACCESS_TOKEN": "secret", "INSTAGRAM_USER_ID": "42"}), \
                 patch.object(instagram, "fetch_hashtag", side_effect=[
                     [post(1, recent, ["jmascis"])], [post(1, recent, ["sebadoh"])]
                 ]):
                instagram.main()
            archive = json.loads((root / "data" / "instagram_latest.json").read_text(encoding="utf-8"))
            self.assertEqual(archive["result_count"], 1)
            self.assertEqual(archive["posts"][0]["hashtags"], ["jmascis", "sebadoh"])
            self.assertIn("post1/embed/", (root / "docs" / "instagram.html").read_text(encoding="utf-8"))
            self.assertIn("Results: 1", (root / "docs" / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
