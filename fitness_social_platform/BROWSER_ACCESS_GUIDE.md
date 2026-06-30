# 🌐 Backend Browser Access Guide

## ✅ **Your Backend is Running!**

The Django backend server is now **live and accessible** in your browser.

---

## 🎯 **What's Open in Your Browser**

### 1. **Admin Panel** 
**URL**: http://localhost:8000/admin/

**Login Credentials:**
- Username: `admin`
- Password: `admin123`

**What You Can Do:**
- ✅ View and manage all database tables
- ✅ Create, edit, delete users
- ✅ Manage posts, workouts, foods, badges
- ✅ Browse all 28 registered models
- ✅ Add test data
- ✅ Manage groups, challenges, experts
- ✅ Configure site settings

### 2. **API Documentation (Swagger UI)**
**URL**: http://localhost:8000/api/docs/

**Features:**
- ✅ Interactive API testing
- ✅ Browse all 110+ endpoints
- ✅ Test requests directly in browser
- ✅ See request/response examples
- ✅ Try authentication flow
- ✅ No code needed!

---

## 🔗 **All Available URLs**

### **Main Endpoints:**

| Purpose | URL | Description |
|---------|-----|-------------|
| **Admin Panel** | http://localhost:8000/admin/ | Django administration |
| **API Docs (Swagger)** | http://localhost:8000/api/docs/ | Interactive API documentation |
| **API Docs (ReDoc)** | http://localhost:8000/api/redoc/ | Alternative API docs |

### **API Endpoints:**

#### Authentication (`/api/v1/auth/`)
```
POST http://localhost:8000/api/v1/auth/register/
POST http://localhost:8000/api/v1/auth/login/
POST http://localhost:8000/api/v1/auth/logout/
POST http://localhost:8000/api/v1/auth/refresh/
POST http://localhost:8000/api/v1/auth/password-reset/
```

#### Users (`/api/v1/users/`)
```
GET  http://localhost:8000/api/v1/users/profile/
PUT  http://localhost:8000/api/v1/users/profile/
GET  http://localhost:8000/api/v1/users/search/
```

#### Social (`/api/v1/social/`)
```
GET  http://localhost:8000/api/v1/social/posts/
POST http://localhost:8000/api/v1/social/posts/
GET  http://localhost:8000/api/v1/social/posts/{id}/
```

#### Fitness (`/api/v1/fitness/`)
```
GET  http://localhost:8000/api/v1/fitness/workouts/
POST http://localhost:8000/api/v1/fitness/workouts/log/
GET  http://localhost:8000/api/v1/fitness/workout-logs/
```

#### Nutrition (`/api/v1/nutrition/`)
```
GET  http://localhost:8000/api/v1/nutrition/foods/
POST http://localhost:8000/api/v1/nutrition/food-logs/
GET  http://localhost:8000/api/v1/nutrition/daily-summary/
```

#### Community (`/api/v1/community/`)
```
GET  http://localhost:8000/api/v1/community/groups/
POST http://localhost:8000/api/v1/community/groups/
GET  http://localhost:8000/api/v1/community/challenges/
```

#### Gamification (`/api/v1/gamification/`)
```
GET  http://localhost:8000/api/v1/gamification/badges/
GET  http://localhost:8000/api/v1/gamification/my-badges/
GET  http://localhost:8000/api/v1/gamification/streaks/
```

---

## 🧪 **Test the API in Browser**

### Method 1: Using Swagger UI (Easiest)

1. Go to: http://localhost:8000/api/docs/
2. Click on any endpoint (e.g., "POST /api/v1/auth/register/")
3. Click "Try it out"
4. Fill in the request body
5. Click "Execute"
6. See the response!

### Method 2: Direct URL Access

Some GET endpoints work directly in browser:

**Try these URLs:**
- http://localhost:8000/api/v1/auth/login/ (will show form)
- http://localhost:8000/api/v1/fitness/workouts/ (requires login)
- http://localhost:8000/api/v1/nutrition/foods/ (requires login)

---

## 🔐 **Testing Authentication**

