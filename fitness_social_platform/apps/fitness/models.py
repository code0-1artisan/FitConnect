from django.db import models
from apps.users.models import User

class Workout(models.Model):
    DIFFICULTY_LEVELS = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    CATEGORIES = [
        ('cardio', 'Cardio'),
        ('strength', 'Strength Training'),
        ('flexibility', 'Flexibility'),
        ('sports', 'Sports'),
    ]
    
    name = models.CharField(max_length=200)
    name_bn = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    description_bn = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    instructions_bn = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    video_url_bn = models.URLField(blank=True)
    image = models.ImageField(upload_to='workouts/', blank=True, null=True)
    difficulty_level = models.CharField(max_length=15, choices=DIFFICULTY_LEVELS, default='beginner')
    target_muscle_group = models.CharField(max_length=100, blank=True)
    target_muscle_group_bn = models.CharField(max_length=100, blank=True)
    equipment_needed = models.CharField(max_length=200, blank=True)
    equipment_needed_bn = models.CharField(max_length=200, blank=True)
    duration_minutes = models.IntegerField(blank=True, null=True)
    calories_per_hour = models.IntegerField(blank=True, null=True)
    category = models.CharField(max_length=15, choices=CATEGORIES, default='cardio')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'fitness_workout'

class UserWorkoutPlan(models.Model):
    DAYS_OF_WEEK = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_plans')
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE)
    name = models.CharField(max_length=200, default='My Workout Plan')
    day_of_week = models.CharField(max_length=10, choices=DAYS_OF_WEEK)
    reminder_time = models.TimeField(blank=True, null=True)
    sets = models.IntegerField(default=3)
    reps = models.IntegerField(default=10)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    notes = models.TextField(blank=True)
    image = models.ImageField(upload_to='workout_plans/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'fitness_userworkoutplan'

class ActivityLog(models.Model):
    ACTIVITY_TYPES = [
        ('running', 'Running'),
        ('cycling', 'Cycling'),
        ('swimming', 'Swimming'),
        ('walking', 'Walking'),
        ('workout', 'Workout'),
        ('yoga', 'Yoga'),
        ('strength', 'Strength Training'),
    ]
    
    SOURCES = [
        ('manual', 'Manual'),
        ('strava', 'Strava'),
        ('fitbit', 'Fitbit'),
        ('google_fit', 'Google Fit'),
        ('apple_health', 'Apple Health'),
        ('garmin', 'Garmin'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activity_logs')
    
    # Activity details
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    date_time = models.DateTimeField()
    duration_minutes = models.IntegerField()
    
    # Metrics
    distance_km = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    calories_burned = models.IntegerField(blank=True, null=True)
    steps_count = models.IntegerField(blank=True, null=True)
    heart_rate_avg = models.IntegerField(blank=True, null=True)
    
    # Source tracking
    source = models.CharField(max_length=15, choices=SOURCES, default='manual')
    external_activity_id = models.CharField(max_length=100, blank=True)
    
    # Additional data
    raw_data = models.JSONField(blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'fitness_activitylog'
        ordering = ['-date_time']

class ProgressTracker(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress_entries')
    date = models.DateField()
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    
    # Body measurements (in cm)
    waist_cm = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    chest_cm = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    arms_cm = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    thighs_cm = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    
    progress_photo = models.ImageField(upload_to='progress_photos/', blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'fitness_progresstracker'
        unique_together = ('user', 'date')

class ConnectedApp(models.Model):
    APP_CHOICES = [
        ('strava', 'Strava'),
        ('fitbit', 'Fitbit'),
        ('google_fit', 'Google Fit'),
        ('apple_health', 'Apple Health'),
        ('garmin', 'Garmin'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connected_apps')
    app_name = models.CharField(max_length=15, choices=APP_CHOICES)
    
    # OAuth tokens
    access_token = models.TextField()
    refresh_token = models.TextField(blank=True)
    token_expires_at = models.DateTimeField()
    
    # App-specific user ID
    external_user_id = models.CharField(max_length=100, blank=True)
    
    # Metadata
    is_active = models.BooleanField(default=True)
    connected_at = models.DateTimeField(auto_now_add=True)
    last_sync_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'fitness_connectedapp'
        unique_together = ('user', 'app_name')