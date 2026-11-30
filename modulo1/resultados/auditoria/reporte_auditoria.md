# Reporte de auditoría generado automáticamente (Etapa 1)

Generado por `python run.py auditoria`. Fuente: `data\raw\Operación_de_pasajeros_y_despacho_de_vehículos_en_la_modalidad_de_transporte_de_pasajeros_por_carretera_20261126.csv`. Todas las cifras de este archivo se recalculan en cada ejecución.

## 1. Inspección

- Filas leídas: **49,202,812**; columnas: **10**; saltos de línea en el archivo: 49,202,813 (filas + encabezado = 49,202,813).
- Líneas malformadas (número de campos incorrecto): 0.
- Valores numéricos no interpretables como entero: DESPACHOS 0, PASAJEROS 0.
- Memoria estimada del dataset completo en pandas: como texto ≈ 28.3 GB; con tipos recomendados ≈ 0.84 GB; arreglos codificados de esta auditoría = 0.98 GB.

| columna | tipo_inferido_por_pandas | tipo_recomendado | faltantes | espacios_extremos | valores_unicos | ejemplo |
|---|---|---|---|---|---|---|
| TERMINAL | str | category (52 valores de texto) | 0 | 0 | 52 | T.T. DE CALI |
| CLASE_VEHICULO | str | category | 0 | 0 | 6 | BUSETA |
| NIVEL_SERVICIO | str | category | 0 | 0 | 3 | BASICO |
| MUNICIPIO_ORIGEN_RUTA | int64 | str de 5 caracteres o category (conserva ceros iniciales) | 0 | 0 | 369 | 76001 |
| MUNICIPIO_DESTINO_RUTA | int64 | str de 5 caracteres o category (conserva ceros iniciales) | 0 | 0 | 839 | 76306 |
| FECHA_DESPACHO | str | datetime64 (fecha) tras validar el formato | 0 | 0 | 2074 | 2022 Jun 14 12:00:00 AM |
| HORA_DESPACHO | int64 | int8 (0–23) tras validar | 0 | 0 | 24 | 13 |
| TIPO_DESPACHO | str | category | 0 | 0 | 2 | ORIGEN |
| DESPACHOS | int64 | int16 | 0 | 0 | 20 | 1 |
| PASAJEROS | int64 | int16 | 0 | 0 | 264 | 4 |

Ejemplos (primeras 5 filas del CSV):

| TERMINAL | CLASE_VEHICULO | NIVEL_SERVICIO | MUNICIPIO_ORIGEN_RUTA | MUNICIPIO_DESTINO_RUTA | FECHA_DESPACHO | HORA_DESPACHO | TIPO_DESPACHO | DESPACHOS | PASAJEROS |
|---|---|---|---|---|---|---|---|---|---|
| T.T. DE CALI | BUSETA | BASICO | 76001 | 76306 | 2022 Jun 14 12:00:00 AM | 13 | ORIGEN | 1 | 4 |
| T.T. DE TULÚA | BUS | BASICO | 76834 | 76001 | 2022 Jan 29 12:00:00 AM | 14 | ORIGEN | 1 | 14 |
| T.T. DE TULÚA | BUSETA | BASICO | 76834 | 76111 | 2022 Sep 19 12:00:00 AM | 06 | ORIGEN | 1 | 12 |
| T.T. DE DUITAMA | BUS | LUJO | 15759 | 11001 | 2022 Jun 28 12:00:00 AM | 12 | TRANSITO | 1 | 19 |
| T.T. DE CALI | BUS | LUJO | 76001 | 54001 | 2022 Mar 21 12:00:00 AM | 06 | ORIGEN | 1 | 8 |

## 2. Estadísticas descriptivas

Estadísticas exactas (calculadas desde la tabla de frecuencias completa):

| variable | n | min | max | media | desv_estandar | mediana | p1 | p5 | p10 | p25 | p50 | p75 | p90 | p95 | p99 | p99.9 | p99.99 | ceros | negativos | valla_iqr_1.5 | valla_iqr_3 | sobre_valla_1.5 | sobre_valla_3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DESPACHOS | 49,202,812 | 1 | 20 | 1.033 | 0.229 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 2 | 4 | 6 | 0 | 0 | 1 | 1 | 1,341,950 | 1,341,950 |
| PASAJEROS | 49,202,812 | 0 | 640 | 8.546 | 8.501 | 7 | 0 | 0 | 0 | 3 | 7 | 12 | 19 | 25 | 39 | 56 | 108 | 6,576,784 | 0 | 25.5 | 39 | 2,198,117 | 476,277 |

Por clase de vehículo (pasajeros por despacho = PASAJEROS / DESPACHOS de cada fila):

| clase | filas | pasajeros | despachos | pas_por_despacho | pct_filas_cero | p50_pas_desp | p99_pas_desp | p99.9_pas_desp | max_pas_desp | filas_sobre_p99.9_clase |
|---|---|---|---|---|---|---|---|---|---|---|
| BUS | 17,791,956 | 204,027,774 | 18,283,007 | 11.16 | 13 | 8 | 42 | 53 | 70 | 16,072 |
| MICROBUS | 17,751,532 | 136,843,693 | 18,387,545 | 7.44 | 13.18 | 6 | 19 | 19 | 23 | 11,996 |
| BUSETA | 5,568,838 | 37,969,426 | 5,706,638 | 6.65 | 18.96 | 5 | 25 | 31 | 36 | 5540 |
| CAMIONETA | 5,542,894 | 30,730,171 | 5,748,514 | 5.35 | 10.89 | 6 | 9 | 11 | 12 | 3502 |
| AUTOMOVIL | 1,680,520 | 5,320,277 | 1,782,048 | 2.99 | 10.33 | 4 | 5 | 8 | 10 | 777 |
| CAMPERO | 867,072 | 5,603,438 | 931,348 | 6.02 | 10.54 | 8 | 10 | 11 | 12 | 795 |

Por nivel de servicio:

| nivel | filas | pas_por_despacho |
|---|---|---|
| BASICO | 18,554,259 | 8.99 |
| LUJO | 30,643,075 | 7.83 |
| PREFERENCIAL DE LUJO | 5478 | 22.29 |

Filas con más pasajeros por despacho (top 10; las 30 están en `02_extremos_pasajeros_por_despacho.csv`):

| TERMINAL | CLASE_VEHICULO | NIVEL_SERVICIO | MUNICIPIO_ORIGEN_RUTA | MUNICIPIO_DESTINO_RUTA | FECHA_DESPACHO | HORA_DESPACHO | TIPO_DESPACHO | DESPACHOS | PASAJEROS | pas_por_despacho |
|---|---|---|---|---|---|---|---|---|---|---|
| T.T. DE CALI | BUS | LUJO | 76001 | 11001 | 2022 Feb 13 12:00:00 AM | 21 | ORIGEN | 1 | 70 | 70 |
| T.T. DE PASTO | BUS | LUJO | 52001 | 11001 | 2022 Oct 29 12:00:00 AM | 22 | ORIGEN | 1 | 70 | 70 |
| T.T. DE IPIALES | BUS | PREFERENCIAL DE LUJO | 52356 | 76001 | 2023 Nov 24 12:00:00 AM | 19 | ORIGEN | 1 | 70 | 70 |
| T.T. DE CALI | BUS | LUJO | 76001 | 23570 | 2021 Nov 04 12:00:00 AM | 20 | ORIGEN | 1 | 70 | 70 |
| T.T. DE IPIALES | BUS | PREFERENCIAL DE LUJO | 52356 | 76001 | 2023 Aug 05 12:00:00 AM | 21 | ORIGEN | 1 | 70 | 70 |
| T.T. DE IPIALES | BUS | PREFERENCIAL DE LUJO | 52356 | 76001 | 2023 Dec 10 12:00:00 AM | 20 | ORIGEN | 1 | 70 | 70 |
| T.T. DE IPIALES | BUS | PREFERENCIAL DE LUJO | 52356 | 76001 | 2023 Jul 15 12:00:00 AM | 19 | ORIGEN | 1 | 70 | 70 |
| T.T. DE IPIALES | BUS | PREFERENCIAL DE LUJO | 52356 | 76001 | 2023 Aug 07 12:00:00 AM | 23 | ORIGEN | 1 | 70 | 70 |
| T.T. DE IPIALES | BUS | PREFERENCIAL DE LUJO | 52356 | 76001 | 2023 Dec 20 12:00:00 AM | 20 | ORIGEN | 1 | 70 | 70 |
| T.T. DE IPIALES | BUS | PREFERENCIAL DE LUJO | 52356 | 76001 | 2023 Dec 18 12:00:00 AM | 21 | ORIGEN | 1 | 70 | 70 |

## 3. Duplicados

- Filas excedentes (idénticas a otra en las 10 columnas): **9,452,088 (19.21 %)**, en 5,229,454 grupos; máximo 79 filas idénticas.
- Pasajeros en filas excedentes: 58,317,646 de 420,494,779 (13.87 %). Despachos: 9,584,710 de 50,839,100.
- % excedentes cuando PASAJEROS = 0: 35.04 %; cuando PASAJEROS > 0: 16.77 %.
- Subconjunto sin DESPACHOS ni PASAJEROS: {'grupos': 26551235, 'grupos_con_2_o_mas_filas': 9163569, 'filas_en_esos_grupos': 31815146, 'grupos_multi_todas_identicas': 1812941, 'grupos_multi_con_pasajeros_distintos': 7350628, 'grupos_duplicados_que_conviven_con_filas_distintas': 3416513, 'grupos_duplicados_totales': 5229454}
- Subconjunto terminal-ruta-fecha-hora: {'grupos': 21228294, 'filas_excedentes': 27974518, 'max_filas_en_un_grupo': 417}
- Prueba de carga repetida: {'terminal_dias_con_20_o_mas_filas': 74696, 'terminal_dias_con_todas_las_filas_duplicadas_en_pares': 0, 'terminal_dias_con_50pct_o_mas_excedentes': 476, 'percentiles_pct_excedentes_por_terminal_dia': {'p5': 2.040123114463176, 'p25': 7.000000000000001, 'p50': 13.778093434343436, 'p75': 23.636363636363637, 'p95': 38.82352941176471, 'p99': 47.42772328342801}}

Tamaño de los grupos de filas idénticas:

| tamano_grupo | grupos |
|---|---|
| 1 | 34,521,270 |
| 2 | 3,459,340 |
| 3 | 917,415 |
| 4 | 378,481 |
| 5 | 181,531 |
| 6 | 98,744 |
| 7 | 56,961 |
| 8 | 35,611 |
| 9 | 23,881 |
| 10 | 17,345 |
| 11 | 12,842 |
| 12 | 9793 |
| 13 | 7485 |
| 14 | 5557 |
| 15 | 4222 |

Por terminal (menor a mayor):

| terminal | filas | excedentes | pct_excedentes |
|---|---|---|---|
| T.T. DE QUIBDO | 1242 | 1 | 0.08 |
| T.T. DE PAMPLONA | 143,604 | 2120 | 1.48 |
| T.T. DE BUCARAMANGA | 808,154 | 20,051 | 2.48 |
| T.T. DE LA PLATA | 120,742 | 3940 | 3.26 |
| T.T. DE AGUACHICA | 227,304 | 8601 | 3.78 |
| T.T. DE GARZÓN | 597,263 | 26,279 | 4.4 |
| T.T. DE NEIVA | 1,022,713 | 49,647 | 4.85 |
| T.T. DE IBAGUÉ | 1,143,593 | 58,544 | 5.12 |
| T.T. DE BOGOTÁ SUR | 1,132,969 | 65,499 | 5.78 |
| T.T. DE OCAÑA | 152,831 | 9482 | 6.2 |
| T.T. DE CAUCASIA | 271,628 | 18,864 | 6.94 |
| T.T. DE HONDA | 843,595 | 60,973 | 7.23 |
| T.T. DE ESPINAL | 831,909 | 68,737 | 8.26 |
| T.T. DE MEDELLÍN SUR | 998,449 | 83,878 | 8.4 |
| T.T. DE BUGA | 913,325 | 91,760 | 10.05 |
| T.T. DE AGUAZUL | 472,667 | 47,808 | 10.11 |
| T.T. DE VILLAGARZÓN | 460,878 | 46,903 | 10.18 |
| T.T. DE TUNJA | 1,568,740 | 159,806 | 10.19 |
| T.T. DE VALLEDUPAR | 398,114 | 43,133 | 10.83 |
| T.T. DE MELGAR | 879,577 | 98,733 | 11.23 |
| T.T. DE BUENAVENTURA | 160,674 | 18,293 | 11.39 |
| T.T. DE PITALITO | 711,575 | 85,804 | 12.06 |
| T.T. DE TULÚA | 1,305,139 | 157,869 | 12.1 |
| T.T. DE GIRARDOT | 596,000 | 75,371 | 12.65 |
| T.T. DE PLANETA RICA | 118,374 | 15,129 | 12.78 |
| T.T. DE MONTERÍA | 855,911 | 119,822 | 14 |
| T.T. DE POPAYÁN | 796,675 | 115,122 | 14.45 |
| T.T. DE FLORENCIA | 588,656 | 89,982 | 15.29 |
| T.T. DE SOGAMOSO | 941,772 | 147,880 | 15.7 |
| T.T. DE YARUMAL | 109,973 | 17,512 | 15.92 |
| T.T. DE MANIZALES | 953,568 | 158,231 | 16.59 |
| T.T. DE CARTAGENA NORTE | 39,906 | 6683 | 16.75 |
| T.T. DE MEDELLÍN NORTE | 2,748,727 | 510,530 | 18.57 |
| T.T. DE MAICAO | 155,722 | 30,023 | 19.28 |
| T.T. DE BOGOTÁ SALITRE | 4,501,536 | 956,391 | 21.25 |
| T.T. DE PEREIRA | 2,463,278 | 551,897 | 22.4 |
| T.T. DE BARRANQUILLA | 840,650 | 192,009 | 22.84 |
| T.T. DE CHIQUINQUIRÁ | 697,472 | 162,109 | 23.24 |
| T.T. DE VILLAVICENCIO | 1,062,133 | 256,948 | 24.19 |
| T.T. DE CALI | 4,012,777 | 985,048 | 24.55 |
| T.T. DE SOCORRO | 118,181 | 31,571 | 26.71 |
| T.T. DE IPIALES | 665,262 | 178,658 | 26.86 |
| T.T. DE PASTO | 1,130,559 | 304,655 | 26.95 |
| T.T. DE BOGOTÁ NORTE | 1,602,700 | 433,462 | 27.05 |
| T.T. DE SAN GIL | 238,072 | 66,108 | 27.77 |
| T.T. DE ARMENIA | 2,669,142 | 745,518 | 27.93 |
| T.T. DE CARTAGENA | 1,067,285 | 314,182 | 29.44 |
| T.T. DE CÚCUTA | 890,504 | 266,527 | 29.93 |
| T.T. DE DUITAMA | 1,291,079 | 421,149 | 32.62 |
| T.T. DE APARTADÓ | 1,166,492 | 415,068 | 35.58 |
| T.T. DE FUSAGASUGA | 895,062 | 342,394 | 38.25 |
| T.T. DE SANTA MARTA | 818,659 | 315,384 | 38.52 |

