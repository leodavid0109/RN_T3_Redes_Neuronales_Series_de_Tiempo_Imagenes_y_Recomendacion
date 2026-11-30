# GRU global — reporte generado automáticamente (Etapa 6)

Datos hasta 2023-12-01; prueba no cargada.

## Validaciones

| validacion | resultado |
|---|---|
| datos cortados en 2023-12-01 (prueba no cargada) | OK |
| último día pronosticado en validación <= 2023-12-01 | OK |
| faltantes reales nunca evaluados | OK |
| misma muestra para todos los modelos y semillas | OK |
| selección solo con orígenes de búsqueda | OK |
| 5 semillas evaluadas | OK |

## Búsqueda

| cfg | unidades | dropout | parametros | MASE | n | segundos |
|---|---|---|---|---|---|---|
| 0 | 32 | 0.1 | 44,190 | 1.107 | 2864 | 365 |
| 1 | 64 | 0.1 | 57,566 | 0.9918 | 2864 | 620 |

Elegida: gcfg1 {'unidades': 64, 'dropout': 0.1}

## Global

| modelo | n | MAE | MAE_desv | RMSE | RMSE_desv | MASE | MASE_desv | MASE_min | MASE_max | sesgo |
|---|---|---|---|---|---|---|---|---|---|---|
| A_naive_estacional | 5256 | 378.7 | 0 | 642.5 | 0 | 1.345 | 0 | 1.345 | 1.345 | -50.53 |
| B_promedio_4_semanas | 5256 | 351.7 | 0 | 565 | 0 | 1.206 | 0 | 1.206 | 1.206 | 17.28 |
| C_ridge_2021-07_con_tope | 5256 | 271.2 | 0 | 484.8 | 0 | 0.907 | 0 | 0.907 | 0.907 | -55.69 |
| C_ridge_2021-07_sin_tope | 5256 | 279.8 | 0 | 617.5 | 0 | 0.924 | 0 | 0.924 | 0.924 | -47.11 |
| GRU_global | 5256 | 287.6 | 5.528 | 460.9 | 5.745 | 1 | 0.024 | 0.979 | 1.034 | 44.25 |
| GRU_promedio_semillas | 5256 | 278.5 | 0 | 447.6 | 0 | 0.966 | 0 | 0.966 | 0.966 | 44.25 |
| MLP_global | 5256 | 278 | 5.688 | 460.6 | 7.417 | 0.947 | 0.02 | 0.919 | 0.975 | 26.59 |
| MLP_promedio_5_semillas | 5256 | 271 | 0 | 451.6 | 0 | 0.92 | 0 | 0.92 | 0.92 | 26.59 |

## Por grupo de horizonte

