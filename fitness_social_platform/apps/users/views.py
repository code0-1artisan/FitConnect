from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.conf import settings
from django.utils.crypto import get_random_string
from django.utils import timezone
from datetime import timedelta
from django.db.models import Q

from .models import User, UserProfile
from apps.social.models import Follow
from .serializers import (
    UserRegistrationSerializer, 
    UserLoginSerializer, 
    UserSerializer, 
    UserProfileSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    ChangePasswordSerializer
)
from .permissions import IsOwnerOrReadOnly

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register_user(request):
    """
    Register a new user account and send verification email.
    Email verification is REQUIRED for first-time registration.
    Users must verify their email before they can login for the first time.
    Once verified, they can login normally without re-verification.
    """
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Auto-verify admin/superuser accounts - skip email verification
        if user.is_staff or user.is_superuser:
            user.is_verified = True
            user.save()
        
        # Ensure regular users are not verified until email is verified
        if not (user.is_staff or user.is_superuser):
            user.is_verified = False
            user.save()
        
        # UserProfile is automatically created by the post_save signal
        # Refresh user to ensure profile exists
        user.refresh_from_db()
        
        # Generate email verification token (only for non-admin users)
        verification_token = None
        if not (user.is_staff or user.is_superuser):
            verification_token = get_random_string(50)
            user.profile.email_verification_token = verification_token
            user.profile.email_verification_token_expires = timezone.now() + timedelta(days=7)
            user.profile.is_verified = False
            user.profile.save()
        else:
            # Admin users are auto-verified
            user.profile.is_verified = True
            user.profile.save()
        
        # Send verification email (only for non-admin users)
        email_sent = False
        email_error = None
        verification_url = None
        
        if not (user.is_staff or user.is_superuser) and verification_token:
            verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
            
            try:
                send_mail(
                    subject='Welcome to FitConnect - Verify Your Email',
                    message=f'''
Hello {user.get_full_name() or user.username},

Thank you for registering with FitConnect!

Please verify your email address by clicking the link below:
{verification_url}

This link will expire in 7 days.

If you did not create an account, please ignore this email.

Best regards,
The FitConnect Team
                    '''.strip(),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                email_sent = True
                
                # Always log the verification link/token to console for development/debugging
                import logging
                logger = logging.getLogger(__name__)
                logger.info("=" * 80)
                if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                    logger.info("EMAIL VERIFICATION LINK (Console Backend - Development Mode)")
                else:
                    logger.info("EMAIL VERIFICATION LINK (SMTP Backend - Also logged for debugging)")
                logger.info("=" * 80)
                logger.info(f"User: {user.email}")
                logger.info(f"Verification Link: {verification_url}")
                logger.info(f"Verification Token: {verification_token}")
                logger.info(f"Token Expires: {user.profile.email_verification_token_expires}")
                logger.info("=" * 80)
                logger.info("You can copy the token above and use it in the 'Enter Token Manually' section")
                logger.info("=" * 80)
            except Exception as e:
                # Log error but don't fail registration
                import logging
                logger = logging.getLogger(__name__)
                email_error = str(e)
                logger.error(f"Failed to send verification email to {user.email}: {e}")
                logger.error(f"Verification token: {verification_token}")
                logger.error(f"Verification URL: {verification_url}")
                
                # If SMTP is configured but failed, log detailed error
                if 'smtp' in settings.EMAIL_BACKEND.lower():
                    logger.error("SMTP Configuration Check:")
                    logger.error(f"  EMAIL_HOST: {settings.EMAIL_HOST}")
                    logger.error(f"  EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
                    logger.error(f"  EMAIL_HOST_PASSWORD: {'SET' if settings.EMAIL_HOST_PASSWORD else 'NOT SET'}")
                    logger.error(f"  DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        # Check if user is admin/superuser for response
        is_admin = user.is_staff or user.is_superuser
        
        # Include verification token in response for development (console backend)
        response_data = {
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'email_verified': is_admin,  # Admin users are auto-verified
            'requires_verification': not is_admin  # Only non-admin users need verification
        }
        
        # Handle response messages based on user type
        if is_admin:
            # Admin users are auto-verified, no email needed
            response_data['message'] = f'Registration successful! Your admin account has been automatically verified. You can login immediately.'
            response_data['email_sent'] = False
            response_data['email_backend'] = 'none'
        elif email_sent:
            if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                # Console backend - include link for development
                response_data['verification_url'] = verification_url
                response_data['verification_token'] = verification_token
                response_data['message'] = f'Registration successful! Verification email sent to console. Check your terminal/console for the verification link, or use: {verification_url}'
                response_data['email_sent'] = True
                response_data['email_backend'] = 'console'
            else:
                # SMTP backend - email was sent
                response_data['message'] = f'Registration successful! A verification email has been sent to {user.email}. Please check your inbox (and spam folder) and click the verification link to complete your registration. Email verification is required once during registration before you can login.'
                response_data['email_sent'] = True
                response_data['email_backend'] = 'smtp'
                response_data['email_address'] = user.email
        else:
            # Email sending failed
            if email_error:
                response_data['message'] = f'Registration successful, but verification email could not be sent. Error: {email_error}. Please contact support or use the verification link below.'
                response_data['email_sent'] = False
                response_data['email_error'] = email_error
            else:
                response_data['message'] = 'Registration successful! Please check your email to verify your account.'
            # Always include verification URL as fallback
            if verification_url:
                response_data['verification_url'] = verification_url
            if verification_token:
                response_data['verification_token'] = verification_token
        
        return Response(response_data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_user(request):
    """
    Authenticate user and return JWT tokens.
    Email verification is REQUIRED for first-time users (new registrations).
    Once a user has verified their email during registration, they can login normally.
    This is a one-time verification requirement, not required for every login.
    """
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        
        user = authenticate(request, email=email, password=password)
        
        if user:
            if not user.is_active:
                return Response(
                    {'detail': 'Account is disabled.'}, 
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            # Check if email is verified - REQUIRED for first-time users (new registrations)
            # This is a one-time verification during registration, not required for every login
            # Skip email verification for admin/superuser accounts
            if not user.is_verified and not (user.is_staff or user.is_superuser):
                return Response(
                    {
                        'detail': 'Email verification required. Please check your email and verify your account to complete your registration. This is a one-time requirement for new accounts.',
                        'email_verified': False,
                        'requires_verification': True,
                        'is_first_time_user': True
                    }, 
                    status=status.HTTP_403_FORBIDDEN
                )
            
            refresh = RefreshToken.for_user(user)
            user_data = UserSerializer(user).data
            
            # User is verified, allow login
            response_data = {
                'user': user_data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'email_verified': True
            }
            
            return Response(response_data)
        
        return Response(
            {'detail': 'Invalid credentials'}, 
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_user(request):
    """
    Logout user by blacklisting refresh token
    """
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        
        return Response(
            {'message': 'Successfully logged out'}, 
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {'error': 'Invalid token'}, 
            status=status.HTTP_400_BAD_REQUEST
        )

class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Get or update current user's profile
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_object(self):
        return self.request.user.profile
    
    def retrieve(self, request, *args, **kwargs):
        """
        Return user data with profile, including role for admin access
        """
        profile = self.get_object()
        user = request.user
        
        # Return user data with profile (includes role field)
        user_serializer = UserSerializer(user, context={'request': request})
        return Response(user_serializer.data)
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            # Handle file uploads
            if 'profile_picture' in request.FILES:
                instance.profile_picture = request.FILES['profile_picture']
            if 'cover_photo' in request.FILES:
                instance.cover_photo = request.FILES['cover_photo']
            
            self.perform_update(serializer)
            
            # Return updated user data
            user_serializer = UserSerializer(request.user)
            return Response({
                'message': 'Profile updated successfully',
                'user': user_serializer.data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserDetailView(generics.RetrieveAPIView):
    """
    Get user details by username
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'username'
    
    def get_queryset(self):
        return User.objects.filter(is_active=True).select_related('profile')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def retrieve(self, request, *args, **kwargs):
        user = self.get_object()
        
        # Check profile privacy
        is_own_profile = user == request.user
        is_following = Follow.objects.filter(follower=request.user, following=user).exists()
        
        if not is_own_profile and hasattr(user, 'profile'):
            profile_visibility = user.profile.profile_visibility
            if profile_visibility == 'private':
                # Private profile - only owner can see
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("This profile is private.")
            elif profile_visibility == 'friends_only' and not is_following:
                # Friends only - must be following
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("This profile is only visible to friends.")
        
        response = super().retrieve(request, *args, **kwargs)
        
        # Add follow status and counts
        followers_count = Follow.objects.filter(following=user).count()
        following_count = Follow.objects.filter(follower=user).count()
        
        response.data['is_following'] = is_following
        response.data['followers_count'] = followers_count
        response.data['following_count'] = following_count
        
        # Check if fitness stats should be visible
        if not is_own_profile and hasattr(user, 'profile'):
            fitness_stats_visibility = user.profile.fitness_stats_visibility
            can_see_stats = (
                fitness_stats_visibility == 'public' or
                (fitness_stats_visibility == 'friends_only' and is_following)
            )
            
            if not can_see_stats:
                # Hide fitness stats
                if 'profile' in response.data and response.data['profile']:
                    profile_data = response.data['profile']
                    profile_data.pop('height_cm', None)
                    profile_data.pop('current_weight_kg', None)
                    profile_data.pop('initial_weight_kg', None)
                    profile_data.pop('target_weight_kg', None)
                    profile_data.pop('bmi', None)
                    profile_data.pop('bmr', None)
        
        return response

class UserSearchView(generics.ListAPIView):
    """
    Search users by name, username, or location
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = User.objects.filter(is_active=True)
        
        search_query = self.request.query_params.get('q')
        location = self.request.query_params.get('location')
        
        if search_query:
            queryset = queryset.filter(
                Q(email__icontains=search_query) |
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(username__icontains=search_query)
            )
        
        if location:
            queryset = queryset.filter(profile__location__icontains=location)
        
        return queryset.select_related('profile')
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        response.data = {
            'count': len(response.data),
            'results': response.data
        }
        return response

class PasswordResetRequestView(generics.GenericAPIView):
    """
    Request password reset by email
    Sends a password reset link to the user's email
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = PasswordResetRequestSerializer
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        
        try:
            user = User.objects.get(email=email, is_active=True)
            
            # Generate reset token
            reset_token = get_random_string(50)
            user.profile.reset_token = reset_token
            user.profile.reset_token_expires = timezone.now() + timedelta(hours=1)
            user.profile.save()
            
            # Send email with reset link
            reset_url = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
            
            # Check if using console backend (development mode)
            is_console_backend = settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend'
            
            email_sent = False
            email_error = None
            
            try:
                send_mail(
                    subject='FitConnect - Password Reset Request',
                    message=f'''
Hello {user.get_full_name() or user.username},

You requested to reset your password for your FitConnect account.

Please click the link below to reset your password:
{reset_url}

This link will expire in 1 hour.

If you did not request a password reset, please ignore this email and your password will remain unchanged.

For security reasons, if you continue to receive password reset emails you did not request, please contact support.

Best regards,
The FitConnect Team
                    '''.strip(),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                email_sent = True
            except Exception as e:
                # Log error
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to send password reset email to {user.email}: {e}")
                email_error = str(e)
            
            # Prepare response
            response_data = {
                'message': 'If the email exists, a password reset link has been sent to your email.'
            }
            
            # In development mode with console backend, include the reset link in response
            # This helps with testing when emails are printed to console
            if settings.DEBUG and is_console_backend:
                response_data['debug_info'] = {
                    'email_backend': 'console',
                    'message': 'Email is being printed to console/terminal. Check your Django server logs.',
                    'reset_link': reset_url,
                    'note': 'In production, configure SMTP settings to send actual emails.'
                }
                # Also print to console for visibility
                print("\n" + "="*80)
                print("PASSWORD RESET LINK (Console Backend - Development Mode)")
                print("="*80)
                print(f"User: {user.email}")
                print(f"Reset Link: {reset_url}")
                print(f"Token: {reset_token}")
                print(f"Expires: {user.profile.reset_token_expires}")
                print("="*80 + "\n")
            elif email_error and settings.DEBUG:
                # In debug mode, show error details
                response_data['debug_info'] = {
                    'email_error': email_error,
                    'message': 'Failed to send email. Check your email configuration.',
                    'reset_link': reset_url if settings.DEBUG else None
                }
            
            # Always return success message for security (don't reveal if email exists)
            return Response(response_data, status=status.HTTP_200_OK)
        
        except User.DoesNotExist:
            # Don't reveal whether email exists for security
            return Response({
                'message': 'If the email exists, a password reset link has been sent to your email.'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error in password reset request: {e}")
            return Response({
                'error': 'An error occurred. Please try again later.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class PasswordResetConfirmView(generics.GenericAPIView):
    """
    Confirm password reset with token
    Validates token and sets new password
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = PasswordResetConfirmSerializer
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        token = serializer.validated_data['token']
        new_password = serializer.validated_data['new_password']
        
        try:
            # Find user profile with valid reset token
            user_profile = UserProfile.objects.get(
                reset_token=token,
                reset_token_expires__gt=timezone.now()
            )
            user = user_profile.user
            
            # Validate user is active
            if not user.is_active:
                return Response(
                    {'error': 'Account is disabled. Please contact support.'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Set new password (password validation is done by serializer)
            user.set_password(new_password)
            user.save()
            
            # Clear reset token after successful password change
            user_profile.reset_token = None
            user_profile.reset_token_expires = None
            user_profile.save()
            
            # Send confirmation email
            try:
                send_mail(
                    subject='FitConnect - Password Reset Successful',
                    message=f'''
Hello {user.get_full_name() or user.username},

Your password has been successfully reset.

If you did not make this change, please contact support immediately.

Best regards,
The FitConnect Team
                    '''.strip(),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
            except Exception as e:
                # Log error but don't fail the password reset
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to send password reset confirmation email to {user.email}: {e}")
            
            return Response({
                'message': 'Password reset successfully. You can now login with your new password.'
            }, status=status.HTTP_200_OK)
        
        except UserProfile.DoesNotExist:
            return Response(
                {'error': 'Invalid or expired reset token. Please request a new password reset link.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error in password reset confirm: {e}")
            return Response(
                {'error': 'An error occurred while resetting your password. Please try again.'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

@api_view(['GET', 'POST'])
@permission_classes([permissions.AllowAny])
def validate_reset_token(request):
    """
    Validate password reset token
    Useful for frontend to check if token is valid before showing reset form
    """
    token = request.GET.get('token') or request.data.get('token', '')
    
    if not token:
        return Response({
            'valid': False,
            'error': 'Token is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user_profile = UserProfile.objects.get(
            reset_token=token,
            reset_token_expires__gt=timezone.now()
        )
        
        # Check if user is active
        if not user_profile.user.is_active:
            return Response({
                'valid': False,
                'error': 'Account is disabled'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'valid': True,
            'message': 'Token is valid'
        }, status=status.HTTP_200_OK)
    
    except UserProfile.DoesNotExist:
        return Response({
            'valid': False,
            'error': 'Invalid or expired token'
        }, status=status.HTTP_400_BAD_REQUEST)

class ChangePasswordView(generics.GenericAPIView):
    """
    Change password for authenticated user
    Requires current password and new password with confirmation
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ChangePasswordSerializer
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        current_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']
        
        # Verify current password
        if not user.check_password(current_password):
            return Response(
                {'error': 'Current password is incorrect'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Set new password (password validation is done by serializer)
        user.set_password(new_password)
        user.save()
        
        # Send confirmation email
        try:
            send_mail(
                subject='FitConnect - Password Changed',
                message=f'''
Hello {user.get_full_name() or user.username},

Your password has been successfully changed.

If you did not make this change, please contact support immediately.

Best regards,
The FitConnect Team
                '''.strip(),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception as e:
            # Log error but don't fail password change
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to send password change confirmation email to {user.email}: {e}")
        
        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_stats(request):
    """
    Get user statistics and activity counts
    """
    user = request.user
    
    stats = {
        'posts_count': user.posts.count(),
        'followers_count': user.followers.count(),
        'following_count': user.following.count(),
        'workouts_count': user.activity_logs.count(),
        'meals_logged_count': user.food_logs.count(),
        'badges_count': user.badges.count(),
        'current_streak': getattr(user.streaks.filter(streak_type='workout').first(), 'current_streak_days', 0),
    }
    
    return Response(stats)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def upload_profile_picture(request):
    """
    Upload or update profile picture
    """
    user_profile = request.user.profile
    
    if 'profile_picture' not in request.FILES:
        return Response(
            {'error': 'No profile picture provided'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    profile_picture = request.FILES['profile_picture']
    
    # Validate file size (5MB max)
    if profile_picture.size > 5 * 1024 * 1024:
        return Response(
            {'error': 'File size must be less than 5MB'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate file type
    allowed_types = ['image/jpeg', 'image/png', 'image/gif']
    if profile_picture.content_type not in allowed_types:
        return Response(
            {'error': 'Only JPEG, PNG, and GIF images are allowed'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user_profile.profile_picture = profile_picture
    user_profile.save()
    
    return Response({
        'message': 'Profile picture updated successfully',
        'profile_picture_url': user_profile.profile_picture.url
    })

@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_profile_picture(request):
    """
    Remove profile picture
    """
    user_profile = request.user.profile
    
    if user_profile.profile_picture:
        user_profile.profile_picture.delete(save=False)
        user_profile.profile_picture = None
        user_profile.save()
    
    return Response({
        'message': 'Profile picture removed successfully'
    })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def upload_cover_photo(request):
    """
    Upload or update cover photo
    """
    user_profile = request.user.profile
    
    if 'cover_photo' not in request.FILES:
        return Response(
            {'error': 'No cover photo provided'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    cover_photo = request.FILES['cover_photo']
    
    # Validate file size (10MB max)
    if cover_photo.size > 10 * 1024 * 1024:
        return Response(
            {'error': 'File size must be less than 10MB'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate file type
    allowed_types = ['image/jpeg', 'image/png']
    if cover_photo.content_type not in allowed_types:
        return Response(
            {'error': 'Only JPEG and PNG images are allowed'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user_profile.cover_photo = cover_photo
    user_profile.save()
    
    return Response({
        'message': 'Cover photo updated successfully',
        'cover_photo_url': user_profile.cover_photo.url
    })

@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_cover_photo(request):
    """
    Remove cover photo
    """
    user_profile = request.user.profile
    
    if user_profile.cover_photo:
        user_profile.cover_photo.delete(save=False)
        user_profile.cover_photo = None
        user_profile.save()
    
    return Response({
        'message': 'Cover photo removed successfully'
    })

class UserFollowingListView(generics.ListAPIView):
    """
    Get list of users that a user is following
    If username is provided in URL, get that user's following list
    Otherwise, get current user's following list
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        
        if username:
            try:
                target_user = User.objects.get(username=username, is_active=True)
            except User.DoesNotExist:
                return User.objects.none()
        else:
            target_user = self.request.user
        
        following_ids = Follow.objects.filter(follower=target_user).values_list('following', flat=True)
        return User.objects.filter(id__in=following_ids, is_active=True).select_related('profile')

class UserFollowersListView(generics.ListAPIView):
    """
    Get list of users following a user
    If username is provided in URL, get that user's followers list
    Otherwise, get current user's followers list
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        
        if username:
            try:
                target_user = User.objects.get(username=username, is_active=True)
            except User.DoesNotExist:
                return User.objects.none()
        else:
            target_user = self.request.user
        
        follower_ids = Follow.objects.filter(following=target_user).values_list('follower', flat=True)
        return User.objects.filter(id__in=follower_ids, is_active=True).select_related('profile')

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_follow_status(request, username):
    """
    Check if current user is following the specified user
    """
    try:
        target_user = User.objects.get(username=username, is_active=True)
        is_following = Follow.objects.filter(follower=request.user, following=target_user).exists()
        
        # Also check if target user is following current user (mutual follow)
        is_followed_by = Follow.objects.filter(follower=target_user, following=request.user).exists()
        
        return Response({
            'is_following': is_following,
            'is_followed_by': is_followed_by,
            'is_mutual': is_following and is_followed_by
        })
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_username_availability(request):
    """
    Check if a username is available
    """
    username = request.query_params.get('username')
    
    if not username:
        return Response(
            {'error': 'Username parameter is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    exists = User.objects.filter(username=username).exists()
    
    return Response({
        'username': username,
        'available': not exists
    })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_email_availability(request):
    """
    Check if an email is available
    """
    email = request.query_params.get('email')
    
    if not email:
        return Response(
            {'error': 'Email parameter is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    exists = User.objects.filter(email=email).exists()
    
    return Response({
        'email': email,
        'available': not exists
    })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def deactivate_account(request):
    """
    Deactivate user account
    """
    user = request.user
    password = request.data.get('password')
    
    if not password:
        return Response(
            {'error': 'Password is required to deactivate account'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if not user.check_password(password):
        return Response(
            {'error': 'Invalid password'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user.is_active = False
    user.save()
    
    return Response({
        'message': 'Account deactivated successfully'
    })

class UserActivityView(generics.GenericAPIView):
    """
    Get user activity timeline
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, username=None):
        if username:
            try:
                user = User.objects.get(username=username, is_active=True)
            except User.DoesNotExist:
                return Response(
                    {'error': 'User not found'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            user = request.user
        
        # Get recent activities from different models
        activities = []
        
        # Recent posts
        recent_posts = user.posts.all()[:5]
        for post in recent_posts:
            activities.append({
                'type': 'post',
                'id': post.id,
                'content': post.content_text[:100] + '...' if len(post.content_text) > 100 else post.content_text,
                'created_at': post.created_at,
                'post_type': post.post_type
            })
        
        # Recent workouts
        recent_workouts = user.activity_logs.all()[:5]
        for workout in recent_workouts:
            activities.append({
                'type': 'workout',
                'id': workout.id,
                'activity_type': workout.activity_type,
                'duration': workout.duration_minutes,
                'created_at': workout.created_at
            })
        
        # Sort activities by creation date
        activities.sort(key=lambda x: x['created_at'], reverse=True)
        
        return Response({
            'user': UserSerializer(user).data,
            'activities': activities[:10]  # Limit to 10 most recent
        })

# =========================================================================
# EMAIL VERIFICATION
# =========================================================================

@api_view(['GET', 'POST'])
@permission_classes([permissions.AllowAny])
def verify_email(request):
    """
    Verify user email with token
    Accepts token via GET parameter or POST body
    """
    # Get token from GET parameter or POST body
    token = request.GET.get('token') or request.data.get('token', '')
    
    if not token:
        return Response({
            'error': 'Verification token is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Find user profile with matching token that hasn't expired
        user_profile = UserProfile.objects.get(
            email_verification_token=token,
            email_verification_token_expires__gt=timezone.now()
        )
        
        user = user_profile.user
        
        # Check if already verified
        if user.is_verified:
            return Response({
                'message': 'Email is already verified',
                'verified': True
            }, status=status.HTTP_200_OK)
        
        # Verify the user
        user.is_verified = True
        user.save()
        
        # Also update profile verification status
        user_profile.is_verified = True
        user_profile.email_verification_token = None
        user_profile.email_verification_token_expires = None
        user_profile.save()
        
        return Response({
            'message': 'Email verified successfully! Your account is now verified. You can now login and use all features of FitConnect. This is a one-time verification - you won\'t need to verify again for future logins.',
            'verified': True
        }, status=status.HTTP_200_OK)
    
    except UserProfile.DoesNotExist:
        return Response({
            'error': 'Invalid or expired verification token'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error verifying email: {e}")
        return Response({
            'error': 'An error occurred while verifying your email'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def resend_verification_email(request):
    """
    Resend verification email to user
    Accepts either authenticated user or email in request body
    """
    # Try to get user from authentication first
    user = None
    if request.user and request.user.is_authenticated:
        user = request.user
    else:
        # If not authenticated, get email from request body
        email = request.data.get('email', '').strip()
        if not email:
            return Response({
                'error': 'Email address is required. Please provide your email address or login first.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            return Response({
                'error': 'No account found with this email address.'
            }, status=status.HTTP_404_NOT_FOUND)
    
    # Check if already verified
    if user.is_verified:
        return Response({
            'message': 'Your email is already verified',
            'verified': True
        }, status=status.HTTP_200_OK)
    
    # Generate new verification token
    verification_token = get_random_string(50)
    user.profile.email_verification_token = verification_token
    user.profile.email_verification_token_expires = timezone.now() + timedelta(days=7)
    user.profile.save()
    
    # Send verification email
    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
    
    email_sent = False
    email_error = None
    try:
        send_mail(
            subject='FitConnect - Verify Your Email',
            message=f'''
Hello {user.get_full_name() or user.username},

Please verify your email address by clicking the link below:
{verification_url}

This link will expire in 7 days.

If you did not request this verification email, please ignore this message.

Best regards,
The FitConnect Team
            '''.strip(),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        email_sent = True
        
        # Always log the verification link/token to console for development/debugging
        import logging
        logger = logging.getLogger(__name__)
        logger.info("=" * 80)
        logger.info("RESEND VERIFICATION EMAIL - Verification Link/Token")
        logger.info("=" * 80)
        logger.info(f"User: {user.email}")
        logger.info(f"Verification Link: {verification_url}")
        logger.info(f"Verification Token: {verification_token}")
        logger.info(f"Token Expires: {user.profile.email_verification_token_expires}")
        logger.info("=" * 80)
        logger.info("You can copy the token above and use it in the 'Enter Token Manually' section")
        logger.info("=" * 80)
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        email_error = str(e)
        logger.error(f"Failed to send verification email to {user.email}: {e}")
        
        # Return error but also include verification URL as fallback
        return Response({
            'error': f'Failed to send verification email: {email_error}',
            'verification_url': verification_url,
            'verification_token': verification_token,
            'email_sent': False
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    if email_sent:
        response_data = {
            'message': f'Verification email has been sent to {user.email}. Please check your inbox (and spam folder).',
            'email_sent': True,
            'email_address': user.email
        }
        
        # Include verification URL for development/fallback
        if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
            response_data['verification_url'] = verification_url
            response_data['verification_token'] = verification_token
        
        return Response(response_data, status=status.HTTP_200_OK)

# =========================================================================
# SOCIAL AUTHENTICATION (Future Implementation)
# =========================================================================

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def google_auth(request):
    """
    Google OAuth authentication
    """
    return Response({
        'message': 'Google authentication will be implemented'
    }, status=status.HTTP_501_NOT_IMPLEMENTED)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def facebook_auth(request):
    """
    Facebook OAuth authentication
    """
    return Response({
        'message': 'Facebook authentication will be implemented'
    }, status=status.HTTP_501_NOT_IMPLEMENTED)

# =========================================================================
# USER PROFILE & MANAGEMENT
# =========================================================================

class CompleteProfileView(generics.UpdateAPIView):
    """Complete user profile after registration"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer
    
    def get_object(self):
        return self.request.user

class UserSuggestionsView(generics.ListAPIView):
    """Get user suggestions for following"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        # Get users that current user is already following
        following_ids = list(Follow.objects.filter(follower=user).values_list('following', flat=True))
        
        # Exclude current user, users already followed, and inactive users
        return User.objects.exclude(
            id__in=[user.id] + following_ids
        ).filter(is_active=True).select_related('profile')[:10]

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def follow_user(request, username):
    """Follow a user"""
    try:
        user_to_follow = User.objects.get(username=username, is_active=True)
        if user_to_follow == request.user:
            return Response({'error': 'Cannot follow yourself'}, status=status.HTTP_400_BAD_REQUEST)
        
        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            following=user_to_follow
        )
        
        if created:
            return Response({
                'message': f'Successfully followed {username}',
                'following': True
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'message': 'Already following this user',
                'following': True
            }, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def unfollow_user(request, username):
    """Unfollow a user"""
    try:
        user_to_unfollow = User.objects.get(username=username, is_active=True)
        follow = Follow.objects.filter(follower=request.user, following=user_to_unfollow)
        
        if follow.exists():
            follow.delete()
            return Response({
                'message': f'Successfully unfollowed {username}',
                'following': False
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Not following this user',
                'following': False
            }, status=status.HTTP_400_BAD_REQUEST)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

class UserStatsView(generics.GenericAPIView):
    """Get user statistics"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        stats = {
            'followers_count': user.followers.count(),
            'following_count': user.following.count(),
            'posts_count': user.posts.count() if hasattr(user, 'posts') else 0,
            'workouts_count': user.activity_logs.count() if hasattr(user, 'activity_logs') else 0,
        }
        return Response(stats)

class PrivacySettingsView(generics.GenericAPIView):
    """Manage privacy settings"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # Return current privacy settings
        return Response({
            'message': 'Privacy settings endpoint'
        })
    
    def post(self, request):
        # Update privacy settings
        return Response({
            'message': 'Privacy settings updated'
        })

class NotificationSettingsView(generics.GenericAPIView):
    """Manage notification settings"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({
            'message': 'Notification settings endpoint'
        })
    
    def post(self, request):
        return Response({
            'message': 'Notification settings updated'
        })

class DeactivateAccountView(generics.GenericAPIView):
    """Deactivate user account"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        user = request.user
        user.is_active = False
        user.save()
        return Response({'message': 'Account deactivated'})

class DeleteAccountView(generics.GenericAPIView):
    """Delete user account permanently"""
    permission_classes = [permissions.IsAuthenticated]
    
    def delete(self, request):
        # In production, you might want to soft delete or archive
        return Response({
            'message': 'Account deletion requested. This will be processed.'
        })

class AdminUserListView(generics.ListAPIView):
    """
    Admin endpoint to list all users with verification status
    Only accessible by admin/staff users
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]
    
    def get_queryset(self):
        queryset = User.objects.all().select_related('profile').order_by('-date_joined')
        
        # Filter by verification status
        verified = self.request.query_params.get('verified')
        if verified is not None:
            verified_bool = verified.lower() == 'true'
            queryset = queryset.filter(is_verified=verified_bool)
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(email__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(username__icontains=search)
            )
        
        return queryset
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class AdminVerifyUserView(generics.GenericAPIView):
    """
    Admin endpoint to manually verify a user's email
    Only accessible by admin/staff users
    """
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]
    
    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            
            # Verify the user
            user.is_verified = True
            user.save()
            
            # Also verify the profile
            if hasattr(user, 'profile'):
                user.profile.is_verified = True
                user.profile.email_verification_token = None
                user.profile.email_verification_token_expires = None
                user.profile.save()
            
            return Response({
                'message': f'User {user.email} has been verified successfully',
                'user': UserSerializer(user, context={'request': request}).data
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': f'Failed to verify user: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

class AdminDeleteUserView(generics.GenericAPIView):
    """
    Admin endpoint to delete a user
    Only accessible by admin/staff users
    """
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]
    
    def delete(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            
            # Prevent deleting yourself
            if user == request.user:
                return Response(
                    {'error': 'You cannot delete your own account'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Prevent deleting other superusers (optional safety check)
            if user.is_superuser and not request.user.is_superuser:
                return Response(
                    {'error': 'Only superusers can delete other superusers'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            email = user.email
            user.delete()
            
            return Response({
                'message': f'User {email} has been deleted successfully'
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': f'Failed to delete user: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

class ExportUserDataView(generics.GenericAPIView):
    """Export user data (GDPR compliance)"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({
            'message': 'Data export will be sent to your email'
        })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_stats(request):
    """
    Get admin dashboard statistics (admin only)
    Returns platform-wide statistics for the admin dashboard
    """
    try:
        from apps.social.models import Post
        from apps.fitness.models import ActivityLog
        from apps.nutrition.models import FoodLog
        from django.contrib.auth.models import User
        from django.utils import timezone
        from datetime import timedelta
        
        # Calculate active users (logged in last 30 days)
        thirty_days_ago = timezone.now() - timedelta(days=30)
        active_users = User.objects.filter(last_login__gte=thirty_days_ago).count()
        
        # Get total counts
        total_users = User.objects.count()
        total_posts = Post.objects.count()
        total_workouts = ActivityLog.objects.count()
        total_meals = FoodLog.objects.count()
        
        # Community posts (if model exists)
        try:
            from apps.community.models import CommunityPost
            total_community_posts = CommunityPost.objects.count()
        except ImportError:
            total_community_posts = 0
        
        # Reports and approvals (to be implemented when report system is ready)
        total_reports = 0
        pending_approvals = 0
        
        stats = {
            'total_users': total_users,
            'active_users': active_users,
            'total_posts': total_posts,
            'total_workouts': total_workouts,
            'total_meals': total_meals,
            'total_community_posts': total_community_posts,
            'total_reports': total_reports,
            'pending_approvals': pending_approvals
        }
        
        return Response(stats, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': f'Failed to fetch admin statistics: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )