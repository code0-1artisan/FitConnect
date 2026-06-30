from django.urls import path, include
from . import views

urlpatterns = [
    path('posts/', views.PostListCreateView.as_view(), name='post-list-create'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='post-detail'),
    path('posts/<int:pk>/like/', views.like_post, name='like-create'),
    path('posts/<int:pk>/unlike/', views.unlike_post, name='like-delete'),
    path('posts/<int:post_id>/comments/', views.CommentListCreateView.as_view(), name='comment-list-create'),
    path('posts/<int:post_id>/comments/<int:pk>/', views.CommentDetailView.as_view(), name='comment-detail'),
    
    path('feed/', views.FeedView.as_view(), name='user-feed'),
    path('users/<str:username>/posts/', views.UserPostsView.as_view(), name='user-posts'),
    
    path('follow/<str:username>/', views.follow_user, name='follow-user'),
    path('unfollow/<str:username>/', views.unfollow_user, name='unfollow-user'),
    
    path('share/workout-plan/<int:plan_id>/', views.share_workout_plan, name='share-workout-plan'),
    path('share/meal-log/<int:meal_log_id>/', views.share_meal_log, name='share-meal-log'),
]