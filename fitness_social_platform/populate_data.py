"""
Database Population Script for FitConnect
Creates sample data for testing the admin dashboard
Run with: python populate_data.py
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
from apps.nutrition.models import FoodLog, FoodItem
from django.utils import timezone

User = get_user_model()

def create_users(count=20):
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
    first_names = ['John', 'Jane', 'Mike', 'Sarah', 'David', 'Emma', 'Chris', 'Lisa', 'Tom', 'Anna']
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

def create_posts(users, count=50):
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
    ]
    
    posts_created = 0
    for i in range(count):
        user = random.choice(users)
        content = random.choice(post_contents)
        
        # Create post with random date (last 30 days)
        days_ago = random.randint(0, 30)
        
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

def create_workouts(users, count=100):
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
        distance = random.uniform(1, 15) if activity_type in ['running', 'cycling', 'walking'] else None
        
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

def create_meals(users, count=150):
    """Create sample meal logs"""
    print(f"Creating sample meals...")
    
    # First, create some FoodItems if they don't exist
    food_items_data = [
        {'name': 'Oatmeal with berries', 'calories': 350, 'protein_g': 12, 'carbs_g': 58, 'fat_g': 8},
        {'name': 'Chicken salad', 'calories': 420, 'protein_g': 35, 'carbs_g': 25, 'fat_g': 18},
        {'name': 'Grilled salmon', 'calories': 380, 'protein_g': 40, 'carbs_g': 5, 'fat_g': 22},
        {'name': 'Greek yogurt', 'calories': 150, 'protein_g': 15, 'carbs_g': 12, 'fat_g': 4},
        {'name': 'Protein shake', 'calories': 250, 'protein_g': 30, 'carbs_g': 20, 'fat_g': 5},
        {'name': 'Brown rice bowl', 'calories': 450, 'protein_g': 18, 'carbs_g': 72, 'fat_g': 10},
        {'name': 'Vegetable stir-fry', 'calories': 320, 'protein_g': 12, 'carbs_g': 45, 'fat_g': 12},
        {'name': 'Fruit smoothie', 'calories': 280, 'protein_g': 8, 'carbs_g': 52, 'fat_g': 6},
        {'name': 'Whole wheat pasta', 'calories': 480, 'protein_g': 20, 'carbs_g': 78, 'fat_g': 12},
        {'name': 'Avocado toast', 'calories': 340, 'protein_g': 12, 'carbs_g': 38, 'fat_g': 18},
    ]
    
    food_items = []
    for item_data in food_items_data:
        food_item, created = FoodItem.objects.get_or_create(
            name=item_data['name'],
            defaults={
                'calories': item_data['calories'],
                'protein_g': item_data['protein_g'],
                'carbs_g': item_data['carbs_g'],
                'fat_g': item_data['fat_g'],
                'serving_size': '1 serving',
                'serving_unit': 'serving'
            }
        )
        food_items.append(food_item)
    
    print(f"✓ Created/verified {len(food_items)} food items")
    
    meal_types = ['breakfast', 'lunch', 'dinner', 'snacks']
    
    meals_created = 0
    for i in range(count):
        user = random.choice(users)
        meal_type = random.choice(meal_types)
        food_item = random.choice(food_items)
        quantity = round(random.uniform(0.5, 2.0), 1)
        
        # Create meal with random date (last 30 days)
        days_ago = random.randint(0, 30)
        log_date = timezone.now().date() - timedelta(days=days_ago)
        
        meal = FoodLog.objects.create(
            user=user,
            food_item=food_item,
            quantity=quantity,
            meal_type=meal_type,
            log_date=log_date
        )
        meals_created += 1
    
    print(f"✓ Created {meals_created} meal logs")

def main():
    """Main function to populate database"""
    print("\n" + "="*60)
    print("FitConnect Database Population Script")
    print("="*60 + "\n")
    
    # Create data
    users = create_users(20)
    create_posts(users, 50)
    create_workouts(users, 100)
    create_meals(users, 150)
    
    # Print summary
    print("\n" + "="*60)
    print("Database Population Complete!")
    print("="*60)
    print(f"Total Users: {User.objects.count()}")
    print(f"Total Posts: {Post.objects.count()}")
    print(f"Total Workouts: {ActivityLog.objects.count()}")
    print(f"Total Meals: {FoodLog.objects.count()}")
    print("\nAdmin Credentials:")
    print("  Email: admin@fitconnect.com")
    print("  Password: admin123")
    print("\nYou can now access the admin dashboard with real data!")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