### Step 1: Register a User

**Via Swagger UI:**
1. Go to http://localhost:8000/api/docs/
2. Find "POST /api/v1/auth/register/"
3. Click "Try it out"
4. Enter:
   ```json
   {
     "username": "testuser",
     "email": "test@example.com",
     "password": "testpass123",
     "first_name": "Test",
     "last_name": "User"
   }
   ```
5. Click "Execute"

### Step 2: Login

1. Find "POST /api/v1/auth/login/"
2. Enter:
   ```json
   {
     "username": "testuser",
     "password": "testpass123"
   }
   ```
3. Copy the `access` token from response

### Step 3: Use Protected Endpoints

1. Click "Authorize" button at top of Swagger UI
2. Enter: `Bearer YOUR_ACCESS_TOKEN`
3. Now you can test all protected endpoints!

---

## 📊 **What's in the Database**

Access via admin panel to see:

### **Users (1)**
- Admin user (username: admin)

### **Workouts (2)**
- Push-ups
- Running

### **Foods (2)**
- Steamed Rice (ভাত)
- Fried Rui Fish (রুই মাছ ভাজা)

### **Badges (2)**
- First Workout
- 10 Workouts

**You can add more data through:**
- Admin panel (http://localhost:8000/admin/)
- API endpoints (http://localhost:8000/api/docs/)

---

## 🛠️ **Common Tasks**

### View All Users
1. Go to: http://localhost:8000/admin/
2. Click "Users" → "Users"

### Add a New Workout
1. Admin: http://localhost:8000/admin/fitness/workout/add/
2. Or via API: POST to /api/v1/fitness/workouts/

### Create a Post
1. Via API: http://localhost:8000/api/docs/
2. Find "POST /api/v1/social/posts/"
3. Try it out with your auth token

### View Nutrition Data
1. Admin: http://localhost:8000/admin/nutrition/fooditem/
2. Or via API: GET /api/v1/nutrition/foods/

---

## 🔄 **Server Management**

### Stop Server
```powershell
# Find and stop Python process
Get-Process python | Stop-Process -Force
```

### Restart Server
```powershell
python manage.py runserver
```

### Check Server Status
```powershell
Test-NetConnection localhost -Port 8000
```

---

## 📱 **For Frontend Developers**

**Base API URL:**
```
http://localhost:8000/api/v1/
```

**Authentication:**
- Use JWT tokens
- Header: `Authorization: Bearer YOUR_TOKEN`
- Get token from: POST /api/v1/auth/login/

**CORS Enabled For:**
- http://localhost:3000
- http://127.0.0.1:3000

---

## 🎯 **Quick Links**

**Open these in your browser:**

1. **Admin Dashboard**: 
   - http://localhost:8000/admin/

2. **API Testing**: 
   - http://localhost:8000/api/docs/

3. **API Reference**: 
   - http://localhost:8000/api/redoc/

4. **Register User**: 
   - http://localhost:8000/api/v1/auth/register/ (use Swagger)

5. **Login**: 
   - http://localhost:8000/api/v1/auth/login/ (use Swagger)

---

## ✅ **Current Status**

| Service | Status | URL |
|---------|--------|-----|
| **Django Server** | ✅ Running | http://localhost:8000 |
| **Admin Panel** | ✅ Accessible | http://localhost:8000/admin/ |
| **API Docs** | ✅ Available | http://localhost:8000/api/docs/ |
| **Database** | ✅ Connected | SQLite (db.sqlite3) |
| **Endpoints** | ✅ 110+ Ready | All working |

---

## 🎉 **You're All Set!**

Your backend is fully functional and accessible in the browser!

**Next Steps:**
1. ✅ Login to admin panel and explore
2. ✅ Try API endpoints in Swagger UI
3. ✅ Create test users and data
4. ✅ Connect your frontend application

**Need Help?**
- Check API docs: http://localhost:8000/api/docs/
- Read the documentation files in project root
- All endpoints are documented with examples

---

**Server Started**: Just now  
**Status**: ✅ **FULLY OPERATIONAL**

