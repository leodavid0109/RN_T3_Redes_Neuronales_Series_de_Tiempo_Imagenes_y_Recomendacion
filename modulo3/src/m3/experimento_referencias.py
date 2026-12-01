"""Búsqueda pequeña preregistrada; solo train/warm-dev, sin interfaz de prueba."""
import csv
import io
import json
import os
import platform
from time import perf_counter

from .datos import inventario, json_bytes
from .particiones import huella
from .paquete import cargar_paquete
from .evaluacion import ordenar_scores, evaluar_rankings
from .referencias import ajustar_popularidad, ajustar_knn, puntuar, guardar_modelo, cargar_modelo

CONFIG = 'configs/referencias.json'
CODIGO = ['src/m3/referencias.py', 'src/m3/experimento_referencias.py', 'src/m3/paquete.py', 'tools/referencias.py']


def preparar(config=CONFIG):
    cfg_bytes = inventario.ruta_local(config).read_bytes(); cfg = json.loads(cfg_bytes)
    if (cfg['cohorte_seleccion'], cfg['criterio'], cfg['K']) != ('warm_dev', 'NDCG@1', [1, 2]):
        raise ValueError('Esta fase solo admite warm-dev y el criterio congelado.')
    if cfg['knn'] != {'vecinos': [1, 2, 3, 4], 'contraccion': [0, 5, 10], 'score': 'suma_similitudes_vecinos_del_candidato'}:
        raise ValueError('Presupuesto/score distinto del plan preregistrado.')
    if cfg['desempate_seleccion'] != ['menos_vecinos', 'menor_contraccion'] or cfg['version_procedimiento'] != 'm3-referencias-v1':
        raise ValueError('Regla/version distinta del plan.')
    if cfg['respaldo'] != {'sin_contexto': 'popularidad_train', 'sin_senal_en_todos_los_candidatos': 'popularidad_train', 'ceros_parciales': 'mantener_cero'}:
        raise ValueError('Respaldo distinto del plan.')
    p = cargar_paquete()
    observados = {'pares_train': len(p['train']), 'usuarios_train': len({r['UserID'] for r in p['train']}),
                  'grupos': len(p['grupos']), 'usuarios_warm_dev': len(p['consultas_dev'])}
    if observados != cfg['esperados'] or p['huellas']['protocolo_sha256'] != cfg['protocolo_sha256']:
        raise ValueError('Insumos distintos de los declarados; no reconstruir protocolo.')
    meta = {'version_procedimiento': cfg['version_procedimiento'], 'huellas_entradas': p['huellas'],
            'configuracion_referencias_sha256': huella(cfg_bytes),
            'huellas_procedimiento': {s: huella(inventario.ruta_local(s).read_bytes()) for s in CODIGO}}
    for key, prefix in [('salida_resultados', 'resultados/'), ('salida_modelos', 'models/')]:
        inventario.ruta_local(cfg[key])
        if not cfg[key].startswith(prefix): raise ValueError('Salida fuera de su ámbito M3.')
    return cfg, p, meta


def evaluar_dev(modelo, paquete):
    c = paquete['contrato_dev']
    if set(c['cohortes']) != {'warm_dev'}:
        raise ValueError('No se admite exponer otras cohortes a este experimento.')
    pred = puntuar(modelo, paquete['consultas_dev'])
    rankings = ordenar_scores(c, pred['scores'], 'warm_dev', c['protocolo_sha256'])
    ev = evaluar_rankings(c, rankings, 'warm_dev', c['protocolo_sha256'])
    return {**pred, 'rankings': rankings, 'evaluacion': ev}


def seleccionar(intentos):
    completos = [r for r in intentos if r['familia'] == 'item_knn' and r['estado'] == 'completo']
    if not completos: raise ValueError('Sin configuraciones colaborativas completas.')
    return min(completos, key=lambda r: (-r['metricas']['1']['ndcg'], r['configuracion']['vecinos'], r['configuracion']['contraccion']))


def buscar(cfg, paquete, meta, registrar=None):
    """No escribe salvo callback de registro; no contiene entrenamiento neuronal."""
    opciones = [('popularidad', 'popularidad', {})] + [
        (f'knn_k{k}_l{l}', 'item_knn', {'vecinos': k, 'contraccion': l})
        for k in cfg['knn']['vecinos'] for l in cfg['knn']['contraccion']]
    intentos = []; modelos = {}; predicciones = {}
    for id_, familia, config in opciones:
        row = {'id': id_, 'familia': familia, 'configuracion': config or {'estadistica': 'usuarios_distintos_train'},
               'estado': 'error', 'error': None, 'tiempo_ajuste_s': None, 'tiempo_evaluacion_s': None}
        inicio = perf_counter()
        try:
            m = (ajustar_popularidad(paquete['train'], paquete['grupos'], meta) if familia == 'popularidad' else
                 ajustar_knn(paquete['train'], paquete['grupos'], config['vecinos'], config['contraccion'], meta))
            row['tiempo_ajuste_s'] = perf_counter() - inicio
            t = perf_counter(); pred = evaluar_dev(m, paquete)
            row.update(tiempo_evaluacion_s=perf_counter() - t, estado='completo',
                       metricas=pred['evaluacion']['metricas_por_K'], respaldo=pred['respaldo'])
            modelos[id_] = m; predicciones[id_] = pred
        except Exception as exc:
            row['error'] = f'{type(exc).__name__}: {exc}'
            row['tiempo_hasta_error_s'] = perf_counter() - inicio
        intentos.append(row)
        if registrar: registrar(row)
    return intentos, modelos, predicciones


