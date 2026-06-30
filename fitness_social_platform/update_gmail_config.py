#!/usr/bin/env python
"""
Script to update .env file with Gmail SMTP configuration
"""
import re
import os

def update_env_file(gmail_email):
    """Update .env file with Gmail SMTP settings"""
    env_path = '.env'
    
    # Read existing .env file if it exists
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            content = f.read()
    else:
        content = ''
    
    # Email configuration to update/add
    email_config = {
        'EMAIL_BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
        'EMAIL_HOST': 'smtp.gmail.com',
        'EMAIL_PORT': '587',
        'EMAIL_USE_TLS': 'True',
        'EMAIL_HOST_USER': gmail_email,
        'EMAIL_HOST_PASSWORD': 'wnghdmhwapfkwyam',
        'DEFAULT_FROM_EMAIL': gmail_email,
        'FRONTEND_URL': 'http://localhost:3000'
    }
    
    # Update or add each configuration
    for key, value in email_config.items():
        pattern = rf'^{key}=.*$'
        replacement = f'{key}={value}'
        
        if re.search(pattern, content, re.MULTILINE):
            # Update existing
            content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
        else:
            # Add new
            if content and not content.endswith('\n'):
                content += '\n'
            content += f'{replacement}\n'
    
    # Write back to file
    with open(env_path, 'w') as f:
        f.write(content)
    
    print(f"✅ Updated .env file with Gmail SMTP settings")
    print(f"   Email: {gmail_email}")
    print(f"   App Password: wnghdmhwapfkwyam")
    print(f"\n📧 Email verification will now send real emails!")
    print(f"   Restart your Django server for changes to take effect.")

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        gmail_email = sys.argv[1]
        update_env_file(gmail_email)
    else:
        print("Usage: python update_gmail_config.py <your-gmail@gmail.com>")
        print("\nExample:")
        print("  python update_gmail_config.py myemail@gmail.com")

