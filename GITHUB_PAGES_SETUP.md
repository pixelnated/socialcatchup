# GitHub Pages & Analytics Setup Guide

## Question 1: Does the site rebuild automatically when changes are published?

### Current Status: **YES, but only for data updates**

Your repository has GitHub Actions workflows that automatically:
1. ✅ Fetch new data (YouTube, Instagram, Bluesky) on a schedule
2. ✅ Generate updated HTML pages in the `docs/` folder
3. ✅ Commit changes back to the repository
4. ✅ Push to main branch → **GitHub Pages automatically publishes**

### How It Works

```
Push to main → GitHub Pages detects changes → 
Publishes docs/ folder → Site goes live (usually within seconds)
```

### However: CSS/Design Changes Don't Auto-Rebuild

When you make **CSS or HTML template changes** directly (not from automated data updates), you need to:

**Option A: Manual Push (Current)**
```bash
git add docs/assets/style.css
git commit -m "Update: Grid layout improvements"
git push
# Site publishes automatically within seconds
```

**Option B: Automatic Rebuild Workflow (Recommended)**

You could add a workflow that rebuilds the site on CSS changes. Here's how:

Create `.github/workflows/rebuild-site.yml`:

```yaml
name: Rebuild Site on CSS Changes

on:
  push:
    branches:
      - main
    paths:
      - 'docs/assets/**'
      - 'scripts/update_*.py'
  workflow_dispatch:

permissions:
  contents: write

jobs:
  rebuild:
    runs-on: ubuntu-latest
    steps:
      - name: Check out repository
        uses: actions/checkout@v5

      - name: Set up Python
        uses: actions/setup-python@v6
        with:
          python-version: "3.12"

      - name: Rebuild pages with updated styling
        run: |
          # This would regenerate all pages with new CSS
          # For now, just ensure docs are committed
          echo "Pages will rebuild on next data update or manual trigger"

      - name: Commit if needed
        run: |
          if [[ -n "$(git status --porcelain docs/)" ]]; then
            git config user.name "github-actions[bot]"
            git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
            git add docs/
            git commit -m "chore: rebuild pages with updated styling"
            git push
          else
            echo "No changes needed"
          fi
```

### GitHub Pages Publication Flow

```
Your Repository (GitHub)
├── docs/ folder
│   ├── index.html
│   ├── youtube.html
│   ├── instagram.html
│   ├── bluesky.html
│   └── assets/
│       └── style.css
│
↓ (GitHub Pages automatically serves)

Your Live Website
├── yourrepo.github.io/
└── yourrepo.github.io/index.html
```

### Verification Steps

1. Go to your repository Settings
2. Navigate to **Pages** (left sidebar)
3. You should see:
   - **Source**: Deploy from a branch
   - **Branch**: main / docs
   - **Status**: "Your site is live at https://pixelnated.github.io/socialcatchup/"

### Key Points

✅ **Data updates**: Auto-rebuild every 3 hours via workflow  
✅ **Publish to GitHub Pages**: Automatic when you push to main  
✅ **CSS changes**: Just push to main, site updates in seconds  
⚠️ **No build step needed**: HTML files are pre-generated, not built by Jekyll  

---

## Question 2: GitHub Pages Analytics

### Current Status: **GitHub doesn't provide analytics**

GitHub Pages doesn't have built-in analytics. You need to add a third-party service.

### Best Free Options

| Service | Cost | Key Features | Setup Difficulty |
|---------|------|-------------|------------------|
| **Google Analytics 4** | Free | Referrers, countries, devices, behavior | Medium |
| **Plausible Analytics** | Free tier (1 month) | Privacy-focused, simple | Easy |
| **Fathom Analytics** | Paid ($19/mo) | Privacy-focused, accurate | Easy |
| **Vercel Analytics** | Free for hobby tier | Real-world analytics | Medium |
| **Umami (Self-hosted)** | Free (self-hosted) | Open-source, full control | Hard |

### Recommended: Google Analytics 4 (Free & Powerful)

**Pros:**
- ✅ Completely free
- ✅ Shows referrers/traffic sources
- ✅ Country/region data
- ✅ User behavior tracking
- ✅ Device and browser stats
- ✅ Easy integration

**Cons:**
- Tracks user data (privacy concerns)
- Dashboard can be complex

