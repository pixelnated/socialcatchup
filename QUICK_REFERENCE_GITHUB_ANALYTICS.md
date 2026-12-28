# Quick Reference: GitHub Pages & Analytics

## Auto-Publishing ✅

### Your Site Updates Automatically When You:

1. **Push CSS/Design Changes**
   ```bash
   git add docs/assets/style.css
   git commit -m "Update styling"
   git push
   # → Site live in 1-5 seconds
   ```

2. **Data Updates via Workflow**
   - Runs every 3 hours automatically
   - Fetches YouTube, Instagram, Bluesky data
   - Commits changes automatically
   - Site updates automatically
   - No manual action needed

### Publication Timeline
- **Local Change** → Push → **GitHub detects** → **Pages publishes** → **Live** (1-5 seconds)

---

## Analytics Setup Checklist

### Step 1: Google Analytics Account (5 min)
- [ ] Go to [analytics.google.com](https://analytics.google.com)
- [ ] Create account: "SocialCatchup"
- [ ] Website: "Social Catchup Archive"
- [ ] URL: `https://pixelnated.github.io/socialcatchup/`
- [ ] Copy Measurement ID (e.g., `G-XXXXXXXXXX`)

### Step 2: Store Measurement ID Securely
Option A: Add to environment variable
```bash
export GA_MEASUREMENT_ID="G-XXXXXXXXXX"
```

Option B: Store in `config/analytics.json`
```json
{
  "google_analytics": {
    "measurement_id": "G-XXXXXXXXXX",
    "enabled": true
  }
}
```

### Step 3: Update Python Scripts
Add analytics to `scripts/update_youtube.py`:

```python
def render_analytics_script(measurement_id: str) -> str:
    return f"""<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id={measurement_id}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{measurement_id}');
</script>"""

def render_index_html(title: str, description: str, content: str, analytics: str = "") -> str:
    return f"""<!DOCTYPE html>
<html>
<head>
  <title>{escape(title)}</title>
  {analytics}
</head>
<body>
  <!-- content -->
</body>
</html>"""
```

### Step 4: Include in HTML Generation
```python
# In update_youtube.py main function
analytics_script = render_analytics_script(MEASUREMENT_ID)
html_output = render_index_html(title, description, content, analytics_script)
```

### Step 5: Verify It Works
- [ ] Push changes to main
- [ ] Site publishes
- [ ] Visit your site
- [ ] Go to Google Analytics dashboard
- [ ] Check "Real-time" report
- [ ] You should see your visit counted

---

## What Analytics Data You'll See

### Traffic Sources
- Which websites linked to you (referrers)
- Search engines and keywords people used
- Direct visits (typed URL)
- Social media traffic

### User Location
- Country
- City (approximate)
- Language

### Device Information
- Mobile / Tablet / Desktop
- Browser type
- Operating system
- Screen resolution

### User Behavior
- Pages visited in order
- Time spent on each page
- Bounce rate
- Entry and exit pages

---

## Configuration Examples

### Add to GitHub Secrets (Secure)
1. Go to repository Settings → Secrets and variables → Actions
2. Add new secret: `GA_MEASUREMENT_ID`
3. Value: `G-XXXXXXXXXX`
4. Use in workflow:

```yaml
env:
  GA_MEASUREMENT_ID: ${{ secrets.GA_MEASUREMENT_ID }}
```

### Add to config/searches.json (Shared)
```json
{
  "analytics": {
    "enabled": true,
    "measurement_id": "G-XXXXXXXXXX",
    "tracking_pages": ["youtube.html", "instagram.html", "bluesky.html"]
  }
}
```

---

## Troubleshooting

### Site Not Updating
- [ ] Check GitHub Actions workflow status
- [ ] Verify files are in `docs/` folder
- [ ] Check GitHub Pages settings (should be "docs" folder)
- [ ] Clear browser cache (Ctrl+Shift+Delete)

### Analytics Not Tracking
- [ ] Verify Measurement ID in script
- [ ] Check browser console for errors
- [ ] Allow ~24 hours for first data to appear
- [ ] Verify GA4 property is in "Data collection" state
- [ ] Check if ad blocker is blocking analytics

### Data Updates Not Happening
- [ ] Check workflow logs in Actions tab
- [ ] Verify API keys in secrets
- [ ] Check workflow schedule (cron job)
- [ ] Look for error messages in logs

---

## Privacy Considerations

### Google Analytics 4
- ✓ Free
- ✓ Powerful
- ✗ Collects user data
- ✗ Sends data to Google
- ⚠️ May require privacy policy update

### Privacy-Focused Alternatives
1. **Plausible Analytics** - $9/month, GDPR-compliant
2. **Fathom Analytics** - $19/month, very accurate
3. **Umami (self-hosted)** - Free, requires server

---

## Automation Workflows

### Current Workflows
- `update-youtube.yml` - Every 3 hours
- `update-instagram.yml` - Every 3 hours  
- `update-bluesky.yml` - Every 3 hours

### Potential New Workflows
1. **Rebuild on CSS changes** - Auto-rebuild when CSS updated
2. **Weekly digest** - Create summary reports
3. **Scheduled analytics** - Export weekly reports
4. **Health check** - Verify site is live

---

## GitHub Pages Settings

### Verify Your Setup
1. Go to Repository Settings
2. Navigate to **Pages** (left sidebar)
3. You should see:
   - **Source**: Deploy from a branch
   - **Branch**: main
   - **Folder**: /docs
   - **Status**: "Your site is live at https://pixelnated.github.io/socialcatchup/"

### Custom Domain (Optional)
If you want a custom domain:
1. Add domain in Pages settings
2. Update DNS records
3. Add CNAME file to docs/ folder

---

## Common Commands

```bash
# Check if changes are staged
git status

# View workflow logs
gh workflow view update-youtube

# Run workflow manually
gh workflow run update-youtube.yml

# View site status
# Visit https://pixelnated.github.io/socialcatchup/

# View analytics
# Visit https://analytics.google.com
```

---

## Key Takeaways

✅ **Site auto-publishes** when you push to main (1-5 seconds)  
✅ **Data auto-updates** every 3 hours via workflow  
✅ **Analytics** requires Google Analytics 4 (free, 5-min setup)  
✅ **Referrer tracking** only works with analytics added  
✅ **Country data** only available via analytics  
✅ **No action needed** after initial setup (fully automated)
