#!/usr/bin/env python3
"""Fetch recent Instagram hashtag posts and maintain a bounded static archive."""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import UTC, datetime, timedelta
from html import escape
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from update_youtube import (
    bluesky_index_metadata,
    configure_logging,
    format_timestamp,
    load_env_file,
    read_json,
    render_carousel_script,
    render_gtm_script,
    render_index_html,
    render_pagination_script,
    render_time_localization_script,
    write_json,
)

LOGGER = logging.getLogger("socialcatchup.instagram")
GRAPH_API = "https://graph.facebook.com/v27.0"
POST_PATH = re.compile(r"^/(?:p|reel|tv)/[A-Za-z0-9_-]+/?$")


def graph_request(url: str, token: str) -> dict[str, Any]:
    """Request a Graph API page without exposing the token in errors or URLs."""

    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != "graph.facebook.com":
        raise ValueError("Instagram API returned an unsafe pagination URL")
    query = [(key, value) for key, value in parse_qsl(parts.query) if key != "access_token"]
    safe_url = urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), ""))
    request = Request(safe_url, headers={"Authorization": f"Bearer {token}"})
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except HTTPError as exc:
        detail = ""
        try:
            error = json.load(exc).get("error", {})
            code = error.get("code")
            subcode = error.get("error_subcode")
            if type(code) is int:
                detail = f", Meta error {code}"
            if type(subcode) is int:
                detail += f", subcode {subcode}"
        except (ValueError, AttributeError):
            pass
        finally:
            exc.close()
        raise RuntimeError(f"Instagram API request failed with HTTP {exc.code}{detail}") from None
    except URLError:
        raise RuntimeError("Instagram API network error; check connectivity and retry") from None
    if not isinstance(payload, dict) or "error" in payload:
        raise RuntimeError("Instagram API returned an invalid response or an API error")
    return payload


def fetch_hashtag(hashtag: str, user_id: str, token: str) -> list[dict[str, Any]]:
    search_url = f"{GRAPH_API}/ig_hashtag_search?{urlencode({'user_id': user_id, 'q': hashtag})}"
    search = graph_request(search_url, token)
    data = search.get("data")
    if not isinstance(data, list) or not data or not str(data[0].get("id", "")).isdigit():
        raise RuntimeError(f"Instagram did not return an ID for #{hashtag}")
    hashtag_id = str(data[0]["id"])
    params = {
        "user_id": user_id,
        "fields": "id,caption,media_type,permalink,timestamp,media_count",
        "limit": 50,
    }
    url = f"{GRAPH_API}/{hashtag_id}/recent_media?{urlencode(params)}"
    posts: list[dict[str, Any]] = []
    for _ in range(200):
        response = graph_request(url, token)
        page = response.get("data")
        if not isinstance(page, list):
            raise RuntimeError(f"Instagram returned invalid results for #{hashtag}")
        for item in page:
            if not isinstance(item, dict):
                raise RuntimeError(f"Instagram returned an invalid post for #{hashtag}")
            posts.append(normalize_post(item, hashtag))
        paging = response.get("paging", {})
        if not isinstance(paging, dict):
            raise RuntimeError(f"Instagram returned invalid pagination for #{hashtag}")
        next_url = paging.get("next")
        if not next_url:
            return posts
        if not isinstance(next_url, str):
            raise RuntimeError(f"Instagram returned invalid pagination for #{hashtag}")
        url = next_url
    raise RuntimeError(f"Instagram pagination exceeded 200 pages for #{hashtag}; archive not updated")


def parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Instagram post timestamp must include a timezone")
    return parsed.astimezone(UTC)


