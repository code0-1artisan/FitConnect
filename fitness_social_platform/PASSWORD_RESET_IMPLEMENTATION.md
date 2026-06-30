# Password Reset Implementation

## Overview
Complete password reset functionality with email verification has been implemented. Users can request password reset, receive email with reset link, and reset their password using a secure token.

## Features Implemented

### 1. Password Reset Request
- **Endpoint**: `POST /api/v1/auth/password-reset/`
- **Process**:
  1. User provides email address
  2. System generates secure reset token (50 characters)
  3. Token expiration set to 1 hour
  4. Reset link sent to user's email
  5. Security: Doesn't reveal if email exists

### 2. Password Reset Confirm
- **Endpoint**: `POST /api/v1/auth/password-reset-confirm/`
- **Process**:
  1. User provides token and new password
  2. System validates token and expiration
  3. Password validation (Django password validators)
  4. Password confirmation required
  5. Password is reset
  6. Token is cleared
  7. Confirmation email sent

### 3. Token Validation
- **Endpoint**: `GET/POST /api/v1/auth/password-reset-validate/?token=<token>`
- **Purpose**: Validate token before showing reset form
- **Returns**: Token validity status

### 4. Change Password (Authenticated)
- **Endpoint**: `POST /api/v1/auth/change-password/`
- **Process**:
  1. User provides current password
  2. User provides new password and confirmation
  3. System validates current password
  4. Password validation (Django password validators)
  5. Password is changed
  6. Confirmation email sent

## API Endpoints

### Request Password Reset
```http
POST /api/v1/auth/password-reset/
Content-Type: application/json

{
  "email": "user@example.com"
}
```

**Response:**
```json
{
  "message": "If the email exists, a password reset link has been sent to your email."
}
```

### Validate Reset Token
```http
GET /api/v1/auth/password-reset-validate/?token=<token>
```

**Response (Valid):**
```json
{
  "valid": true,
  "message": "Token is valid"
}
```

**Response (Invalid):**
```json
{
  "valid": false,
  "error": "Invalid or expired token"
}
```

### Confirm Password Reset
```http
POST /api/v1/auth/password-reset-confirm/
Content-Type: application/json

{
  "token": "reset_token_here",
  "new_password": "newSecurePassword123",
  "new_password_confirm": "newSecurePassword123"
}
```

**Response (Success):**
```json
{
  "message": "Password reset successfully. You can now login with your new password."
}
```

**Response (Error):**
```json
{
  "error": "Invalid or expired reset token. Please request a new password reset link."
}
```

### Change Password (Authenticated)
```http
POST /api/v1/auth/change-password/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "old_password": "currentPassword123",
  "new_password": "newSecurePassword123",
  "new_password_confirm": "newSecurePassword123"
}
```

**Response:**
```json
{
  "message": "Password changed successfully"
}
```

## Security Features

### 1. Token Security
- **Token Length**: 50 characters (random string)
- **Token Expiration**: 1 hour
- **Single Use**: Token is cleared after password reset
- **Secure Generation**: Uses Django's `get_random_string()`

### 2. Password Validation
- **Django Validators**: Uses Django's built-in password validators
- **Password Confirmation**: Requires password confirmation
- **Minimum Length**: Enforced by validators
- **Complexity**: Enforced by validators

### 3. Email Security
- **No Email Disclosure**: Doesn't reveal if email exists
- **Confirmation Emails**: Sent after password changes
- **Secure Links**: Reset links expire after 1 hour

### 4. User Validation
- **Active Users Only**: Only active users can reset password
- **Account Status**: Checks if account is disabled
- **Token Validation**: Validates token before password reset

## Email Templates

### Password Reset Request Email
```
Subject: FitConnect - Password Reset Request

Hello {user.get_full_name() or user.username},

You requested to reset your password for your FitConnect account.

Please click the link below to reset your password:
{reset_url}

This link will expire in 1 hour.

If you did not request a password reset, please ignore this email and your password will remain unchanged.

For security reasons, if you continue to receive password reset emails you did not request, please contact support.

Best regards,
The FitConnect Team
```

### Password Reset Confirmation Email
```
Subject: FitConnect - Password Reset Successful

Hello {user.get_full_name() or user.username},

Your password has been successfully reset.

If you did not make this change, please contact support immediately.

Best regards,
The FitConnect Team
```

