# 10. Cacería de alucinaciones {#caceria}

Esta sección documenta errores atribuibles a respuestas o código de IA y explica cómo se detectaron y corrigieron. La revisión no considera que toda anomalía de datos, hipótesis descartada o falla técnica sea una alucinación. Para atribuir un error se necesita identificar qué produjo la herramienta y contrastarlo con evidencia.

Cada hallazgo se organiza en seis campos: prompt, respuesta o código relevante, sospecha o detección, evidencia, corrección y lección. Un registro se clasifica como **respaldado** cuando esos elementos pueden localizarse en las fuentes documentales. **Evidencia incompleta** indica que la incidencia está descrita, pero no reúne todos los elementos para acreditarla. **Verificación sin hallazgo** significa que hubo una comprobación sin establecer un error atribuible a la herramienta.

El criterio del enunciado, documentado en la auditoría del proyecto, exige cinco hallazgos totales, al menos uno por módulo y cobertura de tres categorías. La meta interna de dos por persona se distingue de ese criterio. La cobertura se interpreta a partir de la evidencia disponible; no se crean errores ni se reconstruyen conversaciones para completar un número.

## Inventario y alcance de los registros

La tabla conserva las claves de los registros originales. Las claves A-1 a A-4 identifican los casos de M1; H2 identifica los de M2 y M3-INC los de recomendación. Son identificadores documentales, no nuevos experimentos.

**Tabla IA-T02. Auditoría de las incidencias y verificaciones documentadas**

| ID fuente | Módulo/categoría | Alcance documental | Seis elementos y brecha concreta |
|---|---|---|---|
| A-1 (numeración local del borrador) | M1 / Código | evidencia incompleta | Respuesta/código, sospecha, error de columna, corrección y lección descritos. Falta prompt literal y localización de respuesta original/registro del ensayo |
| A-2 | M1 / Código | evidencia incompleta | Choque de columnas evaluable documentado. Mismos faltantes de literal y respuesta localizada; no repetir evaluación para suplirlos |
| A-3 | M1 / Datos del mundo real | verificación sin hallazgo | Registro lo denomina verificación, no error. Vigencia normativa es una comprobación; no se inventa una afirmación errónea de IA |
| A-4 | M1 / Datos del mundo real | evidencia incompleta | La regla de segundo conductor se contrastó con el artículo 6 de la Resolución 315 de 2013; el registro no conserva una respuesta original que permita atribuir un error a la IA |
| H2-1 | M2 / Código | respaldado | Prompt citado, fragmento original, experimento sintético 1/1→0/0, corrección simétrica y lección. Código actual conserva maximum.reduce de tres comparaciones |
| H2-2 | M2 / Código | respaldado | Prompt remite explícitamente a H2-1; respuesta sin manejo de error, excepción, reporte de archivos dañados, corrección y lección. El defecto atribuible es el código, no el daño del dataset |
| H2-3 | M2 / Datos del mundo real | evidencia incompleta | Cita prompt/respuesta y seis campos. El hallazgo describe 2.15 en el entorno de la herramienta y 2.11 en la GPU del módulo: son entornos distintos, no una contradicción demostrada. Falta salida original fechada y consulta histórica completa; no se certifica la versión vigente de aquella sesión |
| H2-4 | M2 / Datos del mundo real | evidencia incompleta | Conversión binaria/decimal explicada; falta captura original que constituía el prompt y tamaño en bytes para cerrar la comparación |
| H2-5 | M2 / Conceptos y código | respaldado | Prompt hereda H2-1, umbrales/código y distribución nula documentados. Decisión subóptima contextual: usar umbral sin calibración. La bitácora y código centrado actuales respaldan la corrección y la entrega final del módulo documenta su aplicación |
| H2-6 | M2 / Conceptos y código | respaldado | Prompt hereda H2-1; respuesta con umbral y alcance atribuido a pHash, mediciones, paso a descriptivo y lección. No se afirma que centrar todo embedding sea una regla universal |
| H2-7 | M2 / Datos del mundo real | respaldado | Prompt citado y respuesta textual de la guía, sospecha, cruce de clases, corrección y lección. El autor de M2 actualizó la corrección en 1589543; se contrasta con bitácora sección17/API actual: giro participa en alerta |
| H2-8 | M2 / Código | evidencia incompleta | Selección de una opción descrita como prompt; falta contexto literal completo. Revisión visual y agrupación por sesión atribuidas al autor de M2, sin nueva auditoría de fotos |
| H2-9 | M2 / Código | evidencia incompleta | Prompt corto citado; falta fragmento exacto de la respuesta/configuración original y contexto de invocación para cerrar trazabilidad. No se borra la corrección documentada |
| H2-10 | M2 / Código | evidencia incompleta | Código y discrepancia de etiquetas explicados; prompt es una narración de envío de resultados, no el original literal |
| M3-INC-01 (clave de registro) | M3 / Código | evidencia incompleta | Conteo por defaultdict: incidencia y corrección descritas. Falta respuesta/código original atribuible enlazado y prompt específico; no se convierte la bitácora en transcripción |
| M3-INC-02 | M3 / Código | respaldado | Prompt 007, código generado exacto recuperado del historial, dos huellas históricas, reproducción en copia y corrección/test. Seis campos en el apartado de hallazgos de M3; no se vuelve a provocar el fallo |
| M3-INC-03 | M3 / Código | evidencia incompleta | Error de sintaxis del borrador de figura mencionado en registro de referencias. Falta fragmento de respuesta original y evidencia del error/corrección; no se inventa una ejecución fallida |
| M3-INC-04 (clave de registro) | M3 / Código | respaldado | Prompt literal del análisis recuperado; código asume motivos_por_usuario para uniforme, KeyError histórico y corrección específica localizados |
| M3-INC-05 (clave de registro) | M3 / Código | respaldado | Mismo prompt; respuesta reemplaza regla * -text, guardia/diff detectan el reemplazo y salida histórica confirma restauración byte a byte |