Por mes (meses con más de 1.000 filas):

| mes | filas | excedentes | pct_excedentes |
|---|---|---|---|
| 2020-01 | 1195 | 7 | 0.59 |
| 2020-06 | 1389 | 11 | 0.79 |
| 2020-11 | 1840 | 17 | 0.92 |
| 2020-12 | 8344 | 908 | 10.88 |
| 2021-01 | 801,799 | 138,780 | 17.31 |
| 2021-02 | 764,598 | 141,144 | 18.46 |
| 2021-03 | 897,459 | 166,888 | 18.6 |
| 2021-04 | 728,084 | 135,462 | 18.61 |
| 2021-05 | 407,620 | 80,815 | 19.83 |
| 2021-06 | 746,693 | 132,423 | 17.73 |
| 2021-07 | 882,896 | 162,593 | 18.42 |
| 2021-08 | 915,965 | 166,811 | 18.21 |
| 2021-09 | 906,888 | 174,124 | 19.2 |
| 2021-10 | 956,698 | 185,526 | 19.39 |
| 2021-11 | 927,749 | 182,409 | 19.66 |
| 2021-12 | 1,023,317 | 201,238 | 19.67 |
| 2022-01 | 1,002,989 | 186,890 | 18.63 |
| 2022-02 | 874,044 | 172,892 | 19.78 |
| 2022-03 | 991,011 | 195,416 | 19.72 |
| 2022-04 | 987,809 | 190,803 | 19.32 |
| 2022-05 | 966,616 | 185,879 | 19.23 |
| 2022-06 | 986,334 | 188,169 | 19.08 |
| 2022-07 | 1,033,101 | 198,446 | 19.21 |
| 2022-08 | 1,029,568 | 199,744 | 19.4 |
| 2022-09 | 1,007,796 | 199,463 | 19.79 |
| 2022-10 | 1,036,180 | 208,700 | 20.14 |
| 2022-11 | 996,478 | 195,086 | 19.58 |
| 2022-12 | 1,106,919 | 219,866 | 19.86 |
| 2023-01 | 1,047,450 | 199,031 | 19 |
| 2023-02 | 916,540 | 179,160 | 19.55 |
| 2023-03 | 1,021,478 | 195,826 | 19.17 |
| 2023-04 | 1,012,420 | 189,673 | 18.73 |
| 2023-05 | 1,048,147 | 215,867 | 20.6 |
| 2023-06 | 1,033,601 | 198,660 | 19.22 |
| 2023-07 | 1,069,153 | 203,463 | 19.03 |
| 2023-08 | 1,059,645 | 222,357 | 20.98 |
| 2023-09 | 996,101 | 220,533 | 22.14 |
| 2023-10 | 1,048,934 | 235,820 | 22.48 |
| 2023-11 | 981,865 | 224,718 | 22.89 |
| 2023-12 | 1,071,531 | 247,790 | 23.12 |
| 2024-02 | 1704 | 14 | 0.82 |
| 2024-03 | 3415 | 25 | 0.73 |
| 2024-04 | 3374 | 18 | 0.53 |
| 2024-05 | 3873 | 114 | 2.94 |
| 2024-06 | 3659 | 71 | 1.94 |
| 2024-07 | 3822 | 43 | 1.13 |
| 2024-08 | 3555 | 17 | 0.48 |
| 2024-09 | 2974 | 25 | 0.84 |
| 2024-10 | 3540 | 107 | 3.02 |
| 2024-11 | 28,903 | 1129 | 3.91 |
| 2024-12 | 47,679 | 2733 | 5.73 |
| 2025-01 | 1,120,212 | 201,771 | 18.01 |
| 2025-02 | 974,073 | 181,724 | 18.66 |
| 2025-03 | 1,053,431 | 200,910 | 19.07 |
| 2025-04 | 1,058,730 | 196,373 | 18.55 |
| 2025-05 | 1,068,781 | 198,319 | 18.56 |
| 2025-06 | 1,076,262 | 196,050 | 18.22 |
| 2025-07 | 1,085,931 | 200,934 | 18.5 |
| 2025-08 | 1,082,115 | 204,551 | 18.9 |
| 2025-09 | 1,050,292 | 203,543 | 19.38 |
| 2025-10 | 1,070,305 | 198,764 | 18.57 |
| 2025-11 | 1,013,617 | 177,272 | 17.49 |
| 2025-12 | 13,286 | 1751 | 13.18 |
| 2026-01 | 1,082,851 | 177,038 | 16.35 |
| 2026-02 | 943,292 | 162,097 | 17.18 |
| 2026-03 | 1,006,152 | 185,928 | 18.48 |
| 2026-04 | 97,163 | 17,287 | 17.79 |

Por pasajeros de la fila:

| pasajeros_41=41omas | filas | excedentes | pct_excedentes |
|---|---|---|---|
| 0 | 6,576,784 | 2,304,491 | 35.04 |
| 1 | 2,555,280 | 562,365 | 22.01 |
| 2 | 2,804,264 | 548,978 | 19.58 |
| 3 | 2,624,563 | 432,540 | 16.48 |
| 4 | 3,530,429 | 621,449 | 17.6 |
| 5 | 3,351,078 | 675,047 | 20.14 |
| 6 | 2,879,282 | 470,396 | 16.34 |
| 7 | 2,010,253 | 188,400 | 9.37 |
| 8 | 4,553,361 | 1,255,750 | 27.58 |
| 9 | 2,039,331 | 347,684 | 17.05 |
| 10 | 2,311,237 | 403,710 | 17.47 |
| 11 | 1,118,536 | 116,228 | 10.39 |
| 12 | 1,619,374 | 234,416 | 14.48 |
| 13 | 808,997 | 46,380 | 5.73 |
| 14 | 1,097,453 | 107,973 | 9.84 |
| 15 | 1,440,557 | 234,457 | 16.28 |
| 16 | 851,899 | 84,692 | 9.94 |
| 17 | 649,257 | 42,408 | 6.53 |
| 18 | 917,465 | 133,762 | 14.58 |
| 19 | 1,445,490 | 446,690 | 30.9 |
| 20 | 581,141 | 55,174 | 9.49 |
| 21 | 248,446 | 9139 | 3.68 |
| 22 | 272,932 | 13,744 | 5.04 |
| 23 | 209,367 | 12,733 | 6.08 |
| 24 | 215,550 | 6122 | 2.84 |
| 25 | 292,369 | 17,118 | 5.85 |
| 26 | 166,935 | 3829 | 2.29 |
| 27 | 140,027 | 2518 | 1.8 |
| 28 | 171,854 | 5681 | 3.31 |
| 29 | 116,361 | 2239 | 1.92 |
| 30 | 248,786 | 15,321 | 6.16 |
| 31 | 94,345 | 1419 | 1.5 |
| 32 | 133,543 | 3994 | 2.99 |
| 33 | 91,215 | 1689 | 1.85 |
| 34 | 98,200 | 2049 | 2.09 |
| 35 | 118,114 | 4895 | 4.14 |
| 36 | 105,348 | 3490 | 3.31 |
| 37 | 74,254 | 1816 | 2.45 |
| 38 | 105,593 | 4449 | 4.21 |
| 39 | 57,265 | 1267 | 2.21 |
| 40 | 149,693 | 11,941 | 7.98 |
| 41 | 326,584 | 13,645 | 4.18 |

Por clase:

| clase | filas | excedentes | pct_excedentes |
|---|---|---|---|
| BUSETA | 5,568,838 | 974,326 | 17.5 |
| BUS | 17,791,956 | 2,482,955 | 13.96 |
| MICROBUS | 17,751,532 | 3,911,248 | 22.03 |
| CAMPERO | 867,072 | 273,482 | 31.54 |
| AUTOMOVIL | 1,680,520 | 470,059 | 27.97 |
| CAMIONETA | 5,542,894 | 1,340,018 | 24.18 |

Por hora:

| hora | filas | excedentes | pct_excedentes |
|---|---|---|---|
| 00 | 271,970 | 17,066 | 6.27 |
| 01 | 242,333 | 13,844 | 5.71 |
| 02 | 262,190 | 15,293 | 5.83 |
| 03 | 402,410 | 27,401 | 6.81 |
| 04 | 1,052,277 | 143,724 | 13.66 |
| 05 | 2,059,390 | 360,291 | 17.5 |
| 06 | 2,919,491 | 663,497 | 22.73 |
| 07 | 3,074,202 | 704,737 | 22.92 |
| 08 | 3,191,263 | 700,364 | 21.95 |
| 09 | 3,189,242 | 660,912 | 20.72 |
| 10 | 3,248,975 | 667,543 | 20.55 |
| 11 | 3,189,620 | 650,138 | 20.38 |
| 12 | 3,096,679 | 615,361 | 19.87 |
| 13 | 3,138,554 | 603,586 | 19.23 |
| 14 | 3,234,119 | 646,277 | 19.98 |
| 15 | 3,261,855 | 656,712 | 20.13 |
| 16 | 3,216,504 | 670,133 | 20.83 |
| 17 | 2,877,395 | 584,927 | 20.33 |
| 18 | 2,403,249 | 464,074 | 19.31 |
| 19 | 1,755,401 | 282,462 | 16.09 |
| 20 | 1,247,496 | 158,930 | 12.74 |
| 21 | 846,781 | 72,443 | 8.56 |
| 22 | 612,626 | 47,176 | 7.7 |
| 23 | 408,790 | 25,197 | 6.16 |

Grupos más repetidos:

| repeticiones | TERMINAL | CLASE_VEHICULO | NIVEL_SERVICIO | MUNICIPIO_ORIGEN_RUTA | MUNICIPIO_DESTINO_RUTA | FECHA_DESPACHO | HORA_DESPACHO | TIPO_DESPACHO | DESPACHOS | PASAJEROS |
|---|---|---|---|---|---|---|---|---|---|---|
| 79 | T.T. DE PEREIRA | BUSETA | LUJO | 66001 | 66682 | 2022 May 31 12:00:00 AM | 09 | ORIGEN | 1 | 0 |
| 78 | T.T. DE PEREIRA | BUSETA | LUJO | 66001 | 66682 | 2022 Sep 12 12:00:00 AM | 01 | ORIGEN | 1 | 0 |
| 70 | T.T. DE VALLEDUPAR | AUTOMOVIL | LUJO | 20001 | 20013 | 2023 Dec 12 12:00:00 AM | 09 | ORIGEN | 1 | 0 |
| 69 | T.T. DE PEREIRA | BUSETA | LUJO | 66001 | 66682 | 2023 Sep 07 12:00:00 AM | 08 | ORIGEN | 1 | 0 |
| 67 | T.T. DE PEREIRA | BUSETA | LUJO | 66001 | 66682 | 2021 Oct 29 12:00:00 AM | 13 | ORIGEN | 1 | 0 |
| 66 | T.T. DE PEREIRA | BUSETA | LUJO | 66001 | 66682 | 2025 Aug 01 12:00:00 AM | 09 | ORIGEN | 1 | 0 |
| 60 | T.T. DE CARTAGENA | BUS | LUJO | 13001 | 13052 | 2023 Aug 09 12:00:00 AM | 09 | ORIGEN | 1 | 0 |
| 57 | T.T. DE CARTAGENA | BUS | LUJO | 13001 | 13052 | 2023 Aug 11 12:00:00 AM | 09 | ORIGEN | 1 | 0 |
| 56 | T.T. DE ARMENIA | MICROBUS | BASICO | 63001 | 63130 | 2022 Sep 17 12:00:00 AM | 10 | ORIGEN | 1 | 0 |
| 53 | T.T. DE CALI | MICROBUS | BASICO | 76001 | 76892 | 2023 Dec 27 12:00:00 AM | 14 | ORIGEN | 1 | 5 |
| 51 | T.T. DE CALI | MICROBUS | BASICO | 76001 | 76892 | 2023 Nov 29 12:00:00 AM | 12 | ORIGEN | 1 | 5 |
| 51 | T.T. DE BOGOTÁ SALITRE | MICROBUS | LUJO | 11001 | 25740 | 2023 Oct 23 12:00:00 AM | 08 | ORIGEN | 1 | 6 |
| 51 | T.T. DE BOGOTÁ SALITRE | MICROBUS | LUJO | 11001 | 25740 | 2023 Mar 03 12:00:00 AM | 08 | ORIGEN | 1 | 0 |
| 51 | T.T. DE CARTAGENA | BUS | LUJO | 13001 | 13836 | 2023 Aug 11 12:00:00 AM | 09 | ORIGEN | 1 | 0 |
| 49 | T.T. DE PEREIRA | BUSETA | LUJO | 66001 | 66682 | 2023 Nov 10 12:00:00 AM | 14 | ORIGEN | 1 | 0 |

## 4. Fechas y horas

- Formato observado: `AAAA Mmm DD 12:00:00 AM` (la hora real está en HORA_DESPACHO). ¿Todos los textos de fecha siguen ese formato? True.
- Rango plausible usado: 2019-01-01 a 2026-11-26 (fecha de descarga). Primera fecha válida: 2019-08-04; última: 2026-04-07.
- Días calendario en el rango válido: 2,439; días con al menos un registro: 2,071.
- Faltantes: FECHA 0, HORA 0; horas con formato inválido: 0.

Estado de los textos de fecha:

| estado | textos_distintos | filas |
|---|---|---|
| posterior_a_descarga | 3 | 3 |
| valida | 2071 | 49,202,809 |

