# Recepción funcional local de los módulos disponibles

Persona C, 2026-11-30. Rama codex/integracion-m3-revision, base compartida93ea248.
Se conservan la main local divergente y sus nueve commits. No se entrenó, ajustó,
descargó pesos o repitió la evaluación final M3. No se publica app/blog ni recursos M3.

## Estados que no deben confundirse

| Módulo | Archivo/API | Artefactos | Carga/cálculo | Página / flujo | Revisión visual | Otra máquina |
|---|---|---|---|---|---|---|
| M1 | Módulo y handoff presentes; no API forecast/size_fleet localizada | Predicciones, P90, catálogo y configuración presentes | No se cargaron Keras ni ejecutó dimensionamiento en esta recepción | Cascarón; informa artefactos recibidos y adaptador pendiente | Estado pendiente revisado, no flujo de pronóstico | Pendiente |
| M2 | API predict y página de B presentes | transfer_final.pt y evaluacion.json disponibles desde Git | CPU, carga segura y cálculo/Grad-CAM comprobados con imagen geométrica propia | Página conectada; API real y presentación comprobadas por AppTest con bytes en memoria | Formulario/controles revisados; subida completa en navegador no confirmada por fallo del selector automatizado | Pendiente |
| M3 | API/página presentes | Ocho recursos exactos recibidos solo en instalación local ignorada | Popularidad, kNN y representante0: pruebas API en CPU, sin ajuste | Ambos flujos AppTest aprobados | Consulta existente y perfil nuevo/Beach, K reducido1 de2, comprobados en navegador local | Pendiente |

La imagen geométrica no es una foto de conductor y no proporciona una etiqueta
de comportamiento real. La recepción M2 demuestra el contrato técnico, no precisión,
calibración, atención semántica del mapa o adecuación operativa en una flota.
Las métricas de desempeño del texto entregado por B son resultados declarados,
no recalculados en esta tarea.

## M1: lo que llegó y lo que falta

Lectura de artefactos existentes, sin recalcular métricas o pronósticos:

| Archivo dentro de modulo1 | Observación verificada |
|---|---|
| resultados/prueba/predicciones_prueba.csv.gz | 7.680 filas,16 rutas, fechas2023-12-02 a2023-12-31; incluye baselines, semillas y ensambles |
| resultados/prueba/predicciones_p90_prueba.csv.gz | 480 filas MLP_P90,16 rutas, mismas fechas; columnas pred y pred_puntual |
| data/processed/rutas_seleccionadas_propuesta.csv | 16 filas/16 rutas; códigos se leen como texto |
| configs/operacion.json | Pronóstico principal, cuantil alto, ocupación, cuota, vehículos, tiempos, balance, conductores y costos |
| HANDOFF_APP_M1.md | Propone consumir predicciones guardadas y recalcular operación con funciones existentes |

`src/m1/operacion.py` define parametros, dimensionar, resumen y plantilla. No son
automáticamente la API contractual. El handoff no define todavía el adaptador
forecast/size_fleet ni entrega una página M1. No se implementaron por C.

Solicitud concreta para **A**, sin enviarla:

1. Entregar/adaptar forecast y size_fleet, con rutas/corte/horizonte30, selección
   explícita de pronóstico/semilla/ensamble y representación del puntual/P90. Evitar
   que una fecha arbitraria parezca una nueva predicción del modelo guardado.
2. Reutilizar sus funciones operativas en su página, documentando controles y
   unidades, incertidumbre y supuestos. La lectura de artefactos es propuesta del
   handoff; no se declara por C que equivalga a inferencia en vivo o aprobación docente.
3. Confirmar dependencias/importación con Python3.14 del entorno CPU: M1 declara
   Python3.12 y versiones numpy/pandas diferentes. Aunque el handoff dice que opción A
   no necesita matplotlib, operacion.py sí lo importa junto a auditoria/utils. No se
   corrigió ni se ejecutó silenciosamente esa dependencia transitiva.
4. Al entregar API, C incorporará únicamente sus paquetes necesarios al empaquetado
   común y comprobará el flujo. Hoy pyproject no empaqueta modulo1.

## M2: recepción técnica sin cambios científicos

