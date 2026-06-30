from django.db.models.signals import post_save
from django.dispatch import receiver
from fitness.models import ActivityLog
from nutrition.models import FoodLog
from social.models import Post
from .models import ActivityStreak
from .services import GamificationService, PointsSystem
from apps.notifications.models import Notification

@receiver(post_save, sender=ActivityLog)
def handle_workout_activity(sender, instance, created, **kwargs):
    if created:
        # Award points
        points = PointsSystem.get_points('workout_log')
        GamificationService.award_points(instance.user, 'workout_log', points, 'Logged a workout')
        
        # Update streak
        old_streak = ActivityStreak.objects.filter(
            user=instance.user, 
            streak_type='workout'
        ).first()
        old_streak_days = old_streak.current_streak_days if old_streak else 0
        
        GamificationService.update_streak(instance.user, 'workout')
        
        # Check for streak milestones
        streak = ActivityStreak.objects.get(user=instance.user, streak_type='workout')
        if streak.current_streak_days > old_streak_days:
            # Streak milestone notifications (7, 14, 30, 60, 90, 100 days)
            milestone_days = [7, 14, 30, 60, 90, 100]
            if streak.current_streak_days in milestone_days:
                Notification.objects.create(
                    recipient=instance.user,
                    notification_type='milestone_reached',
                    message=f'🔥 Amazing! {streak.current_streak_days}-day workout streak! Keep it up!',
                    related_object_type='streak',
                    related_object_id=streak.id
                )
        
        # Check workout count for badges
        workout_count = ActivityLog.objects.filter(user=instance.user).count()
        GamificationService.check_workout_badges(instance.user, workout_count)
        GamificationService.check_milestone_badges(instance.user)

@receiver(post_save, sender=FoodLog)
def handle_meal_log(sender, instance, created, **kwargs):
    if created:
        points = PointsSystem.get_points('meal_log')
        GamificationService.award_points(instance.user, 'meal_log', points, 'Logged a meal')
        
        # Update meal log streak
        old_streak = ActivityStreak.objects.filter(
            user=instance.user, 
            streak_type='meal_log'
        ).first()
        old_streak_days = old_streak.current_streak_days if old_streak else 0
        
        GamificationService.update_streak(instance.user, 'meal_log')
        
        # Check for meal log streak milestones
        streak = ActivityStreak.objects.get(user=instance.user, streak_type='meal_log')
        if streak.current_streak_days > old_streak_days:
            milestone_days = [7, 14, 30, 60, 90]
            if streak.current_streak_days in milestone_days:
                Notification.objects.create(
                    recipient=instance.user,
                    notification_type='milestone_reached',
                    message=f'📝 Great! {streak.current_streak_days}-day meal logging streak! Consistency is key!',
                    related_object_type='streak',
                    related_object_id=streak.id
                )

@receiver(post_save, sender=Post)
def handle_post_creation(sender, instance, created, **kwargs):
    if created:
        points = PointsSystem.get_points('post_create')
        GamificationService.award_points(instance.author, 'post_create', points, 'Created a post')