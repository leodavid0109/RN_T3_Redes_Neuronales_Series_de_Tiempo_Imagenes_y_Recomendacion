# Prueba final — reporte generado automáticamente (Etapa 7)

Origen 2023-12-01; días 2023-12-02 a 2023-12-31.

## Validaciones

| validacion | resultado |
|---|---|
| modelos sin datos posteriores al origen | OK |
| horizonte 2023-12-02..2023-12-31 | OK |
| misma muestra para todos los modelos | OK |
| faltantes reales no evaluados | OK |

## Global

| modelo | n | MAE | MASE | RMSE | sesgo | sesgo_pct |
|---|---|---|---|---|---|---|
| A_naive_estacional | 480 | 454.5 | 1.632 | 763.8 | -222.4 | -13.58 |
| B_promedio_4_semanas | 480 | 467.4 | 1.692 | 739.2 | -283.2 | -17.29 |
| C_ridge_2021-07_con_tope | 480 | 376.3 | 1.321 | 546.3 | -72.92 | -4.452 |
| C_ridge_2021-07_sin_tope | 480 | 378.1 | 1.331 | 549 | -71.17 | -4.345 |
| GRU_ensamble_5 | 480 | 430.5 | 1.387 | 701.8 | 195.6 | 11.94 |
| MLP_ensamble_5 | 480 | 565.5 | 1.975 | 876.7 | 392.5 | 23.96 |

## Validación frente a prueba

| modelo | MAE_val | RMSE_val | MASE_val | MAE_prueba | RMSE_prueba | MASE_prueba | sesgo_pct_prueba |
|---|---|---|---|---|---|---|---|
| A_naive_estacional | 378.7 | 642.5 | 1.345 | 454.5 | 763.8 | 1.632 | -13.58 |
| B_promedio_4_semanas | 351.7 | 565 | 1.206 | 467.4 | 739.2 | 1.692 | -17.29 |
| C_ridge_2021-07_con_tope | 271.2 | 484.8 | 0.907 | 376.3 | 546.3 | 1.321 | -4.452 |
| C_ridge_2021-07_sin_tope | 279.8 | 617.5 | 0.924 | 378.1 | 549 | 1.331 | -4.345 |
| MLP_ensamble_5 | 271 | 451.6 | 0.92 | 565.5 | 876.7 | 1.975 | 23.96 |
| GRU_ensamble_5 |  |  |  | 430.5 | 701.8 | 1.387 | 11.94 |

## Por grupo de horizonte

| grupo_h | modelo | n | MAE | MASE | RMSE | sesgo | sesgo_pct |
|---|---|---|---|---|---|---|---|
| 1-7 | A_naive_estacional | 112 | 310.8 | 1.141 | 412.4 | -130.2 | -8.423 |
| 1-7 | B_promedio_4_semanas | 112 | 337.2 | 1.25 | 415.6 | -190.3 | -12.31 |
| 1-7 | C_ridge_2021-07_con_tope | 112 | 337.1 | 1.21 | 409.6 | -236.3 | -15.29 |
| 1-7 | C_ridge_2021-07_sin_tope | 112 | 337.1 | 1.21 | 409.6 | -236.3 | -15.29 |
| 1-7 | GRU_ensamble_5 | 112 | 221.1 | 0.795 | 312.6 | -55.19 | -3.571 |
| 1-7 | MLP_ensamble_5 | 112 | 238.3 | 0.866 | 312.9 | 2.069 | 0.134 |
| 8-14 | A_naive_estacional | 112 | 261.5 | 0.857 | 401.8 | -113.2 | -7.407 |
| 8-14 | B_promedio_4_semanas | 112 | 318.3 | 1.037 | 491.6 | -173.3 | -11.34 |
| 8-14 | C_ridge_2021-07_con_tope | 112 | 353.2 | 1.226 | 459.6 | -34.91 | -2.284 |
| 8-14 | C_ridge_2021-07_sin_tope | 112 | 357.2 | 1.247 | 469.1 | -30.84 | -2.017 |
| 8-14 | GRU_ensamble_5 | 112 | 253.4 | 0.828 | 364.2 | 16.26 | 1.064 |
| 8-14 | MLP_ensamble_5 | 112 | 340.1 | 1.187 | 485.5 | 97.5 | 6.379 |
| 15-30 | A_naive_estacional | 256 | 601.7 | 2.186 | 974 | -310.6 | -17.99 |
| 15-30 | B_promedio_4_semanas | 256 | 589.5 | 2.171 | 918.3 | -371.9 | -21.55 |
| 15-30 | C_ridge_2021-07_con_tope | 256 | 403.6 | 1.412 | 627.4 | -18.1 | -1.048 |
| 15-30 | C_ridge_2021-07_sin_tope | 256 | 405.1 | 1.42 | 628.9 | -16.59 | -0.961 |
| 15-30 | GRU_ensamble_5 | 256 | 599.6 | 1.89 | 907 | 383.7 | 22.23 |
| 15-30 | MLP_ensamble_5 | 256 | 807.2 | 2.805 | 1138 | 692.3 | 40.1 |

