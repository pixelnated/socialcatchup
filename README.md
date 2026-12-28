# socialcatchup

Social Catchup is a Python-powered, static-site project that collects the latest social posts for keyword queries and publishes them to GitHub Pages.

The implemented platforms are YouTube, Instagram, and Bluesky.

## Analytics

This site uses **Google Tag Manager** (GTM) for analytics and tracking. The GTM container (`GTM-MR6L7NXT`) is automatically included in all generated pages and provides:

- **Page view tracking**: Monitor which pages users visit
- **Referrer information**: See which sites send traffic to Social Catchup
- **Geographic data**: Analyze visitor locations
- **Device and browser info**: Understand visitor technical profiles

For more details, see [GTM_INTEGRATION.md](./GTM_INTEGRATION.md) and [GTM_SETUP_NOTES.md](./GTM_SETUP_NOTES.md).

Google Analytics 4 data is available at: https://analytics.google.com (requires owner access)

## What It Does (Bluesky)

- Searches public posts for the phrases in `config/searches.json`, newest first, and displays posts with Bluesky embeds where available.
- Deduplicates posts by AT URI and keeps posts from the last 30 days, up to 3,000, in `data/bluesky_latest.json`. The limits and queries are configurable.
- Runs every 3 hours when enabled. A failed search leaves the previous archive unchanged. Search results are not guaranteed to include every matching post; embeds may be unavailable.
- Archives and generated pages are public and committed to Git. Older versions can remain in Git history even after pruning or removal; review Bluesky's terms and deletion obligations.

### Bluesky setup

1. In Bluesky, create an **app password** under Settings > Privacy and security > App passwords. Do not use your main account password.
2. Add GitHub Actions repository secrets `BLUESKY_HANDLE` (your Bluesky handle) and `BLUESKY_APP_PASSWORD`. For local use, put them in the ignored `.env` file.
3. Configure `bluesky.queries` in `config/searches.json`. Each string is a separate search; phrases can be enclosed in escaped double quotes.
4. Set the repository Actions variable `BLUESKY_ENABLED` to `true`. Run the Bluesky workflow manually or wait for its three-hour schedule.

Run locally with `python scripts/update_bluesky.py`. The first run searches within the configured retention window. Later runs overlap the previous fetch by a day, deduplicate against the archive, and search the full window again if queries or retention change. Credentials are not written to the generated files.

## What It Does (Instagram)

- Uses Meta's Instagram Hashtag Search API to find recent public posts for the hashtags in `config/searches.json`.
- Merges results into `data/instagram_latest.json`, deduplicates by post ID, and sorts newest first.
- Keeps posts published within the configured retention window (currently 90 days), up to 3,000 posts; these limits are configurable.
- Generates `docs/instagram.html` with embeds, captions, and links to Instagram.
- Runs every 3 hours when explicitly enabled, and preserves the existing archive if any hashtag fetch fails.

Instagram's recent-media endpoint only returns posts published within the preceding 24 hours, excludes Stories and promoted posts, and may not return every matching post. Long outages can leave gaps. It does not search arbitrary `@mentions` or return post usernames. Embeds can become unavailable if a post is removed or its owner disables embedding.

Archive pruning happens on successful runs. The JSON and generated HTML are committed, so **older copies remain in Git history** even after posts roll off the current site. Confirm that Meta's terms, your approved use case, and your deletion obligations allow this storage and publication before enabling the workflow. Removing a post from the current files does not remove it from Git history.

### Instagram setup

