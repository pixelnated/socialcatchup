# Google Analytics 4: Referrer URL Tracking - The Truth

## Short Answer
**YES, GA4 shows referring URLs, BUT with important caveats.**

---

## What GA4 Actually Shows

### In the Traffic Sources Report, you'll see:

**Full Referrer URLs**
```
traffic.example.com/page → Your Site
reddit.com/r/videos → Your Site
social.example.com/post/123 → Your Site
```

**Grouped by Medium**
```
Direct (no referrer)
Organic Search (Google, Bing, etc.)
Referral (other websites)
Social (Facebook, Twitter, Reddit, etc.)
Email
Affiliate
```

**Source Breakdown**
```
google.com (search engine)
reddit.com (referral)
(direct) (direct visits)
facebook.com (social)
t.co (Twitter shortened links)
```

---

## What GA4 Does NOT Show Well

### 1. **Privacy & Anonymization**
- Direct traffic = no referrer visible
- Private browser/incognito = limited referrer info
- Some traffic shows as "(direct)" when it's actually referral

### 2. **Campaign-less Referrals**
- GA4 groups by domain, not full URL
- Shows `example.com` → NOT full path
- Example:
  ```
  SHOWS: reddit.com
  DOESN'T SHOW: reddit.com/r/videos/comments/abc123
  ```

### 3. **Social Media**
- Shows platform (Facebook, Twitter, Reddit)
- Shows shortened links (t.co for Twitter)
- Doesn't always show original post/thread

### 4. **Dark Traffic**
- Some referrals are hidden (privacy features)
- Mobile app links sometimes show as direct
- URL shorteners can obfuscate source

---

## The GA4 Views

### Real-Time Report ✅ BEST FOR THIS
Shows referrers as they happen:
```
User just arrived from: reddit.com/r/videos
User just arrived from: (direct)
User just arrived from: twitter.com
User just arrived from: google.com
```

### Acquisition Report (Life Cycle → Acquisition)
Shows breakdown by:
- **Source/Medium**: google.com / organic
- **Source**: reddit.com
- **Medium**: referral, organic, direct, social
- **Full referrer path**: Usually available

### Detailed View
In GA4, you can drill down:
1. Go to **Reports** → **Acquisition** → **Traffic acquisition**
2. Click on **Referral** medium
3. See list of referring domains
4. Click on a domain to see more details
5. Some full URLs visible, but typically grouped by domain

---

## Detailed Example: What You'd Actually See

### GA4 Dashboard Shows:

**Traffic Sources (Top Level)**
```
Session Source          | Sessions
─────────────────────────┼──────────
google.com              | 342
reddit.com              | 156
(direct)                | 89
facebook.com            | 45
twitter.com             | 23
```

**If You Click "reddit.com":**
```
Page/Content            | Sessions
─────────────────────────┼──────────
/r/videos               | 98
/r/frontpage            | 34
/r/programming          | 15
(not set)               | 9
```

**If You Click Individual Row:**
```
Most specific referrer data:
referrer: reddit.com/r/videos
medium: referral
source: reddit.com
campaign: (not set)
```

---

## Comparison: What You'll See

| Data | GA4 Shows? | Level of Detail |
|------|-----------|-----------------|
| Domain (reddit.com) | ✅ YES | Full domain |
| Subdirectory (/r/videos) | ⚠️ PARTIAL | Sometimes |
| Full URL with query params | ⚠️ PARTIAL | Depends on source |
| Post/Thread ID | ❌ RARELY | Not usually |
| Which exact page linked you | ⚠️ SOMETIMES | If campaign tagged |

---

## Better Alternatives if You Need FULL URLs

### Option 1: **Plausible Analytics** ✅ RECOMMENDED
- Shows full referrer URLs clearly
- Simple, clean dashboard
- Privacy-focused
- Free month trial, then $9/month

Dashboard shows:
```
Referrer
└─ reddit.com/r/videos/comments/abc123/title
└─ twitter.com/user/status/123456789
└─ traffic.example.com/article/5
```

### Option 2: **Fathom Analytics**
- Detailed referrer tracking
- Full URLs visible
- Privacy-focused
- $19/month (but very accurate)

### Option 3: **Umami (Self-Hosted)** 
- Open-source, free if self-hosted
- Full URL referrer tracking
- Requires your own server
- Complex setup

### Option 4: **GoAccess (Log-Based)**
- Analyze web server logs directly
- See EVERY referrer
- Free, open-source
- Requires SSH access to server
- Not ideal for GitHub Pages

---

## Why GA4 Groups/Anonymizes Referrers

