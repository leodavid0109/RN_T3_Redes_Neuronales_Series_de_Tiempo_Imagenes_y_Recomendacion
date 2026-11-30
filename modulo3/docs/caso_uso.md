# Ficha del caso de uso M3

**Actualización 2026-11-30:** el usuario adoptó para esta fase grupo descriptivo exacto + historial + presencia, recuperación offline y K1/2. [Protocolo implementado](protocolo.md). La ficha inicial siguiente conserva contexto y propuestas de interfaz; no acredita API, modelo ni aplicación. No se infiere satisfacción o conversión; perfiles personalizados siguen pendientes de acreditar disponibilidad previa de sus atributos.

**ID principal:** M3-01. Relación con M3-02/M3-03 y futuras C-06/C-07. Ficha documental inicial; no existe aún un servicio de recomendaciones.

## Objetivo y receptor

**Requisito oficial:** el enunciado, pp. 5–7, plantea una línea de turismo internacional en alianza con operadores, inicialmente con destinos en India. El receptor es un cliente de la empresa que explora posibles viajes. El sistema ofrecería una lista ordenada de K destinos; no confirma disponibilidad, precio, compra o capacidad de rutas.

**Propuesta de producto de C:** presentar la lista en una sección de exploración de destinos de la futura aplicación web, después de identificar un usuario del catálogo o completar preferencias y composición del grupo de viaje. Mostrar historial y atributos utilizados antes de que el cliente decida explorar una oferta. Es un escenario académico, no un estudio validado de comportamiento de clientes colombianos.

**K propuesto tras la auditoría de viabilidad:** 1 o 2, configurable y limitado a candidatos no vistos. La propuesta inicial fue K=5; la auditoría posterior (local no distribuido: `viabilidad.md`) muestra que devolver todo el catálogo agrupado no informa sobre recuperación y que, con contexto, ni siquiera quedan cinco candidatos. No es un acuerdo confirmado. La unidad principal propuesta es una de cinco opciones descriptivas, no una entidad real acreditada. No rellenar listas con el mismo lugar bajo varios IDs.

## Dos experiencias

| Caso | Información disponible al decidir, propuesta sujeta a disponibilidad real | Historial y salida |
|---|---|---|
| Usuario existente del catálogo | `UserID`; `Preferences`, `NumberOfAdults`, `NumberOfChildren` como candidatos de contenido. Usar únicamente interacciones permitidas por el futuro corte/split. No usar nombre/correo como señales predictivas. | Historial permitido por el protocolo y lista de K destinos con ID, nombre y score cuya escala se documentará. No mostrar reservados como si ya fueran antecedentes de entrada. |
| Perfil nuevo, sin historial | Preferencias que el usuario elija y, si decide aportarla, composición del grupo. No tiene `UserID` aprendido ni calificaciones previas. No se presupone género disponible ni necesario. | Historial vacío explícito y lista K producida por una estrategia de arranque en frío aún por seleccionar/evaluar. No crear visitas o embeddings personales ficticios. |

Los registros del catálogo sin interacciones también son usuarios sin historial observado: son 141 en la unión descriptiva. Eso no proporciona por sí solo verdad de referencia para evaluar usuarios nuevos. La simulación evaluable deberá reservar usuarios con interacciones observables, sin que el modelo aprenda sus antecedentes.

La propuesta posterior usa solo historial: en esa fuente hay 357 usuarios sin antecedentes y 642 activos. No se confunden con los 141 sin actividad en la unión de ambas fuentes. Las reseñas quedan fuera de etiquetas/entradas del principal. Los 215 warm potenciales y los 642 retenibles para cold se solapan; no son tamaños finales sumables.

## Qué representan los datos observados

El [registro de procedencia](procedencia.md) distingue lo que dice el publicador de las interpretaciones pendientes. El [diccionario](diccionario.md) detalla cada columna.

- Una fila de reseñas identifica una reseña (`ReviewID`) vinculada a `UserID`/`DestinationID`, con `Rating` y texto. La ficha la describe como reseña/calificación, pero no documenta verificación de viaje o compra.
- Una fila de historial identifica un antecedente (`HistoryID`) con `VisitDate` y `ExperienceRating`. La ficha lo relaciona con experiencias de viaje; no ofrece definición técnica del evento, momento de captura ni garantía de que sea un registro real.
- Ambas calificaciones tienen valores observados 1–5. No están documentados sus anclajes ni que ambos campos tengan semántica idéntica. `Popularity` no es una calificación individual y su cálculo/escala no están explicados.
- El inventario inicial no fijó la interacción de modelado ni la relevancia. Una fila, una visita, una reseña y una celda usuario–destino son unidades diferentes. La unión de pares del inventario mide ocupación descriptiva, no una decisión de concatenación para entrenamiento; la propuesta posterior se indica a continuación.

**Propuesta metodológica posterior:** un par usuario–grupo con registro de historial se considera relevante para recuperar un antecedente retenido, no para afirmar satisfacción. La regla y sus alternativas se justifican en viabilidad (local no distribuido: `viabilidad.md`). No se implementa todavía esa representación ni un split definitivo; las escalas siguen sin anclajes documentados.

La auditoría posterior excluye provisionalmente del principal las columnas originales Preferences/NumberOfAdults/NumberOfChildren porque no se documenta cuándo se capturaron. Permanecen como candidatos de producto: una futura interfaz puede pedirlos antes de recomendar. Esa posibilidad no acredita su disponibilidad histórica en el dataset ni una evaluación personalizada de perfiles nuevos.

## Límites y aceptación de la ficha

Canal, momento, K, atributos y relevancia de presencia son propuestas operativas documentadas, pendientes de revisión del equipo. M3-01 conserva ese alcance parcial: hay una regla defendible para el objetivo limitado de recuperación, sin confirmación empresarial ni implementación. No se fija un umbral principal por observar que hay valores de 1 a 5.

No se interpreta un futuro score como probabilidad de conversión, ni la recomendación como demanda realizada. Se debe explicar al usuario qué información utilizó la estrategia sin atribuirle causalidad. No hay dependencia técnica base de M1/M2.
