# EDA — reporte generado automáticamente (Etapa 3)

Datos hasta 2023-12-01; prueba excluida.

## Validaciones

| validacion | resultado |
|---|---|
| último día usado < inicio de prueba | OK |
| 16 rutas presentes | OK |
| sin imputación: faltantes del panel = NaN en las series | OK |
| 7 figuras generadas | OK |

## Estadísticas por ruta

| ruta | dias_observados | dias_faltantes | dias_cero | media | desv | cv | min | p05 | mediana | p95 | max | despachos_dia_media | pas_por_desp_mediana | varianza_sobre_media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bogotá → Villavicencio | 1065 | 0 | 0 | 1010 | 492.4 | 0.49 | 126 | 386.2 | 984 | 1936 | 3724 | 109.6 | 8.72 | 240 |
| Villavicencio → Bogotá | 1061 | 4 | 4 | 2368 | 1156 | 0.49 | 0 | 720 | 2150 | 4445 | 6992 | 194 | 12.04 | 563.9 |
| Bogotá → Ibagué | 1065 | 0 | 0 | 821.6 | 424 | 0.52 | 23 | 452.2 | 724 | 1501 | 4950 | 118.6 | 6.23 | 218.8 |
| Ibagué → Bogotá | 1065 | 0 | 3 | 1630 | 648.3 | 0.4 | 0 | 815.6 | 1539 | 2752 | 5396 | 113.8 | 13.58 | 257.8 |
| Bogotá → Girardot | 1065 | 0 | 0 | 950.7 | 767.3 | 0.81 | 54 | 371.2 | 745 | 2009 | 8411 | 169.8 | 4.61 | 619.3 |
| Girardot → Bogotá | 1065 | 0 | 2 | 1538 | 735.9 | 0.48 | 0 | 684 | 1403 | 2828 | 5589 | 168.9 | 8.29 | 352.1 |
| Bogotá → Neiva | 1065 | 0 | 0 | 607.5 | 347.1 | 0.57 | 2 | 281 | 522 | 1241 | 3280 | 53.52 | 10.42 | 198.3 |
| Neiva → Bogotá | 1059 | 6 | 1 | 1017 | 523.4 | 0.51 | 0 | 450 | 911 | 1975 | 4822 | 59.44 | 16.29 | 269.3 |
| Bogotá → Bucaramanga | 1064 | 1 | 0 | 712.4 | 332.9 | 0.47 | 4 | 286.1 | 643 | 1374 | 2450 | 48.2 | 13.53 | 155.5 |
| Bucaramanga → Bogotá | 1025 | 40 | 3 | 739.3 | 297.4 | 0.4 | 0 | 298.8 | 714 | 1283 | 2069 | 53.3 | 13.11 | 119.7 |
| Pereira → Armenia | 1065 | 0 | 0 | 2118 | 517.6 | 0.24 | 250 | 1322 | 2099 | 2945 | 4352 | 175.9 | 12.03 | 126.5 |
| Armenia → Pereira | 1065 | 0 | 0 | 1149 | 266.6 | 0.23 | 210 | 785 | 1126 | 1620 | 2663 | 103 | 10.92 | 61.9 |
| Duitama → Sogamoso | 1064 | 1 | 7 | 1567 | 531.3 | 0.34 | 0 | 684 | 1552 | 2412 | 3074 | 191.3 | 8.17 | 180.2 |
| Sogamoso → Duitama | 1063 | 2 | 2 | 1150 | 298.9 | 0.26 | 0 | 683.2 | 1170 | 1596 | 2195 | 183.7 | 6.15 | 77.69 |
| Cartagena → Barranquilla | 1065 | 0 | 2 | 1304 | 504.6 | 0.39 | 0 | 560.6 | 1272 | 2141 | 4302 | 99.41 | 12.78 | 195.3 |
| Barranquilla → Cartagena | 1065 | 0 | 0 | 817.7 | 371.8 | 0.45 | 14 | 289 | 771 | 1521 | 2548 | 119.5 | 6.46 | 169 |

## Tendencia

