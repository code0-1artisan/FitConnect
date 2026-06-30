from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta

class User(AbstractUser):
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    
    # Keep username but make email the primary identifier
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    class Meta:
        db_table = 'auth_user'

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    
    FITNESS_GOAL_CHOICES = [
        ('lose_weight', 'Lose Weight'),
        ('gain_muscle', 'Gain Muscle'),
        ('maintenance', 'Maintenance'),
        ('improve_endurance', 'Improve Endurance'),
    ]
    
    ACTIVITY_LEVEL_CHOICES = [
        ('sedentary', 'Sedentary'),
        ('lightly_active', 'Lightly Active'),
        ('moderately_active', 'Moderately Active'),
        ('very_active', 'Very Active'),
    ]
    
    PRIVACY_CHOICES = [
        ('public', 'Public'),
        ('friends_only', 'Friends Only'),
        ('private', 'Private'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Basic Information
    bio = models.TextField(blank=True, max_length=500)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    cover_photo = models.ImageField(upload_to='covers/', blank=True, null=True)
    
    # Personal Information
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    location = models.CharField(max_length=100, blank=True)
    
    # Fitness Data
    height_cm = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    initial_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    current_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    target_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    fitness_goal = models.CharField(max_length=20, choices=FITNESS_GOAL_CHOICES, blank=True)
    activity_level = models.CharField(max_length=20, choices=ACTIVITY_LEVEL_CHOICES, default='sedentary')
    
    # Dietary Information
    dietary_preference = models.CharField(max_length=50, blank=True)
    
    # Privacy & Settings
    privacy_setting = models.CharField(max_length=15, choices=PRIVACY_CHOICES, default='public', help_text='Overall profile visibility')
    profile_visibility = models.CharField(max_length=15, choices=PRIVACY_CHOICES, default='public', help_text='Who can view profile')
    fitness_stats_visibility = models.CharField(max_length=15, choices=PRIVACY_CHOICES, default='friends_only', help_text='Who can view fitness stats (weight, BMI, etc.)')
    posts_visibility = models.CharField(max_length=15, choices=PRIVACY_CHOICES, default='public', help_text='Default visibility for new posts')
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    
    # Security & Verification
    reset_token = models.CharField(max_length=100, blank=True, null=True)
    reset_token_expires = models.DateTimeField(blank=True, null=True)
    email_verification_token = models.CharField(max_length=100, blank=True, null=True)
    email_verification_token_expires = models.DateTimeField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    
    # Meta
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.email}'s Profile"
    
    @property
    def bmi(self):
        if self.height_cm and self.current_weight_kg:
            height_m = self.height_cm / 100
            return round(self.current_weight_kg / (height_m ** 2), 2)
        return None
    
    @property
    def bmr(self):
        if self.height_cm and self.current_weight_kg and self.date_of_birth:
            age = timezone.now().year - self.date_of_birth.year
            
            if self.gender == 'male':
                bmr = 10 * float(self.current_weight_kg) + 6.25 * float(self.height_cm) - 5 * age + 5
            else:
                bmr = 10 * float(self.current_weight_kg) + 6.25 * float(self.height_cm) - 5 * age - 161
            
            return round(bmr)
        return None

    def calculate_streak(self):
        """Calculate user's current activity streak"""
        from apps.fitness.models import ActivityLog
        from datetime import date, timedelta
        
        today = timezone.now().date()
        streak = 0
        
        # Check consecutive days with activities
        for i in range(30):  # Check last 30 days
            check_date = today - timedelta(days=i)
            has_activity = ActivityLog.objects.filter(
                user=self.user, 
                date_time__date=check_date
            ).exists()
            
            if has_activity:
                streak += 1
            else:
                # If streak was broken before today, it's 0
                if i > 0:
                    # Check if there was an activity yesterday
                    yesterday_activity = ActivityLog.objects.filter(
                        user=self.user,
                        date_time__date=today - timedelta(days=1)
                    ).exists()
                    if not yesterday_activity:
                        return 0
                break
        
        return streak

    class Meta:
        db_table = 'users_userprofile'