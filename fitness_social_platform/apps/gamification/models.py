from django.db import models
from apps.users.models import User

class Badge(models.Model):
    BADGE_TYPES = [
        ('workout', 'Workout'),
        ('weight_loss', 'Weight Loss'),
        ('streak', 'Streak'),
        ('social', 'Social'),
        ('first_time', 'First Time'),
        ('milestone', 'Milestone'),
    ]
    
    name = models.CharField(max_length=100)
    name_bn = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    description_bn = models.TextField(blank=True)
    icon_image_url = models.CharField(max_length=255, blank=True)
    badge_type = models.CharField(max_length=15, choices=BADGE_TYPES)
    criteria_value = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'gamification_badge'

class UserBadge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    awarded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'gamification_userbadge'
        unique_together = ('user', 'badge')

class ActivityStreak(models.Model):
    STREAK_TYPES = [
        ('workout', 'Workout'),
        ('meal_log', 'Meal Log'),
        ('login', 'Login'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='streaks')
    streak_type = models.CharField(max_length=10, choices=STREAK_TYPES)
    current_streak_days = models.IntegerField(default=0)
    longest_streak_days = models.IntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'gamification_activitystreak'
        unique_together = ('user', 'streak_type')

class UserPoints(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='points')
    total_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'gamification_userpoints'
    
    @property
    def points_to_next_level(self):
        """Calculate points needed to reach next level"""
        return (self.level * 1000) - self.total_points

class PointsHistory(models.Model):
    """Track when and why points were awarded"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='points_history')
    points = models.IntegerField()
    activity_type = models.CharField(max_length=50)
    description = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'gamification_pointshistory'
        ordering = ['-created_at']