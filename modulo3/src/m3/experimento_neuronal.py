"""Búsqueda/ablación/30 semillas de M3, exclusivamente warm-dev."""
import csv
import io
import json
import platform
import statistics
from time import perf_counter

import torch

from .datos import inventario, json_bytes
from .particiones import huella
from .paquete import cargar_paquete
from .evaluacion import ordenar_scores, evaluar_rankings
from .red import (fijar_semilla, preparar_entradas, tensores_train, perdida_bce, construir_red,
                  numero_parametros, puntuar_red, perdida_dev)

CONFIG = 'configs/neuronal.json'
CODIGO = ['src/m3/red.py', 'src/m3/experimento_neuronal.py', 'tools/neuronal.py']


def escribir(rel, valor):
    p = inventario.ruta_local(rel); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(json_bytes(valor))


def leer(rel):
    return json.loads(inventario.ruta_local(rel).read_bytes())


def preparar(config=CONFIG):
    cfgbytes = inventario.ruta_local(config).read_bytes(); cfg = json.loads(cfgbytes)
    if str(torch.__version__) != '2.11.0+cpu' or torch.version.cuda is not None:
        raise RuntimeError('Usar el entorno CPU existente con torch2.11.0+cpu; no instalar ni sustituir silenciosamente.')
    if (cfg['version'], cfg['cohorte'], cfg['criterio'], cfg['K']) != ('m3-neuronal-v1', 'warm_dev', 'NDCG@1', [1,2]):
        raise ValueError('Protocolo neuronal no autorizado.')
    if cfg['semilla_busqueda'] == 42 or cfg['semillas_finales'] != list(range(30)) or cfg['semilla_representativa'] != 0:
        raise ValueError('Semillas distintas de las predeclaradas.')
    if cfg['contenido'] != 'Type_onehot_catalogo_conocido_desconocido_ceros' or cfg['objetivo'] != 'BCE_exhaustiva_positivos_1_no_observados_P_div_N_denominador_suma_pesos':
        raise ValueError('Contenido/pérdida distintos del plan.')
    if not 1 <= len(cfg['configuraciones']) <= 12 or len({c['id'] for c in cfg['configuraciones']}) != len(cfg['configuraciones']):
        raise ValueError('Presupuesto inválido.')
    for c in cfg['configuraciones']:
        if c['embedding'] not in {2,4} or c['oculta'] not in {4,8} or not 0 <= c['dropout'] < 1 or c['lr'] <= 0 or c['weight_decay'] < 0:
            raise ValueError('Hiperparámetro fuera de los límites pequeños declarados.')
    if cfg['desempate'] != ['menos_parametros_entrenables','orden_configuraciones']:
        raise ValueError('Desempate no preregistrado.')
    traincfg = cfg['entrenamiento']
    if traincfg['optimizador'] != 'AdamW' or traincfg['batch'] != 'completo' or traincfg['min_delta'] != 0 or traincfg['threads_cpu'] != 1:
        raise ValueError('Reglas de entrenamiento distintas del plan.')
    if traincfg['epocas_max'] <= 0 or traincfg['paciencia'] <= 0: raise ValueError('Épocas/paciencia inválidas.')
    p = cargar_paquete()
    obs = {'pares_train': len(p['train']), 'usuarios_train': len({r['UserID'] for r in p['train']}),
           'grupos': len(p['grupos']), 'usuarios_dev': len(p['consultas_dev'])}
    if obs != cfg['esperados'] or p['huellas']['protocolo_sha256'] != cfg['protocolo_sha256']:
        raise ValueError('Discrepancia de artefactos; no reconstruir el protocolo.')
    if set(p['contrato_dev']['cohortes']) != {'warm_dev'}: raise ValueError('Exposición de otra cohorte no permitida.')
    entradas = preparar_entradas(p['train'], p['catalogo'])
    for k, pref in [('resultados','resultados/'),('modelos','models/'),('figuras','figuras/')]:
        inventario.ruta_local(cfg[k])
        if not cfg[k].startswith(pref): raise ValueError('Salida fuera del ámbito de M3.')
    meta = {'version': cfg['version'], 'protocolo_sha256': cfg['protocolo_sha256'],
            'huellas_entradas': p['huellas'], 'configuracion_sha256': huella(cfgbytes),
            'entradas_codificadas_sha256': huella(json_bytes(entradas)),
            'procedimiento_sha256': {f: huella(inventario.ruta_local(f).read_bytes()) for f in CODIGO},
            'python': platform.python_version(), 'torch': str(torch.__version__), 'dispositivo': 'cpu'}
    persistidas = inventario.ruta_local(cfg['modelos']+'/entradas.json')
    if persistidas.exists():
        guardadas = json.loads(persistidas.read_bytes())
        if huella(json_bytes(guardadas)) != meta['entradas_codificadas_sha256']:
            raise ValueError('Vocabularios/contenido guardados distintos de train/catálogo congelados.')
        entradas = guardadas  # La inferencia usa los codificadores persistidos, ya verificados.
    return cfg, p, entradas, meta


