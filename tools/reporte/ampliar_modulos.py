"""Copias documentales M1/M2: lee textos/resultados, nunca importa sus paquetes."""
from pathlib import Path
import csv
import hashlib
import json
import re
import shutil


def ampliar(here, repo, read, write):
    manifest = {'fecha': '2026-12-01', 'autorias': {'M1': 'A', 'M2': 'B', 'adaptacion': 'C'},
                'aprobaciones_cientificas': False, 'figuras': [], 'tablas': [], 'adaptaciones': []}

    def figure(src, module, number, title, source):
        key = f'{module}-F{number:02}'
        dest = here/'insumos_locales/figuras'/f'{module}_{src.name}'
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        manifest['figuras'].append({'id': key, 'fuente': str(src.relative_to(repo)).replace('\\','/'),
                                    'sha256': hashlib.sha256(src.read_bytes()).hexdigest(),
                                    'distribucion': 'pendiente; copia documental local'})
        return (f'<span id="fig-{key.lower()}"></span>\n\n'
                f'![{title}](insumos_locales/figuras/{dest.name})\n\n'
                f'**Figura {key}.** {title} Fuente: {source}. '
                f'La [Figura {key}](#fig-{key.lower()}) reproduce una salida guardada; no se recalculó.\n')

    def tables(text, module):
        lines = text.splitlines(); out = []; i = 0; number = 0
        while i < len(lines):
            if lines[i].startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|\-]+\|$',lines[i+1]):
                number += 1; key=f'{module}-T{number:02}'
                block=[]
                while i < len(lines) and lines[i].startswith('|'):
                    block.append(lines[i]); i += 1
                j=i
                while j < len(lines) and not lines[j].strip(): j+=1
                caption=''
                if j < len(lines) and lines[j].startswith(': '):
                    caption=re.sub(r'\s*\{#tbl-[^}]+\}', '', lines[j][2:]); i=j+1
                else:
                    names=['Procedencia, dimensiones y alcance de datos', 'Pares de rutas', 'Periodos de entrenamiento, validación y prueba', 'Hipótesis del EDA y evidencia atribuida a A', 'Presupuesto de búsqueda por familia', 'Resultados de validación, once orígenes', 'Prueba global y contraste con validación', 'Resumen histórico de cinco semillas de prueba', 'MASE por horizonte de prueba', 'MASE por tipo de día', 'Cobertura y pérdida P90', 'Despachos, flota y conductores bajo supuestos', 'Escenarios operativos', 'Sensibilidad a parámetros operativos', 'Valor del pronóstico bajo costos supuestos', 'Decisión según costo relativo', 'Temporada alta frente a semana normal', 'Comparación y discusión de modelos']
                    caption=(names[number-1]+'. ' if module=='M1' else '')+'Fuente: informe de cierre de '+('A' if module=='M1' else 'B')+' y archivos citados en el contexto.'
                out.extend([f'<span id="tbl-{key.lower()}"></span>', '',
                            f'**Tabla {key}.** {caption} La [Tabla {key}](#tbl-{key.lower()}) se conserva para revisión de su autor.',
                            '', *block, ''])
                manifest['tablas'].append(key)
            else:
                out.append(lines[i]); i+=1
        return '\n'.join(out)+'\n'

    m2=read('docs/reporte/modulo_2.md',repo)
    start=m2.index('## Ética del módulo'); end=m2.index('## Limitaciones',start)
    ethics2=m2[start:end].replace('## Ética del módulo','## Ética específica M2 — autoría B')
    ethics2=ethics2.replace('La aplicación publicada no muestra', 'La aplicación local no muestra')
    ethics2 += '\nNota de C: la discrepancia de procedencia y condiciones se conserva atribuida a B; no se resuelve con omitir ejemplos. No se certifica publicación ni permiso de terceros.\n'
    m2=m2[:start]+'La ética específica de B se reúne una sola vez en [Ética integrada](#etica-integrada).\n\n'+m2[end:]
    m2=m2.replace('# Módulo 2: Clasificación de conducción distractiva',
                    '# M2: clasificación de conducción distractiva {#seccion-m2}\n\n'
                    '**Autoría científica: B. Copia documental integrada por C; revisión de B pendiente.** '
                    'Las afirmaciones de auditoría, entrenamiento y desempeño siguientes proceden de su entrega. '
                    'C comprobó consistencia documental con el resumen guardado, sin ejecutar experimentos ni volver a auditar fotografías.\n\n'
                    'El caso de uso a bordo es un objetivo de diseño: no se certifican aquí latencia menor de un segundo, despliegue en flota o validez fuera del dominio.')
    m2=m2.replace('la alerta se emite en menos de un segundo', 'el objetivo de diseño es emitir la alerta en menos de un segundo (latencia no certificada por este ensamblaje)')
    m2=m2.replace('La aplicación publicada', 'La aplicación local')
    m2=m2.replace('## Fundamentación matemática del módulo', '## Matemática específica M2\n\nLas activaciones, backpropagation, optimizadores y regularización comunes se definen en [Fundamentación común](#matematica-comun); aquí se mantiene la formulación propia de imágenes, clasificación y Grad-CAM.')
    n=0
    def image2(match):
        nonlocal n
        title,target,oldid=match.groups(); n+=1
        number=int(oldid.rsplit('-',1)[-1])
        return figure((repo/'docs/reporte'/target).resolve(),'M2',number,title,
                      'B, figura original de modulo2/figuras; datos/procedencia descritos por B')
    m2=re.sub(r'!\[([^\]]*)\]\(([^)]+)\)\{#(fig-m2-\d+)\}',image2,m2)
    assert n==18, n
    m2=re.sub(r'@fig-m2-(\d+)',lambda m:f'[Figura M2-F{int(m[1]):02}](#fig-m2-f{int(m[1]):02})',m2)
    m2=re.sub(r'@tbl-m2-(\d+)',lambda m:f'[Tabla M2-T{int(m[1]):02}](#tbl-m2-t{int(m[1]):02})',m2)
    m2=tables(m2,'M2')
    # Nota editorial separada; no cambia métricas ni decisiones de B.
    marker='<span id="fig-m2-f10"></span>'
    m2=m2.replace(marker,'Nota editorial de C: el bootstrap de la referencia y las treinta semillas neuronales describen fuentes de variabilidad diferentes sobre una prueba fija. Sus extremos no son réplicas equivalentes ni un análisis de significancia. Las conclusiones de B requieren revisión científica de su autor.\n\n'+marker,1)
    summary=list(csv.DictReader(read('modulo2/resultados/comparacion_modelos.csv',repo).splitlines()))
    manifest['resumen_M2_guardado']=summary
    manifest['adaptaciones'].extend(['M2: objetivos de latencia y flota separados de validación real.',
        'M2: aplicación publicada se corrige a local; no se certifica despliegue.',
        'Ética específica M1/M2 se mueve a la sección común con autorías; originales intactos.',
        'Figuras/tablas M1/M2 reciben prefijos y enlaces explícitos para Pandoc sin filtro Quarto.'])

    final=read('modulo1/informe_cierre_modulo1.md',repo)
    parts=[final[:final.index('## 10. Uso de IA')],
           final[final.index('## 11. Limitaciones'):final.index('## 14. Cumplimiento')]]
    manifest['fuente_M1']='modulo1/informe_cierre_modulo1.md'
    manifest['estado_M1']='Informe de A incorporado; sin marcadores, revisión científica/literales/normativa pendientes'
    end=parts[-1]
    ethics1=end[end.index('## 12. Ética'):end.index('## 13. Referencias')]
    ethics1=ethics1.replace('## 12. Ética','## Ética específica M1 — autoría A')
    ethics1=ethics1.replace('el dimensionamiento respeta la jornada legal y el segundo conductor en recorridos de más de 8 horas',
        'A plantea un dimensionamiento con jornada histórica y segundo conductor en recorridos de más de 8 horas; la fuente primaria de esta última regla sigue pendiente')
    ethics1+='\nNota de C: son supuestos y riesgos documentados por A; no se certifica cumplimiento normativo u operativo. Las 47 horas corresponden al periodo diciembre de 2023, no a una jornada actual universal.\n'
    parts[-1]=end[:end.index('## 12. Ética')]+'La ética de A se integra una sola vez en [Ética integrada](#etica-integrada).\n'
    parts[0]=parts[0][parts[0].index('**Convención:**'):]
    m1='\n\n'.join(parts)
    a=m1.index('Una neurona calcula'); b=m1.index('MLP cfg5:',a)
    m1=m1[:a]+'La neurona y las activaciones se definen en [Fundamentación común](#matematica-comun). En M1 la salida lineal representa el logaritmo de una tasa; su exponencial produce un conteo no negativo.\n\n'+m1[b:]
    a=m1.index('**Backpropagation.**'); b=m1.index('### 9.7 Métricas',a)
    m1=m1[:a]+r'''Backpropagation, Adam y dropout se definen una sola vez en [Fundamentación común](#matematica-comun) [@rumelhart1986backprop; @kingma2015adam; @srivastava2014dropout]. Según A, la GRU propaga el gradiente por 56 pasos. En M1 Adam usa tasa $10^{-3}$, $\beta_1=0{,}9$, $\beta_2=0{,}999$ y $\epsilon=10^{-7}$ (Keras); no debe confundirse con $\epsilon=10^{-8}$ de M3.

La penalización declarada por A es $\mathcal L+\lambda\sum\|W\|^2$, con $\lambda=10^{-4}$ en kernels y pesos recurrentes GRU; esa convención no incluye el factor $1/2$ del ejemplo común ni equivale a AdamW. Dropout seleccionado 0,1; validación interna temporal de 28 orígenes anteriores a $o-30$, paciencia 15 en MLP y 10 en GRU, restaurando la mejor época.

'''+m1[b:]
    m1=m1.replace('Con $d_x=20$ y $u=32$ son 5.184.',
        'Como ejemplo de la fórmula, con $d_x=20$ y $u=32$ son 5.184; este ejemplo no describe la GRU final de 64 unidades declarada por A.')
    m1=m1.replace(r'Como $\partial\mathcal L/\partial\eta = e^{\eta}-z$,',
        r'Para el término individual sin máscara, la derivada es $e^{\eta}-z$. Para la pérdida media escrita arriba, $\partial\mathcal L/\partial\eta_{i,h}=m_{i,h}(e^{\eta_{i,h}}-z_{i,h})/\sum_{j,k}m_{j,k}$ (precisión editorial de C pendiente de revisión de A). Por tanto,')
    m1=m1.replace('Ninguna semilla de las dos redes supera al Ridge con tope (1,321).',
        'En las cinco semillas de la tabla histórica anterior, ninguna supera al Ridge con tope (1,321). Esa frase no se extiende a las treinta semillas del resumen posterior.')
    # Bibliografía de A convertida a claves, sin sobrescribir su lista original.
    m1=m1.replace('## 2. Datos','Fuente del conjunto y códigos territoriales: [@supertransporte_dataset; @dane_divipola].\n\n## 2. Datos',1)
    m1=m1.replace('## 5. Modelos','La comparación de pronósticos y MASE sigue los fundamentos de [@hyndman2021fpp; @hyndman2006accuracy].\n\n## 5. Modelos',1)
    m1=m1.replace('### 9.3 GRU (arquitectura secuencial)','### 9.3 GRU (arquitectura secuencial)\n\nFundamento de las compuertas: [@cho2014gru].',1)
    m1=m1.replace('### 9.5 Pérdida cuantílica (P90) desde un modelo probabilístico',
        '### 9.5 Pérdida cuantílica (P90) desde un modelo probabilístico\n\nReferencias de regresión cuantílica y formulación probabilística: [@koenker1978quantiles; @yu2001quantile].',1)
    m1=m1.replace('### 9.8 Dimensionamiento de flota y conductores',
        '### 9.8 Dimensionamiento de flota y conductores\n\nVigencia histórica y festivos: [@congreso2021ley2101; @congreso1983ley51]. La regla atribuida a la Resolución 0315 permanece pendiente de texto primario; la entrada [@ministerio2013res315] conserva esa limitación de la bibliografía de A.',1)
    # Numeración histórica se explica, no se confunde con la nueva secuencia.
    oldtable={2:2,6:6,7:7,8:9,9:10,10:12,11:13,12:15,13:17}
    m1=re.sub(r'\*\*Tabla (\d+)\.',lambda m:'**Contexto de la tabla original '+m[1]+'.',m1)
    m1=re.sub(r'(?i)(?<!original )tabla (\d+)(?!\d)',lambda m:f'[Tabla M1-T{oldtable.get(int(m[1]),int(m[1])):02}](#tbl-m1-t{oldtable.get(int(m[1]),int(m[1])):02})',m1)
    # Los tokens originales quedan explícitos y no se rellenan con resultados elegidos por C.
    tokens=sorted(set(re.findall('⟨([^⟩]+)⟩',m1)))
    manifest['marcadores_M1_pendientes']=tokens
    m1=re.sub('⟨([^⟩]+)⟩',r'**[PENDIENTE A: \1]**',m1)
    m1=tables(m1,'M1')
    # CSV ya guardado: solo transcripción de agregados, sin nuevas métricas.
    rows=list(csv.DictReader(read('modulo1/resultados/prueba/14_resumen_30_semillas.csv',repo).splitlines()))
    assert all(int(v[m+'_count'])==30 for v in rows for m in ['MAE','RMSE','MASE']), rows
    cols=['Modelo','Métrica','n','Media','Desv.','Mínimo','Máximo']
    extra='\n## Resumen posterior de treinta semillas, pendiente de consolidación por A\n\n'
    extra+='Transcripción del CSV guardado de A, sin volver a evaluar. Las semillas 5–29 describen dispersión; no sustituyen el ensamble operativo de semillas 0–4 ni seleccionan retrospectivamente otro modelo. El mínimo GRU MASE 1,2222 impide extender la frase histórica «ninguna semilla» a las treinta. Los extremos no son una regla de selección.\n\n'
    extra+='| '+' | '.join(cols)+' |\n|'+'---|'*len(cols)+'\n'
    extra+='\n'.join('| '+' | '.join([v['modelo'],m,v[m+'_count'],v[m+'_mean'],v[m+'_std'],v[m+'_min'],v[m+'_max']])+' |' for v in rows for m in ['MAE','RMSE','MASE'])+'\n'
    # Continuar el registro de tablas sin reiniciar IDs.
    key='M1-T19'; assert len([t for t in manifest['tablas'] if t.startswith('M1-')])==18
    extra=extra.replace('| '+' | '.join(cols)+' |',f'<span id="tbl-m1-t19"></span>\n\n**Tabla {key}.** Resumen ya guardado de treinta semillas. Fuente: A, 14_resumen_30_semillas.csv. Véase [Tabla {key}](#tbl-m1-t19).\n\n| '+' | '.join(cols)+' |',1)
    manifest['tablas'].append(key); manifest['resumen_M1_30_guardado']=rows
    m1+=extra
    m1+='\n## Figuras guardadas M1 para revisión\n\nLas Figuras M1-F01–M1-F20 son salidas entregadas por A. Se conservan para lectura local; no se ejecutaron sus herramientas. Las figuras históricas de cinco semillas y la de treinta no representan la misma colección de corridas.\n\n'
    paths=[
        ('resultados/eda/figuras/fig01_series_diarias_16_rutas.png','Series diarias de las dieciséis rutas.'),
        ('resultados/eda/figuras/fig02_tendencia_mensual_indice.png','Tendencia mensual.'),
        ('resultados/eda/figuras/fig03_estacionalidad_semanal_mensual.png','Estacionalidad semanal y mensual.'),
        ('resultados/eda/figuras/fig04_autocorrelacion.png','Autocorrelación.'),
        ('figuras/figD1_descomposicion_ruta.png','Descomposición de una ruta.'),
        ('resultados/mlp/figuras/figM1_mase_por_horizonte.png','MASE MLP por horizonte de validación.'),
        ('resultados/gru/figuras/figG2_mase_por_horizonte.png','MASE GRU por horizonte de validación.'),
        ('resultados/mlp/figuras/figM2_mase_por_ruta.png','MASE MLP por ruta.'),
        ('resultados/mlp/figuras/figM3_real_vs_pronostico.png','Observación y pronóstico MLP en validación.'),
        ('resultados/mlp/figuras/figM4_curva_aprendizaje_y_busqueda.png','Curvas y búsqueda MLP.'),
        ('resultados/gru/figuras/figG1_curva_aprendizaje_y_busqueda.png','Curvas y búsqueda GRU.'),
        ('resultados/gru/figuras/figG3_semillas_mase.png','Distribución GRU de cinco semillas en validación.'),
        ('figuras/figA1_arquitecturas.png','Arquitecturas declaradas por A.'),
        ('resultados/prueba/figuras/figT1_real_vs_pronostico_prueba.png','Observación y pronóstico en prueba.'),
        ('resultados/prueba/figuras/figT2_error_por_horizonte_prueba.png','Error por horizonte en prueba.'),
        ('resultados/prueba/figuras/figT3_comparacion_modelos.png','Comparación de modelos en prueba.'),
        ('resultados/prueba/figuras/figT4_30_semillas_prueba.png','Treinta semillas en prueba, resumen ya guardado.'),
        ('resultados/operacion/figuras/figO1_flota_conductores_por_dia.png','Flota y conductores bajo supuestos operativos.'),
        ('resultados/operacion/figuras/figO2_sensibilidad_flota.png','Sensibilidad de la flota a parámetros supuestos.'),
        ('resultados/operacion/figuras/figO3_temporada_alta_y_costos.png','Temporada alta y costos hipotéticos.')]
    for num,(path,title) in enumerate(paths,1):
        m1+=figure(repo/'modulo1'/path,'M1',num,title,'A, '+path)+'\n'
    fmap={**{i:i for i in range(1,14)},14:15,15:14,16:18,17:19,18:20,19:17}
    m1=re.sub(r'Fig\. (\d+)',lambda m:f'[Figura M1-F{fmap[int(m[1])]:02}](#fig-m1-f{fmap[int(m[1])]:02})',m1)
    m1='# M1: pronóstico y operación — informe de A, pendiente de revisión {#seccion-m1}\n\n'+(
        '**Autoría científica: A. Ensamblaje documental: C; aprobación científica pendiente.** '
        'Se incorpora informe_cierre_modulo1.md de A; los trece marcadores de los borradores anteriores están resueltos en esa entrega. Las cifras y expresiones causales/confirmatorias son las de A, no una nueva validación independiente. '
        'Se conservan la desviación declarada de cinco semillas en validación frente a treinta en prueba, la revisión normativa primaria y los literales IA pendientes. '
        'El reporte no acredita recepción de una API M1, aplicación completa ni cumplimiento legal.\n\n')+m1
    manifest['adaptaciones'].extend(['M1: se usa el informe de cierre de A en lugar de los borradores; no se inventan datos para completar marcadores.',
        'M1: la frase ninguna semilla se restringe al resumen histórico de cinco; se añade transcripción del CSV posterior de treinta.',
        'M1: ejemplo GRU de 32 unidades se distingue de la configuración final de 64.',
        'M1: se explicitan máscara/denominador en derivada Poisson de la ecuación ya escrita; revisión de A pendiente.',
        'M1: ecuaciones genéricas enlazadas al marco común; parámetros específicos Keras/L2 se conservan.',
        'M1: año de descarga 2026 no se transforma en fecha de publicación del dataset.'])
    write('secciones/08_m1.md',m1); write('secciones/09_m2.md',m2)
    write('ampliacion_modulos.json',json.dumps(manifest,ensure_ascii=False,indent=2))
    return m1,m2,ethics1,ethics2,manifest
