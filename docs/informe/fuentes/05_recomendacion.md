# 5. M3: recomendación de destinos turísticos {#seccion-m3}

Este módulo estudia cómo ordenar destinos para un perfil a partir de los antecedentes disponibles. El recorrido va desde la auditoría de los archivos hasta la evaluación de listas, la atención de perfiles nuevos y la interpretación empresarial de los resultados.

## 1. Caso de uso, procedencia y alcance de los datos

La recomendación se consulta desde la aplicación Streamlit. Un perfil con historial recibe una lista de destinos que todavía no aparecen en su contexto conocido; un perfil nuevo puede declarar el tipo de viaje que le interesa. La longitud de la lista se expresa mediante $K$: $K=1$ presenta una opción y $K=2$ presenta dos, siempre que existan candidatos suficientes.

La pregunta experimental es concreta: ¿qué modelo recupera mejor los antecedentes de un perfil que se reservaron para la evaluación? Se comparan popularidad, filtrado colaborativo y una red neuronal con las mismas opciones disponibles. Este objetivo corresponde a recuperación de antecedentes y no a estimación de satisfacción, intención de compra o secuencias de viajes. La aplicación incorpora además un filtro por preferencias declaradas; como este cambia los candidatos y utiliza otra regla de ordenamiento, sus resultados se explican de manera independiente del experimento.

Los datos proceden de *Travel Recommendation Dataset*, publicado en Kaggle por la cuenta amanmehra23, identificada en la ficha como Aman Mehra [@mehra_travel]. Se utilizó la versión 1, integrada por cuatro archivos: catálogo de destinos de 1.000 filas y seis columnas; perfiles de 999 filas y siete columnas; reseñas de 999 filas y cinco columnas; e historial de 999 filas y cinco columnas. Cada archivo cumple una función distinta: describir las opciones, identificar perfiles o registrar antecedentes y valoraciones.

La documentación no especifica la población de origen, el procedimiento de recolección ni un generador sintético. Por ello, las 999 claves se interpretan como identificadores del conjunto, sin atribuirles la condición de 999 personas físicas distintas. Los nombres y correos se excluyeron de las entradas del modelo y de la presentación de resultados.

La ficha presenta declaraciones de licencia diferentes entre metadatos y descripción: MIT, CC0 y una restricción de uso comercial. Esta inconsistencia forma parte de la procedencia documentada y no se interpreta como una autorización de redistribución. El informe presenta metodología y resultados agregados; los archivos originales y los registros individuales no se adjuntan al sitio de lectura.

## 2. Hipótesis del EDA y evidencia

Antes de entrenar un recomendador se revisó qué representa realmente cada fila. Un catálogo puede tener muchas claves y, aun así, ofrecer pocas opciones distinguibles para el lector. En este caso, las 1.000 claves se reducen a cinco combinaciones exactas de nombre, estado, tipo y época recomendada. Cada combinación aparece en 200 claves. Se adoptó esa combinación como grupo descriptivo para que dos claves con la misma descripción no aparecieran como destinos diferentes.

La exploración también examinó si historial y reseñas medían una señal comparable, cuántos perfiles tenían contexto y qué interpretación permitían las fechas y las valoraciones. La tabla siguiente vincula cada pregunta con la evidencia que condicionó el diseño. Esta revisión estructural identifica la unidad de análisis; no equivale a usar los resultados de prueba para ajustar predictores.


**Tabla M3-T01. Hipótesis estructurales y límites del EDA**

| Hipótesis/pregunta | Evidencia del inventario | Interpretación |
|---|---|---|
| Los 1.000 IDs implican1000 opciones visibles | Cinco tuplas exactas Name/State/Type/BestTimeToVisit;200 IDs por tupla | No apoyada para representación descriptiva; no confirma identidad física |
| Las fuentes pueden combinarse como misma señal | 999 filas por fuente ; 0 pares compartidos por ID original y 168 tras agrupar | No asumir viajes independientes ni equivalencia de Rating y ExperienceRating |
| Hay contexto suficiente para todos | 642 IDs activos de historial;357 sin historial;905 pares agrupados | Soporte desigual; no exigir train/dev/test por usuario |
| Las calificaciones son intercambiables | Ambas observadas 1–5; faltan anclajes; 73/71 pares agrupados varían por fuente | No promediarlas ni etiquetar satisfacción; principal usa presencia |
| Las fechas permiten predicción temporal | VisitDate solo en historial, tres fechas333 veces cada una,2024-01-01 a2024-03-20 | Significado detallado/captura desconocidos; no se afirma protocolo temporal |
| El contenido aporta información independiente | Type tiene cinco categorías y casi identifica los grupos; Popularity cambia dentro del grupo | Type se usa; utilidad/generalización no garantizadas; Popularity/ReviewText excluidos |


Fuente Tabla M3-T01: inventario de los cuatro archivos de Travel Recommendation Dataset, versión 1, y análisis exploratorio del módulo. No hay duplicados exactos ni claves huérfanas en la auditoría del conjunto; agrupar crea repeticiones de pares (999 registros historial→905 pares), no viajes confirmados repetidos. La densidad agrupada global es 905/(999×5)=18,1181%; la de train 552/(514×5)=21,4786%, con universos diferentes. La exploración estructural global precedió a la congelación; los ajustes predictivos usaron train/warm-dev, no exploración de etiquetas de prueba.


