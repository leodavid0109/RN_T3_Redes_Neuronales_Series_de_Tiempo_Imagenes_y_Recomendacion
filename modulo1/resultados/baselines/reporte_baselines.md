# Baselines — reporte generado automáticamente (Etapa 4)

Datos hasta 2023-12-01; prueba no cargada.

## Validaciones

| validacion | resultado |
|---|---|
| datos cortados en el origen de la prueba | OK |
| último día pronosticado en validación <= 2023-12-01 | OK |
| faltantes reales nunca se evalúan | OK |
| misma muestra para todos los modelos | OK |
| predicciones no negativas | OK |
| 16 rutas evaluadas | OK |

## Cobertura de la evaluación

| variante | modelo | pronosticos | con_real | sin_prediccion | evaluables |
|---|---|---|---|---|---|
| principal | A_naive_estacional | 5280 | 5256 | 0 | 5256 |
| principal | B_promedio_4_semanas | 5280 | 5256 | 0 | 5256 |
| principal | C_regresion_desde_2021-01 | 5280 | 5256 | 0 | 5256 |
| principal | C_regresion_desde_2021-07 | 5280 | 5256 | 0 | 5256 |
| sin_dup | A_naive_estacional | 5280 | 5256 | 0 | 5256 |
| sin_dup | B_promedio_4_semanas | 5280 | 5256 | 0 | 5256 |
| sin_dup | C_regresion_desde_2021-01 | 5280 | 5256 | 0 | 5256 |
| sin_dup | C_regresion_desde_2021-07 | 5280 | 5256 | 0 | 5256 |

## Métricas globales

| variante | modelo | n | MAE | RMSE | MASE | sesgo_medio |
|---|---|---|---|---|---|---|
| principal | A_naive_estacional | 5256 | 378.7 | 642.5 | 1.345 | -50.53 |
| principal | B_promedio_4_semanas | 5256 | 351.7 | 565 | 1.206 | 17.28 |
| principal | C_regresion_desde_2021-01 | 5256 | 281.5 | 482.9 | 0.957 | -96.2 |
| principal | C_regresion_desde_2021-07 | 5256 | 271.2 | 484.8 | 0.907 | -55.69 |
| sin_dup | A_naive_estacional | 5256 | 308.5 | 523.5 | 1.345 | -23.25 |
| sin_dup | B_promedio_4_semanas | 5256 | 287.1 | 452.4 | 1.204 | 22.2 |
| sin_dup | C_regresion_desde_2021-01 | 5256 | 222.7 | 375.4 | 0.949 | -58.53 |
| sin_dup | C_regresion_desde_2021-07 | 5256 | 214.9 | 369.6 | 0.907 | -31.57 |

## MASE por grupo de horizonte

| variante | modelo | 1-7 | 8-14 | 15-30 |
|---|---|---|---|---|
| principal | A_naive_estacional | 1.304 | 1.381 | 1.348 |
| principal | B_promedio_4_semanas | 1.226 | 1.194 | 1.202 |
| principal | C_regresion_desde_2021-01 | 1.038 | 0.967 | 0.918 |
| principal | C_regresion_desde_2021-07 | 0.996 | 0.951 | 0.85 |
| sin_dup | A_naive_estacional | 1.284 | 1.369 | 1.362 |
| sin_dup | B_promedio_4_semanas | 1.216 | 1.195 | 1.203 |
| sin_dup | C_regresion_desde_2021-01 | 1.017 | 0.96 | 0.915 |
| sin_dup | C_regresion_desde_2021-07 | 0.982 | 0.941 | 0.859 |

## Métricas por grupo de horizonte (completas)

