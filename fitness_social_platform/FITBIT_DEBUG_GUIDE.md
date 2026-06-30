# Fitbit Connection Debugging Guide

## Current Status
- **Error**: 500 Internal Server Error when connecting Fitbit
- **Endpoint**: `GET /api/v1/fitness/apps/fitbit/connect/`
- **Debugging**: Comprehensive logging added

## Debug Output Locations

### 1. Django Server Console
When you click "Connect Fitbit", you should see detailed output like:
```
====================================================================================================
APP_CONNECT CALLED - app_name: fitbit
Request user: your_username
====================================================================================================

→ Calling fitbit_connect...

====================================================================================================
FITBIT CONNECT - FUNCTION CALLED
====================================================================================================
[1] Checking user...
[1] ✓ User: your_username (ID: 1)
[2] Getting Fitbit credentials from settings...
...
```

### 2. Debug Log File
A file `fitbit_debug.log` will be created in the project root (`fitness_social_platform/`) with timestamps of when functions are called.

## How to Debug

### Step 1: Check Django Console
1. Make sure your Django server is running: `python manage.py runserver`
2. Look at the terminal/console where Django is running
3. Click "Connect Fitbit" in the frontend
4. Check for debug output starting with `APP_CONNECT CALLED` or `FITBIT CONNECT - FUNCTION CALLED`

### Step 2: Check Debug Log File
1. Navigate to `fitness_social_platform/fitbit_debug.log`
2. Open the file and check the latest entries
3. This will show if the function is being called at all

### Step 3: Check for Errors
If you see an error in the console, look for:
- Which step number failed (e.g., `[5] ✗ Error saving to session`)
- The error message
- The full traceback

## Common Issues

### Issue 1: Function Not Being Called
**Symptoms**: No debug output in console or log file
**Possible Causes**:
- URL routing issue
- Middleware blocking request
- Authentication failure before function runs

**Solution**: Check Django server logs for any errors before the function is called

### Issue 2: Error in Step 1-3
**Symptoms**: Error in user check or credentials
**Possible Causes**:
- User not authenticated
- Settings not loaded correctly
- Missing FITBIT_CLIENT_ID or FITBIT_CLIENT_SECRET

**Solution**: 
- Verify user is logged in
- Check `.env` file has `FITBIT_CLIENT_ID` and `FITBIT_CLIENT_SECRET`
- Restart Django server after adding credentials

### Issue 3: Error in Step 4-5
**Symptoms**: Error generating token or saving session
**Possible Causes**:
- Session middleware issue
- Database connection problem

**Solution**: Check Django settings for session configuration

### Issue 4: Error in Step 6-7
**Symptoms**: Error building URLs
**Possible Causes**:
- Request object missing scheme or host
- URL encoding issue

**Solution**: Check request object structure

## Next Steps

1. **Try connecting Fitbit again**
2. **Check Django console** for debug output
3. **Check `fitbit_debug.log`** file
4. **Share the error message** you see (from console or log file)

The debug output will show exactly where the error occurs, making it easy to fix!

