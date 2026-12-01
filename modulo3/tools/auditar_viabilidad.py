"""Escenarios estructurales M3, sin splits ni modelos. Solo biblioteca estándar.

Desde raíz: python -B modulo3/tools/auditar_viabilidad.py
Lee originales, conserva trazabilidad y escribe solo resultados exploratorios.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict

import inventario as inv

ATRIBUTOS = ['Name', 'State', 'Type', 'BestTimeToVisit']
FUENTES = ['resenas', 'historial', 'combinada']
UNIDADES = ['id_original', 'grupo_descriptivo']


def clave_grupo(valores: list[str]) -> str:
    contenido = json.dumps(valores, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return 'gd_' + hashlib.sha256(contenido).hexdigest()


def eventos_originales(tablas: dict) -> list[dict]:
    eventos = []
    for fuente, id_col, rating_col in [('resenas', 'ReviewID', 'Rating'), ('historial', 'HistoryID', 'ExperienceRating')]:
        for fila in tablas[fuente]:
            # Mantener columnas de calificación separadas; no construir una media común.
            valor = int(fila[rating_col])
            if not 1 <= valor <= 5:
                raise ValueError('Calificación fuera del rango observado en la versión auditada.')
            eventos.append({'fuente': fuente, 'id_registro': fila[id_col], 'UserID': fila['UserID'],
                            'DestinationID': fila['DestinationID'], 'Rating': fila.get('Rating', ''),
                            'ExperienceRating': fila.get('ExperienceRating', ''), 'VisitDate': fila.get('VisitDate', '')})
    return eventos


def valor(e: dict) -> int:
    return int(e['Rating'] if e['fuente'] == 'resenas' else e['ExperienceRating'])


def es_relevante(registros: list[dict], regla: str, umbral: int | None) -> bool:
    if regla == 'presencia':
        return bool(registros)
    comparaciones = [valor(e) >= umbral for e in registros]
    if regla == 'alguna':
        return any(comparaciones)
    if regla == 'todas':
        return bool(comparaciones) and all(comparaciones)
    raise ValueError('Regla desconocida.')


def histograma(valores) -> dict:
    return {str(k): n for k, n in sorted(Counter(valores).items())}


def analizar(tablas: dict, config: dict) -> tuple[dict, list[dict], list[dict], list[dict]]:
    usuarios = sorted({f['UserID'] for f in tablas['usuarios']})
    destinos = {f['DestinationID']: f for f in tablas['destinos']}
    mapa, grupos = {}, {}
    mapa_filas = []
    for did, fila in sorted(destinos.items()):
        attrs = [fila[c] for c in ATRIBUTOS]; gid = clave_grupo(attrs)
        if gid in grupos and grupos[gid]['atributos'] != attrs:
            raise ValueError('Colisión de clave de grupo.')
        grupos.setdefault(gid, {'atributos': attrs, 'ids': [], 'popularidad': []})
        grupos[gid]['ids'].append(did); grupos[gid]['popularidad'].append(fila['Popularity'])
        mapa[did] = gid
        mapa_filas.append({'DestinationID': did, 'GrupoDescriptivoID': gid,
                           **{c: fila[c] for c in ATRIBUTOS}, 'PopularityOriginal': fila['Popularity']})
    eventos = eventos_originales(tablas)
    for e in eventos:
        if e['UserID'] not in usuarios or e['DestinationID'] not in mapa:
            raise ValueError('Clave sin correspondencia en los originales; revisar antes de analizar.')
        e['GrupoDescriptivoID'] = mapa[e['DestinationID']]
    reglas = [('presencia', None)] + [(r, t) for t in config['umbrales_exploratorios'] for r in ['alguna', 'todas']]
    bases, escenarios, perfiles = [], [], []
    conjuntos_fuente = {}
    for unidad in UNIDADES:
        item_col = 'DestinationID' if unidad == 'id_original' else 'GrupoDescriptivoID'
        catalogo = set(destinos) if unidad == 'id_original' else set(grupos)
        I = len(catalogo)
        for fuente in FUENTES:
            ev = [e for e in eventos if fuente == 'combinada' or e['fuente'] == fuente]
            pares = defaultdict(list); por_usuario = defaultdict(set)
            for e in ev:
                p = (e['UserID'], e[item_col]); pares[p].append(e); por_usuario[p[0]].add(p[1])
            conjuntos_fuente[(unidad, fuente)] = set(pares)
            n = {u: len(por_usuario[u]) for u in usuarios}
            frecuencia_por_campo = Counter()
            for registros in pares.values():
                for origen, campo in [('resenas', 'Rating'), ('historial', 'ExperienceRating')]:
                    if len({e[campo] for e in registros if e['fuente'] == origen}) > 1:
                        frecuencia_por_campo[campo] += 1
            base = {
                'unidad': unidad, 'fuente': fuente, 'filas': len(ev), 'usuarios_catalogo': len(usuarios),
                'catalogo_total': I, 'catalogo_observado': len({p[1] for p in pares}),
                'catalogo_sin_interacciones': I - len({p[1] for p in pares}),
                'pares_unicos': len(pares), 'pares_con_multiples_registros': sum(len(v) > 1 for v in pares.values()),
                'registros_excedentes_por_par': len(ev) - len(pares),
                'pares_con_distintos_valores_misma_columna': dict(frecuencia_por_campo),
                'usuarios_0': sum(x == 0 for x in n.values()), 'usuarios_1': sum(x == 1 for x in n.values()),
                'usuarios_2': sum(x == 2 for x in n.values()), 'usuarios_ge3': sum(x >= 3 for x in n.values()),
                'histograma_destinos_distintos_por_usuario': histograma(n.values()),
                'candidatos_excluyendo_todo_historial_histograma': histograma(I - x for x in n.values()),
                'activos_sin_candidatos_excluyendo_todo_historial': sum(x == I for x in n.values() if x > 0),
                'numerador_densidad': len(pares), 'denominador_densidad': len(usuarios) * I,
                'densidad': len(pares) / (len(usuarios) * I),
                'diferencias_umbrales_dentro_misma_columna': {},
                'desacuerdo_de_proxy_entre_fuentes_no_equivalencia_semantica': {},
            }
            for t in config['umbrales_exploratorios']:
                por_campo = {}
                for origen, campo in [('resenas', 'Rating'), ('historial', 'ExperienceRating')]:
                    por_campo[campo] = sum(
                        any(valor(e) >= t for e in rs if e['fuente'] == origen)
                        and any(valor(e) < t for e in rs if e['fuente'] == origen) for rs in pares.values())
                base['diferencias_umbrales_dentro_misma_columna'][str(t)] = por_campo
                base['desacuerdo_de_proxy_entre_fuentes_no_equivalencia_semantica'][str(t)] = sum(
                    {e['fuente'] for e in rs} == {'resenas', 'historial'}
                    and any(valor(e) >= t for e in rs if e['fuente'] == 'resenas') != any(valor(e) >= t for e in rs if e['fuente'] == 'historial')
                    for rs in pares.values())
            bases.append(base)
            conteos_por_regla = {}
            for regla, t in reglas:
                etiqueta = 'presencia' if t is None else f'{regla}_ge_{t}'
                positivos = {p for p, rs in pares.items() if es_relevante(rs, regla, t)}
                r = Counter(u for u, item in positivos)
                conteos_por_regla[etiqueta] = r
                warm = [u for u in usuarios if n[u] >= 2 and r[u] > 0]
                cand_warm = {u: I - n[u] + 1 for u in warm}
                escenario = {
                    'unidad': unidad, 'fuente': fuente, 'relevancia': etiqueta,
                    'interpretacion': 'Proxy numérico por cada fuente, sin equiparar escalas ni promediar.' if fuente == 'combinada' and t else 'Escenario operativo, no significado documentado.',
                    'pares_relevantes': len(positivos),
                    'usuarios_sin_relevantes_total': sum(r[u] == 0 for u in usuarios),
                    'usuarios_activos_sin_relevantes': sum(n[u] > 0 and r[u] == 0 for u in usuarios),
                    'usuarios_activos_retenibles_completos_con_relevantes': sum(r[u] > 0 for u in usuarios),
                    'usuarios_nuevos_todo_catalogo_relevante': sum(r[u] == I for u in usuarios),
                    'warm_un_objetivo_relevante_n_ge2': len(warm),
                    'warm_con_al_menos_dos_candidatos': sum(c >= 2 for c in cand_warm.values()),
                    'warm_con_al_menos_tres_candidatos': sum(c >= 3 for c in cand_warm.values()),
                    'warm_con_contexto_relevante_y_tres_candidatos': sum(cand_warm[u] >= 3 and r[u] >= 2 for u in warm),
                    'candidatos_si_se_reserva_un_destino_completo_histograma': histograma(cand_warm.values()),
                    'potenciales_si_cada_usuario_necesitara_contexto_y_dos_objetivos_relevantes': sum(n[u] >= 3 and r[u] >= 2 for u in usuarios),
                    'K': {},
                }
                for k in config['K_por_unidad'][unidad]:
                    escenario['K'][str(k)] = {
                        'warm_pueden_emitir_K': sum(c >= k for c in cand_warm.values()),
                        'warm_sin_candidatos_suficientes': sum(c < k for c in cand_warm.values()),
                        'warm_lista_agota_candidatos_recall_trivial': sum(c == k for c in cand_warm.values()),
                        'warm_K_menor_que_candidatos': sum(c > k for c in cand_warm.values()),
                        'cold_K_menor_que_catalogo': k < I,
                    }
                escenarios.append(escenario)
            for u in usuarios:
                perfiles.append({'unidad': unidad, 'fuente': fuente, 'UserID': u,
                                 'destinos_distintos': n[u], 'candidatos_excluyendo_todo_historial': I - n[u],
                                 **{f'relevantes_{etiqueta}': r[u] for etiqueta, r in conteos_por_regla.items()}})
    solapamientos = {unidad: len(conjuntos_fuente[(unidad, 'resenas')] & conjuntos_fuente[(unidad, 'historial')]) for unidad in UNIDADES}
    propuesta = config['propuesta_principal_no_aprobada']
    principal = next(e for e in escenarios if all(e[c] == propuesta[c] for c in ['unidad', 'fuente', 'relevancia']))
    catalogo_principal = next(b['catalogo_total'] for b in bases if b['unidad'] == propuesta['unidad'] and b['fuente'] == propuesta['fuente'])
    perfiles_principales = [p for p in perfiles if p['unidad'] == propuesta['unidad'] and p['fuente'] == propuesta['fuente']]
    elegibles = [p for p in perfiles_principales if p['destinos_distintos'] >= 2
                 and catalogo_principal - p['destinos_distintos'] + 1 >= propuesta['minimo_candidatos_para_comparacion_comun']
                 and p['relevantes_' + propuesta['relevancia']] > 0]
    comparacion_inventario = {
        'usuarios': len(usuarios), 'destinos_por_id': len(destinos),
        'pares_union_por_id': next(b['pares_unicos'] for b in bases if b['unidad'] == 'id_original' and b['fuente'] == 'combinada'),
    }
    resultado = {
        'estado': 'auditoria_estructural_sin_modelos_ni_splits', 'base_original_recalculada': comparacion_inventario,
        'grupos': [{'GrupoDescriptivoID': gid, **dict(zip(ATRIBUTOS, g['atributos'])),
                    'numero_ids_originales': len(g['ids']), 'popularidades_distintas': len(set(g['popularidad'])),
                    'popularidad_min_observada': min(map(float, g['popularidad'])),
                    'popularidad_max_observada': max(map(float, g['popularidad']))} for gid, g in sorted(grupos.items())],
        'solapamiento_pares_resenas_historial': solapamientos,
        'escenarios_base': bases, 'escenarios_relevancia': escenarios,
        'propuesta_principal': {**propuesta, 'usuarios_potenciales': len(elegibles),
                               'histograma_destinos_de_elegibles': histograma(p['destinos_distintos'] for p in elegibles),
                               'nota': 'Disponibilidad antes de separar usuarios nuevos y cohortes warm. No son tamaños finales de validación/prueba ni asignaciones.'},
        'reglas': {
            'todas_ge_t': 'Par relevante solo si todos sus registros de la fuente tienen valor >=t; diferencias que cruzan t quedan ambiguas, no negativas.',
            'alguna_ge_t': 'Al menos un registro >=t; puede incluir pares con valores a ambos lados de t.',
            'combinada': 'Registros originales con fuente/columna conservadas. Presencia = existencia en cualquiera; umbrales combinados son diagnósticos hipotéticos por campo, no escalas equivalentes.',
            'candidatos_produccion': 'I-n, excluyendo todos los destinos observados de la fuente.',
            'sonda_warm': 'Reservar conceptualmente UN par completo relevante: contexto n-1 y candidatos I-n+1. No elige cuál, ni usuario, ni partición.',
            'sonda_cold': 'Reservar conceptualmente TODAS las interacciones del usuario; catálogo completo I sin vistos.',
            'densidad': 'Pares únicos de la fuente o unión / (IDs únicos del catálogo de usuarios × catálogo de la unidad actual), incluidos inactivos.',
        },
    }
    return resultado, mapa_filas, eventos, perfiles


def informe(r: dict) -> str:
    lines = ['# Auditoría estructural de viabilidad M3', '',
             'Generado desde originales por `python -B modulo3/tools/auditar_viabilidad.py`. No hay entrenamiento, listas predichas ni splits.', '',
             '## Seis escenarios de unidad y fuente', '',
             '| Unidad | Fuente | Catálogo total/observado/sin interacción | Filas | Pares únicos | Pares repetidos | Usuarios 0/1/2/≥3 | Densidad |',
             '|---|---|---|---:|---:|---:|---|---|']
    for b in r['escenarios_base']:
        lines.append(f'| {b["unidad"]} | {b["fuente"]} | {b["catalogo_total"]}/{b["catalogo_observado"]}/{b["catalogo_sin_interacciones"]} | {b["filas"]} | {b["pares_unicos"]} | {b["pares_con_multiples_registros"]} | {b["usuarios_0"]}/{b["usuarios_1"]}/{b["usuarios_2"]}/{b["usuarios_ge3"]} | {b["numerador_densidad"]}/{b["denominador_densidad"]} = {100*b["densidad"]:.6f} % |')
    lines += ['', 'Pares repetidos: varios registros para el mismo usuario–unidad; no duplicados exactos. La unión conserva dos fuentes y no identifica viajes independientes.', '',
              f'Solapamiento reseñas/historial por ID: {r["solapamiento_pares_resenas_historial"]["id_original"]}; por grupo: {r["solapamiento_pares_resenas_historial"]["grupo_descriptivo"]}.', '',
              '## Escenarios de relevancia y reserva conceptual', '',
              'Warm: n≥2 destinos observados y al menos un relevante; reservar un destino completo deja contexto n−1. Candidatos C=I−n+1, no I−n. Cold: retirar todas las interacciones del usuario, C=I. Las cantidades son potenciales, no particiones.', '',
              '| Unidad | Fuente | Regla | Pares relevantes | Activos sin relevantes | Warm posible | Warm C≥3 | Warm con contexto relevante y C≥3 | Activos retenibles para cold con relevantes | Cada usuario con contexto y dos objetivos relevantes |',
              '|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for e in r['escenarios_relevancia']:
        lines.append(f'| {e["unidad"]} | {e["fuente"]} | {e["relevancia"]} | {e["pares_relevantes"]} | {e["usuarios_activos_sin_relevantes"]} | {e["warm_un_objetivo_relevante_n_ge2"]} | {e["warm_con_al_menos_tres_candidatos"]} | {e["warm_con_contexto_relevante_y_tres_candidatos"]} | {e["usuarios_activos_retenibles_completos_con_relevantes"]} | {e["potenciales_si_cada_usuario_necesitara_contexto_y_dos_objetivos_relevantes"]} |')
    lines += ['', 'Los umbrales 3/4/5 son escenarios numéricos, sin anclajes documentados. En combinada se aplican por cada campo original, sin promediar ni afirmar semántica común.', '',
              '## Candidatos y K', '',
              '| Unidad | Fuente | Candidatos excluyendo TODO historial: cantidad→usuarios | Activos con C=0 |', '|---|---|---|---:|']
    for b in r['escenarios_base']:
        lines.append(f'| {b["unidad"]} | {b["fuente"]} | {json.dumps(b["candidatos_excluyendo_todo_historial_histograma"], ensure_ascii=False)} | {b["activos_sin_candidatos_excluyendo_todo_historial"]} |')
    p = r['propuesta_principal']
    principal = next(e for e in r['escenarios_relevancia'] if all(e[c] == p[c] for c in ['unidad', 'fuente', 'relevancia']))
    lines += ['', f'Propuesta principal: {p["unidad"]}, {p["fuente"]}, {p["relevancia"]}, K={p["K"]}. Usuarios potenciales con C≥3: **{p["usuarios_potenciales"]}**; distribución n: {json.dumps(p["histograma_destinos_de_elegibles"])}.', '',
              'Para todos los warm de esa regla, incluso los no incluidos en la cohorte común:', '',
              '| K | Pueden emitir K | No alcanzan K | Emitir K agota candidatos: recall trivial | K menor que C |', '|---:|---:|---:|---:|---:|']
    for k, datos in principal['K'].items():
        lines.append(f'| {k} | {datos["warm_pueden_emitir_K"]} | {datos["warm_sin_candidatos_suficientes"]} | {datos["warm_lista_agota_candidatos_recall_trivial"]} | {datos["warm_K_menor_que_candidatos"]} |')
    lines += ['', 'El JSON conserva candidatos y casos límite para las 42 combinaciones. El CSV de perfiles permite comprobar conteos por usuario sin asignarle un split.', '',
              '## Diferencias de valoraciones', '', '| Unidad | Fuente | Pares con distintos valores dentro del mismo campo | Pares que cruzan umbral 4 por campo |', '|---|---|---|---|']
    for b in r['escenarios_base']:
        lines.append(f'| {b["unidad"]} | {b["fuente"]} | {json.dumps(b["pares_con_distintos_valores_misma_columna"])} | {json.dumps(b["diferencias_umbrales_dentro_misma_columna"]["4"])} |')
    lines += ['', 'Diferencias numéricas dentro de un par son potencialmente contradictorias bajo una regla, no prueba de error o de cambio real de satisfacción. Entre campos de distintas fuentes no se presupone equivalencia.', '',
              'Véase la [recomendación metodológica](../docs/viabilidad.md) para ventajas, supuestos, métricas, exclusiones y diseños. Las fuentes originales y el inventario anterior permanecen intactos.', '']
    return '\n'.join(lines)


def escribir_csv(nombre: str, filas: list[dict]) -> None:
    ruta = inv.ruta_local('resultados/' + nombre)
    with ruta.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0]))
        writer.writeheader(); writer.writerows(filas)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='configs/viabilidad.json', help='Ruta relativa a modulo3.')
    args = parser.parse_args()
    try:
        cfg_bytes = inv.ruta_local(args.config).read_bytes(); cfg = json.loads(cfg_bytes)
        icfg = json.loads(inv.ruta_local(cfg['config_inventario']).read_bytes())
        # Reutilizar las validaciones de originales, esquema, CRC y ruta del inventario.
        original = inv.auditar(icfg)
        tablas = {}
        with zipfile.ZipFile(inv.ruta_local(icfg['archivo_zip'])) as z:
            for spec in icfg['tablas']:
                tablas[spec['rol']] = list(csv.DictReader(io.StringIO(z.read(spec['archivo']).decode('utf-8-sig'))))
        r, mapa, eventos, perfiles = analizar(tablas, cfg)
        actual = r['base_original_recalculada']; previo = original['relaciones']
        if (actual['usuarios'], actual['destinos_por_id'], actual['pares_union_por_id']) != (previo['usuarios_catalogo_ids_unicos'], previo['destinos_catalogo_ids_unicos'], previo['pares_unicos_union_validos']):
            raise ValueError('No reconcilian conteos base independientes.')
        r['sha256_original'] = original['sha256_zip']; r['sha256_config'] = inv.sha256(cfg_bytes)
        r['sha256_herramienta'] = inv.sha256(inv.ruta_local('tools/auditar_viabilidad.py').read_bytes())
        inv.ruta_local('resultados').mkdir(exist_ok=True)
        inv.ruta_local('resultados/viabilidad.json').write_text(json.dumps(r, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        inv.ruta_local('resultados/viabilidad.md').write_text(informe(r), encoding='utf-8')
        escribir_csv('mapa_destinos_exploratorio.csv', mapa)
        escribir_csv('trazas_interacciones_exploratorias.csv', eventos)
        escribir_csv('perfiles_viabilidad.csv', perfiles)
        print(json.dumps({'estado': r['estado'], 'grupos': len(r['grupos']), 'escenarios_base': len(r['escenarios_base']),
                          'escenarios_relevancia': len(r['escenarios_relevancia']),
                          'solapamientos': r['solapamiento_pares_resenas_historial'],
                          'usuarios_potenciales_principal': r['propuesta_principal']['usuarios_potenciales']}, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f'Auditoría no completada: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
