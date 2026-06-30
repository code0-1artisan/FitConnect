# Email Setup Guide for Password Reset and Verification

## Problem
By default, the Django backend uses `console.EmailBackend`, which prints emails to the terminal instead of sending them. This is why you're not receiving password reset emails.

## Solution

You have two options:

### Option 1: Check Console/Terminal (Quick Testing)
If you're using the console backend (default), emails are printed to your Django server terminal/console. 

**Steps:**
1. Run your Django server: `python manage.py runserver`
2. Request a password reset from the frontend
3. Check your terminal/console where the server is running
4. You'll see the email content and reset link printed there
5. Copy the reset link and use it to reset your password

**Example Output:**
```
================================================================================
PASSWORD RESET LINK (Console Backend - Development Mode)
================================================================================
User: user@example.com
Reset Link: http://localhost:3000/reset-password?token=abc123...
Token: abc123...
Expires: 2024-01-01 12:00:00
================================================================================
```

### Option 2: Configure SMTP to Send Actual Emails (Production Ready)

#### For Gmail:

1. **Enable 2-Factor Authentication** on your Gmail account

2. **Generate App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Enter "FitConnect" as the name
   - Click "Generate"
   - Copy the 16-character app password

3. **Update your `.env` file:**
   ```env
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=your-16-character-app-password
   DEFAULT_FROM_EMAIL=your-email@gmail.com
   FRONTEND_URL=http://localhost:3000
   ```

4. **Restart your Django server**

#### For Outlook/Hotmail:

1. **Update your `.env` file:**
   ```env
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp-mail.outlook.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=your-email@outlook.com
   EMAIL_HOST_PASSWORD=your-password
   DEFAULT_FROM_EMAIL=your-email@outlook.com
   FRONTEND_URL=http://localhost:3000
   ```

#### For SendGrid (Recommended for Production):

1. **Sign up for SendGrid**: https://sendgrid.com
2. **Create API Key:**
   - Go to Settings > API Keys
   - Create a new API key with "Mail Send" permissions
   - Copy the API key

3. **Update your `.env` file:**
   ```env
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.sendgrid.net
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=apikey
   EMAIL_HOST_PASSWORD=your-sendgrid-api-key
   DEFAULT_FROM_EMAIL=noreply@yourdomain.com
   FRONTEND_URL=http://localhost:3000
   ```

#### For Mailgun:

1. **Sign up for Mailgun**: https://www.mailgun.com
2. **Get SMTP credentials** from your Mailgun dashboard
3. **Update your `.env` file:**
   ```env
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.mailgun.org
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=your-mailgun-username
   EMAIL_HOST_PASSWORD=your-mailgun-password
   DEFAULT_FROM_EMAIL=noreply@yourdomain.com
   FRONTEND_URL=http://localhost:3000
   ```

## Testing Email Configuration

### Test 1: Check Backend Type
1. Open Django shell: `python manage.py shell`
2. Run:
   ```python
   from django.conf import settings
   print(settings.EMAIL_BACKEND)
   ```
3. Should show: `django.core.mail.backends.smtp.EmailBackend` (for SMTP)

### Test 2: Send Test Email
1. Open Django shell: `python manage.py shell`
2. Run:
   ```python
   from django.core.mail import send_mail
   send_mail(
       'Test Email',
       'This is a test email.',
       'from@example.com',
       ['to@example.com'],
       fail_silently=False,
   )
   ```
3. Check if email is received (or printed to console)

### Test 3: Test Password Reset
1. Go to forgot password page
2. Enter your email
3. Check:
   - **Console backend**: Check terminal for reset link
   - **SMTP backend**: Check your email inbox (and spam folder)

## Troubleshooting

### Email Not Sending (SMTP)

1. **Check Credentials:**
   - Verify EMAIL_HOST_USER and EMAIL_HOST_PASSWORD are correct
   - For Gmail, use App Password, not regular password

2. **Check Port and TLS:**
   - Port 587 with TLS=True (most common)
   - Port 465 with TLS=False and SSL=True (alternative)

3. **Check Firewall:**
   - Ensure port 587 or 465 is not blocked

4. **Check Email Service:**
   - Gmail: Check if "Less secure app access" is enabled (not recommended, use App Password)
   - Some email providers block SMTP from unknown locations

5. **Check Django Logs:**
   - Look for error messages in Django server logs
   - Check for authentication errors

### Common Errors

**Error: "SMTPAuthenticationError"**
- Wrong username/password
- For Gmail, need to use App Password, not regular password
- 2FA must be enabled for Gmail

**Error: "Connection refused"**
- Wrong EMAIL_HOST
- Port is blocked
- Firewall blocking connection

**Error: "Timeout"**
- Network issue
- Wrong EMAIL_HOST or PORT
- Firewall blocking

## Development vs Production

### Development (Local Testing)
- Use console backend to see emails in terminal
- Or use Gmail with App Password for testing
- Reset links work with `http://localhost:3000`

### Production
- **Must use SMTP backend** (SendGrid, Mailgun, AWS SES, etc.)
- Use professional email service (not personal Gmail)
- Set FRONTEND_URL to production domain
- Use HTTPS for reset links
- Configure proper FROM email address

## Quick Setup for Testing (Gmail)

1. Create `.env` file in project root:
   ```env
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=your-app-password-here
   DEFAULT_FROM_EMAIL=your-email@gmail.com
   FRONTEND_URL=http://localhost:3000
   ```

2. Get Gmail App Password:
   - https://myaccount.google.com/apppasswords
   - Generate new app password
   - Copy 16-character password

3. Update `.env` with app password

4. Restart Django server

5. Test password reset - you should receive email!

## Notes

- **Console Backend**: Emails are printed to terminal (good for development)
- **SMTP Backend**: Emails are actually sent (required for production)
- **Security**: Never commit `.env` file with real credentials
- **Testing**: Use console backend or test email service for development
- **Production**: Use professional email service (SendGrid, Mailgun, etc.)

