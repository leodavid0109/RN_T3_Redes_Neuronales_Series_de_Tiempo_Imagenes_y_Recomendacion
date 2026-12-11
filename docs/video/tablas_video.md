# Tabla M2-1. Correspondencia entre las clases del conjunto y las de State Farm

| Clase publicada | Clase original de State Farm | Imágenes |
|---|---|---|
| Conducción segura | c0 *safe driving* | 1.531 |
| Escribir en el teléfono | c1 + c3 *texting* (derecha e izquierda) | 1.505 |
| Hablar por teléfono | c2 + c4 *talking on the phone* (derecha e izquierda) | 1.434 |
| Giro | **c7 *reaching behind*** | 1.187 |
| Otros | c5 radio, c6 beber, c8 peinarse o maquillarse, c9 hablar con el pasajero | 972 |

# Tabla MC-1. Elementos matemáticos usados por cada módulo

| Elemento | M1 (pronóstico de demanda) | M2 (conducción distractiva) | M3 (recomendación) |
|---|---|---|---|
| Activaciones | ReLU (capas densas ocultas del MLP y de la GRU); sigmoide y tanh (internas de la GRU); lineal (salida) | ReLU (CNN), SiLU (EfficientNet-B0), softmax (salida) | ReLU (capas ocultas); sigmoide (salida, aplicada al logit) |
| Optimizador | Adam (η = 10⁻³, valores por defecto de Keras), lote de 256 | AdamW (transfer), SGD con momento de Nesterov (CNN) | AdamW |
| Regularización | L2 con λ = 10⁻⁴ (pesos y, en la GRU, pesos recurrentes); dropout 0,1; parada temprana | *Weight decay*, dropout, parada temprana, normalización por lotes, aumento de datos | *Weight decay*, dropout, parada temprana |
