from rest_framework import serializers
from .models import CommunityGroup, GroupMember, Challenge, ChallengeParticipant, Event, EventParticipant
from apps.users.serializers import UserSerializer

class GroupMemberSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = GroupMember
        fields = '__all__'

class CommunityGroupSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    members_count = serializers.SerializerMethodField()
    is_member = serializers.SerializerMethodField()
    
    class Meta:
        model = CommunityGroup
        fields = '__all__'
        read_only_fields = ('creator', 'created_at')
    
    def get_members_count(self, obj):
        return obj.members.count()
    
    def get_is_member(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.members.filter(user=request.user).exists()
        return False

class ChallengeParticipantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = ChallengeParticipant
        fields = '__all__'
        read_only_fields = ('user', 'joined_at', 'completed_at')

class ChallengeSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    participants_count = serializers.SerializerMethodField()
    is_participating = serializers.SerializerMethodField()
    my_progress = serializers.SerializerMethodField()
    
    class Meta:
        model = Challenge
        fields = '__all__'
        read_only_fields = ('creator', 'created_at')
    
    def get_participants_count(self, obj):
        return obj.participants.count()
    
    def get_is_participating(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.participants.filter(user=request.user).exists()
        return False
    
    def get_my_progress(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            participant = obj.participants.filter(user=request.user).first()
            return participant.current_progress if participant else 0
        return 0

class EventParticipantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = EventParticipant
        fields = '__all__'
        read_only_fields = ('user', 'joined_at', 'checked_in_at')

class EventSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    participants_count = serializers.SerializerMethodField()
    is_participating = serializers.SerializerMethodField()
    my_rsvp_status = serializers.SerializerMethodField()
    is_full = serializers.SerializerMethodField()
    can_join = serializers.SerializerMethodField()
    friends_attending = serializers.SerializerMethodField()
    friends_attending_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Event
        fields = '__all__'
        read_only_fields = ('creator', 'created_at', 'updated_at', 'status')
    
    def get_participants_count(self, obj):
        return obj.participants.filter(rsvp_status='going').count()
    
    def get_is_participating(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.participants.filter(user=request.user).exists()
        return False
    
    def get_my_rsvp_status(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            participant = obj.participants.filter(user=request.user).first()
            return participant.rsvp_status if participant else None
        return None
    
    def get_is_full(self, obj):
        if obj.max_participants:
            going_count = obj.participants.filter(rsvp_status='going').count()
            return going_count >= obj.max_participants
        return False
    
    def get_can_join(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        # Check if already participating
        if obj.participants.filter(user=request.user).exists():
            return False
        
        # Check if event is full
        if self.get_is_full(obj):
            return False
        
        # Check if event is cancelled
        if obj.status == 'cancelled':
            return False
        
        return True
    
    def get_friends_attending(self, obj):
        """Get list of friends who are attending this event"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return []
        
        # Get list of users the current user is following (friends)
        from apps.social.models import Follow
        friends = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
        
        # Get participants who are friends
        friend_participants = obj.participants.filter(
            user__in=friends,
            rsvp_status__in=['going', 'maybe']
        ).select_related('user', 'user__profile')
        
        # Return simplified friend info
        result = []
        for participant in friend_participants:
            profile_picture = None
            if hasattr(participant.user, 'profile') and participant.user.profile.profile_picture:
                try:
                    profile_picture = participant.user.profile.profile_picture.url
                except:
                    profile_picture = None
            
            result.append({
                'id': participant.user.id,
                'username': participant.user.username,
                'first_name': participant.user.first_name,
                'last_name': participant.user.last_name,
                'profile_picture': profile_picture,
                'rsvp_status': participant.rsvp_status
            })
        return result
    
    def get_friends_attending_count(self, obj):
        """Get count of friends attending this event"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return 0
        
        # Get list of users the current user is following (friends)
        from apps.social.models import Follow
        friends = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
        
        # Count participants who are friends
        return obj.participants.filter(
            user__in=friends,
            rsvp_status__in=['going', 'maybe']
        ).count()