| variante | modelo | grupo_h | n | MAE | RMSE | MASE | sesgo_medio |
|---|---|---|---|---|---|---|---|
| principal | A_naive_estacional | 1-7 | 1222 | 369.6 | 666.3 | 1.304 | -113.4 |
| principal | A_naive_estacional | 8-14 | 1225 | 393.7 | 652.1 | 1.381 | -83.2 |
| principal | A_naive_estacional | 15-30 | 2809 | 376.2 | 627.5 | 1.348 | -8.953 |
| principal | B_promedio_4_semanas | 1-7 | 1222 | 355.1 | 595.7 | 1.226 | -50.35 |
| principal | B_promedio_4_semanas | 8-14 | 1225 | 353.7 | 559.1 | 1.194 | -20.38 |
| principal | B_promedio_4_semanas | 15-30 | 2809 | 349.4 | 553.7 | 1.202 | 63.13 |
| principal | C_regresion_desde_2021-01 | 1-7 | 1222 | 299.1 | 547.2 | 1.038 | -108.4 |
| principal | C_regresion_desde_2021-01 | 8-14 | 1225 | 286.8 | 482 | 0.967 | -96.78 |
| principal | C_regresion_desde_2021-01 | 15-30 | 2809 | 271.5 | 452.5 | 0.918 | -90.64 |
| principal | C_regresion_desde_2021-07 | 1-7 | 1222 | 296.5 | 574.5 | 0.996 | -77.86 |
| principal | C_regresion_desde_2021-07 | 8-14 | 1225 | 283.7 | 477.2 | 0.951 | -60.9 |
| principal | C_regresion_desde_2021-07 | 15-30 | 2809 | 254.8 | 443.7 | 0.85 | -43.77 |
| sin_dup | A_naive_estacional | 1-7 | 1222 | 297.4 | 539.2 | 1.284 | -72.72 |
| sin_dup | A_naive_estacional | 8-14 | 1225 | 317.2 | 526.7 | 1.369 | -43.2 |
| sin_dup | A_naive_estacional | 15-30 | 2809 | 309.4 | 515.1 | 1.362 | 6.978 |
| sin_dup | B_promedio_4_semanas | 1-7 | 1222 | 289 | 482.3 | 1.216 | -31.28 |
| sin_dup | B_promedio_4_semanas | 8-14 | 1225 | 287.6 | 446.1 | 1.195 | -1.89 |
| sin_dup | B_promedio_4_semanas | 15-30 | 2809 | 286 | 441.5 | 1.203 | 55.97 |
| sin_dup | C_regresion_desde_2021-01 | 1-7 | 1222 | 238.6 | 433.4 | 1.017 | -68.66 |
| sin_dup | C_regresion_desde_2021-01 | 8-14 | 1225 | 226.5 | 373.2 | 0.96 | -56.34 |
| sin_dup | C_regresion_desde_2021-01 | 15-30 | 2809 | 214.2 | 348.1 | 0.915 | -55.07 |
| sin_dup | C_regresion_desde_2021-07 | 1-7 | 1222 | 235.1 | 433.4 | 0.982 | -49.7 |
| sin_dup | C_regresion_desde_2021-07 | 8-14 | 1225 | 223.8 | 367.8 | 0.941 | -33.03 |
| sin_dup | C_regresion_desde_2021-07 | 15-30 | 2809 | 202.3 | 339 | 0.859 | -23.04 |

## Sin días de choque (sensibilidad)

| variante | modelo | n | MAE | RMSE | MASE | sesgo_medio |
|---|---|---|---|---|---|---|
| principal | A_naive_estacional | 5050 | 369.7 | 628.4 | 1.352 | -42.81 |
| principal | B_promedio_4_semanas | 5050 | 339.6 | 545.5 | 1.201 | 14.2 |
| principal | C_regresion_desde_2021-01 | 5050 | 269.9 | 464.8 | 0.952 | -95.87 |
| principal | C_regresion_desde_2021-07 | 5050 | 258.4 | 463.7 | 0.899 | -56.05 |
| sin_dup | A_naive_estacional | 5050 | 306.1 | 522.1 | 1.357 | -20.6 |
| sin_dup | B_promedio_4_semanas | 5050 | 282.4 | 447.7 | 1.204 | 17.25 |
| sin_dup | C_regresion_desde_2021-01 | 5050 | 219 | 372.1 | 0.95 | -60.98 |
| sin_dup | C_regresion_desde_2021-07 | 5050 | 210.6 | 365.3 | 0.905 | -34.85 |

