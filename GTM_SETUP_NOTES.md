# Google Tag Manager Setup Notes

## GTM Container Configuration

**Container ID**: `GTM-MR6L7NXT`

This is a Google Tag Manager container that tracks analytics for the Social Catchup website.

## What's Tracked Automatically

Google Analytics 4 (GA4) tracks the following by default when GTM is integrated:

### Page Views
- Automatic tracking of all pages visited
- Referrer information (which site/URL sent the user)
- Geographic location (country, city, region)

### User Information
- Device type (mobile, desktop, tablet)
- Browser type and version
- Operating system
- Language preferences

### Session Data
- Session duration
- Pages per session
- User IDs (if authentication is added)

## Accessing Analytics Data

1. **Google Analytics 4 Dashboard**
   - Log in at: https://analytics.google.com
   - Property: Social Catchup
   - View real-time data, user demographics, referrer sources

2. **Data to Review**
   - **Referrers**: See which URLs drive traffic to the site
   - **Geography**: Analyze visitor locations
   - **Devices**: Track mobile vs desktop usage
   - **User Flow**: See which pages users visit in sequence

## Common Customizations

### Add Event Tracking
To track specific user interactions (e.g., clicking a video, navigating carousel):

```javascript
// In an event handler:
gtag('event', 'video_play', {
  'video_title': 'Sample Video Title',
  'video_id': '12345'
});
```

### Track Outbound Link Clicks
```javascript
gtag('event', 'click', {
  'event_category': 'engagement',
  'event_label': 'external_link',
  'value': 'https://example.com'
});
```

### Track Form Submissions
```javascript
gtag('event', 'form_submit', {
  'form_name': 'newsletter_signup',
  'form_destination': 'email@example.com'
});
```

## Documentation

- **Google Tag Manager Docs**: https://support.google.com/tagmanager
- **Google Analytics 4 Setup**: https://support.google.com/analytics/answer/10089681
- **GTM Implementation Guide**: https://support.google.com/tagmanager/answer/6107124

## Common Issues

### GTM Script Not Loading
- Check that `GTM-MR6L7NXT` is correctly configured in the scripts
- Verify the HTML is published to GitHub Pages
- Check browser DevTools → Network for requests to googletagmanager.com

### No Data in Google Analytics
- Wait 24-48 hours for initial data processing
- Verify GA4 property is correctly connected to the GTM container
- Check that the GTM container is published (not in draft mode)

### Missing Referrer Information
- Referrer information depends on proper headers from the referring site
- Some privacy browsers or security settings may suppress referrer data
- Check GA4 "Referrers" report under "Acquisition"

## Modifying GTM Configuration

To change the GTM ID:
1. Update the constant in `update_youtube.py`: `GTM_ID = "GTM-XXXXXXXXX"`
2. The change will apply to all newly generated pages
3. Existing published pages will need to be regenerated

## Best Practices

1. **Don't Hardcode Sensitive Data**: Never put API keys or personal information in GTM scripts
2. **Test Before Publishing**: Verify GTM loads correctly in development
3. **Monitor Data Quality**: Regularly review analytics to ensure data makes sense
4. **Document Custom Events**: Keep a record of any custom event tracking added
5. **Privacy Compliance**: Ensure analytics comply with privacy policies and GDPR/CCPA if applicable

## Next Steps

- Review Google Analytics 4 data after the first week
- Configure custom events for specific user interactions (video plays, navigation, etc.)
- Set up alerts for unusual traffic patterns
- Create custom reports for stakeholder reviews
