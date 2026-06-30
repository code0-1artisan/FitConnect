from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        return obj.user == request.user

class IsExpert(permissions.BasePermission):
    """
    Permission to only allow experts to access certain endpoints.
    """
    def has_permission(self, request, view):
        return hasattr(request.user, 'expert_profile') and request.user.expert_profile.is_verified

class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Permission to only allow admins to edit, but anyone to read.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff