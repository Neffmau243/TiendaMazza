"""Hash y verificacion de contrasenas con Werkzeug."""

from werkzeug.security import check_password_hash, generate_password_hash


class PasswordHelper:
    @staticmethod
    def hash_password(password):
        valid, message = PasswordHelper.validar_fortaleza_password(password)
        if not valid:
            raise ValueError(message)
        return generate_password_hash(password, method='scrypt')

    @staticmethod
    def verify_password(password, hashed_password):
        if not isinstance(password, str) or not PasswordHelper.is_hash(hashed_password):
            return False
        try:
            return check_password_hash(hashed_password, password)
        except (ValueError, TypeError):
            return False

    @staticmethod
    def is_hash(value):
        return isinstance(value, str) and value.startswith(('scrypt:', 'pbkdf2:')) and value.count('$') == 2

    @staticmethod
    def validar_fortaleza_password(password):
        if not isinstance(password, str) or not 6 <= len(password) <= 256:
            return False, 'La contrasena debe tener entre 6 y 256 caracteres'
        return True, ''
