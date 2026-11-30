# API pública y página M3

**Alcance vigente de esta rama:** código y manifiesto propios; los ocho recursos
de inferencia se reciben de una copia local autorizada. La rueda de revisión no
incluye datos ni pesos. Véase la [guía de recepción](../../docs/integracion/revision_envio.md).
Las evidencias enlazadas de fases anteriores permanecen locales, fuera de esta
rama; los resultados allí descritos no son comprobaciones nuevas de este envío.

Recepción posterior: [guía para compañeros](../../docs/integracion/guia_companeros.md)
y [recepción funcional](../../docs/integracion/recepcion_funcional.md), con M2
conectado técnicamente y M3 probado en una instalación aislada del mismo equipo.
Las menciones anteriores de conexión M2 pendiente se conservan como historia.

Implementación de C, 2026-11-30, usando artefactos guardados. API independiente de Streamlit: `from modulo3.api import ...`. No entrena, descarga archivos, selecciona nuevas configuraciones o escribe resultados experimentales al consultar. La red inicial sigue siendo la **representante 0**, prefijada antes de evaluar; no se cambia de modelo por los resultados de prueba.

## Contrato definitivo de esta integración

| Función | Entradas | Salida |
|---|---|---|
| `list_preferences()` | Ninguna | `list[dict]` con `id`, `nombre`, `categoria="Type"`, `valor` original |
| `list_users(*, con_contexto=None)` | `None` o bool; filtro basado solo en train | Lista nueva de IDs str opacos, sin nombres/correos/roles |
| `get_history(user_id)` | ID str registrado o `None` explícito para nuevo | DataFrame de contexto train; nuevo → vacío con esquema |
| `recommend(usuario_o_perfil, K, *, modelo=None, modo=None)` | ID str o perfil `{user_id: str | None, preferencias: list[str]}`; K entero positivo | DataFrame de recomendaciones y metadatos documentados |

IDs reconocidos: 999 registros del dataset, **no personas físicas distintas confirmadas**. 514 tienen contexto train; el resto se reconoce sin contexto. El registro de servicio usa solo UserID, no roles o tamaños de verdad. Un str no registrado produce error; no se transforma silenciosamente en perfil nuevo. Un dict debe incluir `user_id`; `None` identifica expresamente un perfil nuevo. Preferencias omitidas equivalen a lista vacía. Se rechazan claves extras, preferencias repetidas/desconocidas o formatos inválidos.

Historial: columnas `destino_id: string`, `destino: string`, `calificacion: Float64` y `fecha: string`. Las dos últimas son **pd.NA** porque el contexto servido conserva presencias, no fechas/calificaciones. Nunca se usa historial reservado para completar o personalizar. El DataFrame contiene solamente grupos observados en entrenamiento para ese ID y se devuelve como objeto nuevo.

Recomendaciones: `destino_id: string`, `destino: string`, `score: float64` finito, `posicion: int64` desde 1 y extensión `tipo: string`. Cada grupo aparece una sola vez; no se repiten variantes DestinationID. Son tablas nuevas, ordenadas y con esquema incluso al quedar vacías.

## Modelos y modo académico

`modelo`: `red`, `popularidad` o `knn`. `modo`: `academico` o `preferencias`.

- Entrada str sin opciones: académico, red0. Entrada dict sin modo: preferencias + popularidad. `modelo=None` resuelve según ese modo; no significa selección predictiva automática.
- Académico: candidatos = catálogo menos contexto train. K positivo, no bool y no mayor que candidatos. K excesivo genera error; no se rellenan/acortan silenciosamente listas. La comparación offline utilizó K1/2, aunque la consulta pueda pedir otra longitud disponible.
- Red: carga solo `s00.pt`, reconstrucción segura con `weights_only=True`, CPU, state_dict estricto y eval. Mismos codificadores/selección, sin ajustar otra vez. Score = logit de señal implícita.
- Popularidad: JSON guardado de usuarios distintos train por grupo. No usa Popularity original ni recalcula frecuencias con dev/test.
- kNN: JSON seleccionado k2/λ0. Score colaborativo = suma de similitudes coseno con el contexto permitido.
- Respaldo kNN: `sin_contexto` o `sin_senal_colaborativa` → popularidad. Red: `usuario_sin_embedding` o `sin_contexto` → popularidad. Nunca se utiliza una fila aleatoria como personalización nueva. El modelo efectivo y la escala cambian explícitamente en los metadatos. Un perfil reconocido sin contexto usa esa política; su ID no se considera desconocido.
- Con contexto vacío, la red no necesita cargar el checkpoint para devolver el respaldo: usa sus frecuencias/codificadores guardados y no llama al forward. No se sustituyen fallos de artefactos por respaldos ficticios.