| ruta | media_2021 | media_2022 | media_2023_ene_nov | crec_2022_vs_2021_pct | crec_2023_vs_2022_ene_nov_pct |
|---|---|---|---|---|---|
| Bogotá → Villavicencio | 610.7 | 1259 | 1173 | 106.2 | -2.8 |
| Villavicencio → Bogotá | 1604 | 2680 | 2863 | 67 | 9.8 |
| Bogotá → Ibagué | 752.7 | 910.9 | 798.2 | 21 | -8.3 |
| Ibagué → Bogotá | 1321 | 1870 | 1706 | 41.5 | -8.6 |
| Bogotá → Girardot | 743.7 | 1059 | 1057 | 42.4 | 4.2 |
| Girardot → Bogotá | 1148 | 1770 | 1710 | 54.2 | -3.4 |
| Bogotá → Neiva | 493.5 | 688.1 | 643 | 39.4 | -0.5 |
| Neiva → Bogotá | 759.6 | 1136 | 1163 | 49.6 | 3.1 |
| Bogotá → Bucaramanga | 549.5 | 840.2 | 749.1 | 52.9 | -5.1 |
| Bucaramanga → Bogotá | 547 | 876.7 | 804.8 | 60.3 | -7.2 |
| Pereira → Armenia | 1730 | 2292 | 2350 | 32.5 | 3.2 |
| Armenia → Pereira | 1016 | 1256 | 1176 | 23.6 | -5.2 |
| Duitama → Sogamoso | 1151 | 1782 | 1780 | 54.9 | -0.7 |
| Sogamoso → Duitama | 890.4 | 1228 | 1347 | 37.9 | 11.5 |
| Cartagena → Barranquilla | 1006 | 1441 | 1479 | 43.2 | 3.9 |
| Barranquilla → Cartagena | 644.5 | 967.4 | 843 | 50.1 | -13 |

## Índice por día de la semana

| ruta | lun | mar | mié | jue | vie | sáb | dom |
|---|---|---|---|---|---|---|---|
| Bogotá → Villavicencio | 0.99 | 0.97 | 0.93 | 0.92 | 1.18 | 1.12 | 0.89 |
| Villavicencio → Bogotá | 1.14 | 0.99 | 0.93 | 0.93 | 1.02 | 0.94 | 1.07 |
| Bogotá → Ibagué | 0.91 | 0.84 | 0.87 | 0.97 | 1.39 | 1.13 | 0.88 |
| Ibagué → Bogotá | 1.26 | 0.98 | 0.84 | 0.84 | 0.99 | 0.97 | 1.12 |
| Bogotá → Girardot | 0.77 | 0.74 | 0.75 | 0.87 | 1.41 | 1.61 | 0.85 |
| Girardot → Bogotá | 1.34 | 0.96 | 0.8 | 0.8 | 0.93 | 0.91 | 1.26 |
| Bogotá → Neiva | 0.9 | 0.87 | 0.92 | 0.97 | 1.33 | 1.14 | 0.87 |
| Neiva → Bogotá | 1.25 | 1.05 | 0.86 | 0.82 | 0.96 | 0.93 | 1.12 |
| Bogotá → Bucaramanga | 0.96 | 0.91 | 0.97 | 1.01 | 1.25 | 0.97 | 0.94 |
| Bucaramanga → Bogotá | 1.13 | 0.94 | 0.91 | 0.91 | 1.07 | 0.94 | 1.1 |
| Pereira → Armenia | 1.02 | 0.91 | 0.86 | 0.89 | 1.06 | 1.21 | 1.06 |
| Armenia → Pereira | 1.06 | 0.89 | 0.85 | 0.87 | 1.03 | 1.16 | 1.14 |
| Duitama → Sogamoso | 1.02 | 1.09 | 1.07 | 1.08 | 1.1 | 0.91 | 0.73 |
| Sogamoso → Duitama | 1.04 | 1.07 | 1.02 | 1.01 | 1.06 | 0.97 | 0.83 |
| Cartagena → Barranquilla | 1.15 | 0.95 | 0.86 | 0.87 | 1.03 | 1.2 | 0.96 |
| Barranquilla → Cartagena | 1.08 | 0.97 | 0.91 | 0.93 | 0.99 | 1.13 | 0.99 |

## Índice por mes

