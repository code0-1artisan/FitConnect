# ⚡ Quick Start Guide - FitConnect Platform

Get your FitConnect fitness social platform running in **5 minutes**!

## 🎯 Prerequisites Check

Before starting, make sure you have:
- ✅ Python 3.8+ installed (`python --version`)
- ✅ pip installed (`pip --version`)
- ⚠️ MySQL 8.0+ (optional - can use SQLite)

---

## 🚀 Fast Setup (5 Steps)

### Step 1: Setup Virtual Environment
```bash
# Navigate to project directory
cd fitness_social_platform

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```
⏱️ *Takes 2-3 minutes*

### Step 3: Configure Environment
```bash
# Copy environment file
copy env.example .env     # Windows
cp env.example .env       # macOS/Linux

# Edit .env and set:
# - SECRET_KEY (generate new one)
# - DB credentials (if using MySQL)
# - Or switch to SQLite (see below)
```

**For SQLite (Quick Development)**:
Edit `config/settings.py`, find `DATABASES` and replace with:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Step 4: Setup Database
```bash
# Run migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser
# Enter: username, email, password
```

### Step 5: Run Server
```bash
python manage.py runserver
```

---

## 🎉 You're Done!

Access your application:

| Service | URL | Credentials |
|---------|-----|-------------|
| **API Root** | http://127.0.0.1:8000/ | - |
| **Admin Panel** | http://127.0.0.1:8000/admin/ | Your superuser credentials |
| **API Docs** | http://127.0.0.1:8000/api/docs/ | - |

---

## 🧪 Test It Works

### Test 1: Admin Panel
1. Go to http://127.0.0.1:8000/admin/
2. Login with superuser credentials
3. ✅ Success if you see the admin dashboard

### Test 2: API Registration
```bash
# Windows PowerShell / macOS / Linux
curl -X POST http://127.0.0.1:8000/api/v1/auth/register/ `
  -H "Content-Type: application/json" `
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "first_name": "Test",
    "last_name": "User"
  }'
```

✅ Success if you get a response with user data and JWT tokens

### Test 3: API Login
```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login/ `
  -H "Content-Type: application/json" `
  -d '{
    "email": "test@example.com",
    "password": "TestPass123!"
  }'
```

✅ Success if you get access and refresh tokens

---

## 📱 Key API Endpoints

| Category | Method | Endpoint |
|----------|--------|----------|
| **Auth** | POST | `/api/v1/auth/register/` |
| | POST | `/api/v1/auth/login/` |
| | POST | `/api/v1/auth/logout/` |
| **Profile** | GET/PUT | `/api/v1/users/profile/` |
| | GET | `/api/v1/users/<username>/` |
| **Social** | GET/POST | `/api/v1/social/posts/` |
| | POST | `/api/v1/social/posts/<id>/like/` |
| **Fitness** | GET | `/api/v1/fitness/workouts/` |
| | POST | `/api/v1/fitness/activity-logs/` |
| **Nutrition** | GET | `/api/v1/nutrition/foods/` |
| | POST | `/api/v1/nutrition/food-logs/` |
| **Gamification** | GET | `/api/v1/gamification/badges/` |
| | GET | `/api/v1/gamification/points/` |

---

## 🐛 Quick Troubleshooting

### Problem: "ModuleNotFoundError"
**Solution**: Make sure virtual environment is activated
```bash
# You should see (venv) in your terminal
# If not, activate it again
```

### Problem: "Access denied for user"
**Solution**: Use SQLite instead
- Edit `config/settings.py`
- Change DATABASES to SQLite (see Step 3)
- Run migrations again

### Problem: "Port 8000 is already in use"
**Solution**: Use different port
```bash
python manage.py runserver 8001
```

### Problem: Can't install mysqlclient
**Solution**: Use SQLite for now (fastest)
- Or install MySQL development libraries
- See `SETUP_GUIDE.md` for detailed instructions

---

## 📚 Next Steps

1. ✅ **Explore Admin Panel**
   - Add sample workout data
   - Create test users
   - Explore all models

2. ✅ **Test API with Postman**
   - Import API endpoints
   - Test authentication flow
   - Try creating posts

3. ✅ **Read Full Documentation**
   - `README.md` - Complete project overview
   - `SETUP_GUIDE.md` - Detailed setup instructions
   - `FIXES_SUMMARY.md` - All fixes and improvements

4. ✅ **Configure for Your Needs**
   - Update `.env` with real credentials
   - Configure third-party integrations
   - Set up email sending

---

## 💡 Pro Tips

### Use SQLite for Quick Testing
- No database setup required
- Perfect for development
- Easy to reset (just delete db.sqlite3)

### Use Postman for API Testing
- Visual interface for testing
- Save requests for later
- Test authentication easily

### Check Admin Panel First
- Easiest way to verify setup
- Add test data manually
- Explore all models

### Keep Virtual Environment Active
- Always activate before working
- Prevents dependency conflicts
- Isolated from system Python

---

## 🆘 Need More Help?

| Resource | Description |
|----------|-------------|
| `README.md` | Complete project documentation |
| `SETUP_GUIDE.md` | Detailed step-by-step setup |
| `FIXES_SUMMARY.md` | All fixes and improvements |
| Admin Panel | http://127.0.0.1:8000/admin/ |
| API Docs | http://127.0.0.1:8000/api/docs/ |

---

## ✅ Checklist

- [ ] Virtual environment created and activated
- [ ] Dependencies installed
- [ ] .env file configured
- [ ] Database migrated
- [ ] Superuser created
- [ ] Server running
- [ ] Admin panel accessible
- [ ] API registration works
- [ ] API login works

---

**Happy Coding! 🚀**

*For detailed setup instructions, see `SETUP_GUIDE.md`*