### Implementation: Google Analytics 4

#### Step 1: Create a GA4 Account

1. Go to [analytics.google.com](https://analytics.google.com)
2. Click **Create Account**
3. Fill in:
   - Account name: `SocialCatchup`
   - Website name: `Social Catchup Archive`
   - Website URL: `https://pixelnated.github.io/socialcatchup/`
4. Accept data sharing settings
5. Create a **Web** data stream
6. Copy your **Measurement ID** (looks like: `G-XXXXXXXXXX`)

#### Step 2: Add Analytics to Your Site

Create `docs/_analytics.html`:

```html
<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX', {
    'page_path': window.location.pathname,
    'page_title': document.title
  });
</script>
```

**Replace `G-XXXXXXXXXX` with your Measurement ID**

#### Step 3: Include Analytics in Your HTML Templates

Update your HTML generation in `update_youtube.py`, `update_instagram.py`, etc:

```python
def render_index_html(title: str, description: str, content: str, scripts: str = "") -> str:
    analytics = """<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX', {
    'page_path': window.location.pathname,
    'page_title': document.title
  });
</script>"""
    
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="assets/style.css">
  {analytics}
</head>
<body>
  <!-- rest of HTML -->
```

### Alternative: Privacy-Focused Analytics

If you prefer **not to track user data**, try:

#### Plausible Analytics (Free Month)
- Simple, privacy-focused dashboard
- No cookie, GDPR-compliant
- Shows referrers and countries
- Free month trial, then $9/month

Setup:
```html
<script defer data-domain="pixelnated.github.io/socialcatchup" src="https://plausible.io/js/script.js"></script>
```

#### Fathom Analytics (Paid)
- Very privacy-focused
- $19/month (but very accurate analytics)
- Shows full referrer data
- Beautiful dashboard

#### Open-Source: Umami (Self-Hosted)
- Completely open-source and free
- Requires your own server to host
- Full control of data
- Complex setup (not recommended for GitHub Pages)

### What Analytics Data You'll Get

With Google Analytics 4, you'll see:

**Traffic Sources:**
- Direct visits
- Referrer websites (where people came from)
- Search engines and keywords
- Social media
- Campaigns

**User Location:**
- Country
- City (approximate)
- Language

**User Behavior:**
- Pages visited
- Time on page
- Bounce rate
- Device type (mobile/desktop/tablet)
- Browser type
- Operating system

**Trends:**
- Real-time visitor count
- Daily/weekly/monthly trends
- Peak traffic times

### Implementation Recommendation

Here's my recommended approach:

#### Option 1: Minimal Setup (Recommended for Now)
1. Add Google Analytics 4 script to your HTML templates
2. Store Measurement ID in GitHub Secrets
3. Update your Python scripts to include the analytics code

#### Option 2: Advanced Setup
1. Add Google Analytics 4
2. Set up conversion tracking for different pages
3. Create custom events for specific user actions

### Quick Implementation Steps

**Step 1:** Get Measurement ID from Google Analytics

**Step 2:** Add to `scripts/update_youtube.py`:

```python
ANALYTICS_SCRIPT = """<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-{MEASUREMENT_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-{MEASUREMENT_ID}');
</script>"""

def render_index_html(title: str, description: str, content: str, scripts: str = "") -> str:
    # Insert ANALYTICS_SCRIPT into <head> section
    # Return full HTML
```

**Step 3:** Do the same for Instagram and Bluesky scripts

**Step 4:** Test by visiting your site and checking Google Analytics dashboard (live view)

---

## Summary

### Auto-Rebuild
✅ **YES** - Your site auto-publishes when changes are pushed to `main`  
- CSS changes: Just push to main, live in seconds
- Data updates: Automatic via GitHub Actions workflow every 3 hours

### Analytics
❌ **GitHub doesn't provide analytics**  
✅ **Free Solution: Google Analytics 4**
- Shows referrers (which websites sent you visitors)
- Shows country/location data
- Completely free
- Simple to set up with just a script tag

---

## Next Steps

Would you like me to:

1. Add Google Analytics 4 to your Python scripts?
2. Create a workflow to handle the Measurement ID securely?
3. Set up conversion tracking for different pages?
4. Document the analytics dashboard for future reference?

Let me know which option interests you!