Filas con fecha no válida:

| TERMINAL | CLASE_VEHICULO | NIVEL_SERVICIO | MUNICIPIO_ORIGEN_RUTA | MUNICIPIO_DESTINO_RUTA | FECHA_DESPACHO | HORA_DESPACHO | TIPO_DESPACHO | DESPACHOS | PASAJEROS |
|---|---|---|---|---|---|---|---|---|---|
| T.T. DE BUENAVENTURA | MICROBUS | LUJO | 76109 | 76001 | 2222 Sep 02 12:00:00 AM | 19 | ORIGEN | 1 | 13 |
| T.T. DE BUENAVENTURA | CAMIONETA | BASICO | 76109 | 76001 | 6202 Apr 13 12:00:00 AM | 19 | ORIGEN | 1 | 7 |
| T.T. DE BUENAVENTURA | MICROBUS | LUJO | 76109 | 76001 | 2202 Feb 20 12:00:00 AM | 18 | ORIGEN | 1 | 6 |

Por año:

| anio | dias_calendario | dias_con_registros | dias_normales | filas | pasajeros |
|---|---|---|---|---|---|
| 2019 | 150 | 28 | 0 | 77 | 1077 |
| 2020 | 366 | 168 | 0 | 14,265 | 147,042 |
| 2021 | 365 | 365 | 360 | 9,959,766 | 67,566,275 |
| 2022 | 365 | 365 | 363 | 12,018,845 | 101,341,991 |
| 2023 | 365 | 365 | 362 | 12,306,865 | 108,481,982 |
| 2024 | 366 | 318 | 0 | 106,498 | 1,135,756 |
| 2025 | 365 | 365 | 331 | 11,667,035 | 111,418,527 |
| 2026 | 97 | 97 | 88 | 3,129,458 | 30,402,103 |

Por mes:

| mes | dias_calendario | dias_con_registros | dias_normales | filas | pasajeros | pasajeros_dia_mediana | terminales_max |
|---|---|---|---|---|---|---|---|
| 2019-08 | 28 | 1 | 0 | 3 | 0 | 0 | 1 |
| 2019-09 | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2019-10 | 31 | 3 | 0 | 5 | 62 | 0 | 1 |
| 2019-11 | 30 | 2 | 0 | 2 | 8 | 0 | 1 |
| 2019-12 | 31 | 22 | 0 | 67 | 1007 | 16 | 1 |
| 2020-01 | 31 | 25 | 0 | 1195 | 26,179 | 36 | 2 |
| 2020-02 | 29 | 1 | 0 | 1 | 0 | 0 | 1 |
| 2020-03 | 31 | 1 | 0 | 43 | 273 | 0 | 1 |
| 2020-04 | 30 | 3 | 0 | 17 | 40 | 0 | 1 |
| 2020-05 | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2020-06 | 30 | 19 | 0 | 1389 | 20,913 | 206 | 1 |
| 2020-07 | 31 | 20 | 0 | 826 | 11,107 | 79 | 1 |
| 2020-08 | 31 | 18 | 0 | 153 | 2011 | 56 | 1 |
| 2020-09 | 30 | 14 | 0 | 310 | 2027 | 0 | 2 |
| 2020-10 | 31 | 9 | 0 | 147 | 1844 | 0 | 2 |
| 2020-11 | 30 | 27 | 0 | 1840 | 18,561 | 595 | 4 |
| 2020-12 | 31 | 31 | 0 | 8344 | 64,087 | 620 | 38 |
| 2021-01 | 31 | 31 | 31 | 801,799 | 4,595,204 | 153,110 | 48 |
| 2021-02 | 28 | 28 | 28 | 764,598 | 4,306,643 | 149,498 | 48 |
| 2021-03 | 31 | 31 | 31 | 897,459 | 5,478,071 | 169,992 | 48 |
| 2021-04 | 30 | 30 | 29 | 728,084 | 4,321,312 | 154,872 | 48 |
| 2021-05 | 31 | 31 | 28 | 407,620 | 2,166,088 | 73,434 | 44 |
| 2021-06 | 30 | 30 | 30 | 746,693 | 4,590,585 | 153,942 | 47 |
| 2021-07 | 31 | 31 | 31 | 882,896 | 5,812,707 | 190,513 | 47 |
| 2021-08 | 31 | 31 | 31 | 915,965 | 6,374,594 | 201,821 | 47 |
| 2021-09 | 30 | 30 | 30 | 906,888 | 6,286,538 | 207,074 | 47 |
| 2021-10 | 31 | 31 | 31 | 956,698 | 7,249,212 | 227,371 | 47 |
| 2021-11 | 30 | 30 | 30 | 927,749 | 7,092,753 | 231,498 | 47 |
| 2021-12 | 31 | 31 | 30 | 1,023,317 | 9,292,568 | 293,559 | 47 |
| 2022-01 | 31 | 31 | 30 | 1,002,989 | 8,523,410 | 265,122 | 47 |
| 2022-02 | 28 | 28 | 28 | 874,044 | 6,643,276 | 233,923 | 47 |
| 2022-03 | 31 | 31 | 31 | 991,011 | 7,583,607 | 235,369 | 47 |
| 2022-04 | 30 | 30 | 29 | 987,809 | 8,409,434 | 266,507 | 48 |
| 2022-05 | 31 | 31 | 31 | 966,616 | 7,391,870 | 238,255 | 49 |
| 2022-06 | 30 | 30 | 30 | 986,334 | 8,015,174 | 264,542 | 50 |
| 2022-07 | 31 | 31 | 31 | 1,033,101 | 9,115,631 | 289,337 | 50 |
| 2022-08 | 31 | 31 | 31 | 1,029,568 | 8,693,394 | 272,392 | 50 |
| 2022-09 | 30 | 30 | 30 | 1,007,796 | 8,377,735 | 276,490 | 50 |
| 2022-10 | 31 | 31 | 31 | 1,036,180 | 9,031,525 | 276,599 | 50 |
| 2022-11 | 30 | 30 | 30 | 996,478 | 8,651,273 | 283,412 | 51 |
| 2022-12 | 31 | 31 | 31 | 1,106,919 | 10,905,662 | 347,698 | 51 |
| 2023-01 | 31 | 31 | 30 | 1,047,450 | 9,779,000 | 306,234 | 51 |
| 2023-02 | 28 | 28 | 28 | 916,540 | 7,355,168 | 261,351 | 51 |
| 2023-03 | 31 | 31 | 31 | 1,021,478 | 8,558,316 | 267,059 | 51 |
| 2023-04 | 30 | 30 | 29 | 1,012,420 | 9,182,223 | 290,812 | 51 |
| 2023-05 | 31 | 31 | 31 | 1,048,147 | 8,389,344 | 269,016 | 51 |
| 2023-06 | 30 | 30 | 30 | 1,033,601 | 9,338,433 | 307,116 | 50 |
| 2023-07 | 31 | 31 | 31 | 1,069,153 | 10,102,933 | 314,920 | 50 |
| 2023-08 | 31 | 31 | 31 | 1,059,645 | 9,262,535 | 285,719 | 50 |
| 2023-09 | 30 | 30 | 30 | 996,101 | 8,303,749 | 270,230 | 49 |
| 2023-10 | 31 | 31 | 31 | 1,048,934 | 9,111,514 | 286,309 | 50 |
| 2023-11 | 30 | 30 | 30 | 981,865 | 8,531,429 | 280,054 | 50 |
| 2023-12 | 31 | 31 | 30 | 1,071,531 | 10,567,338 | 342,526 | 50 |
| 2024-01 | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2024-02 | 29 | 16 | 0 | 1704 | 9056 | 472 | 1 |
| 2024-03 | 31 | 30 | 0 | 3415 | 18,428 | 592 | 1 |
| 2024-04 | 30 | 30 | 0 | 3374 | 17,841 | 579 | 2 |
| 2024-05 | 31 | 31 | 0 | 3873 | 22,249 | 603 | 2 |
| 2024-06 | 30 | 30 | 0 | 3659 | 20,864 | 630 | 2 |
| 2024-07 | 31 | 31 | 0 | 3822 | 21,056 | 636 | 2 |
| 2024-08 | 31 | 31 | 0 | 3555 | 18,807 | 600 | 2 |
| 2024-09 | 30 | 30 | 0 | 2974 | 16,366 | 574 | 2 |
| 2024-10 | 31 | 28 | 0 | 3540 | 21,085 | 636 | 2 |
| 2024-11 | 30 | 30 | 0 | 28,903 | 342,082 | 11,852 | 5 |
| 2024-12 | 31 | 31 | 0 | 47,679 | 627,922 | 17,724 | 39 |
| 2025-01 | 31 | 31 | 31 | 1,120,212 | 11,652,882 | 365,820 | 51 |
| 2025-02 | 28 | 28 | 28 | 974,073 | 8,744,633 | 303,708 | 51 |
| 2025-03 | 31 | 31 | 31 | 1,053,431 | 9,504,502 | 295,666 | 51 |
| 2025-04 | 30 | 30 | 29 | 1,058,730 | 10,273,977 | 321,556 | 51 |
| 2025-05 | 31 | 31 | 31 | 1,068,781 | 9,470,570 | 296,202 | 51 |
| 2025-06 | 30 | 30 | 30 | 1,076,262 | 10,600,950 | 334,552 | 51 |
| 2025-07 | 31 | 31 | 31 | 1,085,931 | 10,565,510 | 337,166 | 51 |
| 2025-08 | 31 | 31 | 31 | 1,082,115 | 10,588,398 | 336,311 | 51 |
| 2025-09 | 30 | 30 | 30 | 1,050,292 | 9,623,036 | 322,908 | 51 |
| 2025-10 | 31 | 31 | 30 | 1,070,305 | 10,378,365 | 328,945 | 51 |
| 2025-11 | 30 | 30 | 29 | 1,013,617 | 9,927,982 | 328,996 | 51 |
| 2025-12 | 31 | 31 | 0 | 13,286 | 87,722 | 1016 | 38 |
| 2026-01 | 31 | 31 | 30 | 1,082,851 | 11,590,575 | 376,263 | 51 |
| 2026-02 | 28 | 28 | 27 | 943,292 | 8,436,494 | 305,805 | 51 |
| 2026-03 | 31 | 31 | 30 | 1,006,152 | 9,206,188 | 304,623 | 49 |
| 2026-04 | 7 | 7 | 1 | 97,163 | 1,168,846 | 184,767 | 43 |

Clasificación de días. `sin_registros` = 0 filas. `captura_muy_baja` = filas < 10 % de la mediana global de días con registros. Volumen bajo = filas < 0.5 × mediana móvil de 29 días; si además faltan terminales (< 0.8 × su mediana móvil) o falta la tarde (% de filas desde las 18 h < 0,5 × su mediana móvil) → `incompleto_captura`; si no hay esa evidencia → `atipico_bajo` (posible caída real, p. ej. festivo; pendiente de confirmar). `terminales_faltantes` = volumen normal pero faltan terminales.

| estado | dias |
|---|---|
| normal | 1504 |
| captura_muy_baja | 547 |
| sin_registros | 368 |
| atipico_bajo | 13 |
| incompleto_captura | 5 |
| terminales_faltantes | 2 |

Periodos no normales (rachas):

| inicio | fin | dias | estados | filas |
|---|---|---|---|---|
| 2019-08-04 | 2020-12-31 | 516 | sin_registros:320, captura_muy_baja:196 | 14,342 |
| 2021-04-02 | 2021-04-02 | 1 | atipico_bajo:1 | 11,908 |
| 2021-05-02 | 2021-05-02 | 1 | atipico_bajo:1 | 6750 |
| 2021-05-05 | 2021-05-06 | 2 | atipico_bajo:2 | 11,558 |
| 2021-12-25 | 2021-12-25 | 1 | atipico_bajo:1 | 17,139 |
| 2022-01-01 | 2022-01-01 | 1 | atipico_bajo:1 | 11,843 |
| 2022-04-15 | 2022-04-15 | 1 | atipico_bajo:1 | 14,739 |
| 2023-01-01 | 2023-01-01 | 1 | atipico_bajo:1 | 13,959 |
| 2023-04-07 | 2023-04-07 | 1 | atipico_bajo:1 | 15,082 |
| 2023-12-25 | 2023-12-25 | 1 | atipico_bajo:1 | 17,274 |
| 2024-01-01 | 2024-12-31 | 366 | captura_muy_baja:318, sin_registros:48 | 106,498 |
| 2025-04-18 | 2025-04-18 | 1 | atipico_bajo:1 | 16,013 |
| 2025-10-31 | 2025-10-31 | 1 | atipico_bajo:1 | 13,049 |
| 2025-11-30 | 2025-12-31 | 32 | captura_muy_baja:32 | 13,547 |
| 2026-01-31 | 2026-01-31 | 1 | atipico_bajo:1 | 7514 |
| 2026-02-28 | 2026-02-28 | 1 | captura_muy_baja:1 | 2479 |
| 2026-03-31 | 2026-04-05 | 6 | incompleto_captura:4, terminales_faltantes:2 | 73,535 |
| 2026-04-07 | 2026-04-07 | 1 | incompleto_captura:1 | 3889 |

Días de baja actividad dentro de periodos con captura (evidencia por día):

