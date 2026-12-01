"""Auditoría independiente de resultados guardados: no carga redes ni ajusta modelos."""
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

SHA_PLAN='b21518a7cdd8c5d520aa5131d804ab7a8ad7751a618cafe0216e97be54eea441'
SALIDA='resultados/evaluacion_final_v2'
VERIFICACION='resultados/verificacion_final_v2'


def leer(rel): return json.loads(inventario.ruta_local(rel).read_bytes())


def conservar(rel,objeto):
    p=inventario.ruta_local(rel);data=json_bytes(objeto)
    if p.exists():
        if p.read_bytes()!=data: raise ValueError('Evidencia anterior distinta; conservar e investigar: '+rel)
    else:
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)


def calcular_manual(e,ranking,k,catalogo):
    """Fórmulas explícitas por posiciones; no llama al evaluador del proyecto."""
    if type(k) is not int or k<=0: raise ValueError('K inválido.')
    if set(ranking)!=set(e['usuarios']): raise ValueError('Población incompleta.')
    filas=[];recomendados=set()
    for u in e['usuarios']:
        rank=ranking[u];cs=e['candidatos'][u];rel=set(e['relevantes'][u])
        if len(rank)!=len(set(rank)) or set(rank)!=set(cs) or len(rank)<k:
            raise ValueError('Ranking/candidatos incompletos, repetidos o insuficientes.')
        top=rank[:k];hits=len(set(top)&rel)
        descuento=lambda posicion:1/math.log2(posicion+2)
        dcg=math.fsum(descuento(i) for i,g in enumerate(top) if g in rel)
        ideal=math.fsum(descuento(i) for i in range(min(k,len(rel))))
        filas.append({'UserID':u,'K':k,'precision':hits/k,
            'recall':hits/len(rel) if rel else None,'ndcg':dcg/ideal if ideal else None,
            'numero_relevantes':len(rel),'numero_candidatos':len(cs)})
        recomendados.update(top)
    validos=[r for r in filas if r['recall'] is not None]
    m={'precision':math.fsum(r['precision'] for r in filas)/len(filas),
       'recall':math.fsum(r['recall'] for r in validos)/len(validos) if validos else None,
       'ndcg':math.fsum(r['ndcg'] for r in validos)/len(validos) if validos else None,
       'cobertura_catalogo':len(recomendados)/len(catalogo),
       'usuarios_precision':len(filas),'usuarios_recall_ndcg':len(validos),
       'usuarios_sin_relevantes':len(filas)-len(validos),'destinos_recomendados_unicos':len(recomendados),
       'denominador_catalogo':len(catalogo),'listas':len(filas),'recomendaciones_totales':k*len(filas)}
    return m,filas


def iguales(a,b):
    if a is None or b is None:return a is b
    return math.isclose(a,b,abs_tol=1e-13,rel_tol=1e-13)


