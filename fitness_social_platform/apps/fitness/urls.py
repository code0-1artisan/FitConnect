from django.urls import path
from . import views

urlpatterns = [
    path('workouts/', views.WorkoutListView.as_view(), name='workout-list'),
    path('user-workout-plans/', views.WorkoutPlanListCreateView.as_view(), name='user-workout-plan-list'),
    path('user-workout-plans/<int:pk>/', views.WorkoutPlanDetailView.as_view(), name='user-workout-plan-detail'),
    path('activity-logs/', views.ActivityLogListCreateView.as_view(), name='activity-log-list'),
    path('activity-logs/<int:pk>/', views.ActivityLogDetailView.as_view(), name='activity-log-detail'),
    path('progress/', views.ProgressTrackerListCreateView.as_view(), name='progress-list-create'),
    path('progress/<int:pk>/', views.ProgressTrackerDetailView.as_view(), name='progress-detail'),
    path('progress/summary/', views.get_progress_summary, name='progress-summary'),
    
    # Strava Integration (specific endpoints)
    path('strava/connect/', views.strava_connect, name='strava-connect'),
    path('strava/callback/', views.strava_callback, name='strava-callback'),
    path('strava/sync/', views.strava_sync, name='strava-sync'),
    
    # Fitbit Integration (specific endpoints)
    path('fitbit/connect/', views.fitbit_connect, name='fitbit-connect'),
    path('fitbit/callback/', views.fitbit_callback, name='fitbit-callback'),
    path('fitbit/sync/', views.fitbit_sync, name='fitbit-sync'),
    
    # Generic App Integration endpoints
    path('apps/<str:app_name>/connect/', views.app_connect, name='app-connect'),
    path('apps/<str:app_name>/sync/', views.app_sync, name='app-sync'),
    path('apps/<str:app_name>/disconnect/', views.app_disconnect, name='app-disconnect'),
    path('connected-apps/', views.get_connected_apps, name='connected-apps'),
]