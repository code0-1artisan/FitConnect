from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Like, Comment, Follow, Post
from apps.users.models import User
from apps.notifications.models import Notification
import re
from apps.gamification.services import GamificationService

@receiver(post_save, sender=Like)
def create_like_notification(sender, instance, created, **kwargs):
    """
    Create notification when someone likes a post.
    """
    if created and instance.user != instance.post.author:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.user,
            notification_type='like',
            message=f"{instance.user.username} liked your post",
            related_object_type='post',
            related_object_id=instance.post.id
        )
        
        # Award points for social interaction
        GamificationService.award_points(instance.user, 'like_post', 5)

@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    """
    Create notification when someone comments on a post.
    """
    if created and instance.user != instance.post.author:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.user,
            notification_type='comment',
            message=f"{instance.user.username} commented on your post",
            related_object_type='post',
            related_object_id=instance.post.id
        )
        
        # Award points for social interaction
        GamificationService.award_points(instance.user, 'comment', 10)

@receiver(post_save, sender=Follow)
def create_follow_notification(sender, instance, created, **kwargs):
    """
    Create notification when someone follows a user.
    """
    if created:
        Notification.objects.create(
            recipient=instance.following,
            sender=instance.follower,
            notification_type='follow',
            message=f"{instance.follower.username} started following you",
            related_object_type='user',
            related_object_id=instance.follower.id
        )
        
        # Award points for social interaction
        GamificationService.award_points(instance.follower, 'follow', 15)

@receiver(post_save, sender=Post)
def create_post_mention_notification(sender, instance, created, **kwargs):
    if created:
        mentioned_users = re.findall(r'@(\w+)', instance.content_text)
        for username in mentioned_users:
            try:
                user = User.objects.get(username=username)
                if user != instance.author:
                    Notification.objects.create(
                        recipient=user,
                        sender=instance.author,
                        notification_type='post_mention',
                        message=f'{instance.author.username} mentioned you in a post.',
                        related_object_type='post',
                        related_object_id=instance.id
                    )
            except User.DoesNotExist:
                pass

@receiver(post_save, sender=Post)
def award_post_creation_points(sender, instance, created, **kwargs):
    """
    Award points when a user creates a post.
    """
    if created:
        GamificationService.award_points(instance.author, 'create_post', 20)