![Actividad observada por usuario y destino](figuras/figM3-EDA-02.png)

**Figura M3-EDA-02.** Actividad observada por usuario y grupo; incluye ceros. Fuente: elaboración propia con el historial completo del conjunto. Esta figura describe su estructura; el ajuste predictivo utiliza únicamente entrenamiento y validación.

## 3. Protocolo y comparación justa

El protocolo separa la información que el modelo puede consultar de la información que debe recuperar. Para un perfil con historial, una parte de sus grupos permanece en entrenamiento como contexto y un grupo se reserva como objetivo. Así, la evaluación pregunta si la lista propuesta contiene ese objetivo sin haberlo mostrado al recomendador. Para un perfil nuevo se retira todo su contexto del ajuste y la evaluación se realiza sobre las cinco opciones del catálogo.

Se distinguen cuatro poblaciones de evaluación. *Warm-dev* y *warm-test* incluyen perfiles con contexto; *cold-dev* y *cold-test* incluyen perfiles sin contexto. La validación (*dev*) permite elegir configuraciones y detener el entrenamiento. La prueba (*test*) se utiliza después de fijar esas decisiones. Separar también los usuarios de validación y prueba evita que la selección dependa de los mismos perfiles empleados para estimar el resultado final.

La partición se hace sobre pares completos de perfil y grupo. Reservar únicamente una clave original sería insuficiente: otra de las 200 claves equivalentes podría revelar el mismo grupo. El bloqueo por grupo elimina esa vía de información compartida.

Unidad = tupla exacta Name/State/Type/BestTimeToVisit, clave gd_SHA256 estable. Solo historial y un positivo por par usuario–grupo; reseñas fuera de ajuste/etiquetas. La partición se congela por par completo: ninguna variante del ID puede revelar un grupo reservado. Semilla42; todos los usuarios cold salen del ajuste; warm-dev y warm-test son usuarios disjuntos con un objetivo reservado y contexto restante en train. No se reincorporan etiquetas dev.


**Tabla M3-T02. Poblaciones y denominadores congelados**

| Población | IDs | Objetivos/pares | Contexto train | Posiciones K1/K2 |
|---|---|---|---|---|
| Train | 514 | 552 | 552 | No se evalúa como prueba |
| warm-dev | 86 | 86 | 100 | 86/172 |
| warm-test | 86 | 86 | 101 | 86/172 |
| cold-dev | 64 | 90 | 0 | 64/128 |
| cold-test | 64 | 91 | 0 | 64/128 |



Fuente Tabla M3-T02: partición por pares perfil–grupo, semilla 42. Warm-dev tiene 330 candidatos totales y warm-test 329; cada usuario dispone de 3 o 4. Cold usa los cinco grupos. Rankings completos, candidatos idénticos entre modelos, sin vistos o duplicados, K1/2 y desempate score descendente/ID ascendente. No se descartan usuarios por modelo ni se rellenan listas. Warm y cold difieren en candidatos y tamaño de verdad: no se comparan como efecto causal exclusivo del historial.

La precisión mide qué proporción de las $K$ posiciones recupera objetivos reservados. La exhaustividad (*recall*) mide qué proporción de todos los objetivos del perfil fue recuperada. NDCG añade la posición: recuperar un objetivo en primer lugar aporta más que recuperarlo en segundo. Con la lista $L_u^K$ y el conjunto de relevantes $R_u$, las definiciones con relevancia binaria son [@jarvelin2002]:

$$P_u@K=\frac{|L_u^K\cap R_u|}{K},\qquad
R_u@K=\frac{|L_u^K\cap R_u|}{|R_u|},$$

$$\operatorname{NDCG}_u@K=\frac{\sum_{j=1}^K\mathbf1[i_j\in R_u]/\log_2(j+1)}{\sum_{j=1}^{\min(K,|R_u|)}1/\log_2(j+1)}.$$

Se promedian usuarios con denominadores explícitos. La cobertura es el número de grupos distintos recomendados dividido por cinco. Con un objetivo warm, NDCG@1=Precision@1=Recall@1=acierto@1; Precision@2=Recall@2/2. No son evidencias independientes. En este protocolo no se admiten rankings incompletos, repetidos o fuera de candidatos; un K inválido genera error, no se rellena. Usuarios sin relevantes conservarían métricas indefinidas con denominador explícito, sin convertirlas silenciosamente a cero; las cohortes finales tienen relevantes. Cobertura alta no demuestra calidad de recuperación.

## 4. Modelos y fundamentación matemática propia

Los tres modelos convierten la información de entrenamiento en un puntaje para cada candidato. La comparación se realiza sobre el orden que inducen esos puntajes, no sobre su escala numérica: una frecuencia, una suma de similitudes y un logit tienen significados diferentes. Esta distinción permite interpretar las listas sin tratar sus scores como probabilidades de compra.

La popularidad responde a la pregunta «¿qué grupos aparecen en más perfiles de entrenamiento?». El filtrado colaborativo añade «¿qué grupos suelen aparecer junto a los del contexto de este perfil?». La red aprende representaciones numéricas del perfil y del grupo y las combina con el tipo de destino. Los apartados siguientes explican qué se estima en cada caso y cuál es la información disponible para hacerlo.

