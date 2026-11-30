"""Popularidad e item-item kNN binario; ajuste puro sobre pares train."""
from collections import Counter
import copy
import json
import math

from .datos import inventario, json_bytes

FORMATO = 'm3-referencia-json-v1'
POLITICA = {'sin_contexto': 'popularidad_train', 'sin_senal_en_todos_los_candidatos': 'popularidad_train',
            'ceros_parciales': 'mantener_cero', 'desempate': 'score_desc_id_asc_evaluador'}


def matriz_binaria(train, grupos):
    """Filas=usuarios train ordenados; columnas=orden de grupos recibido."""
    if not grupos or len(set(grupos)) != len(grupos):
        raise ValueError('Catálogo vacío o repetido.')
    pares = set()
    for row in train:
        if not row['UserID'] or row['GrupoDescriptivoID'] not in grupos or str(row['positivo']) != '1':
            raise ValueError('Se requieren pares positivos válidos de entrenamiento.')
        pares.add((row['UserID'], row['GrupoDescriptivoID']))
    if not pares:
        raise ValueError('Entrenamiento vacío.')
    usuarios = sorted({u for u, g in pares})
    X = [[int((u, g) in pares) for g in grupos] for u in usuarios]
    return usuarios, X


def _base(train, grupos, metadatos):
    users, X = matriz_binaria(train, grupos)
    counts = [sum(row[i] for row in X) for i in range(len(grupos))]
    modelo = {'formato': FORMATO, 'grupos': list(grupos), 'frecuencias': counts,
              'usuarios_train': len(users), 'pares_train': sum(counts),
              'metadatos': copy.deepcopy(metadatos or {}), 'politica': dict(POLITICA)}
    return modelo, X


def ajustar_popularidad(train, grupos, metadatos=None):
    modelo, _ = _base(train, grupos, metadatos)
    modelo.update(familia='popularidad', configuracion={'estadistica': 'usuarios_distintos_train'})
    return modelo


def ajustar_knn(train, grupos, vecinos, contraccion, metadatos=None):
    if type(vecinos) is not int or not 1 <= vecinos < len(grupos):
        raise ValueError('k debe ser entero entre 1 y catálogo-1.')
    if isinstance(contraccion, bool) or not isinstance(contraccion, (int, float)) or not math.isfinite(contraccion) or contraccion < 0:
        raise ValueError('Contracción finita no negativa requerida.')
    modelo, X = _base(train, grupos, metadatos)
    I = len(grupos); freq = modelo['frecuencias']
    soporte = [[sum(row[i] * row[j] for row in X) for j in range(I)] for i in range(I)]
    coseno = [[0.0] * I for _ in range(I)]
    similitud = [[0.0] * I for _ in range(I)]
    for i in range(I):
        for j in range(I):
            n = soporte[i][j]
            if i != j and n and freq[i] and freq[j]:
                coseno[i][j] = n / math.sqrt(freq[i] * freq[j])
                similitud[i][j] = coseno[i][j] * n / (n + contraccion)
    vecinos_por_candidato = {}
    for i, g in enumerate(grupos):
        orden = sorted((j for j in range(I) if j != i and similitud[i][j] > 0),
                       key=lambda j: (-similitud[i][j], grupos[j]))[:vecinos]
        vecinos_por_candidato[g] = [grupos[j] for j in orden]
    modelo.update(familia='item_knn', configuracion={'vecinos': vecinos, 'contraccion': contraccion},
                  soporte_compartido=soporte, coseno=coseno, similitud=similitud,
                  vecinos_por_candidato=vecinos_por_candidato)
    return modelo


