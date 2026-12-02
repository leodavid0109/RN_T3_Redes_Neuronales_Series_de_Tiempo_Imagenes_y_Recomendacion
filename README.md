# RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion

**Aplicación:** [abrir la app](https://rnt3app.streamlit.app/). La instalación incluye la API, página y recursos de consulta de M1. Para activar M3 en el alojamiento, cargar los ocho recursos mediante **Settings → Secrets**, siguiendo [la guía de aprovisionamiento](deploy/streamlit/RECURSOS_M3.md). Los datos y pesos M3 se conservan fuera del repositorio público. Las menciones de APIs pendientes en los registros históricos siguientes corresponden a fases anteriores.

**Informe revisado:** [reporte publicado](https://leodavid0109.github.io/RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion/), [edición APA local](docs/informe/sitio/index.html), [fuente editable de M3](docs/informe/fuentes/05_recomendacion.md) y [guía de edición y GitHub Pages](docs/informe/README.md).

**Otros entregables y antecedentes:** [Guía de entregables](GUIA_ENTREGABLES.md), [ensamblaje académico histórico](docs/reporte_final/README.md) y [comparación de los Word de M2](docs/reporte_final/comparacion_fuentes.md). La entrega Final de B (`1589543`) se incorporó mediante merge normal, conservando los commits de C.

## Integración de la fase anterior — registro conservado

Carpeta principal en **main**, basada en el main remoto b421fe2 (PR1 ya integrado). Se conservan los aportes de A/B. Los nueve commits locales divergentes y el análisis secundario no se fusionaron: sus referencias y recursos se preservan por separado. Los nuevos commits de esta fase son locales, **sin push ni despliegue**; el remoto todavía no contiene este cierre documental.

M2 y M3 disponen de API/página comprobadas en CPU con artefactos guardados. M1 tiene informe de cierre, handoff, pronósticos/P90 y configuración operativa; faltan forecast/size_fleet y página funcional de A. No se declara completa la app ni la entrega académica.

El checkout de Git no incluye los ocho recursos M3. En esta carpeta se recibieron localmente y se verificaron; no deben añadirse a commits mientras siga pendiente su distribución. No se reentrena ni se descarga al consultar.

- [Guía para compañeros](docs/integracion/guia_companeros.md), [recepción funcional](docs/integracion/recepcion_funcional.md) y [consolidación/respaldos](docs/integracion/consolidacion_main.md).
- [Contrato](docs/integracion/contratos.md), [entregas](docs/integracion/entregas.md) y [ocho recursos](docs/integracion/recursos_m3.md).
- [API M3](modulo3/docs/api.md) y [estado M3](modulo3/README.md).
- [Reporte preparado para revisión](docs/reporte_compartible/README.md), manifiesto de contenidos y HTML local (no publicado).
- [Preparación de Community Cloud](deploy/streamlit/README.md): requisitos Linux propuestos, configuración no activada y verificaciones pendientes; no equivale a alojamiento validado.
- [Matriz original](outputs/matrices_trabajo3/Matrices_cumplimiento_Trabajo3_PersonaC.xlsx), sin modificar.

Desde la raíz, con Python3.14:

    python -B -X utf8 tools/integracion/preparar_entorno.py
    .\.venv-app-cpu\Scripts\Activate.ps1
    python -B tools/integracion/recibir_recursos_m3.py --origen "CARPETA_LOCAL_MODULO3"
    python -B tools/integracion/verificar_app.py --con-recursos
    python -m streamlit run app/Inicio.py --server.address 127.0.0.1

Antes de recibir M3, el comprobador se ejecuta sin --con-recursos y espera el error de ausencia real. Windows utiliza requirements-app-cpu.lock.txt; requirements.txt raíz es la propuesta para Cloud Linux, todavía no instalada allí. No usar el archivo Linux para actualizar el entorno Windows/GPU de B.

## Registro histórico de las fases anteriores

El texto conservado a continuación describe estados anteriores. Los estados,
enlaces a evidencias locales y comandos históricos no sustituyen la guía vigente
de esta rama; algunas evidencias no se redistribuyen aquí.

Proyecto académico que integra pronóstico de demanda y planeación de la operación (M1), clasificación de conducción distractiva (M2) y recomendación de destinos (M3).

A implementa M1; B implementa M2 y redacta la fundamentación matemática común y el marco ético; C implementa M3 y mantiene la infraestructura e integración. Cada integrante entrega los componentes de su módulo. Integrar no transfiere a C las implementaciones pendientes de A o B.

- [Contrato documental de integración](docs/integracion/contratos.md): responsabilidades, interfaces, artefactos y decisiones pendientes.
- [Registro de entregas y observaciones](docs/integracion/entregas.md): evidencias y criterios de recepción por responsable.

Estos documentos distinguen requisitos oficiales, acuerdos del reparto y propuestas técnicas pendientes. Su creación no acredita la implementación ni el funcionamiento de los componentes planeados.

## Integración local CPU

Cascarón Streamlit disponible: Inicio y tres páginas en español, con navegación lateral y estados de entrega pendiente. **Las APIs científicas todavía no están conectadas.** Las comprobaciones CPU de los tres artefactos de M2 pasan con entradas sintéticas; eso no demuestra inferencia completa desde una imagen, Grad-CAM ni desempeño.

Objetivo adoptado por C: Python 3.14 (parche comprobado **3.14.7**), Streamlit **1.67.0**, torch **2.11.0+cpu** y torchvision **0.26.0+cpu**. El entorno GPU de B permanece separado. Entrega indicada: **1 de diciembre de 2026**; no se presume recepción de A/B.

Desde la raíz, seleccionando Python 3.14:

```powershell
python -B -X utf8 tools/integracion/preparar_entorno.py
.\.venv-app-cpu\Scripts\Activate.ps1
python -m streamlit run app/Inicio.py
```

La instalación descarga únicamente las dependencias necesarias; no entrena ni descarga datasets/pesos de modelos. Usa el índice CPU oficial para PyTorch y restricciones para conservar esa build. El cascarón opera localmente sin APIs o resultados simulados.

- Guía de instalación, versiones, comandos y límites (local no distribuido: `docs/integracion/comprobacion_cpu.md`).
- Archivos afectados y cierre de esta fase (local no distribuido: `docs/integracion/archivos_fase_cpu.md`).
- [Dependencias directas](requirements-app-cpu.txt), [lock observado](requirements-app-cpu.lock.txt) y [restricciones CPU](constraints-app-cpu.txt).
- Resultados técnicos de los modelos (local no distribuido: `outputs/integracion/cpu.json`), procedencia de paquetes (local no distribuido: `outputs/integracion/entorno_cpu.json`), pruebas de páginas (local no distribuido: `outputs/integracion/app_test.json`) y arranque local (local no distribuido: `outputs/integracion/servidor_local.json`).
- [Enlaces de reporte/videos](app/enlaces.toml): pendientes hasta que existan. Quarto/APA7, GitHub Pages y Streamlit Community Cloud son el plan de integración/publicación, aún sin desplegar.
- [M3: EDA, particiones y evaluador](modulo3/README.md). Próximo paso: dos referencias; su arquitectura neuronal sigue siendo propuesta.

No se publicaron servicios, imágenes ni modelos. La consulta al profesor sobre procedencia State Farm/condiciones de uso sigue pendiente; omitir ejemplos en pantalla no resuelve esa cuestión.

## Aplicación web

La aplicación del proyecto está disponible en:

**[Abrir la aplicación](https://rnt3app.streamlit.app/)**

Integra los tres módulos del trabajo:

- **Demanda y operación:** pronóstico de pasajeros y dimensionamiento de flota y conductores.
- **Conducción distractiva:** clasificación de imágenes, probabilidades, alertas y mapas de interpretabilidad.
- **Recomendación de destinos:** consulta de usuarios existentes y selección de preferencias para perfiles nuevos.

Se accede desde el navegador, sin instalar el proyecto localmente.

## Enlaces de referencia

- [Reporte del proyecto](https://leodavid0109.github.io/RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion/)
- [Video promocional](https://drive.google.com/file/d/1egGBRxM6E1IR3TlO-mfg7bl_0irg1iUE/view?usp=sharing)
- [Video A](https://drive.google.com/file/d/1FTaNxpyUdQ8ldPV7KNATuXmDS4pJahsl/view?usp=sharing)
- [Video B](https://drive.google.com/file/d/1nRQ0XRRmLmy6uKi1A8Vb1odL9F6_9Zm1/view?usp=sharing)
- [Video C](https://drive.google.com/file/d/1L7Bs9y8uyRFD_1Cz5xWmTz0rmPZHx5Mm/view?usp=sharing)
