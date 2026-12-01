# Consultar y revisar los entregables

**Informe de lectura revisado:** abrir [la edición APA](docs/informe/sitio/index.html). Su [guía de edición y conexión a GitHub Pages](docs/informe/README.md) contiene el procedimiento vigente para regenerarla. M3 se edita en [05_recomendacion.md](docs/informe/fuentes/05_recomendacion.md). Esta edición reemplaza el punto de entrada HTML anterior, conserva los resultados y utiliza explicaciones ampliadas, numeración continua y bibliografía de autor y año.

Los apartados siguientes conservan el registro del ensamblaje académico y de la integración anteriores. Los comandos históricos de ensamblaje no se utilizan para regenerar la edición APA de lectura.

## Registro de entregables e integración

**Punto de entrada vigente, 1 de diciembre de 2026.** Trabajar desde la carpeta principal del proyecto, en `main`. Esta continuación integra Final de B mediante merge normal y conserva los commits de C; los nuevos commits permanecen locales, sin push. No cambiar al árbol temporal para utilizar la aplicación.

## Abrir el informe

- **Académico completo local:** [docs/reporte_final/reporte_final.html](docs/reporte_final/reporte_final.html). Incluye índice de doce partes, fichas, PCA, interpretabilidad y anexos locales. Abrir con un navegador; no ejecuta modelos. Es versión de revisión, no entrega aprobada o publicada.
- **Preparado para compartir:** [docs/reporte_compartible/reporte.html](docs/reporte_compartible/reporte.html). Leer sus [inclusiones y exclusiones](docs/reporte_compartible/manifiesto_contenidos.json): omite material individual/visual que permanece en la versión académica. No distribuir automáticamente el HTML por contener imágenes incrustadas.
- **Qué cambió con los Word:** [comparación de fuentes](docs/reporte_final/comparacion_fuentes.md). Ambos son M2. El [Word Final de B](docs/reporte/informe_modulo2.docx) conserva sus ecuaciones nativas; no se modificó.
- **Qué sigue faltando:** [cobertura del enunciado](docs/reporte_final/cobertura_enunciado.md). No basta contar páginas o imágenes para aprobar el trabajo.

Los HTML y anexos se generan localmente y no llegan con solo Git. En esta máquina ya están disponibles. Para regenerar, con Python y Pandoc disponibles, desde la raíz:

```powershell
python -B tools/reporte/preparar_compartible.py --ensamblaje-local "docs/reporte_final/insumos_locales/base_c"
python -B docs/reporte_compartible/renderizar.py --pandoc "tmp/reporte-pandoc/pandoc.exe"
python -B tools/reporte/verificar_compartible.py
python -B tools/reporte/ensamblar_final.py --pandoc "tmp/reporte-pandoc/pandoc.exe"
python -B tools/reporte/verificar_final.py
```

Pandoc 3.14 está disponible en esa ruta local; no es parte del paquete Git. En otro equipo, indicar la ruta al ejecutable oficial disponible. No instalar ni ejecutar herramientas científicas para renderizar. El paquete canónico de insumos C ya recibido está en `docs/reporte_final/insumos_locales/base_c`; no necesita leer el worktree temporal para estas regeneraciones. Su redistribución requiere revisión separada.

## Abrir y utilizar la aplicación

Desde la raíz, en PowerShell. Si `.venv-app-cpu` no existe, preparar una vez el entorno local:

```powershell
python -B -X utf8 tools/integracion/preparar_entorno.py
```

Activarlo y arrancar:

```powershell
.\.venv-app-cpu\Scripts\Activate.ps1
python -m streamlit run app/Inicio.py --server.address=127.0.0.1 --server.port=8501
```

