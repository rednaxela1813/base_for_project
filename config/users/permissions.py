#config/users/api/permissions.py

from rest_framework.permissions import BasePermission


class IsStaffOrSuperuser(BasePermission):
    """
    Разрешает доступ только staff или superuser.

    Для нашего admin API этого достаточно.
    """

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or user.is_superuser)
        )
