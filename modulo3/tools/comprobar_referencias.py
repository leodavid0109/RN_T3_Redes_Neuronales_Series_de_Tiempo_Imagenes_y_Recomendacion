"""Contraste independiente pequeño, por conjuntos, de modelos y warm-dev."""
from pathlib import Path
import csv
import json
import math

MODULO = Path(__file__).absolute().parents[1]


if __name__ == '__main__':
    base = MODULO / 'data/processed/protocolo_v1'
    with (base / 'train.csv').open(encoding='utf-8', newline='') as f: train = list(csv.DictReader(f))
    modelo = json.loads((MODULO / 'models/referencias_v1/item_knn.json').read_bytes())
    grupos = modelo['grupos']
    usuarios = {g: {r['UserID'] for r in train if r['GrupoDescriptivoID'] == g} for g in grupos}
    frecuencias = [len(usuarios[g]) for g in grupos]
    assert frecuencias == modelo['frecuencias']
    for i, g in enumerate(grupos):
        for j, h in enumerate(grupos):
            n = len(usuarios[g] & usuarios[h])
            assert n == modelo['soporte_compartido'][i][j]
            esperado = n / math.sqrt(len(usuarios[g])*len(usuarios[h])) if i!=j and n else 0
            assert math.isclose(esperado, modelo['coseno'][i][j], rel_tol=1e-15, abs_tol=1e-15)
    contrato = json.loads((base / 'evaluacion.json').read_bytes())['cohortes']['warm_dev']
    reporte = {'metodo': 'Conjuntos de usuarios por ítem y recuento directo de posiciones; sin importar modelos/evaluador',
               'pares_train': len(train), 'frecuencias_por_orden_grupo': frecuencias, 'modelos': {}}
    for nombre in ['popularidad', 'item_knn']:
        pred = json.loads((MODULO / f'resultados/referencias_v1/dev_{nombre}.json').read_bytes())
        m = json.loads((MODULO / f'models/referencias_v1/{nombre}.json').read_bytes())
        primero = segundo = ausente = respaldo = 0; recomendados = {1:set(), 2:set()}
        for u in contrato['usuarios']:
            contexto = set(contrato['contexto'][u]); candidatos = contrato['candidatos'][u]
            scores = {g: frecuencias[grupos.index(g)] for g in candidatos}
            motivo = 'popularidad_base'
            if nombre == 'item_knn':
                sc = {g: sum(m['similitud'][grupos.index(g)][grupos.index(h)] for h in contexto
                             if h in m['vecinos_por_candidato'][g]) for g in candidatos}
                if any(sc.values()): scores = sc; motivo = 'colaborativo'
                else: respaldo += 1; motivo = 'sin_senal_colaborativa'
            assert scores == pred['scores'][u] and motivo == pred['motivos_por_usuario'][u]
            ranking = sorted(candidatos, key=lambda g:(-scores[g], g))
            assert ranking == pred['rankings'][u]
            objetivo, = contrato['relevantes'][u]
            pos = ranking.index(objetivo)
            primero += pos == 0; segundo += pos == 1; ausente += pos >= 2
            for k in [1,2]: recomendados[k].update(ranking[:k])
        n = len(contrato['usuarios']); ev = pred['evaluacion']['metricas_por_K']
        assert ev['1']['ndcg'] == primero/n
        assert ev['2']['recall'] == (primero+segundo)/n
        assert ev['2']['precision'] == (primero+segundo)/(2*n)
        assert math.isclose(ev['2']['ndcg'], (primero+segundo/math.log2(3))/n, rel_tol=1e-14)
        assert all(ev[str(k)]['cobertura_catalogo']==len(recomendados[k])/len(grupos) for k in [1,2])
        assert respaldo == pred['respaldo']['usuarios_respaldo']
        reporte['modelos'][nombre] = {'usuarios': n, 'objetivo_primero': primero, 'objetivo_segundo': segundo,
                                     'fuera_top2': ausente, 'usuarios_respaldo': respaldo,
                                     'cobertura_numerador': {str(k):len(recomendados[k]) for k in [1,2]}}
    (MODULO / 'resultados/referencias_v1/verificacion_independiente.json').write_text(
        json.dumps(reporte, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(reporte, ensure_ascii=True, indent=2))
