"""Preparar copias para compartir; no ejecuta código científico ni publica."""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil
from ampliar_modulos import ampliar
from fuentes_actuales import comun_actual, etica_actual

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/reporte_compartible'
STAGE=ROOT/'.runtime-integracion/reporte_compartible_fuentes'
BLOCKED={'M2-F02':'fotografías de ejemplo con procedencia pendiente',
         'M2-F05':'pares visuales de imágenes; distribución pendiente',
         'M2-F13':'fotografías y Grad-CAM individuales',
         'M2-F14':'fotografías y Grad-CAM individuales',
         'M2-F15':'mapas derivados de imágenes, revisión de distribución pendiente',
         'M2-F17':'resultados identificados por conductor',
         'M3-AS-04':'proyección de vectores aprendidos; distribución pendiente'}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ensamblaje-local',type=Path,required=True,
                        help='Carpeta docs/reporte_integrado conservada en la rama local de reporte.')
    args=parser.parse_args(); previous=args.ensamblaje_local.resolve()
    OUT.mkdir(parents=True,exist_ok=True); STAGE.mkdir(parents=True,exist_ok=True)
    sources=[]
    def read(rel,base=ROOT):
        p=base/rel
        sources.append({'origen':'ensamblaje_C_6ac93f2' if base==previous else 'entregas_AB_main_1589543',
                        'ruta':rel,'sha256':sha(p)})
        return p.read_text(encoding='utf-8-sig')
    def write_stage(rel,text):
        p=STAGE/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.rstrip()+'\n',encoding='utf-8')
    def write(rel,text):
        p=OUT/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.rstrip()+'\n',encoding='utf-8')
    m1,m2,e1,e2,ext=ampliar(STAGE,ROOT,read,write_stage)
    assert ext['marcadores_M1_pendientes']==[], 'No suplir marcadores si reaparecen en la entrega final de A.'
    m2=re.sub(r'(?m)^<span id="tbl-m2-t04"></span>.*?(?=^<span id="fig-m2-f13")',
        '<span id="tbl-m2-t04"></span>\n\n**Tabla M2-T04.** Casos visuales de B conservados en anexo local excluido. Fuente: entrega científica de B; no nueva evaluación.\n\n| Material | Estado en esta copia |\n|---|---|\n| Diez errores con imágenes/explicaciones | Detalle individual excluido; revisión de procedencia pendiente |\n\n',m2,flags=re.S)
    m2=re.sub(r'\bp\d{3}\b','conductor codificado (ID omitido)',m2)
    m3=read('secciones/02_m3.md',previous)
    a=m3.index('**Tabla M3-T08.');b=m3.index('## 7. Concentración',a)
    m3=m3[:a]+'''**Tabla M3-T08. Estado de cinco fichas académicas y forma de recepción**. Fuente: regla estructural del análisis secundario ya guardado; no se seleccionaron nuevos perfiles.

| Material académico | Cantidad | Forma prevista de revisión |
|---|---:|---|
| Casos con un grupo permitido | 2 | Anexo local con IDs, entradas y objetivos separados |
| Casos con dos grupos permitidos | 2 | Mismo anexo; no muestra representativa |
| Caso sin historial de entrenamiento | 1 | Respaldo global explícito en anexo local |

La Tabla M3-T08 conserva el requisito M3-15 en el control de entrega. Esta copia excluye identificadores, contexto exacto, scores y objetivos por perfil: sustituir IDs por letras no demuestra anonimización. Las cinco fichas completas permanecen en el árbol de reporte y respaldo científico locales, con trazabilidad original. Antes de una publicación hay que revisar su distribución o acordar una recepción académica restringida; esta tabla agregada no sustituye las fichas exigidas.

'''+m3[b:]
    read('docs/reporte/matematica_comun.md')
    read('docs/reporte/etica.md')
    common=comun_actual(ROOT)
    ethics=read('secciones/03_etica.md',previous)
    a=ethics.index('## Ética específica M1');b=ethics.index('## Aplicación específica a M3')
    ethics=etica_actual(ROOT,e1,e2,ethics)
    ia=read('secciones/04_ia.md',previous).replace('[inventario completo](#inventario-ia)','[alcance y exclusiones de esta copia](#alcance-compartible)')
    ia=ia.replace('modulo1/docs1/_borrador_ia.md','modulo1/informe_cierre_modulo1.md, sección 10')
    ia=ia.replace('Documentar dos candidatos; falta prompt/respuesta literal y evidencia completa enlazada',
                  'Tres candidatos incompletos y una verificación sin hallazgo; faltan literales/contexto y evidencia completa enlazada')
    assert 'modulo1/docs1/_borrador_ia.md' not in ia
    caceria=read('secciones/05_caceria.md',previous)
    caceria=caceria.replace('borrador IA de A','informe de cierre A, sección10').replace('borrador IA de A','informe de cierre A, sección10')
    caceria+='\n\nAlcance compartible: los ocho estados respaldados se refieren a la auditoría local de evidencia. Los prompts literales, extractos completos y salidas individuales no se adjuntan a esta copia; no se presentan como un paquete público autónomo de acreditación. M1 conserva tres candidatos incompletos y una verificación sin hallazgo en su informe de cierre actual. Sigue faltando cobertura M1.\n'
    caceria=caceria.replace('pese al pendiente histórico en el hallazgo','y B ya retiró el pendiente en su entrega Final (1589543)').replace('El pendiente histórico se contrasta con bitácora sección17/API actual','B actualizó la corrección en 1589543; se contrasta con bitácora sección17/API actual')
    caceria=caceria.replace('Cita prompt/respuesta y seis campos, pero registro menciona torch2.15.0 frente a instalación2.11.0; falta salida fechada completa para resolverlo. No se certifica la versión vigente de aquella sesión',
        'Cita prompt/respuesta y seis campos. El hallazgo describe2.15 en el entorno IA y2.11 en la GPU de B: son entornos distintos, no una contradicción demostrada. Falta salida original fechada y consulta histórica completa; no se certifica la versión vigente de aquella sesión')
    caceria+='\nB mantiene seis campos en sus diez candidatos; su registro de prompts declara edición para claridad, por lo que no se convierte en un literal original por estar dentro de Word. Las categorías del enunciado son Matemáticas, Código, Datos del mundo real, Bibliografía y Conceptos: se exigen al menos tres. No se inventan hallazgos para cubrir M1.\n'
    trace=read('secciones/10_hallazgos_m3.md',previous)
    trace+='\n\nEsta versión de presentación omite los prompts literales, cuyos originales y huellas conserva C. Las descripciones del campo prompt son resúmenes de relación, no sustitutos literales. La acreditación completa requiere acceso permitido al anexo local; la cacería no se declara cerrada para esta copia.\n'
    # Copia de presentación: ninguna dependencia a archivos privados navegable.
    def links(text):
        def replace(m):
            label,target=m.groups()
            if target.startswith(('https://','http://','#')):return m.group(0)
            return label+' (evidencia local no adjunta)'
        text=re.sub(r'(?<!!)\[([^\]]+)\]\(([^)]+)\)',replace,text)
        text=re.sub(r'(?:\.\./)+modulo3/', 'modulo3/', text)
        return text
    figures=[]
    def figures_in(text,origin):
        text=re.sub(r'<span id="fig-[^"]+"></span>\s*','',text)
        def one(m):
            path,key,caption=m.groups()
            anchor='fig-'+key.lower()
            src=(origin/path).resolve()
            assert src.is_file(),src
            record={'id':key,'archivo':src.name,'sha256':sha(src),
                    'estado':'excluido' if key in BLOCKED else 'incluido_para_revision',
                    'clasificacion':'recurso original no se modifica; copia derivada no implica permiso'}
            figures.append(record)
            if key in BLOCKED:
                record['motivo']=BLOCKED[key]
                return f'<span id="{anchor}"></span>\n\n> Figura {key}: imagen no incluida; {BLOCKED[key]}. Conservada localmente.\n\n**Figura {key}.** Referencia al material omitido: {caption.strip()} **No hay imagen en esta copia.**'
            dst=OUT/'figuras'/src.name;dst.parent.mkdir(exist_ok=True)
            shutil.copyfile(src,dst);assert sha(dst)==record['sha256']
            return f'<span id="{anchor}"></span>\n\n![Figura {key}](figuras/{src.name})\n\n**Figura {key}.** {caption.strip()}'
        text=re.sub(r'!\[[^\]]*\]\(([^)]+)\)\s*\n\s*\*\*Figura ([A-Z0-9-]+)\.\*\*([^\n]+)',one,text)
        return links(text)
    sections={'01_comun.md':common,'02_m1.md':figures_in(m1,STAGE),
              '03_m2.md':figures_in(m2,STAGE),'04_m3.md':figures_in(m3,previous),
              '05_etica.md':ethics,'06_ia.md':ia,'07_caceria.md':caceria,'08_trazabilidad_m3.md':trace}
    for name,content in sections.items():write('secciones/'+name,links(content))
    for rel in ['referencias.bib','reporte.css','estilos/apa.csl','estilos/locales-es-ES.xml','estilos/procedencia.json','renderizar.py']:
        src=previous/rel;dst=OUT/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
        sources.append({'origen':'ensamblaje_C_6ac93f2','ruta':rel,'sha256':sha(src)})
    intro='''# Alcance de esta copia para revisión del equipo {#alcance-compartible}

Autorías: A, M1; B, M2 y bases comunes; C, M3 e integración. Se usa el informe de cierre M1 entregado por A, no los borradores con trece marcadores. M2 conserva la sección de B. Integración editorial no equivale a aprobación científica.

Versión preparada para compartir tras revisión, **no publicada ni certificada como libre de restricciones**. Contiene método, resultados agregados, bibliografía, código/ecuaciones y figuras enumeradas en el manifiesto. Excluye fotos, ejemplos por conductor, cinco fichas con IDs, audiencia individual, vectores, prompts literales y rutas personales. Los recursos excluidos permanecen conservados localmente; no se eliminan requisitos académicos.

No se ejecutaron entrenamientos, ajustes, inferencias de prueba o una nueva evaluación final. Se mantiene el resultado M3: la red no mejoró el ranking de prueba frente a las referencias en este experimento. El filtro de preferencias de producto no hereda métricas offline.

'''
    write('secciones/00_alcance.md',intro)
    review='''# Revisión pendiente y entrega académica

**A:** revisar M3 y esta copia de su informe, cifras/derivadas y bibliografía/normativa. Su informe de cierre ya resuelve GRU/presupuesto; declara cinco semillas de validación frente a treinta de prueba como desviación. Aportar prompt literal, respuesta generada y salida histórica del ensayo en seco para A-1/A-2, sin reabrir prueba. Entregar forecast/size_fleet y página o adaptador de su handoff.

**B:** revisar sección M2, matemática/ética adaptadas, citas y los cinco hallazgos respaldados. Su entrega Final ya actualizó las correcciones de H2-5/H2-7; no se siguen solicitando como ausentes. Aclarar literales/contexto restantes, condiciones de imágenes/pesos y fuentes editoriales pendientes, sin confundir orientación docente con permiso de terceros.

**C:** revisar trazabilidad de M3, inventario explícito de esta copia y condiciones de figuras/derivados. Preparar recepción restringida de fichas y literales cuando proceda, videos y evidencia de otro equipo. No anunciar cierre de cacería mientras M1 no tenga un hallazgo respaldado.

Avance documental: C-16/C-17/C-18, C-19/C-23/C-24, C-20/C-21/C-25/C-26 y C-22; no nuevos cumplimientos automáticos de la matriz. M3-15 requiere las cinco fichas completas conservadas en anexo local; M3-19 conserva la proyección local excluida de esta versión. Videos, revisión cruzada y permisos siguen pendientes.

No se envían mensajes, recursos o solicitudes desde esta herramienta. La publicación requerirá revisión y autorización explícita.
'''
    write('secciones/09_revision.md',review)
    include=['00_alcance.md',*sections,'09_revision.md']
    front='---\ntitle: "Redes neuronales para demanda, conducción y recomendación"\nsubtitle: "Copia del equipo para revisión; sin publicación"\nlang: es-ES\nbibliography: referencias.bib\ncsl: estilos/apa.csl\nlink-citations: true\nexecute:\n  enabled: false\n---\n\n'
    write('reporte.qmd',front+'\n\n'.join('{{< include secciones/'+s+' >}}' for s in include)+'\n\n# Referencias\n\n::: {#refs}\n:::\n')
    write('_quarto.yml','project:\n  type: default\n  render: [reporte.qmd]\nexecute:\n  enabled: false\nlang: es-ES\nbibliography: referencias.bib\ncsl: estilos/apa.csl\n')
    write('.gitignore','/reporte.html\n/_salida/\n/__pycache__/\n')
    manifest={'fecha':'2026-12-01','version':'compartible_revision_v1','autorias':{'M1':'A','M2_comunes':'B','M3_integracion':'C'},
              'fuentes':sources,'figuras':figures,'M1_marcadores_pendientes':ext['marcadores_M1_pendientes'],
              'caceria_local':{'respaldados':{'M1':0,'M2':5,'M3':3},'evidencia_incompleta':{'M1':3,'M2':5,'M3':2},'verificacion_sin_hallazgo':{'M1':1,'M2':0,'M3':0},'categorias':['Código','Conceptos','Datos del mundo real'],'minimo_por_modulo':False},
              'excluidos':['cinco fichas e IDs/objetivos/scores individuales','audiencia por perfil','vectores y proyección de embeddings','prompts literales y exportación histórica','fotografías y Grad-CAM por caso','rutas personales/credenciales','pesos/datos originales'],
              'recepcion_academica_pendiente':['M3-15 fichas completas por canal permitido','M3-19 proyección local, revisión de distribución','literales IA y cobertura M1'],
              'publicado':False,'permiso_redistribucion_confirmado':False,'codigo_cientifico_ejecutado':False}
    assert len(figures)==48
    write('manifiesto_contenidos.json',json.dumps(manifest,ensure_ascii=False,indent=2))
    write('README.md','''# Copia preparada para revisión del equipo

Esta carpeta contiene fuentes seleccionadas; no es publicación ni aprobación de autores. El manifiesto enumera inclusiones/exclusiones y dependencias. M1 usa su informe de cierre, sin los trece marcadores antiguos.

El informe académico completo local vigente está en ../reporte_final/reporte_final.html. La guía raíz GUIA_ENTREGABLES.md distingue ambas versiones. Los insumos C recibidos tienen ubicación canónica en docs/reporte_final/insumos_locales/base_c; usar esa carpeta en --ensamblaje-local para no depender del worktree anterior.

Desde la raíz:

    python -B tools/reporte/preparar_compartible.py --ensamblaje-local "CARPETA_LOCAL_DOCS_REPORTE_INTEGRADO"
    python -B docs/reporte_compartible/renderizar.py --pandoc "RUTA_A_PANDOC"
    python -B tools/reporte/verificar_compartible.py

Preparar solo lee entregas y resultados documentales guardados. Requiere el ensamblaje local de C identificado en el manifiesto; no reconstruye ciencia. Las figuras copiadas son recursos enumerados para revisión, mantenidos sin commit en esta fase. Las fuentes de A/B ya presentes en Git no se modifican. El HTML incrusta las figuras incluidas para lectura local sin rutas del equipo; sus fuentes requieren insumos locales adicionales para regenerarlo.

El HTML queda local e ignorado. No mover al remoto fotos, fichas, vectores, prompts o archivos individuales sin resolver su distribución. La carpeta figuras está visible para revisión y **no debe añadirse indiscriminadamente**; metodología, código propio y bibliografía pueden avanzar separados de estos recursos. Se preserva el reporte académico completo en su árbol local.

La cacería tiene ocho respaldos documentales locales, pero falta M1 y el anexo de literales no se distribuye aquí. La versión no sustituye esos requisitos. No se entrenó ni se volvió a evaluar prueba. Ver secciones/09_revision.md.
''')
    print(json.dumps({'M1_fuente':ext['fuente_M1'],'marcadores':ext['marcadores_M1_pendientes'],
                      'figuras_incluidas':sum(x['estado']=='incluido_para_revision' for x in figures),'figuras_excluidas':len(BLOCKED),'publicado':False},ensure_ascii=False))
if __name__=='__main__':main()
