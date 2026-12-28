#!/usr/bin/env python3
"""Diagnostic test for YouTube update script issues."""

import sys
sys.path.insert(0, 'scripts')

print("=" * 60)
print("YouTube Update Script Diagnostic")
print("=" * 60)

# 1. Check imports
print("\n1. Checking imports...")
try:
    from update_youtube import (
        render_index_html,
        render_youtube_html,
        render_playlists_html,
        render_gtm_script,
        VideoResult,
        PlaylistResult,
    )
    print("   [PASS] All imports successful")
except ImportError as e:
    print(f"   [FAIL] Import error: {e}")
    sys.exit(1)

# 2. Check GTM function
print("\n2. Checking GTM script function...")
try:
    gtm = render_gtm_script()
    if "GTM-MR6L7NXT" in gtm and len(gtm) > 100:
        print(f"   [PASS] GTM script works ({len(gtm)} chars)")
    else:
        print(f"   [FAIL] GTM script output invalid")
except Exception as e:
    print(f"   [FAIL] GTM error: {e}")
    sys.exit(1)

# 3. Check render_index_html with GTM
print("\n3. Testing render_index_html with GTM...")
try:
    html = render_index_html(
        videos_fetch_utc="2026-12-28 10:00 UTC",
        videos_fetch_iso="2026-12-28T10:00:00Z",
        videos_count=10,
        playlists_fetch_utc="2026-12-28 10:00 UTC",
        playlists_fetch_iso="2026-12-28T10:00:00Z",
        playlists_count=5,
    )
    if "GTM-MR6L7NXT" in html:
        print(f"   [PASS] Index HTML contains GTM ({len(html)} chars)")
    else:
        print(f"   [FAIL] Index HTML missing GTM!")
        sys.exit(1)
except Exception as e:
    print(f"   [FAIL] Index HTML error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 4. Check render_youtube_html with GTM
print("\n4. Testing render_youtube_html with GTM...")
try:
    html = render_youtube_html(
        query="test query",
        fetched_at_utc="2026-12-28 10:00 UTC",
        fetched_at_iso="2026-12-28T10:00:00Z",
        videos=[],
        playlists=[],
    )
    if "GTM-MR6L7NXT" in html:
        print(f"   [PASS] YouTube HTML contains GTM ({len(html)} chars)")
    else:
        print(f"   [FAIL] YouTube HTML missing GTM!")
        sys.exit(1)
except Exception as e:
    print(f"   [FAIL] YouTube HTML error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 5. Check render_playlists_html with GTM
print("\n5. Testing render_playlists_html with GTM...")
try:
    html = render_playlists_html(
        query="test query",
        fetched_at_utc="2026-12-28 10:00 UTC",
        fetched_at_iso="2026-12-28T10:00:00Z",
        playlists=[],
    )
    if "GTM-MR6L7NXT" in html:
        print(f"   [PASS] Playlists HTML contains GTM ({len(html)} chars)")
    else:
        print(f"   [FAIL] Playlists HTML missing GTM!")
        sys.exit(1)
except Exception as e:
    print(f"   [FAIL] Playlists HTML error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("All GTM-related tests PASSED!")
print("=" * 60)
print("\nConclusion: If YouTube workflow failed, it's NOT due to GTM.")
print("The issue is likely:")
print("  - YouTube API quota/rate limit")
print("  - Missing YOUTUBE_API_KEY secret")
print("  - Network connectivity issue")
print("  - API call failure")
print("\nCheck GitHub Actions logs for the actual error message.")
print("=" * 60)
