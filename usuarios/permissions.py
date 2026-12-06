from rest_framework.permissions import BasePermission

from .models import Usuario


class EsAdministrador(BasePermission):
    message = 'Solo el Administrador puede realizar esta acción.'

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.rol == Usuario.Rol.ADMIN
        )