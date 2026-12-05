# CI y paquete de TiendaMazza

El workflow `.github/workflows/ci.yml` se ejecuta en GitHub Actions al subir un
commit, abrir o actualizar un pull request, o usar **Run workflow** en Actions.
No inicia servidores en tu PC ni despliega la aplicacion a internet.

## Comprobaciones

1. Ubuntu 24.04 con Python 3.12, Node 24 y un servicio MySQL 8.4 temporal.
2. Instala las dependencias de Python y ejecuta pytest.
3. Instala exactamente las dependencias de package-lock.json con npm ci.
4. Ejecuta las pruebas de JavaScript y compila Vue.
5. Crea el ZIP y comprueba la aplicacion extraida mediante Flask TestClient:
   health, ruta del frontend y rechazo de acceso a la API sin autenticar.
6. Guarda el paquete solo si todos los pasos anteriores pasan. El informe JUnit
   del backend se guarda tambien cuando falla una prueba.

MySQL se crea y destruye en el runner de GitHub. Cada suite crea ademas su propia
base `mazza_test_<identificador>`. El `.env` local no es necesario: las variables
DB_HOST, DB_PORT, DB_USER y DB_PASSWORD del proceso tienen prioridad sobre el archivo.
La clave `ci-only-password` es solo para ese contenedor descartable; no es una
credencial de tu equipo. No hacen falta secretos de GitHub para ejecutar este CI.
Las Actions estan fijadas a commits y el token solo puede leer el repositorio.

## Descargar el paquete

En GitHub abre **Actions → CI TiendaMazza → ejecucion correcta → Artifacts**.
El artefacto `TiendaMazza-<commit>` contiene `TiendaMazza.zip` y se conserva 14 dias.
El ZIP incluye API, Vue compilado, esquema para instalaciones nuevas, ejemplo de
configuracion, licencias y una guia `LEEME.md`. Excluye `.env`, datos locales,
node_modules, caches, logs y resultados de pruebas. `build-info.json` indica el commit.

Para generarlo localmente despues de instalar las dependencias del proyecto:

```powershell
npm --prefix revenge-pos-vue run build
.\.venv\Scripts\python.exe scripts/package_app.py
```

El resultado queda en `release/TiendaMazza.zip`, excluido de Git. La comprobacion
no levanta un servidor ni modifica MySQL.

## Activacion y alcance

Hay que subir los cambios a GitHub, incluidas las pruebas, `schema.sql` y las
mejoras locales de backend/frontend que utiliza la suite. Guardar el YAML en este
equipo no dispara una ejecucion remota. Si Actions esta deshabilitado en el
repositorio, debe habilitarse en Settings → Actions.

CI no impide por si solo fusionar un PR rojo. Para exigirlo, configura una regla
de proteccion de main que requiera el check **Pruebas, build y paquete**.
El despliegue automatico queda fuera del alcance acordado: falta elegir destino.

Referencias: [servicios temporales](https://docs.github.com/en/actions/tutorials/use-containerized-services/use-docker-service-containers),
[artefactos de Actions](https://github.com/actions/upload-artifact).

## Dependencias existentes

La instalacion limpia de npm informa actualmente 23 alertas de seguridad en
las dependencias del proyecto (8 moderadas, 11 altas y 4 criticas). Este flujo
comprueba pruebas, compilacion y paquete; no exige un npm audit limpio ni
actualiza dependencias automaticamente. Resolver esas alertas requiere una
revision separada de compatibilidad, especialmente en las dependencias antiguas.
