from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.gamification.models import UserBadge
from .models import Notification

@receiver(post_save, sender=UserBadge)
def create_new_badge_notification(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.user,
            notification_type='new_badge',
            message=f'Congratulations! You have earned the "{instance.badge.name}" badge.'
        )
