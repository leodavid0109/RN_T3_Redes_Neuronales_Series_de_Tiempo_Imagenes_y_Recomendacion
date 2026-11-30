# MLP global — reporte generado automáticamente (Etapa 5)

Datos hasta 2023-12-01; prueba no cargada.

## Validaciones

| validacion | resultado |
|---|---|
| datos cortados en 2023-12-01 (prueba no cargada) | OK |
| último día pronosticado en validación <= 2023-12-01 | OK |
| faltantes reales nunca evaluados | OK |
| misma muestra para todos los modelos y semillas | OK |
| selección de hiperparámetros solo con orígenes de búsqueda | OK |
| 5 semillas evaluadas | OK |

## Búsqueda

| cfg | capas | dropout | perdida | segundos | parametros | modelo | MAE | RMSE | MASE | n |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | [64] | 0.1 | mse_log | 58.6 | 44,126 | cfg0 | 320.2 | 511.5 | 1.131 | 2864 |
| 1 | [64] | 0.1 | poisson | 91.4 | 44,126 | cfg1 | 307.4 | 486.3 | 1.081 | 2864 |
| 2 | [64] | 0.3 | mse_log | 65.6 | 44,126 | cfg2 | 308.7 | 499.6 | 1.094 | 2864 |
| 3 | [64] | 0.3 | poisson | 105.6 | 44,126 | cfg3 | 316.8 | 496.3 | 1.125 | 2864 |
| 4 | [128, 64] | 0.1 | mse_log | 80.7 | 94,494 | cfg4 | 294.9 | 483.7 | 1.05 | 2864 |
| 5 | [128, 64] | 0.1 | poisson | 257.8 | 94,494 | cfg5 | 274.1 | 446.4 | 0.9764 | 2864 |
| 6 | [128, 64] | 0.3 | mse_log | 83.4 | 94,494 | cfg6 | 292.1 | 483 | 1.037 | 2864 |
| 7 | [128, 64] | 0.3 | poisson | 122.1 | 94,494 | cfg7 | 302.2 | 480.7 | 1.071 | 2864 |

Elegida: cfg5 {'capas': [128, 64], 'dropout': 0.1, 'perdida': 'poisson'}

## Global

| modelo | n | MAE | MAE_desv | RMSE | RMSE_desv | MASE | MASE_desv | MASE_min | MASE_max | sesgo |
|---|---|---|---|---|---|---|---|---|---|---|
| A_naive_estacional | 5256 | 378.7 | 0 | 642.5 | 0 | 1.345 | 0 | 1.345 | 1.345 | -50.53 |
| B_promedio_4_semanas | 5256 | 351.7 | 0 | 565 | 0 | 1.206 | 0 | 1.206 | 1.206 | 17.28 |
| C_ridge_2021-07_con_tope | 5256 | 271.2 | 0 | 484.8 | 0 | 0.907 | 0 | 0.907 | 0.907 | -55.69 |
| C_ridge_2021-07_sin_tope | 5256 | 279.8 | 0 | 617.5 | 0 | 0.924 | 0 | 0.924 | 0.924 | -47.11 |
| MLP_global | 5256 | 278 | 5.688 | 460.6 | 7.417 | 0.947 | 0.02 | 0.919 | 0.975 | 26.59 |
| MLP_promedio_5_semillas | 5256 | 271 | 0 | 451.6 | 0 | 0.92 | 0 | 0.92 | 0.92 | 26.59 |

## Por grupo de horizonte

