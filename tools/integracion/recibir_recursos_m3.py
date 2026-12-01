"""Recibir ocho artefactos locales exactos, sin descarga, ajuste o evaluación.

No concede derechos de redistribución. Nunca añadir los recursos recibidos al
commit público mientras la procedencia siga pendiente de aclaración.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat

ROOT=Path(__file__).resolve().parents[2]


def sha(datos):return hashlib.sha256(datos).hexdigest()


def segura(path):
    path=path.absolute()
    for p in [*reversed(path.parents),path]:
        if p.exists() or p.is_symlink():
            info=p.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info,'st_file_attributes',0)&0x400:
                raise ValueError('No se recorren enlaces o uniones.')
    return path


def recibir(origen,destino=None):
    origen=segura(Path(origen));destino=segura(Path(destino) if destino else ROOT/'modulo3')
    manifest_path=ROOT/'modulo3/serving/manifiesto.json'
    manifest=json.loads(manifest_path.read_bytes())
    if (destino/'serving/manifiesto.json').read_bytes()!=manifest_path.read_bytes():
        raise ValueError('El destino no tiene el manifiesto de servicio aprobado.')
    pendientes=[]
    for rel,expected in manifest['archivos_sha256'].items():
        ruta=Path(rel)
        if ruta.is_absolute() or '..' in ruta.parts:raise ValueError('Ruta no permitida.')
        src=segura(origen/ruta);dst=segura(destino/ruta)
        datos=src.read_bytes()
        if sha(datos)!=expected:raise ValueError('Huella distinta en origen: '+rel)
        if dst.exists() and sha(dst.read_bytes())!=expected:
            raise ValueError('Conservar destino distinto; no sobrescribir: '+rel)
        pendientes.append((dst,datos))
    # Validar todos antes de escribir; nunca recalcular manifiestos o modelos.
    for dst,datos in pendientes:
        if not dst.exists():
            dst.parent.mkdir(parents=True,exist_ok=True)
            with dst.open('xb') as f:f.write(datos)
    return {'artefactos_verificados':len(pendientes),'entrenamiento':False,
            'descarga':False,'evaluacion_prueba':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--origen',required=True,help='Carpeta modulo3 local con recursos autorizados para uso local.')
    p.add_argument('--destino',help='Carpeta modulo3 de una instalación local; por defecto la de este checkout.')
    args=p.parse_args()
    try:
        print(json.dumps(recibir(**vars(args)),ensure_ascii=False,indent=2))
    except (OSError,ValueError) as exc:
        p.exit(2,f'No se pudieron recibir los recursos M3: {exc}\n'
                 'Conserva los archivos; solicita la copia exacta. No regeneres modelos o huellas.\n')
