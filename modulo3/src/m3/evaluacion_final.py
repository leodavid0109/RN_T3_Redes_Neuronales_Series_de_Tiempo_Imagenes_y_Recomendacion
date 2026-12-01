"""Congelar/verificar plan; apertura de prueba separada y explícitamente bloqueada por defecto."""
import json
import statistics

from .datos import inventario, json_bytes
from .particiones import huella
from .paquete import PAQUETE
from .evaluacion import validar_contrato, ordenar_scores, evaluar_rankings
from .referencias import puntuar
from .red import puntuar_red
from .cold import puntuar_uniforme
from .experimento_cold import leer, guardar_nuevo, preparar as preparar_cold
from .experimento_neuronal import preparar as preparar_neuronal, cargar_checkpoint

PLAN='configs/evaluacion_final_v2.json'
SELLO='resultados/cold_v1/plan_final_v2.json'
CODIGO=['src/m3/evaluacion_final.py','tools/evaluacion_final.py','tools/verificar_cold.py',
        'src/m3/cold.py','src/m3/experimento_cold.py','tools/cold.py',
        'src/m3/evaluacion.py','src/m3/paquete.py','src/m3/red.py',
        'src/m3/experimento_neuronal.py','src/m3/referencias.py',
        'src/m3/experimento_referencias.py']


def congelar():
    cfg=leer('configs/cold.json'); dev=leer(cfg['resultados']+'/manifiesto.json')
    for f,h in dev['archivos_sha256'].items():
        if huella(inventario.ruta_local(cfg['resultados']+'/'+f).read_bytes()) != h:
            raise ValueError('Evidencia cold-dev alterada.')
    seleccion=leer(cfg['resultados']+'/seleccion.json')
    if seleccion['criterio'] != 'NDCG@1 cold-dev': raise ValueError('Criterio distinto.')
    mf=leer('models/neuronal_v1/manifiesto_final.json')
    nr=leer('models/neuronal_v1/seleccion_final.json')
    if nr['semilla_representativa'] != 0 or nr['semillas_finales'] != list(range(30)):
        raise ValueError('Semillas finales distintas.')
    resumen=leer(PAQUETE+'/resumen.json')  # Solo tamaños estructurales congelados.
    semillas=[]
    for s in range(30):
        registro=f'resultados/neuronal_v1/semillas/s{s:02d}/estado.json'
        r=leer(registro)
        if r['estado']!='completo' or r['semilla']!=s or r['configuracion']!=nr['configuracion']:
            raise ValueError('Corrida final incompleta/distinta.')
        if r['seleccion_sha256']!=mf['seleccion_sha256'] or r['checkpoint_sha256']!=mf['sha256_archivos'][r['checkpoint']]:
            raise ValueError('Checkpoint de otra selección.')
        semillas.append({'semilla':s,'checkpoint':r['checkpoint'],'sha256':r['checkpoint_sha256'],
                         'registro':registro,'identidad':r['identidad'],'epoca':r['epoca_checkpoint']})
    rutas=set(CODIGO+['configs/cold.json','configs/neuronal.json','configs/referencias.json',
             'configs/particiones.json','configs/inventario.json',cfg['resultados']+'/manifiesto.json',
             cfg['resultados']+'/verificacion.json','configs/evaluacion_final.json',
             'resultados/cold_v1/plan_final.json','docs/ia/correccion_plan_v2/evaluacion_final_v1.py.txt',
             'docs/ia/correccion_plan_v2/verificar_cold_v1.py.txt','docs/ia/correccion_plan_v2/incidencia.json'])
    rutas.update(PAQUETE+'/'+f for f in leer(PAQUETE+'/manifiesto.json')['artefactos_sha256'])
    rutas.add(PAQUETE+'/manifiesto.json')
    rutas.update(cfg['resultados']+'/'+f for f in dev['archivos_sha256'])
    rutas.update(s['registro'] for s in semillas)
    modelos=[]
    for carpeta in ['models/neuronal_v1','models/referencias_v1']:
        for p in sorted(inventario.ruta_local(carpeta).rglob('*')):
            if p.is_symlink() or p.is_junction(): raise ValueError('No recorrer enlaces de modelos.')
            if p.is_file():
                rel=p.relative_to(inventario.ruta_local('.')).as_posix()
                modelos.append(rel);rutas.add(rel)
    hashes={f:huella(inventario.ruta_local(f).read_bytes()) for f in sorted(rutas)}
    for s in semillas:
        if hashes[s['checkpoint']]!=s['sha256']: raise ValueError('Pesos alterados.')
    esperado={n:{k:resumen['cohortes'][n][k] for k in ['usuarios','pares_objetivo','candidatos']}
              for n in ['warm_test','cold_test']}
    plan={'version':'m3-evaluacion-final-v2','protocolo_sha256':cfg['protocolo_sha256'],
        'estado':'congelado_sin_ejecutar_prueba','K':[1,2],
        'metricas':['precision','recall','ndcg','cobertura_catalogo'],
        'seleccion_con_prueba':False,'reajuste':False,'mezclar_warm_cold':False,
        'cohortes':['warm_test','cold_test'],'esperados_estructurales':esperado,
        'modelos_warm':['popularidad','item_knn','red_semillas_0_29'],
        'modelos_json':{'popularidad':'models/referencias_v1/popularidad.json',
                        'item_knn':'models/referencias_v1/item_knn.json'},
        'semillas_neuronales':semillas,'representante':0,'resumen_ddof':1,
        'estrategia_cold_principal':seleccion['estrategia'],
        'estrategias_cold':['popularidad','uniforme'],'semilla_uniforme':cfg['semilla_uniforme'],
        'algoritmo_uniforme':cfg['algoritmo_uniforme'],
        'respaldo_cold':'comprobar_scores_rankings_popularidad_para_knn_y_30_redes_sin_metricas_duplicadas',
        'errores':cfg['errores'],'indefinidos':'None_con_denominadores_explicitos',
        'desempate_ranking':'score_desc_id_asc_evaluador',
        'salida':'resultados/evaluacion_final_v2','archivos_modelos':modelos,
        'checkpoints_diagnosticos_no_evaluados':[f for f in modelos if '/busqueda/' in f or '/ablacion/' in f],
        'archivos_sha256':hashes,'entorno':nr['metadatos'],
        'sustituye_plan':{'ruta':'configs/evaluacion_final.json',
            'sha256':huella(inventario.ruta_local('configs/evaluacion_final.json').read_bytes()),
            'motivo':'Verificación independiente no debe sobrescribir evidencia por ausencia de instantánea local.',
            'cambio_modelos_politicas_metricas':False},
        'comando_futuro':'python -B modulo3/tools/evaluacion_final.py ejecutar --abrir-prueba --plan-sha256 <SHA256_DEL_PLAN>'}
    guardar_nuevo(PLAN,plan)
    sha=huella(inventario.ruta_local(PLAN).read_bytes())
    guardar_nuevo(SELLO,{'plan':PLAN,'sha256':sha,'prueba_ejecutada':False})
    return {'plan':PLAN,'sha256':sha,'archivos_con_huella':len(hashes),'modelos_archivados':len(modelos),
            'semillas':len(semillas),'representante':0,'prueba_ejecutada':False}