*Nota.* Fuentes: apartado 10 de `modulo1/informe_cierre_modulo1.md`; `docs/alucinaciones/modulo2.md`; `docs/registro/registro_modulo2.md`; y registros de incidencias y ejecuciones de M3. Los estados describen respaldo documental, no aprobación docente ni reproducción de los experimentos durante esta revisión.

## Cobertura del conjunto de hallazgos

**Tabla IA-T03. Cobertura documental de los criterios de la cacería**

| Criterio | Evidencia documentada | Interpretación |
|---|---|---|
| Cinco hallazgos en total | Ocho respaldados: cinco en M2 y tres en M3 | Se supera el número total, sin que ello constituya una aprobación externa |
| Al menos uno en M1 | Ninguno con los seis campos completos | Los errores descritos y las verificaciones se conservan con su alcance; no acreditan por sí solos el requisito por módulo |
| Al menos uno en M2 | H2-1, H2-2, H2-5, H2-6 y H2-7 | Los extractos se atribuyen al registro del autor, no a una nueva exportación de la conversación |
| Al menos uno en M3 | M3-INC-02, M3-INC-04 y M3-INC-05 | Los registros conservan prompt identificado, código, detección, evidencia histórica, corrección y lección |
| Tres categorías | Código, Conceptos y Datos del mundo real | La clasificación depende de la naturaleza del error, no de la necesidad de completar una cuota |

*Nota.* Se cuentan únicamente los registros respaldados. La documentación no acredita la cobertura por módulo porque M1 no dispone de un caso completo con los seis campos. La consulta de una norma oficial confirma su contenido, pero no sustituye el prompt y la respuesta necesarios para atribuir una afirmación errónea a la IA.

## Hallazgos respaldados de M2 {#hallazgos-m2}

Los extractos siguientes proceden de `docs/alucinaciones/modulo2.md`, redactado por el autor de M2. Se mantiene la atribución de sus citas y fragmentos de código. El registro general de prompts editados se distingue de las citas que ese autor presenta como literales en cada hallazgo.

### H2-1. Comparación asimétrica con imágenes volteadas (fuga entre particiones) {#h2-1}

**1. Prompt.** El código se generó en la conversación después de este mensaje, sin un pedido de código específico (la IA propuso escribir el paso de duplicados y partición a partir de la guía de trabajo): «seria en gpu propia debido a la reproducibilidad, puedo conectarte si quieres con la carpeta del github tambien».

**2. Respuesta de la IA (parte relevante).** Función de similitud en `modulo2/src/m2/duplicados.py`, primera versión:
```python
cos = np.maximum(a @ E[cols].T, a @ F[cols].T)          # A vs B y A vs volteo(B)
hm = np.minimum(ham(P[cols]), ham(PF[cols]))
...
cand &= np.arange(n)[None, :] > filas[:, None]          # cada par una sola vez (i < j)
```
La IA supuso que comparar A con el volteo de B equivale a comparar B con el volteo de A, y por eso evaluaba cada par en una sola dirección.

