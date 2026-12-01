"""Controles documentales del informe completo; no carga modelos ni evalúa prueba."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
import collections
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'docs/reporte_final'


class Scan(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.images=0;self.math=0;self.tables=0;self.h1=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a':self.links.append(a.get('href',''))
        if tag=='img':self.images+=1;assert a.get('src','').startswith('data:image/')
        if tag=='math':self.math+=1
        if tag=='table':self.tables+=1
        if tag=='h1':self.h1+=1


def main():
    html=(HERE/'reporte_final.html').read_text(encoding='utf-8');md=(HERE/'_salida/ensamblado.md').read_text(encoding='utf-8')
    s=Scan();s.feed(html)
    duplicates=[k for k,v in collections.Counter(s.ids).items() if v>1];assert not duplicates,duplicates
    broken=[]
    for link in s.links:
        if link.startswith('#'):
            if unquote(link[1:]) not in s.ids:broken.append(link)
        elif link and not link.startswith(('https:','http:','mailto:')):
            if not (HERE/unquote(link.split('#')[0])).exists():broken.append(link)
    assert not broken,broken[:20]
    assert s.images==48 and s.math>200 and s.tables>45,(s.images,s.math,s.tables)
    captions=re.findall(r'(?:\*\*Tabla |: Tabla )([A-Z0-9-]+[ab]?)\.',md)
    assert len(captions)==len(set(captions))==s.tables
    assert len(re.findall(r'^# (?:[1-9]|1[0-2])\. ',md,re.M))==12
    assert all(f'{i}. ' in md for i in range(1,13))
    assert md.count('{#matematica-comun}')==1 and md.count('{#etica-integrada}')==1
    assert md.count('{#seccion-m1}')==1 and md.count('{#seccion-m2}')==1 and md.count('{#seccion-m3}')==1
    cases=(HERE/'insumos_locales/base_c/insumos_locales/cinco_casos.md').read_text(encoding='utf-8')
    assert len(re.findall(r'^## ',cases,re.M))>=5
    assert not re.search(r'citation-not-found|\{\{<|@(?:fig|tbl)-',html)
    bib=(HERE/'referencias.bib').read_text(encoding='utf-8');keys=re.findall(r'^@\w+\{([^,]+),',bib,re.M)
    cites=set(re.findall(r'(?<!\w)@([a-z][a-z0-9_]+)',md));assert len(keys)==len(set(keys))==38 and set(keys)==cites
    result={'fecha':'2026-12-01','estado':'controles_editoriales_aprobados','imagenes':s.images,'tablas':s.tables,'MathML':s.math,
            'referencias':38,'enlaces_rotos':broken,'anchors_duplicados':duplicates,'cinco_fichas_locales':True,
            'matematica_etica_comunes_una_vez':True,'HTML_sha256':hashlib.sha256((HERE/'reporte_final.html').read_bytes()).hexdigest(),
            'cientificamente_aprobado':False,'publicado':False,'entrenamiento':False,'evaluacion':False}
    (HERE/'verificacion_documental.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
