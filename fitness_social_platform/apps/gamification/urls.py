from django.urls import path
from . import views

urlpatterns = [
    # Badges
    path('badges/', views.BadgeListView.as_view(), name='badge-list'),
    path('badges/<int:pk>/', views.BadgeDetailView.as_view(), name='badge-detail'),
    path('my-badges/', views.UserBadgeListView.as_view(), name='my-badges'),
    path('badges/earned/', views.EarnedBadgeListView.as_view(), name='earned-badges'),
    
    # Streaks
    path('streaks/', views.StreakListView.as_view(), name='streak-list'),
    path('streaks/my/', views.get_my_streaks, name='my-streaks'),
    path('streaks/workout/', views.WorkoutStreakView.as_view(), name='workout-streak'),
    path('streaks/meal-log/', views.MealLogStreakView.as_view(), name='meal-log-streak'),
    path('streaks/login/', views.LoginStreakView.as_view(), name='login-streak'),
    path('streaks/update/', views.update_streaks, name='update-streaks'),
    
    # Points
    path('points/', views.UserPointsView.as_view(), name='user-points'),
    path('points/history/', views.PointsHistoryView.as_view(), name='points-history'),
    path('points/leaderboard/', views.PointsLeaderboardView.as_view(), name='points-leaderboard'),
    path('points/award/', views.award_points, name='award-points'),
    
    # Achievements
    path('achievements/', views.AchievementListView.as_view(), name='achievement-list'),
    path('achievements/unlocked/', views.UnlockedAchievementsView.as_view(), name='unlocked-achievements'),
    path('achievements/progress/', views.AchievementProgressView.as_view(), name='achievement-progress'),
    
    # Gamification actions
    path('actions/log-activity/', views.log_gamification_activity, name='log-activity'),
    path('actions/check-achievements/', views.check_achievements, name='check-achievements'),
]