## Por tipo de día

| tipo_dia | modelo | n | MAE | MASE | RMSE | sesgo | sesgo_pct |
|---|---|---|---|---|---|---|---|
| diciembre_normal | A_naive_estacional | 160 | 274.5 | 0.982 | 376.5 | -162.8 | -10.61 |
| diciembre_normal | B_promedio_4_semanas | 160 | 315.5 | 1.142 | 402.5 | -220.9 | -14.4 |
| diciembre_normal | C_ridge_2021-07_con_tope | 160 | 323.7 | 1.135 | 403.3 | -256.8 | -16.74 |
| diciembre_normal | C_ridge_2021-07_sin_tope | 160 | 323.7 | 1.135 | 403.3 | -256.8 | -16.74 |
| diciembre_normal | GRU_ensamble_5 | 160 | 225.7 | 0.787 | 312.3 | -16.17 | -1.054 |
| diciembre_normal | MLP_ensamble_5 | 160 | 246.6 | 0.886 | 342.6 | 30.58 | 1.993 |
| festivo_o_puente | A_naive_estacional | 80 | 612.5 | 2.2 | 1197 | -407.8 | -21.91 |
| festivo_o_puente | B_promedio_4_semanas | 80 | 609.4 | 2.154 | 1134 | -419 | -22.52 |
| festivo_o_puente | C_ridge_2021-07_con_tope | 80 | 474.4 | 1.707 | 792.2 | -48.23 | -2.592 |
| festivo_o_puente | C_ridge_2021-07_sin_tope | 80 | 480.1 | 1.736 | 800 | -42.53 | -2.286 |
| festivo_o_puente | GRU_ensamble_5 | 80 | 507 | 1.541 | 898.2 | 168.6 | 9.059 |
| festivo_o_puente | MLP_ensamble_5 | 80 | 610 | 2.078 | 910.9 | 334.3 | 17.96 |
| navidad_y_31dic | A_naive_estacional | 48 | 612 | 2.038 | 839.7 | 276.3 | 23.92 |
| navidad_y_31dic | B_promedio_4_semanas | 48 | 491.4 | 1.681 | 650.1 | 144.7 | 12.52 |
| navidad_y_31dic | C_ridge_2021-07_con_tope | 48 | 428 | 1.63 | 517.2 | 234.1 | 20.26 |
| navidad_y_31dic | C_ridge_2021-07_sin_tope | 48 | 428 | 1.63 | 517.2 | 234.1 | 20.26 |
| navidad_y_31dic | GRU_ensamble_5 | 48 | 921.7 | 3.008 | 1221 | 848.3 | 73.43 |
| navidad_y_31dic | MLP_ensamble_5 | 48 | 1204 | 4.179 | 1471 | 1178 | 102 |
| temporada_fin_anio_otros | A_naive_estacional | 192 | 499.2 | 1.837 | 753.1 | -319.6 | -18.24 |
| temporada_fin_anio_otros | B_promedio_4_semanas | 192 | 528.7 | 1.96 | 767.7 | -385.5 | -22 |
| temporada_fin_anio_otros | C_ridge_2021-07_con_tope | 192 | 366.3 | 1.239 | 531.1 | -6.738 | -0.385 |
| temporada_fin_anio_otros | C_ridge_2021-07_sin_tope | 192 | 368.4 | 1.249 | 533.5 | -4.727 | -0.27 |
| temporada_fin_anio_otros | GRU_ensamble_5 | 192 | 446.5 | 1.416 | 664.3 | 220.1 | 12.56 |
| temporada_fin_anio_otros | MLP_ensamble_5 | 192 | 653.1 | 2.288 | 967.9 | 521.9 | 29.79 |

