from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """
    Allows access only to users with ADMIN role.
    """
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "ADMIN"
        )

class IsAdminOrTechnician(BasePermission):
    """
    Allows access to ADMIN and TECHNICIAN roles.
    """

    def has_permission(self, request, view):
        return ( request.user
            and request.user.is_authenticated
            and request.user.role in ["ADMIN", "TECHNICIAN"]
        )
class IsAdminOrAuditor(BasePermission):
    """
    Allows access only to ADMIN and AUDITOR roles.
    """

    def has_permission(self, request, view):
        return ( request.user
            and request.user.is_authenticated
            and request.user.role in ["ADMIN", "AUDITOR"]
        )