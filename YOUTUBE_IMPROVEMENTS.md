# YouTube Tracking Improvements

## Overview

Updated the YouTube sync script to track videos and playlists over time, similar to the Instagram implementation, with configurable retention periods and full history archiving.

## Key Changes

### 1. **New Archive System**
- Added `youtube_archive.json` and `youtube_playlists_archive.json` to maintain full history
- Archives persist all items within the configured retention window
- Similar to Instagram's approach with automatic deduplication by ID
- Display pages (youtube.html, playlists.html) show **all archived items** within the retention window

### 2. **Configurable Retention**
- Added `retention_days` setting to both YouTube configs (defaults to 365 days / 1 year)
- Automatic pruning of items older than the retention window
- Configuration in `config/searches.json`:

```json
{
  "youtube": {
    "query": "...",
    "max_results": 300,
    "retention_days": 365,
    "archive_name": "youtube"
  },
  "youtube_playlists": {
    "query": "...",
    "max_results": 300,
    "retention_days": 365,
    "archive_name": "youtube_playlists"
  }
}
```

### 3. **New Helper Functions**

#### `parse_youtube_timestamp(value: str) -> datetime`
- Parses ISO 8601 timestamps from YouTube API
- Ensures timezone-aware datetime objects
- Used by merge functions to filter by retention window

#### `merge_videos(existing, incoming, now, retention_days, max_results) -> list[dict]`
- Merges existing video archive with newly fetched videos
- Deduplicates by video ID
- Filters by retention window (removes items older than retention_days)
- Returns sorted list (newest first), limited to max_results
- Preserves existing metadata if video already in archive

#### `merge_playlists(existing, incoming, now, retention_days, max_results) -> list[dict]`
- Merges existing playlist archive with newly fetched playlists
- Deduplicates by playlist ID
- Filters by retention window
- Returns sorted list (newest first), limited to max_results
- Preserves existing metadata if playlist already in archive

### 4. **Output Files**
Now creates:
- **Archive files** (`*_archive.json`): Full history within retention window + metadata about total archived count
- **Latest files** (`*_latest.json`): Same content as archive, maintains backward compatibility with HTML rendering

Example archive structure:
```json
{
  "platform": "youtube",
  "query": "...",
  "retention_days": 365,
  "max_results": 300,
  "fetched_at_utc": "2026-12-28 10:15 UTC",
  "fetched_at_iso": "2026-12-28T10:15:00Z",
  "total_archived": 285,
  "videos": [
    {
      "video_id": "...",
      "title": "...",
      "description": "...",
      "published_at": "...",
      "channel_title": "...",
      "channel_id": "...",
      "thumbnail_url": "..."
    }
  ]
}
```

### 5. **Display Behavior Change**
**Important**: The HTML pages now display **all items within the retention window**, not just newly fetched items. This means:
- Running the script multiple times accumulates results
- Items are automatically deduped by ID
- Older items fall off after retention_days expires
- The displayed pages show comprehensive archive within the retention period

For example, if retention_days = 365:
- Run 1 (Jan 1): Fetches 100 videos → archive has 100
- Run 2 (Jan 2): Fetches 95 videos (5 duplicates, 95 new) → archive has 190 (deduplicated)
- Run 365+ (later): Old items from Jan 1 drop out when their age exceeds 365 days

## Benefits

1. **History Preservation**: Keep track of all videos/playlists for the past year (or any configured period)
2. **Efficient Updates**: Merge avoids reprocessing or refetching items already seen
3. **Automatic Deduplication**: Same video/playlist appearing in multiple API responses only stored once
4. **Flexible Retention**: Easy to adjust how long to keep history via config
5. **Consistency**: Mirrors Instagram implementation for unified approach across platforms
6. **Comprehensive Display**: Users see the full archive within retention window, not just latest fetch

## Backward Compatibility

- JSON file structure compatible with existing HTML rendering
- `youtube_latest.json` and `youtube_playlists_latest.json` have same schema
- Existing pages/scripts continue to work without modifications
- Display behavior changes (shows full archive instead of just latest fetch)

## Migration Notes

**First Run:**
1. Creates archive files from API fetch
2. Subsequent runs merge new API results with existing archives
3. Items older than retention window are automatically filtered out

**Data Growth:**
- With `max_results: 300` and `retention_days: 365`, archives can grow to several hundred KB
- Deduplication keeps size manageable (same video won't appear twice)
- Archives are human-readable JSON for inspection/debugging

## Customization

To adjust retention period or max results:

```json
{
  "youtube": {
    "query": "...",
    "max_results": 500,          // Increase from 300
    "retention_days": 180,       // Keep 6 months instead of 1 year
    "archive_name": "youtube"
  }
}
```

**Recommendations:**
- `retention_days`: 365 (1 year) for active channels, 90-180 for fast-moving playlists
- `max_results`: 300-500 for good coverage without excessive growth
- Run frequency: Once per day via GitHub Actions cron job

## Implementation Details

The merge algorithm:
1. Load existing archive JSON (if exists)
2. Create a dict keyed by video/playlist ID
3. Add all existing items from archive
4. Add new items from API fetch (only if not already in dict)
5. Filter dict values by retention window (now - retention_days <= published_at <= now)
6. Sort by published_at descending, then by ID for determinism
7. Slice to max_results limit
8. Convert back to VideoResult/PlaylistResult objects for rendering

This ensures:
- **No duplicates**: Only one copy of each video/playlist ID
- **Time-based retention**: Automatic removal of old items
- **Deterministic output**: Same results on reruns (sorted by time + ID)
- **Efficiency**: Reuses existing data instead of re-fetching

## Related Implementation

This implementation follows the same pattern as:
- `update_instagram.py`: Uses `merge_posts()` with retention window and deduplication
- Configured hashtags and retention days in `config/searches.json`
- Archives full history within retention period

