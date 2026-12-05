"""Cada ejecucion crea su propia base; nunca modifica mazza."""

import os
import re
import sys
from pathlib import Path
from uuid import uuid4

import pymysql
import pytest
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'revenge_backend'))

from app import create_app
from config.database import Database, DatabaseConfig
from utils.password_helper import PasswordHelper


@pytest.fixture(scope='session')
def app():
    config = dotenv_values(ROOT / 'revenge_backend/.env')
    # CI supplies connection settings without a local .env file.
    for key in ('DB_HOST', 'DB_PORT', 'DB_USER', 'DB_PASSWORD'):
        if key in os.environ:
            config[key] = os.environ[key]
    name = 'mazza_test_' + uuid4().hex[:12]
    assert re.fullmatch(r'mazza_test_[0-9a-f]{12}', name)
    admin = pymysql.connect(host=config['DB_HOST'], port=int(config['DB_PORT']),
                            user=config['DB_USER'], password=config['DB_PASSWORD'], charset='utf8mb4')
    previous = {key: getattr(DatabaseConfig, key) for key in ('HOST','PORT','USER','PASSWORD','DATABASE')}
    try:
        with admin.cursor() as cursor:
            sql = (ROOT / 'revenge_backend/schema.sql').read_text(encoding='utf-8')
            sql = sql.replace('CREATE DATABASE IF NOT EXISTS mazza', f'CREATE DATABASE `{name}`').replace('USE mazza;', f'USE `{name}`;')
            for statement in sql.split(';'):
                if statement.strip():
                    cursor.execute(statement)
            cursor.execute('UPDATE usuarios SET password_hash = %s', (PasswordHelper.hash_password('123456'),))
        admin.commit()
        for key, value in dict(HOST=config['DB_HOST'], PORT=int(config['DB_PORT']), USER=config['DB_USER'], PASSWORD=config['DB_PASSWORD'], DATABASE=name).items():
            setattr(DatabaseConfig, key, value)
        app = create_app()
        app.config.update(TESTING=True, SECRET_KEY='test-only-secret', TOKEN_MAX_AGE=3600)
        yield app
    finally:
        for key, value in previous.items():
            setattr(DatabaseConfig, key, value)
        # Solo se elimina la base efimera creada por esta misma ejecucion.
        with admin.cursor() as cursor:
            cursor.execute(f'DROP DATABASE IF EXISTS `{name}`')
        admin.close()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def headers(client):
    result = client.post('/api/auth/login', json={'email':'admin@revenge.com', 'password':'123456'})
    assert result.status_code == 200, result.json
    return {'Authorization':'Bearer ' + result.json['data']['token']}


@pytest.fixture
def stock(app):
    with Database.get_cursor(commit=True) as c:
        c.execute('INSERT INTO categorias (nombre) VALUES (%s)', ('Test ' + uuid4().hex,))
        category = c.lastrowid
        c.execute('INSERT INTO proveedores (nombre) VALUES (%s)', ('Test ' + uuid4().hex,))
        provider = c.lastrowid
        code = 'TEST-' + uuid4().hex
        c.execute('INSERT INTO productos (codigo_barras,nombre,categoria_id,precio_compra,precio_venta,stock) VALUES (%s,%s,%s,5,10.10,5)', (code, 'Producto ' + code, category))
        product = c.lastrowid
    return {'product':product, 'provider':provider, 'code':code}
