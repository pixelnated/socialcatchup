#!/usr/bin/env python3
"""Fetch recent Bluesky search results and maintain a bounded static archive."""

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
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from update_youtube import (
    configure_logging,
    format_timestamp,
    instagram_index_metadata,
    load_env_file,
    read_json,
    render_gtm_script,
    render_index_html,
    render_pagination_script,
    render_time_localization_script,
    write_json,
)

LOGGER = logging.getLogger("socialcatchup.bluesky")
SERVICE = "https://bsky.social/xrpc"
POST_URI = re.compile(r"^at://(did:(?:plc|web):[A-Za-z0-9._:%-]+)/app\.bsky\.feed\.post/([A-Za-z0-9._~:-]+)$")


def api_request(endpoint: str, *, params: dict[str, Any] | None = None,
                token: str = "", body: dict[str, str] | None = None) -> dict[str, Any]:
    url = f"{SERVICE}/{endpoint}"
    if params:
        url += "?" + urlencode(params)
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    try:
        with urlopen(Request(url, data=data, headers=headers), timeout=30) as response:
            payload = json.load(response)
    except HTTPError as exc:
        status = exc.code
        exc.close()
        raise RuntimeError(f"Bluesky {endpoint} request failed with HTTP {status}") from None
    except URLError:
        raise RuntimeError(f"Bluesky {endpoint} network error; check connectivity and retry") from None
    if not isinstance(payload, dict) or "error" in payload:
        raise RuntimeError(f"Bluesky {endpoint} returned an invalid response or API error")
    return payload


def login(handle: str, password: str) -> str:
    response = api_request("com.atproto.server.createSession", body={"identifier": handle, "password": password})
    token = response.get("accessJwt")
    if not isinstance(token, str) or not token:
        raise RuntimeError("Bluesky login did not return an access token")
    return token


def parse_timestamp(value: str) -> datetime:
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("Bluesky post timestamp must include a timezone")
    return timestamp.astimezone(UTC)


def normalize_post(item: dict[str, Any]) -> dict[str, str]:
    uri = item.get("uri")
    author = item.get("author")
    record = item.get("record")
    if not isinstance(uri, str) or not POST_URI.fullmatch(uri):
        raise ValueError("Bluesky post has an invalid URI")
    if not isinstance(author, dict) or not isinstance(record, dict):
        raise ValueError("Bluesky post has invalid author or content")
    handle, text, timestamp = author.get("handle"), record.get("text"), record.get("createdAt")
    if not isinstance(handle, str) or not handle or not isinstance(text, str) or not isinstance(timestamp, str):
        raise ValueError("Bluesky post is missing its handle, text, or timestamp")
    return {
        "uri": uri,
        "handle": handle,
        "text": text,
        "timestamp": parse_timestamp(timestamp).isoformat().replace("+00:00", "Z"),
    }


def fetch_query(query: str, token: str, since: datetime) -> list[dict[str, str]]:
    params: dict[str, Any] = {
        "q": query,
        "sort": "latest",
        "limit": 100,
        "since": since.isoformat().replace("+00:00", "Z"),
    }
    posts = []
    seen_cursors: set[str] = set()
    for _ in range(200):
        response = api_request("app.bsky.feed.searchPosts", params=params, token=token)
        page = response.get("posts")
        if not isinstance(page, list) or any(not isinstance(item, dict) for item in page):
            raise RuntimeError(f"Bluesky returned invalid results for {query!r}")
        posts.extend(normalize_post(item) for item in page)
        cursor = response.get("cursor")
        if cursor is None:
            return posts
        if not isinstance(cursor, str) or not cursor or cursor in seen_cursors:
            raise RuntimeError(f"Bluesky returned invalid pagination for {query!r}")
        seen_cursors.add(cursor)
        params["cursor"] = cursor
    raise RuntimeError(f"Bluesky pagination exceeded 200 pages for {query!r}; archive not updated")


def merge_posts(existing: list[dict[str, str]], incoming: list[dict[str, str]],
                now: datetime, days: int, maximum: int) -> list[dict[str, str]]:
    merged = {post["uri"]: post for post in existing + incoming}
    cutoff = now - timedelta(days=days)
    posts = [post for post in merged.values() if cutoff <= parse_timestamp(post["timestamp"]) <= now]
    return sorted(posts, key=lambda post: (parse_timestamp(post["timestamp"]), post["uri"]), reverse=True)[:maximum]


def search_start(archive: dict[str, Any] | None, queries: list[str], now: datetime, days: int) -> datetime:
    cutoff = now - timedelta(days=days)
    if archive is None or archive["queries"] != queries or archive["retention_days"] != days:
        return cutoff
    last_fetch = parse_timestamp(archive["fetched_at_iso"])
    if last_fetch > now:
        raise ValueError("Bluesky archive's latest fetch time is in the future")
    return max(cutoff, last_fetch - timedelta(days=1))