| grupo_h | modelo | n | MAE | MAE_desv | RMSE | RMSE_desv | MASE | MASE_desv | MASE_min | MASE_max | sesgo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-7 | A_naive_estacional | 1222 | 369.6 | 0 | 666.3 | 0 | 1.304 | 0 | 1.304 | 1.304 | -113.4 |
| 1-7 | B_promedio_4_semanas | 1222 | 355.1 | 0 | 595.7 | 0 | 1.226 | 0 | 1.226 | 1.226 | -50.35 |
| 1-7 | C_ridge_2021-07_con_tope | 1222 | 296.5 | 0 | 574.5 | 0 | 0.996 | 0 | 0.996 | 0.996 | -77.86 |
| 1-7 | C_ridge_2021-07_sin_tope | 1222 | 304.4 | 0 | 627.6 | 0 | 1.015 | 0 | 1.015 | 1.015 | -69.9 |
| 1-7 | GRU_global | 1222 | 295.4 | 3.982 | 503.2 | 4.528 | 1.043 | 0.02 | 1.022 | 1.066 | 19.35 |
| 1-7 | GRU_promedio_semillas | 1222 | 287.3 | 0 | 491.7 | 0 | 1.015 | 0 | 1.015 | 1.015 | 19.35 |
| 1-7 | MLP_global | 1222 | 291.2 | 6.495 | 504.6 | 9.878 | 1.014 | 0.025 | 0.978 | 1.042 | 11.24 |
| 1-7 | MLP_promedio_5_semillas | 1222 | 284.6 | 0 | 496.1 | 0 | 0.989 | 0 | 0.989 | 0.989 | 11.24 |
| 8-14 | A_naive_estacional | 1225 | 393.7 | 0 | 652.1 | 0 | 1.381 | 0 | 1.381 | 1.381 | -83.2 |
| 8-14 | B_promedio_4_semanas | 1225 | 353.7 | 0 | 559.1 | 0 | 1.194 | 0 | 1.194 | 1.194 | -20.38 |
| 8-14 | C_ridge_2021-07_con_tope | 1225 | 283.7 | 0 | 477.2 | 0 | 0.951 | 0 | 0.951 | 0.951 | -60.9 |
| 8-14 | C_ridge_2021-07_sin_tope | 1225 | 312.6 | 0 | 889.8 | 0 | 1.003 | 0 | 1.003 | 1.003 | -32.03 |
| 8-14 | GRU_global | 1225 | 287.2 | 12.68 | 431.1 | 14.7 | 1.007 | 0.047 | 0.961 | 1.068 | 20.16 |
| 8-14 | GRU_promedio_semillas | 1225 | 278.1 | 0 | 411 | 0 | 0.973 | 0 | 0.973 | 0.973 | 20.16 |
| 8-14 | MLP_global | 1225 | 278.6 | 9.828 | 428.3 | 12.16 | 0.954 | 0.035 | 0.907 | 1.002 | 5.336 |
| 8-14 | MLP_promedio_5_semillas | 1225 | 272.1 | 0 | 418.1 | 0 | 0.929 | 0 | 0.929 | 0.929 | 5.336 |
| 15-30 | A_naive_estacional | 2809 | 376.2 | 0 | 627.5 | 0 | 1.348 | 0 | 1.348 | 1.348 | -8.953 |
| 15-30 | B_promedio_4_semanas | 2809 | 349.4 | 0 | 553.7 | 0 | 1.202 | 0 | 1.202 | 1.202 | 63.13 |
| 15-30 | C_ridge_2021-07_con_tope | 2809 | 254.8 | 0 | 443.7 | 0 | 0.85 | 0 | 0.85 | 0.85 | -43.77 |
| 15-30 | C_ridge_2021-07_sin_tope | 2809 | 254.8 | 0 | 443.7 | 0 | 0.85 | 0 | 0.85 | 0.85 | -43.77 |
| 15-30 | GRU_global | 2809 | 284.4 | 5.052 | 454 | 5.355 | 0.978 | 0.022 | 0.955 | 1.01 | 65.6 |
| 15-30 | GRU_promedio_semillas | 2809 | 274.7 | 0 | 442.7 | 0 | 0.942 | 0 | 0.942 | 0.942 | 65.6 |
| 15-30 | MLP_global | 2809 | 272.1 | 4.093 | 454 | 5.796 | 0.915 | 0.015 | 0.899 | 0.934 | 42.54 |
| 15-30 | MLP_promedio_5_semillas | 2809 | 264.5 | 0 | 445.2 | 0 | 0.886 | 0 | 0.886 | 0.886 | 42.54 |

## Por bloque de orígenes

