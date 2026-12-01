"""Arranque efímero solo loopback; no publicación ni inferencia científica."""
from pathlib import Path
import json
import os
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]


def main():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]
    runtime = ROOT / '.runtime-integracion'; runtime.mkdir(exist_ok=True)
    log = runtime / 'streamlit_local.log'
    cmd = [sys.executable, '-B', '-X', 'utf8', '-m', 'streamlit', 'run', 'app/Inicio.py',
           '--server.address=127.0.0.1', f'--server.port={port}', '--server.headless=true']
    result = {'comando': cmd, 'direccion': '127.0.0.1', 'publicado': False,
              'metodo': 'Servidor real, HTTP health y rutas; contenido de páginas comprobado separadamente con AppTest',
              'respuestas': {}, 'servidor_detenido': False}
    env = os.environ.copy(); env['PYTHONDONTWRITEBYTECODE'] = '1'
    with log.open('w', encoding='utf-8') as f:
        proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=f, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        try:
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError('El servidor terminó antes de responder; revisar log local.')
                try:
                    with urlopen(f'http://127.0.0.1:{port}/_stcore/health', timeout=1) as respuesta:
                        if respuesta.status == 200: break
                except OSError:
                    time.sleep(.2)
            else:
                raise RuntimeError('El servidor no respondió dentro del intervalo de comprobación.')
            for ruta in ['/_stcore/health', '/', '/demanda', '/conduccion', '/recomendacion']:
                with urlopen(f'http://127.0.0.1:{port}{ruta}', timeout=5) as respuesta:
                    result['respuestas'][ruta] = respuesta.status
                    if respuesta.status != 200:
                        raise RuntimeError('Ruta local sin respuesta correcta: ' + ruta)
        finally:
            if proc.poll() is None:
                if os.name == 'nt':
                    # Solo el árbol del proceso recién creado por esta herramienta.
                    subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True, check=True)
                else:
                    proc.terminate()
                proc.wait(timeout=10)
            try:
                with urlopen(f'http://127.0.0.1:{port}/_stcore/health', timeout=1):
                    raise RuntimeError('El servidor propio sigue activo tras el cierre.')
            except OSError:
                result['servidor_detenido'] = True
    salida=ROOT / '.runtime-integracion/servidor_revision.json'
    salida.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    main()
