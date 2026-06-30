from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.exceptions import NotFound, PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404
import json
from .models import Post, Like, Comment, Follow
from .serializers import PostSerializer, LikeSerializer, CommentSerializer, FollowSerializer
from apps.users.models import User
from apps.fitness.models import UserWorkoutPlan
from apps.nutrition.models import FoodLog

def filter_posts_by_privacy(queryset, request_user):
    """Filter posts based on privacy settings"""
    if not request_user or not request_user.is_authenticated:
        # Not authenticated - only public posts
        return queryset.filter(privacy_level='public')
    
    # Get list of users the current user is following
    followed_users = list(Follow.objects.filter(follower=request_user).values_list('following', flat=True))
    
    # Posts visible to current user:
    # 1. Own posts (always visible)
    # 2. Public posts
    # 3. Friends-only posts where current user is following the author
    return queryset.filter(
        Q(author=request_user) |  # Own posts
        Q(privacy_level='public') |  # Public posts
        (Q(privacy_level='friends') & Q(author__in=followed_users))  # Friends-only posts
    )

class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Get posts from followed users and own posts
        followed_users = self.request.user.following.values_list('following', flat=True)
        return Post.objects.filter(
            Q(author__in=followed_users) | Q(author=self.request.user)
        ).select_related('author', 'author__profile').prefetch_related('likes', 'comments').order_by('-created_at')
    
    def perform_create(self, serializer):
        # The serializer's validate_fitness_data will handle JSON string parsing
        # FormData sends fitness_data as a string, which gets parsed in the serializer
        # Get privacy level from request or use default from user profile
        privacy_level = serializer.validated_data.get('privacy_level')
        if not privacy_level:
            # Use default from user profile
            if hasattr(self.request.user, 'profile'):
                privacy_level = self.request.user.profile.posts_visibility or 'public'
            else:
                privacy_level = 'public'
        
        serializer.save(author=self.request.user, privacy_level=privacy_level)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class FeedView(generics.ListAPIView):
    """Feed endpoint - returns posts from followed users and own posts, or all posts based on filter parameter"""
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Check if user wants to see all posts or just friends' posts
        filter_type = self.request.query_params.get('filter', 'friends')  # 'friends' or 'all'
        
        # Get posts from followed users and own posts
        followed_users = list(self.request.user.following.values_list('following', flat=True))
        
        if filter_type == 'all':
            # Show all posts (for discovery) - but still respect privacy
            queryset = Post.objects.all()
        else:
            # filter_type == 'friends' - show only followed users' posts and own posts
            # Even if user has no follows, show only their own posts (not all posts)
            if followed_users:
                queryset = Post.objects.filter(
                    Q(author__in=followed_users) | Q(author=self.request.user)
                )
            else:
                # No follows - show only own posts
                queryset = Post.objects.filter(author=self.request.user)
        
        # Apply privacy filtering
        queryset = filter_posts_by_privacy(queryset, self.request.user)
        
        # Optimize queries with select_related and prefetch_related
        # This ensures fitness_data and all related data is loaded efficiently
        queryset = queryset.select_related('author', 'author__profile').prefetch_related(
            'likes', 'likes__user', 'comments', 'comments__user', 'comments__user__profile'
        ).order_by('-created_at')
        
        return queryset
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class UserPostsView(generics.ListAPIView):
    """Get posts by a specific user (by username)"""
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        try:
            user = User.objects.get(username=username, is_active=True)
            # Get all posts by this user
            queryset = Post.objects.filter(author=user)
            
            # Apply privacy filtering
            queryset = filter_posts_by_privacy(queryset, self.request.user)
            
            return queryset.select_related('author', 'author__profile').prefetch_related(
                'likes', 'likes__user', 'comments', 'comments__user', 'comments__user__profile'
            ).order_by('-created_at')
        except User.DoesNotExist:
            return Post.objects.none()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Post.objects.filter(author=self.request.user)
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # Check if image should be removed
        remove_image_flag = 'remove_image' in request.data and str(request.data.get('remove_image')).lower() == 'true'
        
        # Prepare data for serializer (exclude remove_image flag)
        data = {}
        for key, value in request.data.items():
            if key != 'remove_image':
                data[key] = value
        
        # If removing image, temporarily set instance.image to None for validation
        original_image = instance.image
        if remove_image_flag:
            # Temporarily set image to None to check if post will still be valid
            instance.image = None
        
        # Validate and update
        serializer = self.get_serializer(instance, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # Handle image file deletion after successful update
        if remove_image_flag and original_image:
            original_image.delete(save=False)
        
        return Response(serializer.data)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def like_post(request, pk):
    """Like a post"""
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    
    if created:
        return Response({
            'message': 'Post liked successfully',
            'liked': True,
            'likes_count': post.likes.count()
        }, status=status.HTTP_201_CREATED)
    else:
        return Response({
            'message': 'Post already liked',
            'liked': True,
            'likes_count': post.likes.count()
        }, status=status.HTTP_200_OK)

@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def unlike_post(request, pk):
    """Unlike a post"""
    post = get_object_or_404(Post, pk=pk)
    like = Like.objects.filter(user=request.user, post=post)
    
    if like.exists():
        like.delete()
        return Response({
            'message': 'Post unliked successfully',
            'liked': False,
            'likes_count': post.likes.count()
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'error': 'Post not liked',
            'liked': False,
            'likes_count': post.likes.count()
        }, status=status.HTTP_400_BAD_REQUEST)

class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None  # Disable pagination for comments
    
    def get_queryset(self):
        post_id = self.kwargs.get('post_id')
        # Verify post exists
        get_object_or_404(Post, pk=post_id)
        return Comment.objects.filter(post_id=post_id).select_related(
            'user', 'user__profile'
        ).order_by('created_at')
    
    def perform_create(self, serializer):
        post_id = self.kwargs.get('post_id')
        post = get_object_or_404(Post, pk=post_id)
        # Save comment with user and post
        comment = serializer.save(user=self.request.user, post=post)
        # Comment count will automatically update via SerializerMethodField in PostSerializer
        # The count is calculated dynamically on each request, so it's always accurate
        return comment
    
    def create(self, request, *args, **kwargs):
        """Override create to provide better error handling and logging"""
        # Debug: Print request data
        print(f"[DEBUG] Comment create - Request data: {request.data}")
        print(f"[DEBUG] Comment create - Request data type: {type(request.data)}")
        print(f"[DEBUG] Comment create - Request user: {request.user}")
        print(f"[DEBUG] Comment create - Post ID from URL: {self.kwargs.get('post_id')}")
        
        # Get serializer with request data
        serializer = self.get_serializer(data=request.data)
        
        # Validate serializer
        if not serializer.is_valid():
            print(f"[ERROR] Comment validation errors: {serializer.errors}")
            from rest_framework.response import Response
            from rest_framework import status
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        print(f"[DEBUG] Comment serializer is valid")
        # Perform create (this sets user and post)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        print(f"[DEBUG] Comment created successfully: {serializer.data}")
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Only allow users to update/delete their own comments
        return Comment.objects.filter(user=self.request.user)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def follow_user(request, username):
    try:
        user_to_follow = User.objects.get(username=username)
        
        if user_to_follow == request.user:
            return Response({'error': 'Cannot follow yourself'}, status=status.HTTP_400_BAD_REQUEST)
        
        follow, created = Follow.objects.get_or_create(
            follower=request.user, 
            following=user_to_follow
        )
        
        if created:
            return Response({'message': f'Successfully followed {username}'}, status=status.HTTP_201_CREATED)
        else:
            return Response({'message': 'Already following'}, status=status.HTTP_200_OK)
    
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def unfollow_user(request, username):
    try:
        user_to_unfollow = User.objects.get(username=username)
        follow = Follow.objects.filter(follower=request.user, following=user_to_unfollow)
        
        if follow.exists():
            follow.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        else:
            return Response({'error': 'Not following this user'}, status=status.HTTP_400_BAD_REQUEST)
    
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def share_workout_plan(request, plan_id):
    try:
        plan = UserWorkoutPlan.objects.get(id=plan_id, user=request.user)
    except UserWorkoutPlan.DoesNotExist:
        return Response({'error': 'Workout plan not found.'}, status=status.HTTP_404_NOT_FOUND)

    post_content = f"Check out my workout: {plan.name} - {plan.workout.name}!"

    post = Post.objects.create(
        author=request.user,
        content_text=post_content,
        post_type='workout_plan',
        shared_workout_plan=plan
    )
    
    serializer = PostSerializer(post)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def share_meal_log(request, meal_log_id):
    try:
        meal_log = FoodLog.objects.get(id=meal_log_id, user=request.user)
    except FoodLog.DoesNotExist:
        return Response({'error': 'Meal log not found.'}, status=status.HTTP_404_NOT_FOUND)

    post_content = f"Check out my meal: {meal_log.food_item.name_en} ({meal_log.meal_type}) - {meal_log.total_calories:.0f} kcal!"

    post = Post.objects.create(
        author=request.user,
        content_text=post_content,
        post_type='meal',
        shared_meal_log=meal_log
    )
    
    serializer = PostSerializer(post)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

class LikeListCreateView(generics.ListCreateAPIView):
    serializer_class = LikeSerializer
    permission_classes = [permissions.IsAuthenticated]