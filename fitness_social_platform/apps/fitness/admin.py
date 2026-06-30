from django.contrib import admin
from .models import Workout, UserWorkoutPlan, ActivityLog, ProgressTracker, ConnectedApp

@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'difficulty_level')
    list_filter = ('category', 'difficulty_level')
    search_fields = ('name', 'name_bn')

@admin.register(UserWorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):
    list_display = ('user', 'workout', 'day_of_week')
    list_filter = ('day_of_week',)

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'date_time', 'duration_minutes')
    list_filter = ('activity_type', 'source')

@admin.register(ProgressTracker)
class ProgressTrackerAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'weight_kg')
    list_filter = ('date',)

@admin.register(ConnectedApp)
class ConnectedAppAdmin(admin.ModelAdmin):
    list_display = ('user', 'app_name', 'is_active')
    list_filter = ('app_name', 'is_active')