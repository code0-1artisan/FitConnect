from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
from . import views
from . import admin_views

urlpatterns = [
    # =========================================================================
    # AUTHENTICATION ENDPOINTS
    # =========================================================================
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('verify/', TokenVerifyView.as_view(), name='token_verify'),
    
    # =========================================================================
    # PASSWORD MANAGEMENT ENDPOINTS
    # =========================================================================
    path('password-reset/', views.PasswordResetRequestView.as_view(), name='password-reset'),
    path('password-reset-confirm/', views.PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('password-reset-validate/', views.validate_reset_token, name='password-reset-validate'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    
    # =========================================================================
    # EMAIL VERIFICATION ENDPOINTS
    # =========================================================================
    path('verify-email/', views.verify_email, name='verify-email'),
    path('resend-verification/', views.resend_verification_email, name='resend-verification'),
    
    # =========================================================================
    # ADMIN ENDPOINTS
    # =========================================================================
    path('admin/stats/', views.admin_stats, name='admin-stats'),
    path('admin/users/', admin_views.admin_users_list, name='admin-users-list'),
    path('admin/users/<int:user_id>/', admin_views.admin_user_detail, name='admin-user-detail'),
    path('admin/users/<int:user_id>/role/', admin_views.admin_update_user_role, name='admin-update-role'),
    path('admin/users/<int:user_id>/status/', admin_views.admin_update_user_status, name='admin-update-status'),
    path('admin/settings/', admin_views.admin_system_settings, name='admin-settings'),
    path('admin/maintenance/', admin_views.admin_toggle_maintenance, name='admin-maintenance'),
    
    # =========================================================================
    # SOCIAL AUTHENTICATION ENDPOINTS (Future Implementation)
    # =========================================================================
    path('social/google/', views.google_auth, name='google-auth'),
    path('social/facebook/', views.facebook_auth, name='facebook-auth'),
]