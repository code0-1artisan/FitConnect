"""Debug admin panel issues"""
import os
import sys
import django
import traceback

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

print("=" * 60)
print("TESTING ADMIN PANEL ACCESS")
print("=" * 60)

# Create test client
client = Client()

print("\n1. Testing admin index page...")
try:
    response = client.get('/admin/')
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        print("   ✓ Admin page loads successfully!")
        print(f"   Content preview: {response.content[:200]}")
    elif response.status_code == 302:
        print(f"   ✓ Redirecting to: {response.url}")
    else:
        print(f"   ✗ Error status: {response.status_code}")
        if hasattr(response, 'content'):
            print(f"   Content: {response.content[:500]}")
except Exception as e:
    print(f"   ✗ Exception occurred:")
    print(f"   Error: {e}")
    traceback.print_exc()

print("\n2. Testing admin login page...")
try:
    response = client.get('/admin/login/')
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        print("   ✓ Login page loads successfully!")
    else:
        print(f"   ✗ Error status: {response.status_code}")
except Exception as e:
    print(f"   ✗ Exception occurred:")
    print(f"   Error: {e}")
    traceback.print_exc()

print("\n3. Testing with authenticated user...")
try:
    User = get_user_model()
    user = User.objects.get(username='admin')
    client.force_login(user)
    response = client.get('/admin/')
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        print("   ✓ Admin page loads for authenticated user!")
    else:
        print(f"   ✗ Error status: {response.status_code}")
except Exception as e:
    print(f"   ✗ Exception occurred:")
    print(f"   Error: {e}")
    traceback.print_exc()

print("\n" + "=" * 60)
print("TESTING COMPLETE")
print("=" * 60)

