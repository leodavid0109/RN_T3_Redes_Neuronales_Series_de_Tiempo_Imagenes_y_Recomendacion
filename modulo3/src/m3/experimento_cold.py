"""Comparación cold-dev sin ajuste, sin acceso predictivo a prueba."""
from collections import Counter
import csv
import io
import json
import platform

from .datos import inventario, json_bytes
from .particiones import huella
from .paquete import PAQUETE
from .evaluacion import validar_contrato, ordenar_scores, evaluar_rankings
from .referencias import cargar_modelo, puntuar
from .experimento_referencias import preparar as preparar_referencias
from .experimento_neuronal import preparar as preparar_neuronal, cargar_checkpoint
from .red import puntuar_red
from .cold import puntuar_uniforme, seleccionar, esperanza_uniforme

CONFIG = 'configs/cold.json'
CODIGO = ['src/m3/cold.py', 'src/m3/experimento_cold.py', 'tools/cold.py']


def leer(rel):
    return json.loads(inventario.ruta_local(rel).read_bytes())


def guardar_nuevo(rel, valor):
    p = inventario.ruta_local(rel); datos = json_bytes(valor)
    if p.exists():
        if p.read_bytes() != datos:
            raise FileExistsError('Conservar evidencia anterior; no sobrescribir: '+rel)
        return
    p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(datos)


def preparar(config=CONFIG):
    cfg = leer(config)
    if (cfg['version'],cfg['cohorte'],cfg['K'],cfg['estrategias'],cfg['semilla_uniforme'],
        cfg['criterio'],cfg['desempate'],cfg['representante_neuronal']) != (
        'm3-cold-v1','cold_dev',[1,2],['popularidad','uniforme'],20261130,
        'NDCG@1 cold-dev','popularidad',0):
        raise ValueError('Decisiones distintas del plan previo.')
    if cfg['resultados'] != 'resultados/cold_v1' or cfg['plan_final'] != 'configs/evaluacion_final.json':
        raise ValueError('Usar salidas predeclaradas; una corrección exige versión explícita.')
    _, p, meta_ref = preparar_referencias()
    _, _, entradas, meta_red = preparar_neuronal()
    if p['huellas']['protocolo_sha256'] != cfg['protocolo_sha256']:
        raise ValueError('Protocolo distinto; no reconstruir.')
    # El archivo contiene todas las cohortes. Se conserva solo cold-dev antes de
    # validar etiquetas o puntuar; ninguna función de esta fase expone prueba.
    contrato = leer(PAQUETE+'/evaluacion.json')
    contrato['cohortes'] = {'cold_dev': contrato['cohortes']['cold_dev']}
    e, _ = validar_contrato(contrato,'cold_dev',cfg['protocolo_sha256'])
    observados = {'pares_train':len(p['train']),
                  'usuarios_train':len({r['UserID'] for r in p['train']}),
                  'grupos':len(p['grupos']), 'usuarios_cold_dev':len(e['usuarios'])}
    if observados != cfg['esperados']: raise ValueError('Población distinta del plan.')
    roles = list(csv.DictReader(io.StringIO(inventario.ruta_local(PAQUETE+'/usuarios.csv').read_text(encoding='utf-8'))))
    cold = {r['UserID'] for r in roles if r['cohorte'].startswith('cold_')}
    if cold & set(entradas['usuarios']): raise ValueError('Usuario cold presente en ajuste neuronal.')
    if cold & {r['UserID'] for r in p['train']}: raise ValueError('Usuario cold presente en train.')
    if any(e['contexto'][u] or set(e['candidatos'][u]) != set(p['grupos']) for u in e['usuarios']):
        raise ValueError('Cold debe usar catálogo completo y contexto vacío.')
    consultas = {u:{'contexto':[], 'candidatos':list(e['candidatos'][u])} for u in e['usuarios']}
    rm = leer('models/referencias_v1/manifiesto.json')
    for nombre,h in rm['sha256_archivos'].items():
        if huella(inventario.ruta_local('models/referencias_v1/'+nombre).read_bytes()) != h:
            raise ValueError('Referencia alterada: '+nombre)
    modelos = {n:cargar_modelo('models/referencias_v1/'+n+'.json',meta_ref) for n in ['popularidad','item_knn']}
    r = leer('resultados/neuronal_v1/semillas/s00/estado.json')
    if r['estado'] != 'completo' or r['semilla'] != 0 or r['metadatos'] != meta_red:
        raise ValueError('Representante distinto o incompatible.')
    if huella(inventario.ruta_local(r['checkpoint']).read_bytes()) != r['checkpoint_sha256']:
        raise ValueError('Representante alterado.')
    red,_ = cargar_checkpoint(r['checkpoint'],entradas,r['configuracion'],r['identidad'],True,.05)
    meta = {'protocolo':p['huellas'],'configuracion_sha256':huella(inventario.ruta_local(config).read_bytes()),
            'codigo_sha256':{f:huella(inventario.ruta_local(f).read_bytes()) for f in CODIGO},
            'modelos_sha256':{f:huella(inventario.ruta_local(f).read_bytes()) for f in [
                'models/referencias_v1/popularidad.json','models/referencias_v1/item_knn.json',r['checkpoint']]},
            'python':platform.python_version(), 'torch':meta_red['torch'], 'ajuste':False}
    return cfg,contrato,consultas,modelos,red,entradas,meta


