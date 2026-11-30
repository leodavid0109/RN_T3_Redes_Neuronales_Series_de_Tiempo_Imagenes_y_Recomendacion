# Diccionario inicial de datos M3

**ID:** M3-03. Se apoya en [procedencia](procedencia.md) y en el inventario ejecutado (local no distribuido: `../resultados/inventario.json`). Hay 23 columnas sumando las cuatro tablas; los nombres repetidos entre tablas no se cuentan como variables distintas del mismo registro.

La ficha primaria solo describe componentes generales. No ofrece diccionario por columna ni anclajes de escalas. En la columna «documentación» se separa esa información del significado inferido del nombre/valores. Los tipos son observaciones léxicas de los CSV: el inventario no convierte ni reescribe las columnas.

## Catálogo de destinos: Expanded_Destinations.csv

| Columna | Observado | Documentación disponible | Interpretación provisional / cautela |
|---|---|---|---|
| DestinationID | Enteros léxicos; 1.000 valores únicos. | Sin definición individual. | Clave de registro de destino; no equivale a lugar físico único. Se relaciona por igualdad exacta con ambas tablas de interacción. |
| Name | Texto; cinco nombres. | El componente trata destinos de India. | Nombre visible. Cada nombre aparece bajo 200 IDs; no fusionar sin decidir identidad. |
| State | Texto; cinco valores. | Sin definición individual. | Estado/región del destino; candidato de contenido, sin validar utilidad. |
| Type | Texto; cinco categorías. | La ficha menciona tipos de destino. | Candidato de contenido. `Beach` difiere literalmente de `Beaches` en preferencias. |
| Popularity | Decimal léxico; 1.000 valores distintos. | Se menciona popularidad, sin cálculo o escala. | Índice de origen desconocido. No equiparar a frecuencia de entrenamiento ni usar como característica sin analizar fuga/disponibilidad. |
| BestTimeToVisit | Texto; cinco rangos de meses. | La ficha menciona temporada aconsejada. | Candidato de contenido estacional; no fecha de evento ni observación cronológica. |

Solo cinco combinaciones de Name/State/Type/BestTimeToVisit, con 200 filas por combinación. Popularity varía y DestinationID es único; por tanto estas filas no son duplicados exactos del CSV.

## Catálogo de usuarios: Final_Updated_Expanded_Users.csv

| Columna | Observado | Documentación disponible | Interpretación provisional / cautela |
|---|---|---|---|
| UserID | Enteros léxicos; 999 claves únicas. | Sin definición individual. | Identificador de perfil en el dataset; no garantiza personas distintas. |
| Name | Texto; 20 valores distintos. | Sin definición individual. | Nombre; no es clave ni contenido predictivo propuesto. |
| Email | Texto; 20 valores distintos. | Sin definición individual. | Campo de contacto; se repite entre IDs. Excluir de entradas del recomendador y evitar su exposición; los patrones no prueban realidad/síntesis. |
| Preferences | Texto; tres cadenas distintas. | La ficha menciona preferencias. | Dos etiquetas separadas por coma en cada cadena; candidato de contenido. No se divide ni normaliza todavía. |
| Gender | Texto; Female/Male. | La ficha menciona enriquecimiento de diversidad de género. | Revisar sesgo y necesidad antes de usar; no se propone pedirlo por defecto a un perfil nuevo. |
| NumberOfAdults | Enteros léxicos; 1 y 2. | La ficha menciona adultos del viaje. | Candidato de composición del grupo; no edad individual. |
| NumberOfChildren | Enteros léxicos; 0, 1 y 2. | La ficha menciona niños del viaje. | Candidato de composición del grupo; no datos individuales de menores. |

No unificar usuarios por Name/Email: la equivalencia entre persona y registro no está documentada. Los perfiles analíticos evitan publicar listas de nombres/correos.

## Reseñas: Final_Updated_Expanded_Reviews.csv

| Columna | Observado | Documentación disponible | Interpretación provisional / cautela |
|---|---|---|---|
| ReviewID | Enteros léxicos; 999 únicos. | Sin definición individual. | Identificador de reseña. |
| DestinationID | Enteros léxicos; 651 IDs distintos. | Reseñas vinculadas a destinos, sin detalle de claves. | Referencia al catálogo de destinos; 0 filas huérfanas observadas. |
| UserID | Enteros léxicos; 624 IDs distintos. | La ficha describe reseñas de usuarios. | Referencia al catálogo de perfiles; 0 filas huérfanas observadas. |
| Rating | Enteros léxicos; valores 1–5. | Se mencionan calificaciones, sin escala/anclajes documentados. | Calificación observada; no afirmar que 1/5 significan una categoría específica ni definir relevancia todavía. |
| ReviewText | Texto; tres mensajes distintos. | La ficha menciona reseñas. | Texto posterior a la experiencia según interpretación, sin fecha propia. No es contenido disponible de un usuario nuevo ni atributo previo del destino; riesgo de usar el objetivo/resultado como entrada. |

No hay fecha de reseña. No hay pares usuario–destino repetidos dentro de esta tabla. Eso no demuestra que las reseñas se recolectaran de viajes reales.

## Historial: Final_Updated_Expanded_UserHistory.csv

| Columna | Observado | Documentación disponible | Interpretación provisional / cautela |
|---|---|---|---|
| HistoryID | Enteros léxicos; 999 únicos. | Sin definición individual. | Identificador de registro de historial. |
| UserID | Enteros léxicos; 642 IDs distintos. | La ficha menciona experiencias pasadas por usuario. | Referencia al catálogo; 0 filas huérfanas observadas. |
| DestinationID | Enteros léxicos; 638 IDs distintos. | La ficha menciona destinos visitados. | Referencia al catálogo; 0 filas huérfanas observadas. |
| VisitDate | ISO válido en las 999 filas; tres fechas. | No hay definición de captura/fecha por columna. | El nombre sugiere día de visita; no asumir fecha de exposición, reseña o disponibilidad. Valores: 2024-01-01, 2024-02-15 y 2024-03-20, cada uno 333 veces. |
| ExperienceRating | Enteros léxicos; valores 1–5. | La ficha menciona calificaciones en historial, sin anclajes. | Calificación de experiencia sugerida por el nombre. No se presupone intercambiable con Rating. |

BestTimeToVisit no es una segunda fecha de interacción. La fecha de actualización de Kaggle tampoco lo es. Se requiere justificar cualquier división temporal, especialmente porque reseñas no tiene fecha y solo existen tres días distintos en historial.

## Integridad, faltantes y unidades

- Se inspeccionaron todos los registros de los cuatro CSV: 0 campos vacíos o de solo espacios; 0 marcadores textuales NA/null/etc. detectados por la herramienta. Esto no acredita ausencia de faltantes codificados de otra forma.
- Claves primarias sin vacíos/repetidos, 0 duplicados exactos de registro y 0 claves huérfanas en reseñas/historial.
- Rating y ExperienceRating tienen rango **observado** 1–5. La escala **documentada** permanece no determinada. No se normalizan calificaciones.
- La matriz de ocupación se define por UserID×DestinationID. El inventario conserva filas por fuente, pares por fuente y unión válida, sin agregar registros de entrenamiento.
- Densidad principal: 1.998 pares únicos válidos / (999 usuarios de catálogo × 1.000 IDs de destino de catálogo) = 0,002 = 0,2 %. Incluye en el denominador a 141 usuarios y 134 destinos sin interacción en la unión.

No se concluye utilidad predictiva de ningún atributo; las columnas de contenido son candidatas para una fase posterior.
