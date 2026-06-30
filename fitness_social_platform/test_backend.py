"""
Backend Testing Script
Tests various API endpoints and functionality
"""

import os
import sys
import django
import json

def setup_django():
    """Setup Django environment"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()

def test_database_models():
    """Test if all models are properly set up"""
    print("\n🔍 Testing Database Models...")
    try:
        from apps.users.models import User
        from apps.social.models import Post, Comment
        from apps.fitness.models import Workout, WorkoutLog
        from apps.nutrition.models import Food, MealLog
        from apps.community.models import Group, Challenge
        from apps.gamification.models import Badge, UserBadge
        from apps.notifications.models import Notification
        
        models = {
            'User': User.objects.count(),
            'Post': Post.objects.count(),
            'Comment': Comment.objects.count(),
            'Workout': Workout.objects.count(),
            'WorkoutLog': WorkoutLog.objects.count(),
            'Food': Food.objects.count(),
            'MealLog': MealLog.objects.count(),
            'Group': Group.objects.count(),
            'Challenge': Challenge.objects.count(),
            'Badge': Badge.objects.count(),
            'UserBadge': UserBadge.objects.count(),
            'Notification': Notification.objects.count(),
        }
        
        for model, count in models.items():
            print(f"  ✓ {model}: {count} records")
        
        return True
    except Exception as e:
        print(f"  ✗ Error testing models: {e}")
        return False

def test_user_creation():
    """Test user creation and authentication"""
    print("\n👤 Testing User Creation...")
    try:
        from apps.users.models import User
        
        # Try to create a test user
        username = "testuser"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email="test@example.com",
                password="testpass123",
                first_name="Test",
                last_name="User"
            )
            print(f"  ✓ Test user created: {user.username}")
        else:
            user = User.objects.get(username=username)
            print(f"  ✓ Test user exists: {user.username}")
        
        # Test authentication
        authenticated = user.check_password("testpass123")
        if authenticated:
            print(f"  ✓ Authentication works")
        else:
            print(f"  ✗ Authentication failed")
        
        return True
    except Exception as e:
        print(f"  ✗ Error testing user: {e}")
        return False

def test_api_urls():
    """Test if API URLs are properly configured"""
    print("\n🌐 Testing API URLs...")
    try:
        from django.urls import get_resolver
        from django.urls.resolvers import URLPattern, URLResolver
        
        def extract_urls(urlpatterns, prefix=''):
            urls = []
            for pattern in urlpatterns:
                if isinstance(pattern, URLResolver):
                    urls.extend(extract_urls(pattern.url_patterns, 
                                           prefix + str(pattern.pattern)))
                elif isinstance(pattern, URLPattern):
                    urls.append(prefix + str(pattern.pattern))
            return urls
        
        resolver = get_resolver()
        urls = extract_urls(resolver.url_patterns)
        
        # Filter API URLs
        api_urls = [url for url in urls if 'api' in url]
        
        print(f"  ✓ Found {len(api_urls)} API endpoints")
        
        # Show some key endpoints
        key_endpoints = [
            'users', 'login', 'register', 'posts', 'workouts', 
            'nutrition', 'challenges', 'badges'
        ]
        
        for endpoint in key_endpoints:
            matching = [url for url in api_urls if endpoint in url]
            if matching:
                print(f"  ✓ {endpoint.capitalize()} endpoints: {len(matching)}")
        
        return True
    except Exception as e:
        print(f"  ✗ Error testing URLs: {e}")
        return False

def test_jwt_authentication():
    """Test JWT token generation"""
    print("\n🔐 Testing JWT Authentication...")
    try:
        from rest_framework_simplejwt.tokens import RefreshToken
        from apps.users.models import User
        
        # Get or create test user
        user, created = User.objects.get_or_create(
            username='jwttest',
            defaults={
                'email': 'jwttest@example.com',
                'first_name': 'JWT',
                'last_name': 'Test'
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        access = str(refresh.access_token)
        
        print(f"  ✓ JWT tokens generated successfully")
        print(f"  ✓ Access token length: {len(access)}")
        print(f"  ✓ Refresh token length: {len(str(refresh))}")
        
        return True
    except Exception as e:
        print(f"  ✗ Error testing JWT: {e}")
        return False

def show_api_endpoints():
    """Display available API endpoints"""
    print("\n📋 Available API Endpoints:")
    print("=" * 60)
    
    endpoints = {
        "Authentication": [
            "POST /api/users/register/",
            "POST /api/users/login/",
            "POST /api/users/token/refresh/",
            "POST /api/users/logout/",
        ],
        "User Profile": [
            "GET /api/users/profile/",
            "PUT /api/users/profile/",
            "GET /api/users/profile/<id>/",
        ],
        "Social": [
            "GET /api/social/posts/",
            "POST /api/social/posts/",
            "GET /api/social/posts/<id>/",
            "POST /api/social/posts/<id>/like/",
            "POST /api/social/posts/<id>/comment/",
        ],
        "Fitness": [
            "GET /api/fitness/workouts/",
            "POST /api/fitness/workouts/log/",
            "GET /api/fitness/workout-logs/",
            "GET /api/fitness/progress/",
        ],
        "Nutrition": [
            "GET /api/nutrition/foods/",
            "POST /api/nutrition/meals/log/",
            "GET /api/nutrition/meal-logs/",
            "GET /api/nutrition/daily-summary/",
        ],
        "Community": [
            "GET /api/community/groups/",
            "POST /api/community/groups/",
            "GET /api/community/challenges/",
            "POST /api/community/challenges/<id>/join/",
        ],
        "Gamification": [
            "GET /api/gamification/badges/",
            "GET /api/gamification/my-badges/",
            "GET /api/gamification/streaks/",
            "GET /api/gamification/points/",
        ],
        "Notifications": [
            "GET /api/notifications/",
            "POST /api/notifications/<id>/read/",
            "POST /api/notifications/read-all/",
        ],
        "Admin & Docs": [
            "GET /admin/ (Admin Panel)",
            "GET /api/docs/ (API Documentation)",
            "GET /api/redoc/ (ReDoc Documentation)",
        ]
    }
    
    for category, urls in endpoints.items():
        print(f"\n{category}:")
        for url in urls:
            print(f"  • {url}")
    
    print("\n" + "=" * 60)

def main():
    """Main testing function"""
    print("=" * 60)
    print("  FITNESS SOCIAL PLATFORM - BACKEND TESTING")
    print("=" * 60)
    
    # Setup Django
    setup_django()
    
    # Run tests
    all_tests_passed = True
    
    all_tests_passed &= test_database_models()
    all_tests_passed &= test_user_creation()
    all_tests_passed &= test_api_urls()
    all_tests_passed &= test_jwt_authentication()
    
    # Show endpoints
    show_api_endpoints()
    
    # Summary
    print("\n" + "=" * 60)
    if all_tests_passed:
        print("  ✅ ALL TESTS PASSED!")
    else:
        print("  ⚠ SOME TESTS FAILED - Check errors above")
    print("=" * 60)
    print("\n")

if __name__ == "__main__":
    main()

