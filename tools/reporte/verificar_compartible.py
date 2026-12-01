"""Controles del paquete documental para revisión; no ejecuta ciencia."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
import collections,hashlib,json,re

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'docs/reporte_compartible'


class Scan(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.images=[];self.tables=0;self.math=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if tag=='img':self.images.append(a.get('src',''))
        if tag=='table':self.tables+=1
        if tag=='math':self.math+=1


def main():
    md=(HERE/'_salida/ensamblado.md').read_text(encoding='utf-8')
    html=(HERE/'reporte.html').read_text(encoding='utf-8')
    bib=(HERE/'referencias.bib').read_text(encoding='utf-8')
    manifest=json.loads((HERE/'manifiesto_contenidos.json').read_text(encoding='utf-8'))
    keys=re.findall(r'^@\w+\{([^,]+),',bib,re.M)
    cites=set(re.findall(r'(?<!\w)@([a-z][a-z0-9_]+)',md))
    assert len(keys)==len(set(keys))==38 and set(keys)==cites
    s=Scan();s.feed(html)
    assert not [k for k,v in collections.Counter(s.ids).items() if v>1]
    broken=[]
    for link in s.links:
        if link.startswith('#') and unquote(link[1:]) not in s.ids:broken.append(link)
        elif link and not link.startswith('#') and not re.match(r'^[a-zA-Z]+:',link):
            if not (HERE/unquote(link.split('#')[0])).is_file():broken.append(link)
    assert not broken,broken
    included=[f for f in manifest['figuras'] if f['estado']=='incluido_para_revision']
    excluded=[f for f in manifest['figuras'] if f['estado']=='excluido']
    assert len(included)==len(s.images)==41 and len(excluded)==7
    assert all(i.startswith('data:image/') for i in s.images)
    assert {p.name for p in (HERE/'figuras').iterdir()}=={f['archivo'] for f in included}
    for f in included:assert hashlib.sha256((HERE/'figuras'/f['archivo']).read_bytes()).hexdigest()==f['sha256']
    tables=re.findall(r'(?:\*\*Tabla |: Tabla )([A-Z0-9-]+[ab]?)\.',md)
    figures=re.findall(r'\*\*Figura ([A-Z0-9-]+)\.',md)
    # No se ensamblan CTL, inventario IA privado, AUD/BIB ni cinco tablas por perfil.
    expected={'COM-T01','COM-T02',*[f'M1-T{i:02}' for i in range(1,20)],
              *[f'M2-T{i:02}' for i in range(1,6)],'M3-T01','M3-T02','M3-T03a','M3-T03b',
              *[f'M3-T{i:02}' for i in range(4,12)],'IA-T01','IA-T02','IA-T03'}
    assert set(tables)==expected and len(tables)==len(set(tables))==s.tables==41,(tables,s.tables)
    assert len(figures)==len(set(figures))==48
    assert len(re.findall(r'<td>respaldado</td>',html))==8
    assert len(re.findall(r'<td>evidencia incompleta</td>',html))==10
    assert len(re.findall(r'<td>verificación sin hallazgo</td>',html))==1
    assert manifest['M1_marcadores_pendientes']==[]
    assert '[PENDIENTE A:' not in md and '⟨GRU' not in md
    assert not re.search(r'[A-Za-z]:[\\/]Users[\\/]|file://|(?:perfil|usuario)\s+(?:102|123|132|252|101)\b',html,re.I)
    assert not re.search(r'citation-not-found|\{\{<|@tbl-|@fig-',html)
    assert s.math>100
    assert not list(HERE.glob('*.pt')) and not list(HERE.glob('*.csv'))
    assert manifest['publicado'] is False and manifest['permiso_redistribucion_confirmado'] is False
    result={'fecha':'2026-12-01','estado':'controles_documentales_aprobados','referencias':38,'figuras_incluidas':41,
            'figuras_excluidas':7,'captions_figuras':48,'tablas':s.tables,'MathML':s.math,'enlaces_rotos':broken,
            'rutas_personales_o_IDs_casos_detectados':False,'M1_marcadores_antiguos':0,
            'caceria':manifest['caceria_local'],'revision_visual':'registro separado; no validación científica',
            'permiso_publicacion':'pendiente','html_sha256':hashlib.sha256((HERE/'reporte.html').read_bytes()).hexdigest(),
            'entrenamiento_evaluacion':False}
    (HERE/'verificacion_documental.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
