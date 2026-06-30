from django.db import models
from apps.users.models import User

class ExpertProfile(models.Model):
    EXPERT_TYPES = [
        ('trainer', 'Personal Trainer'),
        ('nutritionist', 'Nutritionist/Dietitian'),
        ('yoga_instructor', 'Yoga Instructor'),
        ('physiotherapist', 'Physiotherapist'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='expert_profile')
    expert_type = models.CharField(max_length=20, choices=EXPERT_TYPES)
    title = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    certifications = models.TextField(blank=True)
    specializations = models.CharField(max_length=500, blank=True)
    experience_years = models.IntegerField(default=0)
    location = models.CharField(max_length=100, blank=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_verified = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'experts_expertprofile'

class Article(models.Model):
    CATEGORIES = [
        ('nutrition', 'Nutrition'),
        ('workouts', 'Workouts'),
        ('health_tips', 'Health Tips'),
        ('mental_health', 'Mental Health'),
        ('lifestyle', 'Lifestyle'),
    ]
    
    author = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='articles')
    title = models.CharField(max_length=300)
    content_body = models.TextField()
    category = models.CharField(max_length=15, choices=CATEGORIES)
    tags = models.CharField(max_length=500, blank=True)
    featured_image = models.ImageField(upload_to='articles/', blank=True, null=True)
    read_time_minutes = models.IntegerField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    views_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'experts_article'
        ordering = ['-created_at']

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('refunded', 'Refunded'),
    ]
    
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    expert = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='bookings')
    appointment_datetime = models.DateTimeField()
    duration_minutes = models.IntegerField(default=60)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    meeting_link = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'experts_booking'