## Por ruta

| ruta | modelo | n | MAE | MASE | RMSE | sesgo | sesgo_pct | ruta_nombre |
|---|---|---|---|---|---|---|---|---|
| 08001-13001 | A_naive_estacional | 30 | 447.8 | 1.881 | 528.9 | -84.27 | -8.079 | Barranquilla → Cartagena |
| 08001-13001 | B_promedio_4_semanas | 30 | 425.2 | 1.786 | 499.2 | -139.4 | -13.37 | Barranquilla → Cartagena |
| 08001-13001 | C_ridge_2021-07_con_tope | 30 | 391.4 | 1.644 | 449.8 | 2.805 | 0.269 | Barranquilla → Cartagena |
| 08001-13001 | C_ridge_2021-07_sin_tope | 30 | 391.4 | 1.644 | 449.8 | 2.805 | 0.269 | Barranquilla → Cartagena |
| 08001-13001 | GRU_ensamble_5 | 30 | 345.2 | 1.45 | 425.6 | 119 | 11.41 | Barranquilla → Cartagena |
| 08001-13001 | MLP_ensamble_5 | 30 | 1201 | 5.044 | 1399 | 1188 | 113.9 | Barranquilla → Cartagena |
| 11001-25307 | A_naive_estacional | 30 | 790.7 | 2.16 | 1739 | -757.4 | -44.08 | Bogotá → Girardot |
| 11001-25307 | B_promedio_4_semanas | 30 | 826.1 | 2.257 | 1633 | -692.5 | -40.3 | Bogotá → Girardot |
| 11001-25307 | C_ridge_2021-07_con_tope | 30 | 646.8 | 1.767 | 1113 | -102.6 | -5.97 | Bogotá → Girardot |
| 11001-25307 | C_ridge_2021-07_sin_tope | 30 | 646.8 | 1.767 | 1113 | -102.6 | -5.97 | Bogotá → Girardot |
| 11001-25307 | GRU_ensamble_5 | 30 | 469.7 | 1.283 | 690.1 | 269 | 15.66 | Bogotá → Girardot |
| 11001-25307 | MLP_ensamble_5 | 30 | 1105 | 3.02 | 1617 | 1081 | 62.93 | Bogotá → Girardot |
| 11001-41001 | A_naive_estacional | 30 | 546 | 2.716 | 845.9 | -502.8 | -40.78 | Bogotá → Neiva |
| 11001-41001 | B_promedio_4_semanas | 30 | 591.7 | 2.943 | 871.9 | -568.6 | -46.12 | Bogotá → Neiva |
| 11001-41001 | C_ridge_2021-07_con_tope | 30 | 367.8 | 1.83 | 514.2 | -250.6 | -20.32 | Bogotá → Neiva |
| 11001-41001 | C_ridge_2021-07_sin_tope | 30 | 367.8 | 1.83 | 514.2 | -250.6 | -20.32 | Bogotá → Neiva |
| 11001-41001 | GRU_ensamble_5 | 30 | 195.2 | 0.971 | 302.7 | -9.723 | -0.789 | Bogotá → Neiva |
| 11001-41001 | MLP_ensamble_5 | 30 | 453.9 | 2.258 | 619.7 | 425.7 | 34.53 | Bogotá → Neiva |
| 11001-50001 | A_naive_estacional | 30 | 486.8 | 1.94 | 651.6 | -355.2 | -21.29 | Bogotá → Villavicencio |
| 11001-50001 | B_promedio_4_semanas | 30 | 537.5 | 2.143 | 679.7 | -454.2 | -27.23 | Bogotá → Villavicencio |
| 11001-50001 | C_ridge_2021-07_con_tope | 30 | 355.3 | 1.416 | 420 | -8.814 | -0.528 | Bogotá → Villavicencio |
| 11001-50001 | C_ridge_2021-07_sin_tope | 30 | 355.3 | 1.416 | 420 | -8.814 | -0.528 | Bogotá → Villavicencio |
| 11001-50001 | GRU_ensamble_5 | 30 | 348 | 1.387 | 576.5 | 210.6 | 12.62 | Bogotá → Villavicencio |
| 11001-50001 | MLP_ensamble_5 | 30 | 777.3 | 3.099 | 1088 | 720.6 | 43.2 | Bogotá → Villavicencio |
| 11001-68001 | A_naive_estacional | 30 | 507.7 | 2.725 | 618.1 | -434.6 | -35.59 | Bogotá → Bucaramanga |
| 11001-68001 | B_promedio_4_semanas | 30 | 567.5 | 3.047 | 677.2 | -521.5 | -42.7 | Bogotá → Bucaramanga |
| 11001-68001 | C_ridge_2021-07_con_tope | 30 | 273.4 | 1.468 | 322.3 | -125.2 | -10.25 | Bogotá → Bucaramanga |
| 11001-68001 | C_ridge_2021-07_sin_tope | 30 | 286.3 | 1.537 | 346 | -112.3 | -9.196 | Bogotá → Bucaramanga |
| 11001-68001 | GRU_ensamble_5 | 30 | 267.2 | 1.435 | 352.2 | 2.401 | 0.197 | Bogotá → Bucaramanga |
| 11001-68001 | MLP_ensamble_5 | 30 | 414.6 | 2.226 | 586 | 288.7 | 23.64 | Bogotá → Bucaramanga |
| 11001-73001 | A_naive_estacional | 30 | 620.5 | 2.575 | 1113 | -548.5 | -38.91 | Bogotá → Ibagué |
| 11001-73001 | B_promedio_4_semanas | 30 | 656.7 | 2.725 | 1130 | -607.1 | -43.06 | Bogotá → Ibagué |
| 11001-73001 | C_ridge_2021-07_con_tope | 30 | 442.5 | 1.836 | 699.2 | -173.1 | -12.28 | Bogotá → Ibagué |
| 11001-73001 | C_ridge_2021-07_sin_tope | 30 | 442.5 | 1.836 | 699.2 | -173.1 | -12.28 | Bogotá → Ibagué |
| 11001-73001 | GRU_ensamble_5 | 30 | 309.9 | 1.286 | 478.9 | -12.96 | -0.919 | Bogotá → Ibagué |
| 11001-73001 | MLP_ensamble_5 | 30 | 372.9 | 1.547 | 509.5 | 298.4 | 21.17 | Bogotá → Ibagué |
| 13001-08001 | A_naive_estacional | 30 | 778 | 2.294 | 939.3 | -745.3 | -43.37 | Cartagena → Barranquilla |
| 13001-08001 | B_promedio_4_semanas | 30 | 616 | 1.817 | 732.2 | -431.3 | -25.1 | Cartagena → Barranquilla |
| 13001-08001 | C_ridge_2021-07_con_tope | 30 | 387.8 | 1.144 | 434.8 | -199.5 | -11.61 | Cartagena → Barranquilla |
| 13001-08001 | C_ridge_2021-07_sin_tope | 30 | 387.8 | 1.144 | 434.8 | -199.5 | -11.61 | Cartagena → Barranquilla |
| 13001-08001 | GRU_ensamble_5 | 30 | 532.6 | 1.57 | 614.1 | -442.4 | -25.74 | Cartagena → Barranquilla |
| 13001-08001 | MLP_ensamble_5 | 30 | 476.6 | 1.406 | 555.8 | -336.5 | -19.58 | Cartagena → Barranquilla |
| 15238-15759 | A_naive_estacional | 30 | 460.5 | 1.421 | 614.2 | 147.9 | 7.724 | Duitama → Sogamoso |
| 15238-15759 | B_promedio_4_semanas | 30 | 545.5 | 1.683 | 657.7 | -45.92 | -2.398 | Duitama → Sogamoso |
| 15238-15759 | C_ridge_2021-07_con_tope | 30 | 421.4 | 1.3 | 522.2 | -101.8 | -5.315 | Duitama → Sogamoso |
| 15238-15759 | C_ridge_2021-07_sin_tope | 30 | 421.4 | 1.3 | 522.2 | -101.8 | -5.315 | Duitama → Sogamoso |
| 15238-15759 | GRU_ensamble_5 | 30 | 425.6 | 1.313 | 557.2 | 215.4 | 11.25 | Duitama → Sogamoso |
| 15238-15759 | MLP_ensamble_5 | 30 | 366.4 | 1.13 | 491.7 | 86.69 | 4.526 | Duitama → Sogamoso |
| 15759-15238 | A_naive_estacional | 30 | 196.4 | 1.245 | 288.3 | -2.3 | -0.154 | Sogamoso → Duitama |
| 15759-15238 | B_promedio_4_semanas | 30 | 208.3 | 1.32 | 286.2 | -40.48 | -2.711 | Sogamoso → Duitama |
| 15759-15238 | C_ridge_2021-07_con_tope | 30 | 192.7 | 1.221 | 250.4 | -95.89 | -6.424 | Sogamoso → Duitama |
| 15759-15238 | C_ridge_2021-07_sin_tope | 30 | 192.7 | 1.221 | 250.4 | -95.89 | -6.424 | Sogamoso → Duitama |
| 15759-15238 | GRU_ensamble_5 | 30 | 212.8 | 1.348 | 318.5 | 111 | 7.436 | Sogamoso → Duitama |
| 15759-15238 | MLP_ensamble_5 | 30 | 190.7 | 1.208 | 300.6 | 52.09 | 3.49 | Sogamoso → Duitama |
| 25307-11001 | A_naive_estacional | 30 | 340.9 | 0.867 | 497 | -137.4 | -7.561 | Girardot → Bogotá |
| 25307-11001 | B_promedio_4_semanas | 30 | 416.3 | 1.059 | 536.5 | -177.1 | -9.747 | Girardot → Bogotá |
| 25307-11001 | C_ridge_2021-07_con_tope | 30 | 384.5 | 0.978 | 458.9 | 156.1 | 8.594 | Girardot → Bogotá |
| 25307-11001 | C_ridge_2021-07_sin_tope | 30 | 384.5 | 0.978 | 458.9 | 156.1 | 8.594 | Girardot → Bogotá |
| 25307-11001 | GRU_ensamble_5 | 30 | 497.6 | 1.265 | 719.5 | 326.3 | 17.96 | Girardot → Bogotá |
| 25307-11001 | MLP_ensamble_5 | 30 | 469.6 | 1.194 | 710.3 | 313.1 | 17.23 | Girardot → Bogotá |
| 41001-11001 | A_naive_estacional | 30 | 240.1 | 0.779 | 356.8 | 45.2 | 3.597 | Neiva → Bogotá |
| 41001-11001 | B_promedio_4_semanas | 30 | 255.9 | 0.83 | 355 | -79.31 | -6.311 | Neiva → Bogotá |
| 41001-11001 | C_ridge_2021-07_con_tope | 30 | 350.5 | 1.137 | 406.6 | 148 | 11.78 | Neiva → Bogotá |
| 41001-11001 | C_ridge_2021-07_sin_tope | 30 | 350.5 | 1.137 | 406.6 | 148 | 11.78 | Neiva → Bogotá |
| 41001-11001 | GRU_ensamble_5 | 30 | 505 | 1.639 | 698.6 | 386.8 | 30.78 | Neiva → Bogotá |
| 41001-11001 | MLP_ensamble_5 | 30 | 617.9 | 2.005 | 866.8 | 515.1 | 40.98 | Neiva → Bogotá |
| 50001-11001 | A_naive_estacional | 30 | 833.6 | 1.17 | 1014 | 326.8 | 11.09 | Villavicencio → Bogotá |
| 50001-11001 | B_promedio_4_semanas | 30 | 756.9 | 1.062 | 950.6 | -194.9 | -6.616 | Villavicencio → Bogotá |
| 50001-11001 | C_ridge_2021-07_con_tope | 30 | 742.6 | 1.042 | 956.3 | -492.9 | -16.73 | Villavicencio → Bogotá |
| 50001-11001 | C_ridge_2021-07_sin_tope | 30 | 742.6 | 1.042 | 956.3 | -492.9 | -16.73 | Villavicencio → Bogotá |
| 50001-11001 | GRU_ensamble_5 | 30 | 1411 | 1.98 | 1870 | 1150 | 39.04 | Villavicencio → Bogotá |
| 50001-11001 | MLP_ensamble_5 | 30 | 1301 | 1.826 | 1668 | 870.8 | 29.55 | Villavicencio → Bogotá |
| 63001-66001 | A_naive_estacional | 30 | 162.6 | 1.104 | 202.7 | -148.9 | -11.02 | Armenia → Pereira |
| 63001-66001 | B_promedio_4_semanas | 30 | 134.8 | 0.916 | 171.3 | -109.3 | -8.083 | Armenia → Pereira |
| 63001-66001 | C_ridge_2021-07_con_tope | 30 | 158 | 1.073 | 205.5 | 50.35 | 3.724 | Armenia → Pereira |
| 63001-66001 | C_ridge_2021-07_sin_tope | 30 | 158 | 1.073 | 205.5 | 50.35 | 3.724 | Armenia → Pereira |
| 63001-66001 | GRU_ensamble_5 | 30 | 174.1 | 1.182 | 214.8 | -6.711 | -0.496 | Armenia → Pereira |
| 63001-66001 | MLP_ensamble_5 | 30 | 270.8 | 1.839 | 350.7 | 171.6 | 12.69 | Armenia → Pereira |
| 66001-63001 | A_naive_estacional | 30 | 343.4 | 1.443 | 411.5 | -321.9 | -11.81 | Pereira → Armenia |
| 66001-63001 | B_promedio_4_semanas | 30 | 344.3 | 1.447 | 408.7 | -306.1 | -11.23 | Pereira → Armenia |
| 66001-63001 | C_ridge_2021-07_con_tope | 30 | 301.7 | 1.268 | 365.2 | -38.38 | -1.408 | Pereira → Armenia |
| 66001-63001 | C_ridge_2021-07_sin_tope | 30 | 301.7 | 1.268 | 365.2 | -38.38 | -1.408 | Pereira → Armenia |
| 66001-63001 | GRU_ensamble_5 | 30 | 270.1 | 1.135 | 356 | 29.39 | 1.078 | Pereira → Armenia |
| 66001-63001 | MLP_ensamble_5 | 30 | 364.1 | 1.53 | 486.3 | 169.5 | 6.216 | Pereira → Armenia |
| 68001-11001 | A_naive_estacional | 30 | 205.6 | 1.054 | 273.4 | -61.8 | -7.224 | Bucaramanga → Bogotá |
| 68001-11001 | B_promedio_4_semanas | 30 | 224.3 | 1.15 | 279 | -103.8 | -12.14 | Bucaramanga → Bogotá |
| 68001-11001 | C_ridge_2021-07_con_tope | 30 | 209.7 | 1.075 | 275.3 | -44 | -5.144 | Bucaramanga → Bogotá |
| 68001-11001 | C_ridge_2021-07_sin_tope | 30 | 224.9 | 1.153 | 330 | -28.82 | -3.368 | Bucaramanga → Bogotá |
| 68001-11001 | GRU_ensamble_5 | 30 | 267.3 | 1.37 | 372.9 | 222.9 | 26.05 | Bucaramanga → Bogotá |
| 68001-11001 | MLP_ensamble_5 | 30 | 246.7 | 1.265 | 364.9 | 180.1 | 21.06 | Bucaramanga → Bogotá |
| 73001-11001 | A_naive_estacional | 30 | 310.7 | 0.742 | 488.2 | 21.8 | 1.19 | Ibagué → Bogotá |
| 73001-11001 | B_promedio_4_semanas | 30 | 370.9 | 0.885 | 478.1 | -59.44 | -3.244 | Ibagué → Bogotá |
| 73001-11001 | C_ridge_2021-07_con_tope | 30 | 395.2 | 0.943 | 482.8 | 108.7 | 5.932 | Ibagué → Bogotá |
| 73001-11001 | C_ridge_2021-07_sin_tope | 30 | 395.2 | 0.943 | 482.8 | 108.7 | 5.932 | Ibagué → Bogotá |
| 73001-11001 | GRU_ensamble_5 | 30 | 657.2 | 1.569 | 917.7 | 557.8 | 30.44 | Ibagué → Bogotá |
| 73001-11001 | MLP_ensamble_5 | 30 | 419.1 | 1 | 619.1 | 253.5 | 13.83 | Ibagué → Bogotá |

