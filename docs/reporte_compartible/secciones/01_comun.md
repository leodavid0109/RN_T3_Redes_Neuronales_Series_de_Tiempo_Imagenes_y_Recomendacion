# Fundamentación matemática común {#matematica-comun}

**Autoría y precisión de la copia:** texto común de B, entrega `1589543`; adaptaciones de C, pendientes de revisión de B. M3 usa n05, embeddings 4+4 y Type one-hot de cinco columnas, cabeza 13→4→1, 2.137 parámetros, logit, dropout 0 y BCE ponderada con denominador train 1.104. AdamW es desacoplado. Se conserva representante 0 y treinta semillas sobre la misma población; no se incorpora otra selección. Los valores M1 se atribuyen al informe de cierre de A; la verificación editorial no certifica su validez científica.

Esta sección define los elementos que comparten los tres módulos: la neurona artificial, las funciones de activación, el algoritmo de retropropagación, los optimizadores y las técnicas de regularización. La fundamentación propia de cada módulo (la red recurrente GRU y su función de pérdida en M1; convolución, softmax y Grad-CAM en M2; *embeddings* y pérdidas de recomendación en M3) está en la sección de cada módulo. La [Tabla COM-T01](#tbl-com-t01) resume qué elementos usa cada módulo.

| Elemento | M1 (pronóstico de demanda) | M2 (conducción distractiva) | M3 (recomendación) |
|---|---|---|---|
| Activaciones | ReLU (capas densas ocultas del MLP y de la GRU); sigmoide y tanh (internas de la GRU); lineal (salida) | ReLU (CNN), SiLU (EfficientNet-B0), softmax (salida) | ReLU oculta; salida lineal de un logit, sin capa sigmoide adicional |
| Optimizador | Adam (η = 10⁻³, valores por defecto de Keras), lote de 256 | AdamW (transfer), SGD con momento de Nesterov (CNN) | AdamW |
| Regularización | L2 con λ = 10⁻⁴ (pesos y, en la GRU, pesos recurrentes); dropout 0,1; parada temprana | *Weight decay*, dropout, parada temprana, normalización por lotes, aumento de datos | AdamW desacoplado y parada temprana; dropout final 0 (identidad) |

: Tabla COM-T01. Elementos matemáticos usados por cada módulo. Fuente: configuraciones finales reportadas por el responsable de cada módulo. {#tbl-com-t01}

## Neurona artificial

Una neurona recibe un vector de entradas $\mathbf{x} \in \mathbb{R}^d$, calcula una combinación afín y le aplica una función de activación $\varphi$:

$$z = \mathbf{w}^\top \mathbf{x} + b, \qquad a = \varphi(z),$$

con pesos $\mathbf{w}$ y sesgo $b$ aprendidos. Una **capa densa** de m neuronas aplica esto en paralelo: $\mathbf{a} = \varphi(W\mathbf{x} + \mathbf{b})$, con $W \in \mathbb{R}^{m \times d}$. Una red de L capas compone estas transformaciones: $\mathbf{a}^{(l)} = \varphi^{(l)}(W^{(l)}\mathbf{a}^{(l-1)} + \mathbf{b}^{(l)})$, con $\mathbf{a}^{(0)} = \mathbf{x}$ [@goodfellow2016deep]. Las demás capas de los tres módulos son casos particulares de esta idea: una capa convolucional (M2) es una capa afín con pesos compartidos y conexiones locales; un *embedding* (M3) selecciona una fila mediante un vector *one-hot*, sin sesgo adicional en esta implementación; y las compuertas de la GRU (M1) son capas afines sobre la entrada y el estado anterior, seguidas de una activación sigmoide o tanh.

## Funciones de activación

| Función | Definición | Derivada | Uso |
|---|---|---|---|
| ReLU | $\varphi(z) = \max(0, z)$ | $\varphi'(z) = \mathbb{1}[z > 0]$ | capas ocultas (M1: capas densas del MLP y la capa densa de 64 neuronas de la GRU; M2: CNN; M3) |
| SiLU [@elfwing2018silu] | $\varphi(z) = z\,\sigma(z)$ | $\sigma(z)\,[1 + z(1 - \sigma(z))]$ | capas ocultas de EfficientNet-B0 (M2) |
| Sigmoide | $\sigma(z) = 1/(1 + e^{-z})$ | $\sigma(z)(1 - \sigma(z))$ | compuertas de actualización y de reinicio de la GRU (M1); formulación Bernoulli de M3, no una capa extra en forward |
| Tangente hiperbólica | $\tanh(z) = (e^{z} - e^{-z})/(e^{z} + e^{-z})$ | $1 - \tanh^2(z)$ | estado candidato $\tilde{\mathbf{h}}$ de la GRU (M1) |
| Lineal (identidad) | $\varphi(z) = z$ | $1$ | salida de las dos redes de M1 (logaritmo de una tasa) |
| Softmax | $\mathrm{softmax}(\mathbf{z})_k = e^{z_k}/\sum_j e^{z_j}$ | $\partial p_k/\partial z_j = p_k(\mathbb{1}[k=j] - p_j)$ | salida multiclase (M2) |

: Tabla COM-T02. Funciones de activación usadas en los tres módulos. Fuente: elaboración propia a partir de @goodfellow2016deep y de las configuraciones de cada módulo. {#tbl-com-t02}

La [Tabla COM-T02](#tbl-com-t02) resume las funciones de activación usadas. Sin activaciones no lineales, la composición de capas afines sería otra transformación afín, y la red no podría representar relaciones no lineales. ReLU no se satura para $z > 0$, lo que facilita el flujo del gradiente en redes profundas; SiLU es una versión suave y no monótona de ReLU.

Las dos activaciones internas de la GRU cumplen papeles distintos. La sigmoide toma valores en $(0, 1)$, por lo que sirve de compuerta: cada componente decide qué fracción del estado anterior se conserva (compuerta de actualización $\mathbf{z}$) o se usa para proponer el nuevo estado (compuerta de reinicio $\mathbf{r}$). La tangente hiperbólica toma valores en $(-1, 1)$ y está centrada en cero, lo que mantiene acotado el estado candidato $\tilde{\mathbf{h}}$ a lo largo de muchos pasos de tiempo.

La salida lineal de M1 representa el logaritmo de una tasa, $\hat{y} = \log \hat{\lambda}$. La predicción se recupera como $\hat{\lambda} = \exp(\hat{y})$, que es siempre no negativa, como corresponde a una demanda. Así la red puede producir cualquier número real sin violar esa restricción.

## Retropropagación

El entrenamiento minimiza una pérdida media $\mathcal{L}(\theta) = \frac{1}{n}\sum_i \ell(f_\theta(\mathbf{x}_i), y_i)$ con métodos de gradiente. La retropropagación [@rumelhart1986backprop] calcula $\nabla_\theta \mathcal{L}$ aplicando la regla de la cadena de la salida hacia la entrada. Para una red densa, con $\mathbf{z}^{(l)} = W^{(l)}\mathbf{a}^{(l-1)} + \mathbf{b}^{(l)}$ y $\mathbf{a}^{(l)} = \varphi(\mathbf{z}^{(l)})$, se define el error de la capa $\boldsymbol{\delta}^{(l)} = \partial \ell / \partial \mathbf{z}^{(l)}$:

1. **Paso hacia adelante:** se calculan y guardan $\mathbf{z}^{(l)}$ y $\mathbf{a}^{(l)}$ para $l = 1, \dots, L$.
2. **Error en la salida:** $\boldsymbol{\delta}^{(L)} = \nabla_{\mathbf{a}^{(L)}} \ell \odot \varphi'(\mathbf{z}^{(L)})$. Con softmax y entropía cruzada (M2), o sigmoide y entropía cruzada binaria (M3), el producto se simplifica a $\boldsymbol{\delta}^{(L)} = \mathbf{p} - \mathbf{y}$. Con salida lineal (M1), $\varphi' = 1$ y el error de salida es directamente la derivada de la pérdida respecto a la salida.
Para M3, la BCE ponderada multiplica el gradiente por el peso del par y normaliza por la suma de pesos: $w_{ui}(\sigma(z_{ui})-y_{ui})/1104$. La media uniforme anterior es el caso genérico, no su pérdida de ajuste.

3. **Propagación hacia atrás:** $\boldsymbol{\delta}^{(l)} = \big(W^{(l+1)\top} \boldsymbol{\delta}^{(l+1)}\big) \odot \varphi'(\mathbf{z}^{(l)})$, para $l = L-1, \dots, 1$.
4. **Gradientes de los parámetros:** $\dfrac{\partial \ell}{\partial W^{(l)}} = \boldsymbol{\delta}^{(l)} \mathbf{a}^{(l-1)\top}$ y $\dfrac{\partial \ell}{\partial \mathbf{b}^{(l)}} = \boldsymbol{\delta}^{(l)}$.

En una red recurrente (M1) se aplica la misma regla de la cadena sobre la red «desplegada» en el tiempo: como los pesos se comparten entre pasos, su gradiente es la suma de las contribuciones de cada paso (retropropagación a través del tiempo). El costo es del mismo orden que el paso hacia adelante. En la práctica, las bibliotecas construyen el grafo de operaciones y aplican la regla de la cadena automáticamente (diferenciación automática en modo inverso): Keras en M1 y PyTorch [@paszke2019pytorch] en M2 y M3. Los gradientes se promedian sobre un minilote $\mathcal{B}$: $\mathbf{g}_t = \frac{1}{|\mathcal{B}|}\sum_{i \in \mathcal{B}} \nabla_\theta \ell_i$; en M1, $|\mathcal{B}| = 256$ para las dos redes.

## Optimizadores

Con $\mathbf{g}_t$ el gradiente del minilote en el paso t y $\eta_t$ la tasa de aprendizaje:

**Descenso de gradiente estocástico (SGD) con momento de Nesterov** [@sutskever2013momentum] (M2, CNN):

$$\mathbf{v}_{t} = \mu\, \mathbf{v}_{t-1} + \mathbf{g}_t, \qquad \theta_{t} = \theta_{t-1} - \eta_t\,(\mathbf{g}_t + \mu\, \mathbf{v}_{t}),$$

con $\mu = 0{,}9$. Es la forma que implementa PyTorch: el término $\mu \mathbf{v}_t$ «mira adelante» en la dirección del momento. Sin Nesterov, la actualización es $\theta_t = \theta_{t-1} - \eta_t \mathbf{v}_t$. En SGD, el *weight decay* $\lambda$ se suma al gradiente: $\mathbf{g}_t \leftarrow \mathbf{g}_t + \lambda \theta_{t-1}$.

**Adam** [@kingma2015adam] (M1) mantiene promedios móviles del gradiente y de su cuadrado, con corrección de sesgo:

$$\mathbf{m}_t = \beta_1 \mathbf{m}_{t-1} + (1-\beta_1)\mathbf{g}_t, \quad \mathbf{v}_t = \beta_2 \mathbf{v}_{t-1} + (1-\beta_2)\mathbf{g}_t^2, \quad \hat{\mathbf{m}}_t = \frac{\mathbf{m}_t}{1-\beta_1^t}, \quad \hat{\mathbf{v}}_t = \frac{\mathbf{v}_t}{1-\beta_2^t},$$

$$\theta_t = \theta_{t-1} - \eta\, \frac{\hat{\mathbf{m}}_t}{\sqrt{\hat{\mathbf{v}}_t} + \epsilon}.$$

Cada parámetro tiene así un paso adaptado a la escala de sus gradientes. M1 usa los valores por defecto de Keras: $\eta = 10^{-3}$, $\beta_1 = 0{,}9$, $\beta_2 = 0{,}999$ y $\epsilon = 10^{-7}$. En PyTorch (M2 y M3), el valor por defecto es $\epsilon = 10^{-8}$; los demás coinciden.

**AdamW** [@loshchilov2019adamw] (M2, transfer; M3) aplica el *weight decay* **desacoplado** del gradiente:

$$\theta_t = \theta_{t-1} - \eta_t\left(\frac{\hat{\mathbf{m}}_t}{\sqrt{\hat{\mathbf{v}}_t} + \epsilon} + \lambda\, \theta_{t-1}\right).$$

En Adam, sumar $\lambda\theta$ al gradiente (regularización L2) **no** equivale a este decaimiento, porque el término L2 quedaría dividido por $\sqrt{\hat{\mathbf{v}}_t}$: el término L2 pasaría por los momentos y el escalado adaptativo, en lugar de aplicar un encogimiento separado uniforme. AdamW corrige esa interacción. En SGD sin momento, en cambio, L2 y *weight decay* coinciden.

**Programa de la tasa de aprendizaje** (M2): calentamiento lineal durante la primera época y luego decaimiento coseno [@loshchilov2017sgdr], $\eta_t = \eta_{\max}\cdot \tfrac{1}{2}\left(1 + \cos(\pi t / T)\right)$, con T el número total de pasos. M1 usa una tasa constante.

## Regularización

- **Penalización L2 y *weight decay*.** L2 agrega a la pérdida un término proporcional a $\|\theta\|_2^2$, cuyo gradiente encoge los pesos hacia cero; equivale a una distribución previa gaussiana sobre los pesos (estimación MAP). En M1, Keras suma $\lambda \sum_j w_j^2$ con $\lambda = 10^{-4}$ sobre los pesos de las capas (*kernel*) y, en la GRU, también sobre los pesos recurrentes. Como M1 optimiza con Adam, esta penalización entra en el gradiente y queda escalada por $\sqrt{\hat{\mathbf{v}}_t}$, como se explicó arriba. En M2 y M3 se usa la versión desacoplada de AdamW (y la acoplada en el SGD de la CNN). En la regresión logística de referencia (M2), el parámetro $C = 1/\lambda$ controla la misma penalización.
- **Dropout** [@srivastava2014dropout]. En entrenamiento, cada unidad se anula con probabilidad p y las restantes se escalan por $1/(1-p)$ (versión «invertida»): $\tilde{a}_j = \frac{m_j}{1-p} a_j$, con $m_j \sim \text{Bernoulli}(1-p)$. Así, $\mathbb{E}[\tilde{a}_j] = a_j$, y en inferencia la capa es la identidad. Evita que las neuronas se coadapten y equivale aproximadamente a promediar muchas subredes. Valores finales: $p = 0{,}1$ en las dos redes de M1 (en la búsqueda de hiperparámetros del MLP también se probó 0,3); $p = 0{,}2$ en la cabeza del modelo de transfer learning y $p = 0{,}4$ en la CNN desde cero de M2.
- **Parada temprana.** Se evalúa una métrica en validación al final de cada época, se guardan los parámetros de la mejor época y el entrenamiento se detiene tras P épocas sin mejora (paciencia). Limita el número efectivo de pasos de optimización y, por tanto, la complejidad del modelo ajustado, por lo que actúa como regularización implícita. En M1, P = 15 en el MLP (máximo 200 épocas) y P = 10 en la GRU (máximo 100 épocas), con restauración de los mejores pesos; la validación usa las ventanas temporales más recientes, lo que evita la fuga de información del futuro. En M2 la métrica es el F1 macro y P = 6 en las corridas finales.
- **Normalización por lotes** [@ioffe2015batchnorm] (M2). Normaliza cada canal con la media y la varianza del minilote y aplica una escala y un desplazamiento aprendidos (ecuaciones en la sección del Módulo 2). Además de estabilizar el entrenamiento, el ruido de las estadísticas por lote tiene un efecto regularizador.
- **Aumento de datos** (M2). Se entrena con transformaciones aleatorias de las imágenes, lo que equivale a minimizar la pérdida esperada bajo esas transformaciones e impone invariancias.

En M3 la parada usa NDCG@1 warm-dev, paciencia 12, máximo 100 épocas y mejora estricta. Dropout p=0 no aporta regularización activa. La formulación y los resultados específicos se desarrollan en M3.
