"""Tokens firmados con caducidad y permisos comprobados en cada peticion."""

import hashlib
from flask import current_app, request
from itsdangerous import BadData, URLSafeTimedSerializer
from models.usuario_model import UsuarioModel
from utils.error_handler import ForbiddenError, UnauthorizedError


def serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='mazza-auth-v1')


def password_version(user):
    return hashlib.sha256(user['password_hash'].encode()).hexdigest()


def create_token(user):
    return serializer().dumps({'id': user['id'], 'version': password_version(user)})


def protect_api():
    if not request.path.startswith('/api') or request.method == 'OPTIONS' or request.endpoint == 'auth.login':
        return
    parts = request.headers.get('Authorization', '').split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        raise UnauthorizedError('Inicia sesion para continuar')
    try:
        data = serializer().loads(parts[1], max_age=current_app.config['TOKEN_MAX_AGE'])
        user = UsuarioModel.obtener_por_id(int(data['id']))
        if not user or user['estado_id'] != 1 or data['version'] != password_version(user):
            raise UnauthorizedError('Sesion invalida')
    except (BadData, KeyError, TypeError, ValueError):
        raise UnauthorizedError('Sesion invalida o caducada')
    request.usuario_actual = user
    role = user['rol_id']
    read = request.method in ('GET', 'HEAD')
    roles = {
        'productos': (1, 2, 3) if read else (1, 3),
        'categorias': (1, 2, 3) if read else (1,),
        'proveedores': (1, 3) if read else (1,),
        'ventas': (1, 2),
        'compras': (1, 3),
        'usuarios': (1,),
        'reportes': (1,),
        'auth': (1,) if request.endpoint == 'auth.registrar' else (1, 2, 3),
    }
    if role not in roles.get(request.blueprint, (1, 2, 3)):
        raise ForbiddenError('Tu rol no tiene permiso para esta operacion')
