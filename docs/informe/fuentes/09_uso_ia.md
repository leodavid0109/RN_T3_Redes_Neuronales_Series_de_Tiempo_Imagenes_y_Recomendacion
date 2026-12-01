# 9. Uso de IA {#uso-ia}

Las herramientas de inteligencia artificial se utilizaron como apoyo para programar, proponer comprobaciones, interpretar salidas y organizar la documentación. Su intervención no reemplazó la definición del problema ni la revisión de los resultados. El equipo mantuvo la responsabilidad sobre el tratamiento de los datos, las reglas de evaluación, la selección de modelos y las conclusiones que presenta el informe.

## Herramientas y alcance de la asistencia

En M1 se utilizó Kiro, un agente integrado en VS Code, para elaborar código e informes de pronóstico y operación. El informe de cierre del módulo documenta ensayos en seco que detectaron errores de columnas antes de la evaluación final. La evidencia disponible es una descripción del proceso; no contiene el historial literal completo de las conversaciones.

En M2 se utilizó Claude, de Anthropic, desde su aplicación de escritorio, con acceso al repositorio y a los datos del módulo. La herramienta escribió código y realizó controles en su propio entorno con datos sintéticos o archivos derivados. Sebastián Estrada Villa ejecutó los entrenamientos en su GPU, devolvió las salidas, revisó las figuras y tomó las decisiones de diseño con consecuencias sobre la partición y la política de alerta. El registro general de prompts de este módulo declara que sus textos fueron editados para claridad.

En M3 y en la integración se utilizó Codex para apoyar la auditoría del conjunto, la construcción del protocolo, las referencias, la red, las comprobaciones independientes, la aplicación y el análisis secundario. Los registros distinguen archivos de prompts literales de resúmenes de ejecución. La selección de configuraciones se hizo con validación; el modelo representativo se fijó antes de observar la prueba. La asistencia no se empleó como justificación para sustituir la conclusión experimental desfavorable a la red.

Los nombres anteriores identifican las herramientas documentadas. No se asignan versiones exactas de modelos cuando esas versiones no constan en los registros.

**Tabla IA-T01. Interacciones principales y efecto sobre el trabajo**

| Módulo o etapa | Registro y naturaleza del prompt | Propósito de la asistencia | Comprobación e impacto documentados |
|---|---|---|---|
| M1: pronóstico y operación | Informe de cierre de M1, apartado 10; síntesis de las interacciones con Kiro | Elaborar código, cálculos operativos e informes | El ensayo en seco detectó errores del índice de fechas y del cruce de columnas; el registro no contiene los prompts literales completos |
| M2: planeación e inventario | Registro de prompts de M2, etapas 1 y 2; textos editados por el autor | Organizar el flujo, inspeccionar archivos y construir controles | Se documentaron archivos ilegibles, diferencias frente a la descripción del conjunto y comprobaciones sintéticas de la partición |
| M2: procedencia y alertas | Registro de prompts de M2, etapa 2; síntesis de las consultas y de sus resultados | Contrastar la procedencia de las imágenes y el significado de las clases | El cruce con la lista de State Farm sustentó la revisión de «giro» y su inclusión en la alerta |
| M2: modelos y figuras | Registro de prompts de M2, etapa 3; textos editados | Implementar la referencia, la CNN y el ajuste fino; resumir la comparación | El autor ejecutó las corridas, revisó las salidas y detectó errores de configuración y de etiquetas en figuras |
| M3: inventario y viabilidad | `prompt_001_literal.txt` y `prompt_003_literal.txt` | Auditar los archivos y definir una representación defendible | Los conteos y cruces independientes sustentaron los cinco grupos y la señal de presencia en el historial |
| M3: exploración y protocolo | `prompt_004_literal.txt` | Construir el notebook, las poblaciones y el evaluador | Se comprobaron pares, candidatos, casos manuales y conteos antes de comparar modelos |
| M3: referencias y red | `prompt_005_literal.txt` y `prompt_006_literal.txt` | Implementar popularidad, kNN, contenido de tipo y treinta inicializaciones | Se verificaron pérdida, persistencia y conexión del contenido; se conservó la selección por warm-dev |
| M3: perfiles nuevos y prueba | `prompt_007_literal.txt` y `prompt_008_literal.txt` | Comparar estrategias sin contexto y ejecutar el plan final fijado | Se revisaron denominadores, métricas por posiciones y dispersión entre semillas; los resultados de prueba no se utilizaron para seleccionar otra red |
| M3: servicio y análisis secundario | `prompt_009_literal.txt`, registro de ejecución 009 y prompt literal del análisis | Consultar artefactos, atender preferencias y estudiar segmentos y exposición | Las pruebas de API y página y los controles de conservación detectaron diferencias de esquema y cambios no solicitados en archivos protegidos |

*Nota.* Elaboración propia a partir de `modulo1/informe_cierre_modulo1.md`, `docs/ia/prompts_modulo2.md` y los registros de `modulo3/docs/ia/`. La tabla resume las interacciones y no debe leerse como una transcripción literal. La identificación documental de los archivos M3 se conserva en `docs/reporte_final/insumos_locales/base_c/inventario_ia.json`.

## Aportes y controles humanos

La asistencia facilitó la implementación de herramientas repetitivas y la formulación de comprobaciones. En M2, la combinación de inventario, patrones de nombres, fechas y revisión visual permitió cuestionar la descripción publicada del conjunto; la confirmación de procedencia requirió el cruce con una fuente primaria. En M3, los controles de pares y candidatos ayudaron a mantener la misma población entre modelos, y las verificaciones de pérdida hicieron explícitos los pesos y el denominador utilizados.

La utilidad del código generado dependió de su ejecución y revisión. Un programa que termina sin excepciones puede conservar una fuga de información, un denominador incorrecto o una política de alerta mal definida. Por eso se combinaron ejemplos manuales, pruebas sintéticas, conteos independientes y revisión de casos. Las decisiones sobre clases, particiones y reglas empresariales se mantuvieron bajo responsabilidad del equipo.

La preparación del video y la revisión editorial del informe también utilizaron asistencia para organizar el montaje, la narración, el formato y las comprobaciones de lectura. Estas tareas de presentación se distinguen de los experimentos: no constituyen nuevos entrenamientos, nuevas poblaciones ni evidencia adicional de desempeño predictivo.

## Límites de la documentación

Los resúmenes de ejecución, los prompts editados y los mensajes literales tienen alcances diferentes. Un resumen puede explicar lo realizado sin conservar las palabras originales de una conversación. La existencia de una corrección en el código actual tampoco identifica por sí sola la respuesta que produjo el error. La sección siguiente diferencia los hallazgos con respaldo documental de los registros incompletos y de las comprobaciones en las que no se estableció un error.

La documentación extensa se conserva en los archivos del proyecto. Esta versión presenta la síntesis de uso y los extractos necesarios para comprender los casos, sin incluir conversaciones completas ni datos personales contenidos en los registros de trabajo.
