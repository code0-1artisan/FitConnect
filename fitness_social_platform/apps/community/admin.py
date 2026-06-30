from django.contrib import admin
from .models import CommunityGroup, GroupMember, Challenge, ChallengeParticipant, Event, EventParticipant

@admin.register(CommunityGroup)
class CommunityGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'creator', 'group_type', 'created_at')
    list_filter = ('group_type',)

@admin.register(GroupMember)
class GroupMemberAdmin(admin.ModelAdmin):
    list_display = ('group', 'user', 'role', 'joined_at')
    list_filter = ('role',)

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'challenge_type', 'goal_type', 'start_date', 'end_date')
    list_filter = ('challenge_type', 'goal_type')

@admin.register(ChallengeParticipant)
class ChallengeParticipantAdmin(admin.ModelAdmin):
    list_display = ('challenge', 'user', 'current_progress', 'completed')
    list_filter = ('completed',)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'status', 'start_datetime', 'creator', 'created_at')
    list_filter = ('event_type', 'status', 'start_datetime')
    search_fields = ('title', 'description', 'location')
    date_hierarchy = 'start_datetime'

@admin.register(EventParticipant)
class EventParticipantAdmin(admin.ModelAdmin):
    list_display = ('event', 'user', 'rsvp_status', 'checked_in', 'joined_at')
    list_filter = ('rsvp_status', 'checked_in')