def preparar_salida(cfg, entradas, meta):
    for rel, objeto in [(cfg['modelos']+'/entradas.json', entradas),
                        (cfg['resultados']+'/config_efectiva.json', {'configuracion':cfg,'metadatos':meta})]:
        path = inventario.ruta_local(rel)
        if path.exists() and path.read_bytes() != json_bytes(objeto):
            raise ValueError('No mezclar experimentos/entornos/configuraciones distintos: '+rel)
        if not path.exists(): escribir(rel,objeto)


def evaluar_red(red, entradas, paquete):
    c = paquete['contrato_dev']
    if set(c['cohortes']) != {'warm_dev'}: raise ValueError('Solo warm-dev.')
    pred = puntuar_red(red, entradas, paquete['consultas_dev'])
    ranks = ordenar_scores(c,pred['scores'],'warm_dev',c['protocolo_sha256'])
    ev = evaluar_rankings(c,ranks,'warm_dev',c['protocolo_sha256'])
    ld, poblacion = perdida_dev(pred['scores'],c,entradas['loss']['peso_no_observado'])
    return {**pred,'rankings':ranks,'evaluacion':ev,'loss_dev':ld,'poblacion_loss_dev':poblacion}


def cargar_checkpoint(path, entradas, config, identidad, usar_contenido, init_std):
    ck = torch.load(inventario.ruta_local(path),map_location='cpu',weights_only=True)
    if ck['identidad'] != identidad: raise ValueError('Checkpoint de otra corrida.')
    red = construir_red(entradas,config,usar_contenido,init_std)
    red.load_state_dict(ck['state_dict'],strict=True); red.eval()
    if not all(p.device.type=='cpu' for p in [*red.parameters(),*red.buffers()]): raise ValueError('Tensor fuera de CPU.')
    if sum(p.numel() for p in red.parameters()) != numero_parametros(entradas,config): raise ValueError('Dimensiones incompatibles.')
    return red,ck


