"""
FitConnect Setup Script
This script helps automate the initial setup of the FitConnect platform
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"\n{'='*60}")
    print(f"⏳ {description}...")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - SUCCESS")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")

def check_virtual_env():
    """Check if running in virtual environment"""
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment detected")
        return True
    else:
        print("⚠️  Warning: Not running in a virtual environment")
        response = input("Continue anyway? (y/n): ")
        return response.lower() == 'y'

def create_env_file():
    """Create .env file from template"""
    env_example = Path('env.example')
    env_file = Path('.env')
    
    if env_file.exists():
        print("⚠️  .env file already exists")
        response = input("Overwrite? (y/n): ")
        if response.lower() != 'y':
            return
    
    if env_example.exists():
        with open(env_example, 'r') as src:
            content = src.read()
        
        # Generate a secret key
        from django.core.management.utils import get_random_secret_key
        secret_key = get_random_secret_key()
        content = content.replace('your-secret-key-here-change-in-production', secret_key)
        
        with open(env_file, 'w') as dst:
            dst.write(content)
        
        print("✅ .env file created with random SECRET_KEY")
    else:
        print("❌ env.example file not found")

def main():
    """Main setup function"""
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║           FitConnect Setup Script v1.0                ║
    ║        Fitness Social Platform Installation           ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    # Step 1: Check Python version
    print("\n📌 Step 1: Checking Python version...")
    check_python_version()
    
    # Step 2: Check virtual environment
    print("\n📌 Step 2: Checking virtual environment...")
    if not check_virtual_env():
        print("Setup cancelled")
        sys.exit(1)
    
    # Step 3: Install dependencies
    print("\n📌 Step 3: Installing dependencies...")
    if not run_command("pip install -r requirements.txt", "Installing Python packages"):
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Step 4: Create .env file
    print("\n📌 Step 4: Creating environment configuration...")
    try:
        create_env_file()
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
    
    # Step 5: Create logs directory
    print("\n📌 Step 5: Creating logs directory...")
    Path('logs').mkdir(exist_ok=True)
    print("✅ Logs directory created")
    
    # Step 6: Run migrations
    print("\n📌 Step 6: Running database migrations...")
    if not run_command("python manage.py makemigrations", "Creating migrations"):
        print("⚠️  Migration creation had issues, but continuing...")
    
    if not run_command("python manage.py migrate", "Applying migrations"):
        print("❌ Database migration failed")
        print("Please check your database configuration in .env file")
        sys.exit(1)
    
    # Step 7: Create superuser (optional)
    print("\n📌 Step 7: Create superuser account...")
    response = input("Do you want to create a superuser account now? (y/n): ")
    if response.lower() == 'y':
        run_command("python manage.py createsuperuser", "Creating superuser")
    
    # Step 8: Load initial data (optional)
    print("\n📌 Step 8: Load initial data...")
    response = input("Do you want to load sample data (workouts, foods, badges)? (y/n): ")
    if response.lower() == 'y':
        run_command("python manage.py seed_workouts", "Loading workout data")
        run_command("python manage.py seed_foods", "Loading food database")
        run_command("python manage.py seed_badges", "Loading gamification badges")
    
    # Final message
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║           ✅ Setup Complete!                          ║
    ║                                                       ║
    ║  Next steps:                                          ║
    ║  1. Review and update .env file with your settings    ║
    ║  2. Start the server: python manage.py runserver      ║
    ║  3. Access API: http://127.0.0.1:8000/                ║
    ║  4. Admin panel: http://127.0.0.1:8000/admin/         ║
    ║  5. API docs: http://127.0.0.1:8000/api/docs/         ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """)

if __name__ == "__main__":
    main()

