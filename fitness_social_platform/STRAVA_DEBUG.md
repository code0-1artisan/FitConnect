# Strava Integration Debugging Guide

## Common Issues and Solutions

### 1. Check API Keys
Make sure your `.env` file has:
```
STRAVA_CLIENT_ID=your_client_id_here
STRAVA_CLIENT_SECRET=your_client_secret_here
```

### 2. Check Strava App Settings
1. Go to https://www.strava.com/settings/api
2. Find your app
3. Set **Authorization Callback Domain** to: `localhost:8000` (for development)
   - Or your production domain
4. The callback URL must match exactly: `http://localhost:8000/api/v1/fitness/strava/callback/`

### 3. Check Backend Logs
When you click "Connect Strava", check the Django console for:
- `Strava connect request from user: <username>`
- `STRAVA_CLIENT_ID present: True/False`
- `Generated auth URL: ...`

### 4. Check Frontend Console
Open browser DevTools (F12) and check:
- Network tab: Look for `/api/v1/fitness/apps/strava/connect/` request
- Console tab: Look for any errors

### 5. Test Endpoints Manually

#### Test Connect Endpoint:
```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     http://localhost:8000/api/v1/fitness/apps/strava/connect/
```

Should return:
```json
{
  "authorization_url": "https://www.strava.com/oauth/authorize?..."
}
```

#### Test Connected Apps:
```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     http://localhost:8000/api/v1/fitness/connected-apps/
```

### 6. Common Error Messages

**"Strava integration is not configured"**
- Check `.env` file has STRAVA_CLIENT_ID and STRAVA_CLIENT_SECRET
- Restart Django server after adding to `.env`

**"invalid_state"**
- Session might not be persisting
- Try connecting again
- Check if cookies are enabled

**"no_code"**
- User might have denied authorization
- Check Strava authorization page

**"token_exchange_failed"**
- Check API keys are correct
- Check callback URL matches Strava app settings
- Check network connectivity

### 7. Session Issues
If you see "invalid_state" errors, Django sessions might not be configured properly.

Check `settings.py`:
```python
# Make sure sessions are enabled
MIDDLEWARE = [
    ...
    'django.contrib.sessions.middleware.SessionMiddleware',
    ...
]

INSTALLED_APPS = [
    ...
    'django.contrib.sessions',
    ...
]
```

### 8. CORS Issues
If the popup doesn't work, check CORS settings in `settings.py`:
```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # Frontend URL
]
```

### 9. Testing Steps
1. Click "Connect Strava" button
2. Check browser console for errors
3. Check Django console for logs
4. Verify popup opens with Strava authorization page
5. Authorize the app
6. Check if redirected back to frontend
7. Check if "Connected" badge appears

### 10. Manual Token Test
If OAuth flow doesn't work, you can manually test the sync:
1. Create a ConnectedApp record in Django admin or shell
2. Use the sync endpoint to test