def ejecutar_corrida(cfg, paquete, entradas, meta, fase, nombre, config, semilla,
                     usar_contenido=True, seleccion_sha256=None):
    """Solo reanuda corridas completas con identidad exacta; nunca sustituye fallos."""
    identidad_datos = {'metadatos':meta,'fase':fase,'configuracion':config,'semilla':semilla,
                       'usar_contenido':usar_contenido,'seleccion_sha256':seleccion_sha256}
    identidad = huella(json_bytes(identidad_datos))
    base = cfg['resultados']+'/'+fase+'/'+nombre
    estado = base+'/estado.json'; curvas = base+'/curvas.jsonl'
    checkpoint = cfg['modelos']+'/'+fase+'/'+nombre+'.pt'
    if inventario.ruta_local(estado).exists():
        old = leer(estado)
        if old['identidad'] != identidad: raise ValueError('Corrida existente de otra configuración/procedimiento.')
        if old['estado'] != 'completo': raise RuntimeError('Corrida previa incompleta/fallida: conservar y revisar antes de un nuevo intento.')
        if huella(inventario.ruta_local(checkpoint).read_bytes()) != old['checkpoint_sha256']:
            raise ValueError('Checkpoint previo alterado.')
        red,_ = cargar_checkpoint(checkpoint,entradas,config,identidad,usar_contenido,cfg['entrenamiento']['embedding_init_std'])
        if evaluar_red(red,entradas,paquete) != old['prediccion_dev']: raise ValueError('Reanudación no reproduce dev.')
        return old
    if inventario.ruta_local(curvas).exists() or inventario.ruta_local(checkpoint).exists():
        raise FileExistsError('Hay artefactos sin registro de estado; no sobrescribir.')
    inventario.ruta_local(base).mkdir(parents=True,exist_ok=True)
    inventario.ruta_local(checkpoint).parent.mkdir(parents=True,exist_ok=True)
    registro={'identidad':identidad,**identidad_datos,'estado':'en_curso','checkpoint':checkpoint,'curvas':curvas}
    escribir(estado,registro); t0=perf_counter()
    try:
        reglas=cfg['entrenamiento']; fijar_semilla(semilla,reglas['threads_cpu'])
        red=construir_red(entradas,config,usar_contenido,reglas['embedding_init_std'])
        opt=torch.optim.AdamW(red.parameters(),lr=config['lr'],weight_decay=config['weight_decay'],
                              betas=(.9,.999),eps=1e-8,foreach=False,fused=False)
        us,gs,cont,y=tensores_train(entradas); alpha=entradas['loss']['peso_no_observado']
        mejor=-1.; sin_mejora=0; mejor_pred=None; mejor_epoca=None; tiempo_train=0.; tiempo_monitor=0.
        for epoca in range(1,reglas['epocas_max']+1):
            t=perf_counter(); red.train(); opt.zero_grad(set_to_none=True)
            loss=perdida_bce(red(us,gs,cont),y,alpha)
            if not torch.isfinite(loss): raise RuntimeError('Pérdida no finita.')
            loss.backward()
            if any(p.grad is not None and not torch.isfinite(p.grad).all() for p in red.parameters()):
                raise RuntimeError('Gradiente no finito.')
            grad_norm=float(torch.sqrt(sum(p.grad.detach().square().sum() for p in red.parameters() if p.grad is not None)))
            opt.step(); tiempo_train+=perf_counter()-t
            t=perf_counter(); red.eval()
            with torch.inference_mode(): train_eval=float(perdida_bce(red(us,gs,cont),y,alpha))
            pred=evaluar_red(red,entradas,paquete); metricas=pred['evaluacion']['metricas_por_K']
            valor=metricas['1']['ndcg']; mejora=valor>mejor+reglas['min_delta']
            fila={'epoca':epoca,'loss_ajuste_dropout_pre_paso':float(loss.detach()),'loss_train':train_eval,
                  'loss_dev':pred['loss_dev'],'metricas':metricas,'grad_norm':grad_norm,'mejora':mejora}
            tiempo_monitor+=perf_counter()-t
            with inventario.ruta_local(curvas).open('a',encoding='utf-8',newline='\n') as f:
                f.write(json.dumps(fila,ensure_ascii=False,sort_keys=True)+'\n')
            if mejora:
                mejor=valor; mejor_epoca=epoca; mejor_pred=pred; sin_mejora=0
                torch.save({'identidad':identidad,'semilla':semilla,'epoca':epoca,
                            'state_dict':{k:v.detach().cpu().clone() for k,v in red.state_dict().items()}},
                           inventario.ruta_local(checkpoint))
            else: sin_mejora+=1
            if sin_mejora>=reglas['paciencia']: break
        cargado,ck=cargar_checkpoint(checkpoint,entradas,config,identidad,usar_contenido,reglas['embedding_init_std'])
        repetido=evaluar_red(cargado,entradas,paquete)
        if repetido!=mejor_pred or ck['epoca']!=mejor_epoca: raise RuntimeError('Carga CPU no reproduce checkpoint elegido.')
        registro.update(estado='completo',epocas=epoca,epoca_checkpoint=mejor_epoca,
                        motivo_fin='paciencia' if sin_mejora>=reglas['paciencia'] else 'max_epocas',
                        parametros_entrenables=sum(p.numel() for p in red.parameters()),
                        prediccion_dev=mejor_pred,checkpoint_sha256=huella(inventario.ruta_local(checkpoint).read_bytes()),
                        tiempo_train_s=tiempo_train,tiempo_monitorizacion_s=tiempo_monitor,tiempo_total_s=perf_counter()-t0,
                        carga_cpu_reproduce=True)
        escribir(estado,registro)
        print(f'{fase}/{nombre}: completo, época={mejor_epoca}/{epoca}, NDCG@1={mejor:.6f}',flush=True)
        return registro
    except Exception as exc:
        registro.update(estado='error',error=f'{type(exc).__name__}: {exc}',tiempo_total_s=perf_counter()-t0)
        escribir(estado,registro)
        raise


