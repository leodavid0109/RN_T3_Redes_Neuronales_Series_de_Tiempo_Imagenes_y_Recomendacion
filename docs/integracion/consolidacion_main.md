# Consolidación local de C — 1 de diciembre de 2026

## Estado y fuentes

La carpeta principal solicitada está en main basada en origin/main b421fe2627ab60e9c667b3bd6974c7e9ff873b9c, tras fetch. No había commits remotos posteriores. No se mezclaron los nueve commits de la antigua main local ni el historial de análisis secundario. La infraestructura CPU, paquete y API/página M3 y la recepción M2 ya estaban en el PR1 integrado: se conservan, sin duplicarlos.

Se encontró una fuente M1 más completa que los borradores utilizados en el reporte anterior: **modulo1/informe_cierre_modulo1.md**, ya entregado por A en23af971. Tiene los valores GRU, presupuesto y selección operativa; los trece marcadores antiguos están resueltos. Mantiene cinco semillas de validación frente a treinta de prueba como desviación, y declara faltantes de literales IA/normativa. No se atribuye a A una nueva entrega o aprobación en esta fecha.

Se mantienen la sección/bibliografía/comunes M2 de B (9423dc0) y recepción API/página (25fb276). No se modificaron sus originales. M1 HANDOFF_APP_M1.md propone consumir CSV guardados sin TensorFlow, pero no entrega forecast/size_fleet ni página pública. A debe resolver su adaptador; C no implementa la ciencia pendiente. Handoff A pide numpy2.5.5/pandas3.1.1, frente a2.5.3/3.0.5 comunes comprobados de B: falta confirmar compatibilidad del futuro adaptador.

## Respaldos y cambio de main