**Privacy Regulations:**
- GDPR compliance (EU)
- CCPA compliance (California)
- General privacy best practices
- Avoid tracking personally identifiable information

**GA4 Philosophy:**
- Focuses on aggregate trends
- Not detailed individual tracking
- Groups similar traffic sources

---

## Realistic Scenario: Reddit Traffic

### What GA4 Shows
```
Traffic from: reddit.com
Medium: referral
Sessions: 156
Users: 142
Bounce Rate: 34%

Sub-breakdown (if available):
  /r/videos: 98 sessions
  /r/frontpage: 34 sessions
  /r/programming: 15 sessions
```

### What GA4 Does NOT Show
```
❌ Exact post: /r/videos/comments/xyzabc/my_amazing_video/
❌ Comment thread the link came from
❌ Which user posted the link
❌ Exact URL of your page they clicked
❌ Which Reddit ranking position (top/hot/new)
```

---

## For Your Use Case (SocialCatchup)

**What matters:**
- ✅ Know traffic from Reddit
- ✅ Know traffic from Twitter
- ✅ Know traffic from Instagram
- ✅ Know traffic from Google Search
- ✅ Know traffic from other websites

**GA4 gives you:**
- Domain level: `reddit.com` ✅
- Medium: `referral` ✅
- Approximate subreddit: `/r/videos` (sometimes)
- Full post URL: ❌ Limited

**For your archiving project:**
GA4 is probably fine - you'll see:
```
Visitors came from:
- reddit.com (142 visitors)
- instagram.com (45 visitors)
- twitter.com (23 visitors)
- google.com search (342 visitors)
- Direct (89 visitors)
```

---

## Recommendation

### If You Want Full Referrer URLs: Use **Plausible Analytics**
- Cleaner referrer display
- Shows full URLs by default
- Privacy-focused
- Simple dashboard
- $9/month (or free month trial)

**Plausible Example View:**
```
Referrers
├─ reddit.com/r/videos/comments/abc123/great_video
├─ reddit.com/r/technology/comments/def456/ai_news
├─ twitter.com/user/status/789012345
├─ instagram.com/p/xyzqwerty/
└─ Direct (no referrer)
```

### If GA4 is Good Enough: That's Fine Too
- Completely free
- Domain-level referrer data
- Enough to know where traffic comes from
- More complex dashboard to learn

---

## Setup Comparison

| Feature | Google Analytics 4 | Plausible |
|---------|-------------------|-----------|
| Full URL referrers | ⚠️ Limited | ✅ Yes |
| Domain referrers | ✅ Yes | ✅ Yes |
| Cost | Free | $9/month |
| Privacy-focused | ⚠️ Medium | ✅ High |
| Learning curve | Steep | Easy |
| Real-time view | ✅ Yes | ✅ Yes |
| Country data | ✅ Yes | ✅ Yes |
| Setup time | 5 minutes | 5 minutes |

---

## My Honest Recommendation

For seeing **where your traffic comes from**:

1. **Free & Detailed:** GA4 (domain level is usually enough)
2. **Free & Simple:** Plausible free trial (1 month)
3. **Small investment:** Plausible $9/month (if you want clean full URLs)

For **your specific use case** (SocialCatchup archive):
- Knowing "traffic from reddit.com" is probably enough
- You likely don't need the exact post URL
- **GA4 free tier is probably fine**

For **if people ask "where did you find this?"**:
- GA4: "People are finding us from Reddit"
- Plausible: "People are finding us from reddit.com/r/videos"

---

## Decision Flowchart

```
Do you need FULL referrer URLs?
│
├─ YES → Use Plausible Analytics ($9/month)
│        └─ Full URLs shown clearly
│
└─ NO → Use Google Analytics 4 (FREE)
         └─ Domain-level is usually enough
         └─ Shows reddit.com (not specific post)
         └─ Shows instagram.com (not specific profile)
         └─ Shows google.com search keywords ✅
```

---

## Final Answer to Your Question

**"Does Google Analytics actually show the referring URLs?"**

**Short:** Mostly yes, but grouped/anonymized to domain level

**Long:** GA4 shows:
- ✅ Domain (reddit.com, twitter.com, etc.)
- ✅ Medium (referral, social, search, direct)
- ✅ Approximate path (sometimes /r/videos)
- ⚠️ Full URL (rarely, with caveats)
- ❌ Specific posts/pages linked you (not really)

**If you want FULL referrer URLs consistently → Use Plausible Analytics**
**If domain-level is enough → GA4 is free and works fine**
