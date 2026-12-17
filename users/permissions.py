from rest_framework.permissions import BasePermission
from rest_framework import permissions


class IsModer(permissions.BasePermission):
    """Разрешает доступ модератору"""

    def has_permission(self, request, view):
        return request.user.groups.filter(name="Moders").exists()


class IsOwner(BasePermission):
    """Разрешает доступ только владельцу объекта."""

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class IsSelf(BasePermission):
    """Разрешает доступ только владельцу профиля."""

    def has_object_permission(self, request, view, obj):
        return obj == request.user
