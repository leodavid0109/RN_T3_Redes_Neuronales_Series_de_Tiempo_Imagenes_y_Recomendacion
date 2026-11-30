## 9. Fundamentación matemática (coincide con el código de `src/m1/`)

### 9.1 Serie y horizonte

Para la ruta r, $y_{r,t} \in \{0,1,2,\dots\}$ es el número de pasajeros que abordan en la terminal de origen el día t (suma de `PASAJEROS` con `TIPO_DESPACHO = ORIGEN`). Si no hay registro ese día, el valor es faltante (NaN), no cero. En el origen o se pronostica $\hat y_{r,o+h}$ para $h = 1,\dots,30$ con estrategia **directa**: una salida por horizonte y ninguna predicción realimentada. Una entrada es válida solo si se conoce en o (rezagos $\le o$ y calendario) o con años de anticipación (festivos).

### 9.2 Neurona, activaciones y MLP

Una neurona calcula $a = g(\mathbf w^\top \mathbf x + b)$. Activaciones usadas:

- ReLU, $g(z)=\max(0,z)$, en las capas ocultas densas.
- Sigmoide, $\sigma(z) = 1/(1+e^{-z})$, y tangente hiperbólica, $\tanh$, dentro de la GRU.
- Lineal (identidad) en la salida. La salida es el logaritmo de una tasa, así que $\exp(\cdot)$ garantiza $\hat y \ge 0$.

MLP cfg5: $\mathbf h_1=\mathrm{ReLU}(W_1\mathbf x+\mathbf b_1)$ (128), $\mathbf h_2=\mathrm{ReLU}(W_2 D(\mathbf h_1)+\mathbf b_2)$ (64), $\boldsymbol\eta = W_3 D(\mathbf h_2)+\mathbf b_3$ (30), donde D es dropout. El vector $\mathbf x$ (657) concatena:

- la historia $\log(1+y_{t-55..t}) - L$, con $L=\log(1+\bar y^{(28)})$ y $\bar y^{(28)}$ la media de los últimos 28 días observados;
- la máscara de observación (56);
- el calendario de los 30 días objetivo (30 × 18);
- el nivel L/10;
- el embedding de la ruta (4).

Pronóstico: $\hat y_{t+h} = \exp(\eta_h)\,\bar y^{(28)}$.

### 9.3 GRU (arquitectura secuencial)

En cada paso $s = 1..56$, $\mathbf x_s$ = [log1p(y_s) − L, máscara_s, 7 indicadoras de día de la semana, 11 variables de calendario del día s]. Las ecuaciones siguen la implementación de Keras, con `reset_after=True`, que es el valor por defecto:

$$\mathbf z_s=\sigma(W_z\mathbf x_s+U_z\mathbf h_{s-1}+\mathbf b_z),\qquad \mathbf r_s=\sigma(W_r\mathbf x_s+U_r\mathbf h_{s-1}+\mathbf b_r)$$
$$\tilde{\mathbf h}_s=\tanh\!\big(W_h\mathbf x_s+\mathbf r_s\odot(U_h\mathbf h_{s-1}+\mathbf b^{(r)}_h)+\mathbf b_h\big),\qquad \mathbf h_s=\mathbf z_s\odot\mathbf h_{s-1}+(1-\mathbf z_s)\odot\tilde{\mathbf h}_s$$

- **Compuerta de actualización z:** decide cuánto del estado anterior se conserva, y así deja pasar memoria de varias semanas.
- **Compuerta de reinicio r:** decide cuánto del pasado entra al candidato $\tilde{\mathbf h}$.
- **Parámetros:** $3(d_x u + u^2 + 2u)$. Con $d_x=20$ y $u=32$ son 5.184.

Luego $\mathbf h_{56}$ se concatena con el calendario futuro (540), el nivel y el embedding, y pasa por una Dense de 64 con ReLU, dropout y una Dense lineal de 30. La salida se invierte igual que en el MLP.

