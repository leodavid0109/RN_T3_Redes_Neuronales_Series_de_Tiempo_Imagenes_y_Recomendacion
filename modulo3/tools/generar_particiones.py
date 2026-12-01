"""Generar y verificar protocolo M3; --preview no persiste asignaciones."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1] / 'src'))
from m3.particiones import generar, verificar_artefactos


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', default='configs/particiones.json')
    p.add_argument('--preview', action='store_true')
    p.add_argument('--actualizar', action='store_true', help='Reconstrucción explícita de derivados; no cambia originales.')
    p.add_argument('--verificar', action='store_true')
    args = p.parse_args()
    try:
        if args.verificar:
            from m3.datos import inventario
            cfg = json.loads(inventario.ruta_local(args.config).read_bytes())
            result = verificar_artefactos(cfg['salida'])
        else:
            result = generar(args.config, args.preview, args.actualizar)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError) as e:
        print('Particiones no completadas: ' + str(e), file=sys.stderr)
        raise SystemExit(2)