| ruta | ene | feb | mar | abr | may | jun | jul | ago | sep | oct | nov | dic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bogotá → Villavicencio | 1.06 | 0.83 | 0.94 | 1.04 | 1.02 | 0.98 | 1.02 | 0.85 | 0.83 | 1.07 | 1.04 | 1.45 |
| Villavicencio → Bogotá | 1.19 | 0.87 | 0.88 | 0.95 | 0.92 | 1 | 1.01 | 0.93 | 0.95 | 1.11 | 1.06 | 1.11 |
| Bogotá → Ibagué | 0.89 | 0.79 | 0.91 | 0.94 | 0.89 | 1.06 | 1.05 | 0.94 | 0.88 | 1.09 | 1.02 | 1.71 |
| Ibagué → Bogotá | 1.13 | 0.82 | 0.9 | 0.97 | 0.9 | 0.96 | 1.12 | 0.99 | 0.93 | 1.08 | 1.05 | 1.13 |
| Bogotá → Girardot | 0.99 | 0.69 | 0.85 | 0.92 | 0.8 | 1.09 | 1.19 | 1 | 0.85 | 1.14 | 0.98 | 1.56 |
| Girardot → Bogotá | 1.18 | 0.8 | 0.89 | 0.91 | 0.87 | 0.94 | 1.17 | 0.99 | 0.95 | 1.13 | 1.05 | 1.1 |
| Bogotá → Neiva | 0.92 | 0.71 | 0.89 | 1 | 0.83 | 1.15 | 1.02 | 0.92 | 0.85 | 1.08 | 1.02 | 1.78 |
| Neiva → Bogotá | 1.3 | 0.71 | 0.82 | 0.95 | 0.9 | 0.89 | 1.28 | 0.94 | 0.87 | 1.11 | 1.08 | 1.14 |
| Bogotá → Bucaramanga | 1 | 0.72 | 0.85 | 0.95 | 0.86 | 0.96 | 0.99 | 0.91 | 0.93 | 1.15 | 1.07 | 1.8 |
| Bucaramanga → Bogotá | 1.09 | 0.76 | 0.82 | 1 | 0.96 | 0.95 | 0.99 | 0.99 | 0.99 | 1.2 | 1.12 | 1.1 |
| Pereira → Armenia | 0.95 | 0.89 | 0.93 | 0.95 | 1.05 | 0.95 | 1.03 | 1.01 | 1 | 1.07 | 1.06 | 1.14 |
| Armenia → Pereira | 0.99 | 0.9 | 0.92 | 0.94 | 1 | 0.96 | 1.03 | 1 | 0.99 | 1.07 | 1.04 | 1.22 |
| Duitama → Sogamoso | 0.77 | 0.91 | 1.06 | 0.99 | 1.15 | 1.01 | 0.98 | 1.02 | 1.04 | 1.08 | 1.03 | 1.01 |
| Sogamoso → Duitama | 0.87 | 0.94 | 0.98 | 0.97 | 1.04 | 0.96 | 1 | 1 | 1.02 | 1.08 | 1.09 | 1.09 |
| Cartagena → Barranquilla | 1.01 | 0.9 | 0.97 | 0.94 | 0.91 | 0.94 | 1.05 | 1.02 | 0.98 | 1.06 | 1.03 | 1.22 |
| Barranquilla → Cartagena | 1.19 | 1.09 | 1.08 | 1.04 | 1.14 | 1 | 0.97 | 0.88 | 0.78 | 0.76 | 0.83 | 1.4 |

## Autocorrelación

| ruta | acf_1 | acf_2 | acf_7 | acf_14 | acf_21 | acf_28 | acf_91 | acf_182 | acf_364 | estabilidad_perfil_semanal |
|---|---|---|---|---|---|---|---|---|---|---|
| Bogotá → Villavicencio | 0.77 | 0.59 | 0.64 | 0.51 | 0.49 | 0.47 | 0.49 | 0.38 | 0.31 | 0.97 |
| Villavicencio → Bogotá | 0.7 | 0.6 | 0.6 | 0.46 | 0.43 | 0.43 | 0.36 | 0.31 | 0.13 | 0.95 |
| Bogotá → Ibagué | 0.65 | 0.29 | 0.42 | 0.25 | 0.2 | 0.18 | 0.2 | 0.34 | 0.57 | 0.99 |
| Ibagué → Bogotá | 0.62 | 0.37 | 0.44 | 0.34 | 0.29 | 0.27 | 0.33 | 0.38 | 0.39 | 0.99 |
| Bogotá → Girardot | 0.56 | 0.19 | 0.38 | 0.26 | 0.22 | 0.21 | 0.25 | 0.35 | 0.61 | 1 |
| Girardot → Bogotá | 0.6 | 0.34 | 0.51 | 0.42 | 0.36 | 0.34 | 0.38 | 0.45 | 0.54 | 0.99 |
| Bogotá → Neiva | 0.72 | 0.42 | 0.46 | 0.27 | 0.19 | 0.17 | 0.21 | 0.43 | 0.58 | 0.99 |
| Neiva → Bogotá | 0.71 | 0.47 | 0.4 | 0.27 | 0.24 | 0.2 | 0.29 | 0.45 | 0.6 | 1 |
| Bogotá → Bucaramanga | 0.75 | 0.58 | 0.63 | 0.5 | 0.41 | 0.36 | 0.33 | 0.24 | 0.46 | 0.97 |
| Bucaramanga → Bogotá | 0.65 | 0.54 | 0.5 | 0.43 | 0.41 | 0.4 | 0.41 | 0.2 | 0.26 | 0.98 |
| Pereira → Armenia | 0.74 | 0.53 | 0.77 | 0.7 | 0.67 | 0.65 | 0.61 | 0.55 | 0.47 | 1 |
| Armenia → Pereira | 0.66 | 0.39 | 0.68 | 0.61 | 0.58 | 0.57 | 0.49 | 0.47 | 0.43 | 0.99 |
| Duitama → Sogamoso | 0.55 | 0.38 | 0.61 | 0.53 | 0.53 | 0.5 | 0.49 | 0.35 | 0.19 | 0.97 |
| Sogamoso → Duitama | 0.64 | 0.5 | 0.66 | 0.6 | 0.61 | 0.56 | 0.54 | 0.47 | 0.41 | 0.99 |
| Cartagena → Barranquilla | 0.57 | 0.42 | 0.49 | 0.43 | 0.42 | 0.42 | 0.34 | 0.27 | 0.24 | 0.97 |
| Barranquilla → Cartagena | 0.65 | 0.54 | 0.59 | 0.48 | 0.35 | 0.2 | 0 | 0.08 | -0.02 | 0.95 |

