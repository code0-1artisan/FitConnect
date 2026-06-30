"""
Database Setup Script for Fitness Social Platform
This script helps set up the database and initial configuration
"""

import os
import sys
import django

def setup_django():
    """Setup Django environment"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()

def check_database_connection():
    """Check if database connection is working"""
    from django.db import connection
    try:
        cursor = connection.cursor()
        print("✓ Database connection successful!")
        return True
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False

def run_migrations():
    """Run database migrations"""
    from django.core.management import call_command
    try:
        print("\n📦 Running migrations...")
        call_command('makemigrations')
        call_command('migrate')
        print("✓ Migrations completed successfully!")
        return True
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        return False

def create_superuser():
    """Create a superuser if it doesn't exist"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    username = "admin"
    email = "admin@fitconnect.com"
    password = "admin123"
    
    if not User.objects.filter(username=username).exists():
        try:
            admin_user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                first_name="Admin",
                last_name="User"
            )
            # Auto-verify admin users (skip email verification)
            admin_user.is_verified = True
            admin_user.save()
            
            # Also verify the user profile
            if hasattr(admin_user, 'profile'):
                admin_user.profile.is_verified = True
                admin_user.profile.save()
            
            print(f"\n✓ Superuser created successfully!")
            print(f"  Username: {username}")
            print(f"  Password: {password}")
            print(f"  Email: {email}")
            print(f"  Status: Auto-verified (no email verification required)")
            return True
        except Exception as e:
            print(f"✗ Failed to create superuser: {e}")
            return False
    else:
        # Admin user exists - ensure it's verified
        existing_admin = User.objects.get(username=username)
        if not existing_admin.is_verified:
            existing_admin.is_verified = True
            existing_admin.save()
            if hasattr(existing_admin, 'profile'):
                existing_admin.profile.is_verified = True
                existing_admin.profile.save()
            print(f"\n✓ Superuser already exists (username: {username})")
            print(f"  Status: Auto-verified (email verification skipped)")
        else:
            print(f"\n✓ Superuser already exists (username: {username})")
            print(f"  Status: Already verified")
        return True

def seed_initial_data():
    """Seed initial data"""
    from django.core.management import call_command
    try:
        print("\n🌱 Seeding initial data...")
        
        # Seed badges
        try:
            call_command('seed_badges')
            print("  ✓ Badges seeded")
        except Exception as e:
            print(f"  ⚠ Badges seeding skipped: {e}")
        
        # Seed workouts
        try:
            call_command('seed_workouts')
            print("  ✓ Workouts seeded")
        except Exception as e:
            print(f"  ⚠ Workouts seeding skipped: {e}")
        
        # Seed foods
        try:
            call_command('seed_foods')
            print("  ✓ Foods seeded")
        except Exception as e:
            print(f"  ⚠ Foods seeding skipped: {e}")
        
        return True
    except Exception as e:
        print(f"✗ Data seeding failed: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("  FITNESS SOCIAL PLATFORM - DATABASE SETUP")
    print("=" * 60)
    
    # Setup Django
    print("\n🔧 Setting up Django environment...")
    setup_django()
    
    # Check database connection
    if not check_database_connection():
        print("\n⚠ Please check your database configuration in .env file")
        sys.exit(1)
    
    # Run migrations
    if not run_migrations():
        sys.exit(1)
    
    # Create superuser
    create_superuser()
    
    # Seed initial data
    seed_initial_data()
    
    print("\n" + "=" * 60)
    print("  ✅ SETUP COMPLETE!")
    print("=" * 60)
    print("\n📋 Next Steps:")
    print("  1. Run the server: python manage.py runserver")
    print("  2. Access admin panel: http://localhost:8000/admin")
    print("  3. Access API docs: http://localhost:8000/api/docs/")
    print("  4. Login with: admin / admin123")
    print("\n")

if __name__ == "__main__":
    main()