def normalize_post(item: dict[str, Any], hashtag: str) -> dict[str, Any]:
    post_id = item.get("id")
    permalink = item.get("permalink")
    timestamp = item.get("timestamp")
    if not isinstance(post_id, str) or not post_id.isdigit():
        raise ValueError("Instagram post is missing a valid ID")
    if not isinstance(permalink, str):
        raise ValueError(f"Instagram post {post_id} is missing a permalink")
    url = urlsplit(permalink)
    if url.scheme != "https" or url.netloc not in {"www.instagram.com", "instagram.com"} or not POST_PATH.fullmatch(url.path):
        raise ValueError(f"Instagram post {post_id} has an invalid permalink")
    if not isinstance(timestamp, str):
        raise ValueError(f"Instagram post {post_id} is missing a timestamp")
    published = parse_timestamp(timestamp).isoformat().replace("+00:00", "Z")
    caption = item.get("caption", "")
    if not isinstance(caption, str):
        raise ValueError(f"Instagram post {post_id} has an invalid caption")
    media_type = item.get("media_type", "")
    media_count = item.get("media_count", 1)
    if not isinstance(media_count, (int, str)):
        media_count = 1
    else:
        media_count = int(media_count) if media_count else 1
    return {
        "id": post_id,
        "permalink": f"https://www.instagram.com{url.path.rstrip('/')}/",
        "timestamp": published,
        "caption": caption,
        "media_type": media_type,
        "media_count": media_count,
        "hashtags": [hashtag],
    }


def merge_posts(
    existing: list[dict[str, Any]],
    incoming: list[dict[str, Any]],
    now: datetime,
    retention_days: int,
    max_results: int,
) -> list[dict[str, Any]]:
    cutoff = now - timedelta(days=retention_days)
    merged: dict[str, dict[str, Any]] = {}
    for post in existing + incoming:
        post_id = post["id"]
        previous = merged.get(post_id)
        if previous:
            post = {**post, "hashtags": sorted(set(previous["hashtags"]) | set(post["hashtags"]))}
        merged[post_id] = post
    retained = [post for post in merged.values() if cutoff <= parse_timestamp(post["timestamp"]) <= now]
    return sorted(retained, key=lambda post: (parse_timestamp(post["timestamp"]), post["id"]), reverse=True)[:max_results]


def render_instagram_html(payload: dict[str, Any]) -> str:
    cards = []
    for post in payload["posts"]:
        # Posts are already validated and normalized from the archive; don't re-normalize
        permalink = escape(post["permalink"])
        timestamp = escape(post["timestamp"])
        caption = escape(post["caption"]).replace("\n", "<br>")
        tags = " ".join(f"#{escape(tag)}" for tag in post["hashtags"])
        media_count = post.get("media_count", 1)
        
        # Build carousel indicator if multi-item post
        carousel_html = ""
        if media_count > 1:
            carousel_html = f'<div class="carousel-indicator"><i class="fas fa-images"></i> 1/{media_count}</div>'
            carousel_html += f'''<div class="carousel-controls">
    <button class="carousel-btn" aria-label="Previous item" disabled><i class="fas fa-chevron-left"></i></button>
    <button class="carousel-btn" aria-label="Next item"><i class="fas fa-chevron-right"></i></button>
  </div>'''
        
        cards.append(f"""<article class="video-card">
  <div class="instagram-embed-container">
    {carousel_html}
    <iframe src="{permalink}embed/" title="Instagram post" loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe>
  </div>
  <div class="video-content">
    <h2><a href="{permalink}" target="_blank" rel="noopener noreferrer"><i class="fas fa-external-link-alt"></i> View on Instagram</a></h2>
    <p class="video-meta"><span class="js-time" data-time-iso="{timestamp}">{escape(format_timestamp(post["timestamp"]))}</span> | {tags}</p>
    <p>{caption}</p>
  </div>
</article>""")
    content = "\n".join(cards) if cards else "<p>No Instagram posts archived yet.</p>"
    fetched = payload.get("fetched_at_iso", "")
    label = payload.get("fetched_at_utc", "No successful run yet")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Instagram | Social Catchup</title>
  {render_gtm_script()}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=Fraunces:opsz,wght@9..144,600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <main class="wrap">
    <p><a href="index.html"><i class="fas fa-arrow-left"></i> Back to all platforms</a></p>
    <header class="hero">
      <p class="eyebrow"><i class="fab fa-instagram"></i> Instagram</p>
      <h1>Latest Posts</h1>
      <p class="lede">Public posts matching the configured hashtags, newest first.</p>
      <p class="meta">Latest successful fetch: <span class="js-time" data-time-iso="{escape(fetched)}">{escape(label)}</span> | Total posts: {len(payload["posts"])}</p>
    </header>
    <section class="video-grid" data-page-size="25">
      {content}
    </section>
  </main>
  {render_time_localization_script()}
  {render_carousel_script()}
  {render_pagination_script()}
