from django.db import models
from apps.users.models import User
from apps.fitness.models import UserWorkoutPlan
from apps.nutrition.models import FoodLog

class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'social_follow'
        constraints = [
            models.UniqueConstraint(
                fields=['follower', 'following'],
                name='chk_no_self_follow'
            )
        ]

class Post(models.Model):
    POST_TYPE_CHOICES = [
        ('text', 'Text'),
        ('workout', 'Workout'),
        ('meal', 'Meal'),
        ('progress', 'Progress'),
        ('achievement', 'Achievement'),
        ('workout_plan', 'Workout Plan'),
    ]
    
    PRIVACY_CHOICES = [
        ('public', 'Public'),
        ('friends', 'Friends Only'),
        ('private', 'Private'),
    ]
    
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    content_text = models.TextField(blank=True)
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    post_type = models.CharField(max_length=20, choices=POST_TYPE_CHOICES, default='text')
    privacy_level = models.CharField(max_length=10, choices=PRIVACY_CHOICES, default='public', help_text='Who can see this post')
    
    # Related data (optional)
    workout_log = models.ForeignKey('fitness.ActivityLog', on_delete=models.SET_NULL, null=True, blank=True)
    shared_workout_plan = models.ForeignKey(UserWorkoutPlan, on_delete=models.SET_NULL, null=True, blank=True, related_name='shared_posts')
    shared_meal_log = models.ForeignKey(FoodLog, on_delete=models.SET_NULL, null=True, blank=True, related_name='shared_posts')
    
    # Fitness data stored as JSON (works with MySQL, PostgreSQL, and SQLite in Django 3.1+)
    fitness_data = models.JSONField(blank=True, null=True, help_text='JSON data containing fitness information (workout, meal, or activity data)')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'social_post'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.author.username} - {self.post_type} - {self.created_at}"

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'social_like'
        unique_together = ('user', 'post')

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'social_comment'
        ordering = ['created_at']