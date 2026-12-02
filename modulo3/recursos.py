"""Recepción privada de los ocho recursos de servicio, sin ajustar modelos.

El paquete comprimido se suministra mediante Streamlit Secrets. Solo se aceptan
las rutas y bytes del manifiesto versionado; no se extraen originales ni etiquetas
de prueba y no se sobrescriben recursos diferentes.
"""
import base64
import binascii
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import tempfile
from threading import RLock
import zipfile

from .servicio import ErrorM3

RAIZ = Path(__file__).resolve().parent
LOCK = RLock()
MAX_BYTES = 1024 * 1024


def _destino(raiz, relativa):
    partes = Path(relativa)
    if partes.is_absolute() or '..' in partes.parts:
        raise ValueError('Ruta de recurso no permitida.')
    actual = raiz
    for parte in partes.parts:
        actual = actual / parte
        if actual.is_symlink() or (actual.exists() and actual.is_junction()):
            raise ValueError('No se aprovisionan recursos a través de enlaces.')
    return actual


def _manifiesto(raiz):
    return json.loads((raiz / 'serving/manifiesto.json').read_bytes())['archivos_sha256']


def recursos_disponibles(raiz=None):
    raiz = Path(raiz) if raiz is not None else RAIZ
    esperados = _manifiesto(raiz)
    with LOCK:
        return all((p := _destino(raiz, rel)).is_file()
                   and hashlib.sha256(p.read_bytes()).hexdigest() == huella
                   for rel, huella in esperados.items())


def aprovisionar(paquete_base64, raiz=None):
    """Valida el paquete completo antes de escribir; conserva huellas y recursos."""
    raiz = Path(raiz) if raiz is not None else RAIZ
    try:
        if not isinstance(paquete_base64, str) or len(paquete_base64) > MAX_BYTES * 2:
            raise ValueError('Paquete no admitido.')
        raw = base64.b64decode(paquete_base64, validate=True)
        if len(raw) > MAX_BYTES:
            raise ValueError('Paquete demasiado grande.')
        esperados = _manifiesto(raiz)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            miembros = z.infolist()
            if (len(miembros) != len(esperados)
                    or {i.filename for i in miembros} != set(esperados)
                    or sum(i.file_size for i in miembros) > MAX_BYTES):
                raise ValueError('El paquete no coincide con los ocho recursos.')
            pendientes = []
            for miembro in miembros:
                if miembro.is_dir() or stat.S_ISLNK(miembro.external_attr >> 16):
                    raise ValueError('Miembro de archivo no admitido.')
                data = z.read(miembro)
                if hashlib.sha256(data).hexdigest() != esperados[miembro.filename]:
                    raise ValueError('Huella distinta del manifiesto.')
                pendientes.append((_destino(raiz, miembro.filename), data))
        with LOCK:
            # Validar todos los destinos antes de escribir el primero.
            for destino, data in pendientes:
                if destino.exists() and destino.read_bytes() != data:
                    raise ValueError('Se conserva un recurso local diferente.')
            nuevos = 0
            for destino, data in pendientes:
                if destino.exists():
                    continue
                destino.parent.mkdir(parents=True, exist_ok=True)
                temporal = None
                try:
                    with tempfile.NamedTemporaryFile(dir=destino.parent, delete=False) as f:
                        temporal = Path(f.name)
                        f.write(data)
                    os.replace(temporal, destino)
                    nuevos += 1
                finally:
                    if temporal is not None:
                        temporal.unlink(missing_ok=True)
        return {'recursos_verificados': len(pendientes), 'archivos_recibidos': nuevos}
    except (OSError, ValueError, KeyError, binascii.Error, zipfile.BadZipFile) as exc:
        raise ErrorM3('APROVISIONAMIENTO_INVALIDO',
                      'No se pudieron validar los recursos de recomendación del alojamiento.') from exc
