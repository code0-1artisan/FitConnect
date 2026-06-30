# FitConnect - Social Fitness Platform

<div align="center">

**A comprehensive social fitness platform connecting users with experts, communities, and powerful tracking tools for fitness and nutrition.**

[![Django](https://img.shields.io/badge/Django-4.2+-green.svg)](https://www.djangoproject.com/)
[![React](https://img.shields.io/badge/React-18.2+-blue.svg)](https://reactjs.org/)
[![Python](https://img.shields.io/badge/Python-3.9+-yellow.svg)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-16+-brightgreen.svg)](https://nodejs.org/)

</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Default Credentials](#default-credentials)
- [Key Features Guide](#key-features-guide)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## 🎯 Overview

**FitConnect** is a full-stack social fitness platform designed to help users achieve their health and fitness goals through community engagement, expert guidance, and comprehensive tracking tools. The platform combines social networking features with fitness tracking, nutrition management, gamification, and AI-powered recommendations.

### Key Highlights

- 🏋️ **Fitness Tracking**: Log workouts, track progress, integrate with Strava/Fitbit
- 🥗 **Nutrition Management**: Track meals, calories, macros with detailed food database
- 👥 **Social Features**: Connect with friends, share progress, join communities
- 🎓 **Expert System**: Connect with certified trainers and nutritionists
- 🏆 **Gamification**: Earn badges, points, and compete on leaderboards
- 🤖 **AI Integration**: Get personalized recommendations powered by Google Gemini
- 📊 **Analytics Dashboard**: Visualize your fitness journey with charts and insights
- 🔔 **Real-time Notifications**: Stay updated on activities and interactions

---

## ✨ Features

### User Management
- ✅ Email-based authentication with JWT tokens
- ✅ Email verification and password reset
- ✅ Comprehensive user profiles with privacy settings
- ✅ Profile customization (bio, photos, fitness goals)
- ✅ BMI and BMR calculations

### Social Networking
- ✅ Friend system (send/accept/reject requests)
- ✅ Social feed with posts (text, images, workout shares)
- ✅ Like, comment, and share functionality
- ✅ User mentions and hashtags
- ✅ Privacy controls (public, friends-only, private)

### Fitness Tracking
- ✅ Activity logging (running, cycling, swimming, strength training, etc.)
- ✅ Workout history and statistics
- ✅ Progress tracking (weight, measurements)
- ✅ Strava and Fitbit integration
- ✅ Activity streak tracking
- ✅ Personal records and achievements

### Nutrition
- ✅ Food logging with comprehensive food database
- ✅ Meal categorization (breakfast, lunch, dinner, snacks)
- ✅ Calorie and macro tracking (protein, carbs, fats)
- ✅ Daily nutrition goals and progress
- ✅ Nutrition insights and recommendations

### Community
- ✅ Create and join fitness communities
- ✅ Community discussions and posts
- ✅ Event creation and participation
- ✅ Community leaderboards
- ✅ Moderation tools for community admins

### Expert System
- ✅ Expert profiles (trainers, nutritionists, coaches)
- ✅ Expert verification and certification display
- ✅ Consultation booking system
- ✅ Expert reviews and ratings
- ✅ Direct messaging with experts
- ✅ Expert content and tips

### Gamification
- ✅ Achievement badges (workout milestones, streaks, goals)
- ✅ Points system for activities
- ✅ Global and friend leaderboards
- ✅ Challenge system
- ✅ Progress levels and ranks

### AI Features
- ✅ Personalized workout recommendations
- ✅ Nutrition advice based on goals
- ✅ AI-powered insights and tips
- ✅ Smart goal suggestions
- ✅ Powered by Google Gemini API

### Notifications
- ✅ Real-time notification system
- ✅ Friend requests, likes, comments
- ✅ Achievement unlocks
- ✅ Expert responses
- ✅ Community updates
- ✅ Email and in-app notifications

### Admin Dashboard
- ✅ User management and analytics
- ✅ Content moderation
- ✅ Platform statistics and insights
- ✅ Expert verification management
- ✅ System health monitoring

---

## 🛠 Tech Stack

### Backend
- **Framework**: Django 4.2+ with Django REST Framework
- **Authentication**: JWT (Simple JWT)
- **Database**: MySQL (production) / SQLite (development)
- **API Documentation**: Swagger/OpenAPI (drf-yasg)
- **Image Processing**: Pillow
- **Environment Management**: python-decouple
- **CORS**: django-cors-headers

### Frontend
- **Framework**: React 18.2+
- **Routing**: React Router DOM v6
- **HTTP Client**: Axios
- **UI Framework**: React Bootstrap + Bootstrap 5
- **Charts**: Chart.js with react-chartjs-2
- **Forms**: Formik + Yup validation
- **Icons**: Font Awesome 6
- **State Management**: React Context API
- **Data Fetching**: React Query

### External Integrations
- **AI**: Google Gemini API
- **Fitness Trackers**: Strava API, Fitbit API
- **Email**: SMTP (Gmail/custom)

---

## 📁 Project Structure

```
project_implementation/
├── fitness_social_platform/          # Django Backend
│   ├── apps/                         # Django Applications
│   │   ├── users/                    # User authentication & profiles
│   │   ├── social/                   # Social features (posts, friends)
│   │   ├── fitness/                  # Fitness tracking & activities
│   │   ├── nutrition/                # Nutrition & meal tracking
│   │   ├── community/                # Communities & groups
│   │   ├── experts/                  # Expert system & consultations
│   │   ├── gamification/             # Badges, points, leaderboards
│   │   ├── notifications/            # Notification system
│   │   └── ai/                       # AI recommendations
│   ├── config/                       # Django settings & configuration
│   │   ├── settings.py               # Main settings file
│   │   ├── urls.py                   # URL routing
│   │   └── wsgi.py                   # WSGI configuration
│   ├── media/                        # User uploaded files
│   ├── static/                       # Static files
│   ├── .env                          # Environment variables
│   ├── manage.py                     # Django management script
│   ├── requirements.txt              # Python dependencies
│   └── populate_data.py              # Sample data generator
│
├── fitconnect-frontend/              # React Frontend
│   ├── public/                       # Public assets
│   ├── src/
│   │   ├── components/               # Reusable React components
│   │   │   ├── admin/                # Admin dashboard components
│   │   │   ├── auth/                 # Authentication components
│   │   │   ├── common/               # Shared components (Navbar, Footer)
│   │   │   ├── community/            # Community components
│   │   │   ├── fitness/              # Fitness tracking components
│   │   │   ├── nutrition/            # Nutrition components
│   │   │   ├── profile/              # Profile components
│   │   │   └── social/               # Social feed components
│   │   ├── context/                  # React Context providers
│   │   │   ├── AuthContext.jsx       # Authentication state
│   │   │   ├── ThemeContext.jsx      # Theme management
│   │   │   └── AdminContext.jsx      # Admin state
│   │   ├── pages/                    # Page components
│   │   │   ├── HomePage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── FitnessPage.jsx
│   │   │   ├── NutritionPage.jsx
│   │   │   ├── CommunityPage.jsx
│   │   │   ├── ExpertsPage.jsx
│   │   │   ├── GamificationPage.jsx
│   │   │   └── AdminDashboard.jsx
│   │   ├── services/                 # API service modules
│   │   ├── utils/                    # Utility functions
│   │   ├── App.jsx                   # Main App component
│   │   └── index.js                  # Entry point
│   ├── .env                          # Frontend environment variables
│   ├── package.json                  # Node dependencies
│   └── README.md                     # Frontend documentation
│
└── README.md                         # This file
```

---

## 📦 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.9+** - [Download](https://www.python.org/downloads/)
- **Node.js 16+** and npm - [Download](https://nodejs.org/)
- **MySQL 8.0+** (optional, SQLite works for development) - [Download](https://dev.mysql.com/downloads/)
- **Git** - [Download](https://git-scm.com/downloads)

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd project_implementation
```

### 2. Backend Setup

#### Create Virtual Environment

```bash
cd fitness_social_platform

# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### Install Dependencies

```bash
pip install -r requirements.txt
```

#### Configure Environment Variables

Create a `.env` file in the `fitness_social_platform` directory:

```env
# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=127.0.0.1,localhost

# Database (SQLite for development)
USE_SQLITE=True

# Or use MySQL (comment out USE_SQLITE if using MySQL)
# DB_NAME=fitconnect_db
# DB_USER=root
# DB_PASSWORD=your_password
# DB_HOST=localhost
# DB_PORT=3306

# Frontend URL
FRONTEND_URL=http://localhost:3000
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Email Configuration (optional)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
# EMAIL_HOST=smtp.gmail.com
# EMAIL_PORT=587
# EMAIL_USE_TLS=True
# EMAIL_HOST_USER=your-email@gmail.com
# EMAIL_HOST_PASSWORD=your-app-password
# DEFAULT_FROM_EMAIL=noreply@fitconnect.com

# Google Gemini AI (optional)
GEMINI_API_KEY=your-gemini-api-key

# Strava Integration (optional)
STRAVA_CLIENT_ID=your-strava-client-id
STRAVA_CLIENT_SECRET=your-strava-client-secret

# Fitbit Integration (optional)
FITBIT_CLIENT_ID=your-fitbit-client-id
FITBIT_CLIENT_SECRET=your-fitbit-client-secret
```

#### Run Migrations

```bash
python manage.py migrate
```

#### Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

#### (Optional) Populate Sample Data

```bash
python populate_data.py
```

This creates sample users, posts, workouts, and meals for testing.

### 3. Frontend Setup

Open a new terminal window:

```bash
cd fitconnect-frontend
npm install
```

#### Configure Frontend Environment

Create a `.env` file in the `fitconnect-frontend` directory:

```env
REACT_APP_API_URL=http://localhost:8000/api/v1
```

---

## ▶️ Running the Application

### Start Backend Server

```bash
cd fitness_social_platform
python manage.py runserver 0.0.0.0:8000
```

Backend will be available at: **http://localhost:8000**

### Start Frontend Development Server

In a new terminal:

```bash
cd fitconnect-frontend
npm start
```

Frontend will be available at: **http://localhost:3000**

The application should automatically open in your default browser.

---

## 📚 API Documentation

Once the backend is running, you can access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **Django Admin**: http://localhost:8000/admin/

### API Endpoints Overview

```
Authentication:
POST   /api/v1/auth/register/              - User registration
POST   /api/v1/auth/login/                 - User login
POST   /api/v1/auth/token/refresh/         - Refresh JWT token
POST   /api/v1/auth/logout/                - User logout
POST   /api/v1/auth/password-reset/        - Request password reset
POST   /api/v1/auth/verify-email/          - Verify email

Users & Profiles:
GET    /api/v1/users/profile/              - Get current user profile
PUT    /api/v1/users/profile/              - Update profile
GET    /api/v1/users/{username}/           - Get user by username

Social:
GET    /api/v1/social/posts/               - List posts
POST   /api/v1/social/posts/               - Create post
GET    /api/v1/social/friends/             - List friends
POST   /api/v1/social/friend-requests/     - Send friend request

Fitness:
GET    /api/v1/fitness/activities/         - List activities
POST   /api/v1/fitness/activities/         - Log activity
GET    /api/v1/fitness/stats/              - Get fitness statistics

Nutrition:
GET    /api/v1/nutrition/food-logs/        - List food logs
POST   /api/v1/nutrition/food-logs/        - Log food
GET    /api/v1/nutrition/daily-summary/    - Get daily nutrition summary

Community:
GET    /api/v1/community/communities/      - List communities
POST   /api/v1/community/communities/      - Create community
POST   /api/v1/community/{id}/join/        - Join community

Experts:
GET    /api/v1/experts/                    - List experts
POST   /api/v1/experts/consultations/      - Book consultation
GET    /api/v1/experts/{id}/reviews/       - Get expert reviews

Gamification:
GET    /api/v1/gamification/badges/        - List user badges
GET    /api/v1/gamification/leaderboard/   - Get leaderboard
GET    /api/v1/gamification/achievements/  - List achievements

Notifications:
GET    /api/v1/notifications/              - List notifications
PUT    /api/v1/notifications/{id}/read/    - Mark as read

AI:
POST   /api/v1/ai/recommendations/         - Get AI recommendations
POST   /api/v1/ai/workout-plan/            - Generate workout plan
```

---

## 🔑 Default Credentials

### Admin Account (if using populate_data.py)

- **Email**: admin@fitconnect.com
- **Password**: admin123

### Sample User Accounts

After running `populate_data.py`, you'll have 20 sample users with credentials:
- **Email**: `{firstname}{lastname}{number}@example.com`
- **Password**: password123

Example: `johndoe0@example.com` / `password123`

---

## 🎮 Key Features Guide

### For Regular Users

1. **Getting Started**
   - Register a new account
   - Verify your email (check console if using console email backend)
   - Complete your profile with fitness goals and personal info

2. **Track Your Fitness**
   - Log workouts from the Fitness page
   - View your activity history and statistics
   - Connect Strava or Fitbit for automatic tracking

3. **Manage Nutrition**
   - Log meals and track calories
   - Monitor macros (protein, carbs, fats)
   - Set daily nutrition goals

4. **Connect Socially**
   - Add friends and build your network
   - Share your progress and achievements
   - Like and comment on posts

5. **Join Communities**
   - Find communities matching your interests
   - Participate in discussions
   - Join community challenges

6. **Earn Achievements**
   - Complete workouts to earn badges
   - Maintain streaks for bonus points
   - Compete on leaderboards

7. **Get Expert Help**
   - Browse certified trainers and nutritionists
   - Book consultations
   - Get personalized advice

8. **AI Recommendations**
   - Receive personalized workout suggestions
   - Get nutrition advice based on your goals
   - Access AI-powered insights

### For Experts

1. **Expert Dashboard**
   - Access at `/expert-dashboard`
   - Manage consultations and clients
   - Share expert content

2. **Provide Services**
   - Set availability and pricing
   - Respond to consultation requests
   - Build your reputation through reviews

### For Administrators

1. **Admin Dashboard**
   - Access at `/admin` (frontend) or `/admin/` (Django admin)
   - View platform statistics
   - Manage users and content
   - Verify expert accounts
   - Monitor system health

---

## 🔧 Development

### Backend Development

#### Run Tests
```bash
cd fitness_social_platform
python manage.py test
```

#### Create New App
```bash
python manage.py startapp app_name
```

#### Make Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

#### Collect Static Files
```bash
python manage.py collectstatic
```

### Frontend Development

#### Run Tests
```bash
cd fitconnect-frontend
npm test
```

#### Build for Production
```bash
npm run build
```

#### Lint Code
```bash
npm run lint
```

### Code Structure Best Practices

- **Backend**: Follow Django conventions, use class-based views, keep serializers clean
- **Frontend**: Use functional components with hooks, maintain component reusability
- **API**: RESTful design, proper HTTP status codes, comprehensive error handling
- **Security**: Never commit `.env` files, use environment variables for secrets

---

## 🐛 Troubleshooting

### Backend Issues

**Database Connection Error**
- Ensure MySQL is running (if using MySQL)
- Check database credentials in `.env`
- Try using SQLite: set `USE_SQLITE=True` in `.env`

**Module Not Found Error**
- Activate virtual environment: `.\venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
- Reinstall dependencies: `pip install -r requirements.txt`

**Migration Errors**
- Delete `db.sqlite3` and migration files (except `__init__.py`)
- Run `python manage.py makemigrations` then `python manage.py migrate`

### Frontend Issues

**npm Install Fails**
- Clear npm cache: `npm cache clean --force`
- Delete `node_modules` and `package-lock.json`
- Run `npm install` again

**API Connection Error**
- Verify backend is running on port 8000
- Check `REACT_APP_API_URL` in frontend `.env`
- Ensure CORS is properly configured in backend

**Build Errors**
- Clear build cache: `npm run build -- --reset-cache`
- Check for console errors in browser developer tools

### Common Issues

**CORS Errors**
- Add frontend URL to `CORS_ALLOWED_ORIGINS` in backend `.env`
- Restart backend server after changing `.env`

**Authentication Issues**
- Clear browser local storage
- Check JWT token expiration settings
- Verify user is verified: check `is_verified` field

**File Upload Issues**
- Ensure `MEDIA_ROOT` directory exists and is writable
- Check file size limits in Django settings
- Verify Pillow is installed for image processing

---

## 📄 License

This project was created for Academic Defence 2024.

---

## 🤝 Contributing

This is an academic project. For any questions or suggestions, please contact the development team.

---

## 📞 Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review API documentation at http://localhost:8000/api/docs/
3. Check Django admin logs at http://localhost:8000/admin/

---

<div align="center">

**Built with ❤️ using Django & React**

*FitConnect - Your Fitness Journey, Connected*

</div>
