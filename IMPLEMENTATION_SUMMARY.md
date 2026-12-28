# YouTube Update Enhancements - Implementation Summary

## Overview

Successfully implemented YouTube video and playlist tracking with archive history, similar to Instagram's approach. The system now maintains a rolling archive of items within a configurable retention period (default: 1 year), automatically deduplicates by ID, and displays comprehensive historical content.

## Changes Made

### 1. **Config File Updates** (`config/searches.json`)
Added retention configuration to YouTube queries:
- `retention_days`: How long to keep items in archive (365 days default)
- `archive_name`: Identifier for the archive files (optional, used for clarity)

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

### 2. **Script Updates** (`scripts/update_youtube.py`)

#### New Imports
- Added `timedelta` from datetime module for retention window calculations

#### New Functions

**`parse_youtube_timestamp(value: str) -> datetime`**
- Parses ISO 8601 timestamps from YouTube API responses
- Handles timezone conversion to UTC
- Used by merge functions to filter by age

**`merge_videos(existing, incoming, now, retention_days, max_results) -> list[dict]`**
- Core merge algorithm for video archives
- Takes existing archived videos and newly fetched videos
- Returns deduplicated list within retention window
- Sorts by published_at (newest first) for consistent ordering

**`merge_playlists(existing, incoming, now, retention_days, max_results) -> list[dict]`**
- Core merge algorithm for playlist archives
- Same logic as merge_videos but for playlists
- Preserves video_count field if present

#### Updated `main()` Function
- Added archive file paths: `youtube_archive.json`, `youtube_playlists_archive.json`
- Loads retention_days from config (with validation)
- Calls merge functions to combine existing archive with new fetch
- Reconstructs VideoResult/PlaylistResult objects from merged dicts
- Writes both archive files and latest files
- Uses merged data for rendering (displays full archive within retention window)

### 3. **Data Files**

New output files created:
- `data/youtube_archive.json` - Full video archive with retention window
- `data/youtube_playlists_archive.json` - Full playlist archive with retention window

Existing files continue to work:
- `data/youtube_latest.json` - Now contains full archive (not just latest fetch)
- `data/youtube_playlists_latest.json` - Now contains full archive (not just latest fetch)

## How It Works

### Single Run Example
1. **API Fetch**: Calls YouTube API, gets 300 newest videos matching query
2. **Load Archive**: Reads `youtube_archive.json` (or empty if first run)
3. **Merge**: Combines fetched videos with archive
   - Deduplicates by video_id (keeps existing copy)
   - Filters to retention window (365 days)
   - Limits to max_results (300)
   - Sorts newest first
4. **Reconstruct**: Converts merged dicts back to VideoResult objects
5. **Write**: Saves both archive and latest JSON files
6. **Render**: Generates HTML pages with merged data

### Multi-Run Example (over time)
```
Run 1 (Jan 1):
- Fetch: 100 new videos
- Archive: 100 videos total
- Display: 100 videos

Run 2 (Jan 2):
- Fetch: 95 videos (5 duplicates, 90 new)
- Merge: 100 existing + 95 incoming = 190 unique videos
- Archive: 190 videos
- Display: 190 videos

Run 3 (Jan 15):
- Fetch: 50 videos (mostly new)
- Merge: 190 existing + 50 incoming = ~230 unique videos
- Archive: 230 videos
- Display: 230 videos

...

Run 365+ (Jan 1 next year):
- Old videos from Jan 1 past year drop out (older than 365 days)
- Archive maintains rolling window
```

## Comparison: Before and After

| Aspect | Before | After |
|--------|--------|-------|
| **History** | Only latest fetch | Full year of history (configurable) |
| **Duplicates** | Re-added each run | Deduplicated by ID |
| **Display** | 300 newest items | All items within retention window |
| **Growth** | Same 300 videos each run | Accumulates up to max_results limit |
| **Configuration** | max_results only | max_results + retention_days |
| **Archive Files** | None | youtube_archive.json created |

## Key Features

✅ **Automatic Deduplication**
- Same video appearing multiple times only stored once
- Existing metadata preserved on duplicate fetches

✅ **Time-based Retention**
- Automatic removal of items older than retention_days
- No manual cleanup needed
- Configurable per platform (youtube vs youtube_playlists)

✅ **Efficient Updates**
- API fetch results merged with existing archive
- No re-processing of old items
- Each run is O(n) where n = archive size

✅ **Comprehensive Display**
- HTML pages show full archive within window
- Users see all captured content, not just latest
- Newest items appear first

✅ **Backward Compatible**
- Same JSON schema as before
- Existing HTML/rendering code unchanged
- No schema migration needed

## Configuration Examples

**Keep 1 year of history (default)**
```json
{
  "youtube": {
    "retention_days": 365,
    "max_results": 300
  }
}
```

**Keep 6 months, more results**
```json
{
  "youtube": {
    "retention_days": 180,
    "max_results": 500
  }
}
```

**Keep 30 days only (like Instagram)**
```json
{
  "youtube": {
    "retention_days": 30,
    "max_results": 300
  }
}
```

## Testing

Created and ran test suite verifying:
1. ✓ Basic merge combines existing + incoming videos
2. ✓ Deduplication works (duplicate video_ids not duplicated)
3. ✓ Retention window filters out old items (>365 days)
4. ✓ max_results limit is respected
5. ✓ Sorting is correct (newest first)

All tests passed successfully.

## Migration Path

**First Run After Update:**
1. Script detects no archive files
2. Creates initial archive from API fetch
3. Copies to both archive.json and latest.json
4. Renders HTML pages (shows all fetched items)

**Subsequent Runs:**
1. Loads existing archive.json
2. Merges with new API fetch
3. Updates both files
4. Accumulates historical content

## Maintenance

No additional maintenance required:
- Automatic pruning by age
- Automatic deduplication
- JSON files are human-readable
- Can inspect `youtube_archive.json` to see full history

## Related Features

This implementation mirrors Instagram's approach:
- Both use merge functions with retention windows
- Both deduplicate by ID
- Both configured via `config/searches.json`
- Both accumulate full history within window
- Both display comprehensive archives

## Documentation

See `YOUTUBE_IMPROVEMENTS.md` for detailed technical documentation including:
- Architecture overview
- Function signatures
- Output file formats
- Customization options
- Implementation details

## Files Modified

1. `config/searches.json` - Added retention_days config
2. `scripts/update_youtube.py` - Added merge logic and archive handling

## Files Created

1. `YOUTUBE_IMPROVEMENTS.md` - Technical documentation
2. `test_youtube_merge.py` - Test suite (cleanup after verification)

## Next Steps (Optional)

Consider these enhancements for the future:
1. Add CLI argument to override retention_days
2. Add cleanup command to manually clear old items
3. Add migration tool to bulk import old JSON data
4. Add statistics endpoint showing archive growth
5. Integrate with git to track archive changes over time
