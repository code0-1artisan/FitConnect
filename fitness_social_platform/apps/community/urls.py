from django.urls import path
from . import views

urlpatterns = [
    path('groups/', views.CommunityGroupListCreateView.as_view(), name='group-list'),
    path('groups/<int:pk>/', views.CommunityGroupDetailView.as_view(), name='group-detail'),
    path('groups/<int:pk>/join/', views.join_group, name='join-group'),
    path('groups/<int:pk>/leave/', views.leave_group, name='leave-group'),
    path('challenges/', views.ChallengeListCreateView.as_view(), name='challenge-list'),
    path('challenges/<int:pk>/', views.ChallengeDetailView.as_view(), name='challenge-detail'),
    path('challenges/<int:pk>/join/', views.join_challenge, name='join-challenge'),
    path('challenges/<int:pk>/leave/', views.leave_challenge, name='leave-challenge'),
    path('events/', views.EventListCreateView.as_view(), name='event-list'),
    path('events/<int:pk>/', views.EventDetailView.as_view(), name='event-detail'),
    path('events/<int:pk>/join/', views.join_event, name='join-event'),
    path('events/<int:pk>/leave/', views.leave_event, name='leave-event'),
    path('events/<int:pk>/participants/', views.get_event_participants, name='event-participants'),
    path('events/friends/', views.get_friends_events, name='friends-events'),
    path('leaderboard/', views.get_leaderboard, name='leaderboard'),
]