def resumen_csv(intentos):
    rows = []
    for r in intentos:
        row = {k: r[k] for k in ['id', 'familia', 'estado', 'error', 'tiempo_ajuste_s', 'tiempo_evaluacion_s']}
        row.update(vecinos=r['configuracion'].get('vecinos', ''), contraccion=r['configuracion'].get('contraccion', ''))
        if r['estado'] == 'completo':
            row.update(usuarios_respaldo=r['respaldo']['usuarios_respaldo'], tasa_respaldo=r['respaldo']['tasa'])
            for k in ['1', '2']:
                for name, value in r['metricas'][k].items(): row[name + '_K' + k] = value
        rows.append(row)
    names = list(dict.fromkeys(key for row in rows for key in row))
    s = io.StringIO(newline=''); w = csv.DictWriter(s, fieldnames=names, lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return s.getvalue().encode('utf-8')


def graficar(intentos, elegido, destino):
    os.environ.setdefault('MPLCONFIGDIR', str(inventario.ruta_local('.runtime_eda/matplotlib')))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    labels = [r['id'].replace('knn_', '').replace('_l', ' λ') for r in intentos]
    colores = ['#16756A' if r['id'] == 'popularidad' else '#C77727' if r['id'] == elegido else '#4476A2' for r in intentos]
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 7), sharex=True)
    bars = axes[0].bar(range(len(intentos)), [r['metricas']['1']['ndcg'] for r in intentos], color=colores)
    axes[0].bar_label(bars, fmt='%.3f', fontsize=8)
    axes[0].set(ylabel='NDCG@1', ylim=(0, 1))
    axes[0].set_title('Verde: popularidad · naranja: kNN seleccionado · azul: otras configuraciones', fontsize=10)
    axes[1].bar(range(len(intentos)), [100*r['respaldo']['tasa'] for r in intentos], color=colores)
    axes[1].set(ylabel='Usuarios con respaldo (%)', ylim=(0, 100), xticks=list(range(len(intentos))), xticklabels=labels)
    axes[1].tick_params(axis='x', rotation=45)
    fig.suptitle('M3-REF-01 · Validación warm-dev: selección y dependencia del respaldo (86 usuarios)')
    fig.text(.02, .025, 'Fuente: elaboración propia; busqueda.json, protocolo M3 congelado. Solo validación; sin métricas de prueba.', fontsize=8)
    fig.tight_layout(rect=[0, .06, 1, .94]); fig.savefig(destino, dpi=140, facecolor='white'); plt.close(fig)
    return matplotlib.__version__


