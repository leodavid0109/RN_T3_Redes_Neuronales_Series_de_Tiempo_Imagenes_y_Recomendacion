# Plan neuronal previo a entrenar

Decisión experimental de C autorizada por el usuario. No cambia el protocolo ni las referencias. Solo train y warm-dev; no se evalúa ninguna cohorte de prueba ni cold. Este plan y su configuración se guardan antes de la búsqueda.

## Arquitectura y contenido

Embeddings de los 514 usuarios de train y los cinco grupos, dimensión común d=2 o 4. No se reserva una fila de usuario aleatoria para nuevos perfiles: un ID sin embedding recibe popularidad de train, con motivo explícito. Grupos fuera del catálogo se rechazan. Type del catálogo conocido se codifica one-hot con categorías ordenadas; un Type desconocido se representa con vector cero, sin pesos especiales aleatorios. No se usan atributos originales de usuario, nombres, correos, valoraciones, ReviewText o Popularity.

Concatenación de embeddings y contenido → Linear(2d+5,h) → ReLU → Dropout → Linear(h,1), un logit. Sin batch normalization. Inicialización normal de embeddings, desviación 0,05; pesos densos estándar de PyTorch. d pequeño y h=4/8 por la escasez de información; aun así hay riesgo de sobreajuste. Parámetros: 519d+(2d+7)h+1, entre 1.083 y 2.197 con este catálogo. Type casi identifica los cinco grupos, por lo que su aporte no demuestra generalización a ítems nuevos.

## Señal y pérdida

Enumerar 514×5=2.570 pares, construidos **solo** de usuarios y positivos train. Etiquetas: 552 presencias y 2.018 no observados provisionales. No consultar dev/test para excluir un par de estos últimos: puede coincidir con un positivo reservado. No entra ninguna interacción reservada como positivo ni como información adicional; no se afirma que su par esté fuera del producto cartesiano.

Peso de presencia 1 y de no observado α=P/N=552/2018, calculado únicamente con train. BCEWithLogitsLoss sin reducción; sumar pérdidas multiplicadas por su peso y dividir por suma de pesos, P+αN=1.104. Es una pseudo-verosimilitud Bernoulli ponderada para etiquetas operativas, no un modelo calibrado de satisfacción/compra. No observados no son negativos verdaderos. No hay muestreo, minibatches aleatorios ni actualización de una distribución de negativos.

Pérdida dev solo como diagnóstico: todos los candidatos warm-dev, un retenido como 1 y resto como no observado 0, pesos train anteriores; denominador suma de esos pesos. No equivale a pérdida de ranking, ni se utiliza para escoger checkpoints o configuraciones.

## Presupuesto y reglas

[Ocho configuraciones explícitas](../configs/neuronal.json), no factorial completo. Semilla de búsqueda 2026, independiente de la semilla 42 del protocolo; no elegirla por rendimiento. AdamW, una actualización full-batch por época, máximo 100, paciencia 12. CPU, un hilo y algoritmos deterministas. Registrar versión efectiva.

Después de cada actualización, medir train en eval, dev y métricas con el evaluador común. Mejora estricta de NDCG@1 con min_delta=0; empate conserva checkpoint anterior (primera época que lo alcanzó). Tras 12 épocas consecutivas sin mejora, parar. Seleccionar configuración por mayor NDCG@1 del checkpoint; empates por menor número de parámetros y después orden n01…n08. No usar NDCG@2, pérdidas, prueba o respaldo para romper empates.

Ablación: una corrida de la elegida con semilla 2026, mismo tamaño de red/inicialización/presupuesto/early stopping; sustituir contenido por ceros. Conserva dimensiones para controlar la secuencia de inicialización. Conexiones de contenido quedan sin señal de datos, aunque AdamW pueda regularizarlas. No se incorpora a la selección ni se convierte en segundo modelo final. Registrar costo aparte y aceptar ausencia de mejora.

## Finales

Congelar selección, reglas, entradas y código antes de correr **semillas 0–29**. Semilla **0** elegida de antemano como artefacto representativo, no la mejor. Cada semilla aplica la misma regla de parada/checkpoint sobre warm-dev, sin reincorporar dev. Guardar pesos CPU cargables, curvas, scores/rankings, métricas/denominadores, tiempos e identidades. Resumen con desviación estándar **muestral, ddof=1**, mínimo y máximo; no confundir esas métricas de validación seleccionada con generalización independiente.

Fallos se registran; una reanudación solo admite identidad exacta de configuración, protocolo, entradas y procedimiento. No mezclar corridas ni inventar filas. No se ejecutan prueba, aplicación o publicación. Las figuras se regenerarán leyendo resultados guardados, sin entrenar.
