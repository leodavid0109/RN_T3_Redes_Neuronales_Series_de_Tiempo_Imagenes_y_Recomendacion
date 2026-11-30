"""Controles de 39 corridas/checkpoints propios; sin entrenar ni evaluar prueba."""
from pathlib import Path
import hashlib
import json
import math
import sys
from unittest.mock import patch

import torch

MODULO=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(MODULO/'src'))
from m3.experimento_neuronal import preparar,leer,cargar_checkpoint,evaluar_red,seleccion_actual
from m3.datos import inventario,json_bytes
from m3.particiones import huella


if __name__=='__main__':
    cfg,p,e,meta=preparar(); sel,seleccion_sha=seleccion_actual(cfg,meta)
    resumen=leer(cfg['resultados']+'/resumen.json')
    manifest=leer(cfg['modelos']+'/manifiesto_final.json')
    assert manifest['seleccion_sha256']==seleccion_sha
    for rel,h in manifest['sha256_archivos'].items(): assert huella(inventario.ruta_local(rel).read_bytes())==h
    originales=json.loads(inventario.ruta_local('.runtime_eda/neuronal/antes.json').read_bytes()) if inventario.ruta_local('.runtime_eda/neuronal/antes.json').exists() else None
    if originales:
        ROOT=MODULO.parent
        assert all(huella((ROOT/rel).read_bytes())==h for rel,h in originales['sha256'].items())
    resultados=[]; firmas_finales=set(); columnas=['precision','recall','ndcg','cobertura_catalogo']
    rutas=[cfg['resultados']+'/busqueda/'+c['id']+'/estado.json' for c in cfg['configuraciones']]
    rutas += [cfg['resultados']+'/ablacion/sin_contenido/estado.json']
    rutas += [cfg['resultados']+f'/semillas/s{n:02d}/estado.json' for n in range(30)]
    finales=[]; total_epocas=0; epocas_grad_positivo=0
    with patch('torch.optim.AdamW',side_effect=AssertionError('La verificación no debe entrenar')):
        for ruta in rutas:
            r=leer(ruta); assert r['estado']=='completo' and r['metadatos']==meta
            ident={k:r[k] for k in ['metadatos','fase','configuracion','semilla','usar_contenido','seleccion_sha256']}
            assert huella(json_bytes(ident))==r['identidad']
            assert huella(inventario.ruta_local(r['checkpoint']).read_bytes())==r['checkpoint_sha256']
            red,ck=cargar_checkpoint(r['checkpoint'],e,r['configuracion'],r['identidad'],r['usar_contenido'],cfg['entrenamiento']['embedding_init_std'])
            assert ck['semilla']==r['semilla'] and ck['epoca']==r['epoca_checkpoint']
            assert all(torch.isfinite(v).all() and v.device.type=='cpu' for v in red.state_dict().values())
            pred=evaluar_red(red,e,p); assert pred==r['prediccion_dev']
            curva=[json.loads(s) for s in inventario.ruta_local(r['curvas']).read_text(encoding='utf-8').splitlines()]
            assert [row['epoca'] for row in curva]==list(range(1,r['epocas']+1))
            best=max(row['metricas']['1']['ndcg'] for row in curva)
            assert r['epoca_checkpoint']==next(row['epoca'] for row in curva if row['metricas']['1']['ndcg']==best)
            if r['motivo_fin']=='paciencia': assert r['epocas']-r['epoca_checkpoint']==cfg['entrenamiento']['paciencia']
            assert all(math.isfinite(row[k]) for row in curva for k in ['loss_train','loss_dev','grad_norm'])
            total_epocas+=len(curva); epocas_grad_positivo+=sum(row['grad_norm']>0 for row in curva)
            # Métricas independientes: contar posiciones del objetivo único, sin usar el evaluador.
            primero=segundo=0; recomendados={1:set(),2:set()}
            contrato=p['contrato_dev']['cohortes']['warm_dev']
            for u in contrato['usuarios']:
                rank=pred['rankings'][u]; cs=contrato['candidatos'][u]
                assert len(rank)==len(set(rank)) and set(rank)==set(cs)
                assert rank==sorted(cs,key=lambda g:(-pred['scores'][u][g],g))
                objetivo,=contrato['relevantes'][u];pos=rank.index(objetivo)
                primero+=pos==0; segundo+=pos==1
                for k in [1,2]: recomendados[k].update(rank[:k])
            ev=pred['evaluacion']['metricas_por_K'];n=len(contrato['usuarios'])
            assert ev['1']['ndcg']==primero/n
            assert ev['2']['recall']==(primero+segundo)/n and ev['2']['precision']==(primero+segundo)/(2*n)
            assert math.isclose(ev['2']['ndcg'],(primero+segundo/math.log2(3))/n,rel_tol=1e-13)
            for k in [1,2]:
                assert ev[str(k)]['cobertura_catalogo']==len(recomendados[k])/5
                assert ev[str(k)]['usuarios_recall_ndcg']==86 and ev[str(k)]['usuarios_sin_relevantes']==0
            if r['fase']=='semillas':
                assert r['seleccion_sha256']==seleccion_sha and r['configuracion']==sel['configuracion'] and r['usar_contenido']
                dig=hashlib.sha256()
                for name,v in sorted(red.state_dict().items()):
                    dig.update(name.encode());dig.update(v.numpy().tobytes())
                firmas_finales.add(dig.hexdigest());finales.append(r)
            resultados.append({'fase':r['fase'],'semilla':r['semilla'],'checkpoint':r['checkpoint'],
                               'carga_cpu_reproduce':True,'epocas':len(curva),'epoca_checkpoint':r['epoca_checkpoint']})
    assert {r['semilla'] for r in finales}==set(range(30)) and len(finales)==30
    assert len(firmas_finales)==30
    for k in ['1','2']:
        for metric in columnas:
            vals=[r['prediccion_dev']['evaluacion']['metricas_por_K'][k][metric] for r in finales]
            mean=math.fsum(vals)/30;sd=math.sqrt(math.fsum((x-mean)**2 for x in vals)/29)
            esperado=resumen['metricas'][k][metric]
            assert math.isclose(mean,esperado['media'],abs_tol=1e-14)
            assert math.isclose(sd,esperado['desviacion_muestral'],abs_tol=1e-14)
            assert min(vals)==esperado['minimo'] and max(vals)==esperado['maximo']
    reporte={'cohorte':'warm_dev','entrenamiento':False,'corridas_completas':len(rutas),'checkpoints_cpu_verificados':len(rutas),
              'semillas_finales_distintas':30,'estados_pesos_finales_distintos':len(firmas_finales),
              'epocas_registradas':total_epocas,'epocas_con_gradiente_global_positivo':epocas_grad_positivo,
              'resumen_ddof1_reconciliado':True,'conteo_posiciones_independiente':True,
              'protegidos_sin_cambio':len(originales['sha256']) if originales else 'sin instantánea local previa',
              'seleccion_sha256':seleccion_sha,'resultados':resultados}
    escribir= inventario.ruta_local(cfg['resultados']+'/verificacion.json')
    escribir.write_bytes(json_bytes(reporte))
    print(json.dumps({k:v for k,v in reporte.items() if k!='resultados'},ensure_ascii=True,indent=2))
