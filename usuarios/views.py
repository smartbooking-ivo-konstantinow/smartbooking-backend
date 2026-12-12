import logging

from rest_framework import generics, status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Usuario
from .permissions import EsAdministrador
from .serializers import PerfilSerializer, RegistroSerializer, UsuarioAdminSerializer

logger = logging.getLogger('security')


class RegistroView(generics.CreateAPIView):
    serializer_class = RegistroSerializer
    permission_classes = [AllowAny]


class LogoutView(APIView):

    def post(self, request):
        refresh = request.data.get('refresh')
        if not refresh:
            return Response(
                {'detail': 'El refresh token es obligatorio.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = RefreshToken(refresh)
        except TokenError:
            return Response(
                {'detail': 'El token es inválido o ya fue anulado.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if str(token['user_id']) != str(request.user.id):
            logger.warning(
                'usuario=%s accion=%s recurso=%s resultado=403',
                request.user.email, request.method, request.path,
            )
            return Response(
                {'detail': 'No podés cerrar la sesión de otro usuario.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        token.blacklist()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PerfilView(generics.RetrieveUpdateAPIView):
    serializer_class = PerfilSerializer

    def get_object(self):
        return self.request.user


class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all().order_by('email')
    serializer_class = UsuarioAdminSerializer
    permission_classes = [EsAdministrador]
    http_method_names = ['get', 'patch', 'head', 'options']

    def perform_update(self, serializer):
        cambios = dict(serializer.validated_data)
        usuario = serializer.save()
        logger.info(
            'usuario=%s accion=modificar_usuario recurso=%s objetivo=%s resultado=ok cambios=%s',
            self.request.user.email, self.request.path, usuario.email, cambios,
        )