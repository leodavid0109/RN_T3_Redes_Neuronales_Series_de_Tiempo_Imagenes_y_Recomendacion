# M3 en la rama de revisión

Código propio de inventario, viabilidad, EDA, preparación/evaluación, referencias,
red con contenido y API. Esta entrega separa su revisión del permiso pendiente
de redistribución de datos y pesos. No ejecutar de nuevo entrenamiento o prueba
como parte de instalar o abrir la aplicación.

- [Guía de instalación/recepción](../docs/integracion/revision_envio.md).
- [API y política de preferencias](docs/api.md).
- [Caso de uso](docs/caso_uso.md), [procedencia](docs/procedencia.md), [diccionario](docs/diccionario.md).
- [Protocolo documentado](docs/protocolo.md), [plan de referencias](docs/plan_referencias.md), [plan neuronal](docs/plan_neuronal.md).
- [EDA en código](notebooks/01_eda_protocolo.ipynb), copia sin salidas. El cuaderno ejecutado y las figuras originales se conservan localmente; no se reejecutó para esta entrega.

Solo se incluye el manifiesto de servicio (huellas y metadatos propios), no los
ocho recursos que identifica. La recepción local verifica los recursos exactos;
no regenera splits, candidatos, codificadores, modelos o resultados.
Los documentos de método conservan enlaces históricos a artefactos **locales
no distribuidos**; esta rama no se anuncia como reproducción del estudio completo.

Los segmentos, cinco casos, concentración, campaña, embeddings y borrador integral
ya existen en el archivo académico local, según la actualización siguiente. Quedan
revisión cruzada de A y recepción de evidencias IA; la API y sus pruebas funcionales
no acreditan por sí solas esos requisitos académicos.


## Estado consolidado de C — 1 de diciembre de 2026

API/página integradas con modelos guardados y representante0 prefijada. Popularidad, kNN, red/30semillas y evaluación final ya se ejecutaron en fases anteriores; **no se repiten aquí**. La red no mejoró el ranking global de prueba frente a referencias en este experimento. Segmentos, cinco fichas, concentración, campaña y PCA existen en el archivo académico local; no se describen como inexistentes ni se regeneran para publicar.

La ciencia completa y sus historiales se conservan en las ramas de respaldo y en .runtime-integracion/respaldo-original-20261201/copia/modulo3. Esa ruta es local e ignorada, no un recurso disponible con Git. El reporte académico anterior permanece en el worktree reporte-local; la nueva [copia preparada para revisión](../docs/reporte_compartible/README.md) reúne método y agregados, con exclusiones explícitas. Las cinco fichas, vectores/PCA y literales requieren recepción académica permitida separada; la copia no los acredita por sí sola.

Los ocho recursos de servicio permanecen fuera del versionado nuevo y se reciben con [el mecanismo local](../docs/integracion/recursos_m3.md). No se cambian hashes ni modelos para servir. Preferencias Type OR+popularidad sigue separada de métricas offline. Quedan revisión de A, bibliografía, cacería conjunta sin M1 acreditado, videos, distribución de recursos y evidencia externa; no M3 completo.

## Modificación en vivo (variaciones)

M3 no tiene `--set`: sus datos y pesos no están en el repositorio público, así que no se reentrena en vivo. Las variaciones se hacen en la página de Recomendación de la app (`py -m streamlit run app/Inicio.py` desde la raíz). Resultados de prueba (warm-test, 86 perfiles):

| Variación | Qué predecir |
|---|---|
| K de 1 a 2 | Recall sube (0,28 → 0,55), precision baja un poco, cobertura sube |
| K = 3 o más | Error `K_SUPERA_CANDIDATOS` en perfiles con pocos candidatos: es lo correcto, no se rellena la lista |
| Usuario sin historial (perfil nuevo) | Se usa popularidad (Kerala primero); kNN y la red caen al mismo respaldo |
| Perfil nuevo con preferencias | Se filtran destinos por tipo y se ordenan por popularidad |
| Cambiar de modelo (popularidad, kNN, red) | Popularidad y kNN empatan en NDCG@1 (0,279); la red queda por debajo (0,244); kNN reparte más (HHI 0,27) |

Parámetros documentados de la red: `configs/neuronal.json` (embedding 4, AdamW, `epocas_max` 100, `paciencia` 12, K = [1, 2]).
