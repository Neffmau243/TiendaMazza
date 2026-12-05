"""Build a source + compiled frontend ZIP, without local configuration or data."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def package_app():
    frontend = ROOT / 'revenge-pos-vue/dist'
    if not (frontend / 'index.html').is_file():
        raise SystemExit('Compila el frontend primero: npm --prefix revenge-pos-vue run build')

    files = [ROOT / name for name in (
        'app.py', 'revenge_backend/requirements.txt', 'revenge_backend/.env.example',
        'revenge_backend/schema.sql', 'revenge_backend/migrate_passwords.py',
    )]
    for directory in ('config', 'controllers', 'models', 'routes', 'services', 'utils'):
        files.extend(sorted((ROOT / 'revenge_backend' / directory).rglob('*.py')))
    files.extend(sorted(path for path in frontend.rglob('*') if path.is_file()))
    output = ROOT / 'release/TiendaMazza.zip'
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, 'w', compression=ZIP_DEFLATED) as bundle:
        for path in files:
            bundle.write(path, path.relative_to(ROOT).as_posix())
        bundle.write(ROOT / 'docs/PAQUETE.md', 'LEEME.md')
        bundle.write(ROOT / 'revenge-pos-vue/src/assets/fonts/OFL.txt', 'licenses/Manrope-OFL.txt')
        bundle.write(ROOT / 'revenge-pos-vue/node_modules/@fortawesome/fontawesome-free/LICENSE.txt',
                     'licenses/Font-Awesome-LICENSE.txt')
        bundle.writestr('build-info.json', json.dumps({
            'application': 'TiendaMazza',
            'source_commit': os.getenv('GITHUB_SHA', 'local'),
        }, indent=2) + '\n')

    with ZipFile(output) as bundle, TemporaryDirectory(prefix='mazza-package-', dir=output.parent) as temp:
        assert Path(temp).resolve().is_relative_to(output.parent.resolve())
        names = bundle.namelist()
        assert bundle.testzip() is None, 'El ZIP esta corrupto'
        assert not any(Path(name).name == '.env' or '__pycache__' in Path(name).parts
                       or name.endswith(('.pyc', '.log', '.xml')) for name in names)
        bundle.extractall(temp)
        # Exercise the extracted application without starting a server or using MySQL.
        subprocess.run([sys.executable, '-c', """
from app import create_app
client = create_app(serve_frontend=True).test_client()
assert client.get('/health').status_code == 200
page = client.get('/dashboard')
assert page.status_code == 200 and b'TiendaMazza' in page.data
assert client.get('/api/productos').status_code == 401
"""], cwd=temp, check=True)
    print(f'Paquete verificado: {output.relative_to(ROOT)} ({output.stat().st_size:,} bytes)')


if __name__ == '__main__':
    package_app()
