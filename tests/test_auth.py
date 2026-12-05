from unittest.mock import patch
import time

import pytest
from config.database import Database
from utils.auth import create_token
from utils.password_helper import PasswordHelper
from migrate_passwords import migrate_passwords


@pytest.mark.parametrize('path', ['productos','categorias','ventas','compras','usuarios','proveedores','reportes/ventas','reportes/inventario'])
def test_api_requires_session(client, path):
    assert client.get('/api/' + path).status_code == 401


def test_invalid_token_and_password(client):
    assert client.get('/api/usuarios', headers={'Authorization':'Bearer inventado'}).status_code == 401
    assert client.post('/api/auth/login', json={'email':'admin@revenge.com','password':'incorrecta'}).status_code == 401


@pytest.mark.parametrize('email,allowed,forbidden', [
    ('cajero@revenge.com', '/api/ventas', '/api/usuarios'),
    ('almacen@revenge.com', '/api/compras', '/api/ventas'),
])
def test_roles_are_enforced(client, email, allowed, forbidden):
    token = client.post('/api/auth/login', json={'email':email,'password':'123456'}).json['data']['token']
    headers = {'Authorization':'Bearer ' + token}
    assert client.get(allowed, headers=headers).status_code == 200
    assert client.get(forbidden, headers=headers).status_code == 403
    assert client.post('/api/auth/registrar', headers=headers, json={'nombre':'Intruso','email':'intruso@example.test','password':'123456','rol_id':1}).status_code == 403


def test_password_hash_and_migration(app):
    hashed = PasswordHelper.hash_password('123456')
    assert hashed != '123456'
    assert PasswordHelper.verify_password('123456', hashed)
    assert not PasswordHelper.verify_password('otra', hashed)
    assert not PasswordHelper.verify_password('123456', '123456')
    with Database.get_cursor(commit=True) as c:
        c.execute("INSERT INTO usuarios (nombre,email,password_hash,rol_id) VALUES ('Legacy','legacy@example.test','legacy123',2)")
    assert migrate_passwords() == 1
    assert migrate_passwords() == 0
    user = Database.execute_query("SELECT * FROM usuarios WHERE email='legacy@example.test'", fetch_one=True)
    assert PasswordHelper.verify_password('legacy123', user['password_hash'])


def test_expired_token(client, app):
    user = Database.execute_query('SELECT * FROM usuarios WHERE id=1', fetch_one=True)
    with app.app_context(), patch('itsdangerous.timed.time.time', return_value=time.time() - 7200):
        token = create_token(user)
    assert client.get('/api/usuarios', headers={'Authorization':'Bearer ' + token}).status_code == 401


def test_account_changes_take_effect_immediately(client, app):
    with Database.get_cursor(commit=True) as c:
        c.execute('INSERT INTO usuarios (nombre,email,password_hash,rol_id) VALUES (%s,%s,%s,1)', ('Temporal','roles@example.test',PasswordHelper.hash_password('123456')))
        user_id = c.lastrowid
    token = client.post('/api/auth/login', json={'email':'roles@example.test','password':'123456'}).json['data']['token']
    headers = {'Authorization':'Bearer ' + token}
    with Database.get_cursor(commit=True) as c:
        c.execute('UPDATE usuarios SET rol_id=2 WHERE id=%s', (user_id,))
    assert client.get('/api/usuarios', headers=headers).status_code == 403
    with Database.get_cursor(commit=True) as c:
        c.execute('UPDATE usuarios SET password_hash=%s WHERE id=%s', (PasswordHelper.hash_password('nueva123'),user_id))
    assert client.get('/api/productos', headers=headers).status_code == 401


def test_json_validation_does_not_end_session(client, headers):
    assert client.post('/api/auth/registrar', json=[], headers=headers).status_code == 400
    assert client.get('/api/usuarios', headers=headers).status_code == 200


def test_admin_creates_user_with_hash_via_users_endpoint(client, headers):
    payload = {'nombre':'Nuevo cajero','email':'nuevo@example.test','password':'nueva123','rol_id':2,'created_by':999}
    assert client.post('/api/usuarios', json=payload).status_code == 401
    created = client.post('/api/usuarios', json=payload, headers=headers)
    assert created.status_code == 201, created.json
    user = Database.execute_query('SELECT * FROM usuarios WHERE email=%s', (payload['email'],), fetch_one=True)
    assert PasswordHelper.verify_password(payload['password'], user['password_hash'])
    assert user['created_by'] == 1
    assert client.post('/api/auth/login', json={'email':payload['email'],'password':payload['password']}).status_code == 200
