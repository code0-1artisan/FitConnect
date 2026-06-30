from rest_framework import serializers
from .models import Badge, UserBadge, ActivityStreak, UserPoints, PointsHistory
from apps.users.serializers import UserSerializer

class BadgeSerializer(serializers.ModelSerializer):
    icon = serializers.SerializerMethodField()
    
    class Meta:
        model = Badge
        fields = '__all__'
    
    def get_icon(self, obj):
        """Return icon class or emoji based on badge type"""
        icons = {
            'workout': 'fa-dumbbell',
            'weight_loss': 'fa-weight',
            'streak': 'fa-fire',
            'social': 'fa-users',
            'first_time': 'fa-star',
            'milestone': 'fa-trophy',
        }
        return icons.get(obj.badge_type, 'fa-medal')

class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)
    
    class Meta:
        model = UserBadge
        fields = '__all__'
        read_only_fields = ('user', 'awarded_at')

class ActivityStreakSerializer(serializers.ModelSerializer):
    current_streak = serializers.IntegerField(source='current_streak_days', read_only=True)
    longest_streak = serializers.IntegerField(source='longest_streak_days', read_only=True)
    
    class Meta:
        model = ActivityStreak
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at')

class UserPointsSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    points_to_next_level = serializers.IntegerField(read_only=True)
    badges_count = serializers.SerializerMethodField()
    
    class Meta:
        model = UserPoints
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at')
    
    def get_badges_count(self, obj):
        return obj.user.badges.count() if hasattr(obj.user, 'badges') else 0

class PointsHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PointsHistory
        fields = '__all__'
        read_only_fields = ('user', 'created_at')