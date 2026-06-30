# Backend Setup & Testing Instructions

## Quick Start Guide

Follow these steps to set up and test your Django backend with database connectivity.

---

## Step 1: Create Environment Configuration (.env file)

Create a `.env` file in the project root with the following content:

```env
# Django Settings
SECRET_KEY=django-insecure-dev-key-change-in-production-123456789
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration (SQLite - No setup needed)
DB_NAME=
DB_USER=
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=3306

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=noreply@fitconnect.com

# Frontend URL
FRONTEND_URL=http://localhost:3000

# Redis (Optional)
REDIS_URL=redis://127.0.0.1:6379/1
```

**Note:** With empty `DB_NAME` and `DB_USER`, the system will automatically use SQLite (no MySQL installation needed).

### Optional: Using MySQL Instead

If you want to use MySQL:

1. Install MySQL on your system
2. Create a database:
   ```sql
   CREATE DATABASE fitness_social_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Update `.env`:
   ```env
   DB_NAME=fitness_social_db
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_HOST=localhost
   DB_PORT=3306
   ```

---

## Step 2: Install Dependencies

Activate your virtual environment and install required packages:

```bash
# Activate virtual environment
.\venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

---

## Step 3: Set Up Database

Run the setup script to configure the database:

```bash
python setup_database.py
```

This script will:
- ✓ Check database connection
- ✓ Run all migrations
- ✓ Create a superuser (admin/admin123)
- ✓ Seed initial data (badges, workouts, foods)

---

## Step 4: Test the Backend

Run the test script to verify everything works:

```bash
python test_backend.py
```

This will test:
- Database models
- User creation & authentication
- API URLs
- JWT token generation
- List all available endpoints

---

## Step 5: Start the Server

```bash
python manage.py runserver
```

The server will start at: `http://localhost:8000`

---

## Accessing the Backend

### Admin Panel
- URL: `http://localhost:8000/admin`
- Username: `admin`
- Password: `admin123`

### API Documentation
- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc: `http://localhost:8000/api/redoc/`

---

## Testing API Endpoints

### 1. Register a New User

```bash
curl -X POST http://localhost:8000/api/users/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "first_name": "Test",
    "last_name": "User"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

Response will include:
- `access` token (valid for 60 minutes)
- `refresh` token (valid for 7 days)

### 3. Access Protected Endpoint

```bash
curl -X GET http://localhost:8000/api/users/profile/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

### 4. Get Workouts List

```bash
curl -X GET http://localhost:8000/api/fitness/workouts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

### 5. Get Available Badges

```bash
curl -X GET http://localhost:8000/api/gamification/badges/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

---

## Available API Endpoints

### Authentication
- `POST /api/users/register/` - Register new user
- `POST /api/users/login/` - Login
- `POST /api/users/token/refresh/` - Refresh access token
- `POST /api/users/logout/` - Logout

### User Profile
- `GET /api/users/profile/` - Get current user profile
- `PUT /api/users/profile/` - Update profile
- `GET /api/users/profile/<id>/` - View other user's profile

### Social Features
- `GET /api/social/posts/` - List posts
- `POST /api/social/posts/` - Create post
- `POST /api/social/posts/<id>/like/` - Like a post
- `POST /api/social/posts/<id>/comment/` - Comment on post
- `POST /api/social/follow/<id>/` - Follow user

### Fitness Tracking
- `GET /api/fitness/workouts/` - List available workouts
- `POST /api/fitness/workouts/log/` - Log a workout
- `GET /api/fitness/workout-logs/` - Get workout history
- `GET /api/fitness/progress/` - View progress stats

### Nutrition
- `GET /api/nutrition/foods/` - Search foods
- `POST /api/nutrition/meals/log/` - Log a meal
- `GET /api/nutrition/meal-logs/` - Get meal history
- `GET /api/nutrition/daily-summary/` - Daily nutrition summary

### Community
- `GET /api/community/groups/` - List groups
- `POST /api/community/groups/` - Create group
- `GET /api/community/challenges/` - List challenges
- `POST /api/community/challenges/<id>/join/` - Join challenge

### Gamification
- `GET /api/gamification/badges/` - List all badges
- `GET /api/gamification/my-badges/` - User's earned badges
- `GET /api/gamification/streaks/` - Get user streaks
- `GET /api/gamification/points/` - Get user points

### Notifications
- `GET /api/notifications/` - List notifications
- `POST /api/notifications/<id>/read/` - Mark as read
- `POST /api/notifications/read-all/` - Mark all as read

---

## Troubleshooting

### Database Connection Error
- If using MySQL: Check MySQL is running and credentials are correct
- If using SQLite: Ensure `DB_NAME` and `DB_USER` are empty in `.env`

### Import Errors
- Run: `pip install -r requirements.txt`
- Make sure virtual environment is activated

### Migration Errors
- Delete `db.sqlite3` (if using SQLite)
- Delete migration files (keep `__init__.py`):
  ```bash
  # Find and review migrations
  python manage.py showmigrations
  
  # Make fresh migrations
  python manage.py makemigrations
  python manage.py migrate
  ```

### Port Already in Use
- Change port: `python manage.py runserver 8080`
- Or kill the process using port 8000

---

## Next Steps

1. ✅ Test all endpoints using the API documentation at `/api/docs/`
2. ✅ Create test users and sample data
3. ✅ Integrate with frontend (React/Next.js)
4. ✅ Set up Redis for caching (optional)
5. ✅ Configure email settings for production
6. ✅ Add third-party integrations (Strava, Fitbit, etc.)

---

## Development Tips

### Create Additional Test Users
```bash
python manage.py createsuperuser
```

### Access Django Shell
```bash
python manage.py shell
```

### Run Specific App Tests
```bash
python manage.py test apps.users
```

### Clear Database and Start Fresh
```bash
# SQLite
del db.sqlite3
python manage.py migrate

# MySQL
python manage.py flush
```

### View All URLs
```bash
python manage.py show_urls  # If django-extensions installed
```

---

## Production Deployment Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Use strong `SECRET_KEY`
- [ ] Configure MySQL/PostgreSQL database
- [ ] Set up Redis for caching
- [ ] Configure email backend (SMTP)
- [ ] Set proper `ALLOWED_HOSTS`
- [ ] Enable HTTPS
- [ ] Configure static files serving
- [ ] Set up backup strategy
- [ ] Configure monitoring and logging

---

## Support

If you encounter any issues:
1. Check the error logs in `logs/` directory
2. Review Django documentation: https://docs.djangoproject.com/
3. Check API documentation at `/api/docs/`

---

**Last Updated:** 2025-11-09