## Regresión sin el tope (mismas fechas)

| variante | modelo | n | MAE | RMSE | MASE | sesgo_medio | predicciones_con_tope_activo |
|---|---|---|---|---|---|---|---|
| principal | C_regresion_desde_2021-01 | 5256 | 283.6 | 492.6 | 0.964 | -94.11 | 9 |
| principal | C_regresion_desde_2021-07 | 5256 | 279.8 | 617.5 | 0.924 | -47.11 | 12 |
| sin_dup | C_regresion_desde_2021-01 | 5256 | 224.1 | 380 | 0.956 | -57.17 | 12 |
| sin_dup | C_regresion_desde_2021-07 | 5256 | 218.8 | 400.3 | 0.918 | -27.73 | 14 |

## Por ruta (principal)

| variante | modelo | ruta | n | MAE | RMSE | MASE | sesgo_medio | ruta_nombre |
|---|---|---|---|---|---|---|---|---|
| principal | A_naive_estacional | 08001-13001 | 330 | 267.6 | 333.1 | 1.112 | -34.28 | Barranquilla → Cartagena |
| principal | A_naive_estacional | 11001-25307 | 330 | 482 | 1008 | 1.385 | 23.08 | Bogotá → Girardot |
| principal | A_naive_estacional | 11001-41001 | 330 | 343.8 | 625.6 | 1.77 | 88.36 | Bogotá → Neiva |
| principal | A_naive_estacional | 11001-50001 | 330 | 367.7 | 579.9 | 1.562 | -35.69 | Bogotá → Villavicencio |
| principal | A_naive_estacional | 11001-68001 | 330 | 273 | 416.4 | 1.495 | 43.8 | Bogotá → Bucaramanga |
| principal | A_naive_estacional | 11001-73001 | 330 | 347.9 | 688.1 | 1.472 | 80.8 | Bogotá → Ibagué |
| principal | A_naive_estacional | 13001-08001 | 330 | 420 | 585.7 | 1.296 | -86.76 | Cartagena → Barranquilla |
| principal | A_naive_estacional | 15238-15759 | 330 | 420.2 | 582.6 | 1.38 | 9.533 | Duitama → Sogamoso |
| principal | A_naive_estacional | 15759-15238 | 330 | 172.8 | 261.7 | 1.134 | 4.652 | Sogamoso → Duitama |
| principal | A_naive_estacional | 25307-11001 | 330 | 425.1 | 705.7 | 1.151 | -175.2 | Girardot → Bogotá |
| principal | A_naive_estacional | 41001-11001 | 330 | 335.3 | 597.5 | 1.166 | -207.4 | Neiva → Bogotá |
| principal | A_naive_estacional | 50001-11001 | 330 | 995.7 | 1268 | 1.506 | -208.7 | Villavicencio → Bogotá |
| principal | A_naive_estacional | 63001-66001 | 330 | 183.9 | 251.1 | 1.284 | -39.72 | Armenia → Pereira |
| principal | A_naive_estacional | 66001-63001 | 330 | 307.7 | 446.7 | 1.33 | -75.67 | Pereira → Armenia |
| principal | A_naive_estacional | 68001-11001 | 306 | 240.5 | 326.1 | 1.281 | -25.52 | Bucaramanga → Bogotá |
| principal | A_naive_estacional | 73001-11001 | 330 | 466.2 | 705.4 | 1.196 | -168 | Ibagué → Bogotá |
| principal | B_promedio_4_semanas | 08001-13001 | 330 | 244.2 | 315.2 | 1.014 | -3.438 | Barranquilla → Cartagena |
| principal | B_promedio_4_semanas | 11001-25307 | 330 | 417.9 | 708.5 | 1.19 | 28.21 | Bogotá → Girardot |
| principal | B_promedio_4_semanas | 11001-41001 | 330 | 241 | 387.5 | 1.234 | 40.01 | Bogotá → Neiva |
| principal | B_promedio_4_semanas | 11001-50001 | 330 | 327.3 | 447.7 | 1.38 | 46.81 | Bogotá → Villavicencio |
| principal | B_promedio_4_semanas | 11001-68001 | 330 | 224 | 310.8 | 1.222 | 57.24 | Bogotá → Bucaramanga |
| principal | B_promedio_4_semanas | 11001-73001 | 330 | 255.8 | 409 | 1.077 | 44.51 | Bogotá → Ibagué |
| principal | B_promedio_4_semanas | 13001-08001 | 330 | 332.5 | 478.3 | 1.024 | 22.61 | Cartagena → Barranquilla |
| principal | B_promedio_4_semanas | 15238-15759 | 330 | 339.6 | 468.1 | 1.112 | -4.467 | Duitama → Sogamoso |
| principal | B_promedio_4_semanas | 15759-15238 | 330 | 158 | 242.8 | 1.036 | -0.034 | Sogamoso → Duitama |
| principal | B_promedio_4_semanas | 25307-11001 | 330 | 527.1 | 809.8 | 1.424 | -14.28 | Girardot → Bogotá |
| principal | B_promedio_4_semanas | 41001-11001 | 330 | 415.3 | 643.3 | 1.435 | -11.89 | Neiva → Bogotá |
| principal | B_promedio_4_semanas | 50001-11001 | 330 | 983.8 | 1221 | 1.492 | 47.42 | Villavicencio → Bogotá |
| principal | B_promedio_4_semanas | 63001-66001 | 330 | 142.6 | 193.4 | 0.997 | 7.927 | Armenia → Pereira |
| principal | B_promedio_4_semanas | 66001-63001 | 330 | 247.7 | 346.3 | 1.071 | -4.907 | Pereira → Armenia |
| principal | B_promedio_4_semanas | 68001-11001 | 306 | 229.1 | 306.6 | 1.219 | 24.68 | Bucaramanga → Bogotá |
| principal | B_promedio_4_semanas | 73001-11001 | 330 | 532.6 | 746 | 1.363 | -3.366 | Ibagué → Bogotá |
| principal | C_regresion_desde_2021-01 | 08001-13001 | 330 | 211.2 | 269.9 | 0.878 | -106.5 | Barranquilla → Cartagena |
| principal | C_regresion_desde_2021-01 | 11001-25307 | 330 | 263.4 | 575.8 | 0.754 | -88.6 | Bogotá → Girardot |
| principal | C_regresion_desde_2021-01 | 11001-41001 | 330 | 173.9 | 314.7 | 0.893 | -11.09 | Bogotá → Neiva |
| principal | C_regresion_desde_2021-01 | 11001-50001 | 330 | 270 | 381.6 | 1.141 | -31.09 | Bogotá → Villavicencio |
| principal | C_regresion_desde_2021-01 | 11001-68001 | 330 | 166.6 | 235.6 | 0.909 | 2.251 | Bogotá → Bucaramanga |
| principal | C_regresion_desde_2021-01 | 11001-73001 | 330 | 185.4 | 342.4 | 0.783 | 20.86 | Bogotá → Ibagué |
| principal | C_regresion_desde_2021-01 | 13001-08001 | 330 | 306.9 | 473.5 | 0.943 | -97.12 | Cartagena → Barranquilla |
| principal | C_regresion_desde_2021-01 | 15238-15759 | 330 | 319 | 413.9 | 1.045 | -140.4 | Duitama → Sogamoso |
| principal | C_regresion_desde_2021-01 | 15759-15238 | 330 | 154.9 | 217.9 | 1.011 | -70.54 | Sogamoso → Duitama |
| principal | C_regresion_desde_2021-01 | 25307-11001 | 330 | 355.3 | 574 | 0.961 | -190.2 | Girardot → Bogotá |
| principal | C_regresion_desde_2021-01 | 41001-11001 | 330 | 253.4 | 466 | 0.882 | -170.3 | Neiva → Bogotá |
| principal | C_regresion_desde_2021-01 | 50001-11001 | 330 | 940.2 | 1181 | 1.429 | -332.9 | Villavicencio → Bogotá |
| principal | C_regresion_desde_2021-01 | 63001-66001 | 330 | 121.1 | 164.4 | 0.845 | -23.14 | Armenia → Pereira |
| principal | C_regresion_desde_2021-01 | 66001-63001 | 330 | 215 | 303.3 | 0.927 | -93.01 | Pereira → Armenia |
| principal | C_regresion_desde_2021-01 | 68001-11001 | 306 | 171.1 | 227.4 | 0.913 | -43.45 | Bucaramanga → Bogotá |
| principal | C_regresion_desde_2021-01 | 73001-11001 | 330 | 388.5 | 584.7 | 0.994 | -160.2 | Ibagué → Bogotá |
| principal | C_regresion_desde_2021-07 | 08001-13001 | 330 | 209.5 | 268.8 | 0.871 | -94.77 | Barranquilla → Cartagena |
| principal | C_regresion_desde_2021-07 | 11001-25307 | 330 | 240 | 531.1 | 0.687 | -83.03 | Bogotá → Girardot |
| principal | C_regresion_desde_2021-07 | 11001-41001 | 330 | 152.8 | 277.4 | 0.783 | -0.581 | Bogotá → Neiva |
| principal | C_regresion_desde_2021-07 | 11001-50001 | 330 | 259.7 | 365.4 | 1.097 | 9.082 | Bogotá → Villavicencio |
| principal | C_regresion_desde_2021-07 | 11001-68001 | 330 | 137.3 | 195.9 | 0.747 | 21.95 | Bogotá → Bucaramanga |
| principal | C_regresion_desde_2021-07 | 11001-73001 | 330 | 176.4 | 291.1 | 0.743 | 55.65 | Bogotá → Ibagué |
| principal | C_regresion_desde_2021-07 | 13001-08001 | 330 | 300.6 | 472.5 | 0.925 | -92.66 | Cartagena → Barranquilla |
| principal | C_regresion_desde_2021-07 | 15238-15759 | 330 | 300.3 | 392.3 | 0.983 | -90.42 | Duitama → Sogamoso |
| principal | C_regresion_desde_2021-07 | 15759-15238 | 330 | 155.9 | 220.3 | 1.016 | -58.32 | Sogamoso → Duitama |
| principal | C_regresion_desde_2021-07 | 25307-11001 | 330 | 346.1 | 574.9 | 0.938 | -135.5 | Girardot → Bogotá |
| principal | C_regresion_desde_2021-07 | 41001-11001 | 330 | 230.6 | 450 | 0.805 | -117.3 | Neiva → Bogotá |
| principal | C_regresion_desde_2021-07 | 50001-11001 | 330 | 981.7 | 1269 | 1.493 | -158.9 | Villavicencio → Bogotá |
| principal | C_regresion_desde_2021-07 | 63001-66001 | 330 | 115.3 | 156.9 | 0.805 | 12.05 | Armenia → Pereira |
| principal | C_regresion_desde_2021-07 | 66001-63001 | 330 | 186.6 | 283 | 0.805 | -65.46 | Pereira → Armenia |
| principal | C_regresion_desde_2021-07 | 68001-11001 | 306 | 155.9 | 216.6 | 0.833 | -9.712 | Bucaramanga → Bogotá |
| principal | C_regresion_desde_2021-07 | 73001-11001 | 330 | 382.7 | 582.5 | 0.981 | -79.71 | Ibagué → Bogotá |