| grupo_h | modelo | n | MAE | MAE_desv | RMSE | RMSE_desv | MASE | MASE_desv | MASE_min | MASE_max | sesgo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-7 | A_naive_estacional | 1222 | 369.6 | 0 | 666.3 | 0 | 1.304 | 0 | 1.304 | 1.304 | -113.4 |
| 1-7 | B_promedio_4_semanas | 1222 | 355.1 | 0 | 595.7 | 0 | 1.226 | 0 | 1.226 | 1.226 | -50.35 |
| 1-7 | C_ridge_2021-07_con_tope | 1222 | 296.5 | 0 | 574.5 | 0 | 0.996 | 0 | 0.996 | 0.996 | -77.86 |
| 1-7 | C_ridge_2021-07_sin_tope | 1222 | 304.4 | 0 | 627.6 | 0 | 1.015 | 0 | 1.015 | 1.015 | -69.9 |
| 1-7 | MLP_global | 1222 | 291.2 | 6.495 | 504.6 | 9.878 | 1.014 | 0.025 | 0.978 | 1.042 | 11.24 |
| 1-7 | MLP_promedio_5_semillas | 1222 | 284.6 | 0 | 496.1 | 0 | 0.989 | 0 | 0.989 | 0.989 | 11.24 |
| 8-14 | A_naive_estacional | 1225 | 393.7 | 0 | 652.1 | 0 | 1.381 | 0 | 1.381 | 1.381 | -83.2 |
| 8-14 | B_promedio_4_semanas | 1225 | 353.7 | 0 | 559.1 | 0 | 1.194 | 0 | 1.194 | 1.194 | -20.38 |
| 8-14 | C_ridge_2021-07_con_tope | 1225 | 283.7 | 0 | 477.2 | 0 | 0.951 | 0 | 0.951 | 0.951 | -60.9 |
| 8-14 | C_ridge_2021-07_sin_tope | 1225 | 312.6 | 0 | 889.8 | 0 | 1.003 | 0 | 1.003 | 1.003 | -32.03 |
| 8-14 | MLP_global | 1225 | 278.6 | 9.828 | 428.3 | 12.16 | 0.954 | 0.035 | 0.907 | 1.002 | 5.336 |
| 8-14 | MLP_promedio_5_semillas | 1225 | 272.1 | 0 | 418.1 | 0 | 0.929 | 0 | 0.929 | 0.929 | 5.336 |
| 15-30 | A_naive_estacional | 2809 | 376.2 | 0 | 627.5 | 0 | 1.348 | 0 | 1.348 | 1.348 | -8.953 |
| 15-30 | B_promedio_4_semanas | 2809 | 349.4 | 0 | 553.7 | 0 | 1.202 | 0 | 1.202 | 1.202 | 63.13 |
| 15-30 | C_ridge_2021-07_con_tope | 2809 | 254.8 | 0 | 443.7 | 0 | 0.85 | 0 | 0.85 | 0.85 | -43.77 |
| 15-30 | C_ridge_2021-07_sin_tope | 2809 | 254.8 | 0 | 443.7 | 0 | 0.85 | 0 | 0.85 | 0.85 | -43.77 |
| 15-30 | MLP_global | 2809 | 272.1 | 4.093 | 454 | 5.796 | 0.915 | 0.015 | 0.899 | 0.934 | 42.54 |
| 15-30 | MLP_promedio_5_semillas | 2809 | 264.5 | 0 | 445.2 | 0 | 0.886 | 0 | 0.886 | 0.886 | 42.54 |

## Por bloque de orígenes

| bloque | modelo | n | MAE | MAE_desv | RMSE | RMSE_desv | MASE | MASE_desv | MASE_min | MASE_max | sesgo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| origenes_busqueda | A_naive_estacional | 2864 | 414 | 0 | 683.7 | 0 | 1.527 | 0 | 1.527 | 1.527 | 0.977 |
| origenes_busqueda | B_promedio_4_semanas | 2864 | 382.9 | 0 | 587.8 | 0 | 1.361 | 0 | 1.361 | 1.361 | 26.79 |
| origenes_busqueda | C_ridge_2021-07_con_tope | 2864 | 288.3 | 0 | 509.5 | 0 | 0.996 | 0 | 0.996 | 0.996 | -16.69 |
| origenes_busqueda | C_ridge_2021-07_sin_tope | 2864 | 304.1 | 0 | 726.7 | 0 | 1.027 | 0 | 1.027 | 1.027 | -0.945 |
| origenes_busqueda | MLP_global | 2864 | 286.4 | 7.07 | 460.7 | 10.38 | 1.018 | 0.024 | 0.976 | 1.035 | 66.78 |
| origenes_busqueda | MLP_promedio_5_semillas | 2864 | 278.2 | 0 | 449.4 | 0 | 0.987 | 0 | 0.987 | 0.987 | 66.78 |
| origenes_no_usados_en_busqueda | A_naive_estacional | 2392 | 336.4 | 0 | 589.4 | 0 | 1.128 | 0 | 1.128 | 1.128 | -112.2 |
| origenes_no_usados_en_busqueda | B_promedio_4_semanas | 2392 | 314.3 | 0 | 536.4 | 0 | 1.02 | 0 | 1.02 | 1.02 | 5.903 |
| origenes_no_usados_en_busqueda | C_ridge_2021-07_con_tope | 2392 | 250.8 | 0 | 453.4 | 0 | 0.801 | 0 | 0.801 | 0.801 | -102.4 |
| origenes_no_usados_en_busqueda | C_ridge_2021-07_sin_tope | 2392 | 250.8 | 0 | 453.4 | 0 | 0.801 | 0 | 0.801 | 0.801 | -102.4 |
| origenes_no_usados_en_busqueda | MLP_global | 2392 | 268.1 | 6.577 | 460.4 | 5.366 | 0.862 | 0.024 | 0.841 | 0.902 | -21.53 |
| origenes_no_usados_en_busqueda | MLP_promedio_5_semillas | 2392 | 262.3 | 0 | 454.1 | 0 | 0.839 | 0 | 0.839 | 0.839 | -21.53 |

## Por ruta (MASE)