def comparar(cfg, contrato, consultas, modelos, red, entradas):
    pred = {'popularidad':puntuar(modelos['popularidad'],consultas),
            'uniforme':puntuar_uniforme(consultas,cfg['semilla_uniforme'])}
    for nombre,p in pred.items():
        p['rankings'] = ordenar_scores(contrato,p['scores'],'cold_dev',cfg['protocolo_sha256'])
        p['evaluacion'] = evaluar_rankings(contrato,p['rankings'],'cold_dev',cfg['protocolo_sha256'])
    respaldos = {}
    for nombre, p in [('item_knn',puntuar(modelos['item_knn'],consultas)),
                       ('red_semilla0',puntuar_red(red,entradas,consultas))]:
        rank = ordenar_scores(contrato,p['scores'],'cold_dev',cfg['protocolo_sha256'])
        iguales = p['scores'] == pred['popularidad']['scores'] and rank == pred['popularidad']['rankings']
        if not iguales: raise ValueError('Respaldo esperado no coincide: investigar sin cambiar política.')
        respaldos[nombre] = {'equivalente_a':'popularidad','scores_y_rankings_identicos':iguales,
            'respaldo':p['respaldo'],'motivos_por_usuario':p['motivos_por_usuario'],
            'metricas_adicionales_calculadas':False}
    return pred,seleccionar(pred),esperanza_uniforme(contrato),respaldos


def ejecutar(config=CONFIG):
    cfg,c,q,models,red,e,meta = preparar(config)
    salida = inventario.ruta_local(cfg['resultados'])
    if salida.exists(): raise FileExistsError('Corrida ya iniciada: usar verificar; conservar evidencia previa.')
    salida.mkdir(parents=True)
    guardar_nuevo(cfg['resultados']+'/config_efectiva.json',{'configuracion':cfg,'metadatos':meta})
    pred,sel,analitica,respaldos = comparar(cfg,c,q,models,red,e)
    analitica['ndcg1_observado_uniforme'] = pred['uniforme']['evaluacion']['metricas_por_K']['1']['ndcg']
    objetos = {**{'dev_'+n+'.json':p for n,p in pred.items()},'seleccion.json':sel,
               'analitica_uniforme.json':analitica,'respaldos.json':respaldos}
    for nombre,obj in objetos.items(): guardar_nuevo(cfg['resultados']+'/'+nombre,obj)
    out = io.StringIO(newline=''); filas = []
    for n,p in pred.items():
        for k,m in p['evaluacion']['metricas_por_K'].items(): filas.append({'estrategia':n,'K':k,**m})
    w=csv.DictWriter(out,fieldnames=list(filas[0]),lineterminator='\n');w.writeheader();w.writerows(filas)
    (salida/'comparacion.csv').write_bytes(out.getvalue().encode('utf-8'))
    archivos = sorted(['config_efectiva.json','comparacion.csv',*objetos])
    guardar_nuevo(cfg['resultados']+'/manifiesto.json',{'metadatos':meta,'cohorte':'cold_dev',
        'archivos_sha256':{f:huella((salida/f).read_bytes()) for f in archivos}})
    return {'seleccion':sel,'metricas':{n:p['evaluacion']['metricas_por_K'] for n,p in pred.items()},
            'esperanza_uniforme_ndcg1':analitica['esperanza_ndcg1'],'respaldos':{n:p['respaldo'] for n,p in respaldos.items()}}


def verificar(config=CONFIG):
    cfg,c,q,models,red,e,meta = preparar(config)
    manifest = leer(cfg['resultados']+'/manifiesto.json')
    if manifest['metadatos'] != meta: raise ValueError('Configuración/entorno/código distintos de la corrida.')
    for f,h in manifest['archivos_sha256'].items():
        if huella(inventario.ruta_local(cfg['resultados']+'/'+f).read_bytes()) != h: raise ValueError('Resultado alterado: '+f)
    pred,sel,analitica,respaldos = comparar(cfg,c,q,models,red,e)
    assert all(pred[n] == leer(cfg['resultados']+'/dev_'+n+'.json') for n in pred)
    assert sel == leer(cfg['resultados']+'/seleccion.json') and respaldos == leer(cfg['resultados']+'/respaldos.json')
    return {'cohorte':'cold_dev','usuarios':len(q),'carga_reproduce_scores_rankings_metricas':True,
            'ajuste':False,'seleccion':sel,'metricas_prueba':False}
