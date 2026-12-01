# 6. Aplicación integrada y reproducibilidad {#aplicacion-reproducibilidad}

La entrada es `app/Inicio.py`. El paquete declara explícitamente sus módulos; las páginas no dependen de modificaciones repartidas de `sys.path`. Las APIs son independientes de Streamlit. La aplicación utiliza artefactos guardados, no entrena, descarga pesos o evalúa prueba al interactuar. Las imágenes subidas a M2 permanecen en memoria.

**Tabla APP-T01. Recepción técnica observada en el mismo equipo.** Fuente: registros de integración de C, 1 de diciembre de 2026; no nueva validación científica. La Tabla APP-T01 distingue artefacto localizado de recepción funcional.

| Módulo | Lo disponible | Límite |
|---|---|---|
| M1 | Handoff, pronósticos/P90, catálogo y configuración operativa | Sin API pública forecast/size_fleet ni página funcional de A; la pantalla explica la entrega pendiente |
| M2 | API y página, CPU, bytes, orientación, probabilidades, alerta y Grad-CAM comprobados técnicamente | Prueba sintética propia, no desempeño externo ni latencia; subida manual completa y distribución pendientes |
| M3 | Popularidad, kNN y red representante 0 desde ocho recursos; dos flujos de página | Los recursos se reciben aparte de Git, sin cambiar huellas; no reproducción completa del estudio con solo Git |

La instalación aislada anterior completó 34 pruebas sin omisiones y verificó importación externa. Las revisiones visuales anteriores de M3 y AppTest se mantienen identificadas como pruebas del mismo equipo. Esta fase documental reutiliza esos controles: el commit Final de B modifica documentos, no el código de servicio. La prueba en otra máquina sigue pendiente.

El modo académico M3 excluye el contexto de entrenamiento y conserva scores/desempates/respaldos. La representante 0 es una elección prefijada, no la semilla ganadora de prueba. El flujo de producto filtra Type declarados mediante OR y ordena por popularidad guardada; puede devolver menos de K. Esta política no hereda las métricas offline.

Windows CPU está comprobado con Python 3.14.7, Streamlit 1.67.0, torch 2.11.0+cpu y torchvision 0.26.0+cpu. El archivo Linux de requisitos es una propuesta con ruedas oficiales CPU y huellas; no acredita compatibilidad de Cloud. El entorno GPU de B permanece separado. No se activó la configuración de alojamiento: las pruebas locales escuchan en loopback.

La [guía de uso y revisión](../../GUIA_ENTREGABLES.md) contiene comandos y pasos para detener el servidor. La [guía externa](../integracion/guia_companeros.md) especifica recursos y evidencias para otro equipo. Los enlaces a aplicación publicada y videos están pendientes, no sustituidos por URLs ficticias.