## Días atípicos de calendario (ratio frente a mediana móvil 28 d)

| fecha | Bogotá → Villavicencio | Villavicencio → Bogotá | Bogotá → Ibagué | Ibagué → Bogotá | Bogotá → Girardot | Girardot → Bogotá | Bogotá → Neiva | Neiva → Bogotá | Bogotá → Bucaramanga | Bucaramanga → Bogotá | Pereira → Armenia | Armenia → Pereira | Duitama → Sogamoso | Sogamoso → Duitama | Cartagena → Barranquilla | Barranquilla → Cartagena |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021-04-02 | 0.53 | 0.34 | 0.53 | 0.5 | 1.08 | 0.86 | 0.7 | 0.53 | 0.34 | 0.55 | 0.86 | 0.96 | 0.08 | 0.07 | 0.32 | 0.41 |
| 2021-05-02 | 0.8 | 0.75 | 0.97 | 1.21 | 0.65 | 1.11 | 0.81 | 1.16 | 0.71 | 1.15 | 0.24 | 0.46 | 0.02 | 0.04 | 0.34 | 0.42 |
| 2021-05-05 | 0.69 | 0.28 | 0.05 | 0.09 | 0.23 | 0.25 | 0.1 |  |  |  | 0.28 | 0.3 |  |  | 0.58 | 0.69 |
| 2021-05-06 | 0.86 | 0.82 | 0.36 | 0.17 | 0.42 | 0.33 | 0.05 |  | 0.29 | 0.13 | 0.43 | 0.49 | 0.02 | 0.03 | 0.82 | 0.8 |
| 2021-12-25 | 0.33 | 0.51 | 0.5 | 0.4 | 0.66 | 0.49 | 0.44 | 0.41 | 0.71 | 0.65 | 0.86 | 0.86 | 0.21 | 0.28 | 0.35 | 0.32 |
| 2022-01-01 | 0.47 | 0.47 | 0.36 | 0.38 | 1.61 | 0.67 | 0.4 | 0.37 | 0.41 |  | 0.77 | 0.82 | 0.09 | 0.17 | 0.24 | 0.38 |
| 2022-04-15 | 0.69 | 0.9 | 0.62 | 0.52 | 1.33 | 0.96 | 0.66 | 0.61 | 0.68 | 0.71 | 0.91 | 1.04 | 0.03 | 0.04 | 0.48 | 0.61 |
| 2023-01-01 | 0.39 | 0.72 | 0.37 | 0.76 | 0.79 | 1.44 | 0.25 | 0.6 | 0.4 | 0.86 | 0.91 | 1.03 | 0.3 | 0.29 | 0.25 | 0.52 |
| 2023-04-07 | 0.59 | 0.43 | 0.53 | 0.48 | 1.36 | 0.8 | 0.5 | 0.48 | 0.49 | 0.62 | 0.89 | 0.86 | 0.05 | 0.06 | 0.41 | 0.37 |

## Días anómalos para revisión

