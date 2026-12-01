"""Revisión de enlaces, tablas, citas y encuadres del informe web."""
from pathlib import Path
from html.parser import HTMLParser
import re,json,subprocess,hashlib

ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'docs/informe';SITE=HERE/'sitio'
class Document(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.images=[];self.parts=[];self.tags={};self.skip=0
        self.in_main=False;self.section='';self.outside_ia=[];self.ia_sections={'uso-ia':[],'caceria':[]}
    def handle_starttag(self,t,a):
        d=dict(a);self.tags[t]=self.tags.get(t,0)+1
        if t=='main':self.in_main=True
        if t=='h1' and self.in_main:self.section=d.get('id','')
        if 'id' in d:self.ids.append(d['id'])
        if t=='a':self.links.append(d.get('href',''))
        if t=='img':self.images.append(d.get('src',''))
        if t in ('style','script'):self.skip+=1
    def handle_endtag(self,t):
        if t in ('style','script'):self.skip-=1
        if t=='main':self.in_main=False
    def handle_data(self,s):
        if not self.skip:
            self.parts.append(s)
            if self.in_main:
                if self.section in self.ia_sections:self.ia_sections[self.section].append(s)
                else:self.outside_ia.append(s)

def tables(s):return re.findall(r'(?m)^\|[^\n]+\n\|[-| :]+\n(?:\|[^\n]+\n)+',s)
def numbers(s):return re.findall(r'(?<![A-Za-z_])[-−+]?\d+(?:[.,]\d+)*(?:%|\s*%)?',s)

def main():
    import sys
    d=Document();html=(SITE/'index.html').read_text(encoding='utf-8');d.feed(html)
    visible=' '.join(d.parts)
    bad=re.findall(r'\bpendiente\w*|inteligencia\s+artificial|\bIA\b|ChatGPT|Claude|persona\s+[ABC]|fuente local|por confirmar|revisión de su autor',' '.join(d.outside_ia),re.I)
    assert not bad,bad
    assert all(len(' '.join(parts))>500 for parts in d.ia_sections.values()),'Secciones de IA ausentes o vacías'
    assert '#uso-ia' in d.links and '#caceria' in d.links
    assert len(d.ids)==len(set(d.ids)),[i for i in d.ids if d.ids.count(i)>1]
    missing=[x for x in d.links if x.startswith('#') and x[1:] not in d.ids]
    assert not missing,missing
    invalid=[x for x in d.links if x and not x.startswith(('#','https://','http://','mailto:'))]
    assert not invalid,invalid
    assert all(x.startswith('data:image/') for x in d.images)
    assert 'citation-not-found' not in html
    assert len(re.findall('class="citation"',html))>30
    if '--solo-sitio' in sys.argv:
        manifest=json.loads((HERE/'revision_contenido.json').read_text(encoding='utf-8'))
        assert hashlib.sha256((SITE/'index.html').read_bytes()).hexdigest()==manifest['sha256']
        assert d.tags.get('table')==manifest['tablas'] and len(d.images)==manifest['figuras']
        print('Sitio estático verificado: referencias, anclajes, recursos y huella coinciden.');return
    revised=(HERE/'fuentes/05_recomendacion.md').read_text(encoding='utf-8')
    baseline=json.loads((HERE/'base_verificacion_m3.json').read_text(encoding='utf-8'))
    before=baseline['tablas_numericas'];after=tables(revised)
    assert len(before)==len(after)==12
    for i,(aa,b) in enumerate(zip(before,after)):
        bb=[line.split('|')[1:-1] for line in b.splitlines()[2:]]
        assert len(aa)==len(bb),(i,len(aa),len(bb))
        for j,(ra,rb) in enumerate(zip(aa,bb)):
            assert len(ra)==len(rb)
            for k,(ca,cb) in enumerate(zip(ra,rb)):
                # Media30/representante0 y espacios son nombres, no métricas.
                if ca is not None:
                    assert ca.strip()==cb.strip(),(i,j,k,ca,cb)
    count_before=baseline['palabras_fuente_original'];count_after=len(re.findall(r'\b\w+\b',revised))
    report={'tablas':d.tags.get('table',0),'figuras':len(d.images),'referencias':sum(i.startswith('ref-') for i in d.ids),
            'enlaces_internos':sum(x.startswith('#') for x in d.links),'enlaces_rotos':missing,'rutas_locales_publicadas':invalid,
            'marcadores_o_alusiones_ia_fuera_de_sus_secciones':bad,'secciones_ia_restauradas':list(d.ia_sections),'tablas_M3_con_valores_conservados':12,
            'palabras_M3_antes':count_before,'palabras_M3_despues':count_after,'html_autocontenido':True,
            'sha256':hashlib.sha256((SITE/'index.html').read_bytes()).hexdigest()}
    (HERE/'revision_contenido.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