| bloque | modelo | n | MAE | MAE_desv | RMSE | RMSE_desv | MASE | MASE_desv | MASE_min | MASE_max | sesgo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| origenes_busqueda | A_naive_estacional | 2864 | 414 | 0 | 683.7 | 0 | 1.527 | 0 | 1.527 | 1.527 | 0.977 |
| origenes_busqueda | B_promedio_4_semanas | 2864 | 382.9 | 0 | 587.8 | 0 | 1.361 | 0 | 1.361 | 1.361 | 26.79 |
| origenes_busqueda | C_ridge_2021-07_con_tope | 2864 | 288.3 | 0 | 509.5 | 0 | 0.996 | 0 | 0.996 | 0.996 | -16.69 |
| origenes_busqueda | C_ridge_2021-07_sin_tope | 2864 | 304.1 | 0 | 726.7 | 0 | 1.027 | 0 | 1.027 | 1.027 | -0.945 |
| origenes_busqueda | GRU_global | 2864 | 284.2 | 12.83 | 453.1 | 12.01 | 1.03 | 0.053 | 0.992 | 1.118 | 63.82 |
| origenes_busqueda | GRU_promedio_semillas | 2864 | 271.4 | 0 | 433.3 | 0 | 0.983 | 0 | 0.983 | 0.983 | 63.82 |
| origenes_busqueda | MLP_global | 2864 | 286.4 | 7.07 | 460.7 | 10.38 | 1.018 | 0.024 | 0.976 | 1.035 | 66.78 |
| origenes_busqueda | MLP_promedio_5_semillas | 2864 | 278.2 | 0 | 449.4 | 0 | 0.987 | 0 | 0.987 | 0.987 | 66.78 |
| origenes_no_usados_en_busqueda | A_naive_estacional | 2392 | 336.4 | 0 | 589.4 | 0 | 1.128 | 0 | 1.128 | 1.128 | -112.2 |
| origenes_no_usados_en_busqueda | B_promedio_4_semanas | 2392 | 314.3 | 0 | 536.4 | 0 | 1.02 | 0 | 1.02 | 1.02 | 5.903 |
| origenes_no_usados_en_busqueda | C_ridge_2021-07_con_tope | 2392 | 250.8 | 0 | 453.4 | 0 | 0.801 | 0 | 0.801 | 0.801 | -102.4 |
| origenes_no_usados_en_busqueda | C_ridge_2021-07_sin_tope | 2392 | 250.8 | 0 | 453.4 | 0 | 0.801 | 0 | 0.801 | 0.801 | -102.4 |
| origenes_no_usados_en_busqueda | GRU_global | 2392 | 291.7 | 5.314 | 469.9 | 4.957 | 0.965 | 0.02 | 0.933 | 0.984 | 20.82 |
| origenes_no_usados_en_busqueda | GRU_promedio_semillas | 2392 | 286.9 | 0 | 464.1 | 0 | 0.946 | 0 | 0.946 | 0.946 | 20.82 |
| origenes_no_usados_en_busqueda | MLP_global | 2392 | 268.1 | 6.577 | 460.4 | 5.366 | 0.862 | 0.024 | 0.841 | 0.902 | -21.53 |
| origenes_no_usados_en_busqueda | MLP_promedio_5_semillas | 2392 | 262.3 | 0 | 454.1 | 0 | 0.839 | 0 | 0.839 | 0.839 | -21.53 |

## Por ruta (MASE)

| ruta | A_naive_estacional | B_promedio_4_semanas | C_ridge_2021-07_con_tope | C_ridge_2021-07_sin_tope | GRU_global | GRU_promedio_semillas | MLP_global | MLP_promedio_5_semillas |
|---|---|---|---|---|---|---|---|---|
| Barranquilla → Cartagena | 1.112 | 1.014 | 0.871 | 0.871 | 1.048 | 1.031 | 0.985 | 0.962 |
| Bogotá → Girardot | 1.385 | 1.19 | 0.687 | 0.687 | 0.725 | 0.666 | 0.662 | 0.634 |
| Bogotá → Neiva | 1.77 | 1.234 | 0.783 | 0.783 | 1.014 | 0.993 | 0.767 | 0.744 |
| Bogotá → Villavicencio | 1.562 | 1.38 | 1.097 | 1.11 | 0.911 | 0.863 | 0.962 | 0.931 |
| Bogotá → Bucaramanga | 1.495 | 1.222 | 0.747 | 0.766 | 0.974 | 0.958 | 0.843 | 0.815 |
| Bogotá → Ibagué | 1.472 | 1.077 | 0.743 | 0.743 | 0.783 | 0.764 | 0.642 | 0.62 |
| Cartagena → Barranquilla | 1.296 | 1.024 | 0.925 | 0.925 | 0.921 | 0.873 | 0.959 | 0.928 |
| Duitama → Sogamoso | 1.38 | 1.112 | 0.983 | 0.983 | 1.21 | 1.192 | 1.174 | 1.157 |
| Sogamoso → Duitama | 1.134 | 1.036 | 1.016 | 1.016 | 1.137 | 1.105 | 1.012 | 0.971 |
| Girardot → Bogotá | 1.151 | 1.424 | 0.938 | 0.943 | 1.109 | 1.084 | 1.112 | 1.089 |
| Neiva → Bogotá | 1.166 | 1.435 | 0.805 | 0.805 | 0.975 | 0.955 | 0.923 | 0.906 |
| Villavicencio → Bogotá | 1.506 | 1.492 | 1.493 | 1.691 | 1.238 | 1.213 | 1.266 | 1.253 |
| Armenia → Pereira | 1.284 | 0.997 | 0.805 | 0.805 | 0.955 | 0.896 | 0.882 | 0.848 |
| Pereira → Armenia | 1.33 | 1.071 | 0.805 | 0.805 | 1.057 | 0.972 | 0.926 | 0.867 |
| Bucaramanga → Bogotá | 1.281 | 1.219 | 0.833 | 0.863 | 0.967 | 0.944 | 0.984 | 0.962 |
| Ibagué → Bogotá | 1.196 | 1.363 | 0.981 | 0.981 | 0.977 | 0.947 | 1.056 | 1.032 |

