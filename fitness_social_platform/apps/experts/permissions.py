from rest_framework import permissions

class IsExpert(permissions.BasePermission):
    """
    Permission check for users who are verified experts
    """
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'expert_profile') and
            request.user.expert_profile.is_verified
        )

