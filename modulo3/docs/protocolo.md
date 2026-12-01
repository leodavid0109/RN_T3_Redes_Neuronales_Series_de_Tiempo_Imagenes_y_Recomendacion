# Protocolo M3 de presencia por grupo, versión 1

Adopción experimental autorizada por el usuario en esta fase, 2026-11-30. Es una decisión de M3/persona C; no constituye un nuevo acuerdo atribuido a A/B. Sustituye para esta fase el estado de propuesta de la auditoría anterior (local no distribuido: `viabilidad.md`). No cambia el enunciado, las responsabilidades comunes ni la matriz.

## Objetivo, información y límites

Recuperar offline antecedentes retenidos del **historial**, usando presencia del par usuario–grupo como positivo binario. No es predicción temporal, satisfacción, intención de compra ni conversión. Reseñas, Rating, ReviewText y ExperienceRating no intervienen en ajuste, etiquetas, selección de cohortes o candidatos del principal. Las dos últimas columnas del historial, fecha y valoración, solo se conservan en trazas y EDA.

El grupo es la tupla exacta `Name, State, Type, BestTimeToVisit`. Su clave es `gd_` seguido del SHA-256 del JSON compacto UTF-8 de esa lista, sin normalización de texto. Se reutiliza `clave_grupo` de la auditoría. Son cinco representaciones analíticas, **no entidades físicas confirmadas**. Mapa congelado (local no distribuido: `../data/processed/protocolo_v1/mapa_destinos.csv`): 1.000 IDs, cinco grupos. Popularity difiere entre IDs del mismo grupo y su momento/procedencia es desconocido: se excluye. Las transformaciones ajustables, frecuencias y popularidad futura se aprenderán exclusivamente de entrenamiento; conocer el catálogo fijo no equivale a aprender de etiquetas reservadas.

Los atributos de usuario de disponibilidad previa no acreditada no se usan en el principal. Cold evalúa una recomendación sin historial personal; no permite obtener perfiles a partir de sus antecedentes reservados ni embeddings ajustados de esos usuarios. Un cold personalizado con preferencias declaradas exigiría justificar su disponibilidad, otra especificación y validación separada.

## Asignación reproducible

Configuración: [particiones.json](../configs/particiones.json). Semilla **42**, elegida sin buscar desempeño. Se ordenan IDs por SHA-256 de `[semilla, namespace, identificador]`, con desempate por ID. Las cuotas estratificadas por número de grupos observados usan restos mayores enteros, desempate por estrato ascendente; el tamaño global usa redondeo a entero más próximo, mitad hacia arriba. No depende del orden de filas ni de un generador aleatorio de una biblioteca.

1. Reservar el 20 % de los 642 usuarios activos: 128 cold; repartir 50/50 dev/test, 64 en cada una. Retirar **todos** sus pares de train. La reserva moderada preserva la mayor parte de warm y ofrece ambas cohortes cold; no garantiza representatividad de estratos raros (solo cuatro usuarios tienen cuatro grupos).
2. Entre restantes, warm exige al menos dos grupos y al menos tres candidatos después de reservar un grupo. Con cinco grupos, son los usuarios con dos o tres antecedentes distintos. Los 215 elegibles previos pierden 43 por cold: quedan 172.
3. Repartir warm 50/50, estratificado, 86 dev y 86 test; reservar un grupo completo por usuario con otro namespace del mismo orden determinista. El resto de sus grupos aporta contexto permitido a train. Usuarios warm-dev y warm-test son disjuntos; no se fuerza un objetivo en cada split para el mismo usuario.
4. Los usuarios no evaluados con historial aportan todos sus pares a train: 339 tienen un grupo y tres tienen cuatro. Estos últimos quedan fuera de warm porque solo dejarían dos candidatos: P@2/Recall@2 perderían discriminación de recuperación. No se eliminan del ajuste. Los 357 usuarios sin historial permanecen registrados, pero no aportan pares ni verdad de evaluación.

Todos los registros y todas las variantes DestinationID del mismo par usuario–grupo reciben una sola asignación. Un par observado varias veces produce **un positivo**, no varios ejemplos ponderados por frecuencia. La exploración estructural puede usar todas las tablas; toda exploración posterior que oriente ajustes predictivos usará entrenamiento. No se consultarán métricas de prueba para elegir arquitectura, umbral, K, semilla o población.

## Poblaciones y denominadores congelados

| Cohorte | Usuarios | Pares objetivo | Filas originales objetivo | Contexto en train | Candidatos por usuario | Total de candidatos |
|---|---:|---:|---:|---:|---|---:|
| warm-dev | 86 | 86 | 97 | 100 | 72×4, 14×3 | 330 |
| warm-test | 86 | 86 | 94 | 101 | 71×4, 15×3 | 329 |
| cold-dev | 64 | 90 | 104 | 0 | 64×5 | 320 |
| cold-test | 64 | 91 | 102 | 0 | 64×5 | 320 |

