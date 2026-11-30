# Entrega de revisión: código, recursos locales y límites

**Actualización posterior de recepción:** consultar la [guía para compañeros](guia_companeros.md)
y el [informe funcional](recepcion_funcional.md). M2 ya está conectado y comprobado
técnicamente; sus estados de conexión pendiente descritos abajo conservan la
historia del primer envío, no el estado vigente. La incertidumbre de redistribución
M3 se detalla sin prejuzgar autorización/prohibición en [recursos_m3.md](recursos_m3.md).

Fecha: 2026-11-30. Persona C. La entrega completa académica y la redistribución
de sus artefactos **no se dan por resueltas** al compartir esta rama.

## Separación del historial y procedencia

Inicio local: `main` en `014a423`, nueve commits por delante y dos por detrás de
`origin/main`, README modificado y entregables sin seguimiento. Tras fetch, la
base remota observada es `9423dc0`; incluye `23af971` de A y los textos/API de B.
No se hizo pull, merge, rebase, reset, descarte o reescritura del historial.

Los nueve commits locales incluyen filas derivadas del dataset, etiquetas,
vocabularios y pesos M3. La [procedencia registrada](../../modulo3/docs/procedencia.md)
documenta MIT/CC0/restricción comercial incompatibles en la ficha consultada.
Esta tarea no resuelve esa discrepancia: no sube los nueve commits ni sus objetos.
Se creó un árbol de trabajo separado, rama `codex/integracion-m3-revision`, desde
`origin/main`. Se seleccionó código y documentación propios, sin cherry-pick de
los commits que contienen datos/modelos. La rama local main y sus cambios se conservan.

El repositorio remoto consultado es público; su rama predeterminada es main,
`has_pages=false` y la consulta Pages devuelve 404. La base remota no contiene
workflows `.github`. No se añaden workflows, configuración de despliegue o
enlaces de publicación. Esta rama nueva no se usa para configurar Community Cloud;
los ajustes de servicios externos/webhooks privados no son visibles desde esta
comprobación. No se declara haber auditado la cuenta de alojamiento de los integrantes.

Los materiales A/B que ya estaban en origin/main se heredan, sin modificación
ni incorporación desde la copia local divergente. Esto no certifica derechos
de material ya publicado. Continúa la consulta sobre State Farm registrada por B.

## Qué puede reproducirse desde el checkout

1. Instalar el paquete, comprobar importaciones y abrir Inicio/tres páginas.
2. Ver M1 como módulo recibido pero sin API pública contractual; M2 como API
   localizada, con conexión de página pendiente; M3 como API/página implementadas.
3. Sin recursos M3, recibir `ARTEFACTO_AUSENTE` comprensible, sin resultados ficticios.
4. Tras recepción **local** de ocho artefactos exactos, consultar las referencias,
   la representante neuronal0 y preferencias Type OR + popularidad, sin entrenar.

No reproduce por sí solo los entrenamientos, EDA ejecutado o evaluación final.
El notebook se comparte sin salidas, conservando el original ejecutado local.
Los scripts científicos se incluyen como código revisable; no ejecutarlos como
paso de instalación ni reconstruir artefactos congelados para suplir su ausencia.

## Instalación y arranque

Python objetivo 3.14. Entorno existente comprobado en este equipo: parche3.14.7,
Streamlit1.67.0, torch2.11.0+cpu, torchvision0.26.0+cpu. El lock recoge Windows x64;
no es una certificación de Linux, Cloud u otro equipo.

Desde la raíz de un checkout, con Python3.14 seleccionado:

```powershell
python -B -X utf8 tools/integracion/preparar_entorno.py
.\.venv-app-cpu\Scripts\Activate.ps1
python -B tools/integracion/verificar_app.py
python -m streamlit run app/Inicio.py
```

El preparador instala torch/torchvision del índice CPU oficial, luego las
dependencias con restricciones `+cpu`, el proyecto editable y `pip check`.
Comprueba importaciones sin cargar modelos A/B o M3. No descarga datos/pesos.
La instalación completa con red en un entorno nuevo no se repitió en esta tarea;
se comprobó el lock instalado y una rueda local en un directorio aislado.

## Recepción local de M3

Requiere una copia obtenida lícitamente para uso local de los archivos exactos.
No basta descargar otra versión de Kaggle ni disponer solo del checkpoint.
La ruta de origen es una entrada explícita del operador, no una ruta privada
fija del autor. La aclaración de redistribución es una entrega pendiente, no una
autorización que conceda esta herramienta.

[Manifiesto de servicio](../../modulo3/serving/manifiesto.json): versión
`m3-servicio-v1`, ocho huellas, representante0 y relación con protocolo/plan.
Sus rutas relativas a modulo3 son:

- `data/processed/protocolo_v1/catalogo.csv`
- `data/processed/protocolo_v1/train.csv`
- `serving/usuarios.json`
- `models/referencias_v1/popularidad.json`
- `models/referencias_v1/item_knn.json`
- `models/neuronal_v1/entradas.json`
- `models/neuronal_v1/seleccion_final.json`
- `models/neuronal_v1/semillas/s00.pt`

```powershell
# Sustituir el argumento por la carpeta modulo3 local autorizada.
python -B tools/integracion/recibir_recursos_m3.py --origen "RUTA_LOCAL_A_MODULO3"
python -B tools/integracion/verificar_app.py --con-recursos
python -B -m unittest discover -s modulo3/tests -p test_api.py -v
python -B -m unittest discover -s modulo3/tests -p test_pagina_m3.py -v
python -m streamlit run app/Inicio.py
```

La herramienta valida **todos** los recursos antes de copiar; no sobrescribe
archivos diferentes y rechaza enlaces/uniones. No modifica huellas ni consulta
etiquetas retenidas. Es idempotente para archivos idénticos. `--destino` permite señalar la
carpeta modulo3 de una instalación aislada que tenga el mismo manifiesto.
No se ignoran globalmente datos/modelos: los recursos recibidos seguirán visibles
en Git para evitar su inclusión accidental mediante una falsa apariencia de limpieza.
No añadirlos al commit público mientras la redistribución siga pendiente.

El test de concordancia con tres predicciones warm-dev guardadas necesita esos
resultados locales adicionales: puede indicarse `M3_RECURSOS_PRUEBA` como carpeta
modulo3 que los contiene. Sin ellos se informa un test omitido, no aprobado. Esa
variable solo la usa el test; la API no consulta dev/test para recomendar.

## Empaquetado y comprobaciones

```powershell
python -B -m pip wheel --no-deps --no-build-isolation --no-index . -w .runtime-integracion/wheels
python -B tools/integracion/verificar_servidor.py
```

La rueda incluye paquetes explícitos y solo el manifiesto propio como package-data
M3; no incorpora datos/pesos, resultados, treinta checkpoints o ZIP. Se revisan sus
miembros antes del envío. La carga con recursos locales usa el código de inferencia
guardado y conserva CPU, weights_only y carga estricta. Las comprobaciones no
entrenan ni repiten la evaluación final. AppTest comprueba el motor de Streamlit;
HTTP comprueba el servidor, no la interacción visual manual.

`.gitattributes` limita la desactivación de conversión de texto a configuraciones,
código fuente/herramientas congeladas y manifiesto de servicio M3. Evita que
autocrlf cambie los bytes y las huellas al obtener un checkout nuevo en Windows;
no altera la configuración global de Git ni las rutas de A/B.

El comprobador histórico conserva importación externa, tres títulos/navegación,
ausencias/dependencias incompatibles, enlaces y ausencia de carga de torch al navegar.
Ahora espera API M3 localizada, API M2 entregada y M1 pública pendiente. Distingue
el modo sin recursos del modo con recepción local; no elimina errores para pasar.

Las evidencias sanitizadas de esta revisión se registran en
[revision_envio.json](../../outputs/integracion/revision_envio.json), sin datos
por usuario, rutas privadas imprescindibles o resultados nuevos de prueba.

## Pendientes separados por dueño

- **A:** API forecast/size_fleet y página M1, resolver la propuesta de consumo de
  pronósticos guardados del handoff, compatibilidad con CPU3.14 y revisión de M3.
- **B:** corregir en su página la llamada de un argumento a preparar_pagina (el
  estilo común requiere título e icono), entregar recepción funcional de API,
  mapa/alerta y condiciones de procedencia. Sus textos comunes y bibliografía
  ya existen en remoto; aún requieren revisión/ensamblaje, no se anuncian ausentes.
- **C/equipo:** aclaración de redistribución M3; organizar el notebook ejecutado,
  ocho figuras EDA, inventarios/viabilidad, registros IA y evidencias locales en
  una entrega autorizada. No se incorporan indiscriminadamente ahora.
- **M3 académico:** segmentos, cinco casos, concentración, campaña, embeddings,
  reporte integral y evidencias/cacería IA. M3 no se declara completo.
- **Publicación:** app/blog/videos, merge, despliegue y prueba en otra máquina
  permanecen fuera de esta tarea. No se instalan recursos GPU ni se cambia A/B.

IDs atendidos parcialmente: C-01/C-02/C-03/C-04/C-06/C-07/C-10/C-12/C-23/C-29/C-31;
revisión y conservación de M3-02/M3-04/M3-05/M3-06. Versionar la matriz original
no actualiza estados ni demuestra nuevos cumplimientos experimentales.
