"""Compila el informe editorial estático con citas APA, sin ejecutar modelos."""
from pathlib import Path
import argparse,json,re,subprocess,hashlib,shutil

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'docs/informe';SRC=HERE/'fuentes';SITE=HERE/'sitio'

def words(text):
    out=[]
    for i,part in enumerate(text.split(' ')):
        if i:out.append({'t':'Space'})
        if part:out.append({'t':'Str','c':part})
    return out

def flat(node):
    if isinstance(node,list):return ''.join(flat(x) for x in node)
    if not isinstance(node,dict):return ''
    t=node.get('t');c=node.get('c')
    if t=='Str':return c
    if t in ('Space','SoftBreak','LineBreak'):return ' '
    if t in ('Code','Math'):return c[-1]
    if t in ('Link','Image'):return flat(c[1])
    if t in ('Strong','Emph','Plain','Para','Span'):return flat(c[-1] if t=='Span' else c)
    return ''

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--pandoc',type=Path,required=True);a=ap.parse_args()
    exe=str(a.pandoc.resolve())
    paths=sorted(p for p in SRC.glob('*.md') if p.name[:2].isdigit() and int(p.name[:2])<=8)
    assert len(paths)==8,len(paths)
    paths += [SRC/'09_uso_ia.md',SRC/'10_caceria.md']
    assert all(p.is_file() for p in paths)
    text='\n\n'.join(p.read_text(encoding='utf-8') for p in paths)
    text=re.sub(r'(?m)^Fuente Tablas? ([^:\n]+):',r'*Nota.* Fuente de las tablas \1:',text)
    text+='\n\n# Referencias {#bibliografia}\n\n::: {#refs}\n:::\n\n'+(SRC/'09_anexo.md').read_text(encoding='utf-8')
    # Los identificadores de imágenes y tablas pasan a sus elementos semánticos.
    text=re.sub(r'<span id="(?:tbl|fig)-[^" ]+"></span>\s*','',text)
    proc=subprocess.run([exe,'--from=markdown+tex_math_dollars+pipe_tables+fenced_divs+table_captions','--to=json'],input=text,capture_output=True,text=True,encoding='utf-8',check=True)
    doc=json.loads(proc.stdout);blocks=doc['blocks'];result=[];mapping={};counts={'Tabla':0,'Figura':0};captions=[]
    def caption(s,kind):
        match=re.match(r'^'+kind+r'\s+([A-Z0-9]+(?:-[A-Z0-9]+)+[a-z]?)\.?\s*(.*)$',s)
        assert match,(kind,s[:100])
        old,title=match.groups();title=title.strip()
        title,sep,note=title.partition('Fuente:')
        if not sep and 'Fuente ' in title:title,sep,note=title.partition('Fuente ')
        title=title.strip().rstrip('.')
        assert old not in mapping,old
        counts[kind]+=1;number=counts[kind];mapping[old]=str(number)
        return old,title,note.strip(),[{'t':'Plain','c':[{'t':'Strong','c':words(f'{kind} {number}')},{'t':'LineBreak'},{'t':'Emph','c':words(title)}]}]
    i=0
    while i<len(blocks):
        b=blocks[i]
        if b['t']=='Table':
            native=flat(b['c'][1][1])
            if native.startswith('Tabla '):s=native
            else:
                assert result and result[-1]['t']=='Para' and flat(result[-1]['c']).startswith('Tabla '),(i,flat(result[-1])[:120])
                s=flat(result.pop()['c'])
            old,title,note,cap=caption(s,'Tabla');b['c'][0][0]='tbl-'+old.lower();b['c'][1]=[None,cap]
            result.append(b)
            if note:result.append({'t':'Para','c':[{'t':'Emph','c':words('Nota.')},{'t':'Space'},*words(note)]})
            captions.append({'tipo':'tabla','original':old,'numero':counts['Tabla'],'titulo':title})
        elif b['t']=='Figure':
            assert i+1<len(blocks) and blocks[i+1]['t']=='Para' and flat(blocks[i+1]['c']).startswith('Figura '),(i,flat(b))
            s=flat(blocks[i+1]['c']);i+=1
            old,title,note,cap=caption(s,'Figura');b['c'][0][0]='fig-'+old.lower();b['c'][1]=[None,cap]
            result.append(b)
            if note:result.append({'t':'Para','c':[{'t':'Emph','c':words('Nota.')},{'t':'Space'},*words(note)]})
            captions.append({'tipo':'figura','original':old,'numero':counts['Figura'],'titulo':title})
        else:result.append(b)
        i+=1
    doc['blocks']=result
    # Números en referencias internas y notas; conserva los IDs de anclaje estables.
    keys=sorted(mapping,key=len,reverse=True)
    pattern=re.compile('|'.join(map(re.escape,keys)))
    def visit(node):
        if isinstance(node,dict):
            if node.get('t')=='Str':
                s=node['c']
                s=s.replace('M3-T03a/b',mapping['M3-T03a']+' y '+mapping['M3-T03b'])
                s=s.replace('M3-T09/10',mapping['M3-T09']+' y '+mapping['M3-T10'])
                node['c']=pattern.sub(lambda m:mapping[m[0]],s)
            else:
                for value in node.values():visit(value)
        elif isinstance(node,list):
            for value in node:visit(value)
    visit(doc)
    doc['meta']={'lang':{'t':'MetaString','c':'es-ES'},'link-citations':{'t':'MetaBool','c':True}}
    tmp=ROOT/'tmp/revision_informe';tmp.mkdir(parents=True,exist_ok=True)
    (tmp/'informe.json').write_text(json.dumps(doc,ensure_ascii=False),encoding='utf-8',newline='\n')
    SITE.mkdir(parents=True,exist_ok=True)
    cmd=[exe,str(tmp/'informe.json'),'--from=json','--to=html5','--standalone','--toc','--toc-depth=2','--math-method=mathml','--embed-resources','--resource-path='+str(SITE),'--citeproc','--bibliography='+str(SRC/'referencias.bib'),'--csl='+str(HERE/'estilos/apa.csl'),'--template='+str(HERE/'plantilla.html'),'--css='+str(HERE/'apa.css'),'--metadata=lang:es-ES','--metadata=link-citations:true','--output='+str(SITE/'index.html')]
    compiled=subprocess.run(cmd,cwd=SITE,capture_output=True,text=True,encoding='utf-8')
    (tmp/'pandoc.stderr.txt').write_text(compiled.stderr,encoding='utf-8',newline='\n')
    assert compiled.returncode==0 and not compiled.stderr.strip(),compiled.stderr
    html=(SITE/'index.html').read_text(encoding='utf-8')
    html=html.replace('<img ','<img loading="lazy" decoding="async" ')
    html=re.sub(r'<div class="csl-entry"([^>]*)>',r'<div class="csl-entry"\1>',html)
    (SITE/'index.html').write_text(html,encoding='utf-8',newline='\n')
    # El punto de entrada anterior abre la misma edición, no una copia diferente.
    previous=ROOT/'docs/reporte_final/reporte_final.html'
    previous.parent.mkdir(parents=True,exist_ok=True)
    backup=tmp/'reporte_anterior.html'
    if previous.exists() and not backup.exists():shutil.copy2(previous,backup)
    shutil.copy2(SITE/'index.html',previous)
    (SITE/'.nojekyll').write_text('',encoding='utf-8',newline='\n')
    manifest={'tablas':counts['Tabla'],'figuras':counts['Figura'],'numeracion':captions,'sha256_html':hashlib.sha256((SITE/'index.html').read_bytes()).hexdigest(),'fuentes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'experimentos_ejecutados':False}
    (HERE/'verificacion_editorial.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in manifest.items() if k in ['tablas','figuras','sha256_html','experimentos_ejecutados']},ensure_ascii=False))

if __name__=='__main__':main()
