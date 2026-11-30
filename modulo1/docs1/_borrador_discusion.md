## 8.5 Discusión: ¿qué aportó la red neuronal?

| Criterio | Ridge con tope | MLP (ensamble) | GRU (ensamble) |
|---|---|---|---|
| MASE en validación | **0,907** | 0,920 | 0,966 |
| RMSE en validación | 484,8 | 451,6 | **447,6** |
| MASE en la prueba | **1,321** | 1,975 | 1,387 |
| Desviación del MASE entre semillas (validación / prueba) | 0 / 0 | 0,020 / 0,23 | 0,024 / 0,16 |
| Parámetros entrenables | 23 por ruta y horizonte | 94.494 | 57.566 |
| Cómputo (11 orígenes, 5 semillas) | ~15 s | ~62 min | ~74 min |
| Interpretabilidad | Coeficientes de calendario legibles | Baja | Baja |

**Aprendizajes:**

1. **Un modelo lineal con buen calendario es difícil de superar** con unos 2,5 años de historia diaria. Las redes no aprenden mejor los efectos de diciembre porque solo han visto dos diciembres.
2. **Una ventaja en validación no se trasladó a la prueba.** El MLP tenía el mejor RMSE de validación y en la prueba fue el peor modelo aprendido. La validación de enero a noviembre no representa diciembre.
3. **La GRU generaliza algo mejor que el MLP en la prueba** (1,387 frente a 1,975). La secuencia con el calendario de cada día pasado parece estabilizar el nivel. Aun así, sobrestima la Navidad.
4. **El sesgo importa más que el MASE para operar:** subestimar deja pasajeros, y sobrestimar cuesta vehículos. Un colchón fijo sobre el Ridge, medido en validación, cumple casi el mismo papel que la red.
5. **La variabilidad entre semillas en la prueba es grande.** Hay que promediar varias semillas y reportar su dispersión.
6. **Reproducibilidad en CPU:** aun con `enable_op_determinism`, la búsqueda de la GRU dio MASE de 0,9993 en la primera corrida (interrumpida) y de 0,9918 en la segunda. La elección fue la misma. Las cifras de las redes pueden variar en el tercer decimal entre corridas.
