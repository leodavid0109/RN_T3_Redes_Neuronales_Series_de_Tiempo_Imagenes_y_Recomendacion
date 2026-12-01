"""Ensamblaje académico local desde fuentes documentales guardadas, sin ciencia."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from ampliar_modulos import ampliar
from fuentes_actuales import comun_actual, etica_actual

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT/'docs/reporte_final'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ensamblaje-local', type=Path, help='Solo para recibir los insumos C conservados anteriormente.')
    parser.add_argument('--pandoc', type=Path, required=True)
    args = parser.parse_args()
    HERE.mkdir(parents=True, exist_ok=True)
    base = HERE/'insumos_locales/base_c'
    inputs = []
    def record(p, use):
        inputs.append({'archivo':os.path.relpath(p,ROOT).replace('\\','/'), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest(), 'uso':use})
    if args.ensamblaje_local:
        old = args.ensamblaje_local.resolve()
        selected = ['secciones/02_m3.md','secciones/03_etica.md','secciones/04_ia.md','secciones/05_caceria.md',
                    'secciones/10_hallazgos_m3.md','insumos_locales/cinco_casos.md','trazabilidad_m3.json',
                    'inventario_ia.json','fuentes_documentales.json','referencias.bib','reporte.css','renderizar.py',
                    'estilos/apa.csl','estilos/locales-es-ES.xml','estilos/procedencia.json']
        selected += [str(p.relative_to(old)) for p in (old/'insumos_locales/caceria_v2').rglob('*') if p.is_file()]
        m3 = (old/'secciones/02_m3.md').read_text(encoding='utf-8')
        selected += re.findall(r'!\[[^\]]*\]\(([^)]+)\)', m3)
        for rel in sorted(set(selected)):
            src = old/rel
            if not src.is_file(): raise FileNotFoundError(f'Insumo documental C ausente: {rel}')
            dest = base/rel; dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src,dest);record(src,'recepción documental C, sin modificar origen')
        notebook=ROOT/'.runtime-integracion/respaldo-original-20261201/copia/modulo3/notebooks/01_eda_protocolo.ipynb'
        shutil.copyfile(notebook,HERE/'insumos_locales/01_eda_protocolo.ipynb');record(notebook,'notebook con salidas guardadas, no ejecutado')
    if not (base/'secciones/02_m3.md').is_file():
        raise FileNotFoundError('Recibir una vez el ensamblaje C con --ensamblaje-local; no reconstruir resultados.')
    def read(rel, origin=ROOT):
        p=origin/rel;record(p,'texto/resultado guardado');return p.read_text(encoding='utf-8-sig')
    def write(rel,text):
        p=HERE/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.rstrip()+'\n',encoding='utf-8')
    ab=HERE/'insumos_locales/ab';ab.mkdir(parents=True,exist_ok=True)
    def write_ab(rel,text):
        p=ab/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
    m1,m2,e1,e2,extension=ampliar(ab,ROOT,read,write_ab)
    for src in (ab/'insumos_locales/figuras').glob('*.png'):
        dest=HERE/'insumos_locales/figuras'/src.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
    assert not extension['marcadores_M1_pendientes']
    m3=read('secciones/02_m3.md',base)
    for rel in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',m3):
        src=base/rel;dest=HERE/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);record(src,'figura M3 guardada')
    # Todos los vínculos se resuelven desde esta ubicación canónica. Si el código
    # científico no está en main, se señala explícitamente el archivo local conservado.
    missing=[]
    def links(text, origin):
        def one(m):
            label,target=m.groups()
            if target.startswith(('http://','https://','#','mailto:')):return m.group(0)
            src=(origin/target).resolve()
            if src.is_relative_to(old_origin):
                canonical=base/src.relative_to(old_origin)
                if canonical.exists():src=canonical
            if '/modulo3/' in src.as_posix() and not src.exists():
                rel=src.as_posix().split('/modulo3/',1)[1]
                src=ROOT/'.runtime-integracion/respaldo-original-20261201/copia/modulo3'/rel
            if not src.exists():
                missing.append({'texto':label,'destino':target});return label+' (fuente local pendiente de localizar)'
            return '['+label+']('+os.path.relpath(src,HERE).replace('\\','/')+')'
        return re.sub(r'(?<!!)\[([^\]]+)\]\(([^)]+)\)',one,text)
    # Vínculos antiguos de C estaban escritos desde el worktree de reporte.
    old_origin=ROOT/'.runtime-integracion/reporte-local/docs/reporte_integrado'
    m3=links(m3,old_origin)
    ethics=etica_actual(ROOT,e1,e2,read('secciones/03_etica.md',base))
    shared=ROOT/'docs/reporte_compartible'
    ia=(shared/'secciones/06_ia.md').read_text(encoding='utf-8').replace('#alcance-compartible','#anexos-evidencias')
    hunt=(shared/'secciones/07_caceria.md').read_text(encoding='utf-8')
    hunt=hunt[:hunt.index('Alcance compartible:')]+('\nEsta versión local incluye los anexos B y la trazabilidad literal recuperada de tres incidencias M3. '
        'La existencia de seis rótulos no acredita literalidad ni resuelve los candidatos incompletos. '
        'M1 no recibió otra entrega después de su informe de cierre: A-1/A-2/A-4 continúan incompletos y A-3 es una verificación sin hallazgo.\n')
    sections={'02_comun.md':comun_actual(ROOT),'03_m1.md':m1,'04_m2.md':m2,'05_m3.md':m3,
              '07_etica.md':ethics,'08_ia.md':ia,'09_caceria.md':hunt}
    for name,text in sections.items():
        number=int(name[:2]);text=re.sub(r'^# ',f'# {number}. ',text,count=1)
        write('secciones_locales/'+name,text)
    cases=read('insumos_locales/cinco_casos.md',base)
    trace=read('secciones/10_hallazgos_m3.md',base)
    # Estos anexos son locales y no se preparan para distribución automática.
    annex='# 12. Anexos y evidencias {#anexos-evidencias}\n\n'
    annex+='Los documentos son evidencia de lectura: los prompts y comandos aquí citados no se ejecutan al renderizar.\n\n'
    cases=re.sub(r'^(#{1,4}) ',r'##\1 ',cases,flags=re.M)
    trace=re.sub(r'^(#{1,4}) ',r'##\1 ',trace,flags=re.M)
    annex+='## Cinco fichas M3\n\n'+cases+'\n\n'+links(trace,old_origin)
    for rel,label in [('docs/ia/prompts_modulo2.md','Anexo B: uso de IA de M2 (prompts editados)'),
                      ('docs/alucinaciones/modulo2.md','Anexo B: diez candidatos de cacería M2'),
                      ('docs/registro/registro_modulo2.md','Anexo B: bitácora M2 actual'),
                      ('modulo1/informe_cierre_modulo1.md','Anexo A: evidencia IA de M1')]:
        text=read(rel)
        if rel.startswith('modulo1/'):
            text=text[text.index('## 10.'):text.index('## 11.')]
        text=re.sub(r'^# ', '### ',text, flags=re.M)
        text=re.sub(r'@fig-m2-(\d+)',lambda m:f'[Figura M2-F{int(m[1]):02}](#fig-m2-f{int(m[1]):02})',text)
        annex+='\n\n## '+label+'\n\n'+links(text,(ROOT/rel).parent)
    annex+='\n\n## Originales Word y ecuaciones nativas\n\n'
    annex+='[Word Final de B, sin modificar](../reporte/informe_modulo2.docx). Conserva 112 ecuaciones OMML, 40 tablas y 18 imágenes de paquete. '
    annex+='El reducido recibido en Downloads conserva 33 ecuaciones, 38 tablas y las mismas 18 imágenes; véase la comparación. El anexo no duplica M2 en el cuerpo principal.\n'
    # Los registros originales contienen tablas auxiliares sin caption. Se les
    # añade numeración editorial en la copia, conservando sus celdas intactas.
    lines=annex.splitlines();numbered=[];counter=0;heading='Evidencias locales'
    for i,line in enumerate(lines):
        if line.startswith('#'):heading=line.lstrip('# ').split('{#')[0].strip()
        if line.startswith('|') and i+1<len(lines) and re.match(r'^\|[\s:|\-]+\|$',lines[i+1]):
            recent='\n'.join(numbered[-6:])
            if not re.search(r'\*\*Tabla |: Tabla ',recent):
                counter+=1;key=f'ANX-T{counter:02}'
                numbered.extend([f'<span id="tbl-{key.lower()}"></span>','',f'**Tabla {key}.** {heading}. Fuente: registro del autor identificado en este anexo, conservado sin nueva ejecución. Véase [Tabla {key}](#tbl-{key.lower()}).',''])
        numbered.append(line)
    annex='\n'.join(numbered)+'\n'
    write('anexos_locales/evidencias.md',annex)
    # Fuentes editoriales/citas ya revisadas; no se recalculan resultados.
    for rel in ['referencias.bib','reporte.css','estilos/apa.csl','estilos/locales-es-ES.xml','estilos/procedencia.json']:
        src=shared/rel;dest=HERE/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);record(src,'bibliografía/estilo del ensamblaje revisado')
    order=['01_presentacion.md','02_comun.md','03_m1.md','04_m2.md','05_m3.md','06_aplicacion.md','07_etica.md','08_ia.md','09_caceria.md','10_discusion.md']
    front='---\ntitle: "Informe académico integrado: M1, M2 y M3"\nsubtitle: "Versión local para revisión; entrega y publicación pendientes"\nlang: es-ES\nexecute:\n  enabled: false\n---\n\n'
    def section(name):return ('secciones/'+name if name in ['01_presentacion.md','06_aplicacion.md','10_discusion.md'] else 'secciones_locales/'+name)
    parts=[read(section(name),HERE) for name in order]
    text=front+'\n\n'.join(parts)+'\n\n# 11. Bibliografía APA 7\n\n::: {#refs}\n:::\n\n'+annex
    text=re.sub(r'(\n: [^\n]+) \{#(tbl-[^}]+)\}',r'\n<span id="\2"></span>\1',text)
    write('reporte_final.qmd',front+'\n\n'.join('{{< include '+section(n)+' >}}' for n in order)+'\n\n# 11. Bibliografía APA 7\n\n::: {#refs}\n:::\n\n{{< include anexos_locales/evidencias.md >}}\n')
    write('_salida/ensamblado.md',text)
    cmd=[str(args.pandoc.resolve()),'_salida/ensamblado.md','--from=markdown+tex_math_dollars+pipe_tables+fenced_divs+table_captions','--to=html5','--standalone','--toc','--toc-depth=2','--math-method=mathml','--embed-resources','--resource-path=.','--citeproc','--bibliography=referencias.bib','--csl=estilos/apa.csl','--metadata=lang:es-ES','--metadata=link-citations:true','--css=reporte.css','--output=reporte_final.html']
    run=subprocess.run(cmd,cwd=HERE,capture_output=True,text=True,encoding='utf-8')
    write('_salida/pandoc.stderr.txt',run.stderr)
    if run.returncode or run.stderr.strip():raise RuntimeError('Revisar advertencias Pandoc: '+run.stderr)
    write('manifiesto_local.json',json.dumps({'entradas':inputs,'vinculos_no_localizados':missing,'publicado':False,'entrenamiento':False,'evaluacion':False,'html_sha256':hashlib.sha256((HERE/'reporte_final.html').read_bytes()).hexdigest()},ensure_ascii=False,indent=2))
    print(json.dumps({'html':'docs/reporte_final/reporte_final.html','entradas':len(inputs),'vinculos_pendientes':len(missing),'publicado':False},ensure_ascii=False))


if __name__=='__main__':main()