**3. Sospecha.** No hubo sospecha previa: el error lo detectó la verificación independiente de la partición, que también escribió la IA. En una prueba con 230 imágenes sintéticas y variantes plantadas, la verificación reportó 2 imágenes de validación o prueba con un duplicado en entrenamiento, aunque la agrupación por componentes conexas debía hacerlo imposible.

**4. Evidencia (experimento).** Mismo conjunto sintético, misma semilla:

**Tabla IA-T04.** Comprobación sintética de la corrección de la similitud

| Versión | Violaciones validación→entrenamiento | Violaciones prueba→entrenamiento |
|---|---|---|
| Asimétrica (original) | 1 | 1 |
| Simétrica (corregida) | 0 | 0 |

Ni el pHash ni el embedding de una imagen volteada son simétricos: pHash(volteo(A)) no es el volteo bit a bit de pHash(A). Por eso sim(A, volteo(B)) ≠ sim(volteo(A), B), y la agrupación (que solo miraba i < j) y la verificación (que mira todas las combinaciones) obtenían números distintos para el mismo par.

**5. Corrección.** La similitud ahora es el máximo de las tres comparaciones, simétrico por construcción:
```python
cos = np.maximum.reduce([a @ E[cols].T, a @ F[cols].T, af @ E[cols].T])
hm  = np.minimum.reduce([ham(pa, P[cols]), ham(pa, PF[cols]), ham(paf, P[cols])])
```

**6. Lección.** Una partición sin fuga necesita una verificación independiente que recalcule las similitudes entre particiones y detenga el programa si encuentra un caso. Además, antes de evaluar los pares en una sola dirección (i < j) para ahorrar cómputo, hay que comprobar que la medida de similitud sea simétrica.

### H2-2. El inventario suponía que todos los archivos eran imágenes válidas {#h2-2}

