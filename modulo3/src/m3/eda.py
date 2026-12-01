"""EDA estructural reproducible y figuras; no selecciona ni evalúa modelos."""
from collections import Counter
import html
import json
from pathlib import Path

from .datos import MODULO, cargar_originales, inventario
from .particiones import verificar_artefactos


def cargar_eda():
    tablas, mapa, catalogo, audit, cfg = cargar_originales()
    viabilidad = json.loads(inventario.ruta_local('resultados/viabilidad.json').read_bytes())
    if viabilidad['sha256_original'] != audit['sha256_zip']:
        raise ValueError('Auditoría exploratoria corresponde a otros originales.')
    verificar_artefactos()
    resumen = json.loads(inventario.ruta_local('data/processed/protocolo_v1/resumen.json').read_bytes())
    return {'tablas': tablas, 'mapa': mapa, 'catalogo': catalogo, 'inventario': audit,
            'viabilidad': viabilidad, 'resumen': resumen}


def tabla_html(filas):
    """Solo para resúmenes explícitamente construidos, nunca dataframes crudos."""
    if not filas:
        return '<p>Sin filas.</p>'
    columnas = list(filas[0])
    esc = lambda x: html.escape(str(x))
    return ('<table><thead><tr>' + ''.join('<th>' + esc(c) + '</th>' for c in columnas) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join('<td>' + esc(f.get(c, '')) + '</td>' for c in columnas) + '</tr>' for f in filas)
            + '</tbody></table>')


def esquema_resumen(d):
    return [{'Tabla': t['rol'], 'Filas': t['filas'], 'Columnas': t['numero_columnas'],
             'Clave': t['clave']['columna'], 'IDs únicos': t['clave']['distintos_no_vacios'],
             'Vacíos': sum(p['vacios_o_solo_espacios'] for p in t['perfil_columnas'].values()),
             'Duplicados exactos excedentes': t['duplicados_exactos_de_registro']['filas_excedentes']}
            for t in d['inventario']['tablas']]


def resumen_cohortes(d):
    filas = []
    for c, s in d['resumen']['cohortes'].items():
        filas.append({'Cohorte': c, 'Usuarios': s['usuarios'], 'Pares objetivo': s.get('pares_objetivo', '—'),
                      'Registros objetivo': s.get('registros_objetivo', '—'), 'Candidatos totales': s.get('candidatos', '—'),
                      'Contexto en train': s.get('pares_contexto_train', '—')})
    return filas


def estadisticas_train(d):
    """Solo estructura de entrenamiento, sin calificaciones ni objetivos test."""
    import csv
    with inventario.ruta_local('data/processed/protocolo_v1/train.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    return [{'Grupo': d['catalogo'][g]['Name'], 'Pares train': sum(r['GrupoDescriptivoID'] == g for r in rows)}
            for g in d['catalogo']]


