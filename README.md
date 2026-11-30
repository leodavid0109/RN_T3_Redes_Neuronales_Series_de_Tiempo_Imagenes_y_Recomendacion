# RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion

## Rama de revisión de C: alcance vigente (2026-11-30)

Esta entrega comparte **código y documentación** de la base CPU y de M3. Parte de
`origin/main` en `9423dc0`, incorporando los aportes remotos de A/B sin modificarlos.
Los nueve commits de la rama local original NO son antecesores de esta rama:
contienen derivados y pesos cuya redistribución sigue pendiente de aclaración.

El checkout permite instalar el paquete y abrir Inicio y las tres páginas. **No
incluye los ocho recursos de inferencia M3**: antes de recomendar deben recibirse
localmente, con permiso de uso, y verificar sus huellas. No se generan sustitutos.
La rueda también excluye datos y pesos. No basta este checkout para reproducir
los entrenamientos o la evaluación académica completa.

- [Instalación, recepción local y verificaciones](docs/integracion/revision_envio.md).
- [Guía breve para compañeros](docs/integracion/guia_companeros.md) y [recepción funcional actual](docs/integracion/recepcion_funcional.md).
- [Contrato](docs/integracion/contratos.md) y [recepción actualizada](docs/integracion/entregas.md).
- [API M3](modulo3/docs/api.md), [estado y pendientes M3](modulo3/README.md).
- [Matriz original de planificación](outputs/matrices_trabajo3/Matrices_cumplimiento_Trabajo3_PersonaC.xlsx), sin modificar ni marcar cumplimiento.

```powershell
# Python 3.14, desde la raíz; crea solo el entorno local CPU.
python -B -X utf8 tools/integracion/preparar_entorno.py
.\.venv-app-cpu\Scripts\Activate.ps1
python -B tools/integracion/verificar_app.py
python -m streamlit run app/Inicio.py
```

M1: módulo y handoff recibidos, API pública/página por integrar. M2: API y página
conectadas y comprobadas técnicamente con imagen geométrica; subida manual en navegador pendiente. M3: API y página
implementadas y comprobadas con los recursos locales; sin ellos muestra un error
explicado. No se declara completo el proyecto. No se desplegó app/blog ni se hizo merge.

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