| ruta | fecha | dia | pasajeros | mediana_movil | ratio |
|---|---|---|---|---|---|
| Bogotá → Villavicencio | 2021-01-01 | vie | 204 | 649 | 0.31 |
| Bogotá → Villavicencio | 2021-03-20 | sáb | 1130 | 559.5 | 2.02 |
| Bogotá → Villavicencio | 2021-03-31 | mié | 1969 | 591.5 | 3.33 |
| Bogotá → Villavicencio | 2021-04-01 | jue | 1223 | 603 | 2.03 |
| Bogotá → Villavicencio | 2021-04-10 | sáb | 133 | 574 | 0.23 |
| Bogotá → Villavicencio | 2021-04-11 | dom | 206 | 558 | 0.37 |
| Bogotá → Villavicencio | 2021-04-18 | dom | 175 | 471.5 | 0.37 |
| Bogotá → Villavicencio | 2021-04-22 | jue | 609 | 270 | 2.26 |
| Bogotá → Villavicencio | 2021-04-26 | lun | 505 | 212 | 2.38 |
| Bogotá → Villavicencio | 2021-04-27 | mar | 576 | 198 | 2.91 |
| Bogotá → Villavicencio | 2021-07-03 | sáb | 1297 | 524.5 | 2.47 |
| Bogotá → Villavicencio | 2021-08-14 | sáb | 1172 | 512.5 | 2.29 |
| Bogotá → Villavicencio | 2021-10-16 | sáb | 1710 | 729 | 2.35 |
| Bogotá → Villavicencio | 2021-11-13 | sáb | 1552 | 683 | 2.27 |
| Bogotá → Villavicencio | 2021-12-25 | sáb | 409 | 1222 | 0.33 |
| Bogotá → Villavicencio | 2021-12-29 | mié | 2795 | 1258 | 2.22 |
| Bogotá → Villavicencio | 2021-12-30 | jue | 2838 | 1258 | 2.26 |
| Bogotá → Villavicencio | 2022-03-18 | vie | 2023 | 997.5 | 2.03 |
| Bogotá → Villavicencio | 2022-03-19 | sáb | 2370 | 997.5 | 2.38 |
| Bogotá → Villavicencio | 2022-04-09 | sáb | 2522 | 1056 | 2.39 |
| Bogotá → Villavicencio | 2022-04-13 | mié | 3197 | 1084 | 2.95 |
| Bogotá → Villavicencio | 2022-04-14 | jue | 2292 | 1084 | 2.12 |
| Bogotá → Villavicencio | 2022-06-25 | sáb | 2662 | 1280 | 2.08 |
| Bogotá → Villavicencio | 2022-07-02 | sáb | 3107 | 1360 | 2.29 |
| Bogotá → Villavicencio | 2022-08-13 | sáb | 3038 | 1140 | 2.66 |
| Bogotá → Villavicencio | 2022-10-14 | vie | 2898 | 1356 | 2.14 |
| Bogotá → Villavicencio | 2022-10-15 | sáb | 3069 | 1334 | 2.3 |
| Bogotá → Villavicencio | 2022-12-25 | dom | 611 | 1874 | 0.33 |
| Bogotá → Villavicencio | 2023-01-01 | dom | 729 | 1880 | 0.39 |
| Bogotá → Villavicencio | 2023-04-05 | mié | 3260 | 1095 | 2.98 |
| Bogotá → Villavicencio | 2023-04-28 | vie | 2124 | 1044 | 2.03 |
| Bogotá → Villavicencio | 2023-05-19 | vie | 2018 | 999.5 | 2.02 |
| Bogotá → Villavicencio | 2023-06-17 | sáb | 2892 | 1234 | 2.34 |
| Bogotá → Villavicencio | 2023-10-13 | vie | 2381 | 991.5 | 2.4 |
| Bogotá → Villavicencio | 2023-10-14 | sáb | 2064 | 991.5 | 2.08 |
| Villavicencio → Bogotá | 2021-01-01 | vie | 357 | 1902 | 0.19 |
| Villavicencio → Bogotá | 2021-04-02 | vie | 552 | 1628 | 0.34 |
| Villavicencio → Bogotá | 2021-04-11 | dom | 346 | 1368 | 0.25 |
| Villavicencio → Bogotá | 2021-05-05 | mié | 169 | 598 | 0.28 |
| Villavicencio → Bogotá | 2021-05-12 | mié | 219 | 553 | 0.4 |
| Villavicencio → Bogotá | 2021-08-12 | jue | 415 | 1414 | 0.29 |
| Villavicencio → Bogotá | 2021-08-13 | vie | 3127 | 1424 | 2.2 |
| Villavicencio → Bogotá | 2021-08-16 | lun | 4207 | 1434 | 2.93 |
| Villavicencio → Bogotá | 2021-08-20 | vie | 3279 | 1517 | 2.16 |
| Villavicencio → Bogotá | 2021-09-05 | dom | 3542 | 1601 | 2.21 |
| Villavicencio → Bogotá | 2021-09-13 | lun | 3629 | 1632 | 2.22 |
| Villavicencio → Bogotá | 2021-09-19 | dom | 3507 | 1538 | 2.28 |
| Villavicencio → Bogotá | 2021-09-25 | sáb | 617 | 1546 | 0.4 |
| Villavicencio → Bogotá | 2021-09-26 | dom | 4339 | 1546 | 2.81 |
| Villavicencio → Bogotá | 2021-10-18 | lun | 4036 | 1581 | 2.55 |
| Villavicencio → Bogotá | 2021-11-01 | lun | 3102 | 1476 | 2.1 |
| Villavicencio → Bogotá | 2021-11-15 | lun | 3708 | 1552 | 2.39 |
| Villavicencio → Bogotá | 2021-11-26 | vie | 454 | 1832 | 0.25 |
| Villavicencio → Bogotá | 2021-12-19 | dom | 3 | 2108 | 0 |
| Villavicencio → Bogotá | 2021-12-20 | lun | 0 | 2108 | 0 |
| Villavicencio → Bogotá | 2021-12-21 | mar | 0 | 2108 | 0 |
| Villavicencio → Bogotá | 2021-12-22 | mié | 2 | 2134 | 0 |
| Villavicencio → Bogotá | 2022-03-13 | dom | 488 | 1318 | 0.37 |
| Villavicencio → Bogotá | 2022-03-14 | lun | 1 | 1276 | 0 |
| Villavicencio → Bogotá | 2022-03-15 | mar | 0 | 881.5 | 0 |
| Villavicencio → Bogotá | 2022-03-16 | mié | 1 | 556 | 0 |
| Villavicencio → Bogotá | 2022-03-20 | dom | 1 | 556 | 0 |
| Villavicencio → Bogotá | 2022-03-22 | mar | 1 | 556 | 0 |
| Villavicencio → Bogotá | 2022-03-23 | mié | 0 | 556 | 0 |
| Villavicencio → Bogotá | 2022-03-24 | jue | 2 | 556 | 0 |
| Villavicencio → Bogotá | 2022-03-25 | vie | 2 | 556 | 0 |
| Villavicencio → Bogotá | 2022-03-26 | sáb | 3 | 556 | 0.01 |
| Villavicencio → Bogotá | 2022-03-27 | dom | 7 | 556 | 0.01 |
| Villavicencio → Bogotá | 2022-03-28 | lun | 32 | 926 | 0.03 |
| Villavicencio → Bogotá | 2022-04-16 | sáb | 4780 | 1704 | 2.8 |
| Villavicencio → Bogotá | 2022-04-17 | dom | 5138 | 1794 | 2.86 |
| Villavicencio → Bogotá | 2022-04-18 | lun | 4736 | 1794 | 2.64 |
| Villavicencio → Bogotá | 2022-06-19 | dom | 987 | 2914 | 0.34 |
| Villavicencio → Bogotá | 2022-07-05 | mar | 6992 | 3442 | 2.03 |
| Villavicencio → Bogotá | 2023-06-24 | sáb | 1372 | 3546 | 0.39 |
| Villavicencio → Bogotá | 2023-07-18 | mar | 434 | 1694 | 0.26 |
| Villavicencio → Bogotá | 2023-08-07 | lun | 3166 | 1468 | 2.16 |
| Villavicencio → Bogotá | 2023-08-18 | vie | 502 | 1416 | 0.35 |
| Villavicencio → Bogotá | 2023-10-28 | sáb | 949 | 2775 | 0.34 |
| Bogotá → Ibagué | 2021-03-31 | mié | 1839 | 673.5 | 2.73 |