Único ajuste en el archivo de B: llamada `preparar_pagina("Conducción", "🚦")`
y eliminación del comentario de firma pendiente. app/pages/2_conduccion.py ejecuta
la página entregada mediante runpy; no duplica su preprocesamiento/alerta/mapa.

Comprobaciones con JPEG propio asimétrico80×48 y EXIF6:

- API acepta bytes; orientación resultante48×80 RGB. Tensor1×3×224×224 float32 finito,
  bicúbica, JPEG calidad90 y normalización contrastados con cálculo independiente.
- Todas las clases del catálogo tienen probabilidades finitas en[0,1], suma1 con
  tolerancia1e-6; clase argmax y clase explicada coherentes.
- Umbral por defecto **0,82**, leído del artefacto guardado. Alerta =
  `1-P(conduccion_segura) >= umbral`. Se prueba la igualdad inclusiva sin seleccionar
  un valor nuevo ni modificar el predeterminado.
- Grad-CAM80×48 float32 finito en[0,1], alineado dimensionalmente con la imagen
  orientada. La comparación con un PNG ya orientado da el mismo mapa con tolerancia1e-6.
  Esto no valida semánticamente qué región debería explicar una conducta.
- Carga con map_location=cpu, weights_only=True, modo eval y tensores CPU. Se usa
  la caché, sin optimizadores o descargas. El mapa necesita gradientes: no se envuelve
  en inference_mode. Los parámetros/buffers permanecen sin actualización.
- Umbral inválido y bytes inválidos fallan; la página muestra el mensaje en español
  «No se pudo procesar la imagen». La excepción de bytes inválidos de la API sigue
  siendo la de PIL en inglés: B puede normalizar su mensaje público, sin cambiar política.
- AppTest entrega bytes en memoria al uploader y ejecuta la API real hasta clase,
  alerta y presentación. El selector nativo no queda probado por esa sustitución.

Solicitud para **B**: confirmar manualmente subida/superposición con imagen propia
o de uso permitido, revisar semántica/limitaciones de Grad-CAM, procedencia y
condiciones de uso pendientes; opcionalmente normalizar errores públicos. No se
identificó en estos controles un motivo para cambiar sus modelos o umbral.

## M3 y aislamiento

La rueda no incorpora los ocho recursos M3; se instala con --target fuera de la
raíz usando las dependencias CPU existentes. Antes de recibir se comprobó un error
real ARTEFACTO_AUSENTE. Después, el receptor validó los ocho archivos contra el
manifiesto versionado. No se cambiaron huellas, candidatos, protocolo o checkpoints.

Once pruebas API y seis de página aprueban contexto exclusivo train, usuarios
desconocidos/nuevos, respaldos, visto/no repetidos, caché/CPU, preferencias OR y listas
reducidas/vacías. El caso dev compara predicciones ya guardadas; no vuelve a calcular
la evaluación final. Navegación con cachés frías comprueba ausencia de torch.load.
Importar torch desde la API M2 no se confunde con cargar un modelo.

## Resultados, incidencia y límites

Comprobación completa: **34 tests aprobados, sin omisiones**:4 cascarón sin M3,
3 recepción,11 API M3,6 página M3,6 M2/navegación,4 cascarón con M3. pip check,
construcción, instalación e importación externa también pasan.

Primer intento conservado: build/lib previo aportó una representación antigua del
manifiesto a la rueda; el receptor la rechazó. No se recibieron recursos M3 ni se
ejecutaron sus tests funcionales en ese intento. Se corrigió **la construcción**:
copia nueva de paquetes declarados y package-data explícito, más comparación exacta
del manifiesto dentro de la rueda. No se relajó el receptor ni regeneraron esperados.
El segundo intento terminó completo. Los logs detallados permanecen locales e ignorados.

Navegador local: M3 existente/red0/K2 y nuevo/Beach/K2→1 comprobados. M2 abrió controles
con umbral0,82, pero el mecanismo automatizado de selección de archivo falló y
perdió su sesión. Se recuperó la página y seguía esperando imagen: **no se acredita
la subida M2 en navegador**. Se conservaron las evidencias AppTest independientes.
Las capturas se mostraron en la sesión; no se publican imágenes o salidas por usuario.
El servidor de revisión se detuvo. No se probó otro equipo ni se instalaron desde
cero todas las dependencias con red.

