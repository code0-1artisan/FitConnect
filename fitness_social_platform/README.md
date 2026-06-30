# FitConnect - Fitness Social Platform

A comprehensive Django REST API-based fitness social platform that combines fitness tracking, social networking, gamification, expert consultations, and community challenges.

## 🚀 Features

### Core Modules
- **User Management**: Registration, authentication, profile management
- **Social Features**: Posts, likes, comments, follow/unfollow
- **Fitness Tracking**: Workout logging, activity tracking, progress monitoring
- **Nutrition**: Food database, meal logging, nutrition goals
- **Gamification**: Badges, points, streaks, achievements, leaderboards
- **Community**: Groups, challenges, community events
- **Expert Consultation**: Book sessions with fitness experts, nutritionists
- **Notifications**: Real-time notifications for user activities

### Additional Features
- JWT-based authentication
- Third-party fitness app integrations (Strava, Fitbit, Google Fit)
- Bilingual support (English/Bengali)
- Payment gateway integration (bKash, Nagad, SSLCommerz)
- WebSocket support for real-time features
- Comprehensive REST API with documentation

## 📋 Prerequisites

Before you begin, ensure you have the following installed:
- Python 3.8 or higher
- MySQL 5.7 or higher (or use SQLite for development)
- pip (Python package manager)
- Virtual environment (recommended)
- Redis (optional, for caching and channels)

## 🛠️ Installation & Setup

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd fitness_social_platform
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Database Setup

#### Option A: Using MySQL (Recommended for Production)

1. **Install MySQL** (if not already installed)
   - Download from: https://dev.mysql.com/downloads/mysql/

2. **Create Database**
   ```sql
   CREATE DATABASE fitness_social_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. **Create Database User** (optional but recommended)
   ```sql
   CREATE USER 'fitconnect_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON fitness_social_db.* TO 'fitconnect_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

#### Option B: Using SQLite (For Development Only)

Update `config/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Step 5: Environment Configuration

1. **Copy the environment template**
   ```bash
   copy env.example .env    # Windows
   cp env.example .env      # macOS/Linux
   ```

2. **Edit `.env` file** with your configuration:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   
   # Database
   DB_NAME=fitness_social_db
   DB_USER=root
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=3306
   
   # Email (for development, use console backend)
   EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
   
   # Frontend URL
   FRONTEND_URL=http://localhost:3000
   ```

3. **Generate a new SECRET_KEY** (in Python shell):
   ```python
   from django.core.management.utils import get_random_secret_key
   print(get_random_secret_key())
   ```

### Step 6: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 7: Create Superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### Step 8: Load Initial Data (Optional)

```bash
# Load workout templates
python manage.py seed_workouts

# Load food database
python manage.py seed_foods

# Load gamification badges
python manage.py seed_badges
```

### Step 9: Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### Step 10: Run the Development Server

```bash
python manage.py runserver
```

The API will be available at: `http://127.0.0.1:8000/`

## 📡 API Endpoints

### Authentication
- `POST /api/v1/auth/register/` - Register new user
- `POST /api/v1/auth/login/` - Login
- `POST /api/v1/auth/logout/` - Logout
- `POST /api/v1/auth/refresh/` - Refresh JWT token
- `POST /api/v1/auth/verify/` - Verify JWT token
- `POST /api/v1/auth/password-reset/` - Request password reset
- `POST /api/v1/auth/change-password/` - Change password

### User Profile
- `GET /api/v1/users/profile/` - Get current user profile
- `PUT /api/v1/users/profile/` - Update profile
- `GET /api/v1/users/search/` - Search users
- `GET /api/v1/users/<username>/` - Get user details
- `POST /api/v1/users/<username>/follow/` - Follow user
- `DELETE /api/v1/users/<username>/unfollow/` - Unfollow user

### Social Features
- `GET /api/v1/social/posts/` - List posts (feed)
- `POST /api/v1/social/posts/` - Create post
- `POST /api/v1/social/posts/<id>/like/` - Like post
- `DELETE /api/v1/social/posts/<id>/unlike/` - Unlike post
- `GET /api/v1/social/posts/<id>/comments/` - Get comments
- `POST /api/v1/social/posts/<id>/comments/` - Add comment

### Fitness
- `GET /api/v1/fitness/workouts/` - List workouts
- `GET /api/v1/fitness/workout-plans/` - Get workout plans
- `POST /api/v1/fitness/activity-logs/` - Log activity
- `GET /api/v1/fitness/progress/` - Get progress data

