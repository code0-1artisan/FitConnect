# Fitbit Integration Setup Guide

## Overview
Fitbit integration allows users to sync their activities, heart rate, sleep, and weight data from their Fitbit account to FitConnect.

## Setup Steps

### 1. Create Fitbit App
1. Go to https://dev.fitbit.com/apps
2. Click "Register a New App"
3. Fill in the application details:
   - **Application Name**: FitConnect
   - **Description**: Fitness and nutrition social platform
   - **Application Website**: Your website URL
   - **OAuth 2.0 Application Type**: Personal
   - **Callback URL**: `http://localhost:8000/api/v1/fitness/fitbit/callback/` (for development)
   - **Default Access Type**: Read Only
   - **OAuth 2.0 Client ID**: Will be generated automatically
   - **Client Secret**: Will be generated automatically

4. After creating the app, you'll get:
   - **Client ID** (OAuth 2.0 Client ID)
   - **Client Secret**

### 2. Environment Variables
Add to your `.env` file:
```
FITBIT_CLIENT_ID=your_client_id_here
FITBIT_CLIENT_SECRET=your_client_secret_here
```

### 3. Restart Django Server
After adding the credentials, restart your Django server:
```bash
python manage.py runserver
```

## API Endpoints

### Connect Fitbit (OAuth Flow)
```
GET /api/v1/fitness/apps/fitbit/connect/
```
Returns the authorization URL. User should be redirected to this URL to authorize.

### OAuth Callback
```
GET /api/v1/fitness/fitbit/callback/?code=AUTHORIZATION_CODE
```
Handles the OAuth callback and stores tokens in the database.

### Sync Fitbit Data
```
POST /api/v1/fitness/apps/fitbit/sync/
```
Syncs activities from Fitbit to your app (last 30 days).

### Disconnect Fitbit
```
POST /api/v1/fitness/apps/fitbit/disconnect/
```
Disconnects Fitbit integration.

## Features

### ✅ Automatic Token Refresh
- Fitbit tokens expire after 8 hours
- The integration automatically refreshes expired access tokens using the refresh token

### ✅ Activity Syncing
- Automatically maps Fitbit activity types to your app's activity types:
  - Run → running
  - Bike → cycling
  - Walk → walking
  - Swim → swimming
  - Workout → workout
  - Yoga → yoga
  - WeightTraining → strength
  - Elliptical → workout
  - Treadmill → running

### ✅ Data Synced
- Activities (last 30 days)
- Duration, distance, calories
- Activity types and names
- Prevents duplicate syncing

### ✅ Scopes Requested
- `activity` - Read activity data
- `heartrate` - Read heart rate data
- `profile` - Read user profile
- `sleep` - Read sleep data
- `weight` - Read weight data

## Usage Flow

1. **User clicks "Connect Fitbit"** in the frontend
2. **Frontend calls** `GET /api/v1/fitness/apps/fitbit/connect/`
3. **Backend returns** authorization URL
4. **User is redirected** to Fitbit authorization page
5. **User authorizes** the app
6. **Fitbit redirects** to callback URL with authorization code
7. **Backend exchanges** code for access token and refresh token
8. **Tokens are stored** in ConnectedApp model
9. **User can now sync** activities using `POST /api/v1/fitness/apps/fitbit/sync/`

## Testing

### Test Connect Endpoint:
```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     http://localhost:8000/api/v1/fitness/apps/fitbit/connect/
```

Should return:
```json
{
  "authorization_url": "https://www.fitbit.com/oauth2/authorize?..."
}
```

### Test Sync Endpoint (after connecting):
```bash
curl -X POST -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     http://localhost:8000/api/v1/fitness/apps/fitbit/sync/
```

## Troubleshooting

### "Fitbit integration is not configured"
- Check `.env` file has `FITBIT_CLIENT_ID` and `FITBIT_CLIENT_SECRET`
- Restart Django server after adding to `.env`

### "invalid_state"
- Session might not be persisting
- Try connecting again
- Check if cookies are enabled

### "no_code"
- User might have denied authorization
- Check Fitbit authorization page

### "token_exchange_failed"
- Check API keys are correct
- Check callback URL matches Fitbit app settings exactly
- Check network connectivity
- Verify Basic Auth is working (Fitbit requires client_id:client_secret as Basic Auth)

### Callback URL Mismatch
- The callback URL in Fitbit app settings must match exactly:
  - Development: `http://localhost:8000/api/v1/fitness/fitbit/callback/`
  - Production: `https://yourdomain.com/api/v1/fitness/fitbit/callback/`
- No trailing slashes differences
- Must match protocol (http vs https)

## Rate Limits
Fitbit API has rate limits:
- 150 requests per hour per user
- The integration respects these limits

## Notes
- Fitbit tokens expire after 8 hours and are automatically refreshed
- Activities are synced from the last 30 days
- Duplicate activities are automatically skipped
- All synced activities are marked with `source='fitbit'`