def verificar_plan():
    plan=leer(PLAN);sha=huella(inventario.ruta_local(PLAN).read_bytes())
    sello=leer(SELLO)
    if sello!={'plan':PLAN,'sha256':sha,'prueba_ejecutada':False}: raise ValueError('Sello distinto del plan congelado.')
    if plan['K']!=[1,2] or plan['representante']!=0 or [s['semilla'] for s in plan['semillas_neuronales']]!=list(range(30)):
        raise ValueError('Contrato final distinto.')
    if plan['seleccion_con_prueba'] or plan['reajuste'] or plan['mezclar_warm_cold']:
        raise ValueError('No seleccionar/reajustar/mezclar con prueba.')
    for f,h in plan['archivos_sha256'].items():
        if huella(inventario.ruta_local(f).read_bytes())!=h: raise ValueError('Archivo congelado alterado: '+f)
    return plan,sha


def resumen_semillas(evaluaciones):
    if set(evaluaciones)!=set(range(30)): raise ValueError('Resumen requiere todas las semillas; no excluir fallos.')
    out={}
    for k in ['1','2']:
        out[k]={}
        for metrica in ['precision','recall','ndcg','cobertura_catalogo']:
            valores=[evaluaciones[s]['evaluacion']['metricas_por_K'][k][metrica] for s in range(30)]
            if any(v is None for v in valores): raise ValueError('Métrica indefinida: informar antes de resumir.')
            out[k][metrica]={'n':30,'media':statistics.mean(valores),
                'desviacion_muestral':statistics.stdev(valores),'minimo':min(valores),'maximo':max(valores)}
    return {'metricas':out,'ddof':1,'representante':0,
            'representante_metricas':evaluaciones[0]['evaluacion']['metricas_por_K'],
            'seleccion_de_semilla_por_prueba':False}