- Antigua main014a423 preservada como **codex/respaldo-main-divergente-20261201**.
- Análisis eb8b21a preservado en su rama y en **codex/respaldo-analisis-20261201**.
- Reporte6ac93f2 preservado en su worktree y en **codex/respaldo-reporte-20261201**.
- Copia local: **.runtime-integracion/respaldo-original-20261201/copia/**. Contiene1.620 archivos, aproximadamente54,30MB, comprobados por SHA-256 al copiar; alcance M3 y cambios/sin seguimiento necesarios, no huellas masivas de todo el repositorio.
- Inventario privado: inventario_respaldo.json en esa carpeta. Incluye rutas, tamaños, hashes, estado Git anterior y referencias. Se verificaron explícitamente plan y treinta checkpoints antes del cambio.
- README modificado preservado además en stash **1f5cb53d9e6feed96f82dc25d8d56e05019964fe** y en copia. No se aplicó encima de la nueva main.
- Veinte archivos sin seguimiento colisionaban con archivos de main remoto. Tras verificar la copia, se trasladaron a colisiones/ dentro del respaldo; no se borraron. La nueva main usa las versiones remotas de esas rutas.

Se renombró la referencia main divergente y se creó main desde origin/main, seguida de switch. No se utilizó reset --hard, clean, rebase, force ni eliminación de worktrees. No aplicar automáticamente el stash o fusionar respaldos: revisar diferencias y recibir recursos por el mecanismo documentado.

El primer intento de copia se detuvo al leer una dependencia .deps_eda; el respaldo final la excluye y conserva el incidente. No se siguieron uniones/dependencias externas ni se borraron sus destinos. El reporte académico completo y sus insumos privados permanecen en .runtime-integracion/reporte-local/docs/reporte_integrado; la copia de servicio M3 en la raíz contiene solo los ocho recursos recibidos.

## GitHub Desktop

Se abrió GitHub Desktop3.6.11, se seleccionó **Main worktree** del repositorio y se observó **Current branch main**. Desde su menú Repository → Show in Explorer se abrió la ruta principal completa, contrastada con la ruta de Git. Se dejó Desktop seleccionado en ese árbol, sin cuentas/credenciales/configuración global nuevas. Las capturas se observaron en la sesión; no se guardaron archivos de captura.

La ventana muestra cambios sin seguimiento, incluidos recursos locales. No usar “commit de todos”: no se han ocultado datos o resultados mediante exclusiones amplias. Los commits nuevos seleccionan rutas concretas.

## Comprobaciones

- Reinstalación editable del paquete en .venv-app-cpu, sin red/dependencias nuevas/globales. Dos intentos restringidos fallaron al escribir el tracker temporal; el intento autorizado completó instalación. No se borraron auxiliares a ciegas.
- Comprobación aislada desde main: primer intento conservado por fallo temporal al construir rueda; segundo intento completo en .runtime-integracion/recepcion_v1/intento_002/resultado.json.
- **34 tests, cero omisiones:**4 cascarón sin recursos,3 recepción,11 API M3,6 página M3,6 M2/navegación y4 cascarón con recursos. Incluyen errores por ausencia real, bytes geométricos propios, EXIF/CPU/alerta/Grad-CAM, contexto train, preferencias y no carga al navegar. No es evidencia de desempeño o de otro equipo.
- pip check, construcción limpia, instalación externa, importación fuera de raíz y recepción8/8 aprobados. No se regeneraron esperados o artefactos.
- Arranque HTTP loopback y cinco rutas200, cierre comprobado. Un primer cierre fue impedido por permisos de la herramienta; se conservó log, se comprobó identidad del PID propio, se detuvo su árbol y se repitió el control con cierre correcto. No se expuso0.0.0.0 en local.
- Versiones reales: Python3.14.7, Streamlit1.67.0, torch2.11.0+cpu, torchvision0.26.0+cpu, numpy2.5.3, pandas3.0.5, pillow12.3.0. Sin entrenamiento ni nueva evaluación final.

Los logs privados pueden contener rutas y quedan ignorados. El [preflight resumido](../../outputs/integracion/preparacion_local_20261201.json) no incluye secretos ni perfiles. La revisión visual del nuevo reporte tiene su propio registro.

## Reporte y despliegue preparados

[Copia para revisión](../reporte_compartible/README.md): informe actual de A, sección B, método/resultados agregados M3, matemática/ética una sola vez y APA7. El manifiesto distingue41 figuras incluidas para revisar y7 excluidas; cinco fichas, audiencia, vectores, fotos y prompts completos no se incorporan. Los insumos visuales de revisión no se añaden automáticamente a Git. Ocho hallazgos respaldados localmente (M2 cinco/M3 tres), pero M1 sigue sin uno acreditado; tres categorías no subsanan esa falta.

[Alojamiento preparado](../../deploy/streamlit/README.md): requisitos Linux propuestos con ruedas oficiales CPU y huellas, configuración0.0.0.0 preparada pero inactiva, loopback local conservado. Sin Docker/WSL adecuado, instalación/recursos/compatibilidad Cloud pendientes. No workflows de despliegue, secretos reales, servicios externos o publicación.

## Pendientes y próximos pasos

1. A: API/página o adaptador propio, literales IA y revisión científica/normativa; revisar M3.
2. B: revisión de textos/citas/hallazgos y aclaración de procedencia/pesos; evidencia de prueba en otro equipo.
3. C/equipo: revisar el manifiesto compartible, recepción académica de fichas/literales y condiciones de recursos; completar videos.
4. Validar Linux/Cloud y capacidad tras resolver provisión autorizada de artefactos; activar configuración solo en un alojamiento autorizado.
5. Autorizar por separado envío de nuevos commits y publicación. **En esta fase no hay push, despliegue ni blog publicado.**

IDs con avance parcial: C-01/C-03/C-04/C-06/C-07/C-09/C-10/C-11/C-14/C-16 a C-26/C-30. C-08 depende de la entrega A; C-29 sigue pendiente de otro equipo. No se modifica la matriz ni se declara cierre académico por generar HTML o instalar un paquete.