def buscar(config=CONFIG):
    cfg,p,e,meta=preparar(config); preparar_salida(cfg,e,meta)
    resultados=[]
    for c in cfg['configuraciones']:
        r=ejecutar_corrida(cfg,p,e,meta,'busqueda',c['id'],c,cfg['semilla_busqueda'])
        resultados.append({'id':c['id'],'configuracion':c,'estado':r['estado'],
                           'parametros':r['parametros_entrenables'],'epoca_checkpoint':r['epoca_checkpoint'],
                           'epocas':r['epocas'],'tiempo_total_s':r['tiempo_total_s'],
                           'metricas':r['prediccion_dev']['evaluacion']['metricas_por_K']})
    orden={c['id']:i for i,c in enumerate(cfg['configuraciones'])}
    mejor=min(resultados,key=lambda r:(-r['metricas']['1']['ndcg'],r['parametros'],orden[r['id']]))
    seleccion={'version':cfg['version'],'metadatos':meta,'configuracion':mejor['configuracion'],
               'reglas_entrenamiento':cfg['entrenamiento'],'loss':e['loss'],
               'usar_contenido':True,'criterio':'NDCG@1 warm-dev','desempate':cfg['desempate'],
               'semillas_finales':cfg['semillas_finales'],'semilla_representativa':0,
               'ndcg1_busqueda':mejor['metricas']['1']['ndcg']}
    rel=cfg['modelos']+'/seleccion_final.json'
    if inventario.ruta_local(rel).exists() and leer(rel)!=seleccion:
        raise ValueError('No sobrescribir selección congelada distinta.')
    escribir(rel,seleccion)
    escribir(cfg['resultados']+'/busqueda.json',{'cohorte':'warm_dev','metadatos':meta,'configuraciones':resultados,
             'elegida':mejor['id'],'seleccion_sha256':huella(json_bytes(seleccion))})
    return {'elegida':mejor,'configuraciones_completas':len(resultados),'seleccion_sha256':huella(json_bytes(seleccion))}


def seleccion_actual(cfg,meta):
    s=leer(cfg['modelos']+'/seleccion_final.json')
    if s['metadatos']!=meta or not s['usar_contenido'] or s['semilla_representativa']!=0:
        raise ValueError('Selección incompatible; no mezclar configuraciones.')
    return s,huella(json_bytes(s))