Se reutilizan `cargar_modelo`/`puntuar`, `cargar_checkpoint`/`puntuar_red` y `ordenar_scores` del código congelado, sin modificarlo. La API construye únicamente consultas de contexto/candidatos y un contrato transitorio sin relevantes para ordenar; **no llama a evaluar_rankings**. Orden: score descendente, ID ascendente en empates.

## Preferencias declaradas + popularidad

**Política de producto adoptada expresamente por el usuario en esta tarea**, no un acuerdo atribuido a A/B:

1. Opciones reales: Adventure, Beach, City, Historical y Nature, tomadas de Type. IDs estables `type:` + valor con codificación URL; etiquetas originales, sin equivalencias semánticas inventadas o traducciones no verificadas.
2. Varias selecciones se combinan con **OR**. Se excluye el contexto train también para usuarios existentes. Coincidencias se ordenan por popularidad train guardada. Sin preferencias se usa popularidad global, manteniendo la exclusión de vistos.
3. K positivo solicitado puede superar las coincidencias: devuelve menos filas y explica K solicitado/efectivo y motivo. Si no quedan coincidencias tras excluir contexto, devuelve tabla vacía explicada. No agrega otro Type para completar la lista.
4. Este modo acepta únicamente `modelo=None` o `popularidad`. Pedir red/kNN en él es un error claro; tampoco se ignoran preferencias al solicitar modo académico.

Implementación equivalente: ordenar el universo sin vistos mediante frecuencias independientes de cada candidato y luego filtrar Type. Esto produce exactamente el mismo orden que filtrar antes y ordenar por esas frecuencias; permite reutilizar el desempate común sin modificar el contrato académico congelado.

**No es personalización neuronal.** Cambia candidatos y no fue evaluada por el protocolo offline. No se le atribuyen métricas cold-test ni se inventan preferencias a partir de etiquetas retenidas. No se implementó temporada: el alcance adoptado es exclusivamente Type.

## Metadatos y errores

`df.attrs['m3']` es un dict nuevo y serializable. La página lo captura antes de seleccionar/renombrar columnas, y lo usa separadamente de la tabla.

| Metadatos | Significado |
|---|---|
| `modelo_solicitado`, `modelo_efectivo` | Modelo pedido y mecanismo que realmente produjo el orden |
| `semilla_solicitada`, `semilla` | 0 para solicitud neuronal; semilla efectiva None si el orden vino de popularidad |
| `respaldo`, `motivo_respaldo`, `motivo_modelo` | Activación y motivo real, sin ocultar popularidad como red |
| `k_solicitado`, `k_efectivo`, `lista_reducida`, `motivo_lista` | Completa, menos coincidencias o ninguna tras excluir contexto |
| `catalogo_total`, `grupos_contexto`, `candidatos_antes_preferencias`, `cantidad_candidatos` | Tamaños calculados sin verdad reservada |
| `modo`, `etiqueta_modo`, `preferencias_type`, `procedencia_orden` | Política de orden y selecciones declaradas |
| `escala_score`, `evaluacion_offline_del_filtro` | Escala efectiva; el filtro no tiene métricas offline atribuidas |
| `protocolo_origen_sha256`, `plan_origen_sha256`, `version` | Trazabilidad a decisiones/artefactos, sin abrir etiquetas al servir |

`ErrorM3` deriva de ValueError y expone `codigo`. Códigos: `USUARIO_DESCONOCIDO`, `PERFIL_INVALIDO`, `PREFERENCIA_DESCONOCIDA`, `K_INVALIDO`, `K_SUPERA_CANDIDATOS`, `SIN_CANDIDATOS`, `MODELO_INVALIDO`, `MODO_INVALIDO`, `ARTEFACTO_AUSENTE`, `ARTEFACTO_INCOMPATIBLE`. Artefactos ausentes, huellas/dimensiones/entorno incompatibles se explican; no se generan resultados de sustitución. Datos/modelos se verifican al cargarse y se reutilizan en memoria: si se reemplazan en disco, reiniciar el proceso para una nueva recepción; no hay recarga científica silenciosa.

