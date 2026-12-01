"""Estrategias globales sin historial; predicción separada de etiquetas."""
import hashlib
import json
import math
import random


def puntuar_uniforme(consultas, semilla):
    if type(semilla) is not int or not consultas:
        raise ValueError('Semilla entera y consultas no vacías requeridas.')
    scores = {}
    for usuario in sorted(consultas):
        q = consultas[usuario]
        if not isinstance(usuario, str) or set(q) != {'contexto', 'candidatos'}:
            raise ValueError('Solo ID opaco, contexto y candidatos; nunca etiquetas.')
        cs = q['candidatos']
        if q['contexto'] or not cs or len(set(cs)) != len(cs):
            raise ValueError('Cold requiere contexto vacío y candidatos únicos no vacíos.')
        orden = sorted(cs)
        dato = json.dumps(['m3-cold-uniforme-v1', semilla, usuario],
                          ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        local = random.Random(int.from_bytes(hashlib.sha256(dato).digest(), 'big'))
        local.shuffle(orden)
        scores[usuario] = {g: len(orden)-i for i, g in enumerate(orden)}
    return {'scores': scores, 'semilla': semilla,
            'metodo': 'permutacion_pseudoaleatoria_uniforme_por_usuario',
            'interpretacion_score': 'posicion_inversa; no probabilidad ni preferencia'}


def seleccionar(resultados):
    if set(resultados) != {'popularidad', 'uniforme'}:
        raise ValueError('Comparación requiere las dos estrategias predeclaradas.')
    valores = {n: r['evaluacion']['metricas_por_K']['1']['ndcg'] for n, r in resultados.items()}
    if any(v is None or not math.isfinite(v) for v in valores.values()):
        raise ValueError('Criterio indefinido: no seleccionar silenciosamente.')
    elegida = 'uniforme' if valores['uniforme'] > valores['popularidad'] else 'popularidad'
    return {'estrategia': elegida, 'criterio': 'NDCG@1 cold-dev',
            'valores': valores, 'desempate': 'popularidad',
            'empate': valores['uniforme'] == valores['popularidad']}


def esperanza_uniforme(contrato, cohorte='cold_dev'):
    e = contrato['cohortes'][cohorte]
    filas = [{'UserID': u, 'relevantes': len(e['relevantes'][u]),
              'candidatos': len(e['candidatos'][u]),
              'esperanza_acierto_primero': len(e['relevantes'][u])/len(e['candidatos'][u])}
             for u in e['usuarios']]
    return {'cohorte': cohorte, 'supuesto': 'permutacion_uniforme_ideal',
            'formula': 'P(relevante primero | m,C)=m/C', 'usuarios': len(filas),
            'esperanza_ndcg1': sum(r['esperanza_acierto_primero'] for r in filas)/len(filas),
            'por_usuario': filas,
            'limite': 'Esperanza de aleatorización, no garantía de una realización fija ni de valor empresarial.'}