</body>
</html>
"""


def main() -> None:
    configure_logging()
    root = Path(__file__).resolve().parents[1]
    load_env_file(root / ".env")
    token = os.getenv("INSTAGRAM_ACCESS_TOKEN", "").strip()
    user_id = os.getenv("INSTAGRAM_USER_ID", "").strip()
    if not token or not user_id.isdigit():
        raise SystemExit("Set INSTAGRAM_ACCESS_TOKEN and a numeric INSTAGRAM_USER_ID.")

    config = read_json(root / "config" / "searches.json")["instagram"]
    hashtags = config["hashtags"]
    days, maximum = config["retention_days"], config["max_results"]
    if not isinstance(hashtags, list) or not 1 <= len(hashtags) <= 30 or any(
        not isinstance(tag, str) or not re.fullmatch(r"[A-Za-z0-9_]+", tag) for tag in hashtags
    ):
        raise ValueError("Configure 1 to 30 Instagram hashtags without # symbols")
    if len({tag.lower() for tag in hashtags}) != len(hashtags):
        raise ValueError("Instagram hashtags must be unique")
    if type(days) is not int or type(maximum) is not int or days < 1 or maximum < 1:
        raise ValueError("Instagram retention_days and max_results must be positive integers")

    archive_path = root / "data" / "instagram_latest.json"
    existing = read_json(archive_path)["posts"] if archive_path.exists() else []
    incoming = []
    for hashtag in hashtags:
        posts = fetch_hashtag(hashtag, user_id, token)
        LOGGER.info("Fetched %s posts for #%s", len(posts), hashtag)
        incoming.extend(posts)

    now = datetime.now(UTC).replace(microsecond=0)
    posts = merge_posts(existing, incoming, now, days, maximum)
    payload = {
        "platform": "instagram",
        "hashtags": hashtags,
        "retention_days": days,
        "max_results": maximum,
        "fetched_at_utc": now.strftime("%Y-%m-%d %H:%M UTC"),
        "fetched_at_iso": now.isoformat().replace("+00:00", "Z"),
        "result_count": len(posts),
        "posts": posts,
    }
    page = render_instagram_html(payload)
    
    # Load YouTube data for index, with safe fallbacks if files are missing
    try:
        videos = read_json(root / "data" / "youtube_latest.json")
    except (FileNotFoundError, json.JSONDecodeError):
        videos = {"fetched_at_utc": None, "fetched_at_iso": None, "videos": []}
    
    try:
        playlists = read_json(root / "data" / "youtube_playlists_latest.json")
    except (FileNotFoundError, json.JSONDecodeError):
        playlists = {"fetched_at_utc": None, "fetched_at_iso": None, "playlists": []}
    
    index = render_index_html(
        videos.get("fetched_at_utc"), videos.get("fetched_at_iso"),
        playlists.get("fetched_at_utc"), playlists.get("fetched_at_iso"),
        len(videos.get("videos", [])), len(playlists.get("playlists", [])),
        payload["fetched_at_utc"], payload["fetched_at_iso"], len(posts),
        **bluesky_index_metadata(root / "data" / "bluesky_latest.json"),
    )
    write_json(archive_path, payload)
    (root / "docs" / "instagram.html").write_text(page, encoding="utf-8")
    (root / "docs" / "index.html").write_text(index, encoding="utf-8")
    LOGGER.info("Archived %s Instagram posts", len(posts))


if __name__ == "__main__":
    main()