| fecha | dia_semana | estado | filas | ratio_filas | terminales_activas | mediana_movil_terminales | pct_filas_desde_18h | mediana_movil_pct_18h | pasajeros |
|---|---|---|---|---|---|---|---|---|---|
| 2021-04-02 | viernes | atipico_bajo | 11,908 | 0.41 | 44 | 48 | 15.29 | 14 | 86,395 |
| 2021-05-02 | domingo | atipico_bajo | 6750 | 0.49 | 43 | 44 | 11.63 | 10.59 | 39,295 |
| 2021-05-05 | miércoles | atipico_bajo | 5235 | 0.38 | 39 | 42 | 5.65 | 10.55 | 23,993 |
| 2021-05-06 | jueves | atipico_bajo | 6323 | 0.46 | 38 | 41 | 8.78 | 10.55 | 34,280 |
| 2021-12-25 | sábado | atipico_bajo | 17,139 | 0.5 | 46 | 47 | 18.02 | 15.71 | 162,273 |
| 2022-01-01 | sábado | atipico_bajo | 11,843 | 0.34 | 45 | 47 | 19.95 | 15.67 | 128,742 |
| 2022-04-15 | viernes | atipico_bajo | 14,739 | 0.45 | 46 | 48 | 16.47 | 14.84 | 149,828 |
| 2023-01-01 | domingo | atipico_bajo | 13,959 | 0.38 | 48 | 50 | 21.76 | 15.62 | 167,262 |
| 2023-04-07 | viernes | atipico_bajo | 15,082 | 0.44 | 48 | 51 | 16.83 | 14.64 | 148,878 |
| 2023-12-25 | lunes | atipico_bajo | 17,274 | 0.47 | 47 | 49 | 21.09 | 15.93 | 189,985 |
| 2025-04-18 | viernes | atipico_bajo | 16,013 | 0.45 | 47 | 51 | 17.23 | 15.28 | 177,351 |
| 2025-10-31 | viernes | atipico_bajo | 13,049 | 0.38 | 51 | 51 | 9.47 | 14.87 | 127,523 |
| 2026-01-31 | sábado | atipico_bajo | 7514 | 0.21 | 42 | 51 | 19.03 | 14.96 | 74,502 |
| 2026-03-31 | martes | incompleto_captura | 3615 | 0.12 | 35 | 46 | 8.16 | 14.7 | 36,328 |
| 2026-04-01 | miércoles | incompleto_captura | 14,898 | 0.5 | 20 | 46 | 17.33 | 14.77 | 184,767 |
| 2026-04-02 | jueves | incompleto_captura | 11,776 | 0.39 | 20 | 46 | 12.7 | 14.7 | 148,742 |
| 2026-04-03 | viernes | incompleto_captura | 7283 | 0.24 | 21 | 46 | 18.26 | 14.64 | 87,357 |
| 2026-04-04 | sábado | terminales_faltantes | 15,908 | 0.54 | 24 | 45.5 | 15.24 | 14.62 | 186,561 |
| 2026-04-05 | domingo | terminales_faltantes | 20,055 | 0.7 | 30 | 45 | 17.17 | 14.64 | 253,883 |
| 2026-04-07 | martes | incompleto_captura | 3889 | 0.17 | 18 | 43 | 0 | 14.64 | 45,047 |

Día de la semana (solo días normales):

| dia | dias | filas_media | pasajeros_media |
|---|---|---|---|
| lunes | 216 | 33,110 | 284,955 |
| martes | 215 | 32,890 | 266,983 |
| miércoles | 215 | 32,043 | 256,180 |
| jueves | 216 | 32,214 | 260,654 |
| viernes | 213 | 34,155 | 303,387 |
| sábado | 214 | 33,825 | 306,174 |
| domingo | 215 | 29,059 | 261,233 |

Día del mes (días con registros):

| dia_del_mes | dias | ratio_filas_mediana | dias_incompleto_captura | dias_atipico_bajo |
|---|---|---|---|---|
| 1 | 66 | 1 | 1 | 2 |
| 2 | 66 | 0.999 | 1 | 2 |
| 3 | 66 | 0.994 | 1 | 0 |
| 4 | 68 | 1.01 | 0 | 0 |
| 5 | 69 | 1.001 | 0 | 1 |
| 6 | 71 | 1 | 0 | 1 |
| 7 | 68 | 0.998 | 1 | 1 |
| 8 | 67 | 1 | 0 | 0 |
| 9 | 66 | 1 | 0 | 0 |
| 10 | 65 | 0.999 | 0 | 0 |
| 11 | 68 | 1.001 | 0 | 0 |
| 12 | 69 | 1.004 | 0 | 0 |
| 13 | 68 | 1 | 0 | 0 |
| 14 | 67 | 1 | 0 | 0 |
| 15 | 70 | 1 | 0 | 1 |
| 16 | 68 | 1 | 0 | 0 |
| 17 | 69 | 1.001 | 0 | 0 |
| 18 | 71 | 0.992 | 0 | 1 |
| 19 | 69 | 1 | 0 | 0 |
| 20 | 70 | 1 | 0 | 0 |
| 21 | 68 | 1.01 | 0 | 0 |
| 22 | 69 | 0.998 | 0 | 0 |
| 23 | 69 | 1.001 | 0 | 0 |
| 24 | 69 | 0.99 | 0 | 0 |
| 25 | 69 | 0.987 | 0 | 2 |
| 26 | 69 | 1 | 0 | 0 |
| 27 | 69 | 1.01 | 0 | 0 |
| 28 | 67 | 1.012 | 0 | 0 |
| 29 | 61 | 1.006 | 0 | 0 |
| 30 | 61 | 1 | 0 | 0 |
| 31 | 39 | 0.992 | 1 | 2 |

Horas:

| hora | filas | pasajeros | formato_valido |
|---|---|---|---|
| 00 | 271,970 | 3,716,926 | sí |
| 01 | 242,333 | 3,024,030 | sí |
| 02 | 262,190 | 3,107,675 | sí |
| 03 | 402,410 | 3,957,033 | sí |
| 04 | 1,052,277 | 7,647,013 | sí |
| 05 | 2,059,390 | 13,818,460 | sí |
| 06 | 2,919,491 | 19,965,862 | sí |
| 07 | 3,074,202 | 20,843,240 | sí |
| 08 | 3,191,263 | 22,472,494 | sí |
| 09 | 3,189,242 | 23,428,955 | sí |
| 10 | 3,248,975 | 24,950,856 | sí |
| 11 | 3,189,620 | 24,964,992 | sí |
| 12 | 3,096,679 | 24,510,317 | sí |
| 13 | 3,138,554 | 25,406,547 | sí |
| 14 | 3,234,119 | 27,146,990 | sí |
| 15 | 3,261,855 | 28,249,888 | sí |
| 16 | 3,216,504 | 28,816,495 | sí |
| 17 | 2,877,395 | 27,199,620 | sí |
| 18 | 2,403,249 | 24,183,717 | sí |
| 19 | 1,755,401 | 18,511,399 | sí |
| 20 | 1,247,496 | 15,172,188 | sí |
| 21 | 846,781 | 12,068,339 | sí |
| 22 | 612,626 | 10,667,179 | sí |
| 23 | 408,790 | 6,664,564 | sí |

## 5. Geografía y DIVIPOLA

DIVIPOLA: {'filas': 1122, 'departamentos': 33, 'codigos_mun_unicos': 1122, 'longitudes_cod_mun': {5: 1122}, 'tipos': {'Municipio': 1103, 'Área no municipalizada': 18, 'Isla': 1}, 'prefijo_igual_a_departamento': True, 'nombres_repetidos_en_varios_departamentos': 66, 'coordenadas_faltantes': 0}

Clasificación de códigos:

| variable | clasificacion | codigos | filas |
|---|---|---|---|
| origen | municipio_valido | 369 | 49,202,812 |
| destino | municipio_valido | 833 | 49,178,448 |
| destino | no_encontrado_pendiente | 6 | 24,364 |

Orígenes más frecuentes:

| codigo | filas | pasajeros | formato_5_digitos | en_divipola | prefijo_departamento_existe | parece_codigo_departamento | municipio | departamento | clasificacion |
|---|---|---|---|---|---|---|---|---|---|
| 11001 | 9,378,461 | 72,120,318 | sí | sí | sí | no | BOGOTÁ, D.C. | BOGOTÁ, D.C. | municipio_valido |
| 76001 | 4,932,897 | 46,078,610 | sí | sí | sí | no | SANTIAGO DE CALI | VALLE DEL CAUCA | municipio_valido |
| 05001 | 4,000,161 | 46,489,519 | sí | sí | sí | no | MEDELLÍN | ANTIOQUIA | municipio_valido |
| 63001 | 2,545,979 | 17,869,886 | sí | sí | sí | no | ARMENIA | QUINDÍO | municipio_valido |
| 66001 | 2,167,119 | 18,802,165 | sí | sí | sí | no | PEREIRA | RISARALDA | municipio_valido |
| 41001 | 1,252,847 | 11,967,240 | sí | sí | sí | no | NEIVA | HUILA | municipio_valido |
| 73001 | 1,204,724 | 13,040,198 | sí | sí | sí | no | IBAGUÉ | TOLIMA | municipio_valido |
| 13001 | 1,176,050 | 10,865,263 | sí | sí | sí | no | CARTAGENA DE INDIAS | BOLÍVAR | municipio_valido |
| 05045 | 1,166,492 | 5,250,603 | sí | sí | sí | no | APARTADÓ | ANTIOQUIA | municipio_valido |
| 15759 | 1,135,633 | 9,938,102 | sí | sí | sí | no | SOGAMOSO | BOYACÁ | municipio_valido |
| 17001 | 1,124,586 | 10,446,312 | sí | sí | sí | no | MANIZALES | CALDAS | municipio_valido |
| 15001 | 1,112,068 | 7,293,119 | sí | sí | sí | no | TUNJA | BOYACÁ | municipio_valido |
| 52001 | 1,071,258 | 10,271,744 | sí | sí | sí | no | PASTO | NARIÑO | municipio_valido |
| 15238 | 1,001,285 | 9,441,945 | sí | sí | sí | no | DUITAMA | BOYACÁ | municipio_valido |
| 54001 | 984,137 | 7,687,787 | sí | sí | sí | no | SAN JOSÉ DE CÚCUTA | NORTE DE SANTANDER | municipio_valido |

Destinos más frecuentes:

| codigo | filas | pasajeros | formato_5_digitos | en_divipola | prefijo_departamento_existe | parece_codigo_departamento | municipio | departamento | clasificacion |
|---|---|---|---|---|---|---|---|---|---|
| 11001 | 3,612,905 | 48,514,841 | sí | sí | sí | no | BOGOTÁ, D.C. | BOGOTÁ, D.C. | municipio_valido |
| 76001 | 1,846,414 | 23,444,259 | sí | sí | sí | no | SANTIAGO DE CALI | VALLE DEL CAUCA | municipio_valido |
| 41001 | 917,091 | 7,579,595 | sí | sí | sí | no | NEIVA | HUILA | municipio_valido |
| 15759 | 900,686 | 8,372,840 | sí | sí | sí | no | SOGAMOSO | BOYACÁ | municipio_valido |
| 73001 | 871,424 | 6,984,327 | sí | sí | sí | no | IBAGUÉ | TOLIMA | municipio_valido |
| 25740 | 859,958 | 3,200,710 | sí | sí | sí | no | SIBATÉ | CUNDINAMARCA | municipio_valido |
| 25307 | 845,450 | 6,341,948 | sí | sí | sí | no | GIRARDOT | CUNDINAMARCA | municipio_valido |
| 05001 | 796,846 | 10,053,195 | sí | sí | sí | no | MEDELLÍN | ANTIOQUIA | municipio_valido |
| 08001 | 697,424 | 8,582,616 | sí | sí | sí | no | BARRANQUILLA | ATLÁNTICO | municipio_valido |
| 66001 | 677,186 | 6,797,411 | sí | sí | sí | no | PEREIRA | RISARALDA | municipio_valido |
| 66682 | 674,211 | 2,965,225 | sí | sí | sí | no | SANTA ROSA DE CABAL | RISARALDA | municipio_valido |
| 17001 | 656,619 | 5,025,904 | sí | sí | sí | no | MANIZALES | CALDAS | municipio_valido |
| 68001 | 620,607 | 5,958,989 | sí | sí | sí | no | BUCARAMANGA | SANTANDER | municipio_valido |
| 63001 | 612,428 | 7,118,214 | sí | sí | sí | no | ARMENIA | QUINDÍO | municipio_valido |
| 05837 | 601,795 | 3,387,659 | sí | sí | sí | no | TURBO | ANTIOQUIA | municipio_valido |

Códigos no encontrados en DIVIPOLA:

| codigo | filas | pasajeros | formato_5_digitos | en_divipola | prefijo_departamento_existe | parece_codigo_departamento | municipio | departamento | clasificacion |
|---|---|---|---|---|---|---|---|---|---|
| 77104 | 11,651 | 66,361 | sí | no | no | no | PENDIENTE DE INVESTIGACIÓN |  | no_encontrado_pendiente |
| 77103 | 8817 | 76,656 | sí | no | no | no | PENDIENTE DE INVESTIGACIÓN |  | no_encontrado_pendiente |
| 77105 | 1893 | 9719 | sí | no | no | no | PENDIENTE DE INVESTIGACIÓN |  | no_encontrado_pendiente |
| 77106 | 1546 | 5821 | sí | no | no | no | PENDIENTE DE INVESTIGACIÓN |  | no_encontrado_pendiente |
| 77101 | 354 | 3043 | sí | no | no | no | PENDIENTE DE INVESTIGACIÓN |  | no_encontrado_pendiente |
| 77102 | 103 | 454 | sí | no | no | no | PENDIENTE DE INVESTIGACIÓN |  | no_encontrado_pendiente |

Rutas con código desconocido:

| origen | municipio_origen | destino | filas | pasajeros | terminales |
|---|---|---|---|---|---|
| 54001 | SAN JOSÉ DE CÚCUTA | 77104 | 11,651 | 66,361 | 1 |
| 54001 | SAN JOSÉ DE CÚCUTA | 77103 | 8817 | 76,656 | 1 |
| 54001 | SAN JOSÉ DE CÚCUTA | 77106 | 1546 | 5821 | 1 |
| 54001 | SAN JOSÉ DE CÚCUTA | 77105 | 1893 | 9719 | 1 |
| 54001 | SAN JOSÉ DE CÚCUTA | 77102 | 103 | 454 | 1 |
| 54001 | SAN JOSÉ DE CÚCUTA | 77101 | 354 | 3043 | 1 |

### Caso: destinos 771xx

| destino | terminal | origen | tipo | filas | despachos | pasajeros | primera | ultima | dias | pas_por_despacho |
|---|---|---|---|---|---|---|---|---|---|---|
| 77101 | T.T. DE CÚCUTA | 54001 | ORIGEN | 354 | 354 | 3043 | 2025-01-02 | 2025-09-28 | 228 | 8.596 |
| 77102 | T.T. DE CÚCUTA | 54001 | ORIGEN | 103 | 103 | 454 | 2025-01-03 | 2025-09-26 | 95 | 4.408 |
| 77103 | T.T. DE CÚCUTA | 54001 | ORIGEN | 8817 | 13,925 | 76,656 | 2025-01-01 | 2025-09-29 | 253 | 5.505 |
| 77104 | T.T. DE CÚCUTA | 54001 | ORIGEN | 11,651 | 18,567 | 66,361 | 2025-01-02 | 2025-09-29 | 244 | 3.574 |
| 77105 | T.T. DE CÚCUTA | 54001 | ORIGEN | 1893 | 2732 | 9719 | 2025-01-02 | 2025-09-29 | 198 | 3.557 |
| 77106 | T.T. DE CÚCUTA | 54001 | ORIGEN | 1546 | 1666 | 5821 | 2025-01-03 | 2025-09-29 | 240 | 3.494 |

