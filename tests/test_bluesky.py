import io
import json
import os
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import update_bluesky as bluesky
import update_youtube as youtube


NOW = datetime(2026, 12, 27, 12, tzinfo=UTC)


def api_post(key, when, text="hello"):
    return {
        "uri": f"at://did:plc:abc/app.bsky.feed.post/{key}",
        "author": {"handle": "artist.bsky.social"},
        "record": {"text": text, "createdAt": when.isoformat()},
    }


class BlueskyTests(unittest.TestCase):
    def test_paginates_and_uses_authenticated_recent_search(self):
        first = api_post("one", NOW)
        second = api_post("two", NOW - timedelta(hours=1))
        with patch.object(bluesky, "api_request", side_effect=[
            {"posts": [first], "cursor": "next"}, {"posts": [second]}
        ]) as request:
            posts = bluesky.fetch_query("mascis", "secret", NOW - timedelta(days=1))
        self.assertEqual(len(posts), 2)
        self.assertEqual(request.call_args_list[0].kwargs["token"], "secret")
        self.assertEqual(request.call_args_list[1].kwargs["params"]["cursor"], "next")
        self.assertEqual(request.call_args_list[1].kwargs["params"]["sort"], "latest")
        with patch.object(bluesky, "api_request", side_effect=[
            {"posts": [], "cursor": "same"}, {"posts": [], "cursor": "same"}
        ]):
            with self.assertRaisesRegex(RuntimeError, "pagination"):
                bluesky.fetch_query("mascis", "secret", NOW)

    def test_prunes_deduplicates_sorts_and_caps(self):
        posts = [bluesky.normalize_post(api_post(str(i), NOW - timedelta(seconds=i))) for i in range(3001)]
        old = bluesky.normalize_post(api_post("old", NOW - timedelta(days=31)))
        boundary = bluesky.normalize_post(api_post("boundary", NOW - timedelta(days=30)))
        duplicate = dict(posts[1], text="updated")
        result = bluesky.merge_posts([old, boundary] + posts, [duplicate], NOW, 30, 3000)
        self.assertEqual(len(result), 3000)
        self.assertEqual(result[0]["uri"], posts[0]["uri"])
        self.assertEqual(result[1]["text"], "updated")
        self.assertEqual(result[-1]["uri"], posts[2999]["uri"])
        self.assertEqual(len(bluesky.merge_posts([boundary, old], [], NOW, 30, 3000)), 1)

    def test_incremental_search_handles_outage_and_changed_queries(self):
        archive = {"queries": ["mascis"], "retention_days": 30,
                   "fetched_at_iso": (NOW - timedelta(days=3)).isoformat()}
        self.assertEqual(bluesky.search_start(archive, ["mascis"], NOW, 30), NOW - timedelta(days=4))
        self.assertEqual(bluesky.search_start(archive, ["new"], NOW, 30), NOW - timedelta(days=30))
        self.assertEqual(bluesky.search_start(archive, ["mascis"], NOW, 60), NOW - timedelta(days=60))
        archive["fetched_at_iso"] = (NOW - timedelta(days=60)).isoformat()
        self.assertEqual(bluesky.search_start(archive, ["mascis"], NOW, 30), NOW - timedelta(days=30))

    def test_safe_render_contains_embeds_and_escaped_text(self):
        post = bluesky.normalize_post(api_post("one", NOW, "<script>alert(1)</script>"))
        html = bluesky.render_bluesky_html({"posts": [post]})
        self.assertIn("https://embed.bsky.app/embed/did:plc:abc/app.bsky.feed.post/one", html)
        self.assertIn("&lt;script&gt;", html)
        post["uri"] = 'at://evil.example/" onload="alert(1)'
        with self.assertRaises(ValueError):
            bluesky.render_bluesky_html({"posts": [post]})

    def test_network_errors_do_not_expose_credentials(self):
        error = HTTPError("https://bsky.social", 401, "bad", {}, io.BytesIO(b"secret"))
        with patch.object(bluesky, "urlopen", side_effect=error):
            with self.assertRaises(RuntimeError) as raised:
                bluesky.login("example", "secret")
        self.assertIn("HTTP 401", str(raised.exception))
        self.assertNotIn("secret", str(raised.exception))

    def test_successful_run_and_failure_preserve_shared_state(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in ("scripts", "config", "data", "docs"):
                (root / directory).mkdir()
            (root / "config" / "searches.json").write_text(json.dumps({
                "bluesky": {"queries": ["mascis", "sebadoh"], "retention_days": 30, "max_results": 3000}
            }), encoding="utf-8")
            for name, key in (("youtube_latest.json", "videos"), ("youtube_playlists_latest.json", "playlists")):
                (root / "data" / name).write_text(json.dumps({
                    "fetched_at_utc": "previous", "fetched_at_iso": "2026-12-01T00:00:00Z", key: []
                }), encoding="utf-8")
            (root / "data" / "instagram_latest.json").write_text(json.dumps({
                "fetched_at_utc": "instagram time", "fetched_at_iso": "2026-12-01T00:00:00Z", "posts": [{}]
            }), encoding="utf-8")
            recent = datetime.now(UTC) - timedelta(minutes=1)
            post = bluesky.normalize_post(api_post("one", recent))
            patches = (
                patch.object(bluesky, "__file__", str(root / "scripts" / "update_bluesky.py")),
                patch.dict(os.environ, {"BLUESKY_HANDLE": "example", "BLUESKY_APP_PASSWORD": "secret"}),
                patch.object(bluesky, "login", return_value="token"),
            )
            with patches[0], patches[1], patches[2]:
                with patch.object(bluesky, "fetch_query", side_effect=[[post], [post]]):
                    bluesky.main()
                archive_path = root / "data" / "bluesky_latest.json"
                archive = json.loads(archive_path.read_text(encoding="utf-8"))
                self.assertEqual(archive["result_count"], 1)
                self.assertIn("app.bsky.feed.post/one", (root / "docs" / "bluesky.html").read_text(encoding="utf-8"))
                index = (root / "docs" / "index.html").read_text(encoding="utf-8")
                self.assertIn("instagram time", index)
                self.assertIn(archive["fetched_at_iso"], index)
                before = archive_path.read_bytes()
                with patch.object(bluesky, "fetch_query", side_effect=[[], RuntimeError("failed")]):
                    with self.assertRaisesRegex(RuntimeError, "failed"):
                        bluesky.main()
                self.assertEqual(archive_path.read_bytes(), before)
                self.assertEqual((root / "docs" / "index.html").read_text(encoding="utf-8"), index)
                metadata = youtube.bluesky_index_metadata(archive_path)
                self.assertEqual(metadata["bluesky_count"], 1)


if __name__ == "__main__":
    unittest.main()
