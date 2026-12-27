from rest_framework import permissions
from rest_framework.permissions import SAFE_METHODS


class IsCurrentUserOrAdmin(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, obj):
        user = request.user
        return user.is_staff or obj.pk == user.pk


class IsCurrentUserOrAdminOrReadOnly(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if isinstance(obj, user.__class__) and obj == user:
            return True
        return request.method in SAFE_METHODS or user.is_staff
