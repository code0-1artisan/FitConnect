from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models import Sum
from django.utils import timezone
from .models import FoodLog, UserNutritionGoal
from apps.notifications.models import Notification

@receiver(post_save, sender=FoodLog)
def check_nutrition_goals(sender, instance, created, **kwargs):
    """
    Check if user has reached daily nutrition goals and send notifications.
    """
    if created:
        user = instance.user
        today = instance.log_date
        
        try:
            goal = UserNutritionGoal.objects.get(user=user)
        except UserNutritionGoal.DoesNotExist:
            return
        
        # Get today's totals (calculate using quantity)
        today_logs = FoodLog.objects.filter(user=user, log_date=today)
        total_calories = sum(float(log.total_calories) for log in today_logs)
        total_protein = sum(float(log.total_protein) for log in today_logs)
        total_carbs = sum(float(log.total_carbs) for log in today_logs)
        total_fat = sum(float(log.total_fat) for log in today_logs)
        
        totals = {
            'total_calories': total_calories,
            'total_protein': total_protein,
            'total_carbs': total_carbs,
            'total_fat': total_fat
        }
        
        # Check if goals are reached (within 5% tolerance)
        notifications_sent = []
        
        if goal.target_calories and totals['total_calories']:
            calories_ratio = float(totals['total_calories']) / float(goal.target_calories)
            if 0.95 <= calories_ratio <= 1.05 and 'calories' not in notifications_sent:
                Notification.objects.create(
                    recipient=user,
                    notification_type='goal_achieved',
                    message=f'🎯 Great job! You reached your daily calorie goal ({goal.target_calories} kcal)!',
                    related_object_type='nutrition_goal',
                    related_object_id=goal.id
                )
                notifications_sent.append('calories')
        
        if goal.target_protein_g and totals['total_protein']:
            protein_ratio = float(totals['total_protein']) / float(goal.target_protein_g)
            if protein_ratio >= 0.95 and 'protein' not in notifications_sent:
                Notification.objects.create(
                    recipient=user,
                    notification_type='goal_achieved',
                    message=f'💪 Excellent! You hit your protein goal ({goal.target_protein_g}g)!',
                    related_object_type='nutrition_goal',
                    related_object_id=goal.id
                )
                notifications_sent.append('protein')

