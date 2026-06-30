from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q, Sum
from django.utils import timezone
from decimal import Decimal
from .models import ExpertProfile, Article, Booking
from .serializers import ExpertProfileSerializer, ArticleSerializer, BookingSerializer
from .permissions import IsExpert

class ExpertProfileListView(generics.ListAPIView):
    serializer_class = ExpertProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = ExpertProfile.objects.filter(is_verified=True)
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(user__username__icontains=search) |
                Q(title__icontains=search) |
                Q(bio__icontains=search) |
                Q(specializations__icontains=search) |
                Q(location__icontains=search) |
                Q(certifications__icontains=search)
            )
        
        # Filtering
        expert_type = self.request.query_params.get('type')
        location = self.request.query_params.get('location')
        min_rating = self.request.query_params.get('min_rating')
        verified = self.request.query_params.get('verified')
        
        if expert_type:
            queryset = queryset.filter(expert_type=expert_type)
        if location:
            queryset = queryset.filter(location__icontains=location)
        if min_rating:
            queryset = queryset.filter(rating__gte=min_rating)
        if verified:
            queryset = queryset.filter(is_verified=verified.lower() == 'true')
        
        return queryset.select_related('user').order_by('-rating', '-total_reviews')

class ExpertProfileDetailView(generics.RetrieveAPIView):
    serializer_class = ExpertProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = ExpertProfile.objects.filter(is_verified=True)

class MyExpertProfileView(generics.RetrieveUpdateAPIView):
    """Get or update current expert's profile"""
    serializer_class = ExpertProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsExpert]
    
    def get_object(self):
        return self.request.user.expert_profile

class ArticleListView(generics.ListAPIView):
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Article.objects.filter(is_published=True)
        
        category = self.request.query_params.get('category')
        published = self.request.query_params.get('published')
        
        if category:
            queryset = queryset.filter(category=category)
        if published:
            queryset = queryset.filter(is_published=published.lower() == 'true')
        
        return queryset.select_related('author__user')

class ArticleDetailView(generics.RetrieveAPIView):
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Article.objects.filter(is_published=True)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.views_count += 1
        instance.save()
        return super().retrieve(request, *args, **kwargs)

class MyArticlesListView(generics.ListCreateAPIView):
    """Get or create articles for current expert"""
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticated, IsExpert]
    
    def get_queryset(self):
        return Article.objects.filter(author=self.request.user.expert_profile).order_by('-created_at')
    
    def perform_create(self, serializer):
        expert_profile = self.request.user.expert_profile
        serializer.save(author=expert_profile)

class MyArticleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, or delete an article for current expert"""
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticated, IsExpert]
    
    def get_queryset(self):
        return Article.objects.filter(author=self.request.user.expert_profile)
    
    def perform_update(self, serializer):
        # If publishing for the first time, set published_at
        instance = self.get_object()
        is_publishing = serializer.validated_data.get('is_published', False)
        if not instance.is_published and is_publishing:
            instance.published_at = timezone.now()
            instance.save()
        serializer.save()

class BookingListCreateView(generics.ListCreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Booking.objects.filter(client=self.request.user).select_related(
            'expert', 'expert__user', 'client'
        ).order_by('-appointment_datetime')
        return queryset
    
    def create(self, request, *args, **kwargs):
        print("=" * 50)
        print("BOOKING CREATION REQUEST")
        print("=" * 50)
        print(f"Request data: {request.data}")
        print(f"Request user: {request.user}")
        
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            print("=" * 50)
            print("SERIALIZER VALIDATION ERRORS:")
            print("=" * 50)
            print(f"Errors: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        print("Serializer is valid!")
        try:
            self.perform_create(serializer)
            headers = self.get_success_headers(serializer.data)
            print("Booking created successfully!")
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        except Exception as e:
            print("=" * 50)
            print("EXCEPTION DURING BOOKING CREATION:")
            print("=" * 50)
            import traceback
            print(f"Error: {e}")
            traceback.print_exc()
            return Response({'detail': f'An unexpected error occurred: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def perform_create(self, serializer):
        expert = serializer.validated_data['expert']
        # Calculate payment amount based on duration and hourly rate
        duration_minutes = serializer.validated_data.get('duration_minutes', 60)
        # Convert float division result to Decimal to avoid type mismatch
        duration_hours = Decimal(str(duration_minutes / 60))
        payment_amount = expert.hourly_rate * duration_hours
        
        serializer.save(
            client=self.request.user,
            payment_amount=payment_amount,
            status='pending'
        )

class MyBookingsListView(generics.ListAPIView):
    """Get bookings for current expert"""
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated, IsExpert]
    
    def get_queryset(self):
        expert_profile = self.request.user.expert_profile
        queryset = Booking.objects.filter(expert=expert_profile).select_related(
            'client', 'expert', 'expert__user'
        ).order_by('-appointment_datetime')
        
        # Filter by status if provided
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset

class MyBookingDetailView(generics.RetrieveUpdateAPIView):
    """Get or update a booking for current expert"""
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated, IsExpert]
    
    def get_queryset(self):
        expert_profile = self.request.user.expert_profile
        return Booking.objects.filter(expert=expert_profile).select_related(
            'client', 'expert', 'expert__user'
        )
    
    def perform_update(self, serializer):
        # Experts can only update status and meeting_link
        allowed_fields = ['status', 'meeting_link', 'notes']
        for field in allowed_fields:
            if field in serializer.validated_data:
                setattr(serializer.instance, field, serializer.validated_data[field])
        serializer.instance.save()

class BookingDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve or update a booking"""
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Booking.objects.filter(client=self.request.user)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def cancel_booking(request, pk):
    """Cancel a booking"""
    try:
        booking = Booking.objects.get(pk=pk, client=request.user)
        
        if booking.status in ['completed', 'cancelled']:
            return Response(
                {'error': 'Cannot cancel this booking'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'cancelled'
        booking.save()
        
        return Response(
            {'message': 'Booking cancelled successfully'}, 
            status=status.HTTP_200_OK
        )
    
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, IsExpert])
def confirm_booking(request, pk):
    """Confirm a booking (expert only)"""
    try:
        expert_profile = request.user.expert_profile
        booking = Booking.objects.get(pk=pk, expert=expert_profile)
        
        if booking.status != 'pending':
            return Response(
                {'error': 'Only pending bookings can be confirmed'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'confirmed'
        booking.save()
        
        return Response(
            {'message': 'Booking confirmed successfully'}, 
            status=status.HTTP_200_OK
        )
    
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, IsExpert])
def complete_booking(request, pk):
    """Complete a booking (expert only)"""
    try:
        expert_profile = request.user.expert_profile
        booking = Booking.objects.get(pk=pk, expert=expert_profile)
        
        if booking.status not in ['confirmed', 'pending']:
            return Response(
                {'error': 'Only confirmed or pending bookings can be completed'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'completed'
        booking.save()
        
        return Response(
            {'message': 'Booking completed successfully'}, 
            status=status.HTTP_200_OK
        )
    
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )

class ExpertAvailabilityView(generics.GenericAPIView):
    """Get expert availability"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        expert_id = request.query_params.get('expert_id')
        date = request.query_params.get('date')
        
        # Placeholder - implement real availability logic
        return Response({
            'expert_id': expert_id,
            'date': date,
            'available_slots': [
                {'time': '09:00', 'available': True},
                {'time': '10:00', 'available': True},
                {'time': '11:00', 'available': False},
                {'time': '14:00', 'available': True},
                {'time': '15:00', 'available': True},
            ]
        })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated, IsExpert])
def expert_stats(request):
    """Get statistics for current expert"""
    expert_profile = request.user.expert_profile
    
    stats = {
        'total_bookings': Booking.objects.filter(expert=expert_profile).count(),
        'pending_bookings': Booking.objects.filter(expert=expert_profile, status='pending').count(),
        'confirmed_bookings': Booking.objects.filter(expert=expert_profile, status='confirmed').count(),
        'completed_bookings': Booking.objects.filter(expert=expert_profile, status='completed').count(),
        'total_articles': Article.objects.filter(author=expert_profile).count(),
        'published_articles': Article.objects.filter(author=expert_profile, is_published=True).count(),
        'total_views': Article.objects.filter(author=expert_profile).aggregate(
            total_views=Sum('views_count')
        ).get('total_views') or 0,
        'rating': float(expert_profile.rating) if expert_profile.rating else 0.0,
        'total_reviews': expert_profile.total_reviews,
    }
    
    return Response(stats)

# ============================================================================
# ADMIN EXPERT MANAGEMENT ENDPOINTS
# ============================================================================

class AdminExpertListView(generics.ListCreateAPIView):
    """Admin: List all experts or create new expert profile"""
    serializer_class = ExpertProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Only admins/staff can access
        if not (self.request.user.is_staff or self.request.user.is_superuser):
            return ExpertProfile.objects.none()
        
        queryset = ExpertProfile.objects.all().select_related('user')
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(user__username__icontains=search) |
                Q(user__email__icontains=search) |
                Q(title__icontains=search) |
                Q(bio__icontains=search) |
                Q(specializations__icontains=search) |
                Q(location__icontains=search)
            )
        
        # Filtering
        expert_type = self.request.query_params.get('type')
        verified = self.request.query_params.get('verified')
        
        if expert_type:
            queryset = queryset.filter(expert_type=expert_type)
        if verified is not None:
            queryset = queryset.filter(is_verified=verified.lower() == 'true')
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        # Only admins/staff can create
        if not (self.request.user.is_staff or self.request.user.is_superuser):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admins can create expert profiles")
        
        user_id = self.request.data.get('user_id')
        if not user_id:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({'user_id': 'user_id is required'})
        
        from apps.users.models import User
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({'user_id': 'User not found'})
        
        # Check if user already has expert profile
        if hasattr(user, 'expert_profile'):
            from rest_framework.exceptions import ValidationError
            raise ValidationError({'user_id': 'User already has an expert profile'})
        
        # Create expert profile (is_expert is computed from expert_profile existence)
        serializer.save(user=user)

class AdminExpertDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin: Get, update, or delete expert profile"""
    serializer_class = ExpertProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = ExpertProfile.objects.all()
    
    def get_queryset(self):
        # Only admins/staff can access
        if not (self.request.user.is_staff or self.request.user.is_superuser):
            return ExpertProfile.objects.none()
        return ExpertProfile.objects.all().select_related('user')
    
    def perform_update(self, serializer):
        # Only admins/staff can update
        if not (self.request.user.is_staff or self.request.user.is_superuser):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admins can update expert profiles")
        serializer.save()
    
    def perform_destroy(self, instance):
        # Only admins/staff can delete
        if not (self.request.user.is_staff or self.request.user.is_superuser):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admins can delete expert profiles")
        
        # Delete expert profile (is_expert is computed from expert_profile existence)
        instance.delete()

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def admin_verify_expert(request, pk):
    """Admin: Verify or unverify an expert"""
    if not (request.user.is_staff or request.user.is_superuser):
        return Response(
            {'error': 'Admin access required'}, 
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        expert_profile = ExpertProfile.objects.get(pk=pk)
    except ExpertProfile.DoesNotExist:
        return Response(
            {'error': 'Expert profile not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    is_verified = request.data.get('is_verified', True)
    expert_profile.is_verified = is_verified
    expert_profile.save()
    
    return Response({
        'message': f'Expert {"verified" if is_verified else "unverified"} successfully',
        'is_verified': expert_profile.is_verified
    })