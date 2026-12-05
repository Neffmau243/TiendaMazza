# Paquete TiendaMazza

Este ZIP contiene la API Flask y el frontend Vue ya compilado. `build-info.json`
identifica el commit de GitHub; un paquete creado en tu equipo indica `local`.
No incluye credenciales, base de datos, datos de ejemplo, entorno virtual ni node_modules.

## Ejecutar en local

Requiere Python 3.12 y una base MySQL ya configurada. Desde la carpeta extraida:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r revenge_backend/requirements.txt
Copy-Item revenge_backend/.env.example revenge_backend/.env
```

Edita `revenge_backend/.env` con tu conexion MySQL, una `SECRET_KEY` propia y
`FLASK_DEBUG=False`. Si ya tienes una base `mazza`, utiliza esa conexion.
El archivo `schema.sql` sirve exclusivamente para crear una base nueva y vacia;
no lo importes sobre una instalacion existente. Contiene cuentas de demostracion.
Una instalacion nueva debe ejecutar `revenge_backend/migrate_passwords.py` y
cambiar sus credenciales de demostracion antes de publicarse.

```powershell
.\.venv\Scripts\python.exe -m flask --app "app:create_app(serve_frontend=True)" run --host 127.0.0.1 --port 5000
```

Abre http://localhost:5000. Deten el servidor con Ctrl+C. No necesitas Node para
usar el paquete compilado. El comando anterior es para uso local; este paquete
no instala servicios ni despliega una aplicacion publica automaticamente.