def render_bluesky_html(payload: dict[str, Any]) -> str:
    cards = []
    for post in payload["posts"]:
        match = POST_URI.fullmatch(post["uri"])
        if not match:
            raise ValueError("Bluesky archive contains an invalid post URI")
        did, rkey = match.groups()
        did_path = quote(did, safe=":")
        rkey_path = quote(rkey, safe="")
        permalink = f"https://bsky.app/profile/{did_path}/post/{rkey_path}"
        embed = f"https://embed.bsky.app/embed/{did_path}/app.bsky.feed.post/{rkey_path}"
        timestamp = escape(post["timestamp"])
        cards.append(f"""<article class="video-card">
  <div class="embed-wrap bluesky-embed">
    <iframe src="{escape(embed)}" title="Bluesky post" loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe>
  </div>
  <div class="video-content">
    <h2><a href="{escape(permalink)}" target="_blank" rel="noopener noreferrer"><i class="fas fa-external-link-alt"></i> @{escape(post["handle"])}</a></h2>
    <p class="video-meta"><span class="js-time" data-time-iso="{timestamp}">{escape(format_timestamp(post["timestamp"]))}</span></p>
    <p>{escape(post["text"]).replace(chr(10), "<br>")}</p>
  </div>
</article>""")
    content = "\n".join(cards) if cards else "<p>No Bluesky posts archived yet.</p>"
    fetched = escape(payload.get("fetched_at_iso", ""))
    label = escape(payload.get("fetched_at_utc", "No successful run yet"))
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Bluesky | Social Catchup</title>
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
      <p class="eyebrow"><i class="fas fa-cloud"></i> Bluesky</p>
      <h1>Latest Posts</h1>
      <p class="lede">Public posts matching the configured searches, newest first.</p>
      <p class="meta">Latest successful fetch: <span class="js-time" data-time-iso="{fetched}">{label}</span> | Total posts: {len(payload["posts"])}</p>
    </header>
    <section class="video-grid" data-page-size="25">
      {content}
    </section>
  </main>
  {render_time_localization_script()}
  {render_pagination_script()}
</body>
</html>
"""


def main() -> None:
    configure_logging()
    root = Path(__file__).resolve().parents[1]
    load_env_file(root / ".env")
    handle = os.getenv("BLUESKY_HANDLE", "").strip()
    password = os.getenv("BLUESKY_APP_PASSWORD", "").strip()
    if not handle or not password:
        raise SystemExit("Set BLUESKY_HANDLE and BLUESKY_APP_PASSWORD.")

    config = read_json(root / "config" / "searches.json")["bluesky"]
    queries, days, maximum = config["queries"], config["retention_days"], config["max_results"]
    if not isinstance(queries, list) or not queries or any(not isinstance(q, str) or not q.strip() for q in queries):
        raise ValueError("Configure at least one non-empty Bluesky query")
    if type(days) is not int or type(maximum) is not int or days < 1 or maximum < 1:
        raise ValueError("Bluesky retention_days and max_results must be positive integers")

    archive_path = root / "data" / "bluesky_latest.json"
    archive = read_json(archive_path) if archive_path.exists() else None
    existing = archive["posts"] if archive is not None else []
    now = datetime.now(UTC).replace(microsecond=0)
    since = search_start(archive, queries, now, days)
    token = login(handle, password)
    incoming = []
    for query in queries:
        posts = fetch_query(query, token, since)
        LOGGER.info("Fetched %s posts for %r", len(posts), query)
        incoming.extend(posts)
    posts = merge_posts(existing, incoming, now, days, maximum)
    payload = {
        "platform": "bluesky", "queries": queries, "retention_days": days,
        "max_results": maximum, "fetched_at_utc": now.strftime("%Y-%m-%d %H:%M UTC"),
        "fetched_at_iso": now.isoformat().replace("+00:00", "Z"),
        "result_count": len(posts), "posts": posts,
    }
    page = render_bluesky_html(payload)
    videos = read_json(root / "data" / "youtube_latest.json")
    playlists = read_json(root / "data" / "youtube_playlists_latest.json")
    index = render_index_html(
        videos.get("fetched_at_utc"), videos.get("fetched_at_iso"),
        playlists.get("fetched_at_utc"), playlists.get("fetched_at_iso"),
        len(videos["videos"]), len(playlists["playlists"]),
        **instagram_index_metadata(root / "data" / "instagram_latest.json"),
        bluesky_fetch_utc=payload["fetched_at_utc"],
        bluesky_fetch_iso=payload["fetched_at_iso"],
        bluesky_count=len(posts),
    )
    write_json(archive_path, payload)
    (root / "docs" / "bluesky.html").write_text(page, encoding="utf-8")
    (root / "docs" / "index.html").write_text(index, encoding="utf-8")
    LOGGER.info("Archived %s Bluesky posts", len(posts))


if __name__ == "__main__":
    main()