### 9.4 Pérdida para conteos (Poisson) y su derivación

Si $y\mid\mathbf x \sim \mathrm{Poisson}(\mu)$ con $\mu = \bar y^{(28)} e^{\eta}$, la log-verosimilitud es $\ell=y\log\mu-\mu-\log y!$. Minimizar $-\ell$ respecto a η, sin la constante y dividiendo por $\bar y^{(28)}$, da la pérdida implementada en escala relativa $z = y/\bar y^{(28)}$:

$$\mathcal L_{\text{Pois}}=\frac{\sum_{i,h} m_{i,h}\,\big(e^{\eta_{i,h}}-z_{i,h}\,\eta_{i,h}\big)}{\sum_{i,h} m_{i,h}}$$

donde $m_{i,h}=1$ si el objetivo fue observado; un día faltante no aporta gradiente. Como $\partial\mathcal L/\partial\eta = e^{\eta}-z$, el óptimo cumple $e^{\eta}=\mathbb E[z\mid\mathbf x]$: la red estima la **media** condicional.

**Limitación:** la Poisson supone varianza = media, pero el EDA midió sobredispersión fuerte (varianza cientos de veces la media). La pérdida sigue siendo una estimación consistente de la media (cuasi-verosimilitud). Lo que no sirve son los intervalos derivados de la Poisson, y por eso el P90 se estima aparte, con pérdida cuantílica.

### 9.5 Pérdida cuantílica (P90) desde un modelo probabilístico

Si el error sigue una distribución de Laplace asimétrica con parámetro τ, la negativa de su log-verosimilitud es, salvo constantes, la pérdida *pinball*:

$$\rho_\tau(u)=\max(\tau u,(\tau-1)u),\qquad u=y-q$$

Su riesgo esperado $\mathbb E[\rho_\tau(Y-q)]$ tiene derivada $F(q)-\tau$, así que se minimiza en $q = F^{-1}(\tau)$, el cuantil τ. En el código, $q = e^{\eta}\bar y^{(28)}$, se usa τ = 0,9 y la misma máscara de faltantes.

### 9.6 Backpropagation, Adam y regularización

**Backpropagation.** Para la capa l, con $\mathbf a^{(l)} = g(\mathbf z^{(l)})$ y $\mathbf z^{(l)} = W^{(l)}\mathbf a^{(l-1)}+\mathbf b^{(l)}$:

$$\boldsymbol\delta^{(L)}=\partial\mathcal L/\partial\mathbf z^{(L)},\quad \boldsymbol\delta^{(l)}=(W^{(l+1)})^\top\boldsymbol\delta^{(l+1)}\odot g'(\mathbf z^{(l)}),\quad \partial\mathcal L/\partial W^{(l)}=\boldsymbol\delta^{(l)}(\mathbf a^{(l-1)})^\top$$

En la GRU el gradiente se propaga por los 56 pasos (*backpropagation through time*), y el término $\mathbf z_s\odot\mathbf h_{s-1}$ ofrece un camino aditivo que atenúa el desvanecimiento del gradiente.

**Adam** (tasa α = 10⁻³, β₁ = 0,9, β₂ = 0,999 y ε = 10⁻⁷, valores por defecto de Keras):

$$m_t=\beta_1 m_{t-1}+(1-\beta_1)g_t,\quad v_t=\beta_2 v_{t-1}+(1-\beta_2)g_t^2,\quad \hat m_t=\frac{m_t}{1-\beta_1^t},\ \hat v_t=\frac{v_t}{1-\beta_2^t},\quad \theta_t=\theta_{t-1}-\alpha\frac{\hat m_t}{\sqrt{\hat v_t}+\epsilon}$$

**Regularización.**