def ajustar(config=CONFIG):
    inicio = perf_counter(); cfg, p, meta = preparar(config)
    salida = inventario.ruta_local(cfg['salida_resultados']); mod = inventario.ruta_local(cfg['salida_modelos'])
    if salida.exists() or mod.exists():
        raise FileExistsError('Salidas de referencias ya existen; usar dev/demo, no sobrescribir ni repetir búsqueda silenciosamente.')
    salida.mkdir(parents=True); mod.mkdir(parents=True)
    (salida / 'config_efectiva.json').write_bytes(json_bytes({'configuracion': cfg, 'metadatos': meta, 'python': platform.python_version()}))
    def registrar(row):
        with (salida / 'intentos.jsonl').open('a', encoding='utf-8') as f:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n')
    intentos, modelos, pred = buscar(cfg, p, meta, registrar)
    (salida / 'busqueda.csv').write_bytes(resumen_csv(intentos))
    busqueda = {'cohorte': 'warm_dev', 'metadatos': meta, 'intentos': intentos, 'seleccion': None}
    (salida / 'busqueda.json').write_bytes(json_bytes(busqueda))
    if any(r['estado'] != 'completo' for r in intentos):
        raise RuntimeError('Hay intentos fallidos; conservados sin publicar selección parcial. Revisar errores.')
    mejor = seleccionar(intentos); elegido = mejor['id']; busqueda['seleccion'] = elegido
    archivos = {}
    for nombre, id_ in [('popularidad', 'popularidad'), ('item_knn', elegido)]:
        ruta = cfg['salida_modelos'] + '/' + nombre + '.json'
        guardar_modelo(ruta, modelos[id_])
        cargado = cargar_modelo(ruta, meta)
        rec = evaluar_dev(cargado, p)
        if rec != pred[id_]: raise RuntimeError('Carga no reproduce puntuaciones/rankings/métricas.')
        (salida / ('dev_' + nombre + '.json')).write_bytes(json_bytes(pred[id_]))
        archivos[nombre + '.json'] = huella(inventario.ruta_local(ruta).read_bytes())
    seleccion = {'id': elegido, 'configuracion': mejor['configuracion'], 'criterio': 'NDCG@1 warm-dev',
                 'desempate': cfg['desempate_seleccion'], 'base_ajuste': 'train.csv sin reincorporar dev', 'metadatos': meta}
    (mod / 'seleccion.json').write_bytes(json_bytes(seleccion)); archivos['seleccion.json'] = huella((mod / 'seleccion.json').read_bytes())
    (mod / 'manifiesto.json').write_bytes(json_bytes({'metadatos': meta, 'sha256_archivos': archivos}))
    fig = inventario.ruta_local('figuras/figM3-REF-01_warm_dev.png')
    if fig.exists(): raise FileExistsError('Figura de referencias anterior: no sobrescribir.')
    fig.parent.mkdir(parents=True, exist_ok=True)
    t = perf_counter(); version = graficar(intentos, elegido, fig)
    busqueda.update(tiempo_figura_s=perf_counter()-t, matplotlib=version, tiempo_total_s=perf_counter()-inicio,
                    tiempos_ajuste_evaluacion_suma_s=sum(r['tiempo_ajuste_s']+r['tiempo_evaluacion_s'] for r in intentos),
                    carga_identica_comprobada=True, cohortes_evaluadas=['warm_dev'])
    (salida / 'busqueda.json').write_bytes(json_bytes(busqueda))
    return {'seleccion': seleccion, 'modelos': {nombre: pred[id_]['evaluacion']['metricas_por_K']
             for nombre, id_ in [('popularidad', 'popularidad'), ('item_knn', elegido)]},
            'tiempo_total_s': busqueda['tiempo_total_s'], 'cohortes_evaluadas': ['warm_dev']}


def cargar_seleccion(config=CONFIG):
    cfg, p, meta = preparar(config)
    base = inventario.ruta_local(cfg['salida_modelos'])
    manifest = json.loads((base / 'manifiesto.json').read_bytes())
    if manifest['metadatos'] != meta: raise ValueError('Procedimiento/insumos distintos del modelo guardado.')
    for name, digest in manifest['sha256_archivos'].items():
        if name not in {'popularidad.json', 'item_knn.json', 'seleccion.json'}:
            raise ValueError('Archivo inesperado en manifiesto de modelos.')
        if huella((base / name).read_bytes()) != digest: raise ValueError('Modelo/selección alterado: ' + name)
    modelos = {n: cargar_modelo(cfg['salida_modelos'] + '/' + n + '.json', meta) for n in ['popularidad', 'item_knn']}
    return cfg, p, modelos


def repetir_dev(config=CONFIG):
    cfg, p, modelos = cargar_seleccion(config)
    resultado = {}
    for name, model in modelos.items():
        t = perf_counter(); pred = evaluar_dev(model, p)
        anterior = json.loads(inventario.ruta_local(cfg['salida_resultados'] + '/dev_' + name + '.json').read_bytes())
        if pred != anterior: raise ValueError('La evaluación cargada difiere de la registrada: ' + name)
        resultado[name] = {'metricas': pred['evaluacion']['metricas_por_K'], 'respaldo': pred['respaldo'],
                           'coincide_con_ajuste': True, 'tiempo_evaluacion_s': perf_counter() - t}
    return {'cohorte': 'warm_dev', 'reajuste': False, 'modelos': resultado}


def demostrar(config=CONFIG):
    t = perf_counter(); cfg, p, modelos = cargar_seleccion(config)
    nombres = {r['GrupoDescriptivoID']: r['Name'] for r in p['catalogo']}
    salida = {}
    for name, model in modelos.items():
        pred = puntuar(model, p['consultas_dev'])
        c = p['contrato_dev']; rankings = ordenar_scores(c, pred['scores'], 'warm_dev', c['protocolo_sha256'])
        salida[name] = [{'UserID': u, 'contexto': [nombres[g] for g in p['consultas_dev'][u]['contexto']],
                         'top2': [{'grupo': g, 'destino': nombres[g], 'score': pred['scores'][u][g]} for g in rankings[u][:2]],
                         'motivo': pred['motivos_por_usuario'][u]} for u in sorted(p['consultas_dev'])[:3]]
    return {'modo': 'demo real de modelos guardados, primeros tres IDs warm-dev; sin métricas ni reajuste',
            'modelos': salida, 'tiempo_total_s': perf_counter() - t}
