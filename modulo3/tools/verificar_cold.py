"""Recuentos independientes de cold-dev; no importa ni ajusta modelos."""
from collections import Counter
import csv
import io
import json
import math
from pathlib import Path
import sys

MODULO=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(MODULO/'src'))
from m3.datos import inventario, json_bytes
from m3.particiones import huella


def leer(rel): return json.loads(inventario.ruta_local(rel).read_bytes())


if __name__=='__main__':
    c=leer('data/processed/protocolo_v1/evaluacion.json')
    c['cohortes']={'cold_dev':c['cohortes']['cold_dev']};e=c['cohortes']['cold_dev']
    train=list(csv.DictReader(io.StringIO(inventario.ruta_local('data/processed/protocolo_v1/train.csv').read_text(encoding='utf-8'))))
    assert len(train)==552 and len({r['UserID'] for r in train})==514
    assert not set(e['usuarios']) & {r['UserID'] for r in train}
    assert all(not e['contexto'][u] and set(e['candidatos'][u])==set(c['catalogo']) for u in e['usuarios'])
    hist=Counter(len(e['relevantes'][u]) for u in e['usuarios']);relevantes=sum(n*m for m,n in hist.items())
    valores={};primeros={};resumen={}
    for nombre in ['popularidad','uniforme']:
        r=leer('resultados/cold_v1/dev_'+nombre+'.json');por={(x['UserID'],x['K']):x for x in r['evaluacion']['por_usuario']}
        assert set(r['rankings'])==set(e['usuarios']) and len(por)==128
        manual={}
        for k in [1,2]:
            ps=[];rs=[];ns=[];catalogo=set();hits_totales=0
            for u in e['usuarios']:
                rank=r['rankings'][u];rel=set(e['relevantes'][u]);cs=e['candidatos'][u]
                assert len(rank)==len(set(rank)) and set(rank)==set(cs)==set(r['scores'][u])
                assert rank==sorted(cs,key=lambda g:(-r['scores'][u][g],g))
                top=rank[:k];h=len(set(top)&rel);hits_totales+=h
                dcg=sum(1/math.log2(j+2) for j,g in enumerate(top) if g in rel)
                ideal=sum(1/math.log2(j+2) for j in range(min(k,len(rel))))
                p=h/k;rr=h/len(rel);n=dcg/ideal
                ps.append(p);rs.append(rr);ns.append(n);catalogo.update(top)
                row=por[u,k]
                assert row['precision']==p and row['recall']==rr and row['ndcg']==n
                assert row['numero_relevantes']==len(rel) and row['numero_candidatos']==len(cs)
            m={'precision':sum(ps)/64,'recall':sum(rs)/64,'ndcg':sum(ns)/64,'cobertura_catalogo':len(catalogo)/5}
            ev=r['evaluacion']['metricas_por_K'][str(k)]
            assert all(math.isclose(v,ev[n],abs_tol=1e-14) for n,v in m.items())
            assert ev['usuarios_precision']==ev['usuarios_recall_ndcg']==64 and ev['usuarios_sin_relevantes']==0
            assert ev['denominador_catalogo']==5 and ev['recomendaciones_totales']==64*k
            manual[str(k)]={**m,'aciertos_totales':hits_totales,'catalogo_recomendado':len(catalogo)}
        valores[nombre]=manual['1']['ndcg'];primeros[nombre]=manual['1']['aciertos_totales'];resumen[nombre]=manual
    sel=leer('resultados/cold_v1/seleccion.json')
    assert sel['estrategia']==('uniforme' if valores['uniforme']>valores['popularidad'] else 'popularidad')
    analitica=leer('resultados/cold_v1/analitica_uniforme.json')
    assert math.isclose(analitica['esperanza_ndcg1'],relevantes/(64*5),abs_tol=1e-14)
    manifest=leer('resultados/cold_v1/manifiesto.json')
    for f,h in manifest['archivos_sha256'].items(): assert huella(inventario.ruta_local('resultados/cold_v1/'+f).read_bytes())==h
    snap=inventario.ruta_local('.runtime_eda/cold/antes.json');protegidos='sin instantánea local previa'
    if snap.exists():
        antes=json.loads(snap.read_bytes());ROOT=MODULO.parent
        assert all(huella((ROOT/p).read_bytes())==h for p,h in antes['sha256'].items())
        protegidos=len(antes['sha256'])
    reporte={'cohorte':'cold_dev','usuarios':64,'pares_relevantes':relevantes,'candidatos':320,
        'histograma_relevantes':dict(sorted(hist.items())),'sin_relevantes':hist.get(0,0),
        'conteo_independiente_por_usuario':True,'resumen_manual':resumen,'aciertos_primero':primeros,
        'esperanza_uniforme_acierto1':relevantes/(64*5),'protegidos_sin_cambio':protegidos,
        'ajustes':0,'metricas_prueba':False}
    destino=inventario.ruta_local('resultados/cold_v1/verificacion.json')
    existia=destino.exists()
    if existia:
        previo=json.loads(destino.read_bytes())
        # El estado de conservación local pertenece a la auditoría de origen.
        # Otro checkout puede carecer de su instantánea; no reescribir evidencia
        # congelada por esa diferencia. Los resultados numéricos sí deben coincidir.
        comparar=lambda r:{k:v for k,v in r.items() if k!='protegidos_sin_cambio'}
        if json_bytes(comparar(previo))!=json_bytes(comparar(reporte)):
            raise ValueError('Verificación numérica distinta: conservar e investigar.')
    else:
        destino.write_bytes(json_bytes(reporte))
    print(json.dumps({**reporte,'evidencia_previa_conservada':existia},ensure_ascii=True,indent=2))