### Nutrition
- `GET /api/v1/nutrition/foods/` - Search food database
- `POST /api/v1/nutrition/food-logs/` - Log meal
- `GET /api/v1/nutrition/goals/` - Get nutrition goals
- `GET /api/v1/nutrition/daily-summary/` - Get daily nutrition summary

### Gamification
- `GET /api/v1/gamification/badges/` - List all badges
- `GET /api/v1/gamification/my-badges/` - Get user's badges
- `GET /api/v1/gamification/points/` - Get user points
- `GET /api/v1/gamification/streaks/` - Get user streaks
- `GET /api/v1/gamification/points/leaderboard/` - Get leaderboard

### Community
- `GET /api/v1/community/groups/` - List groups
- `POST /api/v1/community/groups/` - Create group
- `GET /api/v1/community/challenges/` - List challenges
- `POST /api/v1/community/challenges/<id>/join/` - Join challenge

### Experts
- `GET /api/v1/experts/profiles/` - List expert profiles
- `GET /api/v1/experts/articles/` - List articles
- `POST /api/v1/experts/bookings/` - Book consultation

### Notifications
- `GET /api/v1/notifications/` - Get notifications
- `POST /api/v1/notifications/<id>/read/` - Mark as read

## 🔧 Configuration

### CORS Settings
Update `config/settings.py` to add your frontend URLs:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://your-frontend-domain.com",
]
```

### Email Configuration
For production, update email settings in `.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Redis Configuration (Optional)
For caching and WebSocket support:

1. Install Redis: https://redis.io/download
2. Start Redis server: `redis-server`
3. Redis is configured in `config/settings.py`

## 🧪 Testing

Run tests with pytest:

```bash
# Run all tests
pytest

# Run specific app tests
pytest apps/users/tests.py

# Run with coverage
pytest --cov=apps
```

## 📚 API Documentation

Access API documentation at:
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- Admin Panel: `http://127.0.0.1:8000/admin/`

## 🐛 Common Issues & Troubleshooting

### Issue: MySQL Connection Error
**Solution**: Ensure MySQL service is running and credentials in `.env` are correct.

```bash
# Windows
net start MySQL80

# Linux/macOS
sudo service mysql start
```

### Issue: Migration Errors
**Solution**: Delete migration files (except `__init__.py`) and recreate:

```bash
# Find and remove migration files
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc" -delete

# Recreate migrations
python manage.py makemigrations
python manage.py migrate
```

### Issue: Static Files Not Loading
**Solution**: Run collectstatic and check STATIC_ROOT:

```bash
python manage.py collectstatic --noinput
```

### Issue: Port Already in Use
**Solution**: Use a different port:

```bash
python manage.py runserver 8001
```

## 📁 Project Structure

```
fitness_social_platform/
│
├── apps/
│   ├── users/           # User authentication & profiles
│   ├── social/          # Posts, likes, comments, follows
│   ├── fitness/         # Workouts, activity logs, progress
│   ├── nutrition/       # Food database, meal logging
│   ├── gamification/    # Badges, points, streaks
│   ├── community/       # Groups, challenges
│   ├── experts/         # Expert profiles, bookings, articles
│   └── notifications/   # User notifications
│
├── config/
│   ├── settings.py      # Django settings
│   ├── urls.py          # Main URL configuration
│   ├── wsgi.py          # WSGI configuration
│   └── asgi.py          # ASGI configuration
│
├── media/               # User uploaded files
├── static/              # Static files
├── logs/                # Application logs
├── requirements.txt     # Python dependencies
├── manage.py            # Django management script
└── README.md            # This file
```

## 🔐 Security Notes

### For Production:
1. Set `DEBUG=False` in `.env`
2. Use a strong, unique `SECRET_KEY`
3. Configure HTTPS/SSL
4. Set up proper database user permissions
5. Enable Django's security middleware
6. Configure ALLOWED_HOSTS properly
7. Use environment variables for all sensitive data
8. Set up proper CORS policies
9. Enable CSRF protection
10. Implement rate limiting

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Support

For support, email support@fitconnect.com or create an issue in the repository.

## 🎯 Roadmap

- [ ] Mobile app integration
- [ ] AI-powered workout recommendations
- [ ] Video workout streaming
- [ ] Live group workout sessions
- [ ] Advanced analytics dashboard
- [ ] Integration with more fitness apps
- [ ] Meal planning with AI
- [ ] Virtual personal training

## 📞 Contact

Project Link: [https://github.com/yourusername/fitness_social_platform](https://github.com/yourusername/fitness_social_platform)

---

**Built with ❤️ using Django REST Framework**

