from rest_framework import permissions


class ReadAnyoneWriteTokenDeleteAdmin(permissions.BasePermission):
    """
    - Anyone can read (GET, HEAD, OPTIONS).
    - A user with a token (authenticated) can add (POST) or update (PUT/PATCH).
    - Only an admin (staff user) can DELETE.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method == "DELETE":
            return user.is_staff
        return True
