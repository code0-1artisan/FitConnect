# Email Verification Implementation

## Overview
Complete email verification system has been implemented for user registration. Users receive a verification email upon registration and must verify their email to access all features.

## Features Implemented

### 1. Database Changes
- Added `email_verification_token_expires` field to `UserProfile` model
- Token expiration set to 7 days from generation
- Migration created and applied: `0002_userprofile_email_verification_token_expires.py`

### 2. Registration Process
- **Endpoint**: `POST /api/v1/auth/register/`
- **Process**:
  1. User registers with email, username, password, first_name, last_name
  2. User account is created with `is_verified=False`
  3. Verification token is generated (50 characters)
  4. Token expiration is set to 7 days from now
  5. Verification email is sent automatically
  6. User receives JWT tokens (can login but may have limited access)

### 3. Email Verification
- **Endpoint**: `GET/POST /api/v1/auth/verify-email/?token=<token>`
- **Process**:
  1. User clicks verification link in email
  2. Token is validated (checks if exists and not expired)
  3. User's `is_verified` status is set to `True`
  4. Verification token is cleared
  5. User can now access all features

### 4. Resend Verification Email
- **Endpoint**: `POST /api/v1/auth/resend-verification/`
- **Requirements**: User must be authenticated
- **Process**:
  1. Checks if user is already verified
  2. Generates new verification token
  3. Sends new verification email
  4. Token expires in 7 days

### 5. Login Behavior
- **Endpoint**: `POST /api/v1/auth/login/`
- Users can login even if email is not verified
- Response includes `email_verified` field
- Response includes warning message if email not verified
- Users with unverified emails may have limited access (can be enforced in frontend)

## Configuration

### Settings
- `FRONTEND_URL`: Frontend URL for verification links (default: `http://localhost:3000`)
- `EMAIL_BACKEND`: Email backend (default: console backend for development)
- `DEFAULT_FROM_EMAIL`: Email sender address
- Email settings can be configured via environment variables

### Environment Variables
```env
FRONTEND_URL=http://localhost:3000
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@fitconnect.com
```

## API Endpoints

### Register User
```http
POST /api/v1/auth/register/
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepassword123",
  "password_confirm": "securepassword123",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_verified": false,
    ...
  },
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "message": "Registration successful. Please check your email to verify your account."
}
```

### Verify Email
```http
GET /api/v1/auth/verify-email/?token=<verification_token>
```

**Response (Success):**
```json
{
  "message": "Email verified successfully! You can now use all features of FitConnect.",
  "verified": true
}
```

**Response (Error):**
```json
{
  "error": "Invalid or expired verification token"
}
```

### Resend Verification Email
```http
POST /api/v1/auth/resend-verification/
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "message": "Verification email has been sent. Please check your inbox."
}
```

### Login (with verification status)
```http
POST /api/v1/auth/login/
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "is_verified": false,
    ...
  },
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "email_verified": false,
  "message": "Please verify your email to access all features."
}
```

## Email Templates

### Verification Email
```
Subject: Welcome to FitConnect - Verify Your Email

Hello {user.get_full_name() or user.username},

Thank you for registering with FitConnect!

Please verify your email address by clicking the link below:
{verification_url}

This link will expire in 7 days.

If you did not create an account, please ignore this email.

Best regards,
The FitConnect Team
```

## Database Schema

### User Model
- `is_verified`: Boolean field (default: False)
- Set to True after email verification

### UserProfile Model
- `email_verification_token`: CharField (max_length=100, nullable)
- `email_verification_token_expires`: DateTimeField (nullable)
- Token expires after 7 days

## Security Considerations

1. **Token Security**:
   - Tokens are 50 characters long (random string)
   - Tokens expire after 7 days
   - Tokens are cleared after successful verification

2. **Email Security**:
   - Verification links should use HTTPS in production
   - Tokens are single-use (cleared after verification)
   - Expired tokens are rejected

3. **User Experience**:
   - Users can login without verification (with warnings)
   - Verification status is included in API responses
   - Frontend can enforce verification requirements

## Frontend Integration

### Registration Flow
1. User submits registration form
2. Display success message with email verification notice
3. Show verification status in user profile/dashboard
4. Provide "Resend Verification Email" button if not verified

### Verification Flow
1. User clicks verification link in email
2. Frontend calls verification endpoint
3. Display success message
4. Redirect to login or dashboard
5. Update user verification status

### Login Flow
1. Check `email_verified` field in login response
2. Show warning banner if email not verified
3. Provide "Resend Verification Email" button
4. Optionally restrict access to certain features

## Testing

### Manual Testing
1. Register a new user
2. Check email for verification link
3. Click verification link
4. Verify `is_verified` is set to `True`
5. Test resend verification email
6. Test expired token handling

### Test Cases
- ✅ Registration sends verification email
- ✅ Verification token works correctly
- ✅ Expired tokens are rejected
- ✅ Invalid tokens are rejected
- ✅ Resend verification email works
- ✅ Already verified users get appropriate message
- ✅ Login includes verification status

## Migration

```bash
# Create migration
python manage.py makemigrations users

# Apply migration
python manage.py migrate users
```

## Production Setup

1. **Configure Email Backend**:
   - Use SMTP backend in production
   - Configure email service (Gmail, SendGrid, AWS SES, etc.)
   - Set up proper FROM email address

2. **Configure Frontend URL**:
   - Set `FRONTEND_URL` to production frontend URL
   - Use HTTPS in production

3. **Email Service Options**:
   - **Gmail**: Use App Password for authentication
   - **SendGrid**: Use API key
   - **AWS SES**: Use IAM credentials
   - **Mailgun**: Use API key

## Troubleshooting

### Email Not Sending
- Check `EMAIL_BACKEND` setting
- Verify email credentials
- Check email service logs
- Use console backend for testing

### Token Not Working
- Check token expiration
- Verify token is not already used
- Check database for token existence

### Profile Not Created
- Check signals are registered
- Verify `apps.users.apps.UsersConfig` is in `INSTALLED_APPS`
- Check signal receiver is working

## Future Enhancements

1. **Email Templates**: Use Django templates for HTML emails
2. **Rate Limiting**: Add rate limiting for resend verification
3. **Verification Requirements**: Optionally require verification for login
4. **Email Change Verification**: Verify email when user changes email
5. **Two-Factor Authentication**: Add 2FA using email verification

## Notes

- Email verification is optional for login (users can login without verification)
- Frontend can enforce verification requirements
- Tokens expire after 7 days
- Verification status is included in user serializer
- Email sending failures don't block registration (logged as errors)