## P90

| grupo | n | cobertura | perdida_cuantilica | p90_sobre_puntual |
|---|---|---|---|---|
| 1-7 | 112 | 0.938 | 70.71 | 1.381 |
| 8-14 | 112 | 0.973 | 98.7 | 1.528 |
| 15-30 | 256 | 0.973 | 188.9 | 1.469 |
| total | 480 | 0.965 | 140.3 | 1.465 |

| grupo | n | cobertura | perdida_cuantilica | p90_sobre_puntual |
|---|---|---|---|---|
| diciembre_normal | 160 | 0.944 | 77.36 | 1.415 |
| festivo_o_puente | 80 | 0.988 | 149.8 | 1.52 |
| navidad_y_31dic | 48 | 1 | 301.2 | 1.786 |
| temporada_fin_anio_otros | 192 | 0.964 | 148.5 | 1.389 |

| grupo | n | cobertura | perdida_cuantilica | p90_sobre_puntual | ruta_nombre |
|---|---|---|---|---|---|
| 08001-13001 | 30 | 1 | 164.9 | 1.206 | Barranquilla → Cartagena |
| 11001-25307 | 30 | 1 | 278.3 | 1.608 | Bogotá → Girardot |
| 11001-41001 | 30 | 1 | 122.2 | 1.48 | Bogotá → Neiva |
| 11001-50001 | 30 | 1 | 155 | 1.347 | Bogotá → Villavicencio |
| 11001-68001 | 30 | 0.933 | 86.3 | 1.351 | Bogotá → Bucaramanga |
| 11001-73001 | 30 | 1 | 92.39 | 1.366 | Bogotá → Ibagué |
| 13001-08001 | 30 | 0.7 | 107.9 | 1.464 | Cartagena → Barranquilla |
| 15238-15759 | 30 | 0.933 | 91.47 | 1.401 | Duitama → Sogamoso |
| 15759-15238 | 30 | 0.967 | 56.88 | 1.261 | Sogamoso → Duitama |
| 25307-11001 | 30 | 1 | 168.4 | 1.644 | Girardot → Bogotá |
| 41001-11001 | 30 | 1 | 212.6 | 1.909 | Neiva → Bogotá |
| 50001-11001 | 30 | 1 | 413.8 | 1.856 | Villavicencio → Bogotá |
| 63001-66001 | 30 | 0.967 | 40.46 | 1.116 | Armenia → Pereira |
| 66001-63001 | 30 | 0.933 | 53.72 | 1.107 | Pereira → Armenia |
| 68001-11001 | 30 | 1 | 62.33 | 1.428 | Bucaramanga → Bogotá |
| 73001-11001 | 30 | 1 | 138.1 | 1.541 | Ibagué → Bogotá |

