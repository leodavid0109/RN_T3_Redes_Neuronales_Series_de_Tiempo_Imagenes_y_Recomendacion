# Fundamentación matemática común {#matematica-comun}

Autoría original: B. Adaptación de integración: C, en este archivo nuevo; el original no se modifica. La columna M1 se completa desde los borradores de A, y M2 conserva la entrega de B; ambas pendientes de revisión científica de sus autores. Véase el registro de cambios.

Esta sección define los elementos que comparten los tres módulos: la neurona artificial, las funciones de activación, el algoritmo de retropropagación, los optimizadores y las técnicas de regularización. La fundamentación propia de cada módulo (arquitecturas secuenciales y pérdidas de conteo y cuantílica en M1; convolución, softmax y Grad-CAM en M2; kNN, embeddings, pérdida implícita ponderada y ranking en M3) está en la sección de cada módulo. La [Tabla COM-T01](#tbl-com-t01) resume qué elementos usa cada módulo.

| Elemento | M1 | M2 | M3 |
|---|---|---|---|
| Activaciones | ReLU, sigmoide/tanh en GRU, salida lineal de log-tasa (informe A) | ReLU (CNN), SiLU (EfficientNet), softmax | ReLU oculta; logit de salida y sigmoide implícita en BCE |
| Optimizador | Adam, epsilon 1e-7 en Keras (informe A) | AdamW (transfer), SGD con Nesterov (CNN) | AdamW |
| Regularización | L2 1e-4, dropout 0,1, parada temprana (informe A) | weight decay, dropout, parada temprana, normalización por lotes, aumento de datos | weight decay y parada temprana; dropout seleccionado 0 |

: Tabla COM-T01. Elementos usados por cada módulo. Fuente: configuraciones finales de cada módulo; M3, configuración n05 realmente seleccionada, contrastada por C; columnas M1/M2 atribuidas a sus dueños y pendientes de revisión científica propia. {#tbl-com-t01}

## Neurona artificial

Una neurona recibe un vector de entradas $\mathbf{x} \in \mathbb{R}^d$, calcula una combinación afín y le aplica una función de activación no lineal $\varphi$:

$$z = \mathbf{w}^\top \mathbf{x} + b, \qquad a = \varphi(z),$$

con pesos $\mathbf{w}$ y sesgo $b$ aprendidos. Una **capa densa** de m neuronas aplica esto en paralelo: $\mathbf{a} = \varphi(W\mathbf{x} + \mathbf{b})$, con $W \in \mathbb{R}^{m \times d}$. Una red de L capas compone estas transformaciones: $\mathbf{a}^{(l)} = \varphi^{(l)}(W^{(l)}\mathbf{a}^{(l-1)} + \mathbf{b}^{(l)})$, con $\mathbf{a}^{(0)} = \mathbf{x}$ [@goodfellow2016deep]. Una capa convolucional (M2) es una capa afín con pesos compartidos y conexiones locales, y un *embedding* (M3) equivale a seleccionar una fila de una matriz mediante un vector *one-hot*, sin sesgo adicional en esta implementación.

## Funciones de activación

| Función | Definición | Derivada | Uso |
|---|---|---|---|
| ReLU | $\varphi(z) = \max(0, z)$ | $\varphi'(z) = \mathbb{1}[z > 0]$ | capas ocultas (M2-CNN, M3) |
| SiLU [@elfwing2018silu] | $\varphi(z) = z\,\sigma(z)$ | $\sigma(z)\,[1 + z(1 - \sigma(z))]$ | capas ocultas de EfficientNet-B0 (M2) |
| Sigmoide | $\sigma(z) = 1/(1 + e^{-z})$ | $\sigma(z)(1 - \sigma(z))$ | formulación Bernoulli de M3, no capa extra en su forward; compuertas de redes recurrentes |
| Tangente hiperbólica | $\tanh(z) = (e^{z} - e^{-z})/(e^{z} + e^{-z})$ | $1 - \tanh^2(z)$ | estado candidato GRU, según informe de A; revisión científica pendiente |
| Softmax | $\mathrm{softmax}(\mathbf{z})_k = e^{z_k}/\sum_j e^{z_j}$ | $\partial p_k/\partial z_j = p_k(\mathbb{1}[k=j] - p_j)$ | salida multiclase (M2) |

: Tabla COM-T02. Funciones de activación usadas. Fuente: fórmulas y referencias de esta sección. {#tbl-com-t02}

La [Tabla COM-T02](#tbl-com-t02) resume las funciones de activación usadas. Sin activaciones no lineales, la composición de capas afines sería otra transformación afín, y la red no podría representar fronteras de decisión no lineales. ReLU no se satura para $z > 0$, lo que facilita el flujo del gradiente en redes profundas. SiLU es una versión suave y no monótona de ReLU.

## Retropropagación

El entrenamiento minimiza una pérdida media $\mathcal{L}(\theta) = \frac{1}{n}\sum_i \ell(f_\theta(\mathbf{x}_i), y_i)$ con métodos de gradiente. La retropropagación [@rumelhart1986backprop] calcula $\nabla_\theta \mathcal{L}$ aplicando la regla de la cadena de la salida hacia la entrada. Para una red densa, con $\mathbf{z}^{(l)} = W^{(l)}\mathbf{a}^{(l-1)} + \mathbf{b}^{(l)}$ y $\mathbf{a}^{(l)} = \varphi(\mathbf{z}^{(l)})$, se define el error de la capa $\boldsymbol{\delta}^{(l)} = \partial \ell / \partial \mathbf{z}^{(l)}$:

1. **Paso hacia adelante:** se calculan y guardan $\mathbf{z}^{(l)}$ y $\mathbf{a}^{(l)}$ para $l = 1, \dots, L$.
2. **Error en la salida:** $\boldsymbol{\delta}^{(L)} = \nabla_{\mathbf{a}^{(L)}} \ell \odot \varphi'(\mathbf{z}^{(L)})$. Con softmax y entropía cruzada (M2), o sigmoide y entropía cruzada binaria (M3), el producto se simplifica a $\boldsymbol{\delta}^{(L)} = \mathbf{p} - \mathbf{y}$.
3. **Propagación hacia atrás:** $\boldsymbol{\delta}^{(l)} = \big(W^{(l+1)\top} \boldsymbol{\delta}^{(l+1)}\big) \odot \varphi'(\mathbf{z}^{(l)})$, para $l = L-1, \dots, 1$.
4. **Gradientes de los parámetros:** $\dfrac{\partial \ell}{\partial W^{(l)}} = \boldsymbol{\delta}^{(l)} \mathbf{a}^{(l-1)\top}$ y $\dfrac{\partial \ell}{\partial \mathbf{b}^{(l)}} = \boldsymbol{\delta}^{(l)}$.

Para la BCE ponderada de M3, el gradiente de salida anterior se multiplica por el peso del par y se divide por la suma de pesos (1104 en train); véase la sección específica. No se usa una media uniforme sobre pares.

El costo es del mismo orden que el paso hacia adelante. En la práctica, PyTorch construye el grafo de operaciones y aplica la regla de la cadena automáticamente (diferenciación automática en modo inverso) [@paszke2019pytorch]. Los gradientes se promedian sobre un minilote $\mathcal{B}$: $\mathbf{g}_t = \frac{1}{|\mathcal{B}|}\sum_{i \in \mathcal{B}} \nabla_\theta \ell_i$.

## Optimizadores

Con $\mathbf{g}_t$ el gradiente del minilote en el paso t y $\eta_t$ la tasa de aprendizaje:

**Descenso de gradiente estocástico (SGD) con momento de Nesterov** [@sutskever2013momentum] (M2, CNN):

$$\mathbf{v}_{t} = \mu\, \mathbf{v}_{t-1} + \mathbf{g}_t, \qquad \theta_{t} = \theta_{t-1} - \eta_t\,(\mathbf{g}_t + \mu\, \mathbf{v}_{t}),$$

con $\mu = 0{,}9$. Es la forma que implementa PyTorch: el término $\mu \mathbf{v}_t$ «mira adelante» en la dirección del momento. Sin Nesterov, la actualización es $\theta_t = \theta_{t-1} - \eta_t \mathbf{v}_t$. En SGD, el *weight decay* $\lambda$ se suma al gradiente: $\mathbf{g}_t \leftarrow \mathbf{g}_t + \lambda \theta_{t-1}$.

**Adam** [@kingma2015adam] mantiene promedios móviles del gradiente y de su cuadrado, con corrección de sesgo:

$$\mathbf{m}_t = \beta_1 \mathbf{m}_{t-1} + (1-\beta_1)\mathbf{g}_t, \quad \mathbf{v}_t = \beta_2 \mathbf{v}_{t-1} + (1-\beta_2)\mathbf{g}_t^2, \quad \hat{\mathbf{m}}_t = \frac{\mathbf{m}_t}{1-\beta_1^t}, \quad \hat{\mathbf{v}}_t = \frac{\mathbf{v}_t}{1-\beta_2^t},$$

$$\theta_t = \theta_{t-1} - \eta_t\, \frac{\hat{\mathbf{m}}_t}{\sqrt{\hat{\mathbf{v}}_t} + \epsilon},$$

con $\beta_1 = 0{,}9$, $\beta_2 = 0{,}999$ y $\epsilon = 10^{-8}$. Cada parámetro tiene así un paso adaptado a la escala de sus gradientes.

**AdamW** [@loshchilov2019adamw] (M2, transfer; M3) aplica el *weight decay* **desacoplado** del gradiente:

$$\theta_t = \theta_{t-1} - \eta_t\left(\frac{\hat{\mathbf{m}}_t}{\sqrt{\hat{\mathbf{v}}_t} + \epsilon} + \lambda\, \theta_{t-1}\right).$$

En Adam, sumar $\lambda\theta$ al gradiente (regularización L2) **no** equivale a este decaimiento, porque el término L2 quedaría dividido por $\sqrt{\hat{\mathbf{v}}_t}$: el término pasaría por los momentos y el escalado adaptativo, en lugar de aplicar un encogimiento separado uniforme. AdamW corrige esa interacción. En SGD sin momento, en cambio, L2 y *weight decay* coinciden.

**Programa de la tasa de aprendizaje** (M2): calentamiento lineal durante la primera época y luego decaimiento coseno [@loshchilov2017sgdr], $\eta_t = \eta_{\max}\cdot \tfrac{1}{2}\left(1 + \cos(\pi t / T)\right)$, con T el número total de pasos.

## Regularización

- **Penalización L2 y *weight decay*.** L2 agrega $\frac{\lambda}{2}\|\theta\|_2^2$ a la pérdida y su gradiente $\lambda\theta$ encoge los pesos hacia cero. Equivale a una distribución previa gaussiana sobre los pesos (estimación MAP). AdamW aplica decaimiento desacoplado; no es, en general, la misma optimización que sumar L2 a la pérdida de Adam. En M3 no se incluye L2 en la pérdida registrada. En la regresión logística de referencia (M2), el parámetro $C = 1/\lambda$ controla la misma penalización.
- **Dropout** [@srivastava2014dropout]. En entrenamiento, cada activación se anula con probabilidad p y las restantes se escalan por $1/(1-p)$ (versión «invertida»): $\tilde{a}_j = \frac{m_j}{1-p} a_j$, con $m_j \sim \text{Bernoulli}(1-p)$. Así, $\mathbb{E}[\tilde{a}_j] = a_j$, y en inferencia la capa es la identidad. Evita que las neuronas se coadapten y equivale aproximadamente a promediar muchas subredes.
- **Parada temprana.** Se evalúa una métrica en validación al final de cada época, se guardan los parámetros de la mejor época y el entrenamiento se detiene tras P épocas sin mejora (paciencia). Limita el número efectivo de pasos de optimización, y por tanto la complejidad del modelo ajustado. En M2 la métrica es el F1 macro y P = 6 en las corridas finales.
- **Normalización por lotes** [@ioffe2015batchnorm] (M2). Normaliza cada canal con la media y la varianza del minilote y aplica una escala y un desplazamiento aprendidos (ecuaciones en la sección del Módulo 2). Además de estabilizar el entrenamiento, el ruido de las estadísticas por lote tiene un efecto regularizador.
- **Aumento de datos** (M2). Se entrena con transformaciones aleatorias de las imágenes, lo que equivale a minimizar la pérdida esperada bajo esas transformaciones e impone invariancias.

En M3 el dropout final es cero y no se utiliza normalización por lotes, aumento de datos, SGD/Nesterov o scheduler coseno. Sus explicaciones se conservan para el marco entregado por B y no se atribuyen al ajuste M3. En M3 parada temprana usa NDCG@1 warm-dev y paciencia 12.