## Faltantes y ceros

| ruta | cero_observado | sin_cobertura_terminal | sin_registro_terminal_activa |
|---|---|---|---|
| Bogotá → Villavicencio | 0 | 0 | 0 |
| Villavicencio → Bogotá | 4 | 3 | 1 |
| Bogotá → Ibagué | 0 | 0 | 0 |
| Ibagué → Bogotá | 3 | 0 | 0 |
| Bogotá → Girardot | 0 | 0 | 0 |
| Girardot → Bogotá | 2 | 0 | 0 |
| Bogotá → Neiva | 0 | 0 | 0 |
| Neiva → Bogotá | 1 | 0 | 6 |
| Bogotá → Bucaramanga | 0 | 0 | 1 |
| Bucaramanga → Bogotá | 3 | 0 | 40 |
| Pereira → Armenia | 0 | 0 | 0 |
| Armenia → Pereira | 0 | 0 | 0 |
| Duitama → Sogamoso | 7 | 0 | 1 |
| Sogamoso → Duitama | 2 | 1 | 1 |
| Cartagena → Barranquilla | 2 | 0 | 0 |
| Barranquilla → Cartagena | 0 | 0 | 0 |

## Villavicencio → Bogotá

| mes | filas_dia | despachos_dia | pasajeros_dia | pas_por_desp | filas_dia_otras_rutas | pasajeros_otras_rutas |
|---|---|---|---|---|---|---|
| 2023-06 | 189 | 215 | 2976 | 13.8 | 466.6 | 101,462 |
| 2023-07 | 131.2 | 154.7 | 2682 | 17.3 | 484.6 | 112,020 |
| 2023-08 | 87 | 97.1 | 1759 | 18.1 | 515 | 98,032 |
| 2023-09 | 110.4 | 124.1 | 1869 | 15.1 | 522.7 | 101,496 |
| 2023-10 | 183.2 | 189.3 | 2938 | 15.5 | 539.1 | 105,464 |

