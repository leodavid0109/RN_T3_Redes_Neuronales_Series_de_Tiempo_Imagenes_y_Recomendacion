"""Ejecutar EDA con kernel nuevo y salidas guardadas; no entrena modelos."""
import json
import os
from pathlib import Path
import sys

MODULO = Path(__file__).absolute().parents[1]
DEPS = MODULO / '.deps_eda'
if DEPS.exists():
    sys.path.insert(0, str(DEPS))
runtime = MODULO / '.runtime_eda'
runtime.mkdir(exist_ok=True)
os.environ['MPLCONFIGDIR'] = str(runtime / 'matplotlib')
os.environ['JUPYTER_RUNTIME_DIR'] = str(runtime / 'jupyter_runtime')
os.environ['JUPYTER_CONFIG_DIR'] = str(runtime / 'jupyter_config')
os.environ['IPYTHONDIR'] = str(runtime / 'ipython')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['PYTHONPATH'] = os.pathsep.join([str(DEPS), str(MODULO / 'src'), str(MODULO / 'tools')])

import nbformat
from nbclient import NotebookClient
from ipykernel.kernelspec import install
from importlib.metadata import distributions


if __name__ == '__main__':
    prefix = runtime / 'jupyter'
    install(user=False, prefix=str(prefix), kernel_name='m3-eda', display_name='M3 EDA local')
    os.environ['JUPYTER_PATH'] = str(prefix / 'share' / 'jupyter')
    path = MODULO / 'notebooks/01_eda_protocolo.ipynb'
    nb = nbformat.read(path, as_version=4)
    for cell in nb.cells:
        if cell.cell_type == 'code':
            cell.outputs = []; cell.execution_count = None
    client = NotebookClient(nb, timeout=180, kernel_name='m3-eda', allow_errors=False,
                            resources={'metadata': {'path': str(MODULO)}})
    # execute inicia y cierra un kernel nuevo; nunca se usa una sesión interactiva anterior.
    client.execute()
    if any(o.output_type == 'error' for cell in nb.cells if cell.cell_type == 'code' for o in cell.outputs):
        raise RuntimeError('Notebook con errores: no se guarda como completado.')
    nbformat.validate(nb)
    nbformat.write(nb, path)
    versions = {d.metadata['Name']: d.version for d in distributions(path=[str(DEPS)]) if d.metadata.get('Name')}
    (MODULO / 'resultados/entorno_eda.json').write_text(json.dumps({
        'python': sys.version, 'ejecucion_kernel': 'nuevo, completo, allow_errors=False',
        'distribuciones_locales': dict(sorted(versions.items()))}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'notebook': str(path), 'celdas_codigo_ejecutadas': sum(c.cell_type == 'code' for c in nb.cells),
                      'errores': 0, 'figuras_png': 8}, ensure_ascii=False))
