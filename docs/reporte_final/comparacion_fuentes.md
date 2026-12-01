# Comparación de fuentes y decisiones de integración

Revisión C, 1 de diciembre de 2026. Los dos Word de Downloads son M2; el nombre de archivo no los convierte en una entrega M1. No se modificaron. Inventario reproducible: `tools/reporte/auditar_word.py`, resultado en [comparacion_word.json](comparacion_word.json).

| Sección | Fuente | Coincidencias | Diferencias | Decisión |
|---|---|---|---|---|
| Identidad | Informe_Sebastian_Estrada_Villa.docx / docs/reporte/informe_modulo2.docx | SHA-256 5e699472540083c69046896823e3f4fa98ccf785b82604071187990a0e257c57, 3.186.780 bytes; idénticos al objeto de 1589543 | Ninguna diferencia de bytes entre estos dos | Conservar Word Final como fuente nativa de B; editar solamente copias ensambladas |
| Versión reducida | Informe_Modulo2.docx | M2, 18 imágenes con las mismas huellas; ecuaciones del reducido presentes en ampliado | SHA-256 26942fe8ec82581082ccec80d9864cbef8f45384b159c4f09fe8d10be4282ca5; 3.178.035 bytes | Conservar como variante de consulta, sin fusionar dos veces M2 |
| Matemática nativa | OOXML de ambos Word | Se detectan ecuaciones OMML, aunque no aparezcan en un extractor de párrafos | Ampliado:112 ecuaciones y40 tablas; reducido:33 y38. Los conteos son objetos, no páginas ni ecuaciones independientes | Preservar Word original y ecuaciones; renderizar las fuentes Markdown actuales con MathML. No afirmar ausencia por extracción de texto |
| M2 científico | Ambos Word y docs/reporte/modulo_2.md | Mismo estudio: referencia, CNN, transfer, resultados, alertas y18 figuras | Word tiene citas resueltas/numeración y anexos; Markdown Final ajusta atribución y estado editorial | Usar Markdown Final de B para ensamblar, con enlace al Word; no recalcular resultados |
| Matemática común | Word ampliado y matematica_comun.md de1589543 | B ya incorpora M1, Adam/Keras y regularización específica | La descripción M3 de sigmoide de salida/dropout sigue imprecisa | En copia: logit, dropout0, BCE ponderada/1104,13→4→1 y2137 parámetros según configuración y código. Mantener AdamW desacoplado y revisión de B |
| Ética | Word ampliado, etica.md y ética específica por módulo | Marco de cuatro ejes y precauciones M2 | La precaución académica no concede permisos de terceros; el reducido no contiene el marco común | Marco común una vez; A/B/C específicos una vez. No afirmar autorización o prohibición general |
| IA/cacería/registro | Anexos Word y Markdown actualizados | Diez candidatos B con seis rótulos; trazas y correcciones documentadas | Final actualiza H2-5/H2-7 y recepción de página; prompts se declaran editados. Rótulos no equivalen a literalidad | Actualizar hechos resueltos, conservar8 respaldos locales y candidatos incompletos; no inventar cobertura M1 |
| M1 | modulo1/informe_cierre_modulo1.md (A,23af971) | Más completo que seis borradores previos | Cinco semillas de validación frente a treinta de prueba; pendientes IA/normativa declarados | Usar cierre; conservar desviaciones, ensamble operativo y atribución. No atribuir Word B a M1 |
| M3 | selección/entradas/red.py, evaluación y análisis guardados | Representante0,30 semillas, misma población, ausencia de mejora global de ranking en prueba | Propuesta histórica común no describe todos los detalles finales | Priorizar implementación/configuración congeladas; no seleccionar otra semilla ni reabrir prueba |
| Bibliografía |38 entradas activas,23 de B y referencias A/C consolidadas | AdamW unificado; todas las claves citadas; CSL APA7 identificado | Persisten incertidumbres editoriales/de acceso enumeradas en auditoría previa | Reutilizar comprobaciones válidas; no declarar38 referencias plenamente verificadas por pasar citeproc |

## Precisiones y pendientes que permanecen

M3 tiene 514 embeddings de usuario de4 dimensiones, cinco embeddings de grupo de4 y Type one-hot de5:13 entradas, oculta4, logit1. La pérdida opera sobre2570 pares train,552 presencias y2018 desconocidos ponderados por552/2018; suma de pesos1104. La media de30 métricas no es un ensemble. La representante0 permanece prefijada; no se recalcularon métricas.

Las referencias de Afridi2025, Kapoor2023, ImageNet/He, Koenker/Bassett y Yu/Moyeed conservan limitaciones de contraste/acceso de la auditoría anterior; confirmar edición de Efron/Tibshirani1993 frente a ficha editorial1994. La Resolución0315 y la revisión primaria de la normativa citada por A siguen pendientes. Esta fase no sustituye esos contrastes por inferencias ni da asesoría normativa.

No se distribuyen automáticamente los Word convertidos, fichas, imágenes, vectores o prompts. El Word Final ya llegó en Git por B; su presencia no prueba permisos de todos sus recursos. El completo local conserva sus vías de consulta y el compartible declara exclusiones.