| ruta | A_naive_estacional | B_promedio_4_semanas | C_ridge_2021-07_con_tope | C_ridge_2021-07_sin_tope | MLP_global | MLP_promedio_5_semillas |
|---|---|---|---|---|---|---|
| Barranquilla → Cartagena | 1.112 | 1.014 | 0.871 | 0.871 | 0.985 | 0.962 |
| Bogotá → Girardot | 1.385 | 1.19 | 0.687 | 0.687 | 0.662 | 0.634 |
| Bogotá → Neiva | 1.77 | 1.234 | 0.783 | 0.783 | 0.767 | 0.744 |
| Bogotá → Villavicencio | 1.562 | 1.38 | 1.097 | 1.11 | 0.962 | 0.931 |
| Bogotá → Bucaramanga | 1.495 | 1.222 | 0.747 | 0.766 | 0.843 | 0.815 |
| Bogotá → Ibagué | 1.472 | 1.077 | 0.743 | 0.743 | 0.642 | 0.62 |
| Cartagena → Barranquilla | 1.296 | 1.024 | 0.925 | 0.925 | 0.959 | 0.928 |
| Duitama → Sogamoso | 1.38 | 1.112 | 0.983 | 0.983 | 1.174 | 1.157 |
| Sogamoso → Duitama | 1.134 | 1.036 | 1.016 | 1.016 | 1.012 | 0.971 |
| Girardot → Bogotá | 1.151 | 1.424 | 0.938 | 0.943 | 1.112 | 1.089 |
| Neiva → Bogotá | 1.166 | 1.435 | 0.805 | 0.805 | 0.923 | 0.906 |
| Villavicencio → Bogotá | 1.506 | 1.492 | 1.493 | 1.691 | 1.266 | 1.253 |
| Armenia → Pereira | 1.284 | 0.997 | 0.805 | 0.805 | 0.882 | 0.848 |
| Pereira → Armenia | 1.33 | 1.071 | 0.805 | 0.805 | 0.926 | 0.867 |
| Bucaramanga → Bogotá | 1.281 | 1.219 | 0.833 | 0.863 | 0.984 | 0.962 |
| Ibagué → Bogotá | 1.196 | 1.363 | 0.981 | 0.981 | 1.056 | 1.032 |

## Por semilla

| modelo | semilla | n | MAE | MASE | sesgo | RMSE |
|---|---|---|---|---|---|---|
| A_naive_estacional | -1 | 5256 | 378.7 | 1.345 | -50.53 | 642.5 |
| B_promedio_4_semanas | -1 | 5256 | 351.7 | 1.206 | 17.28 | 565 |
| C_ridge_2021-07_con_tope | -1 | 5256 | 271.2 | 0.907 | -55.69 | 484.8 |
| C_ridge_2021-07_sin_tope | -1 | 5256 | 279.8 | 0.924 | -47.11 | 617.5 |
| MLP_global | 0 | 5256 | 270.3 | 0.919 | 22.72 | 452.8 |
| MLP_global | 1 | 5256 | 276 | 0.94 | 21.61 | 458.9 |
| MLP_global | 2 | 5256 | 286.1 | 0.975 | 48.33 | 469.3 |
| MLP_global | 3 | 5256 | 279 | 0.949 | 15.01 | 467.2 |
| MLP_global | 4 | 5256 | 278.9 | 0.952 | 25.31 | 454.6 |
| MLP_promedio_5_semillas | -1 | 5256 | 271 | 0.92 | 26.59 | 451.6 |

## P90

| grupo_h | n | cobertura | perdida_cuantilica | p90_sobre_puntual |
|---|---|---|---|---|
| 1-7 | 1222 | 0.887 | 90.73 | 1.326 |
| 8-14 | 1225 | 0.876 | 75.96 | 1.28 |
| 15-30 | 2809 | 0.9 | 72.18 | 1.294 |
| total | 5256 | 0.891 | 77.37 | 1.299 |

## Resumen

{'entorno': {'python': '3.12.10', 'numpy': '2.5.5', 'pandas': '3.1.1', 'sistema': 'Windows-11-10.0.26200-SP0', 'tensorflow': '2.21.0', 'gpu': []}, 'configuracion_elegida': {'cfg': 5, 'capas': [128, 64], 'dropout': 0.1, 'perdida': 'poisson'}, 'parametros_entrenables': 94494, 'entrenamientos': {'busqueda': 48, 'final': 55, 'p90': 11}, 'n_evaluables': 5256, 'rutas_mlp_mejor_que_ridge_con_tope': 6, 'rutas_ensamble_mejor_que_ridge_con_tope': 6, 'rutas_5_semillas_mejor_que_ridge': 3, 'validaciones': {'datos cortados en 2023-12-01 (prueba no cargada)': 'OK', 'último día pronosticado en validación <= 2023-12-01': 'OK', 'faltantes reales nunca evaluados': 'OK', 'misma muestra para todos los modelos y semillas': 'OK', 'selección de hiperparámetros solo con orígenes de búsqueda': 'OK', '5 semillas evaluadas': 'OK'}, 'segundos': 3708.6}
