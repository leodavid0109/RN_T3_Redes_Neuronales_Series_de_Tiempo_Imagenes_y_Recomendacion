"""Render documental: expande includes y llama Pandoc/citeproc; no ejecuta celdas."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pandoc', type=Path, required=True)
    a = p.parse_args()
    pandoc = a.pandoc.resolve()
    text = (HERE/'reporte.qmd').read_text(encoding='utf-8')
    def include(m):
        path = (HERE/m.group(1)).resolve()
        if not path.is_relative_to(HERE):
            raise ValueError('Include fuera del reporte')
        return path.read_text(encoding='utf-8')
    text = re.sub(r'\{\{< include ([^>]+?) >\}\}',include,text)
    if '{{<' in text:
        raise ValueError('Include sin resolver')
    # Pandoc no procesa referencias cruzadas Quarto: IDs explícitos conservados.
    text = re.sub(r'(\n: [^\n]+) \{#(tbl-[^}]+)\}',r'\n<span id="\2"></span>\1',text)
    out=HERE/'_salida'; out.mkdir(exist_ok=True)
    (out/'ensamblado.md').write_text(text,encoding='utf-8')
    cmd=[str(pandoc),'_salida/ensamblado.md','--from=markdown+tex_math_dollars+pipe_tables+fenced_divs+table_captions','--to=html5','--standalone','--toc','--toc-depth=2','--math-method=mathml','--embed-resources','--resource-path=.',
         '--citeproc','--bibliography=referencias.bib','--csl=estilos/apa.csl','--metadata=lang:es-ES','--metadata=link-citations:true','--css=reporte.css','--output=reporte.html']
    version=subprocess.check_output([str(pandoc),'--version'],text=True,encoding='utf-8').splitlines()[0]
    r=subprocess.run(cmd,cwd=HERE,capture_output=True,text=True,encoding='utf-8')
    (out/'pandoc.stderr.txt').write_text(r.stderr,encoding='utf-8')
    if r.returncode or r.stderr.strip():
        raise RuntimeError('Render falló o emitió advertencias: '+r.stderr)
    info={'motor':version,'comando':cmd[1:],'salida':'reporte.html','html_sha256':hashlib.sha256((HERE/'reporte.html').read_bytes()).hexdigest(),'celdas_ejecutadas':False,'citas':'citeproc','matematicas':'MathML nativo, sin CDN','locale':'es-ES','quarto_instalado_comprobado':False,'revisión_visual':'pendiente; ver verificacion_visual.json tras inspección','publicado':False}
    (HERE/'verificacion_render.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(info,ensure_ascii=False))


if __name__=='__main__':
    main()