Clases de vehículo:

| destino | AUTOMOVIL | BUS | BUSETA |
|---|---|---|---|
| 77101 | 0 | 354 | 0 |
| 77102 | 85 | 18 | 0 |
| 77103 | 3809 | 5007 | 1 |
| 77104 | 10,908 | 743 | 0 |
| 77105 | 1893 | 0 | 0 |
| 77106 | 1545 | 1 | 0 |

Filas por mes:

| mes | 77101 | 77102 | 77103 | 77104 | 77105 | 77106 |
|---|---|---|---|---|---|---|
| 2025-01 | 41 | 10 | 1031 | 1346 | 127 | 125 |
| 2025-02 | 48 | 14 | 990 | 1344 | 148 | 148 |
| 2025-03 | 36 | 13 | 729 | 983 | 146 | 156 |
| 2025-04 | 40 | 15 | 828 | 1197 | 209 | 175 |
| 2025-05 | 34 | 11 | 766 | 950 | 167 | 131 |
| 2025-06 | 42 | 10 | 1062 | 1469 | 264 | 165 |
| 2025-07 | 40 | 6 | 1101 | 1438 | 314 | 197 |
| 2025-08 | 39 | 12 | 1226 | 1508 | 274 | 237 |
| 2025-09 | 34 | 12 | 1084 | 1416 | 244 | 212 |

### Terminal → municipio (inferido por nombre)

| terminal | ciudad_en_nombre | municipio_inferido | nombre_divipola | metodo |
|---|---|---|---|---|
| T.T. DE CALI | CALI | 76001 | SANTIAGO DE CALI | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE TULÚA | TULUA | 76834 | TULUÁ | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE DUITAMA | DUITAMA | 15238 | DUITAMA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE FUSAGASUGA | FUSAGASUGA | 25290 | FUSAGASUGÁ | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE PEREIRA | PEREIRA | 66001 | PEREIRA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE BOGOTÁ SUR | BOGOTA | 11001 | BOGOTÁ, D.C. | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE ARMENIA | ARMENIA | 63001 | ARMENIA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE BOGOTÁ SALITRE | BOGOTA | 11001 | BOGOTÁ, D.C. | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE PLANETA RICA | PLANETA RICA | 23555 | PLANETA RICA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE TUNJA | TUNJA | 15001 | TUNJA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE CARTAGENA | CARTAGENA | 13001 | CARTAGENA DE INDIAS | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE GIRARDOT | GIRARDOT | 25307 | GIRARDOT | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE MEDELLÍN SUR | MEDELLIN | 05001 | MEDELLÍN | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE SANTA MARTA | SANTA MARTA | 47001 | SANTA MARTA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE ESPINAL | ESPINAL | 73268 | ESPINAL | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE AGUAZUL | AGUAZUL | 85010 | AGUAZUL | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE PASTO | PASTO | 52001 | PASTO | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE BUGA | BUGA | 76111 | GUADALAJARA DE BUGA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE FLORENCIA | FLORENCIA | 18001 | FLORENCIA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE GARZÓN | GARZON | 41298 | GARZÓN | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE BUCARAMANGA | BUCARAMANGA | 68001 | BUCARAMANGA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE CHIQUINQUIRÁ | CHIQUINQUIRA | 15176 | CHIQUINQUIRÁ | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE MANIZALES | MANIZALES | 17001 | MANIZALES | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE MONTERÍA | MONTERIA | 23001 | MONTERÍA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE NEIVA | NEIVA | 41001 | NEIVA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE BOGOTÁ NORTE | BOGOTA | 11001 | BOGOTÁ, D.C. | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE POPAYÁN | POPAYAN | 19001 | POPAYÁN | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE VILLAVICENCIO | VILLAVICENCIO | 50001 | VILLAVICENCIO | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE MEDELLÍN NORTE | MEDELLIN | 05001 | MEDELLÍN | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE SOGAMOSO | SOGAMOSO | 15759 | SOGAMOSO | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE VILLAGARZÓN | VILLAGARZON | 86885 | VILLAGARZÓN | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE APARTADÓ | APARTADO | 05045 | APARTADÓ | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE MELGAR | MELGAR | 73449 | MELGAR | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE PITALITO | PITALITO | 41551 | PITALITO | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE CÚCUTA | CUCUTA | 54001 | SAN JOSÉ DE CÚCUTA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE IPIALES | IPIALES | 52356 | IPIALES | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE BARRANQUILLA | BARRANQUILLA | 08001 | BARRANQUILLA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE IBAGUÉ | IBAGUE | 73001 | IBAGUÉ | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE AGUACHICA | AGUACHICA | 20011 | AGUACHICA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE OCAÑA | OCANA | 54498 | OCAÑA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE CAUCASIA | CAUCASIA | 05154 | CAUCASIA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE SAN GIL | SAN GIL | 68679 | SAN GIL | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE HONDA | HONDA | 73349 | HONDA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE LA PLATA | LA PLATA | 41396 | LA PLATA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE YARUMAL | YARUMAL | 05887 | YARUMAL | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE VALLEDUPAR | VALLEDUPAR | 20001 | VALLEDUPAR | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE BUENAVENTURA | BUENAVENTURA | 76109 | BUENAVENTURA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE SOCORRO | SOCORRO |  |  | NO CONFIRMADO (2 candidatos) |
| T.T. DE MAICAO | MAICAO | 44430 | MAICAO | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE PAMPLONA | PAMPLONA | 54518 | PAMPLONA | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE QUIBDO | QUIBDO | 27001 | QUIBDÓ | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |
| T.T. DE CARTAGENA NORTE | CARTAGENA | 13001 | CARTAGENA DE INDIAS | nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes |

### Despachos ORIGEN cuyo origen no es el municipio de la terminal (top 25)

| terminal | origen | filas | pasajeros | municipio_origen | departamento_origen | municipio_terminal | distancia_km_terminal_origen |
|---|---|---|---|---|---|---|---|
| T.T. DE SOCORRO | 68755 | 117,565 | 641,789 | SOCORRO | SANTANDER |  |  |
| T.T. DE VILLAGARZÓN | 86568 | 78,149 | 675,830 | PUERTO ASÍS | PUTUMAYO | VILLAGARZÓN | 59.7 |
| T.T. DE VILLAGARZÓN | 86571 | 36,290 | 227,618 | PUERTO GUZMÁN | PUTUMAYO | VILLAGARZÓN | 24.4 |
| T.T. DE VILLAGARZÓN | 86865 | 34,989 | 252,877 | VALLE DEL GUAMUEZ | PUTUMAYO | VILLAGARZÓN | 74.6 |
| T.T. DE ESPINAL | 73585 | 29,181 | 243,170 | PURIFICACIÓN | TOLIMA | ESPINAL | 33.2 |
| T.T. DE VILLAGARZÓN | 86320 | 21,744 | 255,877 | ORITO | PUTUMAYO | VILLAGARZÓN | 49.6 |
| T.T. DE VILLAGARZÓN | 05380 | 15,025 | 168,604 | LA ESTRELLA | ANTIOQUIA | VILLAGARZÓN | 579.2 |
| T.T. DE GARZÓN | 41006 | 14,866 | 161,213 | ACEVEDO | HUILA | GARZÓN | 52.3 |
| T.T. DE MELGAR | 25001 | 13,780 | 203,278 | AGUA DE DIOS | CUNDINAMARCA | MELGAR | 19.3 |
| T.T. DE ESPINAL | 73504 | 12,376 | 154,856 | ORTEGA | TOLIMA | ESPINAL | 44.5 |
| T.T. DE BUGA | 73449 | 11,978 | 39,771 | MELGAR | TOLIMA | GUADALAJARA DE BUGA | 186.9 |
| T.T. DE ESPINAL | 99773 | 11,890 | 183,607 | CUMARIBO | VICHADA | ESPINAL | 565.3 |
| T.T. DE MELGAR | 73226 | 9227 | 104,951 | CUNDAY | TOLIMA | MELGAR | 17 |
| T.T. DE ESPINAL | 73563 | 8289 | 80,285 | PRADO | TOLIMA | ESPINAL | 44.8 |
| T.T. DE ESPINAL | 73319 | 7755 | 92,691 | GUAMO | TOLIMA | ESPINAL | 16.2 |
| T.T. DE ESPINAL | 73168 | 6520 | 72,674 | CHAPARRAL | TOLIMA | ESPINAL | 81.4 |
| T.T. DE ESPINAL | 73555 | 5685 | 86,609 | PLANADAS | TOLIMA | ESPINAL | 135.4 |
| T.T. DE ESPINAL | 73616 | 4631 | 66,794 | RIOBLANCO | TOLIMA | ESPINAL | 108.9 |
| T.T. DE ESPINAL | 73236 | 3053 | 40,434 | DOLORES | TOLIMA | ESPINAL | 68.1 |
| T.T. DE ESPINAL | 73024 | 2620 | 36,573 | ALPUJARRA | TOLIMA | ESPINAL | 84.6 |
| T.T. DE MELGAR | 73873 | 2069 | 21,519 | VILLARRICA | TOLIMA | MELGAR | 30 |
| T.T. DE BUGA | 25001 | 1894 | 36,852 | AGUA DE DIOS | CUNDINAMARCA | GUADALAJARA DE BUGA | 188.3 |
| T.T. DE AGUAZUL | 85001 | 1827 | 25,926 | YOPAL | CASANARE | AGUAZUL | 23.9 |
| T.T. DE FLORENCIA | 18592 | 1712 | 21,002 | PUERTO RICO | CAQUETÁ | FLORENCIA | 59.8 |
| T.T. DE MELGAR | 73148 | 1451 | 25,158 | CARMEN DE APICALÁ | TOLIMA | MELGAR | 10.2 |

## 6. Tipo de despacho

| tipo | valido | filas | despachos | pasajeros | pct_filas_cero | pas_por_despacho | pct_origen_igual_municipio_terminal |
|---|---|---|---|---|---|---|---|
| ORIGEN | sí | 39,124,098 | 40,536,104 | 334,120,793 | 11.28 | 8.24 | 98.8 |
| TRANSITO | sí | 10,078,714 | 10,302,996 | 86,373,986 | 21.45 | 8.38 | 21.07 |

Por terminal (mayor % de tránsito primero):