## Recursos y empaquetado

[Manifiesto de servicio](../serving/manifiesto.json): ocho artefactos requeridos, derivados del plan final intacto. Registro (local no distribuido: `../serving/usuarios.json`): solo IDs. El constructor [preparar_servicio.py](../tools/preparar_servicio.py) verifica huellas y extrae únicamente UserID; no altera originales, entrena o evalúa. Ya se ejecutó; la UI nunca lo llama.

Cachés en memoria con bloqueo: catálogo/registro/contexto, dos JSON clásicos, codificadores y una red. Importar API/listar preferencias o IDs no importa Streamlit ni torch. Torch y red se cargan solo al necesitarlos; no se deserializan las treinta redes. Se preserva el RNG del proceso al reconstruir para cargar. No se guardan consultas ni nuevos perfiles en disco.

Pyproject usa lista **explícita** de paquetes, sin búsqueda recursiva de entornos/datos. En esta rama package-data M3 incluye **solo serving/manifiesto.json**. Los ocho recursos se reciben localmente según la guía, sin publicarlos con el código. La rueda de la fase local anterior sí incorporaba recursos: esa composición no se redistribuye aquí. La comprobación local no certifica funcionamiento en otra máquina.

## Ejemplos y comprobación

Desde la raíz, entorno CPU existente activado:

```powershell
python -B -m pip install --no-deps --no-build-isolation -e .
python -m streamlit run app/Inicio.py
python -B modulo3/tools/comprobar_api.py
python -B modulo3/tools/comprobar_api.py --solo-api
```

No se instalan nuevas dependencias: Python3.14.7, torch2.11.0+cpu, pandas3.0.5 y Streamlit1.67.0 existentes. Para preparar otro entorno, seguir los [requisitos CPU](../../requirements-app-cpu.txt) y [restricciones](../../constraints-app-cpu.txt), conservando builds CPU; esta tarea no instaló dependencias o tocó GPU/globales.

```python
from modulo3.api import list_preferences, list_users, get_history, recommend

preferencias = list_preferences()
historial = get_history('1')              # solo contexto train
academico = recommend('1', 2)            # red0 por defecto
alternativa = recommend('1', 2, modelo='knn')
nuevo = recommend({'user_id': None, 'preferencias': ['type:Beach']}, 2)
metadatos = dict(nuevo.attrs['m3'])        # K efectivo1, sin relleno
```

Once pruebas API y seis AppTest pasan. Comparación de tres casos warm-dev (IDs1/117/13) con predicciones guardadas de cada modelo: mismos rankings y scores con tolerancia1e-6 por tamaño de lote. No se recalculan métricas ni se consultan resultados finales para decisiones. Se verifican CPU, un solo checkpoint deserializado/reutilizado, contexto train, desconocidos, respaldos, OR, reducción/vacío, errores, candidatos, orden y navegación. Rueda instalada en carpeta temporal y API ejecutada fuera de raíz; sin Streamlit importado. Pruebas (local no distribuido: `../resultados/integracion_api_v1/pruebas_funcionales.json`), empaquetado (local no distribuido: `../resultados/integracion_api_v1/empaquetado.json`), revisión visual (local no distribuido: `../resultados/integracion_api_v1/navegador.json`).

Estado actualizado tras fetch: M3 conectado con recursos locales; M1 conserva cascarón y API pública pendiente, aunque su módulo/handoff ya están en remoto. B entregó API/página y matemática común/ética; conexión al cascarón y recepción funcional pendientes. No se publicaron servicios. A mantiene revisión cruzada. Segmentos, cinco casos académicos, concentración, campaña, proyección de embeddings, reporte integral y cacería/evidencias IA siguen pendientes. Estas pruebas funcionales no equivalen a cinco casos académicos ni hallazgos IA aceptados.

Registro histórico de la fase local anterior: rueda desde334 archivos aprobados, con checkpoint0 y17 tests. Esa rueda permanece local y no es la que distribuye esta rama. Las comprobaciones actuales y sus límites se identifican en la guía de revisión.
