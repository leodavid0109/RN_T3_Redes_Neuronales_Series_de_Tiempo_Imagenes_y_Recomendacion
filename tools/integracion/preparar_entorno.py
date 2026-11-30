"""Preparar solo el entorno local CPU, sin tocar instalaciones globales."""
from pathlib import Path
import json
import os
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[2]
ENTORNO = ROOT / '.venv-app-cpu'
RUNTIME = ROOT / '.runtime-integracion'


def ejecutar(python, args):
    env = os.environ.copy()
    env.update(TEMP=str(RUNTIME / 'tmp'), TMP=str(RUNTIME / 'tmp'), PYTHONDONTWRITEBYTECODE='1')
    subprocess.run([str(python), '-B', '-X', 'utf8', '-m', 'pip', '--isolated', '--disable-pip-version-check', *args], cwd=ROOT, env=env, check=True)


if __name__ == '__main__':
    if sys.version_info[:2] != (3, 14):
        raise SystemExit('Usar Python 3.14 para crear el entorno CPU; se registra el parche real.')
    (RUNTIME / 'tmp').mkdir(parents=True, exist_ok=True)
    evidencia = ROOT / 'outputs/integracion'
    evidencia.mkdir(parents=True, exist_ok=True)
    if not ENTORNO.exists():
        venv.EnvBuilder(with_pip=True).create(ENTORNO)
    python = ENTORNO / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    def reporte(nombre):
        original = evidencia / (nombre + '.json')
        return str(original if not original.exists() else evidencia / (nombre + '_repeticion.json'))
    # --no-deps limita la procedencia de estas dos ruedas al índice CPU oficial.
    ejecutar(python, ['install', '--no-cache-dir', '--no-deps', '--index-url',
                     'https://download.pytorch.org/whl/cpu', 'torch==2.11.0+cpu', 'torchvision==0.26.0+cpu',
                     '--report', reporte('instalacion_pytorch_cpu')])
    # El constraint y los +cpu impiden resolver una variante CUDA en esta fase.
    requisitos = 'requirements-app-cpu.lock.txt' if (ROOT / 'requirements-app-cpu.lock.txt').exists() else 'requirements-app-cpu.txt'
    ejecutar(python, ['install', '--no-cache-dir', '--index-url', 'https://pypi.org/simple',
                     '-r', requisitos, '--report', reporte('instalacion_aplicacion')])
    ejecutar(python, ['install', '--no-deps', '--no-build-isolation', '--no-cache-dir', '--no-index', '-e', '.'])
    ejecutar(python, ['check'])
    # Comprobar el entorno sin cargar artefactos de módulos todavía no recibidos.
    subprocess.run([str(python), '-B', '-c',
        'import torch, torchvision, streamlit, pandas; '
        'assert torch.__version__ == "2.11.0+cpu"; '
        'assert torchvision.__version__ == "0.26.0+cpu"; '
        'assert streamlit.__version__ == "1.67.0"; '
        'assert torch.version.cuda is None; print("Importaciones CPU correctas")'], cwd=ROOT, check=True)
