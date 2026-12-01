"""Instalar y comprobar recepción local, sin red, entrenamiento o evaluación final.

Requiere dependencias CPU instaladas y ocho recursos M3 locales exactos.
La rueda y los recursos recibidos permanecen en .runtime-integracion (ignorado).
"""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from time import perf_counter
import tomllib
import zipfile

ROOT=Path(__file__).resolve().parents[2]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def auditar_m1():
    base=ROOT/'modulo1'
    archivos={
        'pronosticos':'resultados/prueba/predicciones_prueba.csv.gz',
        'banda':'resultados/prueba/predicciones_p90_prueba.csv.gz',
        'catalogo':'data/processed/rutas_seleccionadas_propuesta.csv',
        'operacion':'configs/operacion.json','handoff':'HANDOFF_APP_M1.md'}
    resultado={'api_publica_presente':(base/'api.py').is_file(),
               'pagina_propia_localizada':False,'logica_operativa':'src/m1/operacion.py: parametros, dimensionar, resumen, plantilla',
               'flujo_completo_en_app':False,'archivos':{}}
    for rol,rel in archivos.items():
        p=base/rel;info={'archivo':rel,'presente':p.is_file()}
        if p.is_file():
            info.update(bytes=p.stat().st_size,sha256=sha(p))
            if rol in {'pronosticos','banda','catalogo'}:
                opener=gzip.open if p.suffix=='.gz' else open
                with opener(p,'rt',encoding='utf-8-sig',newline='') as f:
                    reader=csv.DictReader(f);info['columnas']=reader.fieldnames
                    n=0;fechas=set();rutas=set();modelos=Counter()
                    for row in reader:
                        n+=1
                        if 'fecha' in row:fechas.add(row['fecha'])
                        if 'ruta' in row:rutas.add(row['ruta'])
                        elif 'origen' in row and 'destino' in row:rutas.add(row['origen']+'-'+row['destino'])
                        if 'modelo' in row:modelos[row['modelo']]+=1
                    info.update(filas=n,rutas_distintas=len(rutas))
                    if fechas:info['fechas']=[min(fechas),max(fechas)]
                    if modelos:info['filas_por_modelo']=dict(modelos)
            elif rol=='operacion':
                cfg=json.loads(p.read_bytes());info['claves_operacion']=list(cfg.get('operacion',{}))
        resultado['archivos'][rol]=info
    return resultado


