"""Verificar insumos derivados sin acceder al ZIP ni calcular métricas."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).absolute().parents[1] / 'src'))
from m3.paquete import cargar_paquete

if __name__ == '__main__':
    p = cargar_paquete()
    print(json.dumps({'train_pares': len(p['train']), 'train_usuarios': len({r['UserID'] for r in p['train']}),
                      'grupos': len(p['grupos']), 'warm_dev_usuarios': len(p['consultas_dev']),
                      'cohortes_expuestas': list(p['contrato_dev']['cohortes']),
                      'huellas': p['huellas'], 'metricas_calculadas': False}, ensure_ascii=False, indent=2))