## Por origen (principal)

| variante | modelo | origen | n | MAE | RMSE | MASE | sesgo_medio |
|---|---|---|---|---|---|---|---|
| principal | A_naive_estacional | 2022-12-31 | 475 | 765.9 | 1092 | 2.972 | 243.1 |
| principal | A_naive_estacional | 2023-01-31 | 479 | 238.9 | 372.8 | 0.88 | 127.2 |
| principal | A_naive_estacional | 2023-02-28 | 470 | 286.1 | 507.2 | 1.036 | -173 |
| principal | A_naive_estacional | 2023-03-31 | 480 | 426.7 | 681.4 | 1.602 | -140.9 |
| principal | A_naive_estacional | 2023-04-30 | 480 | 384.7 | 626.5 | 1.3 | 198.5 |
| principal | A_naive_estacional | 2023-05-31 | 480 | 382.3 | 601 | 1.375 | -249.9 |
| principal | A_naive_estacional | 2023-06-30 | 480 | 543.6 | 921.6 | 1.857 | 131.6 |
| principal | A_naive_estacional | 2023-07-31 | 478 | 286.5 | 498.5 | 0.928 | -160.6 |
| principal | A_naive_estacional | 2023-08-31 | 474 | 173.4 | 274.5 | 0.577 | -103.2 |
| principal | A_naive_estacional | 2023-09-30 | 480 | 344.8 | 580 | 1.144 | -199.1 |
| principal | A_naive_estacional | 2023-10-31 | 480 | 331.6 | 472.5 | 1.123 | -229.8 |
| principal | B_promedio_4_semanas | 2022-12-31 | 475 | 450.8 | 637.9 | 1.701 | -4.821 |
| principal | B_promedio_4_semanas | 2023-01-31 | 479 | 473.3 | 636.2 | 1.631 | 398.4 |
| principal | B_promedio_4_semanas | 2023-02-28 | 470 | 225.5 | 415.7 | 0.79 | -115.1 |
| principal | B_promedio_4_semanas | 2023-03-31 | 480 | 396.8 | 637.9 | 1.449 | -116.3 |
| principal | B_promedio_4_semanas | 2023-04-30 | 480 | 387.1 | 576 | 1.334 | 241.2 |
| principal | B_promedio_4_semanas | 2023-05-31 | 480 | 361.8 | 589.3 | 1.253 | -245.2 |
| principal | B_promedio_4_semanas | 2023-06-30 | 480 | 455 | 780.8 | 1.479 | -17.92 |
| principal | B_promedio_4_semanas | 2023-07-31 | 478 | 350.2 | 518.9 | 1.115 | 143 |
| principal | B_promedio_4_semanas | 2023-08-31 | 474 | 208.1 | 318.4 | 0.684 | 66.64 |
| principal | B_promedio_4_semanas | 2023-09-30 | 480 | 343.4 | 586.7 | 1.122 | -213.4 |
| principal | B_promedio_4_semanas | 2023-10-31 | 480 | 213.9 | 334.2 | 0.694 | 52.51 |
| principal | C_regresion_desde_2021-01 | 2022-12-31 | 475 | 462.7 | 740.5 | 1.656 | -40.26 |
| principal | C_regresion_desde_2021-01 | 2023-01-31 | 479 | 201.7 | 326.8 | 0.735 | 70.92 |
| principal | C_regresion_desde_2021-01 | 2023-02-28 | 470 | 226.7 | 371.5 | 0.777 | -181.7 |
| principal | C_regresion_desde_2021-01 | 2023-03-31 | 480 | 324.9 | 523.6 | 1.151 | -97.33 |
| principal | C_regresion_desde_2021-01 | 2023-04-30 | 480 | 250.4 | 472.5 | 0.849 | 137.9 |
| principal | C_regresion_desde_2021-01 | 2023-05-31 | 480 | 324.3 | 501.8 | 1.139 | -260.8 |
| principal | C_regresion_desde_2021-01 | 2023-06-30 | 480 | 369.1 | 663.2 | 1.168 | -133.7 |
| principal | C_regresion_desde_2021-01 | 2023-07-31 | 478 | 210.4 | 376.4 | 0.655 | -46.08 |
| principal | C_regresion_desde_2021-01 | 2023-08-31 | 474 | 163.4 | 234.8 | 0.565 | -114.3 |
| principal | C_regresion_desde_2021-01 | 2023-09-30 | 480 | 329.2 | 529.2 | 1.058 | -257.3 |
| principal | C_regresion_desde_2021-01 | 2023-10-31 | 480 | 232.5 | 323.5 | 0.772 | -136.4 |
| principal | C_regresion_desde_2021-07 | 2022-12-31 | 475 | 393.9 | 648 | 1.378 | -121.4 |
| principal | C_regresion_desde_2021-07 | 2023-01-31 | 479 | 228.6 | 373.8 | 0.808 | 126 |
| principal | C_regresion_desde_2021-07 | 2023-02-28 | 470 | 187.1 | 323.4 | 0.639 | -106.1 |
| principal | C_regresion_desde_2021-07 | 2023-03-31 | 480 | 360 | 647.3 | 1.232 | 12.82 |
| principal | C_regresion_desde_2021-07 | 2023-04-30 | 480 | 271.5 | 514.5 | 0.905 | 175.2 |
| principal | C_regresion_desde_2021-07 | 2023-05-31 | 480 | 287.6 | 456.1 | 1.012 | -189.2 |
| principal | C_regresion_desde_2021-07 | 2023-06-30 | 480 | 371.2 | 677.6 | 1.161 | -147.9 |
| principal | C_regresion_desde_2021-07 | 2023-07-31 | 478 | 213.5 | 392.4 | 0.671 | -3.59 |
| principal | C_regresion_desde_2021-07 | 2023-08-31 | 474 | 140.5 | 214.9 | 0.474 | -59.17 |
| principal | C_regresion_desde_2021-07 | 2023-09-30 | 480 | 322.7 | 522.2 | 1.027 | -211.4 |
| principal | C_regresion_desde_2021-07 | 2023-10-31 | 480 | 204.6 | 306.4 | 0.665 | -88.84 |

