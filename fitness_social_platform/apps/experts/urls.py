from django.urls import path
from . import views

urlpatterns = [
    # Public expert endpoints
    path('', views.ExpertProfileListView.as_view(), name='expert-list'),
    path('<int:pk>/', views.ExpertProfileDetailView.as_view(), name='expert-detail'),
    path('articles/', views.ArticleListView.as_view(), name='article-list'),
    path('articles/<int:pk>/', views.ArticleDetailView.as_view(), name='article-detail'),
    path('availability/', views.ExpertAvailabilityView.as_view(), name='expert-availability'),
    
    # Client booking endpoints
    path('bookings/', views.BookingListCreateView.as_view(), name='booking-list'),
    path('bookings/<int:pk>/', views.BookingDetailView.as_view(), name='booking-detail'),
    path('bookings/<int:pk>/cancel/', views.cancel_booking, name='cancel-booking'),
    
    # Expert-specific endpoints (require IsExpert permission)
    path('my/profile/', views.MyExpertProfileView.as_view(), name='my-expert-profile'),
    path('my/articles/', views.MyArticlesListView.as_view(), name='my-articles-list'),
    path('my/articles/<int:pk>/', views.MyArticleDetailView.as_view(), name='my-article-detail'),
    path('my/bookings/', views.MyBookingsListView.as_view(), name='my-bookings-list'),
    path('my/bookings/<int:pk>/', views.MyBookingDetailView.as_view(), name='my-booking-detail'),
    path('my/bookings/<int:pk>/confirm/', views.confirm_booking, name='confirm-booking'),
    path('my/bookings/<int:pk>/complete/', views.complete_booking, name='complete-booking'),
    path('my/stats/', views.expert_stats, name='expert-stats'),
    
    # Admin expert management endpoints
    path('admin/list/', views.AdminExpertListView.as_view(), name='admin-expert-list'),
    path('admin/<int:pk>/', views.AdminExpertDetailView.as_view(), name='admin-expert-detail'),
    path('admin/<int:pk>/verify/', views.admin_verify_expert, name='admin-verify-expert'),
]