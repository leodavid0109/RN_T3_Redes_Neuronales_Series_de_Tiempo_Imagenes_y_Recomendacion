"""Consumir el paquete congelado, sin originales ni regeneración de particiones."""
import csv
import io
import json

from .datos import inventario, json_bytes
from .particiones import huella
from .evaluacion import validar_contrato

PAQUETE = 'data/processed/protocolo_v1'


def cargar_paquete():
    """Verificación de integridad/estructura; expone etiquetas solo de warm-dev.

    No vuelve a reconciliar CSV crudos: esa auditoría pertenece a la preparación.
    El contrato completo se lee para verificar su archivo, pero no se entregan
    al ajuste o evaluación las etiquetas de ninguna otra cohorte.
    """
    def leer(nombre):
        return inventario.ruta_local(PAQUETE + '/' + nombre).read_bytes()
    manifest = json.loads(leer('manifiesto.json'))
    for name, digest in manifest['artefactos_sha256'].items():
        if '/' in name or '\\' in name or name in {'.', '..'}:
            raise ValueError('Nombre inseguro en manifiesto.')
        if huella(leer(name)) != digest:
            raise ValueError('Artefacto congelado alterado: ' + name)
    effective = json.loads(leer('config_efectiva.json'))
    protocol = manifest['protocolo_sha256']
    if huella(json_bytes(effective)) != protocol:
        raise ValueError('Identidad de protocolo incompatible.')
    cfg = effective['configuracion']
    if huella(inventario.ruta_local(effective['ruta_configuracion_fuente']).read_bytes()) != effective['sha256_configuracion']:
        raise ValueError('Configuración de partición alterada.')
    if huella(inventario.ruta_local(cfg['config_inventario']).read_bytes()) != effective['huellas_entradas']['config_inventario']:
        raise ValueError('Configuración del inventario alterada.')
    for name, digest in effective['huellas_implementacion_preparacion'].items():
        if huella(inventario.ruta_local(name).read_bytes()) != digest:
            raise ValueError('Preparación distinta de la congelada: ' + name)
    if (cfg['unidad'], cfg['fuente'], cfg['senal'], cfg['K']) != ('grupo_descriptivo_exacto', 'historial', 'presencia', [1, 2]):
        raise ValueError('Protocolo distinto del autorizado para referencias.')
    def csv_rows(name):
        return list(csv.DictReader(io.StringIO(leer(name).decode('utf-8'))))
    train = csv_rows('train.csv'); catalogo = csv_rows('catalogo.csv')
    grupos = [r['GrupoDescriptivoID'] for r in catalogo]
    pares = {(r['UserID'], r['GrupoDescriptivoID']) for r in train}
    if len(pares) != len(train) or any(r['positivo'] != '1' or r['GrupoDescriptivoID'] not in grupos for r in train):
        raise ValueError('Entrenamiento no binario, repetido o fuera de catálogo.')
    resumen = json.loads(leer('resumen.json'))
    if len(train) != resumen['train']['pares'] or len({u for u, g in pares}) != resumen['train']['usuarios']:
        raise ValueError('Conteos train no concuerdan con resumen congelado.')
    asignaciones = csv_rows('pares.csv')
    if pares != {(r['UserID'], r['GrupoDescriptivoID']) for r in asignaciones if r['particion'] == 'train'}:
        raise ValueError('Train no coincide con asignaciones congeladas.')
    # Control estructural de ausencia de reservados, sin evaluar sus rankings.
    if pares & {(r['UserID'], r['GrupoDescriptivoID']) for r in asignaciones if r['particion'] != 'train'}:
        raise ValueError('Interacción reservada dentro de train.')
    contrato = json.loads(leer('evaluacion.json'))
    if contrato['protocolo_sha256'] != protocol or contrato['catalogo'] != grupos:
        raise ValueError('Contrato y catálogo no coinciden con protocolo.')
    contrato['cohortes'] = {'warm_dev': contrato['cohortes']['warm_dev']}
    e, _ = validar_contrato(contrato, 'warm_dev', protocol)
    for u in e['usuarios']:
        contexto = {g for user, g in pares if user == u}
        if set(e['contexto'][u]) != contexto or len(e['relevantes'][u]) != 1:
            raise ValueError('Warm-dev no coincide con el contexto de train o su único objetivo.')
        if any((u, g) in pares for g in e['relevantes'][u]):
            raise ValueError('Objetivo dev usado en entrenamiento.')
    consultas = {u: {'contexto': list(e['contexto'][u]), 'candidatos': list(e['candidatos'][u])} for u in e['usuarios']}
    return {'train': train, 'grupos': grupos, 'catalogo': catalogo, 'contrato_dev': contrato, 'consultas_dev': consultas,
            'huellas': {'protocolo_sha256': protocol, 'manifiesto_sha256': huella(leer('manifiesto.json')),
                        'train_sha256': manifest['artefactos_sha256']['train.csv'],
                        'evaluacion_sha256': manifest['artefactos_sha256']['evaluacion.json'],
                        'catalogo_sha256': manifest['artefactos_sha256']['catalogo.csv'],
                        'evaluador_sha256': huella(inventario.ruta_local('src/m3/evaluacion.py').read_bytes())}}