La base matemática común se presenta una sola vez en [Fundamentación común](#matematica-comun). Aquí se precisan las ecuaciones del experimento realmente ejecutado.

### Referencias y representación

En la matriz binaria, una celda vale uno cuando el historial de entrenamiento contiene el par perfil–grupo. Varias filas originales del mismo par no aumentan su peso: se cuenta una presencia. La frecuencia de un grupo mide, por tanto, perfiles con antecedentes observados y no número de viajes ni atractivo turístico intrínseco.

El modelo kNN compara grupos a partir de sus coincidencias entre perfiles. El coseno normaliza esas coincidencias por las frecuencias de ambos grupos; el factor de contracción permite reducir similitudes sostenidas por pocos casos. Una vez ordenados los vecinos de un candidato, solo aportan los que también pertenecen al contexto permitido del perfil. Si no existe contexto o todos los candidatos carecen de señal colaborativa, se aplica la regla de respaldo definida antes de evaluar.

Sea $X\in\{0,1\}^{514\times5}$ la matriz binaria de entrenamiento, con usuarios en filas y grupos en columnas. La popularidad es $f_i=\sum_u X_{ui}$, número de usuarios distintos; no usa la columna original Popularity. Para kNN item-item [@sarwar2001]:

$$n_{ij}=\sum_uX_{ui}X_{uj},\qquad c_{ij}=\frac{n_{ij}}{\sqrt{f_if_j}},\qquad
s_{ij}=\begin{cases}c_{ij}\frac{n_{ij}}{n_{ij}+\lambda}&n_{ij}>0,\\0&n_{ij}=0.\end{cases}$$

La diagonal se anula. Los vecinos del candidato se ordenan por similitud e ID y se truncan a $k$. Con contexto permitido $H_u$, el score es

$$s(u,i)=\sum_{j\in H_u\cap N_k(i)}s_{ij}.$$

No se divide por la suma de similitudes de positivos. Se seleccionó $k=2,\lambda=0$. Si todos los scores candidatos son cero o falta contexto, el respaldo prefijado es popularidad; los ceros parciales permanecen cero. Una factorización conceptual $X\approx PQ^\top$ ayuda a explicar representaciones latentes, pero **no se ajustó una referencia SVD/factorización**: los resultados clásicos son popularidad y kNN.

### Red seleccionada y contenido efectivo

Un *embedding* es una fila de parámetros aprendidos que representa una categoría mediante pocos números. Aquí se asignan cuatro componentes a cada perfil de entrenamiento y cuatro a cada grupo. El tipo del destino se expresa con cinco indicadores: uno está activo para la categoría correspondiente y los demás valen cero. Al concatenarlos se obtienen las trece entradas de la red.

La capa oculta combina esas entradas y aplica ReLU. La salida es un único número real, denominado logit, con el que se ordenan los candidatos. Un valor mayor significa mayor puntaje relativo dentro del modelo; no constituye una probabilidad de que el cliente compre un viaje. La sigmoide interviene en la formulación de la pérdida, pero el cálculo directo de la red conserva el logit.

Para usuario de entrenamiento $u$ y grupo conocido $i$:

$$\mathbf e_u\in\mathbb R^4,\quad\mathbf e_i\in\mathbb R^4,\quad
\mathbf t_i\in\{0,1\}^5,\qquad
\mathbf x_{ui}=[\mathbf e_u;\mathbf e_i;\mathbf t_i]\in\mathbb R^{13},$$

$$\mathbf h_{ui}=\operatorname{ReLU}(W_1\mathbf x_{ui}+\mathbf b_1)\in\mathbb R^4,
\qquad z_{ui}=W_2\mathbf h_{ui}+b_2\in\mathbb R.$$

Type se codifica explícitamente con cinco columnas y entra en la concatenación. La configuración n05 usa dropout $p=0$: la capa existe, pero es identidad; no se atribuye regularización activa por dropout. La salida del forward es **un logit**, sin una capa sigmoide adicional. $\sigma(z)$ sirve para la formulación Bernoulli y se combina de manera numéricamente estable con BCEWithLogitsLoss. No hay batch normalization. Número de parámetros:

$$514\cdot4+5\cdot4+(13\cdot4+4)+(4\cdot1+1)=2137.$$

Se conserva representante **semilla 0**, prefijada antes de prueba. Un usuario sin embedding/contexto válido recibe popularidad, nunca una fila aleatoria sin ajustar. Type, State y temporada casi identifican las cinco opciones: su uso no demuestra generalización a destinos nuevos. La PCA posterior utiliza solo embeddings de grupo, sin concatenar one-hot.

### Objetivo probabilístico, pesos y normalización

El conjunto contiene presencias y numerosos pares que no fueron observados. Estos últimos son desconocidos: el historial no permite afirmar que el perfil rechazó el destino. Se utiliza una codificación binaria operativa para aprender una función de ordenamiento, manteniendo explícita esa limitación de la señal implícita.

Como los pares desconocidos son más numerosos, su contribución individual se reduce mediante un peso calculado exclusivamente en entrenamiento. El peso equilibra la masa total de presencias y desconocidos. La normalización divide por la suma de los pesos, no por el número de pares. Especificar ambos elementos permite reproducir la pérdida y comprender por qué su escala difiere de una entropía cruzada sin ponderación.

Se enumeran los $514\cdot5=2570$ pares de entrenamiento: 552 presencias con etiqueta operativa $y=1$ y 2018 no observados con $y=0$. Cero significa **desconocido**, no rechazo verdadero. Un no observado puede ser un antecedente reservado; no se consulta su etiqueta dev/test para excluirlo del ajuste.

Bajo una verosimilitud Bernoulli de trabajo $p_{ui}=\sigma(z_{ui})$, el logaritmo negativo por par es

$$\ell_{ui}=-y_{ui}\log p_{ui}-(1-y_{ui})\log(1-p_{ui}).$$

La implementación usa BCEWithLogitsLoss con `reduction='none'`, y después aplica pesos propios [@pytorch_bce]:

$$w_{ui}=\begin{cases}1&y_{ui}=1,\\\alpha=552/2018&y_{ui}=0,\end{cases}
\qquad\mathcal L=\frac{\sum_{ui}w_{ui}\ell_{ui}}{\sum_{ui}w_{ui}},
\qquad\sum_{ui}w_{ui}=552+\frac{552}{2018}\,2018=1104.$$

No es `pos_weight`, ni la media sin ponderar sobre 2570. El gradiente respecto al logit es $\partial\mathcal L/\partial z_{ui}=w_{ui}(\sigma(z_{ui})-y_{ui})/1104$. Como ejemplo técnico independiente, con un positivo, tres desconocidos, logits cero y $\alpha=1/3$, el denominador es 2 y la pérdida es $\log 2$; no es desempeño del dataset.

AdamW usa tasa $0{,}01$, weight decay $0{,}001$, $\beta_1=0{,}9$, $\beta_2=0{,}999$, $\epsilon=10^{-8}$, un lote completo y un hilo de CPU. El decaimiento se aplica fuera del gradiente adaptativo [@loshchilov2019adamw]; no se suma una penalización L2 a la pérdida reportada. La población de pérdida dev son 330 pares candidatos de 86 usuarios, 86 positivos y 244 desconocidos, con el mismo $\alpha$ calculado en train y denominador $86+244\alpha$. No equivale a pérdida de ranking. La parada/checkpoint se decide por NDCG@1 warm-dev: mejora estricta, máximo 100 épocas y paciencia 12; no por la pérdida de prueba.

![Arquitectura de la red seleccionada](figuras/figM3-NN-01_arquitectura.png)

**Figura M3-NN-01.** Arquitectura n05 efectivamente implementada. Fuente: elaboración propia con la configuración n05. La arquitectura contiene 2.137 parámetros frente a 552 presencias de entrenamiento.

## 5. Selección, costos, resultados dev/test y usuarios nuevos

La selección compara configuraciones dentro de un presupuesto definido antes de observar la prueba. Los modelos simples sirven como referencias operativas: permiten valorar si la complejidad adicional de una red aporta una mejora de recuperación. Cada configuración se elige con validación y después se mantiene fija al medir prueba.

Las tablas separan la red representativa de la media de treinta inicializaciones. La representante es la semilla 0, fijada de antemano para servir recomendaciones. Las otras inicializaciones permiten medir sensibilidad del entrenamiento; no son treinta muestras distintas de clientes. Por esa razón, la desviación estándar describe variabilidad entre ajustes sobre la misma población y no un intervalo de confianza de la demanda o de la respuesta comercial.

Popularidad tiene una configuración; kNN compara 12 configuraciones k = 1–4×λ0/5/10. La red compara ocho configuraciones predeclaradas con semilla 2026, máximo 100 épocas, paciencia 12 y mejora estricta de NDCG@1 warm-dev. Empate entre redes: menor complejidad y orden prefijado; kNN: menos vecinos y menor contracción. Parada conserva el primer checkpoint con el mejor NDCG@1. No se cambia a NDCG@2 para favorecer un modelo ni se usa prueba para seleccionar.


**Tabla M3-T03a. Métricas warm_dev**

| Modelo | K | Precision | Recall | NDCG | Cobertura |
|---|---|---|---|---|---|
| Popularidad | 1 | 0.255814 | 0.255814 | 0.255814 | 0.600000 |
| Popularidad | 2 | 0.232558 | 0.465116 | 0.387869 | 0.800000 |
| kNN (k = 2; λ = 0) | 1 | 0.255814 | 0.255814 | 0.255814 | 0.800000 |
| kNN (k = 2; λ = 0) | 2 | 0.232558 | 0.465116 | 0.387869 | 1.000000 |
| Red (semilla 0) | 1 | 0.267442 | 0.267442 | 0.267442 | 0.600000 |
| Red (semilla 0) | 2 | 0.250000 | 0.500000 | 0.414170 | 0.800000 |
| Media de 30 ± DE | 1 | 0.283721 ± 0.042158 | 0.283721 ± 0.042158 | 0.283721 ± 0.042158 | 0.640000 ± 0.110172 |
| Media de 30 ± DE | 2 | 0.260078 ± 0.020763 | 0.520155 ± 0.041526 | 0.432894 ± 0.036029 | 0.853333 ± 0.089955 |



**Tabla M3-T03b. Métricas warm_test**

| Modelo | K | Precision | Recall | NDCG | Cobertura |
|---|---|---|---|---|---|
| Popularidad | 1 | 0.279070 | 0.279070 | 0.279070 | 0.400000 |
| Popularidad | 2 | 0.273256 | 0.546512 | 0.447807 | 0.800000 |
| kNN (k = 2; λ = 0) | 1 | 0.279070 | 0.279070 | 0.279070 | 0.800000 |
| kNN (k = 2; λ = 0) | 2 | 0.273256 | 0.546512 | 0.447807 | 1.000000 |
| Red (semilla 0) | 1 | 0.244186 | 0.244186 | 0.244186 | 0.600000 |
| Red (semilla 0) | 2 | 0.273256 | 0.546512 | 0.434932 | 0.800000 |
| Media de 30 ± DE | 1 | 0.250000 ± 0.040019 | 0.250000 ± 0.040019 | 0.250000 ± 0.040019 | 0.606667 ± 0.098027 |
| Media de 30 ± DE | 2 | 0.260078 ± 0.025362 | 0.520155 ± 0.050725 | 0.420449 ± 0.040440 | 0.840000 ± 0.081368 |


Fuente Tablas M3-T03a/b: evaluación final del módulo de recomendación; cada tabla utiliza los mismos 86 perfiles para todos los modelos. La media de 30 usa DE muestral ddof=1, no 30 poblaciones nuevas ni un ensemble. Dev se reutilizó para selección/parada y no es una estimación independiente.


**Tabla M3-T04. Variabilidad neuronal warm-test; extremos no seleccionables**

| K | Métrica | Media | DE | Mínimo | Máximo |
|---|---|---|---|---|---|
| 1 | precision | 0.250000 | 0.040019 | 0.186047 | 0.383721 |
| 1 | recall | 0.250000 | 0.040019 | 0.186047 | 0.383721 |
| 1 | ndcg | 0.250000 | 0.040019 | 0.186047 | 0.383721 |
| 1 | cobertura_catalogo | 0.606667 | 0.098027 | 0.400000 | 0.800000 |
| 2 | precision | 0.260078 | 0.025362 | 0.203488 | 0.296512 |
| 2 | recall | 0.520155 | 0.050725 | 0.406977 | 0.593023 |
| 2 | ndcg | 0.420449 | 0.040440 | 0.338313 | 0.515776 |
| 2 | cobertura_catalogo | 0.840000 | 0.081368 | 0.800000 | 1.000000 |


La representante 0 tiene NDCG@1 de prueba 0.244186: diferencia de −3,49 puntos porcentuales frente a popularidad. La media neuronal 0,25 también queda por debajo de las referencias 0,279070. **La red no mejoró el ranking de prueba frente a las referencias en este experimento**, sin generalizar a todas las redes o datasets, ni afirmar significancia estadística. Que una semilla máxima sea mayor no autoriza escogerla después. Fuente Tabla M3-T04: treinta inicializaciones evaluadas sobre los mismos 86 perfiles de prueba.


**Tabla M3-T05. Usuarios nuevos: estrategias globales separadas**

| Población | Modelo | K | Precision | Recall | NDCG | Cobertura |
|---|---|---|---|---|---|---|
| cold_dev | Popularidad | 1 | 0.265625 | 0.169271 | 0.265625 | 0.200000 |
| cold_dev | Popularidad | 2 | 0.296875 | 0.421875 | 0.371835 | 0.400000 |
| cold_dev | Uniforme fijado | 1 | 0.218750 | 0.140625 | 0.218750 | 1.000000 |
| cold_dev | Uniforme fijado | 2 | 0.281250 | 0.406250 | 0.346908 | 1.000000 |
| cold_test | Popularidad | 1 | 0.328125 | 0.253906 | 0.328125 | 0.200000 |
| cold_test | Popularidad | 2 | 0.328125 | 0.486979 | 0.444841 | 0.400000 |
| cold_test | Uniforme fijado | 1 | 0.296875 | 0.204427 | 0.296875 | 1.000000 |
| cold_test | Uniforme fijado | 2 | 0.273438 | 0.377604 | 0.353794 | 1.000000 |


Fuente Tabla M3-T05: evaluación de perfiles sin contexto; validación y prueba incluyen 64 perfiles cada una, con 90 y 91 objetivos relevantes, respectivamente, y cinco candidatos por perfil. Popularidad fue seleccionada con cold-dev; uniforme conserva semilla 20261130. kNN/red0 equivalen a popularidad por respaldo en 64/64: no se presentan como estrategias diferentes o personalización cold.


**Tabla M3-T06. Presupuesto, complejidad y tiempos registrados**

| Componente | Configuraciones/corridas | Estimado/almacenado | Gradiente | Tiempo registrado |
|---|---|---|---|---|
| Popularidad | 1 | 5 frecuencias + metadatos | 0 | Ajuste 0.000861s |
| kNN | 12 | Matriz5×5 de soportes/cosenos/similitudes y vecinos | 0 | 13 referencias ajuste+dev: 0.048935s |
| Red búsqueda | 8 | Embeddings/cabeza2137 en n05 | Sí | Suma 2.894793s |
| Ablación | 1 | Misma arquitectura, contenido cero | Sí | 1.768451s adicionales |
| Red final | 30 | 30 checkpoints; operativamente solo 0 | Sí | 7.020889s; 519 épocas |


Fuente Tabla M3-T06: registros de ejecución en CPU de la búsqueda y el entrenamiento final. Hiperparámetros no son parámetros aprendidos; referencias no optimizan por gradiente y no requieren30 semillas artificiales. Tiempos incluyen distintas cargas/inicializaciones/monitorización, no son benchmark aislado ni latencia de app. Quince checkpoints finales seleccionados en época 1 y variabilidad alta limitan interpretación. La ablación única mejoró top1 con contenido en 3/86 casos de búsqueda, pero empeoró Recall@2/NDCG@2: no prueba aporte uniforme ni generalización a nuevos grupos.


![Curvas de entrenamiento y validación](figuras/figM3-NN-02_curvas.png)

**Figura M3-NN-02.** Curvas de búsqueda/representante/ablación y checkpoint elegido. Fuente: curvas de entrenamiento y validación de la configuración representativa y de la ablación. El marcador identifica la época del modelo conservado.

![Figura M3-NN-03](figuras/figM3-NN-03_busqueda.png)

**Figura M3-NN-03.** Búsqueda de configuraciones neuronales, selección solo warm-dev. Fuente: resultados de las ocho configuraciones neuronales evaluadas con warm-dev.

![Figura M3-FIN-01](figuras/figM3-FIN-01_comparacion.png)

**Figura M3-FIN-01.** Comparación final de poblaciones con y sin contexto. Fuente: evaluación final, versión 2. Las poblaciones con y sin contexto se presentan por separado porque difieren en candidatos y objetivos.

![Figura M3-FIN-02](figuras/figM3-FIN-02_variabilidad.png)

**Figura M3-FIN-02.** Variabilidad de treinta redes sobre la misma cohorte. Fuente: treinta inicializaciones de la red y referencias deterministas sobre la misma partición de prueba. La dispersión corresponde a ajustes del modelo, no a nuevas muestras de perfiles.

## 6. Segmentos y cinco casos: análisis secundario

El promedio global puede ocultar comportamientos diferentes cuando los perfiles aportan cantidades distintas de contexto. Por eso se describe por separado a quienes tienen un grupo conocido y a quienes tienen dos. El corte utiliza únicamente entrenamiento: los objetivos reservados no se emplean para decidir a qué segmento pertenece un perfil.

Este análisis es descriptivo y se realiza después de fijar el protocolo principal. No cambia el modelo seleccionado ni convierte una diferencia favorable en un subgrupo pequeño en una mejora general. Las cinco fichas complementarias permiten seguir el funcionamiento con ejemplos estructurales; no se eligieron para mostrar únicamente aciertos y no representan la frecuencia de éxito de una población real.

Corte fijo por **contexto de entrenamiento**, un grupo frente a ≥ 2; en estas cohortes ≥ 2 significa exactamente dos. No se usa historial reservado para segmentar. Dev tiene 72/14 perfiles; prueba 71/15. En el segmento de 15, un solo acierto mueve 6,67 puntos porcentuales (frente a 1,41 en 71), sin que eso mida causalidad o significancia.


**Tabla M3-T07. NDCG por segmento warm-test**

| Contexto | IDs | Modelo | NDCG@1 | NDCG@2 |
|---|---|---|---|---|
| Un grupo | 71 | Popularidad | 0.281690 | 0.423871 |
| Un grupo | 71 | kNN (k = 2; λ = 0) | 0.281690 | 0.423871 |
| Un grupo | 71 | Red (semilla 0) | 0.225352 | 0.411965 |
| Un grupo | 71 | Media de 30 ± DE | 0.232394 ± 0.050411 | 0.393829 ± 0.050661 |
| Dos grupos | 15 | Popularidad | 0.266667 | 0.561101 |
| Dos grupos | 15 | kNN (k = 2; λ = 0) | 0.266667 | 0.561101 |
| Dos grupos | 15 | Red (semilla 0) | 0.333333 | 0.543643 |
| Dos grupos | 15 | Media de 30 ± DE | 0.333333 ± 0.102086 | 0.546447 ± 0.070125 |


Fuente Tabla M3-T07: métricas por perfil de warm-test, agrupadas según la cantidad de contexto de entrenamiento. El peso de ambos segmentos reconcilia la media global; la cobertura global es unión, no media de coberturas. La mejora puntual de red0 top1 con dos grupos no cambia el criterio de selección original ni compensa automáticamente su resultado global.

![Segmentos](figuras/figM3-AS-01_segmentos.png)

**Figura M3-AS-01.** NDCG por contexto, misma cohorte y candidatos congelados. Fuente: evaluación por segmentos de contexto. Las barras representan desviación estándar entre semillas y no intervalos de confianza de una población de clientes.


**Tabla M3-T08. Cinco casos estructurales, no muestra representativa**

| Ficha | ID | Población | Grupos contexto |
|---|---|---|---|
| 1 | 102 | warm_test | 1 |
| 2 | 123 | warm_test | 2 |
| 3 | 132 | warm_test | 1 |
| 4 | 252 | warm_test | 2 |
| 5 | 101 | cold_test | 0 |


Fuente Tabla M3-T08: selección por orden lexicográfico del identificador y diversidad de contexto, definida antes de revisar los aciertos. Las cinco fichas de inspección muestran contexto, candidatos, top2 de modelos, scores/mecanismos y, separadamente, objetivos reservados solo para interpretación posterior. No son entradas de recomendación ni preferencias personales inferidas. La ficha cold explicita que kNN/red0 son alias del respaldo, además del contraste uniforme. El informe presenta sus características estructurales agregadas y excluye la distribución de registros individuales.


## 7. Concentración y exposición empresarial

Una recomendación decide también qué destinos reciben visibilidad. Dos modelos pueden recuperar el mismo número de antecedentes y distribuir sus listas de forma diferente. Se examina esa dimensión contando cuántas posiciones de las listas ocupa cada grupo. Cada posición vale lo mismo; no se presupone que todas serán vistas o que producirán una reserva.

La cobertura indica qué fracción de los cinco grupos aparece al menos una vez. El índice de Herfindahl–Hirschman (HHI) resume la concentración de las participaciones: valores cercanos a uno indican que pocas opciones reciben casi toda la exposición. Una distribución equilibrada entre cinco grupos tiene HHI de 0,2. Estas medidas describen variedad y visibilidad, y deben leerse junto a las métricas de recuperación.

Se cuenta cada posición topK con el mismo peso: e_i=Σ_u1[i∈topK_u], p_i=e_i/(U·K). HHI=Σ_i p_i², entre 1/5 y 1 para cinco grupos; cobertura=#grupos con exposición/5. Se incluyen ceros y se mantienen separados warm/cold y K1/K2. Para 30 redes se calcula primero cada semilla y luego media/DE; HHI de la media de participaciones no es media de HHI. No se acumulan 30 volúmenes frente a una referencia.


**Tabla M3-T09. Concentración; cada semilla tiene su propio denominador**

| Población | K | Modelo | Posiciones | HHI | Cobertura |
|---|---|---|---|---|---|
| warm_test | 1 | Popularidad | 86 | 0.608167 | 0.400000 |
| warm_test | 1 | kNN (k = 2; λ = 0) | 86 | 0.267712 | 0.800000 |
| warm_test | 1 | Red (semilla 0) | 86 | 0.574094 | 0.600000 |
| warm_test | 1 | Media de 30 ± DE | 86 | 0.557319 ± 0.107307 | 0.606667 |
| warm_test | 2 | Popularidad | 172 | 0.335249 | 0.800000 |
| warm_test | 2 | kNN (k = 2; λ = 0) | 172 | 0.288129 | 1.000000 |
| warm_test | 2 | Red (semilla 0) | 172 | 0.283329 | 0.800000 |
| warm_test | 2 | Media de 30 ± DE | 172 | 0.322798 ± 0.019415 | 0.840000 |
| cold_test | 1 | Popularidad | 64 | 1.000000 | 0.200000 |
| cold_test | 1 | Uniforme fijado | 64 | 0.202637 | 1.000000 |
| cold_test | 2 | Popularidad | 128 | 0.500000 | 0.400000 |
| cold_test | 2 | Uniforme fijado | 128 | 0.202637 | 1.000000 |



**Tabla M3-T10. Participación por grupo warm-test, K2**

| Modelo | Leh Ladakh | Jaipur City | Goa Beaches | Kerala Backwaters | Taj Mahal | Pearson con f_train |
|---|---|---|---|---|---|---|
| Popularidad | 38.95% | 0.00% | 22.09% | 36.63% | 2.33% | 0.940956 |
| kNN (k = 2; λ = 0) | 38.95% | 1.74% | 28.49% | 9.30% | 21.51% | 0.430929 |
| Red (semilla 0) | 26.74% | 0.00% | 25.58% | 36.63% | 11.05% | 0.993434 |


Fuente Tablas M3-T09/10: conteo de posiciones de las listas de prueba de cada modelo. Las frecuencias de entrenamiento son 115 para Leh Ladakh, 100 para Jaipur City, 112 para Goa Beaches, 119 para Kerala Backwaters y 106 para Taj Mahal; la correlación sobre solo cinco grupos es descriptiva, no un contraste causal. CSV/JSON contienen todas las participaciones, incluidos cold y resúmenes por semilla. Popularidad cold concentra todo top1 en Kerala (HHI1) y top2 en Kerala/Leh (HHI0,5). kNN reduce concentración warm sin mejorar sus métricas agregadas frente a popularidad: diversidad/exposición y recuperación son dimensiones distintas.

![Exposición](figuras/figM3-AS-02_exposicion.png)

**Figura M3-AS-02.** Participación top2 y HHI por población/modelo, con DE entre redes para sus medias. Fuente: listas de recomendación de la evaluación final. La exposición es una propuesta de pantalla, no viajes realizados. Podría orientar capacidad/promoción si hubiera datos de oferta y respuesta, pero no cuantifica congestión o ingresos. No existe correspondencia verificada entre estos destinos de India y las rutas colombianas de M1; no se inventa una integración geográfica.


## 8. Campaña hipotética, sin selección con prueba

El ejemplo de campaña traduce una regla de recomendación en una audiencia potencial, sin ejecutar comunicaciones. Primero se elige el grupo más frecuente en entrenamiento; después se excluyen los perfiles que ya lo tienen en su contexto. Finalmente, se revisa a cuáles de los restantes la red representativa lo ubica en la primera posición.

Separar esos pasos permite identificar si el modelo añade una selección útil sobre una regla básica de exclusión de vistos. El ejercicio no contiene compras, exposición efectiva ni respuestas a campañas. Las tasas de conversión que se muestran son supuestos de escenario y se mantienen claramente diferenciadas de las métricas del recomendador.

Regla fijada: destino más frecuente de **train**, empate ID ascendente → **Kerala Backwaters**, 119 presencias. Considerar los 514 IDs train; excluir los 119 con ese grupo conocido. Quedan 395 elegibles. Con el modelo representativo fijado se ordena catálogo menos contexto y se incluye a quienes lo reciben primero: **395 IDs**. Se puntuó solo train para esta audiencia; no se usaron etiquetas test, roles de evaluación, valoraciones o nombres/correos. No se elige otro destino o semilla para mejorar el resultado.

La red no descarta ninguno de los 395 elegibles: en esta regla no añade segmentación respecto a excluir vistos. No prueba incremento de respuesta. El contexto permitido es parcial: podría faltar un antecedente real, pero no se consultan reservas para completar el perfil. Son registros, no clientes físicos confirmados; no se enviaron mensajes ni hubo exposición efectiva.

No existen datos de conversión: no puede estimarse una tasa validada. Solo se presenta E[conversiones | supuestos] = audiencia expuesta × tasa asumida; no se usan logits/sigmoides como probabilidades de compra. Se supone exposición del 100 % de la audiencia, como input ilustrativo modificable.


**Tabla M3-T11. Escenarios, no pronóstico comercial**

| Audiencia expuesta ASUMIDA | Tasa ASUMIDA | Conversiones esperadas condicionales |
|---|---|---|
| 395.0 | 1% | 3.95 |
| 395.0 | 3% | 11.85 |
| 395.0 | 5% | 19.75 |


Fuente Tabla M3-T11: audiencia de entrenamiento y tasas ilustrativas de 1 %, 3 % y 5 % de configuración. Son esperanzas, no conteos enteros observados, intervalos de confianza o tasas aprendidas. No se proyectan ingresos/ROI sin precios, costos y evidencia de respuesta.

![Campaña](figuras/figM3-AS-03_campana.png)

**Figura M3-AS-03.** Conversión condicional a tasas asumidas y exposición de toda la audiencia propuesta. Fuente: reglas/configuración del análisis, sin campaña ejecutada.


## 9. Proyección de los embeddings de grupo

Los vectores aprendidos tienen cuatro componentes y no pueden dibujarse directamente en un plano. El análisis de componentes principales (PCA) construye dos ejes que concentran la mayor variación de esos cinco vectores. La proyección ayuda a inspeccionar su geometría, conservando la información de cuánta variación se retiene.

Cada punto corresponde a un grupo del catálogo. Su cercanía en el dibujo es una propiedad de la representación proyectada, no una equivalencia turística ni una explicación causal de preferencias. Además, el ordenamiento final combina grupo, perfil y tipo de destino: mirar solamente los vectores de grupo no reproduce toda la decisión del modelo.

Se extrajo únicamente `grupo.weight` del modelo representativo: cinco vectores de cuatro dimensiones, sin añadir Type one-hot ni embeddings de usuario. PCA centra las columnas sin estandarizarlas y aplica una descomposición en valores singulares (SVD) y fija el signo por la mayor carga absoluta positiva [@jolliffe2016]. PC1 conserva 55,17 % y PC2 30,35 %, juntas 85,52 %. Método sin semilla de proyección, sin elegir otra red por estética.

![PCA](figuras/figM3-AS-04_embeddings.png)

**Figura M3-AS-04.** PCA2D de vectores de grupo aprendidos por representante 0, con nombres, ejes y proporción de varianza. Fuente: matriz de embeddings de grupo del modelo representativo s00.pt. Cinco puntos no prueban clusters robustos, equivalencia física o causalidad de preferencias. La cabeza usa también usuario/Type; distancias de esta proyección no son necesariamente similitudes de ranking. Los ejes no tienen significado turístico intrínseco. La figura presenta la proyección; el sitio no distribuye las matrices de vectores por perfil.


## 10. Discusión, aprendizajes y ética específica

La lectura conjunta exige separar tres preguntas: qué tan bien se recuperan los objetivos reservados, qué variedad de destinos recibe exposición y qué puede hacerse con un perfil sin contexto. Una estrategia puede destacar en una dimensión y quedar por debajo en otra. La elección empresarial necesita considerar esas diferencias junto con calidad de los datos, costo y posibilidad de supervisión.

En el experimento principal, las referencias simples constituyen el punto de comparación más sólido. La red permite estudiar representaciones aprendidas y variabilidad de entrenamiento, pero su mayor complejidad no se traduce en una mejora global de prueba. Ese resultado se conserva como conclusión del protocolo observado y no como una afirmación general sobre todos los sistemas de recomendación.

Una referencia simple ofrece un punto de comparación fuerte en un catálogo diminuto. Más parámetros y mayor cobertura no garantizaron mejor ranking de prueba. El resultado local no descarta redes con otros datos o protocolos. La variabilidad de 30 inicializaciones describe estabilidad del procedimiento sobre la misma cohorte, no incertidumbre de muestreo de clientes; no se afirma superioridad estadística.

El contenido está conectado y recibe gradientes, pero Type casi identifica los grupos y no hay prueba de destinos nuevos. Contexto corto, no observados como desconocidos, semántica de datos incierta y validación reutilizada condicionan la lectura de métricas. Los casos ilustran, no estiman frecuencia poblacional. La exposición concentrada podría limitar descubrimiento; dispersarla sin relevancia tampoco prueba utilidad empresarial. Cualquier intervención real requiere catálogo/oferta y resultados de respuesta observados.

Los riesgos y medidas específicos se reúnen con el marco común del proyecto en [Ética integrada](#etica-integrada), sin duplicar esa discusión.
