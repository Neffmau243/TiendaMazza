# TiendaMazza en local

Aplicación: http://localhost:5000

MySQL: `localhost:3306`, base `mazza`. Las credenciales están en
`revenge_backend/.env`, excluido de Git.

Acceso de prueba: `admin@revenge.com` / `123456`.
También existen `cajero@revenge.com` y `almacen@revenge.com` con la misma contraseña.

## Volver a iniciar

Desde esta carpeta, con MySQL activo y el puerto 5000 libre:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m flask --app "app:create_app(serve_frontend=True)" run --host 127.0.0.1 --port 5000
```

Para detenerlo desde esa terminal: `Ctrl+C`.

El servidor que se dejó ejecutándose en segundo plano escribe sus registros en
`.local/server.log` y `.local/server-error.log`.

## Cambios en el frontend

```powershell
cd revenge-pos-vue
npm run build
```

Después recarga el navegador. La compilación inicial ya está hecha.

## Base inicial

`revenge_backend/schema.sql` contiene el esquema adaptado a los modelos actuales
y las tres cuentas de prueba. Ya fue ejecutado: no volver a importarlo sobre la
base inicializada.

Se cargaron 300 productos, 20 categorias, 20 proveedores, 320 ventas y 80 compras
ficticias. Se identifican con `[DEMO-MAZZA]` en las descripciones u observaciones.
El historial incluye movimientos de stock, descuentos y los tres medios de pago.
El script `revenge_backend/seed_demo.py` genera esta carga una sola vez: al volver
a ejecutarlo detecta los productos de prueba y evita duplicarlos.

## Correcciones aplicadas

La API exige tokens firmados con caducidad y comprueba el rol y el estado actual
del usuario en cada peticion. Las contrasenas se almacenan mediante scrypt.
Las tres cuentas existentes ya se migraron; sus claves de acceso no cambiaron.
Las sesiones anteriores a esta actualizacion requieren volver a iniciar sesion.

Para migrar otra instalacion antigua, desde la raiz del proyecto:

```powershell
.\.venv\Scripts\python.exe -X utf8 revenge_backend/migrate_passwords.py
```

Las ventas validan cantidades acumuladas y bloquean los productos durante la
transaccion. Los importes se calculan con Decimal. Las consultas de productos
leen el stock actual sin cache. Compras permite buscar y agregar articulos.
Ventas y compras incluyen filtros, busqueda y navegacion por paginas de 25 filas;
sus totales corresponden a todo el resultado filtrado. Excel requiere openpyxl,
incluido en requirements.txt.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pip install -r revenge_backend/requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
npm --prefix revenge-pos-vue test
```

Las pruebas de Python crean una base temporal `mazza_test_<identificador>` en el
MySQL configurado en `.env` y eliminan solo esa base al terminar. Necesitan un
usuario con permiso para crear bases. No modifican `mazza`.
Las pruebas de JavaScript verifican filtros, fechas de Lima, carrito y formularios.

El servidor queda limitado a 127.0.0.1 y esta preparado para el uso local descrito.

## Integracion continua y paquete

El workflow, las comprobaciones y la descarga del ZIP se explican en [CI.md](CI.md).
