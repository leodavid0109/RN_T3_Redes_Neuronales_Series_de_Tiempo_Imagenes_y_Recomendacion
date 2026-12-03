# Anexo A. Guía de lectura del módulo de recomendación {#guia-m3}

**Perfil.** Identificador del conjunto de datos. Su existencia no confirma una persona física distinta.

**Grupo de destino.** Combinación exacta de nombre, estado, tipo y época recomendada. El catálogo contiene cinco combinaciones; cada una aparece bajo múltiples claves originales.

**Contexto permitido.** Grupos del historial de entrenamiento que el modelo puede consultar para un perfil. Se excluyen de sus candidatos de recomendación.

**Objetivo reservado.** Antecedente separado para validación o prueba. Se utiliza para medir recuperación y no para construir la lista.

**Warm y cold.** Condiciones con y sin contexto de entrenamiento, respectivamente. Cada condición se evalúa con sus propios candidatos y objetivos.

**Validación y prueba.** La validación permite elegir configuración y detener el ajuste. La prueba estima el resultado una vez fijadas esas decisiones.

**K.** Longitud solicitada de una lista. En el protocolo académico se comparan $K=1$ y $K=2$ sobre candidatos suficientes. La función de preferencias de la aplicación puede devolver una lista más corta cuando hay pocas coincidencias.

**Score.** Puntaje utilizado para ordenar candidatos. Su significado depende del modelo: frecuencia en popularidad, suma de similitudes en kNN o logit en la red.

**Respaldo.** Regla alternativa de popularidad utilizada cuando el modelo solicitado no dispone de contexto o señal suficiente. La aplicación informa su uso.

**Semilla.** Control de aleatoriedad de una inicialización. Treinta semillas sobre los mismos perfiles permiten examinar estabilidad del entrenamiento; no generan treinta poblaciones independientes.

**Ablación.** Comparación en la que se retira un componente, como el contenido de tipo, para examinar su contribución dentro de la configuración estudiada.

**Cobertura y HHI.** Medidas de variedad y concentración de la exposición de los destinos. Complementan precisión, exhaustividad y NDCG sin sustituirlas.

# Anexo B. Repositorio y reporte del proyecto {#recursos-proyecto}

El repositorio y la versión web del reporte del proyecto se encuentran disponibles en los siguientes enlaces:

- [Repositorio del proyecto en GitHub](https://github.com/leodavid0109/RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion)
- [Reporte del proyecto en línea](https://leodavid0109.github.io/RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion/)

# Anexo C. Material audiovisual {#material-audiovisual}

Como material complementario del informe, se incluyen los siguientes videos:

- [Video promocional](https://drive.google.com/file/d/1egGBRxM6E1IR3TlO-mfg7bl_0irg1iUE/view?usp=sharing)
- [Video A](https://drive.google.com/file/d/1FTaNxpyUdQ8ldPV7KNATuXmDS4pJahsl/view?usp=sharing)
- [Video B](https://drive.google.com/file/d/1nRQ0XRRmLmy6uKi1A8Vb1odL9F6_9Zm1/view?usp=sharing)
- [Video C](https://drive.google.com/file/d/1L7Bs9y8uyRFD_1Cz5xWmTz0rmPZHx5Mm/view?usp=sharing)