def verificar():
    plan=leer('configs/evaluacion_final_v2.json')
    if huella(inventario.ruta_local('configs/evaluacion_final_v2.json').read_bytes())!=SHA_PLAN:
        raise ValueError('Huella del plan distinta de la autorización.')
    for f,h in plan['archivos_sha256'].items():
        if huella(inventario.ruta_local(f).read_bytes())!=h:raise ValueError('Congelado alterado: '+f)
    sello=leer('resultados/cold_v1/plan_final_v2.json')
    assert sello=={'plan':'configs/evaluacion_final_v2.json','sha256':SHA_PLAN,'prueba_ejecutada':False}
    fin=leer(SALIDA+'/finalizacion.json');estado=leer(SALIDA+'/estado.json')
    assert fin=={'estado':'completo','plan_sha256':SHA_PLAN,'usuarios_descartados_por_modelo':0}
    assert estado=={'estado':'en_curso','plan_sha256':SHA_PLAN}  # Registro inicial, conservado por diseño.
    manifest=leer(SALIDA+'/manifiesto.json');assert manifest['plan_sha256']==SHA_PLAN
    warm=['warm_popularidad','warm_item_knn']+[f'warm_red_s{s:02d}' for s in range(30)]
    cold=['cold_popularidad','cold_uniforme'];nombres=warm+cold
    esperados={n+'.json' for n in nombres+['resumen_warm_semillas','cold_aliases_sin_metricas_duplicadas','comparacion']}
    assert set(manifest['archivos_sha256'])==esperados and len(esperados)==37
    assert {p.name for p in inventario.ruta_local(SALIDA).iterdir()}==esperados|{'manifiesto.json','estado.json','finalizacion.json'}
    for f,h in manifest['archivos_sha256'].items():
        assert huella(inventario.ruta_local(SALIDA+'/'+f).read_bytes())==h,f
    contrato=leer('data/processed/protocolo_v1/evaluacion.json')
    c={n:contrato['cohortes'][n] for n in ['warm_test','cold_test']};catalogo=contrato['catalogo']
    train=list(csv.DictReader(io.StringIO(inventario.ruta_local('data/processed/protocolo_v1/train.csv').read_text(encoding='utf-8'))))
    pares={(r['UserID'],r['GrupoDescriptivoID']) for r in train};users_train={u for u,g in pares}
    assert len(train)==len(pares)==552 and len(users_train)==514
    pools=[set(v['usuarios']) for v in contrato['cohortes'].values()]
    assert all(not a&b for i,a in enumerate(pools) for b in pools[i+1:])
    poblaciones={}
    for n,e in c.items():
        actual={'usuarios':len(e['usuarios']),'pares_objetivo':sum(map(len,e['relevantes'].values())),
                'candidatos':sum(map(len,e['candidatos'].values()))}
        assert actual==plan['esperados_estructurales'][n]
        for u in e['usuarios']:
            assert set(e['candidatos'][u])==set(catalogo)-set(e['contexto'][u])
            assert not set(e['contexto'][u])&set(e['relevantes'][u])
            assert set(e['relevantes'][u])<=set(e['candidatos'][u])
            assert all((u,g) not in pares for g in e['relevantes'][u])
            if n=='cold_test':assert u not in users_train and not e['contexto'][u]
            else:assert set(e['contexto'][u])=={g for user,g in pares if user==u}
        poblaciones[n]={**actual,'histograma_relevantes':dict(sorted(Counter(map(len,e['relevantes'].values())).items())),
            'histograma_candidatos':dict(sorted(Counter(map(len,e['candidatos'].values())).items())),
            'histograma_contexto':dict(sorted(Counter(map(len,e['contexto'].values())).items()))}
    resultados={};trazas=[];predicciones={}
    for n in nombres:
        rel=SALIDA+'/'+n+'.json';r=leer(rel);predicciones[n]=r
        cohorte='warm_test' if n.startswith('warm_') else 'cold_test';e=c[cohorte]
        assert set(r['scores'])==set(r['rankings'])==set(e['usuarios'])
        for u in e['usuarios']:
            values=r['scores'][u]
            assert set(values)==set(e['candidatos'][u])
            assert all(not isinstance(v,(bool,str)) and math.isfinite(v) for v in values.values())
            assert r['rankings'][u]==sorted(values,key=lambda g:(-values[g],g))
        assert r['evaluacion']['cohorte']==cohorte and r['evaluacion']['protocolo_sha256']==plan['protocolo_sha256']
        assert r['evaluacion']['usuarios_congelados']==len(e['usuarios'])
        guardadas={(row['UserID'],row['K']):row for row in r['evaluacion']['por_usuario']}
        assert len(guardadas)==2*len(e['usuarios']) and set(r['evaluacion']['metricas_por_K'])=={'1','2'}
        ms={}
        for k in [1,2]:
            manual,filas=calcular_manual(e,r['rankings'],k,catalogo);ms[str(k)]=manual
            assert all(iguales(v,r['evaluacion']['metricas_por_K'][str(k)][key]) for key,v in manual.items())
            for row in filas:
                almacenada=guardadas[row['UserID'],k]
                assert all(iguales(row[key],almacenada[key]) if key in ['precision','recall','ndcg'] else row[key]==almacenada[key] for key in row)
        resultados[n]={'cohorte':cohorte,'metricas':ms,'usuarios_descartados':0,
                       'respaldo':r.get('respaldo',{'politica':'uniforme_no_es_respaldo_de_modelo'})}
        if n.startswith('warm_red_'):
            s=int(n[-2:]);modelo=plan['semillas_neuronales'][s]['checkpoint'];identidad=plan['semillas_neuronales'][s]['identidad']
        elif n=='cold_uniforme':
            s=plan['semilla_uniforme'];modelo='src/m3/cold.py';identidad='uniforme_20261130'
            assert r['semilla']==s
        else:
            s=None;modelo=plan['modelos_json']['item_knn' if n.endswith('item_knn') else 'popularidad'];identidad='modelo_json_guardado'
        trazas.append({'resultado':rel,'sha256_resultado':manifest['archivos_sha256'][n+'.json'],
            'modelo_o_algoritmo':modelo,'sha256_modelo_o_algoritmo':plan['archivos_sha256'][modelo],
            'semilla':s,'identidad':identidad,'plan_sha256':SHA_PLAN})
    resumen=leer(SALIDA+'/resumen_warm_semillas.json')
    assert resumen['ddof']==1 and resumen['representante']==0 and not resumen['seleccion_de_semilla_por_prueba']
    for k in ['1','2']:
        for m in ['precision','recall','ndcg','cobertura_catalogo']:
            vals=[resultados[f'warm_red_s{s:02d}']['metricas'][k][m] for s in range(30)]
            media=math.fsum(vals)/30;desv=math.sqrt(math.fsum((v-media)**2 for v in vals)/29)
            z=resumen['metricas'][k][m]
            assert z['n']==30 and all(iguales(z[key],v) for key,v in [('media',media),('desviacion_muestral',desv),('minimo',min(vals)),('maximo',max(vals))])
    assert resumen['representante_metricas']==predicciones['warm_red_s00']['evaluacion']['metricas_por_K']
    aliases=leer(SALIDA+'/cold_aliases_sin_metricas_duplicadas.json')
    assert set(aliases)=={'item_knn'}|{f'red_s{s:02d}' for s in range(30)}
    pop=leer(plan['modelos_json']['popularidad']);entradas=leer('models/neuronal_v1/entradas.json')
    freqs=dict(zip(pop['grupos'],pop['frecuencias']))
    assert freqs==dict(zip(entradas['grupos'],entradas['frecuencias']))
    for u in c['cold_test']['usuarios']:
        assert u not in entradas['usuarios']
        assert predicciones['cold_popularidad']['scores'][u]=={g:freqs[g] for g in c['cold_test']['candidatos'][u]}
    for n,a in aliases.items():
        motivo='sin_contexto' if n=='item_knn' else 'usuario_sin_embedding'
        assert a['equivalente_a']=='popularidad' and set(a['motivos_por_usuario'])==set(c['cold_test']['usuarios'])
        assert set(a['motivos_por_usuario'].values())=={motivo}
        assert a['respaldo']['usuarios_respaldo']==a['respaldo']['usuarios_totales']==64 and a['respaldo']['tasa']==1
    comparacion=leer(SALIDA+'/comparacion.json')
    assert comparacion['plan_sha256']==SHA_PLAN and not comparacion['reajuste'] and not comparacion['seleccion_con_prueba'] and not comparacion['warm_cold_agregados']
    assert comparacion['red_30']==resumen and comparacion['cold_principal_fijada_en_dev']==plan['estrategia_cold_principal']=='popularidad'
    for n in ['popularidad','item_knn']:assert comparacion['warm'][n]==predicciones['warm_'+n]['evaluacion']['metricas_por_K']
    for n in ['popularidad','uniforme']:assert comparacion['cold'][n]==predicciones['cold_'+n]['evaluacion']['metricas_por_K']
    reporte={'estado':'completo_verificado','plan_sha256':SHA_PLAN,'archivos_congelados_verificados':117,
        'evaluaciones_warm':32,'evaluaciones_cold':2,'semillas_finales':list(range(30)),'representante':0,
        'poblaciones':poblaciones,'usuarios_warm_reales':86,'usuarios_cold_reales':64,
        'semillas_no_son_muestras_de_usuarios':True,'scores_finitos_rankings_candidatos_desempates':True,
        'usuarios_descartados_por_modelo':0,'metricas_por_usuario_y_agregadas_independientes':True,
        'resumen_ddof1_reconciliado':True,'aliases_cold':31,'resultados':resultados,'trazabilidad':trazas,
        'tiempos_por_modelo':'No registrados por runner congelado; no se repite para medirlos.',
        'reajuste':False,'seleccion_por_prueba':False}
    conservar(VERIFICACION+'/verificacion_independiente.json',reporte)
    return reporte


if __name__=='__main__':
    r=verificar();print(json.dumps({k:v for k,v in r.items() if k not in ['resultados','trazabilidad']},ensure_ascii=True,indent=2))
