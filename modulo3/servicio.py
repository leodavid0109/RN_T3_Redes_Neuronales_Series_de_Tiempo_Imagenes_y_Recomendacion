"""Carga local y cachés de inferencia. Sin Streamlit, ajuste o etiquetas reservadas."""
import csv
from functools import lru_cache
import hashlib
import io
import json
import pickle
from threading import RLock

from .tools.inventario import ruta_local

LOCK=RLock()
MANIFIESTO='serving/manifiesto.json'


class ErrorM3(ValueError):
    """Error público con código estable y explicación en español."""
    def __init__(self,codigo,mensaje):
        self.codigo=codigo
        super().__init__(f'{codigo}: {mensaje}')


def _json(rel):
    try:return json.loads(ruta_local(rel).read_bytes())
    except FileNotFoundError as exc:raise ErrorM3('ARTEFACTO_AUSENTE',f'Falta el archivo local {rel}.') from exc
    except (OSError,ValueError,UnicodeError) as exc:raise ErrorM3('ARTEFACTO_INCOMPATIBLE',f'No se puede leer {rel}.') from exc


def _bytes_verificados(rel,manifest):
    try:
        datos=ruta_local(rel).read_bytes()
        if hashlib.sha256(datos).hexdigest()!=manifest['archivos_sha256'][rel]:
            raise ValueError('Huella distinta.')
        return datos
    except FileNotFoundError as exc:raise ErrorM3('ARTEFACTO_AUSENTE',f'Falta el archivo local {rel}.') from exc
    except (OSError,ValueError,KeyError) as exc:raise ErrorM3('ARTEFACTO_INCOMPATIBLE',f'Integridad o ruta inválida: {rel}.') from exc


@lru_cache(maxsize=1)
def _base():
    mf=_json(MANIFIESTO)
    try:
        if mf['version']!='m3-servicio-v1' or mf['representante_neuronal']!=0:
            raise ValueError('Versión de servicio distinta.')
        catalogo=list(csv.DictReader(io.StringIO(_bytes_verificados(mf['datos']['catalogo'],mf).decode('utf-8'))))
        train=list(csv.DictReader(io.StringIO(_bytes_verificados(mf['datos']['train'],mf).decode('utf-8'))))
        registro=json.loads(_bytes_verificados(mf['datos']['registro_ids'],mf))['usuarios']
        grupos=[r['GrupoDescriptivoID'] for r in catalogo]
        if len(grupos)!=5 or len(set(grupos))!=5 or len(registro)!=len(set(registro)) or len(registro)!=mf['usuarios_registrados']:
            raise ValueError('Catálogo o registro inválidos.')
        if not all(isinstance(u,str) and u for u in registro):raise ValueError('IDs inválidos.')
        contexto={u:[] for u in registro};pares=set()
        for row in train:
            u,g=row['UserID'],row['GrupoDescriptivoID']
            if u not in contexto or g not in grupos or row['positivo']!='1' or (u,g) in pares:
                raise ValueError('Train incompatible.')
            contexto[u].append(g);pares.add((u,g))
        if len(pares)!=552 or len({u for u,g in pares})!=514:raise ValueError('Train distinto del congelado.')
        for valores in contexto.values():valores.sort()
        return {'manifest':mf,'catalogo':catalogo,'grupos':grupos,'usuarios':registro,'contexto':contexto,
                'por_grupo':{r['GrupoDescriptivoID']:r for r in catalogo}}
    except (KeyError,ValueError,TypeError) as exc:
        if isinstance(exc,ErrorM3):raise
        raise ErrorM3('ARTEFACTO_INCOMPATIBLE','Catálogo, registro o entrenamiento incompatibles.') from exc


def base():
    with LOCK:return _base()