Entrenamiento: **514 usuarios, 552 pares, 602 filas originales**; incluye 351 pares de los 342 usuarios `train_solo` y 201 pares de contexto warm. Reconciliación: 905 = 552 + 86 + 86 + 90 + 91 pares; 999 = 602 + 97 + 94 + 104 + 102 filas. Los cinco grupos tienen 115, 100, 112, 119 y 106 pares de soporte en el orden de ID del catálogo. Historiales y motivos constan en resumen.json (local no distribuido: `../data/processed/protocolo_v1/resumen.json`), sin nombres ni correos.

Densidad global de la fuente: 905/(999×5) = 18,1181 %; restringida a usuarios activos: 905/(642×5) = 28,1931 %. Son celdas únicas y universos explícitos; no se reutiliza el denominador de los 1.000 IDs. La densidad de train sobre usuarios con contexto es 552/(514×5) = 21,4786 %. Estas cifras describen estructuras distintas.

Exclusiones de warm: 128 cold reservados, 339 con menos de dos grupos, tres con menos de tres candidatos tras retención y 357 sin historial. Son categorías disjuntas que explican 827 usuarios; más 172 warm suman 999. No son descartes elegidos por resultados predictivos.

## Artefactos y congelación

En protocolo_v1 (local no distribuido: `../data/processed/protocolo_v1/`) se guardan:

- `catalogo.csv` y `mapa_destinos.csv`: atributos estáticos y mapa de todos los IDs.
- `usuarios.csv`: rol, tamaños estructurales y motivo de exclusión warm.
- `pares.csv`: 905 pares y número de registros de origen, con asignación.
- `trazas_historial.csv`: 999 filas con IDs, valores originales y asignación; no es una entrada de ajuste.
- `train.csv`: solo UserID, GrupoDescriptivoID y positivo=1.
- `evaluacion.json`: cohortes, contexto, candidatos y etiquetas reservadas. **No es entrada de entrenamiento**.
- `config_efectiva.json`, `resumen.json`, `manifiesto.json`: configuración, huellas de entradas/código de preparación/salidas y controles.

Identificador SHA-256 del protocolo final: `02f7318fde7dbcb5231dbb665c11e48d5a084f623ad1029126b9ebc79eb61435`.

ZIP original: `117e3135b2fb8ff1ecb1e3a2d4b57315273f7954520567bbb5663af2912d004d`. La configuración efectiva incluye además las huellas de configuración y código reutilizado. El manifiesto permite verificar cada archivo derivado. No se alteraron los originales. Durante desarrollo se añadió el mapa completo al paquete y se regeneró explícitamente su identidad; **las asignaciones, semilla y poblaciones no cambiaron**, y no hubo evaluación de modelos.

La generación normal rechaza sobrescribir un paquete congelado distinto. Un cambio deliberado exige otra ruta/versión o `--actualizar`; no se debe usar para encubrir cambios guiados por prueba. El verificador rechaza entradas, configuración o código de preparación distintos a los congelados.

## Evaluador compartido

Funciones en [evaluacion.py](../src/m3/evaluacion.py): `cargar_contrato`, `ordenar_scores`, `evaluar_rankings`. Reciben explícitamente cohorte y huella de protocolo; no mezclan warm/cold ni dev/test. `ordenar_scores` requiere un valor finito por candidato, ordena por score descendente y por ID ascendente en empates. También se admiten rankings completos ya ordenados. Los futuros modelos deben usar el mismo contrato y registrar cómo construyeron su ranking.

Warm usa cinco grupos menos contexto; el objetivo permanece candidato. Cold usa los cinco grupos sin antecedentes personales. Se exige una permutación completa de candidatos para todos los usuarios congelados. Se rechazan duplicados, candidatos/usuarios faltantes o sobrantes, scores inválidos y rankings incompletos; un error invalida la evaluación completa, sin descartar usuarios de un modelo.

K principales = **1 y 2**. K debe ser entero positivo, distinto, no booleano. Si algún usuario tiene menos de K candidatos se rechaza globalmente esa evaluación: no se rellena, repite, acorta silenciosamente ni altera el denominador por modelo. Una nueva población o K requeriría contrato común explícito antes de evaluar. No ocurre en estas cohortes.

- Precision@K = aciertos/K; promedio macro entre usuarios de la cohorte.
- Recall@K = aciertos/número de relevantes; promedio macro con denominador declarado.
- NDCG@K binaria: DCG = suma de `1/log2(posición+1)` para relevantes; IDCG usa los primeros min(K, relevantes). Promedio macro.
- Cobertura@K = grupos únicos recomendados en la cohorte / **cinco** grupos del catálogo; se reportan numerador, denominador y volumen de recomendaciones. Con catálogo pequeño puede saturarse: no demuestra calidad ni diversidad individual.

