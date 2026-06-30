from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q, Count, Sum
from django.utils import timezone
from .models import CommunityGroup, GroupMember, Challenge, ChallengeParticipant, Event, EventParticipant
from .serializers import (
    CommunityGroupSerializer, ChallengeSerializer, 
    ChallengeParticipantSerializer, EventSerializer, EventParticipantSerializer
)

class CommunityGroupListCreateView(generics.ListCreateAPIView):
    serializer_class = CommunityGroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = CommunityGroup.objects.all()
        search = self.request.query_params.get('search')
        
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search)
            )
        
        return queryset.annotate(members_count=Count('members'))
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def perform_create(self, serializer):
        group = serializer.save(creator=self.request.user)
        # Creator becomes admin member
        GroupMember.objects.create(group=group, user=self.request.user, role='admin')

class ChallengeListCreateView(generics.ListCreateAPIView):
    serializer_class = ChallengeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Challenge.objects.all()
        status_filter = self.request.query_params.get('status')
        challenge_type = self.request.query_params.get('type')
        
        today = timezone.now().date()
        
        if status_filter == 'active':
            queryset = queryset.filter(start_date__lte=today, end_date__gte=today)
        elif status_filter == 'upcoming':
            queryset = queryset.filter(start_date__gt=today)
        elif status_filter == 'completed':
            queryset = queryset.filter(end_date__lt=today)
        
        if challenge_type:
            queryset = queryset.filter(challenge_type=challenge_type)
        
        return queryset.annotate(participants_count=Count('participants'))
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def join_group(request, pk):
    try:
        group = CommunityGroup.objects.get(pk=pk)
        member, created = GroupMember.objects.get_or_create(
            group=group, 
            user=request.user
        )
        
        if created:
            return Response(
                {'message': f'Successfully joined {group.name}'}, 
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'message': 'Already a member'}, 
                status=status.HTTP_200_OK
            )
    
    except CommunityGroup.DoesNotExist:
        return Response(
            {'error': 'Group not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def join_challenge(request, pk):
    try:
        challenge = Challenge.objects.get(pk=pk)
        participant, created = ChallengeParticipant.objects.get_or_create(
            challenge=challenge, 
            user=request.user
        )
        
        if created:
            return Response(
                {
                    'message': f'Successfully joined {challenge.title}',
                    'participant_id': participant.id
                }, 
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'message': 'Already participating'}, 
                status=status.HTTP_200_OK
            )
    
    except Challenge.DoesNotExist:
        return Response(
            {'error': 'Challenge not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_leaderboard(request):
    leaderboard_type = request.query_params.get('type', 'steps')
    period = request.query_params.get('period', 'weekly')
    scope = request.query_params.get('scope', 'global')
    
    # This would implement complex leaderboard logic
    # For now, return mock data
    return Response({
        'period': period,
        'type': leaderboard_type,
        'start_date': '2025-11-04',
        'end_date': '2025-11-10',
        'leaderboard': [
            {
                'rank': 1,
                'user': {
                    'id': 25,
                    'username': 'walker_pro',
                    'profile_picture': '/media/profiles/walker.jpg'
                },
                'total_steps': 85000,
                'is_current_user': False
            },
            {
                'rank': 2,
                'user': {
                    'id': request.user.id,
                    'username': request.user.username,
                    'profile_picture': request.user.profile.profile_picture.url if request.user.profile.profile_picture else None
                },
                'total_steps': 78500,
                'is_current_user': True
            }
        ],
        'my_rank': 2,
        'my_total': 78500
    })

# ===================================================================
# Additional Missing Views
# ===================================================================

class CommunityGroupDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a community group"""
    queryset = CommunityGroup.objects.all()
    serializer_class = CommunityGroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return CommunityGroup.objects.annotate(members_count=Count('members'))
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class ChallengeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a single challenge"""
    queryset = Challenge.objects.all()
    serializer_class = ChallengeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Challenge.objects.annotate(participants_count=Count('participants'))
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def leave_group(request, pk):
    """Leave a community group"""
    try:
        group = CommunityGroup.objects.get(pk=pk)
        member = GroupMember.objects.filter(group=group, user=request.user).first()
        
        if member:
            member.delete()
            return Response(
                {'message': f'Successfully left {group.name}'}, 
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {'error': 'Not a member of this group'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    except CommunityGroup.DoesNotExist:
        return Response(
            {'error': 'Group not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def leave_challenge(request, pk):
    """Leave a challenge"""
    try:
        challenge = Challenge.objects.get(pk=pk)
        participant = ChallengeParticipant.objects.filter(
            challenge=challenge, 
            user=request.user
        ).first()
        
        if participant:
            participant.delete()
            return Response(
                {'message': f'Successfully left {challenge.title}'}, 
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {'error': 'Not participating in this challenge'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    except Challenge.DoesNotExist:
        return Response(
            {'error': 'Challenge not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

# ===================================================================
# EVENT VIEWS
# ===================================================================

class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Event.objects.all()
        status_filter = self.request.query_params.get('status')
        event_type = self.request.query_params.get('type')
        group_id = self.request.query_params.get('group')
        
        today = timezone.now()
        
        if status_filter == 'upcoming':
            queryset = queryset.filter(start_datetime__gt=today, status='upcoming')
        elif status_filter == 'ongoing':
            queryset = queryset.filter(
                start_datetime__lte=today, 
                end_datetime__gte=today,
                status__in=['upcoming', 'ongoing']
            )
        elif status_filter == 'completed':
            queryset = queryset.filter(end_datetime__lt=today).exclude(status='cancelled')
        elif status_filter == 'cancelled':
            queryset = queryset.filter(status='cancelled')
        
        if event_type:
            queryset = queryset.filter(event_type=event_type)
        
        if group_id:
            queryset = queryset.filter(group_id=group_id)
        
        return queryset.select_related('creator', 'group').prefetch_related('participants', 'participants__user')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def perform_create(self, serializer):
        event = serializer.save(creator=self.request.user)
        # Auto-update status based on datetime
        today = timezone.now()
        if event.start_datetime <= today <= event.end_datetime:
            event.status = 'ongoing'
        elif event.end_datetime < today:
            event.status = 'completed'
        event.save()

class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a single event"""
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Event.objects.select_related('creator', 'group').prefetch_related('participants', 'participants__user')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def perform_update(self, serializer):
        event = serializer.save()
        # Auto-update status based on datetime
        today = timezone.now()
        if event.status != 'cancelled':
            if event.start_datetime <= today <= event.end_datetime:
                event.status = 'ongoing'
            elif event.end_datetime < today:
                event.status = 'completed'
            elif event.start_datetime > today:
                event.status = 'upcoming'
            event.save()

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def join_event(request, pk):
    """Join an event with RSVP status"""
    try:
        event = Event.objects.get(pk=pk)
        
        # Check if event is full
        if event.max_participants:
            going_count = event.participants.filter(rsvp_status='going').count()
            if going_count >= event.max_participants:
                return Response(
                    {'error': 'Event is full'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Check if event is cancelled
        if event.status == 'cancelled':
            return Response(
                {'error': 'Cannot join a cancelled event'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        rsvp_status = request.data.get('rsvp_status', 'going')
        
        participant, created = EventParticipant.objects.get_or_create(
            event=event, 
            user=request.user,
            defaults={'rsvp_status': rsvp_status}
        )
        
        if not created:
            # Update RSVP status if already participating
            participant.rsvp_status = rsvp_status
            participant.save()
            return Response(
                {
                    'message': f'RSVP status updated to {rsvp_status}',
                    'participant_id': participant.id,
                    'rsvp_status': rsvp_status
                }, 
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {
                    'message': f'Successfully joined {event.title}',
                    'participant_id': participant.id,
                    'rsvp_status': rsvp_status
                }, 
                status=status.HTTP_201_CREATED
            )
    
    except Event.DoesNotExist:
        return Response(
            {'error': 'Event not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def leave_event(request, pk):
    """Leave an event"""
    try:
        event = Event.objects.get(pk=pk)
        participant = EventParticipant.objects.filter(
            event=event, 
            user=request.user
        ).first()
        
        if participant:
            participant.delete()
            return Response(
                {'message': f'Successfully left {event.title}'}, 
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {'error': 'Not participating in this event'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    except Event.DoesNotExist:
        return Response(
            {'error': 'Event not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_event_participants(request, pk):
    """Get list of event participants"""
    try:
        event = Event.objects.get(pk=pk)
        participants = event.participants.select_related('user', 'user__profile').all()
        serializer = EventParticipantSerializer(participants, many=True)
        return Response({
            'event_id': event.id,
            'event_title': event.title,
            'participants': serializer.data,
            'total_count': participants.count(),
            'going_count': participants.filter(rsvp_status='going').count(),
            'maybe_count': participants.filter(rsvp_status='maybe').count(),
        })
    except Event.DoesNotExist:
        return Response(
            {'error': 'Event not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_friends_events(request):
    """Get events that friends are attending (suggested events)"""
    from apps.social.models import Follow
    
    # Get list of users the current user is following (friends)
    friends = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
    
    if not friends:
        return Response({
            'events': [],
            'message': 'No friends found. Follow users to see events they are attending.'
        })
    
    # Get events where friends are participating
    friend_participants = EventParticipant.objects.filter(
        user__in=friends,
        rsvp_status__in=['going', 'maybe']
    ).values_list('event', flat=True).distinct()
    
    # Get events that friends are attending, excluding events user is already participating in
    events = Event.objects.filter(
        id__in=friend_participants
    ).exclude(
        participants__user=request.user
    ).exclude(
        status='cancelled'
    ).filter(
        end_datetime__gte=timezone.now()  # Only upcoming/ongoing events
    ).select_related('creator', 'group').prefetch_related(
        'participants', 'participants__user', 'participants__user__profile'
    ).order_by('start_datetime')
    
    serializer = EventSerializer(events, many=True, context={'request': request})
    
    return Response({
        'events': serializer.data,
        'count': len(serializer.data)
    })