from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from .models import ActivityLog, ProgressTracker, ConnectedApp
from apps.notifications.models import Notification
from apps.gamification.services import GamificationService

@receiver(post_save, sender=ActivityLog)
def create_workout_completion_notification(sender, instance, created, **kwargs):
    """
    Create notification when user logs a workout/activity.
    """
    if created:
        activity_name = instance.get_activity_type_display()
        duration = instance.duration_minutes
        
        # Create notification for workout completion
        Notification.objects.create(
            recipient=instance.user,
            notification_type='system',
            message=f'Great job! You completed {activity_name} for {duration} minutes.',
            related_object_type='activity_log',
            related_object_id=instance.id
        )
        
        # Check for milestones (every 10 workouts)
        workout_count = ActivityLog.objects.filter(user=instance.user).count()
        if workout_count % 10 == 0 and workout_count > 0:
            Notification.objects.create(
                recipient=instance.user,
                notification_type='milestone_reached',
                message=f'🎉 Amazing! You have completed {workout_count} workouts! Keep up the great work!',
                related_object_type='milestone',
                related_object_id=workout_count
            )

@receiver(post_save, sender=ProgressTracker)
def create_progress_milestone_notification(sender, instance, created, **kwargs):
    """
    Create notifications for progress milestones (weight changes, measurements).
    """
    if created:
        user = instance.user
        previous_entry = ProgressTracker.objects.filter(
            user=user,
            date__lt=instance.date
        ).order_by('-date').first()
        
        if previous_entry:
            # Weight change notification
            if previous_entry.weight_kg and instance.weight_kg:
                weight_change = float(instance.weight_kg) - float(previous_entry.weight_kg)
                
                if abs(weight_change) >= 1.0:  # Significant weight change (1kg or more)
                    if weight_change < 0:
                        message = f'🎉 Congratulations! You lost {abs(weight_change):.1f} kg! Keep up the amazing work!'
                    else:
                        message = f'📈 You gained {weight_change:.1f} kg. Keep tracking your progress!'
                    
                    Notification.objects.create(
                        recipient=user,
                        notification_type='milestone_reached',
                        message=message,
                        related_object_type='progress',
                        related_object_id=instance.id
                    )
            
            # Measurement improvements
            improvements = []
            if previous_entry.waist_cm and instance.waist_cm:
                waist_change = float(previous_entry.waist_cm) - float(instance.waist_cm)
                if waist_change > 2:  # Lost more than 2cm
                    improvements.append(f'waist ({waist_change:.1f}cm)')
            
            if previous_entry.chest_cm and instance.chest_cm:
                chest_change = float(instance.chest_cm) - float(previous_entry.chest_cm)
                if chest_change > 2:  # Gained more than 2cm
                    improvements.append(f'chest (+{chest_change:.1f}cm)')
            
            if improvements:
                Notification.objects.create(
                    recipient=user,
                    notification_type='milestone_reached',
                    message=f'💪 Great progress! Improvements in: {", ".join(improvements)}',
                    related_object_type='progress',
                    related_object_id=instance.id
                )
        else:
            # First progress entry
            Notification.objects.create(
                recipient=user,
                notification_type='system',
                message='📊 You started tracking your progress! Keep logging regularly to see your improvements.',
                related_object_type='progress',
                related_object_id=instance.id
            )

@receiver(post_save, sender=ConnectedApp)
def create_app_connection_notification(sender, instance, created, **kwargs):
    """
    Create notification when user connects a fitness app (Strava, Fitbit, etc.).
    """
    if created:
        app_name = instance.get_app_name_display()
        Notification.objects.create(
            recipient=instance.user,
            notification_type='system',
            message=f'✅ Successfully connected {app_name}! Your activities will now sync automatically.',
            related_object_type='connected_app',
            related_object_id=instance.id
        )

