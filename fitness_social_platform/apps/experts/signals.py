from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from .models import Booking
from apps.notifications.models import Notification

@receiver(post_save, sender=Booking)
def create_booking_notification(sender, instance, created, **kwargs):
    """
    Create notifications for booking status changes.
    """
    if created:
        # Booking created - notify both client and expert
        Notification.objects.create(
            recipient=instance.client,
            sender=instance.expert.user,
            notification_type='system',
            message=f'✅ Your booking with {instance.expert.user.username} has been created. Status: {instance.get_status_display()}',
            related_object_type='booking',
            related_object_id=instance.id
        )
        
        Notification.objects.create(
            recipient=instance.expert.user,
            sender=instance.client,
            notification_type='system',
            message=f'📅 New booking request from {instance.client.username} for {instance.appointment_datetime.strftime("%B %d, %Y at %I:%M %p")}',
            related_object_type='booking',
            related_object_id=instance.id
        )
    else:
        # Booking status changed
        old_status = getattr(instance, '_old_status', None)
        
        if old_status and old_status != instance.status:
            # Notify client about status change
            if instance.status == 'confirmed':
                Notification.objects.create(
                    recipient=instance.client,
                    sender=instance.expert.user,
                    notification_type='system',
                    message=f'✅ Your booking with {instance.expert.user.username} has been confirmed for {instance.appointment_datetime.strftime("%B %d, %Y at %I:%M %p")}',
                    related_object_type='booking',
                    related_object_id=instance.id
                )
            elif instance.status == 'cancelled':
                Notification.objects.create(
                    recipient=instance.client,
                    sender=instance.expert.user,
                    notification_type='system',
                    message=f'❌ Your booking with {instance.expert.user.username} has been cancelled.',
                    related_object_type='booking',
                    related_object_id=instance.id
                )
            elif instance.status == 'completed':
                Notification.objects.create(
                    recipient=instance.client,
                    sender=instance.expert.user,
                    notification_type='system',
                    message=f'🎉 Your session with {instance.expert.user.username} has been marked as completed!',
                    related_object_type='booking',
                    related_object_id=instance.id
                )

@receiver(pre_save, sender=Booking)
def store_old_status(sender, instance, **kwargs):
    """
    Store old status before save to detect changes.
    """
    if instance.pk:
        try:
            old_instance = Booking.objects.get(pk=instance.pk)
            instance._old_status = old_instance.status
        except Booking.DoesNotExist:
            instance._old_status = None
    else:
        instance._old_status = None

