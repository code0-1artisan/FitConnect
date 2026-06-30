from django.utils import timezone
from datetime import timedelta
from .models import Badge, UserBadge, ActivityStreak, UserPoints, PointsHistory

class GamificationService:
    @staticmethod
    def check_workout_badges(user, workout_count):
        badges = Badge.objects.filter(badge_type='workout', criteria_value__lte=workout_count)
        for badge in badges:
            UserBadge.objects.get_or_create(user=user, badge=badge)

    @staticmethod
    def check_milestone_badges(user):
        workout_count = user.activity_logs.count()
        milestone_badges = Badge.objects.filter(badge_type='milestone', criteria_value__lte=workout_count)
        for badge in milestone_badges:
            _, created = UserBadge.objects.get_or_create(user=user, badge=badge)
            if created:
                from apps.notifications.models import Notification
                Notification.objects.create(
                    recipient=user,
                    notification_type='milestone_reached',
                    message=f'Congratulations! You have reached a milestone: {badge.name}.'
                )
    
    @staticmethod
    def update_streak(user, streak_type):
        today = timezone.now().date()
        streak, created = ActivityStreak.objects.get_or_create(
            user=user, 
            streak_type=streak_type,
            defaults={'last_activity_date': today, 'current_streak_days': 1}
        )
        
        if not created and streak.last_activity_date:
            if streak.last_activity_date == today - timedelta(days=1):
                # Consecutive day
                streak.current_streak_days += 1
            elif streak.last_activity_date != today:
                # Streak broken - start new streak
                streak.current_streak_days = 1
        else:
            # First time creating streak
            streak.current_streak_days = 1
        
        streak.last_activity_date = today
        streak.longest_streak_days = max(streak.longest_streak_days, streak.current_streak_days)
        streak.save()
    
    @staticmethod
    def award_points(user, activity_type, points, description=''):
        """Award points to user and track in history"""
        user_points, created = UserPoints.objects.get_or_create(
            user=user,
            defaults={'total_points': 0, 'level': 1}
        )
        
        old_level = user_points.level
        user_points.total_points += points
        user_points.level = (user_points.total_points // 1000) + 1
        user_points.save()
        
        # Track in history
        PointsHistory.objects.create(
            user=user,
            points=points,
            activity_type=activity_type,
            description=description or activity_type.replace('_', ' ').title()
        )
        
        # Return level up info if applicable
        level_up = old_level < user_points.level
        return {
            'total_points': user_points.total_points,
            'level': user_points.level,
            'level_up': level_up,
            'points_awarded': points
        }

class PointsSystem:
    POINTS_MAP = {
        'daily_login': 10,
        'workout_log': 50,
        'meal_log': 20,
        'post_create': 30,
        'comment': 5,
        'challenge_complete': 100,
    }
    
    @classmethod
    def get_points(cls, activity):
        return cls.POINTS_MAP.get(activity, 0)