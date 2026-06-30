from django.urls import path
from . import views

urlpatterns = [
    # =========================================================================
    # USER PROFILE ENDPOINTS
    # =========================================================================
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/complete/', views.CompleteProfileView.as_view(), name='complete-profile'),
    
    # =========================================================================
    # USER MANAGEMENT ENDPOINTS
    # =========================================================================
    path('search/', views.UserSearchView.as_view(), name='user-search'),
    path('suggestions/', views.UserSuggestionsView.as_view(), name='user-suggestions'),
    path('<str:username>/', views.UserDetailView.as_view(), name='user-detail'),
    path('<str:username>/follow/', views.follow_user, name='follow-user'),
    path('<str:username>/unfollow/', views.unfollow_user, name='unfollow-user'),
    path('<str:username>/follow-status/', views.check_follow_status, name='check-follow-status'),
    path('profile/following/', views.UserFollowingListView.as_view(), name='user-following-list'),
    path('profile/followers/', views.UserFollowersListView.as_view(), name='user-followers-list'),
    path('<str:username>/following/', views.UserFollowingListView.as_view(), name='user-following-list-by-username'),
    path('<str:username>/followers/', views.UserFollowersListView.as_view(), name='user-followers-list-by-username'),
    
    # =========================================================================
    # USER STATISTICS ENDPOINTS
    # =========================================================================
    path('profile/stats/', views.UserStatsView.as_view(), name='user-stats'),
    path('profile/activity/', views.UserActivityView.as_view(), name='user-activity'),
    
    # =========================================================================
    # PRIVACY & SETTINGS ENDPOINTS
    # =========================================================================
    path('profile/privacy/', views.PrivacySettingsView.as_view(), name='privacy-settings'),
    path('profile/notifications/', views.NotificationSettingsView.as_view(), name='notification-settings'),
    
    # =========================================================================
    # ACCOUNT MANAGEMENT ENDPOINTS
    # =========================================================================
    path('deactivate/', views.DeactivateAccountView.as_view(), name='deactivate-account'),
    path('delete/', views.DeleteAccountView.as_view(), name='delete-account'),
    path('export-data/', views.ExportUserDataView.as_view(), name='export-data'),
    
    # =========================================================================
    # COVER PHOTO ENDPOINTS
    # =========================================================================
    path('profile/cover-photo/', views.upload_cover_photo, name='upload-cover-photo'),
    path('profile/cover-photo/delete/', views.delete_cover_photo, name='delete-cover-photo'),
    
    # =========================================================================
    # ADMIN USER MANAGEMENT ENDPOINTS
    # =========================================================================
    path('admin/list/', views.AdminUserListView.as_view(), name='admin-user-list'),
    path('admin/stats/', views.admin_stats, name='admin-stats'),
    path('admin/verify/<int:user_id>/', views.AdminVerifyUserView.as_view(), name='admin-verify-user'),
    path('admin/delete/<int:user_id>/', views.AdminDeleteUserView.as_view(), name='admin-delete-user'),
]