Abrir **[http://127.0.0.1:8501](http://127.0.0.1:8501)**, URL observada en esta comprobación. Solo responde mientras el proceso está activo; la prueba automática de esta fase se detiene al finalizar. Para detener tu sesión, volver a esa terminal y pulsar **Ctrl+C**. No usar `0.0.0.0` en la prueba local. Si el puerto está ocupado, identificar primero el proceso; no detener procesos ajenos a ciegas.

### Recursos y errores esperados

- **M1:** pronósticos/P90, catálogo y configuración están presentes, pero falta la API/página de A. La pantalla explica la entrega pendiente. No debe generar un pronóstico de sustitución.
- **M2:** necesita `modulo2/models/transfer_final.pt` y `modulo2/resultados/evaluacion.json`, ya incorporados por B. Usa CPU, sin bajar pesos al consultar. Solo subir una imagen propia o cuya utilización esté permitida; no usar ejemplos de State Farm para resolver esta revisión.
- **M3:** necesita ocho archivos adicionales definidos en [el manifiesto de servicio](modulo3/serving/manifiesto.json). En esta máquina fueron recibidos y verificados; Git solo no los proporciona. Para recibir una copia autorizada, sin regenerarla:

```powershell
python -B tools/integracion/recibir_recursos_m3.py --origen "CARPETA_LOCAL_MODULO3"
python -B tools/integracion/verificar_app.py --con-recursos
```

La fuente es una carpeta `modulo3` con los ocho recursos originales, no un ZIP inventado ni una descarga automática. Si faltan, conservar el error de artefacto ausente. No modificar huellas para que pase. [Función y límites de los ocho recursos](docs/integracion/recursos_m3.md).

### Recorrido por los tres módulos

1. **Inicio:** leer el estado de entregas y usar la navegación lateral. Los enlaces al reporte publicado y videos seguirán pendientes hasta disponer de URLs reales.
2. **Demanda y operación:** comprobar que identifica los artefactos recibidos y la API/página pendiente. No hay todavía flujo válido de `forecast`/`size_fleet`. A debe entregar el adaptador, controles y compatibilidad con el entorno común.
3. **Conducción:** subir una imagen permitida con el selector, conservar inicialmente el umbral que entrega B (0,82), revisar clase, cinco probabilidades, score de alerta y superposición Grad-CAM/clase explicada. Revisar orientación y alineación; no interpretar este ensayo como desempeño externo o latencia validada. Cambiar el control de umbral para observar la política existente, sin guardar una nueva selección científica.
4. **Recomendación — usuario existente:** elegir ID, revisar únicamente su historial de entrenamiento, elegir modelo y K=1/2 cuando estén disponibles, pulsar «Recomendar para este perfil». Comparar representante 0, popularidad y kNN. Revisar exclusión de vistos, score y mensaje de respaldo. No son personas físicas distintas confirmadas.
5. **Recomendación — perfil nuevo:** abrir «Perfil nuevo y preferencias», confirmar historial vacío, seleccionar Type y K, pulsar «Recomendar con mis preferencias». Varias selecciones usan OR. Sin preferencias hay popularidad global; con pocas coincidencias la lista se reduce, sin rellenos. No es personalización neuronal ni hereda métricas offline.

## Otros entregables y sus límites de acceso

| Entregable | Qué abrir | Límite |
|---|---|---|
| EDA M3 con salidas guardadas | [Notebook recibido en ubicación canónica](docs/reporte_final/insumos_locales/01_eda_protocolo.ipynb), con un visor de notebooks | Abrir sin ejecutar. El entorno de entrenamiento/EDA no se instala para leerlo |
| Modelos de servicio | [Manifiesto](modulo3/serving/manifiesto.json) y [API](modulo3/docs/api.md) | Solo representante0; no cargar30 redes para servir |
| Ciencia M3 completa | `.runtime-integracion/respaldo-original-20261201/copia/modulo3/` y referencias de respaldo documentadas | Archivo local conservado, no contenido disponible por Git; no ejecutar evaluación final para consultar cifras |
| Resultados/analítica M3 | [Tablas y figuras del informe completo](docs/reporte_final/reporte_final.html#seccion-m3) | Proceden de artefactos guardados; dev/test separados |
| IA y cacería | [Anexos académicos](docs/reporte_final/reporte_final.html#anexos-evidencias), [registro IA B](docs/ia/prompts_modulo2.md), [hallazgos B](docs/alucinaciones/modulo2.md) | Prompts editados no equivalen a literales; faltan respaldos específicos, especialmente M1 |
| Bibliografía | [38 entradas consolidadas](docs/reporte_compartible/referencias.bib), [discrepancias](docs/reporte_final/comparacion_fuentes.md) | Citeproc no acredita fuentes; pendientes editoriales y normativos explícitos |
| Otra máquina | [Guía de compañeros](docs/integracion/guia_companeros.md) | Instalación aislada en este equipo no acredita prueba externa |
| Videos/enlaces | [Configuración](app/enlaces.toml) | Los valores vacíos siguen pendientes; no hay URLs inventadas |
| Preparación de alojamiento | [Guía Cloud](deploy/streamlit/README.md) | Windows comprobado; Linux/Cloud y recursos pendientes, sin despliegue |

## Lista de revisión manual — pendiente de tu comprobación

No se marcan estas filas como aprobadas por el usuario. Registrar cada observación con commit, versión/huella del HTML, sección o caption, pasos, resultado esperado y observado, responsable propuesto y captura permitida. Para fallos técnicos añadir el mensaje exacto sin credenciales, nombres/correos o imágenes de terceros.

| Qué abrir | Qué comprobar | Resultado esperado | Cómo registrar un problema |
|---|---|---|---|
| Índice del completo, doce partes | Navegación, autores, objetivos y enlaces | Cada parte accesible; faltantes visibles | Sección/enlace y destino que falla |
| Comunes y matemática de cada módulo | Ecuaciones legibles, dimensiones y correspondencia con implementación | M3:13→4→1,2137, logit, dropout0, BCE/1104, AdamW; M1 desviaciones conservadas | Copiar ecuación/caption y fuente que contradice; revisión A/B/C |
| M1 datos/modelos/negocio | Tablas, figuras, incertidumbre y supuestos | Cifras del informe de cierre, sin resultados inventados | Archivo/tabla y pregunta concreta para A |
| M2 y Word Final | Tablas, imágenes, orientación, Grad-CAM, captions y referencias | Fuente B íntegra y matemática nativa disponible | Encabezado del Word/figura del HTML; no declarar ausencia solo por extracción |
| M3 resultados y anexos | Dev/test, representante0,30 semillas, cinco casos, concentración, campaña y PCA | Misma población; objetivos fuera de entradas; tasas asumidas, sin superioridad general | Modelo/cohorte/tabla y discrepancia observada |
| Ética, IA y cacería | Seis campos, evidencia, literalidad, categorías y cobertura | No inventar hallazgos; faltantes M1 explícitos | ID de hallazgo, campo y evidencia que falta |
| Bibliografía APA7 | Autores/año, correspondencia de citas, URLs y edición | Referencias identificables; incertidumbres explícitas | Clave BibTeX, dato incorrecto y fuente primaria si está disponible |
| Versión compartible | Exclusiones frente al completo y permisos | No fotos/fichas/vectores/prompts completos ocultos en el HTML | Recurso o dato que requiere revisar distribución |
| App M1/M2/M3 | Recorrido anterior y mensajes ante recursos ausentes | Sin ficción, entrenamiento o descarga al consultar | Sistema/Python, pasos, mensaje y responsable del módulo |
| Reproducción externa/videos | Evidencias efectivamente recibidas | Seguir pendientes hasta recibirlas | Commit, equipo, resultados/omisiones y enlace real |

Para notas locales puede utilizarse `.runtime-integracion/revision_manual_usuario.md`; ese archivo queda fuera de Git por la regla existente. No incluir recursos privados en un issue o mensaje público sin revisar su distribución. La revisión editorial de C no sustituye la aprobación científica de A/B ni tus comprobaciones manuales.
