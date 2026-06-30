from django.db import models
from apps.users.models import User

class CommunityGroup(models.Model):
    GROUP_TYPES = [
        ('public', 'Public'),
        ('private', 'Private'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')
    group_type = models.CharField(max_length=10, choices=GROUP_TYPES, default='public')
    cover_image = models.ImageField(upload_to='groups/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'community_communitygroup'

class GroupMember(models.Model):
    ROLES = [
        ('admin', 'Admin'),
        ('moderator', 'Moderator'),
        ('member', 'Member'),
    ]
    
    group = models.ForeignKey(CommunityGroup, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='group_memberships')
    role = models.CharField(max_length=10, choices=ROLES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'community_groupmember'
        unique_together = ('group', 'user')

class Challenge(models.Model):
    CHALLENGE_TYPES = [
        ('individual', 'Individual'),
        ('group', 'Group'),
        ('platform_wide', 'Platform Wide'),
    ]
    
    GOAL_TYPES = [
        ('steps', 'Steps'),
        ('workouts', 'Workouts'),
        ('calories', 'Calories'),
        ('weight_loss', 'Weight Loss'),
        ('distance', 'Distance'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_challenges')
    challenge_type = models.CharField(max_length=15, choices=CHALLENGE_TYPES, default='individual')
    goal_type = models.CharField(max_length=15, choices=GOAL_TYPES)
    goal_value = models.IntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    group = models.ForeignKey(CommunityGroup, on_delete=models.CASCADE, null=True, blank=True)
    image = models.ImageField(upload_to='challenges/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'community_challenge'

class ChallengeParticipant(models.Model):
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='challenge_participations')
    current_progress = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    joined_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'community_challengeparticipant'
        unique_together = ('challenge', 'user')

class Event(models.Model):
    EVENT_TYPES = [
        ('workout', 'Workout Session'),
        ('meetup', 'Meetup'),
        ('workshop', 'Workshop'),
        ('competition', 'Competition'),
        ('social', 'Social Gathering'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_events')
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, default='meetup')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='upcoming')
    
    # Date and time
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    
    # Location
    location = models.CharField(max_length=200, blank=True)
    location_url = models.URLField(blank=True, null=True, help_text='Google Maps or other location link')
    
    # Capacity and registration
    max_participants = models.IntegerField(null=True, blank=True, help_text='Leave empty for unlimited')
    requires_registration = models.BooleanField(default=True)
    
    # Media
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    
    # Group association (optional)
    group = models.ForeignKey(CommunityGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'community_event'
        ordering = ['start_datetime']
    
    def __str__(self):
        return f"{self.title} - {self.start_datetime}"

class EventParticipant(models.Model):
    RSVP_STATUS = [
        ('going', 'Going'),
        ('maybe', 'Maybe'),
        ('not_going', 'Not Going'),
    ]
    
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='event_participations')
    rsvp_status = models.CharField(max_length=10, choices=RSVP_STATUS, default='going')
    joined_at = models.DateTimeField(auto_now_add=True)
    checked_in = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'community_eventparticipant'
        unique_together = ('event', 'user')
    
    def __str__(self):
        return f"{self.user.username} - {self.event.title} ({self.rsvp_status})"