# 4. M2: clasificación de conducción distractiva {#seccion-m2}

El caso de uso a bordo es un objetivo de diseño: no se certifican aquí latencia menor de un segundo, despliegue en flota o validez fuera del dominio.

La empresa quiere instalar cámaras en sus vehículos para detectar cuándo un conductor maneja distraído y generar una alerta. En este módulo se entrenan y comparan tres clasificadores de imágenes: una regresión logística sobre características de una red preentrenada congelada (modelo de referencia), una red convolucional diseñada y entrenada desde cero, y una EfficientNet-B0 con ajuste fino. Después se traduce el mejor modelo en una política de alertas. El análisis comprende auditoría del conjunto, partición por conductor o sesión, comparación de modelos e interpretación de las alertas.

## Caso de uso

- **Quién recibe la alerta:** el conductor, mediante una señal sonora y visual en la cabina, en tiempo real. En segundo lugar, el área de seguridad operacional de la empresa, que recibe un resumen por turno (frecuencia de alertas por conductor y ruta). Ese resumen sirve para la capacitación, no para sanciones automáticas.
- **En qué momento:** mientras el vehículo está en marcha. La cámara toma imágenes periódicas del puesto de conducción, el modelo las clasifica a bordo y el objetivo de diseño es emitir la alerta en menos de un segundo (latencia de operación no medida en el estudio).
- **Qué acción desencadena:** recuperar la atención (soltar el teléfono, volver la vista a la vía). Si las alertas se repiten en un turno, una revisión humana de las imágenes y una conversación de seguridad con el conductor.
- **Restricciones del vehículo:**
  - una cámara fija, de baja resolución, que también debe funcionar con poca luz;
  - cómputo embarcado modesto (sin GPU dedicada), lo que favorece una red liviana: EfficientNet-B0 tiene unos 4 millones de parámetros, y el modelo final ocupa 16 MB y clasifica una imagen en CPU; el tiempo de inferencia en una flota no se midió en este estudio;
  - procesamiento en el dispositivo, para no transmitir imágenes de las personas.
  Una alerta que no se dispara deja pasar un riesgo; una que se dispara sin motivo hace que los conductores dejen de prestarle atención. Por eso el umbral se elige según el costo relativo de cada error.

## Datos: cómo se construyó realmente el conjunto

Se usó el *Multi-Class Driver Behavior Image Dataset* [@afridi2024dataset], descrito en *Data in Brief* [@afridi2025dib]. Según el artículo, contiene 7.286 imágenes JPEG de 400 × 600 píxeles, tomadas en octubre de 2024 en Dhaka (Bangladesh) con dos celulares, en carros particulares y buses públicos, de 178 conductores. Se organiza en cinco clases : conducción segura (1.679), giro (1.343), hablar por teléfono (1.513), escribir en el teléfono (1.561) y otros comportamientos riesgosos (1.190). Los conteos de la descarga coinciden exactamente con el artículo.

El inventario de los archivos (`py run.py inventario`) y el análisis de su procedencia contradicen el resto de la descripción:

