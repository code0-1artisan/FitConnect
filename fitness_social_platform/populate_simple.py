"""
Simplified Database Population Script for FitConnect
Creates users, posts, and workouts for testing the admin dashboard
Run with: python populate_simple.py
"""

import os
import django
import random
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.social.models import Post
from apps.fitness.models import ActivityLog
from django.utils import timezone

User = get_user_model()

def create_users(count=25):
    """Create sample users"""
    print(f"Creating {count} sample users...")
    
    # Create admin user if not exists
    if not User.objects.filter(email='admin@fitconnect.com').exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@fitconnect.com',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print(f"✓ Created admin user: {admin.email}")
    
    # Sample names
    first_names = ['John', 'Jane', 'Mike', 'Sarah', 'David', 'Emma', 'Chris', 'Lisa', 'Tom', 'Anna', 'Alex', 'Maria']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
    
    users_created = 0
    for i in range(count):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        username = f"{first_name.lower()}{last_name.lower()}{i}"
        email = f"{username}@example.com"
        
        if not User.objects.filter(email=email).exists():
            user = User.objects.create_user(
                username=username,
                email=email,
                password='password123',
                first_name=first_name,
                last_name=last_name,
                is_verified=True
            )
            
            # Set random last login (within last 60 days)
            days_ago = random.randint(0, 60)
            user.last_login = timezone.now() - timedelta(days=days_ago)
            user.save()
            
            users_created += 1
    
    print(f"✓ Created {users_created} new users")
    return User.objects.all()

def create_posts(users, count=75):
    """Create sample social posts"""
    print(f"Creating {count} sample posts...")
    
    post_contents = [
        "Just finished an amazing workout! 💪",
        "New personal record on bench press today!",
        "Loving this healthy lifestyle journey",
        "Anyone want to be workout buddies?",
        "Meal prep Sunday! 🥗",
        "5K run completed! Feeling great!",
        "Yoga session was so relaxing today",
        "Hit my weight loss goal! 🎉",
        "Looking for nutrition advice",
        "Joined a new gym today, excited!",
        "Morning run was refreshing!",
        "Trying out a new fitness class",
        "Consistency is key! Day 30 ✅",
        "Feeling stronger every day",
        "Rest day is important too!",
    ]
    
    posts_created = 0
    for i in range(count):
        user = random.choice(users)
        content = random.choice(post_contents)
        
        # Create post with random date (last 45 days)
        days_ago = random.randint(0, 45)
        
        post = Post.objects.create(
            author=user,
            content_text=content,
            post_type='text'
        )
        
        # Update created_at to simulate older posts
        post.created_at = timezone.now() - timedelta(days=days_ago)
        post.save()
        
        posts_created += 1
    
    print(f"✓ Created {posts_created} posts")

def create_workouts(users, count=150):
    """Create sample workout logs"""
    print(f"Creating {count} sample workouts...")
    
    activity_types = ['running', 'cycling', 'swimming', 'walking', 'workout', 'yoga', 'strength']
    
    workouts_created = 0
    for i in range(count):
        user = random.choice(users)
        activity_type = random.choice(activity_types)
        
        # Random workout data
        duration = random.randint(15, 120)  # minutes
        calories = random.randint(100, 800)
        distance = round(random.uniform(1, 15), 2) if activity_type in ['running', 'cycling', 'walking'] else None
        
        # Create workout with random datetime (last 60 days)
        days_ago = random.randint(0, 60)
        hours = random.randint(6, 20)  # Between 6 AM and 8 PM
        date_time = timezone.now() - timedelta(days=days_ago, hours=timezone.now().hour-hours)
        
        workout = ActivityLog.objects.create(
            user=user,
            activity_type=activity_type,
            date_time=date_time,
            duration_minutes=duration,
            calories_burned=calories,
            distance_km=distance,
            notes=f"Great {activity_type} session!"
        )
        workouts_created += 1
    
    print(f"✓ Created {workouts_created} workouts")

def main():
    """Main function to populate database"""
    print("\n" + "="*70)
    print("FitConnect Database Population Script (Simplified)")
    print("="*70 + "\n")
    
    # Create data
    users = create_users(25)
    create_posts(users, 75)
    create_workouts(users, 150)
    
    # Print summary
    print("\n" + "="*70)
    print("Database Population Complete!")
    print("="*70)
    print(f"✓ Total Users: {User.objects.count()}")
    print(f"✓ Total Posts: {Post.objects.count()}")
    print(f"✓ Total Workouts: {ActivityLog.objects.count()}")
    print("\n" + "-"*70)
    print("Admin Credentials:")
    print("  Email: admin@fitconnect.com")
    print("  Password: admin123")
    print("-"*70)
    print("\nYou can now access the admin dashboard at:")
    print("  http://localhost:3000/admin")
    print("\nThe dashboard will show REAL DATA from your database!")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()