| terminal | filas_origen | filas_transito | pasajeros_origen | pasajeros_transito | origen_con_origen_distinto_a_terminal | transito_con_origen_igual_a_terminal | pct_filas_transito | municipio_inferido | nombre_divipola |
|---|---|---|---|---|---|---|---|---|---|
| T.T. DE BOGOTÁ SUR | 69,445 | 1,063,524 | 610,903 | 7,575,410 | 0 | 1,063,524 | 93.9 | 11001 | BOGOTÁ, D.C. |
| T.T. DE AGUAZUL | 68,261 | 404,406 | 467,079 | 3,494,721 | 1943 | 1 | 85.6 | 85010 | AGUAZUL |
| T.T. DE HONDA | 193,029 | 650,566 | 1,009,995 | 4,219,445 | 6 | 57,974 | 77.1 | 73349 | HONDA |
| T.T. DE GARZÓN | 138,278 | 458,985 | 913,858 | 6,327,810 | 16,988 | 0 | 76.8 | 41298 | GARZÓN |
| T.T. DE ESPINAL | 233,665 | 598,244 | 1,957,952 | 4,147,589 | 96,946 | 0 | 71.9 | 73268 | ESPINAL |
| T.T. DE MELGAR | 272,399 | 607,178 | 1,341,231 | 4,296,515 | 29,994 | 0 | 69 | 73449 | MELGAR |
| T.T. DE TULÚA | 491,179 | 813,960 | 4,602,501 | 8,903,056 | 83 | 0 | 62.4 | 76834 | TULUÁ |
| T.T. DE BOGOTÁ NORTE | 696,864 | 905,836 | 5,973,746 | 5,405,273 | 0 | 905,836 | 56.5 | 11001 | BOGOTÁ, D.C. |
| T.T. DE CAUCASIA | 135,833 | 135,795 | 871,043 | 467,606 | 1 | 1 | 50 | 05154 | CAUCASIA |
| T.T. DE PLANETA RICA | 59,749 | 58,625 | 980,453 | 121,805 | 44 | 0 | 49.5 | 23555 | PLANETA RICA |
| T.T. DE AGUACHICA | 121,368 | 105,936 | 331,274 | 380,933 | 1 | 209 | 46.6 | 20011 | AGUACHICA |
| T.T. DE VILLAGARZÓN | 255,099 | 205,779 | 1,988,443 | 1,505,243 | 186,479 | 0 | 44.6 | 86885 | VILLAGARZÓN |
| T.T. DE FUSAGASUGA | 565,373 | 329,689 | 1,727,831 | 1,498,560 | 0 | 2766 | 36.8 | 25290 | FUSAGASUGÁ |
| T.T. DE SAN GIL | 155,415 | 82,657 | 557,936 | 241,361 | 802 | 0 | 34.7 | 68679 | SAN GIL |
| T.T. DE TUNJA | 1,096,277 | 472,463 | 7,165,757 | 5,368,886 | 0 | 948 | 30.1 | 15001 | TUNJA |
| T.T. DE POPAYÁN | 566,830 | 229,845 | 7,422,532 | 4,147,443 | 541 | 17,335 | 28.9 | 19001 | POPAYÁN |
| T.T. DE PAMPLONA | 102,392 | 41,212 | 559,160 | 224,308 | 0 | 1 | 28.7 | 54518 | PAMPLONA |
| T.T. DE BUGA | 658,990 | 254,335 | 5,987,865 | 2,335,477 | 15,718 | 1 | 27.8 | 76111 | GUADALAJARA DE BUGA |
| T.T. DE IBAGUÉ | 841,726 | 301,867 | 10,433,318 | 2,390,578 | 96 | 0 | 26.4 | 73001 | IBAGUÉ |
| T.T. DE DUITAMA | 980,006 | 311,073 | 9,217,487 | 3,091,887 | 70 | 4392 | 24.1 | 15238 | DUITAMA |
| T.T. DE SANTA MARTA | 674,974 | 143,685 | 5,000,438 | 1,210,593 | 6 | 7 | 17.6 | 47001 | SANTA MARTA |
| T.T. DE NEIVA | 846,384 | 176,329 | 8,423,539 | 4,530,371 | 40 | 5 | 17.2 | 41001 | NEIVA |
| T.T. DE PEREIRA | 2,057,696 | 405,582 | 17,626,666 | 2,468,605 | 0 | 13,908 | 16.5 | 66001 | PEREIRA |
| T.T. DE PITALITO | 595,229 | 116,346 | 3,650,277 | 1,505,860 | 110 | 16 | 16.4 | 41551 | PITALITO |
| T.T. DE CHIQUINQUIRÁ | 584,163 | 113,309 | 3,637,305 | 264,292 | 7 | 0 | 16.2 | 15176 | CHIQUINQUIRÁ |
| T.T. DE LA PLATA | 101,739 | 19,003 | 735,774 | 163,491 | 441 | 4 | 15.7 | 41396 | LA PLATA |
| T.T. DE GIRARDOT | 505,879 | 90,121 | 4,943,466 | 684,285 | 0 | 19 | 15.1 | 25307 | GIRARDOT |
| T.T. DE VILLAVICENCIO | 925,555 | 136,578 | 7,349,975 | 1,760,875 | 4 | 0 | 12.9 | 50001 | VILLAVICENCIO |
| T.T. DE PASTO | 1,003,497 | 127,062 | 9,526,536 | 1,347,821 | 91 | 0 | 11.2 | 52001 | PASTO |
| T.T. DE ARMENIA | 2,380,566 | 288,576 | 16,295,612 | 1,812,143 | 0 | 0 | 10.8 | 63001 | ARMENIA |
| T.T. DE BARRANQUILLA | 750,490 | 90,160 | 5,721,825 | 801,584 | 0 | 0 | 10.7 | 08001 | BARRANQUILLA |
| T.T. DE BUCARAMANGA | 740,596 | 67,558 | 7,704,285 | 511,100 | 1 | 0 | 8.4 | 68001 | BUCARAMANGA |
| T.T. DE VALLEDUPAR | 372,792 | 25,322 | 3,877,248 | 250,256 | 0 | 551 | 6.4 | 20001 | VALLEDUPAR |
| T.T. DE SOGAMOSO | 898,113 | 43,659 | 6,616,898 | 708,264 | 5 | 4 | 4.6 | 15759 | SOGAMOSO |
| T.T. DE OCAÑA | 146,361 | 6470 | 1,126,552 | 75,915 | 0 | 0 | 4.2 | 54498 | OCAÑA |
| T.T. DE MONTERÍA | 827,714 | 28,197 | 7,315,297 | 243,759 | 1 | 0 | 3.3 | 23001 | MONTERÍA |
| T.T. DE CALI | 3,901,476 | 111,301 | 35,708,521 | 1,157,527 | 0 | 54,080 | 2.8 | 76001 | SANTIAGO DE CALI |
| T.T. DE CARTAGENA | 1,040,469 | 26,816 | 9,611,896 | 301,911 | 3 | 0 | 2.5 | 13001 | CARTAGENA DE INDIAS |
| T.T. DE MANIZALES | 936,206 | 17,362 | 9,567,795 | 333,684 | 0 | 1 | 1.8 | 17001 | MANIZALES |
| T.T. DE FLORENCIA | 578,175 | 10,481 | 3,325,080 | 79,107 | 1721 | 0 | 1.8 | 18001 | FLORENCIA |
| T.T. DE SOCORRO | 117,687 | 494 | 642,637 | 1186 | 117,687 | 0 | 0.4 |  |  |
| T.T. DE IPIALES | 662,934 | 2328 | 6,109,544 | 17,451 | 0 | 2328 | 0.3 | 52356 | IPIALES |
| T.T. DE MEDELLÍN SUR | 998,449 | 0 | 8,164,553 | 0 | 0 | 0 | 0 | 05001 | MEDELLÍN |
| T.T. DE BOGOTÁ SALITRE | 4,501,536 | 0 | 33,530,397 | 0 | 0 | 0 | 0 | 11001 | BOGOTÁ, D.C. |
| T.T. DE CÚCUTA | 890,504 | 0 | 7,021,672 | 0 | 0 | 0 | 0 | 54001 | SAN JOSÉ DE CÚCUTA |
| T.T. DE APARTADÓ | 1,166,492 | 0 | 5,250,603 | 0 | 0 | 0 | 0 | 05045 | APARTADÓ |
| T.T. DE MEDELLÍN NORTE | 2,748,727 | 0 | 36,620,730 | 0 | 0 | 0 | 0 | 05001 | MEDELLÍN |
| T.T. DE YARUMAL | 109,973 | 0 | 916,453 | 0 | 0 | 0 | 0 | 05887 | YARUMAL |
| T.T. DE BUENAVENTURA | 160,674 | 0 | 1,394,021 | 0 | 0 | 0 | 0 | 76109 | BUENAVENTURA |
| T.T. DE MAICAO | 155,722 | 0 | 2,067,137 | 0 | 0 | 0 | 0 | 44430 | MAICAO |
| T.T. DE QUIBDO | 1242 | 0 | 14,934 | 0 | 0 | 0 | 0 | 27001 | QUIBDÓ |
| T.T. DE CARTAGENA NORTE | 39,906 | 0 | 502,763 | 0 | 0 | 0 | 0 | 13001 | CARTAGENA DE INDIAS |

Rutas O-D con más pasajeros en tránsito:

| municipio_origen | municipio_destino | pasajeros_origen | pasajeros_transito | despachos_origen | despachos | terminales |
|---|---|---|---|---|---|---|
| BOGOTÁ, D.C. | SANTIAGO DE CALI | 1,832,600 | 3,619,433 | 90,103 | 414,467 | 14 |
| BOGOTÁ, D.C. | SOGAMOSO | 1,418,517 | 3,199,969 | 198,645 | 538,898 | 5 |
| SOGAMOSO | BOGOTÁ, D.C. | 2,051,232 | 3,069,220 | 177,708 | 387,193 | 4 |
| SANTIAGO DE CALI | BOGOTÁ, D.C. | 1,760,550 | 2,671,933 | 87,348 | 296,115 | 13 |
| BOGOTÁ, D.C. | GIRARDOT | 1,475,227 | 2,432,177 | 266,133 | 641,650 | 7 |
| IPIALES | SANTIAGO DE CALI | 1,520,544 | 1,665,591 | 66,549 | 161,961 | 5 |
| YOPAL | BOGOTÁ, D.C. | 12,725 | 1,566,688 | 532 | 106,266 | 5 |
| BOGOTÁ, D.C. | IBAGUÉ | 1,243,782 | 1,551,792 | 177,434 | 432,338 | 9 |
| BOGOTÁ, D.C. | YOPAL | 577,161 | 1,508,690 | 41,644 | 171,504 | 7 |
| IBAGUÉ | BOGOTÁ, D.C. | 2,486,542 | 1,092,006 | 170,012 | 261,947 | 7 |
| GIRARDOT | BOGOTÁ, D.C. | 2,426,672 | 1,073,709 | 264,319 | 408,807 | 6 |
| BOGOTÁ, D.C. | NEIVA | 954,922 | 1,008,964 | 82,166 | 250,722 | 9 |
| SANTIAGO DE CALI | IPIALES | 1,741,311 | 906,458 | 73,948 | 158,667 | 4 |
| MALAMBO | SAN ANDRÉS DE TUMACO | 0 | 899,335 | 0 | 90,349 | 1 |
| BOGOTÁ, D.C. | PEREIRA | 892,101 | 804,218 | 51,778 | 167,110 | 11 |

## 7. Rutas

Resumen: {'od_todas': 3614, 'od_solo_origen': 1995, 'terminal_od': 5869, 'od_tipo': 4534, 'od_con_origen_y_transito': 920, 'od_con_codigo_desconocido': 6, 'rutas_50_80_90_pct_pasajeros_origen': [112, 355, 562], 'rutas_origen_con_sentido_inverso': 851, 'rutas_v1_95pct_dias': 853, 'rutas_v1_365_o_mas_y_mas_de_un_tramo': 729, 'rutas_largas_sin_rastro_intermedio': 96, 'pasajeros_origen_rutas_largas_sin_rastro': 11174128, 'largas_mas_de_km': 300, 'rutas_largas': 278, 'rutas_largas_con_homonimo_a_menos_de_100km': 8, 'pasajeros_origen_rutas_largas_con_homonimo_cercano': 1122521, 'rutas_origen_con_inverso_origen': 572}

Top 20 por pasajeros (solo ORIGEN):

| municipio_origen | municipio_destino | origen | destino | filas | despachos | pasajeros | pasajeros_origen | distancia_km | v1_pct_dias_con_registro | v1_tramos | sentido_inverso_existe |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MEDELLÍN | RIONEGRO | 05001 | 05615 | 524,469 | 537,708 | 4,485,297 | 4,485,297 | 25.2 | 100 | 1 | no |
| SANTIAGO DE CALI | PUEBLOVIEJO | 76001 | 47570 | 491,219 | 514,679 | 3,913,130 | 3,796,646 | 878.4 | 97.8 | 2 | no |
| VILLAVICENCIO | BOGOTÁ, D.C. | 50001 | 11001 | 241,881 | 292,407 | 3,686,831 | 3,686,831 | 79.1 | 99.6 | 1 | sí |
| PEREIRA | ARMENIA | 66001 | 63001 | 261,854 | 271,555 | 3,276,746 | 3,275,967 | 30.2 | 100 | 1 | sí |
| BOGOTÁ, D.C. | SIBATÉ | 11001 | 25740 | 859,958 | 891,946 | 3,200,710 | 3,200,710 | 24.1 | 100 | 1 | no |
| ARMENIA | LA TEBAIDA | 63001 | 63401 | 339,404 | 345,873 | 3,162,340 | 3,162,340 | 14.9 | 100 | 1 | no |
| PEREIRA | SANTA ROSA DE CABAL | 66001 | 66682 | 674,211 | 716,893 | 2,965,225 | 2,965,225 | 13.3 | 99.8 | 1 | no |
| MEDELLÍN | MARINILLA | 05001 | 05440 | 153,482 | 154,531 | 2,499,335 | 2,499,335 | 28 | 100 | 1 | no |
| IBAGUÉ | BOGOTÁ, D.C. | 73001 | 11001 | 259,666 | 261,947 | 3,578,548 | 2,486,542 | 122.9 | 100 | 1 | sí |
| DUITAMA | SOGAMOSO | 15238 | 15759 | 270,105 | 297,985 | 2,486,116 | 2,485,000 | 16.1 | 99.9 | 1 | sí |
| GIRARDOT | BOGOTÁ, D.C. | 25307 | 11001 | 374,950 | 408,807 | 3,500,381 | 2,426,672 | 85.3 | 100 | 1 | sí |
| SANTIAGO DE CALI | YUMBO | 76001 | 76892 | 265,012 | 366,718 | 2,387,942 | 2,387,942 | 14.3 | 96.5 | 3 | no |
| PASTO | IPIALES | 52001 | 52356 | 180,379 | 199,729 | 2,279,352 | 2,264,845 | 59.2 | 99.2 | 1 | sí |
| IPIALES | PASTO | 52356 | 52001 | 196,204 | 204,664 | 2,291,282 | 2,246,306 | 59.2 | 98.7 | 2 | sí |
| PEREIRA | CARTAGO | 66001 | 76147 | 178,686 | 184,049 | 2,143,163 | 2,142,327 | 23.7 | 100 | 1 | sí |
| APARTADÓ | TURBO | 05045 | 05837 | 551,519 | 572,794 | 2,126,615 | 2,126,615 | 25.7 | 99.5 | 1 | no |
| CARTAGENA DE INDIAS | ARJONA | 13001 | 13052 | 263,430 | 282,953 | 2,077,058 | 2,077,058 | 21.9 | 99.9 | 1 | no |
| SOGAMOSO | BOGOTÁ, D.C. | 15759 | 11001 | 370,587 | 387,193 | 5,120,452 | 2,051,232 | 177.3 | 99.6 | 1 | sí |
| CARTAGENA DE INDIAS | BARRANQUILLA | 13001 | 08001 | 153,251 | 156,206 | 1,960,328 | 1,960,217 | 99.4 | 100 | 1 | sí |
| APARTADÓ | CHIGORODÓ | 05045 | 05172 | 381,601 | 402,314 | 1,872,803 | 1,872,803 | 24.9 | 99.5 | 1 | no |

Top 20 por filas (todas):