def ablacion(config=CONFIG):
    cfg,p,e,meta=preparar(config); s,sha=seleccion_actual(cfg,meta)
    r=ejecutar_corrida(cfg,p,e,meta,'ablacion','sin_contenido',s['configuracion'],cfg['semilla_busqueda'],False,sha)
    referencia=leer(cfg['resultados']+'/busqueda/'+s['configuracion']['id']+'/estado.json')
    informe={'cohorte':'warm_dev','semilla':cfg['semilla_busqueda'],'afecta_seleccion':False,'seleccion_sha256':sha,
             'con_contenido':{'metricas':referencia['prediccion_dev']['evaluacion']['metricas_por_K'],
                              'epocas':referencia['epocas'],'tiempo_s':referencia['tiempo_total_s']},
             'sin_contenido':{'metricas':r['prediccion_dev']['evaluacion']['metricas_por_K'],
                              'epocas':r['epocas'],'tiempo_s':r['tiempo_total_s']},
             'cambio':'Misma arquitectura y secuencia de inicialización; tensor de contenido sustituido por ceros.'}
    escribir(cfg['resultados']+'/ablacion.json',informe)
    return informe


def finales(config=CONFIG):
    cfg,p,e,meta=preparar(config); s,sha=seleccion_actual(cfg,meta)
    rows=[]
    try:
        for seed in cfg['semillas_finales']:
            rows.append(ejecutar_corrida(cfg,p,e,meta,'semillas',f's{seed:02d}',s['configuracion'],seed,True,sha))
    finally:
        escribir(cfg['resultados']+'/estado_finales.json',{'seleccion_sha256':sha,'semillas_completas':[r['semilla'] for r in rows],
                 'faltantes':[n for n in cfg['semillas_finales'] if n not in {r['semilla'] for r in rows}],
                 'estado':'completo' if len(rows)==30 else 'incompleto'})
    return resumir(cfg,rows,sha)


def resumir(cfg,rows,sha):
    if len(rows)!=30 or {r['semilla'] for r in rows}!=set(range(30)) or any(r['estado']!='completo' or r['seleccion_sha256']!=sha for r in rows):
        raise ValueError('No resumir treinta semillas si faltan corridas o se mezclan configuraciones.')
    resumen={}
    for k in ['1','2']:
        resumen[k]={}
        for metrica in ['precision','recall','ndcg','cobertura_catalogo']:
            vals=[r['prediccion_dev']['evaluacion']['metricas_por_K'][k][metrica] for r in rows]
            resumen[k][metrica]={'media':statistics.mean(vals),'desviacion_muestral':statistics.stdev(vals),
                                'minimo':min(vals),'maximo':max(vals),'n':len(vals)}
    tabla=[]
    for r in rows:
        row={k:r[k] for k in ['semilla','estado','identidad','seleccion_sha256','epocas','epoca_checkpoint','checkpoint','checkpoint_sha256','tiempo_train_s','tiempo_monitorizacion_s','tiempo_total_s']}
        row.update(protocolo_sha256=cfg['protocolo_sha256'],usuarios_dev=86,denominador_catalogo=5)
        for k in ['1','2']:
            for metrica,valor in r['prediccion_dev']['evaluacion']['metricas_por_K'][k].items(): row[metrica+'_K'+k]=valor
        tabla.append(row)
    out=io.StringIO(newline=''); w=csv.DictWriter(out,fieldnames=list(tabla[0]),lineterminator='\n');w.writeheader();w.writerows(tabla)
    inventario.ruta_local(cfg['resultados']+'/semillas.csv').write_bytes(out.getvalue().encode('utf-8'))
    clasicos={n:leer('resultados/referencias_v1/dev_'+n+'.json')['evaluacion']['metricas_por_K'] for n in ['popularidad','item_knn']}
    rep=next(r for r in rows if r['semilla']==0)
    informe={'estado':'completo','cohorte':'warm_dev','validacion_usada_para_seleccion_y_parada':True,
             'seleccion_sha256':sha,'semillas':list(range(30)),'semilla_representativa':0,'ddof':1,
             'metricas':resumen,'referencias_deterministas':clasicos,
             'representante':{'checkpoint':rep['checkpoint'],'epoca':rep['epoca_checkpoint'],'metricas':rep['prediccion_dev']['evaluacion']['metricas_por_K']},
             'tiempo_finales_s':sum(r['tiempo_total_s'] for r in rows),'parametros':rep['parametros_entrenables'],
             'respaldo_finales':sum(r['prediccion_dev']['respaldo']['usuarios_respaldo'] for r in rows)}
    escribir(cfg['resultados']+'/resumen.json',informe)
    archivos={r['checkpoint']:r['checkpoint_sha256'] for r in rows}
    archivos[cfg['modelos']+'/entradas.json']=huella(inventario.ruta_local(cfg['modelos']+'/entradas.json').read_bytes())
    archivos[cfg['modelos']+'/seleccion_final.json']=sha
    escribir(cfg['modelos']+'/manifiesto_final.json',{'metadatos':rep['metadatos'],'seleccion_sha256':sha,'sha256_archivos':archivos})
    return informe


