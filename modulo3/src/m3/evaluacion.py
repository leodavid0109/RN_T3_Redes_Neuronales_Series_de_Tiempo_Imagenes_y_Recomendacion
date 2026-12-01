"""Evaluador común de rankings completos sobre candidatos congelados.

No ajusta modelos ni elige usuarios. Casos sin relevantes conservan None para
Recall/NDCG y sus denominadores se declaran; predicciones inválidas se rechazan.
"""
import json
import math
from collections.abc import Mapping

from .datos import inventario
from .particiones import verificar_artefactos


def cargar_contrato(salida='data/processed/protocolo_v1'):
    verificar_artefactos(salida)
    return json.loads(inventario.ruta_local(salida + '/evaluacion.json').read_bytes())


def validar_contrato(contrato, cohorte, protocolo_sha256):
    if protocolo_sha256 != contrato['protocolo_sha256']:
        raise ValueError('Predicción y contrato pertenecen a protocolos distintos.')
    if cohorte not in contrato['cohortes']:
        raise ValueError('Cohorte desconocida.')
    e = contrato['cohortes'][cohorte]; users = e['usuarios']
    cat = set(contrato['catalogo'])
    if not cat or len(cat) != len(contrato['catalogo']) or not users or len(set(users)) != len(users):
        raise ValueError('Catálogo/cohorte vacíos o duplicados.')
    for key in ['candidatos', 'relevantes', 'contexto']:
        if set(e[key]) != set(users):
            raise ValueError('Usuarios incompletos en contrato: ' + key)
    for u in users:
        c, r, h = e['candidatos'][u], e['relevantes'][u], e['contexto'][u]
        if any(len(x) != len(set(x)) for x in [c, r, h]):
            raise ValueError('Listas duplicadas en contrato.')
        if not set(c) <= cat or set(c) != cat - set(h) or not set(r) <= set(c) or set(h) & set(r):
            raise ValueError('Contrato con contexto/candidatos/relevantes incompatibles.')
    return e, cat


def ordenar_scores(contrato, scores, cohorte, protocolo_sha256):
    """Todos los candidatos; empate descendente de score y después ID ascendente."""
    e, cat = validar_contrato(contrato, cohorte, protocolo_sha256)
    if not isinstance(scores, Mapping) or set(scores) != set(e['usuarios']):
        raise ValueError('Scores requieren exactamente los usuarios congelados.')
    rankings = {}
    for u in e['usuarios']:
        values = scores[u]
        if not isinstance(values, Mapping) or set(values) != set(e['candidatos'][u]):
            raise ValueError('Faltan/sobran scores de candidatos para ' + u)
        for s in values.values():
            if isinstance(s, (bool, str, bytes)):
                raise ValueError('Score no numérico.')
            try:
                if not math.isfinite(float(s)):
                    raise ValueError('Score no finito.')
            except (TypeError, OverflowError):
                raise ValueError('Score no numérico.') from None
        rankings[u] = sorted(values, key=lambda g: (-float(values[g]), g))
    return rankings


def evaluar_rankings(contrato, rankings, cohorte, protocolo_sha256, K=None):
    e, catalogo = validar_contrato(contrato, cohorte, protocolo_sha256)
    ks = contrato['K'] if K is None else K
    if not isinstance(ks, (list, tuple)) or not ks or any(type(k) is not int or k <= 0 for k in ks) or len(set(ks)) != len(ks):
        raise ValueError('K debe ser una lista no vacía de enteros positivos distintos.')
    if not isinstance(rankings, Mapping) or set(rankings) != set(e['usuarios']):
        raise ValueError('Predicciones incompletas o usuarios adicionales; no se descartan usuarios por modelo.')
    for u in e['usuarios']:
        rank = rankings[u]
        if not isinstance(rank, (list, tuple)) or len(rank) != len(set(rank)):
            raise ValueError('Ranking duplicado o formato inválido para ' + u)
        if set(rank) != set(e['candidatos'][u]) or len(rank) != len(e['candidatos'][u]):
            raise ValueError('Ranking debe ser una permutación completa de candidatos para ' + u)
        if len(rank) < max(ks):
            raise ValueError('Candidatos insuficientes: cambiar cohorte/K globalmente, no por modelo.')
    por_usuario = []; agregados = {}
    for k in ks:
        rows = []; recomendados = set()
        for u in e['usuarios']:
            top = rankings[u][:k]; rel = set(e['relevantes'][u]); hits = sum(g in rel for g in top)
            dcg = sum(1 / math.log2(i + 2) for i, g in enumerate(top) if g in rel)
            ideal = sum(1 / math.log2(i + 2) for i in range(min(k, len(rel))))
            row = {'UserID': u, 'K': k, 'precision': hits / k,
                   'recall': hits / len(rel) if rel else None,
                   'ndcg': dcg / ideal if ideal else None,
                   'numero_relevantes': len(rel), 'numero_candidatos': len(e['candidatos'][u])}
            rows.append(row); recomendados.update(top)
        validos = [row for row in rows if row['recall'] is not None]
        agregados[str(k)] = {
            'precision': sum(x['precision'] for x in rows) / len(rows),
            'recall': sum(x['recall'] for x in validos) / len(validos) if validos else None,
            'ndcg': sum(x['ndcg'] for x in validos) / len(validos) if validos else None,
            'cobertura_catalogo': len(recomendados) / len(catalogo),
            'usuarios_precision': len(rows), 'usuarios_recall_ndcg': len(validos),
            'usuarios_sin_relevantes': len(rows) - len(validos),
            'destinos_recomendados_unicos': len(recomendados), 'denominador_catalogo': len(catalogo),
            'listas': len(rows), 'recomendaciones_totales': k * len(rows),
        }
        por_usuario.extend(rows)
    return {'protocolo_sha256': protocolo_sha256, 'cohorte': cohorte,
            'usuarios_congelados': len(e['usuarios']), 'metricas_por_K': agregados, 'por_usuario': por_usuario}