Si no hay relevantes, Precision sigue definida (0 aciertos), Recall y NDCG son `None`, con número de usuarios excluidos de esos dos promedios explícito; nunca se convierten silenciosamente en cero. El contrato principal no contiene tales usuarios. Los resultados reportan usuarios totales, usuarios válidos por métrica, relevantes/candidatos por usuario y recomendaciones totales.

Criterio de selección conservado: **NDCG@1 warm-dev**, equivalente a acierto@1 con un objetivo por usuario (también a Recall@1 en este caso). No se sustituirá después de observar prueba. NDCG@2 distingue relevante primero frente a segundo, aunque ambos tengan P@2=1/2 y R@2=1. Recuperar y ordenar son preguntas distintas. Ningún modelo fue puntuado en esta fase.

## Cold, segmentos y sensibilidad pendientes

Cold no implica haber demostrado recomendación personalizada de un perfil nuevo. Permitirá comparar fallbacks que no usen sus etiquetas; sus 90/91 relevantes son presencia histórica reservada. Una estrategia de contenido deberá justificar atributos disponibles al recomendar. Los 357 usuarios sin historial no se evalúan por falta de verdad, aunque puedan recibir recomendaciones futuras.

Cold tiene entre uno y cuatro relevantes sobre cinco candidatos; warm tiene un solo objetivo sobre tres o cuatro candidatos. Por ello la dificultad y los techos de Recall@K difieren: no se interpretará una diferencia warm/cold como efecto causal de tener historial. Con cuatro relevantes de cinco, incluso un orden sin personalización puede acertar con frecuencia; deben declararse tamaños de verdad y límites del catálogo.

Los segmentos iniciales se calculan por **contexto de entrenamiento**, no historial total reservado: 482 usuarios con un grupo y 32 con dos o más entre los 514 usuarios de train. La comparación predictiva por segmentos sigue pendiente (M3-14).

Sensibilidad ≥4: configuración registrada, deshabilitada y no ejecutada. La regla exploratoria conservadora exige que todas las ExperienceRating observadas dentro de un par superen o igualen el umbral; no se interpreta como satisfacción documentada. El generador la rechaza si se habilita: necesita implementación separada, cohortes/configuración/manifiesto propios y revisión de viabilidad antes de comparar. No mezcla sus poblaciones con presencia.

Limitaciones: cinco grupos, fuerte regularidad de atributos, datos de construcción/naturaleza no determinados, escala sin anclajes, tres fechas insuficientes para inferir un proceso temporal, ausencia de negativos observados y posible relación no documentada entre fuentes. Las métricas futuras medirán recuperación en este protocolo estrecho; no efectos causales, conversión ni generalización a un catálogo real amplio.

## Comandos y aceptación

Desde la raíz del proyecto:

```bash
python -B modulo3/tools/generar_particiones.py --preview
python -B modulo3/tools/generar_particiones.py
python -B modulo3/tools/generar_particiones.py --verificar
python -B modulo3/tools/verificar_independiente.py
python -B -m unittest discover -s modulo3/tests -p "test_*.py"
python -B modulo3/tools/ejecutar_notebook.py
```

Los cuatro primeros no necesitan paquetes externos. El último requiere las [dependencias locales de EDA](../requirements-eda.txt); instrucciones y entorno observado en el [README](../README.md). El notebook crea un kernel nuevo, ejecuta todas las celdas, falla ante un error y conserva salidas. Sus ocho figuras tienen título/fuente y explicaciones (local no distribuido: `../figuras/README.md`). No inicia entrenamiento ni servicios.

## Trazabilidad con Persona C

| ID | Avance de esta fase | Límite |
|---|---|---|
| M3-04 | Notebook EDA ejecutado, hipótesis, agregados y figuras reproducibles | Interpretación y narrativa final sujetas a revisión humana |
| M3-05 | Generación/verificación de particiones por par y cold, trazas y reproducibilidad comprobadas | No acredita ajuste de modelos sin fuga en código futuro |
| M3-06 | Candidatos/criterio/K y evaluador compartido con pruebas manuales | No hay comparaciones predictivas todavía |
| M3-13 | Implementación y pruebas de P/R/NDCG/cobertura | Parcial: faltan métricas de modelos y análisis |
| M3-14 | Soporte y segmentos por contexto train | Parcial: faltan comparaciones por segmentos |
| M3-16 | Cohortes cold completas y reglas de acceso | Parcial: faltan estrategias y evaluación para usuarios nuevos |
| C-13 | Comandos propios de esta fase | Parcial: no son todos los comandos de la entrega común |
| C-15 | Ocho figuras propias, con fuente y explicación | Parcial: no acredita figuras/resultados de modelos ni de A/B |