## Bucaramanga → Bogotá: faltantes

| fecha | estado_dia | dia | filas_otras_rutas_mismo_origen | filas_otras_rutas_mediana |
|---|---|---|---|---|
| 2021-05-05 | sin_registro_terminal_activa | mié | 109 | 461 |
| 2021-06-02 | sin_registro_terminal_activa | mié | 0 | 461 |
| 2021-06-03 | sin_registro_terminal_activa | jue | 0 | 461 |
| 2021-08-18 | sin_registro_terminal_activa | mié | 0 | 461 |
| 2021-12-05 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2022-01-01 | sin_registro_terminal_activa | sáb | 1 | 461 |
| 2022-02-16 | sin_registro_terminal_activa | mié | 0 | 461 |
| 2022-07-14 | sin_registro_terminal_activa | jue | 2 | 461 |
| 2022-07-15 | sin_registro_terminal_activa | vie | 0 | 461 |
| 2022-07-16 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2022-07-17 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2022-07-18 | sin_registro_terminal_activa | lun | 0 | 461 |
| 2022-07-19 | sin_registro_terminal_activa | mar | 0 | 461 |
| 2022-07-21 | sin_registro_terminal_activa | jue | 0 | 461 |
| 2022-07-22 | sin_registro_terminal_activa | vie | 0 | 461 |
| 2022-07-23 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2022-07-24 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2023-01-04 | sin_registro_terminal_activa | mié | 0 | 461 |
| 2023-01-06 | sin_registro_terminal_activa | vie | 0 | 461 |
| 2023-01-07 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2023-01-08 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2023-01-09 | sin_registro_terminal_activa | lun | 0 | 461 |
| 2023-03-02 | sin_registro_terminal_activa | jue | 1 | 461 |
| 2023-03-03 | sin_registro_terminal_activa | vie | 0 | 461 |
| 2023-03-04 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2023-03-05 | sin_registro_terminal_activa | dom | 2 | 461 |
| 2023-03-06 | sin_registro_terminal_activa | lun | 0 | 461 |
| 2023-03-08 | sin_registro_terminal_activa | mié | 0 | 461 |
| 2023-03-10 | sin_registro_terminal_activa | vie | 0 | 461 |
| 2023-03-11 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2023-03-12 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2023-03-13 | sin_registro_terminal_activa | lun | 0 | 461 |
| 2023-08-26 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2023-08-27 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2023-09-02 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2023-09-03 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2023-09-16 | sin_registro_terminal_activa | sáb | 0 | 461 |
| 2023-09-17 | sin_registro_terminal_activa | dom | 0 | 461 |
| 2023-09-19 | sin_registro_terminal_activa | mar | 0 | 461 |
| 2023-09-30 | sin_registro_terminal_activa | sáb | 0 | 461 |

## Duitama → Sogamoso: duplicados

