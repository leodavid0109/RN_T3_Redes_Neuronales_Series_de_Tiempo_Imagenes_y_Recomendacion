# Cacería de alucinaciones: auditoría documental {#caceria}

El mínimo oficial (enunciado, pp. 9–10) es **cinco hallazgos totales, uno por módulo y tres categorías**, con seis elementos por hallazgo. También permite documentar verificaciones y resultados si no se alcanza el mínimo. **Dos por persona es una meta interna**, no el mínimo oficial.

Se distingue respaldo documental de aprobación docente o revisión de los compañeros: no se han recibido esas aprobaciones. No se ejecutaron de nuevo experimentos M1/M2 ni se abrieron nuevamente métricas M3. La tabla siguiente evalúa lo disponible en los archivos, y conserva los campos faltantes sin reconstruir conversaciones.

## Criterio aplicado y procedencia de literales

Un hallazgo respaldado aquí debe contener los seis campos, un prompt citado como literal por su autor, parte relevante de la respuesta/código atribuida a IA y evidencia/corrección localizable. Los extractos de B se reproducen desde su registro de hallazgos; **no son una exportación nueva de la conversación**. Su tabla general de prompts está editada y no se usa para suplir literales. La revisión humana de esa atribución y de los literales citados sigue pendiente.

La existencia de seis encabezados no basta. Un prompt descrito como «pegó la salida» o una imagen no conservada no se reemplaza por un texto imaginado. Las propuestas de umbrales se valoran como decisiones subóptimas documentadas en el contexto de su implementación, no como una afirmación de que cualquier umbral provisional sea una alucinación.

**Tabla IA-T02. Auditoría de candidatos existentes**. Fuente: informe de cierre A, sección10, registro de hallazgos/bitácora/código de B y registros M3.

| ID fuente | Módulo/categoría | Estado de esta revisión | Seis elementos y brecha concreta |
|---|---|---|---|
| A-1 (numeración local del borrador) | M1 / Código | evidencia incompleta | Respuesta/código, sospecha, error de columna, corrección y lección descritos. Falta prompt literal y localización de respuesta original/registro del ensayo |
| A-2 | M1 / Código | evidencia incompleta | Choque de columnas evaluable documentado. Mismos faltantes de literal y respuesta localizada; no repetir evaluación para suplirlos |
| A-3 | M1 / Datos del mundo real | verificación sin hallazgo | Registro lo denomina verificación, no error. Vigencia normativa es una comprobación; no se inventa una afirmación errónea de IA |
| A-4 | M1 / Datos del mundo real | evidencia incompleta | Interpretación normativa pendiente de fuente primaria y respuesta atribuible. No se acredita error solo por discrepancia entre fuentes secundarias |
| H2-1 | M2 / Código | respaldado | Prompt citado, fragmento original, experimento sintético 1/1→0/0, corrección simétrica y lección. Código actual conserva maximum.reduce de tres comparaciones |
| H2-2 | M2 / Código | respaldado | Prompt remite explícitamente a H2-1; respuesta sin manejo de error, excepción, reporte de archivos dañados, corrección y lección. El defecto atribuible es el código, no el daño del dataset |
| H2-3 | M2 / Datos del mundo real | evidencia incompleta | Cita prompt/respuesta y seis campos. El hallazgo describe2.15 en el entorno IA y2.11 en la GPU de B: son entornos distintos, no una contradicción demostrada. Falta salida original fechada y consulta histórica completa; no se certifica la versión vigente de aquella sesión |
| H2-4 | M2 / Datos del mundo real | evidencia incompleta | Conversión binaria/decimal explicada; falta captura original que constituía el prompt y tamaño en bytes para cerrar la comparación |
| H2-5 | M2 / Conceptos y código | respaldado | Prompt hereda H2-1, umbrales/código y distribución nula documentados. Decisión subóptima contextual: usar umbral sin calibración. La bitácora y código centrado actuales respaldan la corrección y B ya retiró el pendiente en su entrega Final (1589543) |
| H2-6 | M2 / Conceptos y código | respaldado | Prompt hereda H2-1; respuesta con umbral y alcance atribuido a pHash, mediciones, paso a descriptivo y lección. No se afirma que centrar todo embedding sea una regla universal |
| H2-7 | M2 / Datos del mundo real | respaldado | Prompt citado y respuesta textual de la guía, sospecha, cruce de clases, corrección y lección. B actualizó la corrección en 1589543; se contrasta con bitácora sección17/API actual: giro participa en alerta |
| H2-8 | M2 / Código | evidencia incompleta | Selección de una opción descrita como prompt; falta contexto literal completo. Revisión visual y agrupación por sesión atribuidas a B, sin nueva auditoría de fotos |
| H2-9 | M2 / Código | evidencia incompleta | Prompt corto citado; falta fragmento exacto de la respuesta/configuración original y contexto de invocación para cerrar trazabilidad. No se borra la corrección documentada |
| H2-10 | M2 / Código | evidencia incompleta | Código y discrepancia de etiquetas explicados; prompt es una narración de envío de resultados, no el original literal |
| M3-INC-01 (ID documental nuevo, no de matriz) | M3 / Código | evidencia incompleta | Conteo por defaultdict: incidencia y corrección descritas. Falta respuesta/código original atribuible enlazado y prompt específico; no se convierte la bitácora en transcripción |
| M3-INC-02 | M3 / Código | respaldado | Prompt 007, código generado exacto recuperado del historial, dos huellas históricas, reproducción en copia y corrección/test. Seis campos en el anexo M3; no se vuelve a provocar el fallo |
| M3-INC-03 | M3 / Código | evidencia incompleta | Error de sintaxis del borrador de figura mencionado en registro de referencias. Falta fragmento de respuesta original y evidencia del error/corrección; no se inventa una ejecución fallida |
| M3-INC-04 (ID documental nuevo) | M3 / Código | respaldado | Prompt literal del análisis recuperado; código asume motivos_por_usuario para uniforme, KeyError histórico y corrección específica localizados |
| M3-INC-05 (ID documental nuevo) | M3 / Código | respaldado | Mismo prompt; respuesta reemplaza regla * -text, guardia/diff detectan el reemplazo y salida histórica confirma restauración byte a byte |