def comprobar(origen_m3):
    runtime=ROOT/'.runtime-integracion/recepcion_v1';runtime.mkdir(parents=True,exist_ok=True)
    intento=1
    while (runtime/f'intento_{intento:03d}').exists():intento+=1
    runtime=runtime/f'intento_{intento:03d}';runtime.mkdir()
    externo=runtime/'externo';externo.mkdir()
    instalacion=runtime/'instalacion';ruedas=runtime/'ruedas'
    report={'estado':'en_curso','metodo':'Mismo equipo, rueda instalada fuera de raíz y dependencias CPU existentes',
            'entrenamiento':False,'evaluacion_final':False,'descarga_datos_o_pesos':False,
            'otra_maquina':False,'navegador_manual':'Registro separado; AppTest no equivale a inspección visual',
            'pasos':[],'M1':auditar_m1()}
    env=os.environ.copy();env.pop('PYTHONPATH',None)
    env.update(PYTHONDONTWRITEBYTECODE='1',MPLCONFIGDIR=str(runtime/'matplotlib'),TORCH_HOME=str(runtime/'torch'))
    env['M3_RECURSOS_PRUEBA']=str(Path(origen_m3).absolute()) # Solo test dev opcional, nunca API.
    def ejecutar(nombre,args,cwd=externo):
        t=perf_counter()
        r=subprocess.run([sys.executable,'-B','-X','utf8',*args],cwd=cwd,env=env,capture_output=True,text=True,encoding='utf-8')
        log=r.stdout+r.stderr;(runtime/(nombre+'.log')).write_text(log,encoding='utf-8')
        step={'nombre':nombre,'codigo_salida':r.returncode,'duracion_s':perf_counter()-t}
        m=re.search(r'Ran (\d+) tests?',log)
        if m:step['pruebas']=int(m.group(1))
        m=re.search(r'OK \(skipped=(\d+)\)',log)
        step['omitidas']=int(m.group(1)) if m else 0
        report['pasos'].append(step)
        if r.returncode:raise RuntimeError('Falló '+nombre+'; conservar y revisar su log local.')
        return r.stdout
    try:
        ejecutar('pip_check',['-m','pip','check'])
        # Construcción limpia sin borrar el build anterior ni recorrer datos.
        # Copiar únicamente los .py de los paquetes declarados y package-data
        # explícito: un build/lib antiguo no puede suplir recursos del checkout.
        fuente=runtime/'fuente';fuente.mkdir()
        shutil.copyfile(ROOT/'pyproject.toml',fuente/'pyproject.toml')
        setup=tomllib.loads((ROOT/'pyproject.toml').read_text(encoding='utf-8'))['tool']['setuptools']
        for paquete in setup['packages']:
            rel=Path(*paquete.split('.'));(fuente/rel).mkdir(parents=True,exist_ok=True)
            for p in (ROOT/rel).glob('*.py'):
                shutil.copyfile(p,fuente/rel/p.name)
        for paquete,nombres in setup.get('package-data',{}).items():
            for nombre in nombres:
                if any(c in nombre for c in '*?['):raise ValueError('Revisar package-data sin patrones amplios.')
                rel=Path(*paquete.split('.'))/nombre;dest=fuente/rel
                dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,dest)
        ejecutar('rueda',['-m','pip','--isolated','wheel','--no-deps','--no-build-isolation','--no-index',str(fuente),'-w',str(ruedas)])
        wheel=next(ruedas.glob('*.whl'))
        with zipfile.ZipFile(wheel) as z:
            miembros=z.namelist()
            if z.read('modulo3/serving/manifiesto.json')!=(ROOT/'modulo3/serving/manifiesto.json').read_bytes():
                raise ValueError('El manifiesto de la rueda difiere del checkout; conservar sin recibir recursos.')
            if any(n.startswith('modulo3/') and any(part in n for part in ['/data/','/models/','/resultados/','usuarios.json']) for n in miembros):
                raise ValueError('La rueda incluye recursos M3 no autorizados para esta entrega.')
        report['rueda']={'bytes':wheel.stat().st_size,'sha256':sha(wheel),'miembros':len(miembros),'recursos_M3_incluidos':False}
        ejecutar('instalacion',['-m','pip','--isolated','install','--no-deps','--no-index','--target',str(instalacion),str(wheel)])
        env['PYTHONPATH']=str(instalacion)
        ejecutar('importacion_y_ausencia_real_M3',['-c',
            'from pathlib import Path; import os,sys; from modulo3 import api; '
            'assert Path(api.__file__).is_relative_to(Path(os.environ["PYTHONPATH"])); '
            'assert "streamlit" not in sys.modules; assert "torch" not in sys.modules; '
            '\ntry: api.list_preferences()\nexcept api.ErrorM3 as e: '
            'assert e.codigo=="ARTEFACTO_AUSENTE"; print(str(e))\nelse: raise AssertionError("Se esperaban recursos ausentes")'])
        # B ya versionó estos dos recursos: solo se copian del checkout a la
        # instalación aislada, sin añadirlos a la rueda o generar nuevos modelos.
        b_files={}
        for rel in ['models/transfer_final.pt','resultados/evaluacion.json']:
            src=ROOT/'modulo2'/rel;dst=instalacion/'modulo2'/rel
            dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
            assert sha(src)==sha(dst)
            b_files[rel]={'bytes':src.stat().st_size,'sha256':sha(src)}
        report['M2']={'recursos_del_checkout':b_files,'entrada':'JPEG geométrico propio con EXIF6; no foto de conductor',
            'prueba':'Contrato/preprocesamiento/alerta/Grad-CAM/API real y página con bytes en memoria',
            'desempeno_predictivo_comprobado':False,'alineacion':'Dimensiones y equivalencia con imagen orientada; no validación semántica de atención'}
        ejecutar('cascaron_sin_M3',[str(ROOT/'tools/integracion/verificar_app.py')])
        ejecutar('recepcion_M3',[str(ROOT/'tools/integracion/recibir_recursos_m3.py'),
            '--origen',str(Path(origen_m3).absolute()),'--destino',str(instalacion/'modulo3')])
        mf=json.loads((ROOT/'modulo3/serving/manifiesto.json').read_bytes())
        report['M3']={'recursos_verificados':len(mf['archivos_sha256']),'manifiesto_sha256':sha(ROOT/'modulo3/serving/manifiesto.json'),
            'plan_sha256':mf['plan_origen_sha256'],'protocolo_sha256':mf['protocolo_sha256'],'representante':0,
            'recursos_publicados':False}
        for nombre,folder,patron in [
            ('recepcion_integridad','tools/integracion','test_recursos_m3.py'),
            ('API_M3','modulo3/tests','test_api.py'),('pagina_M3','modulo3/tests','test_pagina_m3.py'),
            ('M2_y_navegacion','tools/integracion','test_recepcion.py')]:
            ejecutar(nombre,['-m','unittest','discover','-s',str(ROOT/folder),'-p',patron,'-v'])
        ejecutar('cascaron_con_M3',[str(ROOT/'tools/integracion/verificar_app.py'),'--con-recursos'])
        report['estado']='completo'
    except Exception as exc:
        report['estado']='fallo';report['causa']=str(exc)
    (runtime/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'estado':report['estado'],'evidencia_local':str((runtime/'resultado.json').relative_to(ROOT)),
        'pasos':report['pasos'],'causa':report.get('causa')},ensure_ascii=False,indent=2))
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--origen-m3',required=True)
    resultado=comprobar(p.parse_args().origen_m3)
    sys.exit(resultado['estado']!='completo')
