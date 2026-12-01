"""Acceso a originales reutilizando inventario y claves de viabilidad."""
from pathlib import Path
import csv
import io
import json
import sys
import zipfile

MODULO = Path(__file__).absolute().parents[2]
TOOLS = MODULO / 'tools'
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import inventario as inventario
import auditar_viabilidad as viabilidad


def cargar_originales(config_rel='configs/inventario.json'):
    config_bytes = inventario.ruta_local(config_rel).read_bytes()
    cfg = json.loads(config_bytes)
    audit = inventario.auditar(cfg)  # Huella, CRC, esquema: no escribe informes.
    with zipfile.ZipFile(inventario.ruta_local(cfg['archivo_zip'])) as z:
        tablas = {s['rol']: list(csv.DictReader(io.StringIO(z.read(s['archivo']).decode('utf-8-sig'))))
                  for s in cfg['tablas']}
    mapa = {d['DestinationID']: viabilidad.clave_grupo([d[c] for c in viabilidad.ATRIBUTOS])
            for d in tablas['destinos']}
    catalogo = {}
    for d in tablas['destinos']:
        gid = mapa[d['DestinationID']]
        catalogo[gid] = {'GrupoDescriptivoID': gid, **{c: d[c] for c in viabilidad.ATRIBUTOS}}
    return tablas, mapa, dict(sorted(catalogo.items())), audit, cfg


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
