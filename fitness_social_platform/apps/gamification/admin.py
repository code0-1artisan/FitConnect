from django.contrib import admin
from .models import Badge, UserBadge, ActivityStreak, UserPoints, PointsHistory

@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('name', 'badge_type', 'criteria_value')
    list_filter = ('badge_type',)

@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'awarded_at')
    list_filter = ('awarded_at',)

@admin.register(ActivityStreak)
class ActivityStreakAdmin(admin.ModelAdmin):
    list_display = ('user', 'streak_type', 'current_streak_days', 'longest_streak_days')
    list_filter = ('streak_type',)

@admin.register(UserPoints)
class UserPointsAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_points', 'level')
    ordering = ('-total_points',)

@admin.register(PointsHistory)
class PointsHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'points', 'activity_type', 'description', 'created_at')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('user__username', 'description')