def ejecutar_final(abrir_prueba=False, plan_sha256=None):
    # Barrera previa a cualquier lectura de etiquetas o configuración. No invocar
    # en la fase cold-dev. El usuario debe autorizar la apertura posterior.
    if abrir_prueba is not True or not isinstance(plan_sha256,str) or len(plan_sha256)!=64:
        raise PermissionError('Prueba bloqueada: requiere apertura explícita y SHA-256 exacto del plan.')
    plan,sha=verificar_plan()
    if plan_sha256!=sha: raise PermissionError('Huella de apertura distinta del plan.')
    destino=inventario.ruta_local(plan['salida'])
    if destino.exists(): raise FileExistsError('Conservar evaluación previa; no sobrescribir ni seleccionar de nuevo.')
    # Estas etiquetas solo se consultan después de la barrera explícita.
    contrato=leer(PAQUETE+'/evaluacion.json')
    contrato['cohortes']={n:contrato['cohortes'][n] for n in plan['cohortes']}
    consultas={}
    for n in plan['cohortes']:
        e,_=validar_contrato(contrato,n,plan['protocolo_sha256'])
        actual={'usuarios':len(e['usuarios']),'pares_objetivo':sum(len(v) for v in e['relevantes'].values()),
                'candidatos':sum(len(v) for v in e['candidatos'].values())}
        if actual!=plan['esperados_estructurales'][n]: raise ValueError('Estructura de prueba diferente.')
        consultas[n]={u:{'contexto':e['contexto'][u],'candidatos':e['candidatos'][u]} for u in e['usuarios']}
    # Cargar modelos existentes; no ajustar y no reabrir búsquedas.
    _,_,_,modelos,_,_,_=preparar_cold()
    cfg_red,_,entradas,meta_red=preparar_neuronal()
    destino.mkdir(parents=True)
    guardar_nuevo(plan['salida']+'/estado.json',{'estado':'en_curso','plan_sha256':sha})
    def evaluar(pred,n):
        ranks=ordenar_scores(contrato,pred['scores'],n,plan['protocolo_sha256'])
        return {**pred,'rankings':ranks,'evaluacion':evaluar_rankings(contrato,ranks,n,plan['protocolo_sha256'])}
    salidas={}
    def persistir(nombre,obj):
        guardar_nuevo(plan['salida']+'/'+nombre+'.json',obj);salidas[nombre]=obj
    for nombre,modelo in modelos.items(): persistir('warm_'+nombre,evaluar(puntuar(modelo,consultas['warm_test']),'warm_test'))
    pop=puntuar(modelos['popularidad'],consultas['cold_test'])
    persistir('cold_popularidad',evaluar(pop,'cold_test'))
    persistir('cold_uniforme',evaluar(puntuar_uniforme(consultas['cold_test'],plan['semilla_uniforme']),'cold_test'))
    knn=puntuar(modelos['item_knn'],consultas['cold_test']);alias={}
    if knn['scores']!=pop['scores']: raise ValueError('kNN cold dejó de ser respaldo; no reinterpretar política.')
    alias['item_knn']={'equivalente_a':'popularidad','respaldo':knn['respaldo'],'motivos_por_usuario':knn['motivos_por_usuario']}
    finales={}
    for s in plan['semillas_neuronales']:
        r=leer(s['registro'])
        if r['metadatos']!=meta_red: raise ValueError('Entorno/procedimiento neural diferente.')
        red,_=cargar_checkpoint(s['checkpoint'],entradas,r['configuracion'],s['identidad'],True,cfg_red['entrenamiento']['embedding_init_std'])
        pred=evaluar(puntuar_red(red,entradas,consultas['warm_test']),'warm_test')
        finales[s['semilla']]=pred;persistir(f"warm_red_s{s['semilla']:02d}",pred)
        cold=puntuar_red(red,entradas,consultas['cold_test'])
        if cold['scores']!=pop['scores']: raise ValueError('Red cold dejó de ser respaldo; investigar sin modificarla.')
        alias[f"red_s{s['semilla']:02d}"]={'equivalente_a':'popularidad','respaldo':cold['respaldo'],'motivos_por_usuario':cold['motivos_por_usuario']}
    persistir('resumen_warm_semillas',resumen_semillas(finales))
    persistir('cold_aliases_sin_metricas_duplicadas',alias)
    persistir('comparacion',{'plan_sha256':sha,'warm':{n:salidas['warm_'+n]['evaluacion']['metricas_por_K'] for n in modelos},
        'red_30':salidas['resumen_warm_semillas'],'cold_principal_fijada_en_dev':plan['estrategia_cold_principal'],
        'cold':{n:salidas['cold_'+n]['evaluacion']['metricas_por_K'] for n in plan['estrategias_cold']},
        'warm_cold_agregados':False,'reajuste':False,'seleccion_con_prueba':False})
    guardar_nuevo(plan['salida']+'/manifiesto.json',{'plan_sha256':sha,'archivos_sha256':{
        n+'.json':huella(inventario.ruta_local(plan['salida']+'/'+n+'.json').read_bytes()) for n in sorted(salidas)}})
    # El estado inicial se conserva; la finalización usa otro archivo.
    guardar_nuevo(plan['salida']+'/finalizacion.json',{'estado':'completo','plan_sha256':sha,'usuarios_descartados_por_modelo':0})
    return {'estado':'completo','salida':plan['salida'],'plan_sha256':sha}
