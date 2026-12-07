import logging

from rest_framework.views import exception_handler

logger = logging.getLogger('security')


def manejador_excepciones(exc, context):
    respuesta = exception_handler(exc, context)

    if respuesta is not None and respuesta.status_code in (403, 404):
        request = context['request']
        usuario = request.user.email if request.user.is_authenticated else 'anonimo'
        logger.warning(
            'usuario=%s accion=%s recurso=%s resultado=%s',
            usuario, request.method, request.path, respuesta.status_code,
        )

    return respuesta