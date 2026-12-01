"""Cold-dev únicamente; no acepta cohortes ni opciones para evaluar prueba."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).absolute().parents[1]/'src'))
from m3.experimento_cold import ejecutar, verificar

if __name__ == '__main__':
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paso',choices=['dev','verificar'])
    args=parser.parse_args()
    try:
        print(json.dumps({'dev':ejecutar,'verificar':verificar}[args.paso](),ensure_ascii=False,indent=2))
    except (ValueError,RuntimeError,FileExistsError,FileNotFoundError) as exc:
        parser.exit(2,f'{type(exc).__name__}: {exc}\n')
