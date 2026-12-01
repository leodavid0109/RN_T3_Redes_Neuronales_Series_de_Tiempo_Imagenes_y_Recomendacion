# Preferencias declaradas: propuesta de producto pendiente

**Actualización adoptada e implementada (2026-11-30):** el usuario fijó Type con OR, filtro sin vistos y orden por popularidad; sin preferencias, popularidad global; lista reducida/vacía explicada. [API y página actuales](api.md). No se implementó temporada ni personalización neuronal del perfil nuevo. Los párrafos siguientes conservan la propuesta histórica previa y sus pendientes en aquel momento; no describen el estado actual de Type.

El enunciado y contrato requieren que las preferencias seleccionadas afecten las recomendaciones. Popularidad y uniforme cold-dev **no cumplen por sí solas esa personalización**. No se implementa página ni se alteran modelos en esta fase.

Propuesta pendiente, sin atribuir acuerdo a A/B:

1. Antes de recomendar, una persona nueva declara uno o varios tipos de destino (`Type`) y, opcionalmente, temporadas aceptables a partir de las categorías exactas disponibles de `BestTimeToVisit`. Son entradas actuales voluntarias; no se derivan de etiquetas cold, columnas personales antiguas o antecedentes reservados.
2. Una regla de producto explícita compara esas selecciones con el contenido determinista del catálogo. Seleccionar Type debe cambiar efectivamente elegibilidad/prioridad cuando haya opciones distintas; probarlo con casos controlados antes de afirmar cumplimiento. No inventar equivalencias de estaciones/meses sin especificación.
3. Propuesta simple inicial: filtrar por preferencias y ordenar las coincidencias por popularidad train guardada, con desempate por ID. El filtro es una regla de producto, la frecuencia proviene del modelo estadístico; **no es inferencia personalizada de la red actual**, que no acepta esas preferencias ni tiene embedding aprendido del nuevo usuario.
4. Si hay menos de K coincidencias, informar el tamaño disponible y mostrar lista más corta sin repetir destinos. Si no hay coincidencias, explicar el resultado y permitir ajustar preferencias; no ignorarlas silenciosamente. Sin preferencias, ofrecer popularidad global identificada como tal. Esta política debe confirmarse antes de implementarla.

El catálogo tiene solo cinco grupos y Type casi los identifica; un filtro puede seleccionar prácticamente un destino. Eso no demuestra generalización de contenido o preferencias aprendidas. Se debe mostrar procedencia del orden y evitar scores como probabilidades de compra.

Es un flujo de aplicación diferente del offline actual, cuyo cold usa cinco candidatos sin preferencias. No trasladar las métricas cold-dev/test a esta interfaz como si la evaluaran. Validar interacción, modificación efectiva de recomendaciones, casos sin coincidencias y claridad de mensajes; una evaluación predictiva con preferencias exigiría datos recogidos antes de recomendar y protocolo independiente. No fabricar esos datos a partir de reservas.

Pendientes: confirmar semántica del filtro frente a prioridad, combinación AND/OR de selecciones, campos visibles, comportamiento sin preferencias/coincidencias y contrato de perfil. C implementaría su API/página después de acordar el alcance; integrar A/B no transfiere a C sus implementaciones.
