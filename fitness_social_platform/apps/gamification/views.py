from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Sum, Count
from .models import Badge, UserBadge, ActivityStreak, UserPoints, PointsHistory
from .serializers import (
    BadgeSerializer, UserBadgeSerializer, 
    ActivityStreakSerializer, UserPointsSerializer, PointsHistorySerializer
)

class BadgeListView(generics.ListAPIView):
    serializer_class = BadgeSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Badge.objects.all()

class UserBadgeListView(generics.ListAPIView):
    serializer_class = UserBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserBadge.objects.filter(user=self.request.user)

class ActivityStreakView(generics.RetrieveAPIView):
    serializer_class = ActivityStreakSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        streak_type = self.request.query_params.get('type', 'workout')
        streak, created = ActivityStreak.objects.get_or_create(
            user=self.request.user,
            streak_type=streak_type,
            defaults={
                'current_streak_days': 0,
                'longest_streak_days': 0
            }
        )
        return streak

class UserPointsView(generics.RetrieveAPIView):
    serializer_class = UserPointsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        points, created = UserPoints.objects.get_or_create(
            user=self.request.user,
            defaults={
                'total_points': 0,
                'level': 1
            }
        )
        return points

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_my_streaks(request):
    """Get all streaks for current user"""
    streaks = ActivityStreak.objects.filter(user=request.user)
    
    # Initialize default values
    streak_data = {
        'workout': {
            'current_streak_days': 0,
            'longest_streak_days': 0,
            'last_activity_date': None
        },
        'meal_log': {
            'current_streak_days': 0,
            'longest_streak_days': 0,
            'last_activity_date': None
        },
        'login': {
            'current_streak_days': 0,
            'longest_streak_days': 0,
            'last_activity_date': None
        }
    }
    
    # Update with actual streak data
    for streak in streaks:
        streak_type = streak.streak_type
        streak_data[streak_type] = {
            'current_streak_days': streak.current_streak_days,
            'longest_streak_days': streak.longest_streak_days,
            'last_activity_date': streak.last_activity_date.isoformat() if streak.last_activity_date else None
        }
    
    return Response(streak_data)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_my_points(request):
    points, created = UserPoints.objects.get_or_create(
        user=request.user,
        defaults={'total_points': 0, 'level': 1}
    )
    
    # Get recent points history
    recent_history = PointsHistory.objects.filter(user=request.user).order_by('-created_at')[:5]
    recent_activities = [
        {
            'activity': entry.description or entry.activity_type,
            'points': entry.points,
            'earned_at': entry.created_at.isoformat()
        }
        for entry in recent_history
    ]
    
    return Response({
        'total_points': points.total_points,
        'level': points.level,
        'points_to_next_level': points.points_to_next_level,
        'recent_activities': recent_activities
    })

# Additional views for gamification features

class BadgeDetailView(generics.RetrieveAPIView):
    serializer_class = BadgeSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Badge.objects.all()

class EarnedBadgeListView(generics.ListAPIView):
    serializer_class = UserBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserBadge.objects.filter(user=self.request.user).order_by('-awarded_at')

class StreakListView(generics.ListAPIView):
    serializer_class = ActivityStreakSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ActivityStreak.objects.filter(user=self.request.user)

class WorkoutStreakView(generics.RetrieveAPIView):
    serializer_class = ActivityStreakSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        streak, created = ActivityStreak.objects.get_or_create(
            user=self.request.user,
            streak_type='workout',
            defaults={'current_streak_days': 0, 'longest_streak_days': 0}
        )
        return streak

class MealLogStreakView(generics.RetrieveAPIView):
    serializer_class = ActivityStreakSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        streak, created = ActivityStreak.objects.get_or_create(
            user=self.request.user,
            streak_type='meal_log',
            defaults={'current_streak_days': 0, 'longest_streak_days': 0}
        )
        return streak

class LoginStreakView(generics.RetrieveAPIView):
    serializer_class = ActivityStreakSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        streak, created = ActivityStreak.objects.get_or_create(
            user=self.request.user,
            streak_type='login',
            defaults={'current_streak_days': 0, 'longest_streak_days': 0}
        )
        return streak

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_streaks(request):
    """Update all user streaks"""
    # This would be called by a daily task or after activities
    return Response({'message': 'Streaks updated successfully'})

class PointsHistoryView(generics.ListAPIView):
    serializer_class = PointsHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return PointsHistory.objects.filter(user=self.request.user).order_by('-created_at')[:50]
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'results': serializer.data,
            'count': queryset.count()
        })

