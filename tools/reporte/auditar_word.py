"""Inventario OOXML y contraste documental; no ejecuta anexos ni modifica Word."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile

ROOT=Path(__file__).resolve().parents[2]
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm':'http://schemas.openxmlformats.org/officeDocument/2006/math'}


def inspect(path):
    with zipfile.ZipFile(path) as z:
        doc=ET.fromstring(z.read('word/document.xml'))
        paragraphs=[''.join(p.itertext()) for p in doc.findall('.//w:p',NS)]
        math=[''.join(p.itertext()) for p in doc.findall('.//m:oMath',NS)]
        media=[hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')]
    return {'archivo':path.name,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'parrafos':len(paragraphs),'ecuaciones_OMML':len(math),'tablas':len(doc.findall('.//w:tbl',NS)),
            'imagenes_paquete':len(media),'matematica_comun':any(p=='Fundamentación matemática común' for p in paragraphs),
            'marco_etico':any(p=='Marco ético' for p in paragraphs)},math,media


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--word-ampliado',type=Path,required=True);p.add_argument('--word-reducido',type=Path,required=True);a=p.parse_args()
    full,math1,imgs1=inspect(a.word_ampliado);short,math2,imgs2=inspect(a.word_reducido)
    remote=hashlib.sha256(subprocess.check_output(['git','show','1589543:docs/reporte/informe_modulo2.docx'],cwd=ROOT)).hexdigest()
    assert full['sha256']==remote and full['sha256']!=short['sha256']
    assert set(imgs1)==set(imgs2) and all(m in math1 for m in math2)
    raw=(ROOT/'docs/alucinaciones/modulo2.md').read_text(encoding='utf-8')
    fields={key:sorted(set(re.findall(r'\*\*([1-6])\.',body))) for key,body in re.findall(r'^## (H2-\d+)\.[^\n]+\n(.*?)(?=^## |\Z)',raw,re.M|re.S)}
    assert len(fields)==10 and all(v==list('123456') for v in fields.values())
    selection=json.loads((ROOT/'modulo3/models/neuronal_v1/seleccion_final.json').read_bytes());entries=json.loads((ROOT/'modulo3/models/neuronal_v1/entradas.json').read_bytes())
    assert len(entries['usuarios'])==514 and len(entries['grupos'])==5 and len(entries['columnas_contenido'])==5
    c=selection['configuracion'];assert c['embedding']==4 and c['oculta']==4 and c['dropout']==0
    assert 514*4+5*4+(13*4+4)+(4+1)==2137 and selection['loss']['denominador_train_teorico']==1104
    assert selection['semilla_representativa']==0 and selection['semillas_finales']==list(range(30))
    data={'fecha':'2026-12-01','Word':[full,short],'ampliado_igual_commit_1589543':True,'imagenes_mismas':True,
          'ecuaciones_reducido_contenidas':True,'fuentes_originales_modificadas':False,
          'B_candidatos_seis_rotulos':fields,'literalidad_B':'Prompts declarados editados; rótulos no prueban literalidad',
          'M3_contraste':{'arquitectura':'13→4→1','parametros':2137,'salida':'logit','dropout':0,'denominador_BCE':1104,'representante':0,'semillas':30},
          'M3_config_sha256':hashlib.sha256((ROOT/'modulo3/models/neuronal_v1/seleccion_final.json').read_bytes()).hexdigest(),
          'entrenamiento':False,'evaluacion':False}
    dest=ROOT/'docs/reporte_final/comparacion_word.json';dest.parent.mkdir(exist_ok=True);dest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data,ensure_ascii=False))


if __name__=='__main__':main()
