"""Convierte contrasenas antiguas a hashes, sin cambiar el acceso de los usuarios."""

from config.database import Database
from utils.password_helper import PasswordHelper


def migrate_passwords():
    count = 0
    with Database.get_cursor(commit=True) as cursor:
        cursor.execute('SELECT id, password_hash FROM usuarios FOR UPDATE')
        for user in cursor.fetchall():
            if not PasswordHelper.is_hash(user['password_hash']):
                cursor.execute('UPDATE usuarios SET password_hash = %s WHERE id = %s',
                               (PasswordHelper.hash_password(user['password_hash']), user['id']))
                count += 1
    return count


if __name__ == '__main__':
    from pathlib import Path
    # DatabaseConfig se lee al importar: cargar la configuracion antes de ejecutar.
    from config.database import DatabaseConfig
    from dotenv import dotenv_values
    config = dotenv_values(Path(__file__).with_name('.env'))
    DatabaseConfig.HOST = config['DB_HOST']
    DatabaseConfig.PORT = int(config['DB_PORT'])
    DatabaseConfig.USER = config['DB_USER']
    DatabaseConfig.PASSWORD = config['DB_PASSWORD']
    DatabaseConfig.DATABASE = config['DB_NAME']
    print(f'Contrasenas migradas: {migrate_passwords()}. Las claves de acceso no cambiaron.')