def repetir_dev(config=CONFIG,semilla=0):
    cfg,p,e,meta=preparar(config); s,sha=seleccion_actual(cfg,meta)
    if semilla not in cfg['semillas_finales']: raise ValueError('Semilla no registrada.')
    r=leer(cfg['resultados']+f'/semillas/s{semilla:02d}/estado.json')
    if r['estado']!='completo' or r['seleccion_sha256']!=sha or r['metadatos']!=meta: raise ValueError('Corrida incompatible/incompleta.')
    if huella(inventario.ruta_local(r['checkpoint']).read_bytes())!=r['checkpoint_sha256']: raise ValueError('Checkpoint alterado.')
    red,ck=cargar_checkpoint(r['checkpoint'],e,s['configuracion'],r['identidad'],True,cfg['entrenamiento']['embedding_init_std'])
    pred=evaluar_red(red,e,p)
    if pred!=r['prediccion_dev']: raise ValueError('Carga no reproduce scores/rankings/métricas.')
    return {'semilla':semilla,'cohorte':'warm_dev','reajuste':False,'carga_cpu_identica':True,
            'metricas':pred['evaluacion']['metricas_por_K'],'respaldo':pred['respaldo'],'epoca':ck['epoca']}


def demostrar(config=CONFIG):
    t=perf_counter(); cfg,p,e,meta=preparar(config); s,sha=seleccion_actual(cfg,meta)
    r=leer(cfg['resultados']+'/semillas/s00/estado.json')
    if r['metadatos']!=meta or r['seleccion_sha256']!=sha or r['estado']!='completo': raise ValueError('Representante incompatible.')
    if huella(inventario.ruta_local(r['checkpoint']).read_bytes())!=r['checkpoint_sha256']: raise ValueError('Representante alterado.')
    red,_=cargar_checkpoint(r['checkpoint'],e,s['configuracion'],r['identidad'],True,cfg['entrenamiento']['embedding_init_std'])
    pred=puntuar_red(red,e,p['consultas_dev']); c=p['contrato_dev']
    ranking=ordenar_scores(c,pred['scores'],'warm_dev',c['protocolo_sha256'])
    nombres={row['GrupoDescriptivoID']:row['Name'] for row in p['catalogo']}
    casos=[{'usuario_id':u,'motivo':pred['motivos_por_usuario'][u],
            'top2':[{'grupo':g,'destino':nombres[g],'logit':pred['scores'][u][g]} for g in ranking[u][:2]]}
           for u in sorted(p['consultas_dev'])[:3]]
    nuevo=puntuar_red(red,e,{'perfil_nuevo':{'contexto':[],'candidatos':e['grupos']}})
    return {'representante_fijado':0,'casos_reales_warm_dev':casos,
            'nuevo_solo_comprobacion_tecnica_sin_metricas':nuevo,'entrenamiento':False,
            'scores_no_son_conversiones':True,'tiempo_s':perf_counter()-t}
