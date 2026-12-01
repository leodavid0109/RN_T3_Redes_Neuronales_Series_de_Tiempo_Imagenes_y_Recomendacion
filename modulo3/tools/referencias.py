"""Entrada única M3 de referencias; no admite ninguna cohorte de prueba."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).absolute().parents[1] / 'src'))
from m3.experimento_referencias import ajustar, repetir_dev, demostrar

if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paso', choices=['ajustar', 'dev', 'demo'])
    parser.add_argument('--config', default='configs/referencias.json')
    args = parser.parse_args()
    try:
        resultado = {'ajustar': ajustar, 'dev': repetir_dev, 'demo': demostrar}[args.paso](args.config)
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    except (ValueError, RuntimeError, FileNotFoundError, FileExistsError) as exc:
        parser.exit(2, f'{type(exc).__name__}: {exc}\n')