- **L2:** $\mathcal L + \lambda\sum\|W\|^2$ con λ = 10⁻⁴, en todos los kernels; en la GRU también en los pesos recurrentes U.
- **Dropout (invertido):** durante el entrenamiento $D(\mathbf h)=\mathbf h\odot\mathbf m/(1-p)$ con $m_j\sim\mathrm{Bernoulli}(1-p)$, y en la predicción es la identidad.
- **Parada temprana:** las ventanas de los últimos 28 orígenes antes de o − 30 forman una validación interna que no ajusta pesos. Con paciencia de 15 épocas en el MLP y 10 en la GRU, se restauran los pesos de la mejor época.

### 9.7 Métricas

Sobre el conjunto común de pares (ruta, fecha) evaluables E, es decir, con valor real observado y pronóstico de todos los modelos:

$$\mathrm{MAE}=\frac1{|E|}\sum|y-\hat y|,\qquad \mathrm{RMSE}=\sqrt{\frac1{|E|}\sum(y-\hat y)^2},\qquad \mathrm{MASE}=\frac1{|E|}\sum\frac{|y_{r,t}-\hat y_{r,t}|}{s_{r,o}},\quad s_{r,o}=\mathrm{media}_{j\le o}|y_{r,j}-y_{r,j-7}|$$

La escala $s_{r,o}$ es el error del naive estacional de 7 días dentro de la muestra disponible en el origen. MASE < 1 significa mejor que ese naive a un paso dentro de la muestra.

$$\text{Cobertura}=\frac1{|E|}\sum\mathbb 1[y\le\hat q_{0,9}],\qquad \text{Pérdida cuantílica}=\frac1{|E|}\sum\rho_{0,9}(y-\hat q_{0,9})$$

### 9.8 Dimensionamiento de flota y conductores

Para el par p con sentidos a y b, el día d:

$$n_{s,d}=\Big\lceil\frac{c\,y_{s,d}}{C_p\,\varphi}\Big\rceil,\qquad T_{p,d}=2\max(n_{a,d},n_{b,d}),\qquad k_p=\max\!\Big(1,\Big\lfloor\frac{H_{op}}{t_p+t_{al}}\Big\rfloor\Big),\qquad V_{p,d}=\Big\lceil\frac{T_{p,d}}{k_p}\Big\rceil$$

- **c, cuota de mercado:** la empresa ficticia atiende una fracción de la demanda total del corredor (supuesto).
- **$C_p$, sillas:** capacidad de la clase de vehículo del par.
- **φ, ocupación objetivo:** fracción de las sillas que se planea llenar; deja holgura para la variación dentro del día.
- **$T_{p,d}$, tramos:** se toma el máximo de los dos sentidos porque el vehículo que sale debe regresar en el día. El sentido con menos demanda viaja con sillas libres. Así se incorpora el sentido de regreso, que es otra serie.
- **$k_p$, tramos por vehículo y día:** caben en la ventana de operación $H_{op}$ según el tiempo de recorrido $t_p$ y el de alistamiento $t_{al}$.

Conductores:

$$W_{p,d}=T_{p,d}(t_p+t_{al})\,c_p,\quad c_p=\begin{cases}2&t_p>8\text{ h}\\1&\text{si no}\end{cases},\qquad K_{p,d}=\Big\lceil\frac{W_{p,d}}{j}\Big\rceil,\ j=\frac{47}{6}\text{ h}$$
$$P_p=\Big\lceil\frac{\max\big(\tfrac16\sum_{d\in\text{semana}}K_{p,d},\ \max_d K_{p,d}\big)}{1-a}\Big\rceil$$

- **$c_p$:** el segundo conductor se exige cuando el recorrido supera ocho horas (Res. 315 de 2013, art. 6).
- **j, jornada diaria equivalente:** 47 h semanales (Ley 2101 de 2021, art. 3, vigente en diciembre de 2023) repartidas en 6 días, con el día de descanso que exige el art. 161 del CST.
- **$P_p$, plantilla:** cubre la carga semanal con un día de descanso por conductor, cubre el día pico y suma el ausentismo a.