def figura(numero, d):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    titles = {
        1: 'Esquema y relaciones de los cuatro CSV', 2: 'Actividad observada por usuario y destino',
        3: 'Dos campos de valoración, sin equivalencia asumida', 4: 'Fechas y variación dentro de pares agrupados',
        5: 'Solapamiento de fuentes según la unidad analítica', 6: 'Regularidades del contenido disponible',
        7: 'Cohortes congeladas y soporte de entrenamiento', 8: 'Candidatos compartidos por cohorte de evaluación'}
    if numero not in titles:
        raise ValueError('Figura desconocida.')
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
    a, b = axes
    if numero == 1:
        fig.delaxes(b); a.set_position([0.06, 0.20, 0.88, 0.65]); a.set_xlim(0, 10); a.set_ylim(0, 4); a.axis('off')
        boxes = [(0.2, 2.5, 'Usuarios\n999 filas / UserID'), (6.9, 2.5, 'Destinos\n1.000 filas / DestinationID'),
                 (1.7, 0.3, 'Historial\n999 filas / HistoryID'), (5.5, 0.3, 'Reseñas\n999 filas / ReviewID')]
        for x, y, text in boxes:
            a.add_patch(FancyBboxPatch((x, y), 2.8, 1, boxstyle='round,pad=0.08', fc='#eaf1f8', ec='#355c7d'))
            a.text(x + 1.4, y + .5, text, ha='center', va='center')
        for start, end in [((1.6, 2.5), (3.1, 1.3)), ((1.6, 2.5), (6.9, 1.3)),
                           ((8.3, 2.5), (3.1, 1.3)), ((8.3, 2.5), (6.9, 1.3))]:
            a.add_patch(FancyArrowPatch(start, end, arrowstyle='->', mutation_scale=12, color='#607d8b'))
        a.text(5, 3.85, 'Catálogos 1:N registros; 0 claves huérfanas verificadas', ha='center')
        a.text(5, -.05, 'El protocolo principal usa historial; reseñas solo para EDA estructural.', ha='center')
    elif numero == 2:
        counts = Counter(r['UserID'] for r in d['tablas']['historial'])
        pair_counts = Counter(u for u, g in {(r['UserID'], d['mapa'][r['DestinationID']]) for r in d['tablas']['historial']})
        bins = range(7)
        raw = Counter(counts[u['UserID']] for u in d['tablas']['usuarios'])
        grouped = Counter(pair_counts[u['UserID']] for u in d['tablas']['usuarios'])
        a.bar([x - .18 for x in bins], [raw[x] for x in bins], width=.36, label='Filas de historial')
        a.bar([x + .18 for x in bins], [grouped[x] for x in bins], width=.36, label='Grupos distintos')
        a.set(xlabel='Actividad por usuario (incluye ceros)', ylabel='Usuarios', xticks=list(bins)); a.legend(fontsize=9)
        values = estadisticas_catalogo(d)
        b.barh([v['Grupo'] for v in values], [v['Pares usuario–grupo'] for v in values], color='#3e8079')
        b.set(xlabel='Pares distintos en historial', title='Distribución por grupo (global descriptiva)')
    elif numero == 3:
        for ax, role, col, color in [(a, 'resenas', 'Rating', '#4775a3'), (b, 'historial', 'ExperienceRating', '#3e8079')]:
            ct = Counter(int(r[col]) for r in d['tablas'][role]); bars = ax.bar(range(1, 6), [ct[i] for i in range(1, 6)], color=color)
            ax.bar_label(bars); ax.set(title=col, xlabel='Valor observado; anclajes no documentados', ylabel='Registros', ylim=(0, 270), xticks=list(range(1, 6)))
    elif numero == 4:
        dates = Counter(r['VisitDate'] for r in d['tablas']['historial'])
        bars = a.bar(list(sorted(dates)), [dates[x] for x in sorted(dates)], color='#4775a3'); a.bar_label(bars)
        a.set(title='Solo tres fechas de visita', ylabel='Registros', ylim=(0, 410)); a.tick_params(axis='x', rotation=15)
        base = {x['fuente']: x for x in d['viabilidad']['escenarios_base'] if x['unidad'] == 'grupo_descriptivo'}
        labels = ['Reseñas', 'Historial']; source = ['resenas', 'historial']; cols = ['Rating', 'ExperienceRating']
        b.bar([x - .18 for x in range(2)], [base[s]['pares_con_multiples_registros'] for s in source], .36, label='Varios registros')
        b.bar([x + .18 for x in range(2)], [base[s]['pares_con_distintos_valores_misma_columna'][c] for s, c in zip(source, cols)], .36, label='Valores diferentes')
        b.set(xticks=[0, 1], xticklabels=labels, ylabel='Pares usuario–grupo', ylim=(0, 115)); b.legend(fontsize=9)
    elif numero == 5:
        for ax, unit in [(a, 'id_original'), (b, 'grupo_descriptivo')]:
            base = {x['fuente']: x['pares_unicos'] for x in d['viabilidad']['escenarios_base'] if x['unidad'] == unit}
            overlap = d['viabilidad']['solapamiento_pares_resenas_historial'][unit]
            counts = [base['resenas'] - overlap, overlap, base['historial'] - overlap]
            bars = ax.bar(['Solo reseñas', 'Ambas', 'Solo historial'], counts, color=['#4775a3', '#ae733b', '#3e8079']); ax.bar_label(bars)
            ax.set(title=unit, ylabel='Pares únicos', ylim=(0, 1200)); ax.tick_params(axis='x', rotation=12)
    elif numero == 6:
        prefs = Counter(r['Preferences'] for r in d['tablas']['usuarios'])
        a.barh(list(sorted(prefs)), [prefs[x] for x in sorted(prefs)], color='#4775a3')
        a.set(xlabel='Usuarios del catálogo (no registros repetidos)', title='Tres patrones de preferencias')
        cats = list(d['catalogo'].values())
        labels = [c['Type'] for c in cats]
        b.barh(labels, [sum(d['mapa'][x['DestinationID']] == c['GrupoDescriptivoID'] for x in d['tablas']['destinos']) for c in cats], color='#3e8079')
        b.set(xlabel='IDs originales por combinación descriptiva', title='Cinco combinaciones, 200 IDs cada una')
    elif numero == 7:
        cohorts = d['resumen']['cohortes']
        names = ['train_solo', 'warm_dev', 'warm_test', 'cold_dev', 'cold_test', 'sin_historial']
        a.barh(names, [cohorts[n]['usuarios'] for n in names], color=['#4775a3', '#3e8079', '#3e8079', '#ae733b', '#ae733b', '#aaa'])
        a.set(xlabel='Usuarios; cohortes disjuntas', title='Usuarios warm aportan contexto a train')
        values = estadisticas_train(d)
        bars = b.barh([v['Grupo'] for v in values], [v['Pares train'] for v in values], color='#3e8079'); b.bar_label(bars)
        b.set(xlabel='Pares de entrenamiento; no desempeño', xlim=(0, 145), title='Cinco grupos con soporte')
    elif numero == 8:
        for idx, c in enumerate(['warm_dev', 'warm_test', 'cold_dev', 'cold_test']):
            hist = d['resumen']['cohortes'][c]['histograma_candidatos']
            for key, value in sorted(hist.items(), key=lambda kv: int(kv[0])):
                a.bar(idx + (int(key) - 4) * .22, value, width=.21, color={3: '#4775a3', 4: '#3e8079', 5: '#ae733b'}[int(key)], label=f'C={key}' if idx in (0, 2) else '')
        a.set(xticks=list(range(4)), xticklabels=['warm-dev', 'warm-test', 'cold-dev', 'cold-test'], ylabel='Usuarios', title='K1/2 sobre los mismos usuarios y candidatos')
        a.tick_params(axis='x', rotation=15); a.legend(fontsize=9)
        b.axis('off'); b.text(.04, .85, 'Warm: C = 5 − contexto\nObjetivo reservado entre candidatos\n\nCold: C = 5; contexto vacío\n\nSin listas repetidas o rellenadas\nSin descarte de usuarios por modelo', transform=b.transAxes, va='top', fontsize=12)
    title = f'Fig. M3-EDA-{numero:02d}. {titles[numero]}'
    fig.suptitle(title, fontsize=13)
    fig.text(.02, .035, 'Fuente: elaboración propia; Aman Mehra v1, CSV originales. EDA estructural; sin desempeño predictivo.', fontsize=8, color='#444')
    if numero != 1:
        fig.tight_layout(rect=[0, .10, 1, .91])
    path = inventario.ruta_local(f'figuras/figM3-EDA-{numero:02d}.png')
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130, facecolor='white'); plt.close(fig)
    return path


def estadisticas_catalogo(d):
    pares = {(r['UserID'], d['mapa'][r['DestinationID']]) for r in d['tablas']['historial']}
    return [{'Grupo': row['Name'], 'Pares usuario–grupo': sum(item == g for u, item in pares)}
            for g, row in d['catalogo'].items()]