1. Create a Meta app and connect an Instagram Business or Creator account to a Facebook Page. The recent-media endpoint requires Instagram API with Facebook Login, an authorized Facebook user access token, `instagram_basic`, and approved Instagram Public Content Access. Meta requires App Review and business verification; approval for a fan aggregation use case is not guaranteed. See [Meta's hashtag search documentation](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/hashtag-search.md/) and [recent-media requirements](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-hashtag/recent-media.md/).
2. Add repository secrets `INSTAGRAM_ACCESS_TOKEN` and `INSTAGRAM_USER_ID` (the numeric professional account ID). Keep the token valid and renew it as required by Meta. For local runs, put them in the ignored `.env` file instead.
3. Configure hashtags without `#` in `config/searches.json`. Meta limits each professional account to 30 unique hashtags in a rolling seven-day period, including searches by other apps.
4. After confirming the permitted use and storage requirements, set the repository Actions variable `INSTAGRAM_ENABLED` to `true`. The Instagram workflow runs on schedule and supports manual dispatch; without that variable it is skipped.

#### Instagram Token Renewal

Instagram user access tokens expire every ~60 days. When workflows fail with `HTTP 401, Meta error 190`, the token has expired and needs renewal:

1. Go to https://developers.facebook.com/tools/explorer
2. Select your app from the dropdown
3. Generate a new access token (Graph API Explorer generates short-lived tokens by default)
4. Click the **i** (info) icon next to the token to extend it to a **long-lived token** (60 days)
5. Copy the extended token
6. Update the GitHub repository secret `INSTAGRAM_ACCESS_TOKEN` with the new token
7. Manually run the Instagram workflow to verify it works, or wait for the next scheduled run

**Important:** Short-lived tokens expire in ~1 hour, so always extend to long-lived before storing in GitHub Actions.

Run locally with `python scripts/update_instagram.py`. It updates the Instagram archive, Instagram page, and shared landing page. Credentials are never written to those files.

## What It Does (YouTube)

- Uses the YouTube Data API v3 instead of the YouTube web UI search.
- Fetches newest uploads for a configurable keyword query.
- Fetches newest playlists for the same keyword query on a separate page.
- Targets up to 100 results (API page size is 50, so it requests multiple pages).
- Sorts newest to oldest.
- Prefers videos that allow external embedding/syndication.
- Renders a static page with embedded videos and descriptions.
- Renders a second static page for playlist embeds and descriptions.
- Shows the latest successful fetch time.
- Runs on a schedule in GitHub Actions and publishes content in the repo's docs site.

## Current Query

The default query is configured in [config/searches.json](config/searches.json):

"dinosaur jr" OR mascis OR "j mascis" OR "jmascis" OR sebadoh OR "lou Barlow" OR "dinosaurjr"

## Repository Structure

- [scripts/update_youtube.py](scripts/update_youtube.py): Fetches YouTube API results and builds static HTML pages.
- [scripts/update_instagram.py](scripts/update_instagram.py): Fetches Instagram hashtag posts and maintains the archive and page.
- [scripts/update_bluesky.py](scripts/update_bluesky.py): Fetches Bluesky search results and maintains the archive and page.
- [config/searches.json](config/searches.json): Query and max-results configuration.
- [data/youtube_latest.json](data/youtube_latest.json): Most recent normalized fetch output.
- [data/youtube_playlists_latest.json](data/youtube_playlists_latest.json): Most recent playlist fetch output.
- [docs/index.html](docs/index.html): Landing page for platform sections.
- [docs/youtube.html](docs/youtube.html): YouTube results page.
- [docs/playlists.html](docs/playlists.html): YouTube playlist results page.
- [docs/instagram.html](docs/instagram.html): Instagram archive page.
- [docs/bluesky.html](docs/bluesky.html): Bluesky archive page.
- [docs/privacy.html](docs/privacy.html): Site privacy policy; review it whenever data practices change.
- [.github/workflows/update-youtube.yml](.github/workflows/update-youtube.yml): Scheduled workflow (every 3 hours) and manual run support.
- [.github/workflows/update-instagram.yml](.github/workflows/update-instagram.yml): Opt-in Instagram workflow (every 3 hours) and manual run support.
- [.github/workflows/update-bluesky.yml](.github/workflows/update-bluesky.yml): Opt-in Bluesky workflow (every 3 hours) and manual run support.

## Setup

1. Create a YouTube Data API v3 key in Google Cloud.
2. In GitHub repo settings, add this secret:
   - `YOUTUBE_API_KEY`
3. Enable GitHub Pages:
   - Source: `Deploy from a branch`
   - Branch: `main`
   - Folder: `/docs`

After the workflow runs successfully, your site will be available via GitHub Pages with refreshed YouTube results.

## Where To Put Your API Key Safely

Use one of these safe locations:

1. Local development (recommended): create a `.env` file in the repository root.
2. GitHub Actions: set repository secret `YOUTUBE_API_KEY`.

Local `.env` example:

```bash
YOUTUBE_API_KEY="your_real_key_here"
```

This project includes `.env.example` as a template, and `.gitignore` is configured so `.env` and `.env.*` are not committed.

If a real key was ever committed previously, rotate it in Google Cloud and replace it with a new key.

## Local Run

Set your API key and run the Python script.

Option A: use a local `.env` file in the repo root.

Option B: export from the shell.

```bash
export YOUTUBE_API_KEY="your_api_key_here"
python3 scripts/update_youtube.py
```

This updates:

- [data/youtube_latest.json](data/youtube_latest.json)
- [data/youtube_playlists_latest.json](data/youtube_playlists_latest.json)
- [docs/index.html](docs/index.html)
- [docs/youtube.html](docs/youtube.html)
- [docs/playlists.html](docs/playlists.html)

## Playlist Notes

- Playlist search can help surface curated sets that include hard-to-find material.
- YouTube keyword search does not directly discover truly unlisted videos by keyword, but embedded playlists may include items that are only practically discoverable through the playlist itself.

## Scheduling

All three workflows are configured to run every 3 hours and on manual dispatch. Instagram and Bluesky are scheduled 15 and 30 minutes after YouTube; GitHub may delay scheduled runs. Instagram and Bluesky remain conditional on their respective enable variables.

To change frequency, edit the cron expressions in [update-youtube.yml](.github/workflows/update-youtube.yml#L6) and [update-instagram.yml](.github/workflows/update-instagram.yml#L6). More frequent runs use more API quota; each page of YouTube search results counts as a separate search request. With the default 300 videos and 300 playlists, eight daily runs can use about 96 search requests before retries or extra pages, close to the [default 100-search daily limit](https://developers.google.com/youtube/data/determine_quota_cost).

## Extending to Other Platforms

The site is structured for one page/section per platform.

Next platforms you mentioned (future work):

- Flickr
- Reddit
- Facebook public posts
- X
- Threads

A typical extension pattern is:

1. Add platform config.
2. Add a platform fetcher script/module.
3. Normalize output to a common JSON shape.
4. Generate a dedicated docs page and add a card on the index page.
