from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import UserProfile
from apps.notifications.models import Notification

User = get_user_model()

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal to automatically create a UserProfile when a new User is created.
    """
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Signal to save the UserProfile when the User is saved.
    """
    instance.profile.save()

@receiver(post_save, sender=UserProfile)
def check_goal_achievement(sender, instance, **kwargs):
    if instance.current_weight_kg and instance.target_weight_kg:
        if instance.fitness_goal == 'lose_weight' and instance.current_weight_kg <= instance.target_weight_kg:
            Notification.objects.get_or_create(
                recipient=instance.user,
                notification_type='goal_achieved',
                message=f'Congratulations! You have reached your weight loss goal of {instance.target_weight_kg} kg.'
            )
        elif instance.fitness_goal == 'gain_muscle' and instance.current_weight_kg >= instance.target_weight_kg:
            Notification.objects.get_or_create(
                recipient=instance.user,
                notification_type='goal_achieved',
                message=f'Congratulations! You have reached your muscle gain goal of {instance.target_weight_kg} kg.'
            )

@receiver(post_save, sender=User)
def initialize_user_data(sender, instance, created, **kwargs):
    """
    Initialize default data for new users.
    """
    if created:
        # Initialize user's nutrition goals
        from apps.nutrition.models import UserNutritionGoal
        UserNutritionGoal.objects.get_or_create(
            user=instance,
            defaults={
                'target_calories': 2000,
                'target_protein_g': 150,
                'target_carbs_g': 250,
                'target_fat_g': 67
            }
        )
        
        # Initialize user's points
        from apps.gamification.models import UserPoints
        UserPoints.objects.get_or_create(user=instance)