def validar_modelo(modelo):
    if modelo.get('formato') != FORMATO or modelo.get('familia') not in {'popularidad', 'item_knn'}:
        raise ValueError('Formato/familia de modelo incompatible.')
    grupos = modelo['grupos']; I = len(grupos)
    if not I or len(set(grupos)) != I or len(modelo['frecuencias']) != I or modelo['politica'] != POLITICA:
        raise ValueError('Catálogo, frecuencia o política incompatible.')
    if any(type(x) is not int or not 0 <= x <= modelo['usuarios_train'] for x in modelo['frecuencias']):
        raise ValueError('Frecuencias inválidas.')
    if sum(modelo['frecuencias']) != modelo['pares_train']:
        raise ValueError('Pares no reconciliados con frecuencias.')
    if modelo['familia'] == 'item_knn':
        for key in ['soporte_compartido', 'coseno', 'similitud']:
            if len(modelo[key]) != I or any(len(row) != I for row in modelo[key]):
                raise ValueError('Matriz incompleta.')
            if any(not math.isfinite(x) or x < 0 for row in modelo[key] for x in row):
                raise ValueError('Matriz no finita o negativa.')
        if any(modelo['similitud'][i][i] != 0 or modelo['coseno'][i][i] != 0 for i in range(I)):
            raise ValueError('Autosimilitud no anulada.')
        if set(modelo['vecinos_por_candidato']) != set(grupos):
            raise ValueError('Vecinos incompletos.')
        k = modelo['configuracion']['vecinos']
        for i, g in enumerate(grupos):
            orden = sorted((j for j in range(I) if j != i and modelo['similitud'][i][j] > 0),
                           key=lambda j: (-modelo['similitud'][i][j], grupos[j]))[:k]
            if modelo['vecinos_por_candidato'][g] != [grupos[j] for j in orden]:
                raise ValueError('Vecinos incompatibles con las similitudes.')


def puntuar(modelo, consultas):
    """No recibe etiquetas. Respaldo por usuario completo, nunca por candidato."""
    validar_modelo(modelo)
    if not consultas:
        raise ValueError('Consultas vacías.')
    grupos = modelo['grupos']; index = {g: i for i, g in enumerate(grupos)}
    scores = {}; motivos = {}
    for u in sorted(consultas):
        q = consultas[u]
        if set(q) != {'contexto', 'candidatos'}:
            raise ValueError('La puntuación recibe solo contexto/candidatos, nunca etiquetas.')
        h, candidatos = q['contexto'], q['candidatos']
        if not candidatos or len(set(h)) != len(h) or len(set(candidatos)) != len(candidatos):
            raise ValueError('Contexto/candidatos vacíos o repetidos.')
        if not (set(h) | set(candidatos)) <= set(grupos) or set(h) & set(candidatos):
            raise ValueError('Candidato visto o grupo desconocido.')
        motivo = 'popularidad_base'
        if modelo['familia'] == 'item_knn':
            if not h:
                motivo = 'sin_contexto'
            else:
                colaborativo = {g: sum(modelo['similitud'][index[g]][index[j]]
                                      for j in modelo['vecinos_por_candidato'][g] if j in h) for g in candidatos}
                if any(s > 0 for s in colaborativo.values()):
                    scores[u] = colaborativo; motivos[u] = 'colaborativo'
                    continue
                motivo = 'sin_senal_colaborativa'
        scores[u] = {g: modelo['frecuencias'][index[g]] for g in candidatos}
        motivos[u] = motivo
    cuentas = {k: Counter(motivos.values())[k] for k in ['popularidad_base', 'colaborativo', 'sin_contexto', 'sin_senal_colaborativa']}
    n = cuentas['sin_contexto'] + cuentas['sin_senal_colaborativa']
    return {'scores': scores, 'motivos_por_usuario': motivos,
            'respaldo': {'motivos': cuentas, 'usuarios_respaldo': n, 'usuarios_totales': len(consultas), 'tasa': n / len(consultas)}}


def guardar_modelo(ruta, modelo):
    validar_modelo(modelo)
    p = inventario.ruta_local(ruta)
    if p.exists():
        raise FileExistsError('No sobrescribir un modelo anterior: ' + ruta)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(json_bytes(modelo))


def cargar_modelo(ruta, metadatos_esperados=None):
    modelo = json.loads(inventario.ruta_local(ruta).read_bytes())
    validar_modelo(modelo)
    if metadatos_esperados is not None and modelo['metadatos'] != metadatos_esperados:
        raise ValueError('Modelo de otros insumos, configuración o procedimiento.')
    return modelo
