"""Particiones por par, cohortes y candidatos; sin transformaciones aprendidas."""
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
import csv
import hashlib
import io
import json
import math

from .datos import MODULO, cargar_originales, inventario, json_bytes

COHORTES_EVAL = ('warm_dev', 'warm_test', 'cold_dev', 'cold_test')


def huella(data):
    return hashlib.sha256(data).hexdigest()


def cantidad(n, fraccion):
    return int((Decimal(n) * Decimal(str(fraccion))).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def repartir(estratos, total):
    """Cuotas enteras proporcionales por restos mayores; sin sorteos repetidos."""
    capacidad = {k: len(v) for k, v in estratos.items()}
    n = sum(capacidad.values())
    if not 0 <= total <= n:
        raise ValueError('Tamaño de cohorte fuera de capacidad.')
    if not n:
        return {k: 0 for k in capacidad}
    # Aritmética entera: evita diferencias de redondeo entre plataformas.
    cuotas = {k: total * size // n for k, size in capacidad.items()}
    orden = sorted(capacidad, key=lambda k: (-(total * capacidad[k] % n), k))
    for k in orden[:total - sum(cuotas.values())]:
        cuotas[k] += 1
    return cuotas


def orden_estable(valores, semilla, namespace):
    def clave(v):
        b = json.dumps([semilla, namespace, v], ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        return huella(b), str(v)
    return sorted(valores, key=clave)


def seleccionar(estratos, total, semilla, namespace):
    cuotas = repartir(estratos, total)
    seleccion = set()
    for estrato in sorted(estratos):
        seleccion.update(orden_estable(estratos[estrato], semilla, namespace + ':' + str(estrato))[:cuotas[estrato]])
    return seleccion


def validar_config(cfg):
    if (cfg['unidad'], cfg['fuente'], cfg['senal']) != ('grupo_descriptivo_exacto', 'historial', 'presencia'):
        raise ValueError('Este generador implementa solo el protocolo principal adoptado.')
    if cfg.get('sensibilidad', {}).get('habilitada'):
        raise ValueError('Sensibilidad registrada, pero no implementada como segundo experimento.')
    if type(cfg['semilla']) is not int:
        raise ValueError('Semilla entera requerida.')
    for k in ['cold_fraccion_activos', 'cold_dev_fraccion_cold', 'warm_dev_fraccion_elegibles']:
        x = cfg[k]
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not 0 < x < 1:
            raise ValueError('Proporción inválida: ' + k)
    if cfg['K'] != [1, 2] or cfg['warm_min_destinos'] != 2 or cfg['warm_min_candidatos'] != 3:
        raise ValueError('El protocolo v1 exige K1/2, al menos dos destinos y tres candidatos.')
    salida = inventario.ruta_local(cfg['salida'])
    if not salida.is_relative_to(MODULO / 'data' / 'processed'):
        raise ValueError('La salida debe estar dentro de data/processed de M3.')


def construir(tablas, mapa, catalogo, cfg):
    validar_config(cfg)
    usuarios = sorted({u['UserID'] for u in tablas['usuarios']})
    pares = defaultdict(list)
    por_usuario = {u: set() for u in usuarios}
    for row in tablas['historial']:
        u, g = row['UserID'], mapa[row['DestinationID']]
        if u not in por_usuario or g not in catalogo:
            raise ValueError('Clave huérfana en historial.')
        pares[u, g].append(row); por_usuario[u].add(g)
    I = len(catalogo); semilla = cfg['semilla']
    estratos = defaultdict(list)
    for u in usuarios:
        if por_usuario[u]:
            estratos[len(por_usuario[u])].append(u)
    activos = set().union(*(set(v) for v in estratos.values()))
    cold = seleccionar(estratos, cantidad(len(activos), cfg['cold_fraccion_activos']), semilla, 'cold_total')
    cold_estratos = {k: [u for u in v if u in cold] for k, v in estratos.items()}
    cold_dev = seleccionar(cold_estratos, cantidad(len(cold), cfg['cold_dev_fraccion_cold']), semilla, 'cold_dev')
    cold_test = cold - cold_dev
    elegibles_antes = {u for u in activos if len(por_usuario[u]) >= cfg['warm_min_destinos']
                       and I - len(por_usuario[u]) + 1 >= cfg['warm_min_candidatos']}
    warm = elegibles_antes - cold
    warm_estratos = {k: [u for u in v if u in warm] for k, v in estratos.items()}
    warm_dev = seleccionar(warm_estratos, cantidad(len(warm), cfg['warm_dev_fraccion_elegibles']), semilla, 'warm_dev')
    warm_test = warm - warm_dev
    conjuntos = {'cold_dev': cold_dev, 'cold_test': cold_test, 'warm_dev': warm_dev, 'warm_test': warm_test}
    if any(not s for s in conjuntos.values()):
        raise ValueError('Cohorte evaluable vacía; revisar disponibilidad, sin buscar semillas por desempeño.')
    rol = {u: next((c for c, s in conjuntos.items() if u in s), 'train_solo' if por_usuario[u] else 'sin_historial') for u in usuarios}
    objetivos = {u: orden_estable(por_usuario[u], semilla, 'objetivo:' + u)[0] for u in warm}
    asignacion = {}
    for u, g in pares:
        c = rol[u]
        asignacion[u, g] = c if c.startswith('cold_') or (u in warm and objetivos[u] == g) else 'train'
    registros_pares = [{'UserID': u, 'GrupoDescriptivoID': g, 'particion': asignacion[u, g],
                       'registros_originales': len(rows)} for (u, g), rows in sorted(pares.items())]
    trazas = [{'HistoryID': row['HistoryID'], 'UserID': u, 'DestinationID': row['DestinationID'],
               'GrupoDescriptivoID': g, 'particion': asignacion[u, g],
               'VisitDate': row['VisitDate'], 'ExperienceRating': row['ExperienceRating']}
              for (u, g), rows in sorted(pares.items()) for row in sorted(rows, key=lambda r: r['HistoryID'])]
    train = [{'UserID': p['UserID'], 'GrupoDescriptivoID': p['GrupoDescriptivoID'], 'positivo': 1}
             for p in registros_pares if p['particion'] == 'train']
    contexto_train = defaultdict(set)
    for p in train:
        contexto_train[p['UserID']].add(p['GrupoDescriptivoID'])
    cohorts = {}
    for c in COHORTES_EVAL:
        cohort_users = sorted(conjuntos[c])
        targets = {u: sorted(g for g in por_usuario[u] if asignacion[u, g] == c) for u in cohort_users}
        contexto = {u: sorted(contexto_train.get(u, set())) for u in cohort_users}
        candidatos = {u: sorted(set(catalogo) - set(contexto[u])) for u in cohort_users}
        cohorts[c] = {'usuarios': cohort_users, 'relevantes': targets, 'contexto': contexto, 'candidatos': candidatos}
    user_rows = []
    for u in usuarios:
        n = len(por_usuario[u]); c = rol[u]
        motivo = ('sin_historial_en_fuente' if n == 0 else
                  'cold_retenido_completo' if u in cold else
                  'menos_de_dos_grupos' if n < 2 else
                  'menos_de_tres_candidatos_al_reservar_uno' if I - n + 1 < 3 else '')
        user_rows.append({'UserID': u, 'cohorte': c, 'grupos_observados_estructura': n,
                          'grupos_contexto_train': len(contexto_train.get(u, set())), 'motivo_no_warm': motivo})
    soporte = {g: sum(p['GrupoDescriptivoID'] == g for p in train) for g in catalogo}
    resumen = {
        'usuarios_catalogo': len(usuarios), 'usuarios_activos_historial': len(activos),
        'pares_historial': len(pares), 'registros_historial': len(trazas),
        'warm_elegibles_antes_de_cold': len(elegibles_antes),
        'warm_retirados_por_cold': len(elegibles_antes & cold), 'warm_despues_de_cold': len(warm),
        'cohortes': {}, 'soporte_grupos_train': soporte,
        'histogramas_grupos_observados_por_cohorte': {},
        'exclusiones_no_warm': dict(sorted(Counter(x['motivo_no_warm'] for x in user_rows if x['motivo_no_warm']).items())),
        'usuarios_train_unicos': len(contexto_train),
        'segmentos_train_por_contexto': dict(Counter('poco_1' if len(v) == 1 else 'mas_2_o_mas' for v in contexto_train.values())),
    }
    for c in ['train_solo', *COHORTES_EVAL, 'sin_historial']:
        us = {u for u in usuarios if rol[u] == c}
        resumen['histogramas_grupos_observados_por_cohorte'][c] = dict(sorted(Counter(len(por_usuario[u]) for u in us).items()))
        summary = {'usuarios': len(us)}
        if c in COHORTES_EVAL:
            e = cohorts[c]
            summary.update(pares_objetivo=sum(map(len, e['relevantes'].values())),
                           candidatos=sum(map(len, e['candidatos'].values())),
                           histograma_candidatos=dict(sorted(Counter(map(len, e['candidatos'].values())).items())),
                           pares_contexto_train=sum(map(len, e['contexto'].values())),
                           registros_objetivo=sum(x['particion'] == c for x in trazas))
        resumen['cohortes'][c] = summary
    resumen['train'] = {'usuarios': len(contexto_train), 'pares': len(train), 'registros': sum(x['particion'] == 'train' for x in trazas)}
    plan = {'catalogo': list(catalogo.values()),
            'mapa_destinos': [{'DestinationID': d, 'GrupoDescriptivoID': g} for d, g in sorted(mapa.items())],
            'usuarios': user_rows, 'pares': registros_pares,
            'trazas': trazas, 'train': train,
            'evaluacion': {'catalogo': sorted(catalogo), 'K': cfg['K'], 'cohortes': cohorts}, 'resumen': resumen}
    plan['controles'] = verificar_plan(plan, tablas, mapa, cfg)
    return plan


def verificar_plan(plan, tablas, mapa, cfg):
    def exigir(condicion, mensaje):
        if not condicion:
            raise ValueError(mensaje)
    catalogo = {x['GrupoDescriptivoID'] for x in plan['catalogo']}
    exigir(len(catalogo) == len(plan['catalogo']) and catalogo == set(mapa.values()), 'Catálogo no coincide con mapa determinista.')
    mapa_guardado = {x['DestinationID']: x['GrupoDescriptivoID'] for x in plan['mapa_destinos']}
    exigir(len(mapa_guardado) == len(plan['mapa_destinos']) and mapa_guardado == mapa,
           'Mapa persistido incompleto, repetido o distinto de los originales.')
    roles = {u['UserID']: u['cohorte'] for u in plan['usuarios']}
    exigir(len(roles) == len(plan['usuarios']), 'Usuarios repetidos en asignaciones.')
    originales = defaultdict(list)
    for row in tablas['historial']:
        originales[row['UserID'], mapa[row['DestinationID']]].append(row)
    asignaciones = {(p['UserID'], p['GrupoDescriptivoID']): p['particion'] for p in plan['pares']}
    exigir(len(asignaciones) == len(plan['pares']) and set(asignaciones) == set(originales), 'Pares no reconciliados o repetidos.')
    train = {(p['UserID'], p['GrupoDescriptivoID']) for p in plan['train']}
    exigir(len(train) == len(plan['train']), 'Train tiene pares duplicados.')
    exigir(train == {p for p, c in asignaciones.items() if c == 'train'}, 'Train no coincide con asignaciones.')
    exigir(all(p['positivo'] == 1 for p in plan['train']), 'Señal de entrenamiento distinta de presencia.')
    exigir(set(roles) == {u['UserID'] for u in tablas['usuarios']}, 'Catálogo de usuarios no reconciliado.')
    traces = {t['HistoryID']: t for t in plan['trazas']}
    exigir(len(traces) == len(plan['trazas']) == len(tablas['historial']), 'Trazas incompletas o repetidas.')
    for row in tablas['historial']:
        t = traces[row['HistoryID']]; pair = row['UserID'], mapa[row['DestinationID']]
        exigir(all(t[c] == row[c] for c in ['UserID', 'DestinationID', 'VisitDate', 'ExperienceRating']), 'Valor original cambiado en traza.')
        exigir(t['GrupoDescriptivoID'] == pair[1] and t['particion'] == asignaciones[pair], 'Variantes de un par no están juntas.')
    seen_users = set(); all_targets = set()
    for c in COHORTES_EVAL:
        e = plan['evaluacion']['cohortes'][c]; users = set(e['usuarios'])
        exigir(len(users) == len(e['usuarios']) and not users & seen_users, 'Cohortes dev/test no disjuntas.')
        seen_users |= users
        exigir(users == {u for u, role in roles.items() if role == c}, 'Roles y cohorte no coinciden.')
        exigir(all(set(e[k]) == users for k in ['relevantes', 'contexto', 'candidatos']), 'Usuarios incompletos en contrato de evaluación.')
        for u in users:
            target = set(e['relevantes'][u]); context = set(e['contexto'][u]); cand = set(e['candidatos'][u])
            exigir(target == {g for (user, g), part in asignaciones.items() if user == u and part == c}, 'Objetivos no reconciliados.')
            exigir(context == {g for user, g in train if user == u}, 'Contexto no coincide con train.')
            exigir(target and not target & context and target <= cand, 'Objetivo ausente de candidatos o visto.')
            exigir(len(cand) == len(e['candidatos'][u]) and cand == catalogo - context, 'Candidatos distintos del catálogo permitido.')
            exigir(len(cand) >= max(cfg['K']), 'Candidatos insuficientes.')
            if c.startswith('cold_'):
                exigir(not context and not any(user == u for user, g in train), 'Usuario cold presente en ajuste.')
            else:
                exigir(len(target) == 1 and context and len(cand) >= 3, 'Warm incumple protocolo.')
            pairs = {(u, g) for g in target}
            exigir(not all_targets & pairs and not train & pairs, 'Objetivos cruzados con ajuste u otra cohorte.')
            all_targets |= pairs
    exigir(train | all_targets == set(originales), 'Hay pares sin asignar.')
    exigir(all(any(p['GrupoDescriptivoID'] == g for p in plan['train']) for g in catalogo), 'Grupo sin soporte en train: no se filtra ni se cambia semilla.')
    return {k: True for k in ['cold_ausente_de_train', 'objetivos_contexto_disjuntos', 'cohortes_disjuntas',
                              'pares_y_variantes_integros', 'objetivos_en_candidatos', 'candidatos_canonicos_compartidos',
                              'originales_reconciliados', 'todos_grupos_con_soporte', 'solo_historial_en_senal']}


def csv_bytes(rows):
    s = io.StringIO(newline='')
    w = csv.DictWriter(s, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return s.getvalue().encode('utf-8')


def generar(config_rel='configs/particiones.json', preview=False, actualizar=False):
    config_bytes = inventario.ruta_local(config_rel).read_bytes(); cfg = json.loads(config_bytes)
    tablas, mapa, catalogo, audit, icfg = cargar_originales(cfg['config_inventario'])
    plan = construir(tablas, mapa, catalogo, cfg)
    if preview:
        return plan['resumen']
    inputs = {'zip_original': audit['sha256_zip'], 'config_inventario': huella(inventario.ruta_local(cfg['config_inventario']).read_bytes())}
    implementation = {p: huella(inventario.ruta_local(p).read_bytes()) for p in [
        'src/m3/datos.py', 'src/m3/particiones.py', 'tools/inventario.py', 'tools/auditar_viabilidad.py']}
    effective = {'configuracion': cfg, 'ruta_configuracion_fuente': config_rel, 'sha256_configuracion': huella(config_bytes), 'huellas_entradas': inputs,
                 'huellas_implementacion_preparacion': implementation}
    protocol_id = huella(json_bytes(effective))
    plan['evaluacion']['protocolo_sha256'] = protocol_id
    payloads = {'catalogo.csv': csv_bytes(plan['catalogo']), 'mapa_destinos.csv': csv_bytes(plan['mapa_destinos']),
                'usuarios.csv': csv_bytes(plan['usuarios']),
                'pares.csv': csv_bytes(plan['pares']), 'trazas_historial.csv': csv_bytes(plan['trazas']),
                'train.csv': csv_bytes(plan['train']), 'evaluacion.json': json_bytes(plan['evaluacion']),
                'config_efectiva.json': json_bytes(effective), 'resumen.json': json_bytes(plan['resumen'])}
    manifest = {'protocolo_sha256': protocol_id, 'controles': plan['controles'],
                'artefactos_sha256': {n: huella(b) for n, b in sorted(payloads.items())},
                'advertencia': 'Sin modelos. Solo train.csv para ajuste; evaluacion.json contiene etiquetas reservadas.'}
    payloads['manifiesto.json'] = json_bytes(manifest)
    salida = inventario.ruta_local(cfg['salida'])
    if salida.exists() and any(salida.iterdir()) and not actualizar:
        for n, b in payloads.items():
            p = inventario.ruta_local(cfg['salida'] + '/' + n)
            if not p.exists() or p.read_bytes() != b:
                raise ValueError('Salida congelada distinta. Usar otra ruta/version o --actualizar de forma explícita.')
    salida.mkdir(parents=True, exist_ok=True)
    for n, b in payloads.items():
        inventario.ruta_local(cfg['salida'] + '/' + n).write_bytes(b)
    verificar_artefactos(cfg['salida'])
    return {'protocolo_sha256': protocol_id, **plan['resumen']}


def verificar_artefactos(salida_rel='data/processed/protocolo_v1'):
    salida = inventario.ruta_local(salida_rel)
    manifest = json.loads(inventario.ruta_local(salida_rel + '/manifiesto.json').read_bytes())
    for name, digest in manifest['artefactos_sha256'].items():
        if '/' in name or '\\' in name or name in {'.', '..'}:
            raise ValueError('Nombre inseguro en manifiesto.')
        if huella(inventario.ruta_local(salida_rel + '/' + name).read_bytes()) != digest:
            raise ValueError('Artefacto alterado: ' + name)
    effective = json.loads((salida / 'config_efectiva.json').read_bytes())
    if huella(json_bytes(effective)) != manifest['protocolo_sha256']:
        raise ValueError('Identidad del protocolo no coincide.')
    cfg = effective['configuracion']
    if huella(inventario.ruta_local(effective['ruta_configuracion_fuente']).read_bytes()) != effective['sha256_configuracion']:
        raise ValueError('Configuración fuente distinta de la congelada.')
    if huella(inventario.ruta_local(cfg['config_inventario']).read_bytes()) != effective['huellas_entradas']['config_inventario']:
        raise ValueError('Configuración de entrada distinta de la congelada.')
    for p, digest in effective['huellas_implementacion_preparacion'].items():
        if huella(inventario.ruta_local(p).read_bytes()) != digest:
            raise ValueError('Código de preparación cambió después de congelar: ' + p)
    tablas, mapa, catalogo, audit, icfg = cargar_originales(cfg['config_inventario'])
    if audit['sha256_zip'] != effective['huellas_entradas']['zip_original']:
        raise ValueError('Original diferente del congelado.')
    def read(name):
        return list(csv.DictReader(io.StringIO(inventario.ruta_local(salida_rel + '/' + name).read_text(encoding='utf-8'))))
    plan = {'catalogo': read('catalogo.csv'), 'mapa_destinos': read('mapa_destinos.csv'),
            'usuarios': read('usuarios.csv'), 'pares': read('pares.csv'),
            'trazas': read('trazas_historial.csv'), 'train': read('train.csv'),
            'evaluacion': json.loads((salida / 'evaluacion.json').read_bytes())}
    for p in plan['train']:
        p['positivo'] = int(p['positivo'])
    if plan['evaluacion']['protocolo_sha256'] != manifest['protocolo_sha256']:
        raise ValueError('Contrato evaluador distinto del protocolo.')
    return verificar_plan(plan, tablas, mapa, cfg)