### Password Change Confirmation Email
```
Subject: FitConnect - Password Changed

Hello {user.get_full_name() or user.username},

Your password has been successfully changed.

If you did not make this change, please contact support immediately.

Best regards,
The FitConnect Team
```

## Database Schema

### UserProfile Model
- `reset_token`: CharField (max_length=100, nullable)
- `reset_token_expires`: DateTimeField (nullable)
- Token expires after 1 hour

## Serializers

### PasswordResetRequestSerializer
- `email`: EmailField (required)

### PasswordResetConfirmSerializer
- `token`: CharField (required)
- `new_password`: CharField (required, validated)
- `new_password_confirm`: CharField (required)
- Validates password match and strength

### ChangePasswordSerializer
- `old_password`: CharField (required)
- `new_password`: CharField (required, validated)
- `new_password_confirm`: CharField (required)
- Validates password match and strength

## Frontend Integration

### Password Reset Flow
1. User clicks "Forgot Password" link
2. User enters email address
3. Frontend calls `POST /api/v1/auth/password-reset/`
4. User receives email with reset link
5. User clicks reset link (contains token)
6. Frontend validates token: `GET /api/v1/auth/password-reset-validate/?token=<token>`
7. If valid, show reset password form
8. User enters new password and confirmation
9. Frontend calls `POST /api/v1/auth/password-reset-confirm/`
10. Show success message and redirect to login

### Change Password Flow
1. User navigates to change password page
2. User enters current password
3. User enters new password and confirmation
4. Frontend calls `POST /api/v1/auth/change-password/`
5. Show success message
6. Optionally log out user and require re-login

## Error Handling

### Common Errors
1. **Invalid Token**: Token doesn't exist or expired
2. **Password Mismatch**: Passwords don't match
3. **Weak Password**: Password doesn't meet requirements
4. **Account Disabled**: User account is inactive
5. **Email Not Found**: Email doesn't exist (security: not revealed)

### Error Responses
- **400 Bad Request**: Invalid input or expired token
- **500 Internal Server Error**: Server error (logged)

## Testing

### Manual Testing
1. Request password reset with valid email
2. Check email for reset link
3. Validate token
4. Reset password with valid token
5. Test expired token
6. Test invalid token
7. Test password validation
8. Test password mismatch

### Test Cases
- ✅ Password reset request sends email
- ✅ Token validation works correctly
- ✅ Expired tokens are rejected
- ✅ Invalid tokens are rejected
- ✅ Password validation works
- ✅ Password confirmation required
- ✅ Token is cleared after reset
- ✅ Confirmation email sent
- ✅ Change password works
- ✅ Current password validation works

## Configuration

### Settings
- `FRONTEND_URL`: Frontend URL for reset links (default: `http://localhost:3000`)
- `EMAIL_BACKEND`: Email backend (default: console backend for development)
- `DEFAULT_FROM_EMAIL`: Email sender address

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

## Security Best Practices

1. **Token Expiration**: Tokens expire after 1 hour
2. **Single Use**: Tokens are cleared after use
3. **No Email Disclosure**: Doesn't reveal if email exists
4. **Password Validation**: Uses Django password validators
5. **Secure Tokens**: 50-character random strings
6. **Confirmation Emails**: Sent after password changes
7. **Account Validation**: Checks if account is active

## Troubleshooting

### Email Not Sending
- Check `EMAIL_BACKEND` setting
- Verify email credentials
- Check email service logs
- Use console backend for testing

### Token Not Working
- Check token expiration (1 hour)
- Verify token is not already used
- Check database for token existence
- Verify user account is active

### Password Validation Failing
- Check password length (minimum 8 characters)
- Verify password complexity requirements
- Check Django password validators
- Ensure password confirmation matches

## Future Enhancements

1. **Rate Limiting**: Add rate limiting for password reset requests
2. **Email Templates**: Use Django templates for HTML emails
3. **Two-Factor Authentication**: Add 2FA for password changes
4. **Password History**: Prevent reuse of recent passwords
5. **Account Lockout**: Lock account after multiple failed attempts

## Notes

- Password reset tokens expire after 1 hour
- Tokens are single-use (cleared after password reset)
- Email sending failures don't block password reset (logged as errors)
- Password validation uses Django's built-in validators
- Confirmation emails are sent after password changes
- Security: Doesn't reveal if email exists in system

