# Admin API Endpoints
# Add these to apps/users/views.py after the existing admin_stats function

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions
from django.contrib.auth import get_user_model

User = get_user_model()

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_users_list(request):
    """
    List all users with filtering options (admin only)
    Query params: role, status, search
    """
    try:
        users = User.objects.all().select_related('profile').order_by('-date_joined')
        
        # Filter by role
        role = request.query_params.get('role')
        if role:
            if role == 'admin':
                users = users.filter(is_staff=True)
            elif role == 'user':
                users = users.filter(is_staff=False, is_superuser=False)
        
        # Filter by status
        status_filter = request.query_params.get('status')
        if status_filter:
            if status_filter == 'active':
                users = users.filter(is_active=True)
            elif status_filter == 'inactive':
                users = users.filter(is_active=False)
        
        # Search by username or email
        search = request.query_params.get('search')
        if search:
            from django.db.models import Q
            users = users.filter(
                Q(username__icontains=search) |
                Q(email__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search)
            )
        
        # Pagination
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        start = (page - 1) * page_size
        end = start + page_size
        
        total_count = users.count()
        users_page = users[start:end]
        
        # Serialize user data
        users_data = []
        for user in users_page:
            users_data.append({
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': 'admin' if user.is_staff else 'user',
                'status': 'active' if user.is_active else 'inactive',
                'is_verified': user.is_verified,
                'date_joined': user.date_joined.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None,
            })
        
        return Response({
            'count': total_count,
            'page': page,
            'page_size': page_size,
            'total_pages': (total_count + page_size - 1) // page_size,
            'results': users_data
        })
    
    except Exception as e:
        return Response(
            {'error': f'Failed to fetch users: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_user_detail(request, user_id):
    """
    Get, update, or delete a specific user (admin only)
    """
    try:
        user = User.objects.select_related('profile').get(id=user_id)
        
        if request.method == 'GET':
            # Return detailed user information
            user_data = {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': 'admin' if user.is_staff else 'user',
                'status': 'active' if user.is_active else 'inactive',
                'is_verified': user.is_verified,
                'is_expert': getattr(user, 'is_expert', False),
                'date_joined': user.date_joined.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None,
                'profile': {
                    'bio': user.profile.bio if hasattr(user, 'profile') else '',
                    'location': user.profile.location if hasattr(user, 'profile') else '',
                }
            }
            return Response(user_data)
        
        elif request.method == 'PUT':
            # Update user information
            data = request.data
            
            # Update basic fields
            if 'email' in data:
                user.email = data['email']
            if 'first_name' in data:
                user.first_name = data['first_name']
            if 'last_name' in data:
                user.last_name = data['last_name']
            
            # Update role
            if 'role' in data:
                if data['role'] == 'admin':
                    user.is_staff = True
                else:
                    user.is_staff = False
            
            # Update status
            if 'status' in data:
                user.is_active = data['status'] == 'active'
            
            user.save()
            
            return Response({
                'message': 'User updated successfully',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'role': 'admin' if user.is_staff else 'user',
                    'status': 'active' if user.is_active else 'inactive',
                }
            })
        
        elif request.method == 'DELETE':
            # Prevent deleting yourself
            if user.id == request.user.id:
                return Response(
                    {'error': 'You cannot delete your own account'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            user.delete()
            return Response({
                'message': 'User deleted successfully'
            })
    
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Operation failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_update_user_role(request, user_id):
    """
    Update user role (admin only)
    """
    try:
        user = User.objects.get(id=user_id)
        new_role = request.data.get('role')
        
        if new_role not in ['admin', 'user']:
            return Response(
                {'error': 'Invalid role. Must be "admin" or "user"'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.is_staff = (new_role == 'admin')
        user.save()
        
        return Response({
            'message': f'User role updated to {new_role}',
            'user': {
                'id': user.id,
                'username': user.username,
                'role': new_role
            }
        })
    
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Failed to update role: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_update_user_status(request, user_id):
    """
    Update user status (activate/deactivate) (admin only)
    """
    try:
        user = User.objects.get(id=user_id)
        new_status = request.data.get('status')
        
        if new_status not in ['active', 'inactive']:
            return Response(
                {'error': 'Invalid status. Must be "active" or "inactive"'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Prevent deactivating yourself
        if user.id == request.user.id and new_status == 'inactive':
            return Response(
                {'error': 'You cannot deactivate your own account'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.is_active = (new_status == 'active')
        user.save()
        
        return Response({
            'message': f'User {new_status}d successfully',
            'user': {
                'id': user.id,
                'username': user.username,
                'status': new_status
            }
        })
    
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Failed to update status: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET', 'PUT'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_system_settings(request):
    """
    Get or update system settings (admin only)
    Settings are stored in Django cache or database
    """
    from django.core.cache import cache
    
    SETTINGS_CACHE_KEY = 'admin_system_settings'
    
    if request.method == 'GET':
        # Get settings from cache or return defaults
        settings = cache.get(SETTINGS_CACHE_KEY, {
            'maintenance_mode': False,
            'max_upload_size': 50,
            'require_email_verification': True,
            'auto_ban_reports': 5,
            'enable_social_feed': True,
            'enable_fitness_tracking': True,
            'enable_nutrition_tracking': True,
            'api_rate_limit': 1000,
            'session_timeout': 3600
        })
        
        return Response(settings)
    
    elif request.method == 'PUT':
        # Update settings
        current_settings = cache.get(SETTINGS_CACHE_KEY, {})
        updated_settings = {**current_settings, **request.data}
        
        # Cache for 30 days
        cache.set(SETTINGS_CACHE_KEY, updated_settings, 60 * 60 * 24 * 30)
        
        return Response({
            'message': 'System settings updated successfully',
            'settings': updated_settings
        })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_toggle_maintenance(request):
    """
    Toggle maintenance mode (admin only)
    """
    from django.core.cache import cache
    
    SETTINGS_CACHE_KEY = 'admin_system_settings'
    enabled = request.data.get('enabled', False)
    
    settings = cache.get(SETTINGS_CACHE_KEY, {})
    settings['maintenance_mode'] = enabled
    cache.set(SETTINGS_CACHE_KEY, settings, 60 * 60 * 24 * 30)
    
    return Response({
        'message': f'Maintenance mode {"enabled" if enabled else "disabled"}',
        'maintenance_mode': enabled
    })
