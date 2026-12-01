# Ejemplo manual de pérdida: solo comprobación técnica

Dos usuarios sintéticos, tres grupos A/B/C. Train contiene (u1,A) y (u2,B). Se enumeran seis pares: P=2 presencias, N=4 no observados, α=P/N=0,5. Ningún dato o score de esta tabla representa desempeño del dataset.

| Par | Etiqueta operativa | Logit elegido para el ejemplo | Sigmoide | Peso |
|---|---:|---|---:|---:|
| u1,A | 1 | ln(3) | 0,75 | 1 |
| u1,B | 0, desconocido | 0 | 0,5 | 0,5 |
| u1,C | 0, desconocido | 0 | 0,5 | 0,5 |
| u2,A | 0, desconocido | 0 | 0,5 | 0,5 |
| u2,B | 1 | ln(2) | 2/3 | 1 |
| u2,C | 0, desconocido | 0 | 0,5 | 0,5 |

Denominador: 1+0,5+0,5+0,5+1+0,5=4.

Pérdida: `[-ln(0,75)-ln(2/3)+2 ln(2)]/4 = 0,5198603854...`.

La prueba `test_mapa_y_etiquetas_pesos_loss_manuales` compara ese cálculo independiente con BCEWithLogitsLoss y verifica correspondencias/etiquetas. Otra prueba demuestra que la reserva warm-dev, ausente de positivos train, puede ser un no observado provisional: no se consulta la reserva para quitarlo del producto cartesiano. Sigmoides no son probabilidades de compra.