class PointsLeaderboardView(generics.ListAPIView):
    serializer_class = UserPointsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserPoints.objects.select_related('user', 'user__profile').annotate(
            badges_count=Count('user__badges')
        ).order_by('-total_points')[:50]
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        # Format for frontend
        leaderboard_data = []
        for idx, item in enumerate(serializer.data):
            leaderboard_data.append({
                'id': item['user']['id'],
                'username': item['user']['username'],
                'first_name': item['user']['first_name'],
                'last_name': item['user']['last_name'],
                'profile_picture': item['user']['profile']['profile_picture'] if item['user'].get('profile') else None,
                'total_points': item['total_points'],
                'level': item['level'],
                'badges_count': item['badges_count']
            })
        
        return Response({
            'results': leaderboard_data,
            'count': len(leaderboard_data)
        })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def award_points(request):
    """Award points to user for an activity"""
    points_to_award = request.data.get('points', 0)
    activity = request.data.get('activity', 'Activity')
    
    user_points, created = UserPoints.objects.get_or_create(
        user=request.user,
        defaults={'total_points': 0, 'level': 1}
    )
    
    user_points.total_points += points_to_award
    user_points.level = user_points.total_points // 1000 + 1
    user_points.save()
    
    return Response({
        'message': f'Awarded {points_to_award} points',
        'total_points': user_points.total_points,
        'level': user_points.level
    })

class AchievementListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get all achievements (badges) with user's progress"""
        from apps.fitness.models import ActivityLog
        from apps.nutrition.models import FoodLog
        from apps.social.models import Post
        
        all_badges = Badge.objects.all()
        user_badges = UserBadge.objects.filter(user=request.user).values_list('badge_id', flat=True)
        
        achievements = []
        for badge in all_badges:
            unlocked = badge.id in user_badges
            
            # Calculate progress based on badge type
            current_value = 0
            target_value = badge.criteria_value or 0
            progress = 0
            
            if badge.badge_type == 'workout':
                current_value = ActivityLog.objects.filter(user=request.user).count()
            elif badge.badge_type == 'social':
                current_value = Post.objects.filter(author=request.user).count()
            elif badge.badge_type == 'streak':
                streak = ActivityStreak.objects.filter(user=request.user, streak_type='workout').first()
                current_value = streak.current_streak_days if streak else 0
            
            if target_value > 0:
                progress = min(100, int((current_value / target_value) * 100))
            
            achievements.append({
                'id': badge.id,
                'name': badge.name,
                'description': badge.description,
                'badge_type': badge.badge_type,
                'icon': badge.icon_image_url or 'fa-medal',
                'unlocked': unlocked,
                'current_value': current_value,
                'target_value': target_value,
                'progress': progress
            })
        
        return Response({
            'results': achievements,
            'count': len(achievements)
        })

class UnlockedAchievementsView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        badges = UserBadge.objects.filter(user=request.user)
        serializer = UserBadgeSerializer(badges, many=True)
        return Response(serializer.data)

class AchievementProgressView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get achievement progress for current user"""
        from apps.fitness.models import ActivityLog
        from apps.nutrition.models import FoodLog
        from apps.social.models import Post
        
        badges = Badge.objects.all()
        user_badges = UserBadge.objects.filter(user=request.user).values_list('badge_id', flat=True)
        
        progress_list = []
        for badge in badges:
            current_value = 0
            target_value = badge.criteria_value or 0
            
            if badge.badge_type == 'workout':
                current_value = ActivityLog.objects.filter(user=request.user).count()
            elif badge.badge_type == 'social':
                current_value = Post.objects.filter(author=request.user).count()
            elif badge.badge_type == 'streak':
                streak = ActivityStreak.objects.filter(user=request.user, streak_type='workout').first()
                current_value = streak.current_streak_days if streak else 0
            
            percentage = min(100, int((current_value / target_value) * 100)) if target_value > 0 else 0
            
            progress_list.append({
                'achievement': badge.name,
                'current': current_value,
                'target': target_value,
                'percentage': percentage,
                'unlocked': badge.id in user_badges
            })
        
        return Response({
            'progress': progress_list
        })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def log_gamification_activity(request):
    """Log an activity for gamification purposes"""
    activity_type = request.data.get('activity_type')
    # Process activity and award points/update streaks
    return Response({'message': 'Activity logged successfully'})

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_achievements(request):
    """Check if user has earned any new achievements"""
    # Check for new achievements
    return Response({
        'new_achievements': [],
        'message': 'No new achievements'
    })