## Resumen

{'entorno': {'python': '3.12.10', 'numpy': '2.5.5', 'pandas': '3.1.1', 'sistema': 'Windows-11-10.0.26200-SP0'}, 'corte_datos': '2023-12-01', 'origenes': ['2022-12-31', '2023-01-31', '2023-02-28', '2023-03-31', '2023-04-30', '2023-05-31', '2023-06-30', '2023-07-31', '2023-08-31', '2023-09-30', '2023-10-31'], 'horizonte': 30, 'evaluables_por_variante': {'principal': 5256, 'sin_dup': 5256}, 'regresion_elegida_en_validacion': 'C_regresion_desde_2021-07', 'mase_global_principal': {'A_naive_estacional': 1.3452, 'B_promedio_4_semanas': 1.2056, 'C_regresion_desde_2021-01': 0.957, 'C_regresion_desde_2021-07': 0.9073}, 'mejor_modelo_por_ruta_principal': {'C_regresion_desde_2021-07': 14, 'C_regresion_desde_2021-01': 2}, 'validaciones': {'datos cortados en el origen de la prueba': 'OK', 'último día pronosticado en validación <= 2023-12-01': 'OK', 'faltantes reales nunca se evalúan': 'OK', 'misma muestra para todos los modelos': 'OK', 'predicciones no negativas': 'OK', '16 rutas evaluadas': 'OK'}, 'segundos': 10.3}