## Por semilla

| modelo | semilla | n | MAE | MASE | RMSE | sesgo |
|---|---|---|---|---|---|---|
| A_naive_estacional | -1 | 5256 | 378.7 | 1.345 | 642.5 | -50.53 |
| B_promedio_4_semanas | -1 | 5256 | 351.7 | 1.206 | 565 | 17.28 |
| C_ridge_2021-07_con_tope | -1 | 5256 | 271.2 | 0.907 | 484.8 | -55.69 |
| C_ridge_2021-07_sin_tope | -1 | 5256 | 279.8 | 0.924 | 617.5 | -47.11 |
| GRU_global | 0 | 5256 | 283.3 | 0.98 | 457.3 | 35.07 |
| GRU_global | 1 | 5256 | 295.4 | 1.034 | 469.2 | 49.64 |
| GRU_global | 2 | 5256 | 281.8 | 0.979 | 455.2 | 58.05 |
| GRU_global | 3 | 5256 | 290.4 | 1.014 | 464.3 | 32.31 |
| GRU_global | 4 | 5256 | 287.1 | 0.993 | 458.3 | 46.19 |
| GRU_promedio_semillas | -1 | 5256 | 278.5 | 0.966 | 447.6 | 44.25 |
| MLP_global | 0 | 5256 | 270.3 | 0.919 | 452.8 | 22.72 |
| MLP_global | 1 | 5256 | 276 | 0.94 | 458.9 | 21.61 |
| MLP_global | 2 | 5256 | 286.1 | 0.975 | 469.3 | 48.33 |
| MLP_global | 3 | 5256 | 279 | 0.949 | 467.2 | 15.01 |
| MLP_global | 4 | 5256 | 278.9 | 0.952 | 454.6 | 25.31 |
| MLP_promedio_5_semillas | -1 | 5256 | 271 | 0.92 | 451.6 | 26.59 |

## Resumen

{'entorno': {'python': '3.12.10', 'numpy': '2.5.5', 'pandas': '3.1.1', 'sistema': 'Windows-11-10.0.26200-SP0', 'tensorflow': '2.21.0'}, 'configuracion_elegida': {'cfg': 1, 'unidades': 64, 'dropout': 0.1, 'densa': 64}, 'parametros_entrenables': 57566, 'n_evaluables': 5256, 'entrenamientos': {'busqueda': 12, 'final_nuevos': 49}, 'rutas_gru_ens_mejor_que_ridge': 5, 'rutas_gru_ens_mejor_que_mlp_ens': 6, 'validaciones': {'datos cortados en 2023-12-01 (prueba no cargada)': 'OK', 'último día pronosticado en validación <= 2023-12-01': 'OK', 'faltantes reales nunca evaluados': 'OK', 'misma muestra para todos los modelos y semillas': 'OK', 'selección solo con orígenes de búsqueda': 'OK', '5 semillas evaluadas': 'OK'}, 'segundos': 4459.3}