@lru_cache(maxsize=2)
def _referencia(nombre):
    b=base();mf=b['manifest'];spec=mf['modelos'][nombre]
    _bytes_verificados(spec['archivo'],mf)
    try:
        from .src.m3.referencias import cargar_modelo
        m=cargar_modelo(spec['archivo'])
        if m['familia']!=spec['familia'] or m['grupos']!=b['grupos'] or m['pares_train']!=552:
            raise ValueError('Modelo distinto.')
        if m['metadatos']['huellas_entradas']['protocolo_sha256']!=mf['protocolo_sha256']:
            raise ValueError('Protocolo distinto.')
        return m
    except (ValueError,KeyError,TypeError,ImportError) as exc:
        raise ErrorM3('ARTEFACTO_INCOMPATIBLE',f'No se puede cargar la referencia {nombre}.') from exc


def referencia(nombre):
    with LOCK:return _referencia(nombre)


@lru_cache(maxsize=1)
def _entradas():
    b=base();mf=b['manifest'];spec=mf['modelos']['red']
    try:
        e=json.loads(_bytes_verificados(spec['entradas'],mf));s=json.loads(_bytes_verificados(spec['seleccion'],mf))
        if e['grupos']!=b['grupos'] or set(e['usuarios'])!={u for u,h in b['contexto'].items() if h}:
            raise ValueError('Vocabularios distintos.')
        if any(set(e['contexto_train'][u])!=set(b['contexto'][u]) for u in e['usuarios']):
            raise ValueError('Contexto codificado distinto de train.')
        if s['semilla_representativa']!=0 or s['metadatos']['huellas_entradas']['protocolo_sha256']!=mf['protocolo_sha256']:
            raise ValueError('Selección distinta.')
        if s['metadatos']['huellas_entradas']['train_sha256']!=mf['archivos_sha256'][mf['datos']['train']]:
            raise ValueError('Train distinto.')
        return e,s
    except (ValueError,KeyError,TypeError) as exc:
        if isinstance(exc,ErrorM3):raise
        raise ErrorM3('ARTEFACTO_INCOMPATIBLE','Codificadores o selección neuronal incompatibles.') from exc


def entradas():
    with LOCK:return _entradas()


@lru_cache(maxsize=1)
def _red():
    b=base();mf=b['manifest'];spec=mf['modelos']['red'];e,s=entradas()
    _bytes_verificados(spec['archivo'],mf)
    try:
        import torch
        from .src.m3.experimento_neuronal import cargar_checkpoint
        if str(torch.__version__)!=s['metadatos']['torch'] or torch.version.cuda is not None:
            raise ValueError('Usar torch2.11.0+cpu del entorno validado.')
        # Reconstruir para cargar no entrena; se conserva el RNG del proceso.
        with torch.random.fork_rng(devices=[]):
            red,ck=cargar_checkpoint(spec['archivo'],e,s['configuracion'],spec['identidad'],True,s['reglas_entrenamiento']['embedding_init_std'])
        if ck['semilla']!=0 or ck['epoca']!=spec['epoca']:raise ValueError('Checkpoint distinto de representante0.')
        return red
    except (ValueError,KeyError,TypeError,RuntimeError,ImportError,OSError,pickle.UnpicklingError) as exc:
        raise ErrorM3('ARTEFACTO_INCOMPATIBLE','No se puede cargar la red representante0 en CPU con el entorno validado.') from exc


def red():
    with LOCK:return _red()


def puntuar(nombre,consulta):
    try:
        if nombre=='red':
            from .src.m3.red import puntuar_red
            e,_=entradas();h=next(iter(consulta.values()))['contexto']
            return puntuar_red(red() if h else None,e,consulta)
        from .src.m3.referencias import puntuar as puntuar_referencia
        return puntuar_referencia(referencia(nombre),consulta)
    except ErrorM3:raise
    except (ValueError,KeyError,RuntimeError,ImportError) as exc:
        raise ErrorM3('ARTEFACTO_INCOMPATIBLE','No se pudo puntuar con los artefactos solicitados.') from exc