[Evidencia estructurada](../../outputs/integracion/recepcion_funcional_v1.json),
[guía para compañeros](guia_companeros.md) y [recursos pendientes](recursos_m3.md).

IDs: C-03/C-06/C-07/C-09/C-10/C-12/C-29/C-30 avanzan parcialmente, con alcances
separados. C-08 depende de A. C-29 exige evidencia de otra máquina aún no recibida.
No se acreditan nuevos cumplimientos científicos M3-05/06/12/13 por estas pruebas.
Siguen pendientes segmentos, cinco casos, concentración, campaña, embeddings,
reporte integral y evidencias IA; no se declara M3 o aplicación completos.


## Actualización de consolidación local — 1 de diciembre de 2026

Se conserva el registro anterior como histórico. Fuente M1 localizada: informe_cierre_modulo1.md de A (commit23af971), con GRU/presupuesto completados y treinta semillas de prueba; cinco de validación declaradas. Los trece marcadores de los borradores ya no se consideran entrega faltante. Los prompts literales de sus candidatos IA siguen pendientes según su sección10. B mantiene sección M2/comunes/bibliografía de9423dc0 y recepción técnica de25fb276, sin nuevas aprobaciones científicas.

main local parte de b421fe2; recursos completos de C e historiales divergentes respaldados, sin mezclar sus commits. API/página M3, empaquetado y recepción M2 ya están en esa base; no se recrearon ni se alteraron modelos. La instalación aislada se repitió desde la carpeta principal:34 tests sin omisiones, recepción8/8, ausencia real de recursos, carga CPU, flujos API/AppTest y navegación. Son controles del mismo equipo. No se reentrenó ni se volvió a evaluar prueba.

M1 sigue requiriendo forecast/size_fleet y página o adaptador entregado por A; el handoff de CSV es utilizable como diseño sin TensorFlow, pero C no implementó su lógica pendiente. Hay diferencia de versiones numpy/pandas entre handoff A y entorno común B; no se cambiaron silenciosamente. M2 conserva su umbral y política; no se incorporaron nuevas imágenes. Revisión de derechos/procedencia y prueba externa permanecen separadas de recepción técnica.

La analítica secundaria M3 ya existe localmente; quedan revisión, ensamblaje compartible y evidencias de entrega. [Consolidación y respaldos](consolidacion_main.md), [reporte para revisión](../reporte_compartible/README.md) y [preparación de alojamiento](../../deploy/streamlit/README.md) detallan alcances. No se publicó ni envió esta continuación; no se declaran satisfechos despliegue o cierre académico.

## Recepción documental Final de B y guía vigente — 1 de diciembre de 2026

Se incorporó 1589543 mediante merge normal d68c8b2, conservando f7ff4e9/f3b7bea. Los dos Word recibidos son M2; el de Sebastián coincide byte a byte con el incorporado por B. La entrega actualiza comunes, ética, registros y correcciones H2-5/H2-7; estas correcciones no se siguen describiendo como pendientes. No cambió el servicio científico.

La [guía raíz](../../GUIA_ENTREGABLES.md) enlaza el [informe académico local canónico](../reporte_final/README.md), su [comparación de fuentes](../reporte_final/comparacion_fuentes.md), la versión compartible y comprobaciones manuales pendientes del usuario. Se conservan ocho recursos M3 adicionales, sin publicar. El reporte completo reúne doce partes y anexos locales; Git solo no incluye esos insumos.

M1 sigue pendiente de forecast/size_fleet y página/adaptador de A; no se transfirió esa implementación a C. La evidencia IA M1 no se da por recibida por existir el informe; se conserva la brecha concreta. B revisará adaptaciones y literales/contexto pendientes; C debe completar revisión y evidencias sin inventar hallazgos. C-08, C-27/C-28/C-29 y publicación siguen sin acreditarse. Avance documental parcial en C-16 a C-26 y C-30; no se modifica matriz.

Windows CPU y los 34 controles funcionales previos siguen siendo evidencia válida del mismo equipo. Se comprobó el arranque HTTP loopback en 127.0.0.1:8501; no es prueba en Linux, otra máquina, desempeño ni publicación. Los nuevos materiales se conservan en commits locales; no se hizo push ni despliegue.