| municipio_origen | municipio_destino | origen | destino | filas | despachos | pasajeros | pasajeros_origen |
|---|---|---|---|---|---|---|---|
| BOGOTÁ, D.C. | SIBATÉ | 11001 | 25740 | 859,958 | 891,946 | 3,200,710 | 3,200,710 |
| PEREIRA | SANTA ROSA DE CABAL | 66001 | 66682 | 674,211 | 716,893 | 2,965,225 | 2,965,225 |
| BOGOTÁ, D.C. | GIRARDOT | 11001 | 25307 | 633,169 | 641,650 | 3,907,404 | 1,475,227 |
| APARTADÓ | TURBO | 05045 | 05837 | 551,519 | 572,794 | 2,126,615 | 2,126,615 |
| BOGOTÁ, D.C. | SOGAMOSO | 11001 | 15759 | 527,830 | 538,898 | 4,618,486 | 1,418,517 |
| MEDELLÍN | RIONEGRO | 05001 | 05615 | 524,469 | 537,708 | 4,485,297 | 4,485,297 |
| SANTIAGO DE CALI | PUEBLOVIEJO | 76001 | 47570 | 491,219 | 514,679 | 3,913,130 | 3,796,646 |
| BOGOTÁ, D.C. | IBAGUÉ | 11001 | 73001 | 428,394 | 432,338 | 2,795,574 | 1,243,782 |
| BOGOTÁ, D.C. | SANTIAGO DE CALI | 11001 | 76001 | 407,812 | 414,467 | 5,452,033 | 1,832,600 |
| APARTADÓ | CHIGORODÓ | 05045 | 05172 | 381,601 | 402,314 | 1,872,803 | 1,872,803 |
| GIRARDOT | BOGOTÁ, D.C. | 25307 | 11001 | 374,950 | 408,807 | 3,500,381 | 2,426,672 |
| SOGAMOSO | BOGOTÁ, D.C. | 15759 | 11001 | 370,587 | 387,193 | 5,120,452 | 2,051,232 |
| ARMENIA | MONTENEGRO | 63001 | 63470 | 362,296 | 373,354 | 1,273,435 | 1,273,435 |
| ARMENIA | LA TEBAIDA | 63001 | 63401 | 339,404 | 345,873 | 3,162,340 | 3,162,340 |
| ARMENIA | CALARCÁ | 63001 | 63130 | 337,892 | 347,052 | 1,395,305 | 1,395,305 |
| ARMENIA | CIRCASIA | 63001 | 63190 | 298,745 | 302,824 | 930,685 | 930,685 |
| SANTIAGO DE CALI | BOGOTÁ, D.C. | 76001 | 11001 | 292,584 | 296,115 | 4,432,483 | 1,760,550 |
| BOGOTÁ, D.C. | FUSAGASUGÁ | 11001 | 25290 | 285,303 | 287,307 | 1,416,680 | 623,497 |
| DUITAMA | SOGAMOSO | 15238 | 15759 | 270,105 | 297,985 | 2,486,116 | 2,485,000 |
| SANTA MARTA | CIÉNAGA | 47001 | 47189 | 268,836 | 277,608 | 815,445 | 815,445 |

Top 20 por despachos (todas):

| municipio_origen | municipio_destino | origen | destino | filas | despachos | pasajeros | pasajeros_origen |
|---|---|---|---|---|---|---|---|
| BOGOTÁ, D.C. | SIBATÉ | 11001 | 25740 | 859,958 | 891,946 | 3,200,710 | 3,200,710 |
| PEREIRA | SANTA ROSA DE CABAL | 66001 | 66682 | 674,211 | 716,893 | 2,965,225 | 2,965,225 |
| BOGOTÁ, D.C. | GIRARDOT | 11001 | 25307 | 633,169 | 641,650 | 3,907,404 | 1,475,227 |
| APARTADÓ | TURBO | 05045 | 05837 | 551,519 | 572,794 | 2,126,615 | 2,126,615 |
| BOGOTÁ, D.C. | SOGAMOSO | 11001 | 15759 | 527,830 | 538,898 | 4,618,486 | 1,418,517 |
| MEDELLÍN | RIONEGRO | 05001 | 05615 | 524,469 | 537,708 | 4,485,297 | 4,485,297 |
| SANTIAGO DE CALI | PUEBLOVIEJO | 76001 | 47570 | 491,219 | 514,679 | 3,913,130 | 3,796,646 |
| BOGOTÁ, D.C. | IBAGUÉ | 11001 | 73001 | 428,394 | 432,338 | 2,795,574 | 1,243,782 |
| BOGOTÁ, D.C. | SANTIAGO DE CALI | 11001 | 76001 | 407,812 | 414,467 | 5,452,033 | 1,832,600 |
| GIRARDOT | BOGOTÁ, D.C. | 25307 | 11001 | 374,950 | 408,807 | 3,500,381 | 2,426,672 |
| APARTADÓ | CHIGORODÓ | 05045 | 05172 | 381,601 | 402,314 | 1,872,803 | 1,872,803 |
| SOGAMOSO | BOGOTÁ, D.C. | 15759 | 11001 | 370,587 | 387,193 | 5,120,452 | 2,051,232 |
| ARMENIA | MONTENEGRO | 63001 | 63470 | 362,296 | 373,354 | 1,273,435 | 1,273,435 |
| SANTIAGO DE CALI | YUMBO | 76001 | 76892 | 265,012 | 366,718 | 2,387,942 | 2,387,942 |
| ARMENIA | CALARCÁ | 63001 | 63130 | 337,892 | 347,052 | 1,395,305 | 1,395,305 |
| ARMENIA | LA TEBAIDA | 63001 | 63401 | 339,404 | 345,873 | 3,162,340 | 3,162,340 |
| ARMENIA | CIRCASIA | 63001 | 63190 | 298,745 | 302,824 | 930,685 | 930,685 |
| DUITAMA | SOGAMOSO | 15238 | 15759 | 270,105 | 297,985 | 2,486,116 | 2,485,000 |
| SANTIAGO DE CALI | BOGOTÁ, D.C. | 76001 | 11001 | 292,584 | 296,115 | 4,432,483 | 1,760,550 |
| VILLAVICENCIO | BOGOTÁ, D.C. | 50001 | 11001 | 241,881 | 292,407 | 3,686,831 | 3,686,831 |

Distribución del historial (rutas ORIGEN, días con registro en la ventana principal):

| dias_con_registro_2021-01-01_a_2023-12-31 | rutas |
|---|---|
| 0–30 | 408 |
| 31–180 | 138 |
| 181–365 | 90 |
| 366–730 | 145 |
| 731–1000 | 252 |
| 1001–1050 | 184 |
| 1051–1095 | 778 |

Rutas largas (> 300 km en línea recta entre las coordenadas DIVIPOLA) con más despachos por día, y homónimo DIVIPOLA más cercano al origen (pista, no reasignación):

| origen | municipio_origen | destino | municipio_destino | distancia_km | despachos_origen_por_dia_registrado | pas_por_despacho_origen | pasajeros_origen | dias_con_registro | filas_transito | terminales | sin_rastro_intermedio | homonimo_mas_cercano | homonimo_nombre | homonimo_km_al_origen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 76001 | SANTIAGO DE CALI | 47570 | PUEBLOVIEJO | 878.4 | 331.6 | 7.6 | 3,796,646 | 1499 | 16,954 | 1 | sí |  |  |  |
| 76001 | SANTIAGO DE CALI | 70713 | SAN ONOFRE | 711.7 | 97.9 | 11.3 | 1,640,445 | 1481 | 0 | 1 | sí |  |  |  |
| 76001 | SANTIAGO DE CALI | 08141 | CANDELARIA | 804.4 | 78.3 | 6.2 | 709,153 | 1472 | 0 | 1 | sí | 76130 | CANDELARIA (VALLE DEL CAUCA) | 19.4 |
| 76001 | SANTIAGO DE CALI | 15518 | PAJARITO | 472.1 | 69.5 | 8.3 | 843,740 | 1468 | 0 | 1 | sí |  |  |  |
| 76001 | SANTIAGO DE CALI | 70110 | BUENAVISTA | 678.6 | 64.4 | 9.3 | 604,697 | 1011 | 0 | 1 | sí | 63111 | BUENAVISTA (QUINDÍO) | 136.4 |
| 11001 | BOGOTÁ, D.C. | 76001 | SANTIAGO DE CALI | 301 | 60.1 | 20.3 | 1,832,600 | 1498 | 319,406 | 14 | no |  |  |  |
| 76001 | SANTIAGO DE CALI | 11001 | BOGOTÁ, D.C. | 301 | 58.5 | 20.2 | 1,760,550 | 1494 | 206,173 | 13 | no |  |  |  |
| 76111 | GUADALAJARA DE BUGA | 47570 | PUEBLOVIEJO | 819.5 | 52 | 9.1 | 163,918 | 346 | 0 | 1 | sí |  |  |  |
| 76001 | SANTIAGO DE CALI | 52356 | IPIALES | 313.5 | 50.1 | 23.5 | 1,741,311 | 1476 | 76,954 | 4 | no |  |  |  |
| 76001 | SANTIAGO DE CALI | 18756 | SOLANO | 333.1 | 45.9 | 6.5 | 439,903 | 1481 | 0 | 1 | sí |  |  |  |
| 52356 | IPIALES | 76001 | SANTIAGO DE CALI | 313.5 | 43.9 | 22.8 | 1,520,544 | 1517 | 85,940 | 5 | no |  |  |  |
| 54001 | SAN JOSÉ DE CÚCUTA | 11001 | BOGOTÁ, D.C. | 402.9 | 43.1 | 15.9 | 1,040,931 | 1522 | 32,538 | 10 | no |  |  |  |
| 11001 | BOGOTÁ, D.C. | 54001 | SAN JOSÉ DE CÚCUTA | 402.9 | 41.1 | 21.9 | 1,372,935 | 1525 | 107,469 | 11 | no |  |  |  |
| 76001 | SANTIAGO DE CALI | 05120 | CÁCERES | 480.8 | 35.8 | 8.2 | 382,151 | 1298 | 0 | 1 | sí |  |  |  |
| 05001 | MEDELLÍN | 76001 | SANTIAGO DE CALI | 331.8 | 31.9 | 23 | 1,090,114 | 1484 | 19,356 | 7 | no |  |  |  |
| 76001 | SANTIAGO DE CALI | 05001 | MEDELLÍN | 331.8 | 31.8 | 19.7 | 933,819 | 1490 | 42,668 | 7 | no |  |  |  |
| 18001 | FLORENCIA | 08433 | MALAMBO | 1031 | 31 | 6.4 | 84,574 | 424 | 0 | 1 | sí |  |  |  |
| 05001 | MEDELLÍN | 52696 | SANTA BÁRBARA | 498.9 | 26.8 | 5.4 | 59,625 | 414 | 0 | 1 | sí | 05679 | SANTA BÁRBARA (ANTIOQUIA) | 41.3 |
| 41001 | NEIVA | 20517 | PAILITAS | 694.3 | 25.5 | 14.4 | 458,550 | 1250 | 0 | 1 | sí |  |  |  |
| 11001 | BOGOTÁ, D.C. | 13001 | CARTAGENA DE INDIAS | 655.9 | 25.2 | 21 | 802,894 | 1521 | 64,413 | 11 | no |  |  |  |
| 41551 | PITALITO | 17524 | PALESTINA | 355.1 | 23.6 | 4.8 | 48,076 | 421 | 0 | 1 | sí | 41530 | PALESTINA (HUILA) | 17.1 |
| 76001 | SANTIAGO DE CALI | 52835 | SAN ANDRÉS DE TUMACO | 306.5 | 23.1 | 10 | 342,359 | 1481 | 3041 | 3 | no |  |  |  |
| 11001 | BOGOTÁ, D.C. | 47001 | SANTA MARTA | 729 | 22.3 | 22.4 | 758,247 | 1516 | 23,036 | 10 | no |  |  |  |
| 44430 | MAICAO | 13001 | CARTAGENA DE INDIAS | 372 | 21.9 | 12.9 | 431,346 | 1528 | 7752 | 3 | no |  |  |  |
| 41551 | PITALITO | 11001 | BOGOTÁ, D.C. | 378.4 | 20.4 | 15.7 | 480,031 | 1498 | 27,716 | 4 | no |  |  |  |

Rutas largas sin rastro intermedio (una sola terminal las reporta), por municipio de origen:

| origen | municipio_origen | rutas | pasajeros_origen | pct_de_pasajeros_origen_del_municipio |
|---|---|---|---|---|
| 76001 | SANTIAGO DE CALI | 14 | 9,040,407 | 25.3 |
| 41001 | NEIVA | 5 | 460,075 | 5.5 |
| 05001 | MEDELLÍN | 5 | 419,642 | 0.9 |
| 41298 | GARZÓN | 10 | 386,606 | 52.8 |
| 99773 | CUMARIBO | 3 | 183,607 | 100 |
| 76111 | GUADALAJARA DE BUGA | 2 | 165,581 | 2.8 |
| 18001 | FLORENCIA | 10 | 137,177 | 4.2 |
| 08001 | BARRANQUILLA | 2 | 70,943 | 1.2 |
| 44430 | MAICAO | 4 | 66,071 | 3.2 |
| 41551 | PITALITO | 5 | 57,678 | 1.6 |
| 20011 | AGUACHICA | 4 | 53,562 | 16.2 |
| 05380 | LA ESTRELLA | 4 | 36,971 | 21.9 |
| 66001 | PEREIRA | 1 | 19,971 | 0.1 |
| 50001 | VILLAVICENCIO | 2 | 18,578 | 0.3 |
| 19001 | POPAYÁN | 2 | 16,507 | 0.2 |

Rutas que solo aparecen como TRANSITO (top 15 por pasajeros):

| origen | municipio_origen | destino | municipio_destino | pasajeros_transito | despachos | distancia_km | terminales_que_reportan |
|---|---|---|---|---|---|---|---|
| 08433 | MALAMBO | 52835 | SAN ANDRÉS DE TUMACO | 899,335 | 90,349 | 1098 | T.T. DE GARZÓN |
| 76147 | CARTAGO | 17001 | MANIZALES | 721,886 | 84,128 | 59.5 | T.T. DE PEREIRA |
| 08433 | MALAMBO | 11001 | BOGOTÁ, D.C. | 689,209 | 29,067 | 694.2 | T.T. DE BUGA, T.T. DE GARZÓN, T.T. DE MELGAR |
| 41001 | NEIVA | 13430 | MAGANGUÉ | 672,412 | 51,123 | 705.9 | T.T. DE GARZÓN |
| 13430 | MAGANGUÉ | 41001 | NEIVA | 650,105 | 54,120 | 705.9 | T.T. DE GARZÓN |
| 41001 | NEIVA | 08433 | MALAMBO | 641,913 | 67,069 | 882.6 | T.T. DE GARZÓN |
| 73275 | FLANDES | 73449 | MELGAR | 553,871 | 73,557 | 21.3 | T.T. DE GIRARDOT |
| 76736 | SEVILLA | 76001 | SANTIAGO DE CALI | 541,534 | 55,492 | 115.6 | T.T. DE TULÚA, T.T. DE PEREIRA, T.T. DE BUGA |
| 76001 | SANTIAGO DE CALI | 76736 | SEVILLA | 515,592 | 71,555 | 115.6 | T.T. DE TULÚA, T.T. DE PEREIRA, T.T. DE BUGA |
| 13430 | MAGANGUÉ | 11001 | BOGOTÁ, D.C. | 310,453 | 12,990 | 518.3 | T.T. DE PLANETA RICA, T.T. DE GARZÓN, T.T. DE CAUCASIA |
| 17380 | LA DORADA | 73001 | IBAGUÉ | 291,984 | 48,609 | 128.3 | T.T. DE HONDA |
| 76001 | SANTIAGO DE CALI | 18001 | FLORENCIA | 288,926 | 19,772 | 223.9 | T.T. DE TULÚA, T.T. DE ARMENIA, T.T. DE ESPINAL, T.T. DE BUGA, T.T. DE GARZÓN, T.T. DE NEIVA, T.T. DE PITALITO, T.T. DE IBAGUÉ |
| 76147 | CARTAGO | 76111 | GUADALAJARA DE BUGA | 226,020 | 44,883 | 102.4 | T.T. DE TULÚA |
| 41001 | NEIVA | 13458 | MONTECRISTO | 223,223 | 18,666 | 602.8 | T.T. DE GARZÓN |
| 86001 | MOCOA | 86568 | PUERTO ASÍS | 205,298 | 34,808 | 73.9 | T.T. DE VILLAGARZÓN, T.T. DE PITALITO, T.T. DE IBAGUÉ |

