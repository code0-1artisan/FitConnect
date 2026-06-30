from rest_framework import serializers
from .models import Workout, UserWorkoutPlan, ActivityLog, ProgressTracker, ConnectedApp

class WorkoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workout
        fields = '__all__'

class WorkoutPlanSerializer(serializers.ModelSerializer):
    workout = WorkoutSerializer(read_only=True)
    workout_id = serializers.PrimaryKeyRelatedField(
        queryset=Workout.objects.all(), 
        source='workout', 
        write_only=True
    )
    
    class Meta:
        model = UserWorkoutPlan
        fields = '__all__'
        read_only_fields = ('user', 'created_at')

class ActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = '__all__'
        read_only_fields = ('user', 'created_at')

class ProgressTrackerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgressTracker
        fields = '__all__'
        read_only_fields = ('user', 'created_at')

class ConnectedAppSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConnectedApp
        fields = '__all__'
        read_only_fields = ('user', 'connected_at', 'last_sync_at')