**1. Prompt.** El mismo mensaje citado en [H2-1](#h2-1) (código generado en la misma respuesta).

**2. Respuesta de la IA (parte relevante).** `modulo2/src/m2/inventario.py`, primera versión, sin ningún manejo de errores:
```python
with Image.open(p) as im:
    ancho_arch, alto_arch = im.size
im = abrir_rgb(p)
```
La IA tomó como cierta la descripción del artículo («7.286 imágenes JPEG»), sin prever archivos dañados.

**3. Sospecha.** Al ejecutarlo sobre los datos reales se detuvo en la imagen 111 de 7.286: `PIL.UnidentifiedImageError: cannot identify image file '...\other_activities\img_13318.jpg'`.

**4. Evidencia.** Con el inventario corregido: 10 de los 7.286 archivos (4 de `turning`, 6 de `other_activities`) tienen tamaño normal (39.889–51.288 bytes), pero su contenido son solo bytes en cero (`data/processed/archivos_ilegibles.csv`). Lista completa en el registro, sección 6.1.

**5. Corrección.** El inventario excluye y documenta los archivos ilegibles en lugar de detenerse, identifica el formato real por los primeros bytes (función `formato_real`) y fuerza la decodificación completa para detectar también archivos truncados. Se probó con un archivo vacío, uno con cabecera HEIC y un JPEG truncado plantados a propósito: los tres se detectan y se clasifican bien.

**6. Lección.** La documentación de un conjunto de datos no garantiza su contenido. El primer paso con datos reales debe ser defensivo: leer cada archivo completo, registrar las fallas y reportarlas, en vez de detenerse o descartarlas en silencio.

### H2-5. Umbral de coseno sobre características no negativas {#h2-5}

**1. Prompt.** El mismo mensaje citado en [H2-1](#h2-1) (código y configuración generados en la misma respuesta).

**2. Respuesta de la IA (parte relevante).** En `configs/m2.yaml`: `registro_coseno: 0.85` y `umbral_coseno: 0.94`, con el comentario «Umbrales que DEFINEN un duplicado. Calibrar con figM2-5 antes de fijarlos». El código comparaba los embeddings de ResNet-18 normalizados, sin centrar. La IA fijó umbrales «provisionales» suponiendo que el coseno entre imágenes no relacionadas estaría lejos de 0,85.

**3. Sospecha.** En la primera corrida real, 13.659.949 pares superaron 0,85 (más de la mitad de los ~26,5 millones posibles) y `pares_candidatos.csv` pesó 899 MB. Un conjunto en el que la mitad de los pares son «casi duplicados» no tiene sentido.

**4. Evidencia (experimento con 200.000 pares aleatorios).** Coseno crudo: p1 = 0,704, mediana = 0,851, p99 = 0,933. Mínimo de las características: 0,0, porque salen de un *average pooling* después de una ReLU. Dos vectores con todas sus componentes ≥ 0 forman un ángulo de 90° como máximo, y en la práctica mucho menos, así que su coseno es alto aunque las imágenes no tengan relación. Al restar el vector promedio antes de normalizar (coseno centrado), la mediana entre pares aleatorios baja a 0,020 y el p99,9 a 0,827.

**5. Corrección.** Usar el coseno centrado y elegir el umbral a partir de su distribución en pares aleatorios y de una revisión visual de pares por franja (registro, sección 7). Corrección en el código: `duplicados.py` usa el coseno centrado (registro, sección 10).

**6. Lección.** Antes de fijar un umbral de similitud, hay que medir la distribución de la similitud entre pares no relacionados (la distribución nula). Los umbrales de coseno no se pueden trasladar de un espacio de características a otro, y las características no negativas, como las de las capas ReLU, deben centrarse.

*Alcance de la lección.* El hallazgo se refiere al uso de umbrales sin calibración en estas características y estos datos. Centrar cualquier representación no constituye una regla universal.


### H2-6. Umbral de pHash tomado como estándar {#h2-6}

**1. Prompt.** El mismo mensaje citado en [H2-1](#h2-1).

**2. Respuesta de la IA (parte relevante).** `umbral_hamming: 6` y `registro_hamming: 12` en `configs/m2.yaml`. En el registro, la tabla de detectores afirmaba que el pHash detecta «recompresión, volteos, cambios leves». Es un umbral habitual en la detección de casi duplicados con pHash de 64 bits, pero no se midió en estos datos.

**3. Sospecha.** Al estudiar H2-5 se cruzaron los pares de pHash con el coseno centrado.

**4. Evidencia.** En 200.000 pares aleatorios, el percentil 0,1 de Hamming ya es 4 y el percentil 1 es 10. Entre todos los pares con Hamming ≤ 6, solo el 42 % de los que tienen Hamming 6 son de la misma clase, frente a un ~21 % esperado por azar, y el 96 % tiene coseno centrado < 0,85. Incluso con Hamming 0 (hash idéntico), el 25 % de los pares tiene coseno centrado < 0,85 (registro, tabla 7.2). Las imágenes de este conjunto (mismo interior del vehículo, mismo encuadre) producen hashes perceptuales muy parecidos aunque la escena cambie.

**5. Corrección.** El pHash deja de ser un criterio para agrupar y queda solo como dato descriptivo.

**6. Lección.** Igual que H2-5: un umbral «estándar» de la literatura o de la práctica habitual se valida con la distribución nula del propio conjunto antes de usarlo.

### H2-7. «Giro» tratado como maniobra legítima sin verificar su contenido {#h2-7}

**1. Prompt.** «la propuesta de distribucion fue aprobada, me toco ser la persona b entonces quiero indicaciones para que me ayudes a realizar mi parte».

**2. Respuesta de la IA (parte relevante).** En la guía de trabajo (documento del proyecto «Guia Persona B - Modulo 2 y matematica comun», sección 7): «Agrupación sugerida: *sin alerta* = conducción segura, giro (girar es una maniobra legítima); *con alerta* = escribir, hablar, otros riesgosos». En las hipótesis de dificultad de la sección 2 de la guía también se dice: «"giro" vs. "conducción segura" (diferencia sutil en las manos/volante)».

**3. Sospecha.** Al confirmar que el 91 % del conjunto viene de State Farm, se cruzaron las clases de ambos conjuntos.

**4. Evidencia.** Con `driver_imgs_list.csv` de State Farm, 1.187 de las 1.339 imágenes de `turning` (88,6 %) corresponden a la clase c7 *reaching behind* (estirarse hacia el asiento trasero), que es una distracción, no una maniobra de conducción (registro, sección 9). La IA infirió el significado de la clase a partir de su nombre y de la descripción del artículo, sin mirar las imágenes.

**5. Corrección.** Se corrigieron la guía y la política de alertas: con el significado real, «giro» dispara alerta. Se mantuvieron las 5 clases publicadas, sin separar *reaching behind* del giro real (registro, sección 10).

**6. Lección.** El significado de una etiqueta no se deduce de su nombre ni de la descripción de los autores: hay que revisar una muestra de imágenes de cada clase (la inspección visual de los ejemplos permite ese contraste) antes de diseñar decisiones de negocio sobre ella.

## Hallazgos respaldados de M3 {#hallazgos-m3}

Las tres incidencias se recuperaron de mensajes, cambios y salidas históricos. Los archivos de prompt se identifican por su ruta y huella; los fragmentos de código siguientes proceden del registro conservado. La identificación de un archivo no significa que se reproduzca aquí la conversación completa. Los fallos se describen como evidencia histórica y no se provocaron de nuevo para redactar esta sección.

### M3-INC-02 — respaldo documental

1. **Prompt literal:** `modulo3/docs/ia/prompt_007_literal.txt`. SHA-256 `60120dfd91bebd4f02e4f8f9fb2996138717161b38e2bd5ad286d8f5bd2b8d84`. Tarea cold-dev y plan final; turno 01a22df3-3187-79d1-9764-0a5805324dd7.

2. **Código generado relevante:** `modulo3/tools/verificar_cold.py`, item `exec-0829512a-65db-4e6d-8afc-f4409103f81c`. Fragmento exacto:

```python
    snap=inventario.ruta_local('.runtime_eda/cold/antes.json');protegidos='sin instantánea local previa'
    if snap.exists():
        antes=json.loads(snap.read_bytes());ROOT=MODULO.parent
        assert all(huella((ROOT/p).read_bytes())==h for p,h in antes['sha256'].items())
        protegidos=len(antes['sha256'])
    reporte={'cohorte':'cold_dev','usuarios':64,'pares_relevantes':relevantes,'candidatos':320,
        'histograma_relevantes':dict(sorted(hist.items())),'sin_relevantes':hist.get(0,0),
        'conteo_independiente_por_usuario':True,'resumen_manual':resumen,'aciertos_primero':primeros,
        'esperanza_uniforme_acierto1':relevantes/(64*5),'protegidos_sin_cambio':protegidos,
        'ajustes':0,'metricas_prueba':False}
    inventario.ruta_local('resultados/cold_v1/verificacion.json').write_bytes(json_bytes(reporte))
```

3. **Detección:** La verificación posterior al plan advirtió la escritura del metadato protegido. La reproducción histórica se hizo en copia temporal, no sobre el resultado congelado.

4. **Evidencia histórica:** `{"archivo": "../../../../modulo3/docs/ia/correccion_plan_v2/incidencia.json", "sha256": "9ea8649cd64c7347f3624e6e5d91089af4e621e858474041dc029d717422ecc4", "incidencia": "verificador_sobrescribe_evidencia_por_metadato_local", "solo_copia_temporal": true, "antes_sha256": "d75d7d5754642f0376469b1e460d01b283c78d241a382dd06c1644279ea6f854", "despues_sha256": "241b7ae1a549f098f43aff2a557d9ee3ac2cba77db3817441f3586bbebcc067c", "campo_resultante": "sin instantánea local previa", "invalidaria_plan_v1": true, "metricas_predictivas_cambiadas": false}`.

5. **Corrección:** Guardia para conservar el archivo existente y comparar contenido numérico sin reescribir el metadato local; ajuste posterior de claves JSON int/string. Items exec-e122fae1-eca9-4857-8a29-89bf94e91144 y exec-5dec3dcc-e4f2-4059-b364-9d3ef3c218b6; test exec-5b64e4d4-82e2-489e-9c01-72538618bde0. Versión corregida f4fb13f; v1 preservada, v2 vigente.

6. **Lección y prevención:** Separar metadatos locales de evidencia congelada; verificar idempotencia en copia. No se afirma cambio de métricas ni se vuelve a ejecutar el reproductor.

### M3-INC-04 — respaldo documental

1. **Prompt literal:** `docs/reporte_final/insumos_locales/base_c/insumos_locales/caceria_v2/prompt_analisis_recuperado_literal.txt`. SHA-256 `c8cedb879b55b8daeee94ca5a4de422a419f0da6ad0914c030e8333e13660ba5`. Solicitud de análisis secundario; texto recuperado literalmente del usuario.

2. **Código generado relevante:** `modulo3/src/m3/analisis_secundario.py`, item `exec-06ae1b8a-bcc4-4f69-95e8-d344f372b32d`. Fragmento exacto:

```python
fallbacks[cohorte][name]=dict(Counter(p['motivos_por_usuario'].values()))
```

3. **Detección:** La primera ejecución histórica falló al procesar uniforme, cuyo esquema no contiene motivos_por_usuario.

4. **Evidencia histórica:** `{"item": "exec-32779987-dfb7-4dbe-9de3-fb022964eb1e", "exitCode": 1, "error": "KeyError: 'motivos_por_usuario'", "alcance": "Antes de escribir resultados derivados; no una nueva evaluación final."}`.

5. **Corrección:** Rama explícita para uniforme, semilla 20261130 y mecanismo uniforme_fijado_sin_personalizacion; item exec-5f367d80-9119-4b37-bbfb-1a8228cded5b. Conservada en 5f59b4e y bitácora ejecución 009.

6. **Lección y prevención:** Validar esquema por estrategia; no imponer metadatos de respaldo a uniforme. Conservar contextos y resultados globales separados.

### M3-INC-05 — respaldo documental

1. **Prompt literal:** `docs/reporte_final/insumos_locales/base_c/insumos_locales/caceria_v2/prompt_analisis_recuperado_literal.txt`. SHA-256 `c8cedb879b55b8daeee94ca5a4de422a419f0da6ad0914c030e8333e13660ba5`. La misma solicitud exigía conservar protocolo y archivos existentes.

2. **Código generado relevante:** `modulo3/.gitattributes`, item `exec-7f546176-c560-4f2a-9c6f-f478738e07fc`. Fragmento exacto:

```python
# Solo entregables nuevos de análisis: preservar bytes/huellas al hacer checkout.
configs/analisis_secundario_v1.json -text
src/m3/analisis_secundario.py -text
src/m3/figuras_analisis_secundario.py -text
src/m3/documentos_analisis_secundario.py -text
tools/analisis_secundario.py -text
tests/test_analisis_secundario.py -text
resultados/analisis_secundario_v1/** -text
reporte/analisis_secundario_v1/** -text

```

3. **Detección:** La guardia esperaba solo README.md y falló (exec-28f56c99-c60b-4cf9-a6dc-f3a46d33cb48). El diff mostró reemplazo de la regla amplia * -text.

4. **Evidencia histórica:** `{"diff_item": "exec-4266e58a-8ca2-46ec-995b-b056f990cb4e", "restauracion_item": "exec-8446b88a-3a1a-4931-8bb4-1dff12481360", "salida": "Regla previa M3 restaurada byte a byte", "regla_previa_commit": "265a7e8"}`.

5. **Corrección:** Restauración histórica exacta desde HEAD, comprobada byte a byte antes del commit del análisis. La regla previa ya cubría archivos nuevos; no se repite la restauración ahora.

6. **Lección y prevención:** Leer reglas existentes antes de añadir archivos con el mismo nombre y controlar el diff protegido. No hay evidencia de cambios en modelos, métricas o protocolo por este incidente.

## Verificaciones y límites de la atribución

Las restricciones de red o permisos, los fallos de acceso y los incidentes de automatización sin una respuesta errónea identificada se registran como incidentes técnicos. Del mismo modo, las inconsistencias de un conjunto publicado por terceros y la naturaleza no documentada de sus registros son problemas de fuente; no bastan para atribuir un error a una herramienta de IA.

Los controles que no detectaron errores también son parte del trabajo: conteos de pares, ejemplos de pérdida, exclusión de vistos, persistencia de modelos y comprobaciones de que el contenido entra en la red. Se documentan como verificaciones, sin convertirlos en hallazgos. Los registros incompletos conservan su condición y no se utilizan para afirmar que se cumple la cobertura de todos los módulos.

La síntesis de esta sección se apoya en los registros originales de uso y en el documento de seis campos de M3 conservado en `docs/reporte_final/insumos_locales/base_c/secciones/10_hallazgos_m3.md`. La evidencia distingue el error, su corrección y el alcance de la comprobación, sin atribuir nuevas mejoras predictivas a estas correcciones documentales.
