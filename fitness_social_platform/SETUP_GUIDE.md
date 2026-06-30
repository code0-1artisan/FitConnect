# 🚀 Complete Setup Guide for FitConnect Platform

This guide will walk you through every step needed to get the FitConnect fitness social platform up and running on your local machine.

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Pre-Installation Setup](#pre-installation-setup)
3. [Quick Setup (Automated)](#quick-setup-automated)
4. [Manual Setup (Step-by-Step)](#manual-setup-step-by-step)
5. [Database Configuration](#database-configuration)
6. [Running the Application](#running-the-application)
7. [Testing the API](#testing-the-api)
8. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Requirements:
- **Operating System**: Windows 10/11, macOS 10.14+, or Linux
- **Python**: Version 3.8 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 2GB free space
- **Database**: MySQL 5.7+ (or SQLite for development)

### Software to Install:
1. **Python 3.8+** - [Download](https://www.python.org/downloads/)
2. **MySQL 8.0** (optional) - [Download](https://dev.mysql.com/downloads/mysql/)
3. **Git** - [Download](https://git-scm.com/downloads)
4. **Code Editor** - VS Code recommended - [Download](https://code.visualstudio.com/)

---

## Pre-Installation Setup

### 1. Install Python

#### Windows:
```bash
# Download Python from python.org and run installer
# Make sure to check "Add Python to PATH" during installation

# Verify installation
python --version
pip --version
```

#### macOS:
```bash
# Using Homebrew
brew install python3

# Verify installation
python3 --version
pip3 --version
```

#### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv

# Verify installation
python3 --version
pip3 --version
```

### 2. Install MySQL (Optional - can use SQLite)

#### Windows:
1. Download MySQL Installer from [MySQL Downloads](https://dev.mysql.com/downloads/installer/)
2. Run installer and choose "Developer Default"
3. Follow the installation wizard
4. Set root password (remember this!)

#### macOS:
```bash
# Using Homebrew
brew install mysql

# Start MySQL service
brew services start mysql

# Secure installation
mysql_secure_installation
```

#### Linux:
```bash
sudo apt update
sudo apt install mysql-server

# Start MySQL service
sudo systemctl start mysql

# Secure installation
sudo mysql_secure_installation
```

### 3. Verify MySQL Installation
```bash
mysql --version
mysql -u root -p
# Enter your password
```

---

## Quick Setup (Automated)

If you prefer an automated setup:

```bash
# 1. Clone repository
git clone <your-repository-url>
cd fitness_social_platform

# 2. Create and activate virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate

# 3. Run setup script
python setup.py
```

The script will:
- Check Python version
- Install all dependencies
- Create `.env` file
- Run database migrations
- Offer to create superuser
- Load sample data

---

## Manual Setup (Step-by-Step)

### Step 1: Clone the Repository

```bash
# Navigate to your desired directory
cd C:\Projects  # Windows
# or
cd ~/Projects   # macOS/Linux

# Clone the repository
git clone <your-repository-url>
cd fitness_social_platform
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows Command Prompt:
venv\Scripts\activate.bat

# Windows PowerShell:
venv\Scripts\Activate.ps1

# macOS/Linux:
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

### Step 3: Install Dependencies

```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt

# This might take 2-5 minutes
```

**Common Issues During Installation:**

If you encounter errors with `mysqlclient`:

**Windows:**
```bash
# Install Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/downloads/
# Or use wheel file:
pip install mysqlclient-1.4.6-cp39-cp39-win_amd64.whl
```

**Linux:**
```bash
sudo apt-get install python3-dev default-libmysqlclient-dev build-essential
pip install mysqlclient
```

**macOS:**
```bash
brew install mysql-client
export PATH="/usr/local/opt/mysql-client/bin:$PATH"
pip install mysqlclient
```

### Step 4: Configure Database

#### Option A: MySQL Configuration

1. **Create Database:**
```sql
-- Open MySQL
mysql -u root -p

-- Create database
CREATE DATABASE fitness_social_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create user (optional but recommended)
CREATE USER 'fitconnect_user'@'localhost' IDENTIFIED BY 'YourStrongPassword123!';

-- Grant permissions
GRANT ALL PRIVILEGES ON fitness_social_db.* TO 'fitconnect_user'@'localhost';
FLUSH PRIVILEGES;

-- Exit MySQL
exit;
```

2. **Test Connection:**
```bash
mysql -u fitconnect_user -p fitness_social_db
# Enter password
# If successful, you're connected!
exit;
```

#### Option B: SQLite Configuration (Development Only)

If you want to skip MySQL setup for now:

1. Open `config/settings.py`
2. Find the `DATABASES` configuration
3. Replace with:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Step 5: Environment Configuration

1. **Copy environment template:**
```bash
# Windows:
copy env.example .env

# macOS/Linux:
cp env.example .env
```

2. **Generate SECRET_KEY:**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

3. **Edit `.env` file:**
```env
# Django Settings
SECRET_KEY=paste-the-generated-key-here
DEBUG=True

# Database Configuration (if using MySQL)
DB_NAME=fitness_social_db
DB_USER=fitconnect_user
DB_PASSWORD=YourStrongPassword123!
DB_HOST=localhost
DB_PORT=3306

# Email Configuration (for development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
FRONTEND_URL=http://localhost:3000
```

### Step 6: Database Migrations

```bash
# Create migration files
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# You should see output showing all migrations being applied
```

**Expected Output:**
```
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying auth.0001_initial... OK
  Applying users.0001_initial... OK
  Applying social.0001_initial... OK
  ...
```

### Step 7: Create Superuser

```bash
python manage.py createsuperuser
```

**Follow the prompts:**
```
Username: admin
Email address: admin@fitconnect.com
Password: ********
Password (again): ********
Superuser created successfully.
```

### Step 8: Load Sample Data (Optional)

```bash
# Load workout templates
python manage.py seed_workouts

# Load food database
python manage.py seed_foods

# Load gamification badges
python manage.py seed_badges
```

**Note:** If these commands don't exist, they can be skipped. You can add data manually through the admin panel.

### Step 9: Collect Static Files

```bash
python manage.py collectstatic --noinput
```

---

## Running the Application

### Start the Development Server

```bash
python manage.py runserver
```

**Expected Output:**
```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
November 09, 2025 - 15:30:00
Django version 4.2.0, using settings 'config.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

### Access the Application

- **API Root**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **API Documentation**: http://127.0.0.1:8000/api/docs/

---

## Testing the API

### Using cURL

```bash
# Register a new user
curl -X POST http://127.0.0.1:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "StrongPass123!",
    "password_confirm": "StrongPass123!",
    "first_name": "Test",
    "last_name": "User"
  }'

# Login
curl -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "StrongPass123!"
  }'
```

### Using Postman

1. Download [Postman](https://www.postman.com/downloads/)
2. Import API collection (if provided)
3. Set base URL: `http://127.0.0.1:8000`
4. Test endpoints

### Using Python Requests

```python
import requests

# Register user
response = requests.post('http://127.0.0.1:8000/api/v1/auth/register/', json={
    'username': 'testuser',
    'email': 'test@example.com',
    'password': 'StrongPass123!',
    'password_confirm': 'StrongPass123!',
    'first_name': 'Test',
    'last_name': 'User'
})

print(response.json())

# Login
response = requests.post('http://127.0.0.1:8000/api/v1/auth/login/', json={
    'email': 'test@example.com',
    'password': 'StrongPass123!'
})

tokens = response.json()
access_token = tokens['access']

# Make authenticated request
headers = {'Authorization': f'Bearer {access_token}'}
response = requests.get('http://127.0.0.1:8000/api/v1/users/profile/', headers=headers)
print(response.json())
```

---

## Troubleshooting

### Common Issues and Solutions

#### 1. "ModuleNotFoundError: No module named 'django'"

**Solution:**
```bash
# Make sure virtual environment is activated
# Look for (venv) in terminal prompt

# Reinstall requirements
pip install -r requirements.txt
```

#### 2. "django.db.utils.OperationalError: (1045, "Access denied for user")"

**Solution:**
```bash
# Check database credentials in .env file
# Test MySQL connection
mysql -u fitconnect_user -p fitness_social_db

# If connection fails, recreate database user
```

#### 3. "ERRORS: ?: (mysql.E001) MySQL Strict Mode is not set"

**Solution:**
Add to `config/settings.py`:
```python
DATABASES = {
    'default': {
        # ... existing config ...
        'OPTIONS': {
            'sql_mode': 'STRICT_TRANS_TABLES',
        }
    }
}
```

#### 4. "Port 8000 is already in use"

**Solution:**
```bash
# Use different port
python manage.py runserver 8001

# Or find and kill process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9
```

#### 5. "No such file or directory: '.env'"

**Solution:**
```bash
# Create .env file manually
copy env.example .env  # Windows
cp env.example .env    # macOS/Linux

# Or create from scratch with required variables
```

#### 6. Static files not loading

**Solution:**
```bash
# Collect static files
python manage.py collectstatic --noinput

# Check STATIC_ROOT in settings.py
# Ensure STATIC_URL is set correctly
```

#### 7. Migration conflicts

**Solution:**
```bash
# Reset migrations (WARNING: This will delete data)
# 1. Delete all migration files except __init__.py
# 2. Delete database
# 3. Recreate database
# 4. Run makemigrations and migrate again

python manage.py makemigrations
python manage.py migrate
```

---

## Next Steps

After successful setup:

1. ✅ **Explore the Admin Panel**
   - Go to http://127.0.0.1:8000/admin/
   - Login with superuser credentials
   - Add sample data

2. ✅ **Read API Documentation**
   - Visit http://127.0.0.1:8000/api/docs/
   - Test different endpoints

3. ✅ **Set up Frontend** (if applicable)
   - Configure frontend to use http://127.0.0.1:8000 as API base URL
   - Update CORS settings if needed

4. ✅ **Configure Third-Party Integrations**
   - Set up Strava, Fitbit, Google Fit API keys in `.env`
   - Configure payment gateways

5. ✅ **Set up Email**
   - Configure SMTP settings for production
   - Test email verification flow

---

## Development Tips

### Useful Commands

```bash
# Create new app
python manage.py startapp app_name

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run tests
pytest

# Check for issues
python manage.py check

# Open Django shell
python manage.py shell

# Flush database
python manage.py flush
```

### Recommended VS Code Extensions

- Python
- Django
- REST Client
- SQLite Viewer
- GitLens

---

## Support

If you encounter issues not covered here:

1. Check the main [README.md](README.md)
2. Review Django logs in `logs/django.log`
3. Check Django documentation: https://docs.djangoproject.com/
4. Create an issue in the repository

---

**Happy Coding! 🚀**