1. **Formato y resolución.** No hay ninguna imagen de 400 × 600. El 91,1 % mide 640 × 480 (`img_N.jpg`). Hay fotos de celular de hasta 3120 × 4160 píxeles (436), PNG de 683 × 384 (183), capturas de pantalla (17) e imágenes con nombres de exportación de una aplicación de mensajería (11). Además, 113 fotos traen la rotación en la etiqueta EXIF; todo el flujo la aplica al leer.
2. **Archivos dañados.** Diez archivos (4 de «giro» y 6 de «otros») contienen solo bytes en cero, y ya venían así en el .zip publicado (CRC-32 correcto). Se excluyen, y quedan **7.276 imágenes**.
3. **Procedencia.** Las 6.639 imágenes `img_N.jpg` y los 183 PNG tienen fecha de modificación de 2019, anterior a la recolección declarada. Al revisar pares de imágenes muy similares se observó que el volante está a la izquierda (en Bangladesh va a la derecha), con la cámara fija del lado del pasajero y el mismo interior de vehículo en todas. Se cruzaron los nombres con la lista de conductores de la competencia *State Farm Distracted Driver Detection* de Kaggle [@statefarm2016]: **las 6.639 imágenes `img_N.jpg` pertenecen al conjunto de entrenamiento de State Farm**, con una correspondencia exacta de clases ([Tabla M2-T01](#tbl-m2-t01)). El artículo no lo declara.

<span id="tbl-m2-t01"></span>

**Tabla M2-T01.** Correspondencia entre las clases del conjunto y las de State Farm (6.629 imágenes legibles). Fuente: elaboración propia con `driver_imgs_list.csv` de State Farm (2016).

| Clase publicada | Clase original de State Farm | Imágenes |
|---|---|---|
| Conducción segura | c0 *safe driving* | 1.531 |
| Escribir en el teléfono | c1 + c3 *texting* (derecha e izquierda) | 1.505 |
| Hablar por teléfono | c2 + c4 *talking on the phone* (derecha e izquierda) | 1.434 |
| Giro | **c7 *reaching behind*** | 1.187 |
| Otros | c5 radio, c6 beber, c8 peinarse o maquillarse, c9 hablar con el pasajero | 972 |


En consecuencia, la composición real de las 7.276 imágenes es:
- **91,1 % de State Farm:** 26 conductores en escenas montadas en EE. UU., cada uno presente en las cinco clases;
- **2,5 % de PNG de 2019** de procedencia no identificada;
- **6,4 % de fotos de 2024** compatibles con la descripción del artículo, que parecen tomadas en un automóvil estacionado.

Además, la clase «giro» significa cosas distintas según la procedencia: en State Farm es estirarse hacia el asiento trasero (una distracción), y en las fotos de 2024 es un giro real de la cabeza o del volante.

<span id="fig-m2-f01"></span>

![Número de imágenes por clase. Fuente: elaboración propia con datos de Afridi et al. (2024).](figuras/M2_figM2-1_imagenes_por_clase.png)

**Figura M2-F01.** Número de imágenes por clase. Fuente: elaboración propia con datos de Afridi et al. (2024).




## Análisis descriptivo

- **Balance de clases** ([Figura M2-F01](#fig-m2-f01)): la clase mayor (conducción segura, 23,1 %) y la menor (otros, 16,3 %) están en una razón de 1,42. El desbalance es moderado, así que no se repondera la pérdida y se reporta el F1 macro.
- **Iluminación** ([Figura M2-F03](#fig-m2-f03)): el brillo medio es similar entre clases. La variabilidad la dominan la procedencia y la hora: State Farm tiene luz exterior intensa, y las fotos de 2024, iluminación interior difusa.
- **Ángulo y vehículo:** en State Farm el ángulo y el vehículo son prácticamente constantes; en las fotos de 2024, otro ángulo, otro vehículo y otra cámara. No hay imágenes de buses identificables.
- **Riesgo de atajo por metadatos:** una regresión logística que predice la clase **solo** con el origen, la resolución, el tamaño del archivo, el brillo y la rotación EXIF obtiene una exactitud de 0,262 en validación cruzada, frente a 0,231 de predecir siempre la clase mayoritaria. Los metadatos casi no delatan la clase.
- **Duplicados:** no hay copias exactas (0 MD5 repetidos), pero sí muchísimos **casi duplicados**: la imagen típica tiene una vecina casi idéntica (sección siguiente).

**Hipótesis de dificultad:**
1. «Escribir» y «hablar» se confundirán por compartir el teléfono y la postura de la mano.
2. «Otros» será la clase más difícil, por agrupar conductas heterogéneas.
3. «Giro» se confundirá con conducción segura.

La matriz de confusión confirma la 2, refuta la 1 (escribir y hablar casi no se confunden: ≤ 1 %) y confirma parcialmente la 3 en las fotos de 2024, donde «giro» es un giro real.

<span id="fig-m2-f03"></span>

![Brillo medio de las imágenes por clase. Fuente: elaboración propia.](figuras/M2_figM2-3_brillo_por_clase.png)

**Figura M2-F03.** Brillo medio de las imágenes por clase. Fuente: elaboración propia.


## Partición sin fuga de información

Una partición aleatoria por imagen dejaría fotogramas casi idénticos del mismo conductor y de la misma sesión en entrenamiento y en prueba. Las métricas quedarían infladas [@kapoor2023leakage]. El procedimiento (`py run.py duplicados` y `py run.py particion`) fue:

1. **Similitud entre imágenes:**
   - Se extraen *embeddings* de ResNet-18 preentrenada en ImageNet [@deng2009imagenet] para la imagen y su volteo horizontal.
   - Se usa el **coseno centrado**: a cada vector se le resta el vector promedio antes de normalizar. Las características salen de una ReLU, son todas no negativas, y sin centrar el coseno entre imágenes no relacionadas tiene mediana 0,85. Centrado, la mediana es 0,02 y el percentil 99,9 es 0,82 ([Figura M2-F04](#fig-m2-f04)).
   - La similitud de un par es el máximo entre la imagen, su volteo y el volteo de la otra, calculado en ambas direcciones, porque el volteo no es simétrico.
   - El hash perceptual (pHash) se descartó como criterio: en este conjunto, el 0,1 % de los pares aleatorios ya tiene distancia de Hamming ≤ 4.
2. **Calibración visual** : en todos los pares revisados con coseno centrado ≥ 0,80 aparece la misma persona, en el mismo vehículo y en la misma sesión. Entre conductores distintos de State Farm, el coseno máximo es 0,656.
3. **Grupos** (*union-find*): las imágenes de un mismo conductor de State Farm, las de una misma sesión de captura (fotos sin conductor conocido tomadas con menos de 10 minutos de diferencia, según la fecha del nombre del archivo) y los pares con coseno centrado ≥ 0,75. La sesión fue necesaria porque, en las fotos de 2024, la similitud no bastaba: la revisión visual encontró a la misma persona en particiones distintas con coseno 0,73.
4. **Partición por grupos** dentro de cada procedencia ([Tabla M2-T02](#tbl-m2-t02), [Figura M2-F06](#fig-m2-f06)), eligiendo entre 2.000 órdenes aleatorios (semilla 42) el más cercano a 70/15/15 y a la distribución de clases.
5. **Verificación independiente:** se recalculan las similitudes entre particiones. Ningún grupo, MD5 ni par ≥ 0,75 queda compartido. El coseno máximo entre particiones es 0,734 (validación → entrenamiento), 0,626 (prueba → entrenamiento) y 0,566 (prueba → validación) ([Figura M2-F07](#fig-m2-f07)).

<span id="tbl-m2-t02"></span>

**Tabla M2-T02.** Partición final. Fuente: elaboración propia (`modulo2/data/processed/verificacion_fuga.json`).

| | Entrenamiento | Validación | Prueba |
|---|---|---|---|
| Imágenes | 5.076 (69,8 %) | 1.067 (14,7 %) | 1.133 (15,6 %) |
| Conductores de State Farm | 17 | 5 | 4 (p012, p039, p051, p075) |
| Fotos de otras procedencias | 443 | 68 | 136 (una sesión completa de 2024) |


<span id="fig-m2-f04"></span>

![Coseno centrado con el vecino más cercano frente a pares aleatorios. Fuente: elaboración propia.](figuras/M2_figM2-4_distribucion_similitud.png)

**Figura M2-F04.** Coseno centrado con el vecino más cercano frente a pares aleatorios. Fuente: elaboración propia.




<span id="fig-m2-f06"></span>

![Imágenes por clase, partición y procedencia. Fuente: elaboración propia.](figuras/M2_figM2-6_particion_por_clase.png)

**Figura M2-F06.** Imágenes por clase, partición y procedencia. Fuente: elaboración propia.


<span id="fig-m2-f07"></span>

![Coseno centrado máximo entre particiones frente al umbral de agrupación. Fuente: elaboración propia.](figuras/M2_figM2-7_verificacion_fuga.png)

**Figura M2-F07.** Coseno centrado máximo entre particiones frente al umbral de agrupación. Fuente: elaboración propia.


## Modelos

Los tres modelos usan **los mismos datos, la misma partición y el mismo preprocesamiento**:
- orientación EXIF aplicada;
- 224 × 224 píxeles **estirando** la imagen, sin recortar ni rellenar, para no perder manos ni teléfono en los bordes;
- JPEG de calidad 90;
- normalización de ImageNet.

Estirar deforma de manera distinta según la proporción de cada origen, pero el origen casi no informa la clase (ver «Análisis descriptivo»).

**Modelo de referencia.** EfficientNet-B0 preentrenada en ImageNet [@tan2019efficientnet] y **congelada**; de ella se extraen 1.280 características por imagen. Sobre ellas se ajusta una regresión logística multinomial [@pedregosa2011sklearn], con características estandarizadas usando la media y la desviación del entrenamiento. Se buscaron 11 valores de la regularización C, de 10⁻⁴ a 10, eligiendo por F1 macro en validación ([Figura M2-F08](#fig-m2-f08)): C = 0,03 y 6.405 parámetros. Como es determinista, su variabilidad se mide con 1.000 remuestras *bootstrap* del conjunto de prueba [@efron1993bootstrap].

**CNN desde cero.** Bloques [Conv 3×3 – BatchNorm [@ioffe2015batchnorm] – ReLU] × 2 + MaxPool 2×2, con filtros que se duplican en cada bloque; *Global Average Pooling*; Dropout [@srivastava2014dropout]; capa lineal de 5 salidas; inicialización de He [@he2015delving].

**Transfer learning.** La misma EfficientNet-B0 con una cabeza nueva (Dropout + lineal 1.280 → 5), entrenada en **dos etapas**: primero 2 épocas solo de la cabeza, y después se descongelan los últimos bloques con una tasa de aprendizaje menor. Los bloques congelados mantienen la normalización por lotes en modo evaluación. EfficientNet usa la activación SiLU [@elfwing2018silu].

**Entrenamiento común:**
- entropía cruzada;
- AdamW [@loshchilov2019adamw] o SGD con momento de Nesterov [@sutskever2013momentum];
- calentamiento de 1 época y decaimiento coseno [@loshchilov2017sgdr];
- precisión mixta bfloat16;
- aumento de datos solo en entrenamiento (recorte aleatorio, rotación, brillo y contraste, y volteo en la intensidad fuerte);
- parada temprana por F1 macro en validación, conservando los pesos de la mejor época.
Implementación en PyTorch [@paszke2019pytorch].

**Búsqueda de hiperparámetros.** Búsqueda aleatoria [@bergstra2012random] con un **presupuesto fijo de 16 configuraciones por familia** (semilla 42, máximo 12 épocas, paciencia 4). Se exploraron el optimizador y la tasa de aprendizaje, el *weight decay*, el dropout, el aumento de datos, el número de bloques y filtros (CNN) y los bloques descongelados y el factor de lr de la base (transfer) ([Figura M2-F09](#fig-m2-f09)). Configuraciones elegidas:
- **Transfer:** AdamW, lr 0,003, *weight decay* 10⁻⁴, dropout 0,2, 4 bloques descongelados (5 a 8), lr de la base × 0,3 y aumento leve. Tiene 3.705.293 parámetros entrenables de 4.013.953.
- **CNN:** SGD con Nesterov, lr 0,03, *weight decay* 0,01, dropout 0,4, 5 bloques con 16 filtros base y aumento leve. Tiene 1.181.045 parámetros.

La [Figura M2-F18](#fig-m2-f18) muestra las dos arquitecturas con sus dimensiones y parámetros.

La búsqueda dejó dos patrones:
- El **aumento fuerte perjudicó a ambas familias**: con la cámara fija de State Farm, recortes del 60 % y rotaciones de 15° no aportan una variación realista.
- **Transfer con 0 bloques descongelados** (solo la cabeza) rinde igual que la referencia (F1 entre 0,43 y 0,57). Lo que aporta el transfer learning es ajustar los bloques de la base.

<span id="fig-m2-f08"></span>

![Modelo de referencia: F1 macro en validación según la regularización C. Fuente: elaboración propia.](figuras/M2_figM2-8_busqueda_baseline.png)

**Figura M2-F08.** Modelo de referencia: F1 macro en validación según la regularización C. Fuente: elaboración propia.


<span id="fig-m2-f09"></span>

![Búsqueda aleatoria de hiperparámetros: F1 macro en validación de las 16 configuraciones de cada red. Fuente: elaboración propia.](figuras/M2_figM2-9_busqueda_hiperparametros.png)

**Figura M2-F09.** Búsqueda aleatoria de hiperparámetros: F1 macro en validación de las 16 configuraciones de cada red. Fuente: elaboración propia.


<span id="fig-m2-f18"></span>

![Arquitectura de las redes finales: capas, dimensiones y parámetros. Fuente: elaboración propia.](figuras/M2_figM2-18_arquitecturas.png)

**Figura M2-F18.** Arquitectura de las redes finales: capas, dimensiones y parámetros. Fuente: elaboración propia.


## Resultados

La [Tabla M2-T03](#tbl-m2-t03) resume la comparación. Cada red final se entrenó con **30 semillas** (0 a 29, máximo 30 épocas, paciencia 6). La semilla cambia la inicialización, el orden de los lotes, el dropout y el aumento de datos; la partición es la misma.

<span id="tbl-m2-t03"></span>

**Tabla M2-T03.** Comparación justa en el conjunto de prueba (1.133 imágenes; GPU RTX 5060). Fuente: elaboración propia (`modulo2/resultados/comparacion_modelos.csv`).

| Modelo | Variabilidad | F1 macro en prueba: media ± desv. (mín.–máx.) | F1 State Farm | F1 fotos de 2024 | Parámetros entrenables | Cómputo (búsqueda + semillas) |
|---|---|---|---|---|---|---|
| Referencia (logística sobre EfficientNet-B0 congelada) | bootstrap de prueba | 0,697 ± 0,013 (0,653–0,745) | 0,747 | 0,237 | 6.405 | < 1 min |
| CNN desde cero | 30 semillas | 0,656 ± 0,102 (0,419–0,813) | 0,703 | 0,138 | 1.181.045 | 33,6 + 65,8 min |
| **Transfer learning** | 30 semillas | **0,855 ± 0,021 (0,778–0,879)** | **0,913** | **0,387** | 3.705.293 | 31,8 + 70,5 min |


- **Transfer learning supera con claridad a la referencia:** +0,16 de F1 macro. Incluso su peor semilla (0,778) supera la mejor remuestra de la referencia (0,745), y es estable (desviación 0,021) ([Figura M2-F11](#fig-m2-f11)).
- **La CNN desde cero no supera en promedio a la referencia y es muy inestable.** Con SGD y lr 0,03, el F1 de validación oscila mucho de una época a otra ([Figura M2-F10](#fig-m2-f10)), y varias semillas se detienen en un máximo temprano (épocas 2 a 5) con F1 bajo.
- **Sesgo optimista de la búsqueda.** La configuración de la CNN se eligió con F1 de validación 0,766 en una sola semilla, pero la media de las 30 semillas es 0,690. Elegir el máximo entre 16 configuraciones con una semilla favorece a las afortunadas [@cawley2010overfitting]. Por eso la comparación se hace con las 30 semillas.
- **La variabilidad por conductor domina** ([Figura M2-F17](#fig-m2-f17)). En la referencia, la exactitud por conductor va de 0,57 (p075) a 0,90 (p051). Transfer reduce esa dependencia: 0,89 a 0,95 en los cuatro conductores. Las 30 semillas no capturan esta fuente de incertidumbre, porque la partición es fija.
- **«Otros» concentra los errores** ([Figura M2-F12](#fig-m2-f12)): recibe el 12 % de conducción segura, el 11 % de escribir y el 17 % de hablar.

 el bootstrap de la referencia y las treinta semillas neuronales describen fuentes de variabilidad diferentes sobre una prueba fija. Sus extremos no son réplicas equivalentes ni un análisis de significancia. Los extremos de ambas distribuciones no constituyen una prueba de significancia estadística.

<span id="fig-m2-f10"></span>

![Curvas de aprendizaje de las redes finales (semilla 0), con la mejor época y la parada temprana. Fuente: elaboración propia.](figuras/M2_figM2-10_curvas_aprendizaje.png)

**Figura M2-F10.** Curvas de aprendizaje de las redes finales (semilla 0), con la mejor época y la parada temprana. Fuente: elaboración propia.


<span id="fig-m2-f11"></span>

![F1 macro en prueba: 30 semillas por red y bootstrap de la referencia; desempeño por procedencia. Fuente: elaboración propia.](figuras/M2_figM2-11_comparacion_semillas.png)

**Figura M2-F11.** F1 macro en prueba: 30 semillas por red y bootstrap de la referencia; desempeño por procedencia. Fuente: elaboración propia.


<span id="fig-m2-f12"></span>

![Matriz de confusión en prueba del mejor modelo (transfer learning, semilla 0). Fuente: elaboración propia.](figuras/M2_figM2-12_matriz_confusion.png)

**Figura M2-F12.** Matriz de confusión en prueba del mejor modelo (transfer learning, semilla 0). Fuente: elaboración propia.


<span id="fig-m2-f17"></span>

![Exactitud en prueba por conductor o sesión, para cada modelo. Fuente: elaboración propia.](figuras/M2_figM2-17_exactitud_por_grupo.png)

**Figura M2-F17.** Exactitud en prueba por conductor o sesión, para cada modelo. Fuente: elaboración propia.


## Interpretabilidad: ¿el modelo mira al conductor o al fondo?

Se usó Grad-CAM [@selvaraju2017gradcam] sobre la última capa convolucional de EfficientNet-B0 (mapa de 7 × 7) con el modelo final (transfer, semilla 0). Como la cámara de State Farm es fija, el **mapa promedio por clase** sobre los aciertos  permite describir una zona del conductor distinta para cada conducta:
- conducción segura: manos sobre el volante;
- giro (*reaching behind*): el torso girado;
- escribir: las manos con el teléfono;
- hablar: la cabeza y la oreja;
- otros: un mapa difuso, coherente con una clase heterogénea.

No se observa que el modelo se apoye en el fondo ni en las ventanas, que sería una señal de aprendizaje por atajos [@geirhos2020shortcut]. Grad-CAM indica zonas asociadas a la decisión, no causas.

En los diez aciertos inspeccionados, los mapas caen sobre el teléfono en la mano, la mano junto a la oreja o el torso girado. Los diez errores se explican en [Tabla M2-T04](#tbl-m2-t04).

<span id="tbl-m2-t04"></span>

**Tabla M2-T04.** Explicación de los diez errores de prueba inspeccionados. Fuente: elaboración propia.

| # | Real → predicha (confianza) | Procedencia | Explicación |
|---|---|---|---|
| 1 | Escribir → otros (0,79) | 2024 | Teléfono bajo, cerca del regazo; el mapa cae sobre la cara, no sobre el teléfono. Encuadre distinto al de State Farm. |
| 2 | Otros → conducción segura (0,95) | 2024 | Manos en el volante y mirada al frente: la conducta riesgosa no es visible. Posible etiqueta ambigua. |
| 3 | Giro → conducción segura (0,87) | 2024 | Giro real de la cabeza, que no corresponde al *reaching behind* aprendido de State Farm. |
| 4 | Conducción segura → otros (0,93) | State Farm | Cabeza girada hacia el pasajero, la postura que define «hablar con el pasajero» (c9, dentro de «otros»). |
| 5 | Giro → otros (0,47) | 2024 | Cabeza girada hacia la ventana, asociada a «hablar con el pasajero»; baja confianza. |
| 6 | Escribir → otros (0,95) | State Farm | Teléfono en la mano extendida hacia la consola, postura parecida a manejar la radio (c5). |
| 7 | Hablar → otros (0,88) | 2024 | Teléfono visible en la oreja; la mano junto a la cabeza también aparece en «peinarse o maquillarse» (c8). A eso se suma el cambio de dominio. |
| 8 | Otros → conducción segura (1,00) | State Farm | Manos en el volante y hablando con el pasajero sin girar la cabeza: casi idéntica a una conducción segura. |
| 9 | Hablar → otros (0,99) | 2024 | Como el #7: el modelo no generaliza al nuevo encuadre. |
| 10 | Giro → conducción segura (0,90) | 2024 | Conductor mirando al frente con las manos en el volante (un giro real): la predicción es razonable; el problema es la etiqueta mezclada. |








## Preguntas de negocio

### Política de alertas

- **Agrupación:** *sin alerta* = conducción segura; *con alerta* = escribir, hablar, otros y **giro**. «Giro» alerta porque el 89 % de sus imágenes son *reaching behind*, una distracción.
- **Regla:** puntaje = 1 − P(conducción segura); se alerta si puntaje ≥ umbral.
- **Elección del umbral:** se elige en **validación**, minimizando el costo esperado (falsas alarmas + r × distracciones no detectadas), y se reporta en **prueba**.
- **Prevalencia:** la del conjunto de prueba (75 % de imágenes con distracción) es irreal para la operación, así que se agrega una **supuesta del 10 %** ([Tabla M2-T05](#tbl-m2-t05), [Figura M2-F16](#fig-m2-f16)).

<span id="tbl-m2-t05"></span>

**Tabla M2-T05.** Política de alertas del modelo final: umbral elegido en validación, resultados en prueba. Fuente: elaboración propia (`modulo2/resultados/alertas_umbral_prueba.csv`).

| Prevalencia | Costo r (no detectar / falsa alarma) | Umbral | Falsas alarmas por 1.000 | No detectadas por 1.000 |
|---|---|---|---|---|
| 75 % (prueba) | 1 | 0,82 | 23,8 | 70,6 |
| 75 % (prueba) | 5 | 0,12 | 56,5 | 22,1 |
| 75 % (prueba) | 10 y 20 | 0,08 | 60,0 | 18,5 |
| 10 % (supuesta) | 1, 5 y 10 | 0,98 | 22,0 | 18,3 |
| **10 % (supuesta)** | **20** | **0,82** | **85,0** | **9,4** |


**Recomendación:** suponiendo una distracción cada 10 imágenes y que no detectarla cueste unas 20 veces más que una falsa alarma, usar un **umbral de 0,82**, que es el valor por defecto de la aplicación. Deja unas 85 falsas alarmas y 9 distracciones no detectadas por cada 1.000 imágenes.

Hay que tener en cuenta dos cosas:
- El umbral elegido en validación no es el óptimo en prueba (en prueba, 0,50 daría un costo menor), porque los conductores de cada partición son distintos.
- 85 falsas alarmas por cada 1.000 imágenes producen fatiga de alertas. Se propone **alertar solo si la distracción persiste en varias imágenes consecutivas** (p. ej. 3 de 5). No se pudo evaluar, porque el conjunto no contiene secuencias.

<span id="fig-m2-f16"></span>

![Falsas alarmas y distracciones no detectadas por cada 1.000 imágenes según el umbral. Fuente: elaboración propia.](figuras/M2_figM2-16_alertas_umbral.png)

**Figura M2-F16.** Falsas alarmas y distracciones no detectadas por cada 1.000 imágenes según el umbral. Fuente: elaboración propia.


### Generalización a una flota colombiana

La evidencia apunta a que el desempeño **caería mucho**. El mejor modelo obtiene F1 0,913 en conductores nuevos de State Farm, pero 0,387 (media de 30 semillas) en una sesión de fotos de celular de 2024; el modelo final concreto (semilla 0) obtiene 0,20. Hipótesis para una flota colombiana:
1. **Cámara y encuadre distintos:** cámara en el tablero de un bus intermunicipal, gran angular, con más ruido y visión nocturna infrarroja. Es el cambio que más daño hizo en las fotos de 2024.
2. **Volante:** en Colombia, como en State Farm, va a la izquierda. Este factor favorece al modelo frente a las fotos de Bangladesh, pero no compensa el cambio de cámara.
3. **Población y vestimenta:** solo 26 conductores en el 91 % de los datos, todos en EE. UU. Riesgo de sesgo por apariencia.
4. **Conductas reales frente a montadas:** las imágenes de State Farm son escenas montadas para la competencia; en la conducción real, las posturas de distracción serán más breves y sutiles.

**Cómo validarlo antes de implementar:**
1. Grabar con la cámara definitiva, en buses de la flota, una muestra etiquetada (p. ej. 20 conductores y varias horas por turno, con consentimiento).
2. Evaluar **por conductor**, por hora del día y por tipo de vehículo.
3. Ajustar el modelo con esos datos, separando conductores en la evaluación.
4. Recalibrar el umbral con la prevalencia observada.
5. Hacer un piloto en modo silencioso (registrar sin alertar), comparando con revisión humana.
6. Monitorear la deriva de los puntajes después de implementarlo.

### Medidas preventivas

- **Política de teléfono:** escribir y hablar suman el 42 % de las imágenes. Soportes manos libres obligatorios, bloqueo de notificaciones con el vehículo en marcha y protocolo de llamadas solo con el vehículo detenido.
- **Orden en la cabina:** «giro» es estirarse hacia atrás para alcanzar objetos. Disponer de espacios para objetos personales al alcance, sin girarse.
- **Interacción con pasajeros y dispositivos (radio):** «otros» es la clase más confundida. Capacitar sobre distracciones menos evidentes y configurar la radio y la ruta antes de arrancar.
- **Revisión humana antes de cualquier consecuencia disciplinaria**, por los errores observados: conducción segura con la cabeza girada marcada como distracción, y el bajo desempeño fuera del dominio de entrenamiento. Usar los resúmenes para capacitación y pausas activas, no para sanciones automáticas.

## Matemática específica M2

Las activaciones, backpropagation, optimizadores y regularización comunes se definen en [Fundamentación común](#matematica-comun); aquí se mantiene la formulación propia de imágenes, clasificación y Grad-CAM.

**Convolución 2D.** Para una entrada X con C canales y un filtro W de tamaño k × k (como en PyTorch, en realidad una correlación cruzada):

$$Y_{o,i,j} = b_o + \sum_{c=1}^{C}\sum_{u=0}^{k-1}\sum_{v=0}^{k-1} W_{o,c,u,v}\, X_{c,\, s i + u - p,\; s j + v - p},$$

con paso s y relleno p. El tamaño de salida es $\lfloor (H + 2p - k)/s \rfloor + 1$. En la CNN, k = 3, s = 1 y p = 1 conservan el tamaño; el *max pooling* 2 × 2 con paso 2, $Y_{c,i,j} = \max_{u,v\in\{0,1\}} X_{c,2i+u,2j+v}$, lo reduce a la mitad.

**Normalización por lotes** [@ioffe2015batchnorm]. Para el canal c en un lote $\mathcal{B}$:

$$\hat{x} = \frac{x - \mu_{\mathcal{B},c}}{\sqrt{\sigma^2_{\mathcal{B},c} + \epsilon}}, \qquad y = \gamma_c\, \hat{x} + \beta_c .$$

En entrenamiento se usan la media y la varianza del lote, y se actualizan promedios móviles $\mu \leftarrow (1-m)\mu + m\,\mu_{\mathcal{B}}$. En inferencia se usan esos promedios. En los bloques congelados del ajuste fino se conservan los de ImageNet.

**Softmax y entropía cruzada a partir de la verosimilitud multinomial.** La red produce logits $z \in \mathbb{R}^K$ (K = 5), y se modela $P(y = k \mid x) = p_k = e^{z_k} / \sum_j e^{z_j}$. Con $y_i$ codificado *one-hot*, cada observación es una realización de una distribución categórica. La verosimilitud de n imágenes independientes es $\prod_i \prod_k p_{ik}^{y_{ik}}$, y la log-verosimilitud negativa media es la **entropía cruzada**:

$$\mathcal{L} = -\frac{1}{n}\sum_{i=1}^{n}\sum_{k=1}^{K} y_{ik} \log p_{ik}.$$

Su gradiente respecto de los logits es $\partial \mathcal{L}_i / \partial z_{ik} = p_{ik} - y_{ik}$, el punto de partida de la retropropagación.

**Ajuste fino.** Con los parámetros de la base $\theta_B$ (inicializados en ImageNet) y los de la cabeza $\theta_H$ (nuevos):
- **Etapa 1:** $\min_{\theta_H} \mathcal{L}(\theta_B^{\text{ImageNet}}, \theta_H)$.
- **Etapa 2:** $\min_{\theta_H,\, \theta_{B}^{(5:8)}} \mathcal{L}$, con tasa de aprendizaje $\eta$ para la cabeza y $0{,}3\,\eta$ para los bloques 5 a 8, y los bloques 0 a 4 fijos.

La tasa menor y la congelación limitan cuánto se alejan los pesos de una solución que ya extrae buenas características visuales.

**Aumento de datos.** Cada imagen de entrenamiento se reemplaza en cada época por $T(x)$, con $T = T_{\text{color}} \circ T_{\text{rot}} \circ T_{\text{recorte}} \circ T_{\text{volteo}}$ elegida al azar:
- recorte de un área $a \sim U(a_{\min}, 1)$ con relación de aspecto en [0,9, 1,1], reescalado a 224 × 224;
- rotación de un ángulo $\theta \sim U(-\theta_{\max}, \theta_{\max})$;
- brillo, contraste y saturación multiplicados por factores en $[1-b, 1+b]$;
- volteo horizontal con probabilidad q.
En la configuración elegida (aumento leve): $a_{\min} = 0{,}9$, $\theta_{\max} = 5°$, b = 0,1 y q = 0. Se minimiza así $\mathbb{E}_T[\mathcal{L}(f(T(x)), y)]$, que promueve la invariancia a esas transformaciones.

**Métricas.** Para la clase k, con VP, FP y FN los verdaderos positivos, falsos positivos y falsos negativos:
- precisión $P_k = VP_k/(VP_k+FP_k)$;
- sensibilidad $R_k = VP_k/(VP_k+FN_k)$;
- $F1_k = 2P_kR_k/(P_k+R_k)$;
- **F1 macro** $= \frac{1}{K}\sum_k F1_k$, que pesa igual a todas las clases;
- exactitud: fracción de aciertos.
En la política de alertas: tasa de falsa alarma TFA = FP/(FP+VN) y tasa de no detección TND = FN/(FN+VP). Por cada 1.000 imágenes con prevalencia π: falsas alarmas = 1.000(1 − π)·TFA y no detectadas = 1.000π·TND.

**Grad-CAM** [@selvaraju2017gradcam]. Con $A^k$ los mapas de activación de la última capa convolucional (aquí 1.280 mapas de 7 × 7) y $y^c$ el logit de la clase c:

$$\alpha_k^c = \frac{1}{Z}\sum_{i}\sum_{j} \frac{\partial y^c}{\partial A^k_{ij}}, \qquad L^c_{\text{Grad-CAM}} = \mathrm{ReLU}\Big(\sum_k \alpha_k^c A^k\Big).$$

El mapa se interpola bilinealmente al tamaño de la imagen y se normaliza a [0, 1]. La ReLU conserva solo las zonas que aumentan el logit de la clase.

## Discusión: ¿qué aportó la red neuronal?

- **Métricas:** el transfer learning mejora el F1 macro en +0,16 sobre la referencia, en todos los conductores de prueba. La CNN desde cero no aporta frente a la referencia.
- **Variabilidad:** transfer es estable entre semillas (desviación 0,021). La CNN, no (0,102).
- **Cómputo:** la mejora cuesta unos 100 minutos de GPU entre búsqueda y semillas, frente a menos de 1 minuto de la referencia, y unas 580 veces más parámetros entrenables. En inferencia, el costo es similar: los dos modelos pasan la imagen por la misma EfficientNet-B0.
- **Interpretabilidad:** la referencia es lineal sobre características opacas. Grad-CAM permite inspeccionar las regiones asociadas a la clasificación; esta visualización no demuestra que el modelo use exclusivamente al conductor.
- **Negocio:** con el mejor modelo, el modelo muestra capacidad de clasificación dentro del dominio estudiado (F1 0,91 en conductores nuevos de State Farm). Pero **ninguno de los modelos está listo para la flota**: fuera del dominio, el desempeño cae cerca del azar. El valor real depende de reentrenar con datos propios.

**Aprendizajes del proceso:**
1. La documentación de un conjunto no garantiza su contenido: el 91 % venía de otro conjunto, con otra licencia y otro significado para una clase.
2. La partición es la decisión más importante. La primera versión por similitud habría dejado a la misma persona en dos particiones; hizo falta agrupar por conductor y por sesión.
3. Los umbrales de similitud se calibran con la distribución nula y con revisión visual. El coseno sin centrar y el pHash «estándar» no servían.
4. Comparar con una sola semilla engaña: la CNN parecía casi tan buena como transfer en la búsqueda.
5. La variabilidad entre conductores es mayor que la variabilidad entre semillas.
6. Más aumento de datos no siempre ayuda: depende de qué variación es realista.
7. Una política de alertas depende más de la prevalencia y de los costos supuestos que del modelo.

La ética del módulo de conducción se reúne una sola vez en [Ética integrada](#etica-integrada).

## Limitaciones

- No hay identificador de conductor para el 9 % de las imágenes; para ellas, la agrupación por sesión es una aproximación.
- La prueba de las fotos de 2024 es una sola sesión (136 fotos), con poca precisión estadística.
- Con 4 conductores de State Farm en prueba, las métricas dependen de qué conductores tocaron, y esta incertidumbre no está en las barras de error.
- El umbral de alerta depende de una prevalencia y unos costos supuestos.
- El modelo final de la aplicación (semilla 0) se eligió de antemano. En las fotos de 2024 está por debajo de la media de las semillas (F1 0,20 frente a 0,39).

Las ilustraciones del informe presentan distribuciones, métricas y síntesis de la inspección visual. Las fotografías individuales de conductores se excluyen de esta versión para limitar la exposición de imágenes identificables y respetar las condiciones documentadas de las fuentes.