| mes | con_dup | sin_dup | reduccion_pct |
|---|---|---|---|
| 2021-01 | 24,618 | 17,410 | 29.3 |
| 2021-02 | 28,814 | 19,575 | 32.1 |
| 2021-03 | 41,714 | 25,779 | 38.2 |
| 2021-04 | 34,470 | 21,290 | 38.2 |
| 2021-05 | 17,842 | 10,634 | 40.4 |
| 2021-06 | 31,805 | 18,334 | 42.4 |
| 2021-07 | 35,984 | 20,303 | 43.6 |
| 2021-08 | 39,922 | 22,477 | 43.7 |
| 2021-09 | 32,766 | 18,492 | 43.6 |
| 2021-10 | 41,691 | 24,542 | 41.1 |
| 2021-11 | 41,954 | 25,158 | 40 |
| 2021-12 | 47,347 | 26,941 | 43.1 |
| 2022-01 | 42,273 | 23,604 | 44.2 |
| 2022-02 | 48,680 | 22,527 | 53.7 |
| 2022-03 | 56,467 | 24,718 | 56.2 |
| 2022-04 | 52,383 | 23,920 | 54.3 |
| 2022-05 | 58,487 | 26,716 | 54.3 |
| 2022-06 | 57,860 | 26,114 | 54.9 |
| 2022-07 | 54,368 | 26,649 | 51 |
| 2022-08 | 57,715 | 29,398 | 49.1 |
| 2022-09 | 60,014 | 28,370 | 52.7 |
| 2022-10 | 61,145 | 27,082 | 55.7 |
| 2022-11 | 49,479 | 22,498 | 54.5 |
| 2022-12 | 51,640 | 28,523 | 44.8 |
| 2023-01 | 47,012 | 25,192 | 46.4 |
| 2023-02 | 44,429 | 22,594 | 49.1 |
| 2023-03 | 59,144 | 25,350 | 57.1 |
| 2023-04 | 55,885 | 23,768 | 57.5 |
| 2023-05 | 54,962 | 24,121 | 56.1 |
| 2023-06 | 54,781 | 22,457 | 59 |
| 2023-07 | 55,381 | 24,151 | 56.4 |
| 2023-08 | 54,170 | 22,886 | 57.8 |
| 2023-09 | 56,177 | 23,993 | 57.3 |
| 2023-10 | 56,928 | 19,617 | 65.5 |
| 2023-11 | 55,704 | 18,295 | 67.2 |
| 2023-12 | 2855 | 1062 | 62.8 |

Perfil semanal con y sin duplicados:

| dia | con_dup | sin_dup |
|---|---|---|
| lun | 1.02 | 1.019 |
| mar | 1.092 | 1.06 |
| mié | 1.073 | 1.043 |
| jue | 1.079 | 1.079 |
| vie | 1.1 | 1.083 |
| sáb | 0.911 | 0.937 |
| dom | 0.726 | 0.779 |

## Sensibilidad a duplicados (16 rutas)

| ruta | reduccion_total_pct | corr_diaria | cv_ratio_diario | corr_perfil_semanal | reduccion_min_mensual_pct | reduccion_max_mensual_pct |
|---|---|---|---|---|---|---|
| Bogotá → Villavicencio | 5.026 | 0.995 | 0.03 | 0.999 | 2.041 | 7.779 |
| Villavicencio → Bogotá | 25.42 | 0.921 | 0.203 | 0.988 | 6.79 | 46.02 |
| Bogotá → Ibagué | 3.514 | 0.998 | 0.021 | 1 | 2.174 | 6.046 |
| Ibagué → Bogotá | 5.883 | 0.993 | 0.036 | 0.999 | 3.282 | 8.831 |
| Bogotá → Girardot | 7.138 | 0.998 | 0.026 | 1 | 5.26 | 8.964 |
| Girardot → Bogotá | 12.84 | 0.993 | 0.05 | 0.999 | 8.17 | 19.01 |
| Bogotá → Neiva | 2.016 | 0.999 | 0.021 | 1 | 0.652 | 3.977 |
| Neiva → Bogotá | 1.984 | 0.998 | 0.022 | 1 | 0.572 | 4.243 |
| Bogotá → Bucaramanga | 4.144 | 0.996 | 0.035 | 1 | 1.619 | 5.926 |
| Bucaramanga → Bogotá | 2.766 | 0.997 | 0.029 | 1 | 0.962 | 4.128 |
| Pereira → Armenia | 28.95 | 0.862 | 0.113 | 0.972 | 21.32 | 38.46 |
| Armenia → Pereira | 16.09 | 0.881 | 0.091 | 0.966 | 11.04 | 22.47 |
| Duitama → Sogamoso | 51.13 | 0.693 | 0.277 | 0.995 | 29.28 | 67.16 |
| Sogamoso → Duitama | 17.23 | 0.934 | 0.084 | 0.997 | 11.95 | 30.29 |
| Cartagena → Barranquilla | 16.08 | 0.968 | 0.092 | 0.999 | 9.333 | 30.86 |
| Barranquilla → Cartagena | 26.93 | 0.875 | 0.179 | 0.99 | 9.027 | 43.9 |
