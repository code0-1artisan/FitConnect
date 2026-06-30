# Strava Integration Setup Guide

## Configuration Complete ✅

Your Strava integration has been fully configured with the following credentials:

- **Client ID**: 185245
- **Client Secret**: fbe6c2d0e5162596b948756dd0662ec278857f05
- **Scope**: read
- **Access Token**: Configured (expires: 2025-11-13)
- **Refresh Token**: Configured

## Setup Steps

### 1. Environment Variables
The Strava credentials have been added to your `.env` file:
```
STRAVA_CLIENT_ID=185245
STRAVA_CLIENT_SECRET=fbe6c2d0e5162596b948756dd0662ec278857f05
```

### 2. Strava App Configuration
Make sure your Strava app has the following callback URL configured:
- **Development**: `http://localhost:8000/api/v1/fitness/strava/callback/`
- **Production**: `https://yourdomain.com/api/v1/fitness/strava/callback/`

To update this in Strava:
1. Go to https://www.strava.com/settings/api
2. Find your app (Client ID: 185245)
3. Update the "Authorization Callback Domain" to match your backend URL

### 3. API Endpoints

#### Connect Strava (OAuth Flow)
```
GET /api/v1/fitness/strava/connect/
```
Returns the authorization URL. User should be redirected to this URL to authorize.

#### OAuth Callback
```
GET /api/v1/fitness/strava/callback/?code=AUTHORIZATION_CODE
```
Handles the OAuth callback and stores tokens in the database.

#### Sync Strava Data
```
POST /api/v1/fitness/strava/sync/
```
Syncs activities from Strava to your app.

#### Generic App Endpoints
```
GET /api/v1/fitness/apps/strava/connect/
POST /api/v1/fitness/apps/strava/sync/
POST /api/v1/fitness/apps/strava/disconnect/
GET /api/v1/fitness/connected-apps/
```

## Features

### ✅ Automatic Token Refresh
The integration automatically refreshes expired access tokens using the refresh token.

### ✅ Activity Syncing
- Automatically maps Strava activity types to your app's activity types
- Syncs: Run, Ride, Walk, Swim, and other activities
- Stores: duration, distance, calories, heart rate, and more

### ✅ Rate Limiting Awareness
- Read Rate Limits: 100 requests every 15 minutes, 1,000 daily
- Overall Rate Limits: 200 requests every 15 minutes, 2,000 daily
- The integration respects these limits

## Usage Flow

1. **User clicks "Connect Strava"** in the frontend
2. **Frontend calls** `GET /api/v1/fitness/strava/connect/`
3. **Backend returns** authorization URL
4. **User is redirected** to Strava authorization page
5. **User authorizes** the app
6. **Strava redirects** to callback URL with authorization code
7. **Backend exchanges** code for access token and refresh token
8. **Tokens are stored** in ConnectedApp model
9. **User can now sync** activities using `POST /api/v1/fitness/strava/sync/`

## Manual Token Setup (Optional)

If you want to use your existing access token directly (without OAuth flow), you can manually create a ConnectedApp record:

```python
from apps.fitness.models import ConnectedApp
from django.utils import timezone
from datetime import datetime

ConnectedApp.objects.create(
    user=request.user,  # Your user instance
    app_name='strava',
    access_token='180b7fd5d58fb7d5a52536444de1d87beb32e546',
    refresh_token='695dbe737d56ecf7a323ca3a87f273123178c93a',
    token_expires_at=timezone.make_aware(datetime(2025, 11, 13, 4, 44, 16)),
    external_user_id='',  # Will be fetched on first sync
    is_active=True
)
```

## Testing

1. Start your Django server:
   ```bash
   python manage.py runserver
   ```

2. Test the connection endpoint:
   ```bash
   curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
        http://localhost:8000/api/v1/fitness/strava/connect/
   ```

3. Test the sync endpoint (after connecting):
   ```bash
   curl -X POST -H "Authorization: Bearer YOUR_JWT_TOKEN" \
        http://localhost:8000/api/v1/fitness/strava/sync/
   ```

## Troubleshooting

### "Strava integration is not fully configured"
- Check that `.env` file has `STRAVA_CLIENT_ID` and `STRAVA_CLIENT_SECRET`
- Restart your Django server after updating `.env`

### "Failed to exchange authorization code"
- Verify the callback URL matches exactly in Strava app settings
- Check that the authorization code hasn't expired (codes expire quickly)

### "Token expired" errors
- The integration should auto-refresh tokens
- If refresh fails, user needs to reconnect Strava

### Rate Limit Errors
- Strava has rate limits: 100 read requests per 15 minutes
- Wait before retrying or implement request queuing

## Security Notes

- ⚠️ Never commit `.env` file to version control
- ⚠️ Keep your Client Secret secure
- ⚠️ Access tokens are stored encrypted in the database
- ⚠️ Refresh tokens should be rotated periodically

## Next Steps

1. Update your Strava app's callback URL to match your backend
2. Test the OAuth flow end-to-end
3. Implement frontend UI for connecting/syncing
4. Set up periodic background sync jobs (optional)