### Caso: Cali → 47570

Por terminal, tipo, clase y nivel:

| terminal | tipo | clase | nivel | filas | pasajeros |
|---|---|---|---|---|---|
| T.T. DE CALI | ORIGEN | AUTOMOVIL | BASICO | 22 | 35 |
| T.T. DE CALI | ORIGEN | BUS | BASICO | 347,415 | 2,897,404 |
| T.T. DE CALI | ORIGEN | BUSETA | BASICO | 67,629 | 496,129 |
| T.T. DE CALI | ORIGEN | CAMIONETA | BASICO | 11 | 58 |
| T.T. DE CALI | ORIGEN | MICROBUS | BASICO | 59,188 | 403,020 |
| T.T. DE CALI | TRANSITO | BUS | BASICO | 573 | 6084 |
| T.T. DE CALI | TRANSITO | BUSETA | BASICO | 3168 | 20,325 |
| T.T. DE CALI | TRANSITO | MICROBUS | BASICO | 13,213 | 90,075 |

Horas de despacho (filas):

| hora | filas |
|---|---|
| 00 | 446 |
| 01 | 46 |
| 02 | 22 |
| 03 | 1498 |
| 04 | 10,368 |
| 05 | 18,567 |
| 06 | 31,363 |
| 07 | 33,599 |
| 08 | 34,751 |
| 09 | 32,726 |
| 10 | 30,685 |
| 11 | 29,588 |
| 12 | 30,431 |
| 13 | 28,662 |
| 14 | 29,654 |
| 15 | 31,324 |
| 16 | 32,863 |
| 17 | 35,398 |
| 18 | 30,594 |
| 19 | 22,086 |
| 20 | 16,125 |
| 21 | 9001 |
| 22 | 1296 |
| 23 | 126 |

Otras rutas con destino 47570:

| origen | municipio_origen | filas | pasajeros | distancia_km |
|---|---|---|---|---|
| 76001 | SANTIAGO DE CALI | 491,219 | 3,913,130 | 878.4 |
| 76111 | GUADALAJARA DE BUGA | 17,395 | 163,918 | 819.5 |

Rutas ORIGEN desde Cali (top 20 por pasajeros):

| destino | municipio_destino | distancia_km | pasajeros_origen | despachos_origen | dias_con_registro | despachos_origen_por_dia_registrado | pas_por_despacho_origen | filas_transito | terminales | primera_fecha | ultima_fecha |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 47570 | PUEBLOVIEJO | 878.4 | 3,796,646 | 497,042 | 1499 | 331.6 | 7.6 | 16,954 | 1 | 2020-12-31 | 2026-04-07 |
| 76892 | YUMBO | 14.3 | 2,387,942 | 366,718 | 1484 | 247.1 | 6.5 | 0 | 1 | 2021-01-01 | 2026-04-07 |
| 76364 | JAMUNDÍ | 17.3 | 1,865,484 | 268,583 | 1504 | 178.6 | 6.9 | 317 | 1 | 2021-01-01 | 2026-04-07 |
| 41001 | NEIVA | 148 | 1,843,172 | 216,954 | 1475 | 147.1 | 8.5 | 13,327 | 8 | 2021-01-01 | 2026-04-07 |
| 11001 | BOGOTÁ, D.C. | 301 | 1,760,550 | 87,348 | 1494 | 58.5 | 20.2 | 206,173 | 13 | 2021-01-01 | 2026-04-07 |
| 52356 | IPIALES | 313.5 | 1,741,311 | 73,948 | 1476 | 50.1 | 23.5 | 76,954 | 4 | 2021-01-01 | 2026-04-07 |
| 19698 | SANTANDER DE QUILICHAO | 44.5 | 1,646,400 | 238,864 | 1501 | 159.1 | 6.9 | 0 | 1 | 2020-12-31 | 2026-04-07 |
| 70713 | SAN ONOFRE | 711.7 | 1,640,445 | 144,987 | 1481 | 97.9 | 11.3 | 0 | 1 | 2021-01-01 | 2026-04-07 |
| 76520 | PALMIRA | 28 | 1,555,526 | 190,923 | 1502 | 127.1 | 8.1 | 2343 | 2 | 2021-01-01 | 2026-04-07 |
| 76111 | GUADALAJARA DE BUGA | 59.5 | 1,412,689 | 147,625 | 1474 | 100.2 | 9.6 | 0 | 1 | 2021-01-01 | 2026-04-07 |
| 76130 | CANDELARIA | 19.4 | 1,303,700 | 213,412 | 1478 | 144.4 | 6.1 | 36,708 | 1 | 2020-12-31 | 2026-04-07 |
| 19001 | POPAYÁN | 106.4 | 1,279,950 | 191,525 | 1502 | 127.5 | 6.7 | 35 | 3 | 2020-12-31 | 2026-04-07 |
| 76834 | TULUÁ | 82.9 | 1,241,728 | 112,281 | 1478 | 76 | 11.1 | 6478 | 2 | 2020-12-31 | 2026-04-07 |
| 05001 | MEDELLÍN | 331.8 | 933,819 | 47,387 | 1490 | 31.8 | 19.7 | 42,668 | 7 | 2021-01-01 | 2026-04-07 |
| 15518 | PAJARITO | 472.1 | 843,740 | 102,070 | 1468 | 69.5 | 8.3 | 0 | 1 | 2020-12-31 | 2026-04-07 |
| 76233 | DAGUA | 32.9 | 843,075 | 102,732 | 1484 | 69.2 | 8.2 | 0 | 1 | 2021-01-01 | 2026-04-07 |
| 66001 | PEREIRA | 178.4 | 777,488 | 80,693 | 1484 | 54.4 | 9.6 | 38,809 | 7 | 2021-01-01 | 2026-04-07 |
| 08141 | CANDELARIA | 804.4 | 709,153 | 115,255 | 1472 | 78.3 | 6.2 | 0 | 1 | 2021-01-02 | 2026-04-07 |
| 70110 | BUENAVISTA | 678.6 | 604,697 | 65,077 | 1011 | 64.4 | 9.3 | 0 | 1 | 2022-05-23 | 2026-04-07 |
| 63001 | ARMENIA | 155.8 | 513,868 | 53,651 | 1481 | 36.2 | 9.6 | 49,816 | 6 | 2021-01-01 | 2026-04-07 |

## 8. Cobertura temporal

Definiciones usadas por ruta (despachos ORIGEN): `dias_con_demanda` = hay filas y la suma de pasajeros > 0; `dias_cero_observado` = hay filas pero suman 0 pasajeros; `dias_ausencia_registros` = no hay filas de la ruta, pero al menos una de sus terminales reportó ese día; `dias_sin_cobertura_terminal` = ninguna de sus terminales reportó; `dias_en_periodo_incompleto` = días marcados como incompletos a nivel de todo el dataset.

Cobertura de las 20 rutas con más pasajeros:

| municipio_origen | municipio_destino | v1_dias_con_demanda | v1_dias_cero_observado | v1_dias_ausencia_registros | v1_dias_sin_cobertura_terminal | v1_dias_en_periodo_incompleto | v1_tramos | v1_hueco_max | v2_dias_con_demanda | v2_dias_cero_observado | v2_dias_ausencia_registros | v2_dias_sin_cobertura_terminal | v2_dias_en_periodo_incompleto | v2_tramos | v2_hueco_max | v1_pct_dias_con_registro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MEDELLÍN | RIONEGRO | 1093 | 2 | 0 | 0 | 0 | 1 | 0 | 409 | 7 | 13 | 33 | 38 | 4 | 19 | 100 |
| SANTIAGO DE CALI | PUEBLOVIEJO | 1071 | 0 | 17 | 7 | 0 | 2 | 16 | 427 | 0 | 3 | 32 | 38 | 2 | 32 | 97.8 |
| VILLAVICENCIO | BOGOTÁ, D.C. | 1087 | 4 | 1 | 3 | 0 | 1 | 3 | 431 | 3 | 0 | 28 | 38 | 2 | 18 | 99.6 |
| PEREIRA | ARMENIA | 1095 | 0 | 0 | 0 | 0 | 1 | 0 | 420 | 0 | 13 | 29 | 38 | 2 | 32 | 100 |
| BOGOTÁ, D.C. | SIBATÉ | 852 | 243 | 0 | 0 | 0 | 1 | 0 | 425 | 10 | 6 | 21 | 38 | 2 | 19 | 100 |
| ARMENIA | LA TEBAIDA | 1095 | 0 | 0 | 0 | 0 | 1 | 0 | 427 | 0 | 4 | 31 | 38 | 2 | 32 | 100 |
| PEREIRA | SANTA ROSA DE CABAL | 1093 | 0 | 2 | 0 | 0 | 1 | 1 | 420 | 0 | 13 | 29 | 38 | 2 | 32 | 99.8 |
| MEDELLÍN | MARINILLA | 1092 | 3 | 0 | 0 | 0 | 1 | 0 | 408 | 5 | 15 | 34 | 38 | 3 | 32 | 100 |
| IBAGUÉ | BOGOTÁ, D.C. | 1092 | 3 | 0 | 0 | 0 | 1 | 0 | 421 | 0 | 12 | 29 | 38 | 2 | 32 | 100 |
| DUITAMA | SOGAMOSO | 1087 | 7 | 1 | 0 | 0 | 1 | 1 | 410 | 11 | 16 | 25 | 38 | 2 | 19 | 99.9 |
| GIRARDOT | BOGOTÁ, D.C. | 1093 | 2 | 0 | 0 | 0 | 1 | 0 | 423 | 7 | 12 | 20 | 38 | 2 | 19 | 100 |
| SANTIAGO DE CALI | YUMBO | 1056 | 1 | 31 | 7 | 0 | 3 | 15 | 427 | 0 | 3 | 32 | 38 | 2 | 32 | 96.5 |
| PASTO | IPIALES | 1086 | 0 | 8 | 1 | 0 | 1 | 6 | 426 | 0 | 4 | 32 | 38 | 2 | 32 | 99.2 |
| IPIALES | PASTO | 1081 | 0 | 2 | 12 | 0 | 2 | 13 | 426 | 0 | 0 | 36 | 38 | 2 | 32 | 98.7 |
| PEREIRA | CARTAGO | 1095 | 0 | 0 | 0 | 0 | 1 | 0 | 428 | 0 | 5 | 29 | 38 | 2 | 20 | 100 |
| APARTADÓ | TURBO | 1028 | 62 | 0 | 5 | 0 | 1 | 3 | 431 | 7 | 0 | 24 | 38 | 2 | 19 | 99.5 |
| CARTAGENA DE INDIAS | ARJONA | 1091 | 3 | 1 | 0 | 0 | 1 | 1 | 421 | 3 | 15 | 23 | 38 | 3 | 24 | 99.9 |
| SOGAMOSO | BOGOTÁ, D.C. | 1089 | 2 | 4 | 0 | 0 | 1 | 4 | 425 | 11 | 2 | 24 | 38 | 2 | 18 | 99.6 |
| CARTAGENA DE INDIAS | BARRANQUILLA | 1093 | 2 | 0 | 0 | 0 | 1 | 0 | 424 | 1 | 14 | 23 | 38 | 3 | 22 | 100 |
| APARTADÓ | CHIGORODÓ | 1024 | 66 | 0 | 5 | 0 | 1 | 3 | 424 | 12 | 2 | 24 | 38 | 2 | 19 | 99.5 |

Terminales con menos días en la ventana principal:

| terminal | dias_con_registro | primera_fecha | ultima_fecha | dias_v1 | dias_v2 |
|---|---|---|---|---|---|
| T.T. DE QUIBDO | 25 | 2020-11-06 | 2020-11-30 | 0 | 0 |
| T.T. DE CARTAGENA NORTE | 768 | 2022-11-21 | 2026-04-06 | 346 | 421 |
| T.T. DE PAMPLONA | 1253 | 2020-11-26 | 2026-02-24 | 485 | 416 |
| T.T. DE YARUMAL | 993 | 2022-06-17 | 2026-04-06 | 563 | 430 |
| T.T. DE PLANETA RICA | 1073 | 2022-04-01 | 2026-04-06 | 638 | 433 |
| T.T. DE POPAYÁN | 1427 | 2020-01-05 | 2026-04-07 | 964 | 431 |
| T.T. DE BUCARAMANGA | 1466 | 2021-01-01 | 2026-04-07 | 1054 | 412 |
| T.T. DE BUENAVENTURA | 1558 | 2020-07-17 | 2026-04-06 | 1058 | 431 |
| T.T. DE BUGA | 1498 | 2020-12-31 | 2026-04-07 | 1061 | 431 |
| T.T. DE TULÚA | 1501 | 2020-04-18 | 2026-04-07 | 1066 | 431 |
| T.T. DE VILLAGARZÓN | 1498 | 2020-12-30 | 2026-04-07 | 1067 | 429 |
| T.T. DE MELGAR | 1562 | 2020-11-02 | 2026-04-07 | 1073 | 420 |
| T.T. DE MONTERÍA | 1509 | 2020-12-30 | 2026-04-06 | 1076 | 430 |
| T.T. DE CAUCASIA | 1502 | 2021-01-01 | 2026-04-07 | 1080 | 422 |
| T.T. DE GARZÓN | 1507 | 2021-01-01 | 2026-04-01 | 1081 | 426 |