## Semillas

| semilla | modelo | n | MAE | MASE | RMSE | sesgo | sesgo_pct |
|---|---|---|---|---|---|---|---|
| 0 | GRU_semilla | 480 | 438.4 | 1.445 | 682.1 | 128.7 | 7.856 |
| 0 | MLP_semilla | 480 | 548.4 | 1.929 | 893.3 | 372.5 | 22.74 |
| 1 | GRU_semilla | 480 | 450 | 1.436 | 751.1 | 156.1 | 9.531 |
| 1 | MLP_semilla | 480 | 603.3 | 2.151 | 899 | 449.7 | 27.46 |
| 2 | GRU_semilla | 480 | 413.7 | 1.374 | 641.5 | 144.6 | 8.83 |
| 2 | MLP_semilla | 480 | 599.8 | 2.128 | 911.8 | 392.3 | 23.95 |
| 3 | GRU_semilla | 480 | 547.5 | 1.745 | 884.6 | 392.2 | 23.95 |
| 3 | MLP_semilla | 480 | 488 | 1.684 | 729 | 286.8 | 17.51 |
| 4 | GRU_semilla | 480 | 413.6 | 1.367 | 673.5 | 156.2 | 9.537 |
| 4 | MLP_semilla | 480 | 659 | 2.267 | 1122 | 460.9 | 28.14 |