Fuente y alcance de la Tabla IA-T02: `docs/alucinaciones/modulo2.md`, `docs/registro/registro_modulo2.md`, `modulo1/docs1/_borrador_ia.md`, `modulo3/docs/ia/verificaciones.md` y `modulo3/docs/correccion_plan_final.md`, enlazados en el inventario. Los IDs A-/M3-INC son claves editoriales, no nuevos IDs de matriz ni nuevos errores producidos en esta tarea.

## Cobertura de mínimos y faltantes

**Tabla IA-T03. Cobertura documental actual, pendiente de revisión humana de autoría/literales**. Fuente: auditoría anterior; no cuenta verificaciones o candidatos incompletos.

| Control | respaldado | Resultado |
|---|---|---|
| Total mínimo cinco | 8: cinco de B y tres de C (M3-INC-02/04/05) | Mínimo numérico documentado; no aprobación docente |
| Uno M1 | 0 | Falta cerrar al menos un candidato con prompt/respuesta/evidencia |
| Uno M2 | 5 | Documentación de B; revisión de literales/atribución pendiente |
| Uno M3 | 3 | Código y fallos recuperados del historial, seis campos documentados; revisión humana pendiente |
| Tres categorías | Código, Conceptos, Datos del mundo real | Cobertura documental de tres; las etiquetas se justifican por la naturaleza del error, no por cumplir un cupo |
| Dos por persona | No es control oficial | Meta interna; no altera los mínimos del enunciado |

**La cacería conjunta no se declara cumplida**: falta cobertura de M1. Ocho registros respaldados no sustituyen un hallazgo en cada módulo. La literalidad externa no se certifica por esta revisión; los extractos se presentan con la atribución y el alcance indicado.

## Incidentes y verificaciones que no se cuentan

El build con manifiesto obsoleto, el selector automatizado de archivos que falló, restricciones de permisos/red y fallas de acceso a páginas son incidentes técnicos: no hay una respuesta IA errónea identificada que permita contarlos. La naturaleza real/sintética y licencia no determinadas son incertidumbres de fuente. El desacuerdo entre datos y publicación de terceros tampoco es por sí solo un error de IA.

Las hipótesis expresadas como tales y luego descartadas no se cuentan automáticamente. Por ejemplo, el registro de B descarta la hipótesis de ráfagas por nombres consecutivos. En M3 se conservan controles de pérdida, contenido, ranking y conteos sin error; son verificaciones legítimas cuando faltan hallazgos.

## Registro de seis campos preservado

El archivo local `insumos_locales/hallazgos_B_extractos.md` conserva extractos sin reescribir de H2-1/2/5/6/7, incluyendo los seis campos. Para las referencias a «igual que H2-1», se conserva el vínculo explícito y no se escribe otro prompt. Las notas de actualización de C están separadas: el código actual de duplicados usa coseno centrado y pHash descriptivo, y la política actual de alerta difiere de la sugerencia inicial. No se sobrescribió el original de B.

Antes de publicar, B debe revisar las frases históricas pendientes y la atribución/literalidad de los extractos; A debe aportar literales/evidencia; C mantiene incompletos M3-INC-01/03 y somete los tres respaldados a revisión. Si no existen, se reportarán las verificaciones y faltantes tal como permite el enunciado.

La actualización del 1 de diciembre de 2026 conserva las conclusiones históricas anteriores en el commit a116d49. El [anexo de seis campos M3](#hallazgos-m3) y registro estructurado (evidencia local no adjunta) justifican el cambio de estado, sin contar controles documentales de esta tarea como errores de un módulo.

Los cinco extractos completos de B (evidencia local no adjunta) conservan prompt/respuesta y seis campos con su atribución original. H2-5 conserva su pendiente histórico: el coseno centrado y pHash descriptivo posteriores constan en código y bitácora. H2-7 se contrasta con la política posterior 1-P(conducción segura), que incluye giro. Ninguna de estas comprobaciones equivale a nueva ejecución científica o aprobación de B.


Alcance compartible: los ocho estados respaldados se refieren a la auditoría local de evidencia. Los prompts literales, extractos completos y salidas individuales no se adjuntan a esta copia; no se presentan como un paquete público autónomo de acreditación. M1 conserva tres candidatos incompletos y una verificación sin hallazgo en su informe de cierre actual. Sigue faltando cobertura M1.

B mantiene seis campos en sus diez candidatos; su registro de prompts declara edición para claridad, por lo que no se convierte en un literal original por estar dentro de Word. Las categorías del enunciado son Matemáticas, Código, Datos del mundo real, Bibliografía y Conceptos: se exigen al menos tres. No se inventan hallazgos para cubrir M1.
