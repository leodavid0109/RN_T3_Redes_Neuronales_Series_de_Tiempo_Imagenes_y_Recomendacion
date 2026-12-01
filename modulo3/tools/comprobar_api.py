"""Comprobaciones funcionales M3 con train/dev y fixtures; sin experimentos."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT=Path(__file__).resolve().parents[2]


def comprobar(solo_api=False):
    pruebas=['test_api.py'] if solo_api else ['test_api.py','test_pagina_m3.py']
    resultados=[]
    for nombre in pruebas:
        args=[sys.executable,'-B','-X','utf8','-m','unittest','discover','-s','modulo3/tests','-p',nombre,'-v']
        t=perf_counter();r=subprocess.run(args,cwd=ROOT,text=True,encoding='utf-8',capture_output=True)
        resultados.append({'pruebas':nombre,'comando':args,'codigo_salida':r.returncode,
                           'duracion_s':perf_counter()-t,'stdout':r.stdout,'stderr':r.stderr})
    informe={'metodo':'unittest y Streamlit AppTest; no navegador ni otra máquina',
        'exito':all(r['codigo_salida']==0 for r in resultados),'solo_api':solo_api,
        'fuentes_funcionales':'train, tres casos warm-dev guardados y fixtures; sin evaluación final',
        'pruebas_previstas':11 if solo_api else 17,'resultados':resultados,
        'entrenamiento_o_reajuste':False,'evaluacion_prueba':False}
    out=ROOT/'modulo3/resultados/integracion_api_v1';out.mkdir(parents=True,exist_ok=True)
    archivo=out/('pruebas_solo_api.json' if solo_api else 'pruebas_funcionales.json')
    archivo.write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return informe


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--solo-api',action='store_true')
    r=comprobar(parser.parse_args().solo_api)
    print(json.dumps({k:v for k,v in r.items() if k!='resultados'},ensure_ascii=False,indent=2))
    sys.exit(0 if r['exito'] else 1)
