# Reporte de series diarias generado automáticamente (Etapa 2)

Generado por `python run.py series`. Todas las cifras se recalculan en cada ejecución.

## 0. Ventana, fechas excluidas (D2) y agregación

- Ventana: {'inicio': '2021-01-01', 'fin': '2023-12-31', 'dias': 1095, 'estados_dia_etapa1': {'normal': 1085, 'atipico_bajo': 10}}
- D2: {'textos': ['2222 Sep 02 12:00:00 AM', '6202 Apr 13 12:00:00 AM', '2202 Feb 20 12:00:00 AM'], 'filas': 3, 'pasajeros': 26}
- Agregación: {'filas_en_ventana': 34285476, 'ruta_dias_origen': 1368750, 'ruta_dias_transito': 601193, 'pasajeros_origen': 227289969, 'pasajeros_transito': 50100279, 'despachos_origen': 28303555, 'despachos_transito': 7063550}

## 1. Rutas por estado de candidatura (no es una selección)

- {'rutas_origen_en_ventana': 1861, 'estado_candidata': {'cobertura_insuficiente': 1220, 'candidata': 415, 'sospechosa_D3': 219, 'excluida_por_decision': 7}, 'candidatas_con_par_ida_vuelta_candidato': 57, 'cumplen_cobertura_incluyendo_marcadas': 419, 'contradiccion_fuerte_propuesta': 5, 'rutas_contradiccion_fuerte_propuesta': ['76001->47570', '76001->70713', '76001->15518', '76001->70110', '76001->08141'], 'candidatas_con_alerta_filas_cero': 19, 'candidatas_sin_alerta_con_par_ida_vuelta': 55}

| estado | rutas |
|---|---|
| cobertura_insuficiente | 1220 |
| candidata | 415 |
| sospechosa_D3 | 219 |
| excluida_por_decision | 7 |

Candidatas (ordenadas por pasajeros):

| origen | municipio_origen | destino | municipio_destino | distancia_km | pasajeros_dia_media | pct_dias_observados | dias_cero_observado | racha_max_faltante | prueba_dias_observados | inverso_existe | par_ida_vuelta_candidato | pct_reduccion_sin_dup | estado_candidata | motivo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 05001 | MEDELLÍN | 05615 | RIONEGRO | 25.2 | 2948 | 100 | 2 | 0 | 30 | no | no | 35.36 | candidata | cumple criterios de cobertura |
| 50001 | VILLAVICENCIO | 11001 | BOGOTÁ, D.C. | 79.1 | 2384 | 99.63 | 4 | 3 | 30 | sí | sí | 25.54 | candidata | cumple criterios de cobertura |
| 66001 | PEREIRA | 63001 | ARMENIA | 30.2 | 2135 | 100 | 0 | 0 | 30 | sí | sí | 29.29 | candidata | cumple criterios de cobertura |
| 63001 | ARMENIA | 63401 | LA TEBAIDA | 14.9 | 2003 | 100 | 0 | 0 | 30 | no | no | 33.38 | candidata | cumple criterios de cobertura |
| 66001 | PEREIRA | 66682 | SANTA ROSA DE CABAL | 13.3 | 1939 | 99.82 | 0 | 1 | 30 | no | no | 31.36 | candidata | cumple criterios de cobertura |
| 73001 | IBAGUÉ | 11001 | BOGOTÁ, D.C. | 122.9 | 1636 | 100 | 3 | 0 | 30 | sí | sí | 5.88 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05440 | MARINILLA | 28 | 1580 | 100 | 3 | 0 | 30 | no | no | 27.29 | candidata | cumple criterios de cobertura |
| 15238 | DUITAMA | 15759 | SOGAMOSO | 16.1 | 1576 | 99.91 | 7 | 1 | 30 | sí | sí | 51.55 | candidata | cumple criterios de cobertura |
| 25307 | GIRARDOT | 11001 | BOGOTÁ, D.C. | 85.3 | 1546 | 100 | 2 | 0 | 30 | sí | sí | 13.07 | candidata | cumple criterios de cobertura |
| 66001 | PEREIRA | 76147 | CARTAGO | 23.7 | 1439 | 100 | 0 | 0 | 30 | no | no | 30.75 | candidata | cumple criterios de cobertura |
| 52001 | PASTO | 52356 | IPIALES | 59.2 | 1428 | 99.18 | 0 | 6 | 30 | sí | no | 26.21 | candidata | cumple criterios de cobertura |
| 13001 | CARTAGENA DE INDIAS | 13052 | ARJONA | 21.9 | 1318 | 99.91 | 3 | 1 | 30 | no | no | 42.16 | candidata | cumple criterios de cobertura |
| 13001 | CARTAGENA DE INDIAS | 08001 | BARRANQUILLA | 99.4 | 1315 | 100 | 2 | 0 | 30 | sí | sí | 16.38 | candidata | cumple criterios de cobertura |
| 15759 | SOGAMOSO | 11001 | BOGOTÁ, D.C. | 177.3 | 1304 | 99.63 | 2 | 4 | 30 | sí | sí | 6.63 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05318 | GUARNE | 15.9 | 1165 | 100 | 3 | 0 | 30 | no | no | 15.38 | candidata | cumple criterios de cobertura |
| 15759 | SOGAMOSO | 15238 | DUITAMA | 16.1 | 1160 | 99.82 | 2 | 2 | 30 | sí | sí | 17.74 | candidata | cumple criterios de cobertura |
| 63001 | ARMENIA | 66001 | PEREIRA | 30.2 | 1154 | 100 | 0 | 0 | 30 | sí | sí | 16.19 | candidata | cumple criterios de cobertura |
| 17001 | MANIZALES | 17174 | CHINCHINÁ | 15.2 | 1110 | 99.91 | 2 | 1 | 30 | no | no | 61.17 | candidata | cumple criterios de cobertura |
| 15176 | CHIQUINQUIRÁ | 11001 | BOGOTÁ, D.C. | 111.9 | 1092 | 99.63 | 146 | 4 | 30 | sí | sí | 10.41 | candidata | cumple criterios de cobertura; ALERTA: 3 meses con ≥ 80 % de filas en 0; REVISAR ceros |
| 25290 | FUSAGASUGÁ | 11001 | BOGOTÁ, D.C. | 45.8 | 1039 | 100 | 4 | 0 | 30 | sí | sí | 23.57 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 50001 | VILLAVICENCIO | 79.1 | 1028 | 100 | 0 | 0 | 30 | sí | sí | 5.08 | candidata | cumple criterios de cobertura |
| 73001 | IBAGUÉ | 25307 | GIRARDOT | 45.9 | 1022 | 99.63 | 3 | 2 | 30 | sí | sí | 5.7 | candidata | cumple criterios de cobertura |
| 41001 | NEIVA | 11001 | BOGOTÁ, D.C. | 230.6 | 1024 | 99.45 | 1 | 4 | 30 | sí | sí | 1.97 | candidata | cumple criterios de cobertura |
| 15238 | DUITAMA | 15001 | TUNJA | 47.8 | 991.8 | 99.73 | 7 | 1 | 30 | sí | sí | 42.36 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 25307 | GIRARDOT | 85.3 | 971.7 | 100 | 0 | 0 | 30 | sí | sí | 7.26 | candidata | cumple criterios de cobertura |
| 25307 | GIRARDOT | 73001 | IBAGUÉ | 45.9 | 958.5 | 99.91 | 3 | 1 | 30 | sí | sí | 5.34 | candidata | cumple criterios de cobertura |
| 63001 | ARMENIA | 63594 | QUIMBAYA | 13.6 | 952.5 | 100 | 0 | 0 | 30 | no | no | 23.56 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 11001 | BOGOTÁ, D.C. | 241.2 | 945.1 | 100 | 2 | 0 | 30 | sí | sí | 5.33 | candidata | cumple criterios de cobertura |
| 47001 | SANTA MARTA | 08001 | BARRANQUILLA | 71.8 | 943.4 | 99.63 | 11 | 2 | 30 | sí | sí | 28.64 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 15759 | SOGAMOSO | 177.3 | 929.6 | 99.73 | 0 | 3 | 30 | sí | sí | 8.62 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05042 | SANTA FÉ DE ANTIOQUIA | 43.8 | 922.3 | 99.82 | 2 | 2 | 30 | no | no | 43.11 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 54001 | SAN JOSÉ DE CÚCUTA | 402.9 | 907.4 | 99.82 | 0 | 2 | 30 | sí | no | 3.48 | candidata | cumple criterios de cobertura |
| 15238 | DUITAMA | 11001 | BOGOTÁ, D.C. | 176.7 | 876.8 | 99.73 | 7 | 3 | 30 | sí | no | 11.05 | candidata | cumple criterios de cobertura |
| 15001 | TUNJA | 15238 | DUITAMA | 47.8 | 875.2 | 99.82 | 2 | 1 | 30 | sí | sí | 17.94 | candidata | cumple criterios de cobertura |
| 63001 | ARMENIA | 63130 | CALARCÁ | 4.2 | 851.3 | 100 | 0 | 0 | 30 | no | no | 50.02 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 73001 | IBAGUÉ | 122.9 | 837.7 | 100 | 0 | 0 | 30 | sí | sí | 3.55 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05148 | EL CARMEN DE VIBORAL | 32.9 | 833.5 | 100 | 1 | 0 | 30 | no | no | 37.8 | candidata | cumple criterios de cobertura |
| 08001 | BARRANQUILLA | 13001 | CARTAGENA DE INDIAS | 99.4 | 823.9 | 100 | 0 | 0 | 30 | sí | sí | 27 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05664 | SAN PEDRO DE LOS MILAGROS | 23.9 | 816.7 | 100 | 3 | 0 | 30 | no | no | 41.2 | candidata | cumple criterios de cobertura |
| 63001 | ARMENIA | 63470 | MONTENEGRO | 8.3 | 780.8 | 100 | 0 | 0 | 30 | no | no | 34.37 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05697 | EL SANTUARIO | 37 | 761.7 | 100 | 3 | 0 | 30 | no | no | 24.52 | candidata | cumple criterios de cobertura |
| 15238 | DUITAMA | 15516 | PAIPA | 10.8 | 757.2 | 99.91 | 7 | 1 | 30 | no | no | 38.41 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 68001 | BUCARAMANGA | 294.8 | 726.4 | 99.91 | 0 | 1 | 30 | sí | sí | 4.25 | candidata | cumple criterios de cobertura |
| 68001 | BUCARAMANGA | 11001 | BOGOTÁ, D.C. | 294.8 | 742.6 | 96.35 | 3 | 6 | 30 | sí | sí | 2.8 | candidata | cumple criterios de cobertura |
| 20001 | VALLEDUPAR | 08001 | BARRANQUILLA | 179.5 | 711.6 | 99.82 | 3 | 2 | 30 | sí | sí | 4.17 | candidata | cumple criterios de cobertura |
| 15759 | SOGAMOSO | 15001 | TUNJA | 51.9 | 679.5 | 99.18 | 2 | 2 | 30 | sí | no | 30.36 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 25799 | TENJO | 25.1 | 668.4 | 99.91 | 1 | 1 | 30 | no | no | 59.07 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 25754 | SOACHA | 14.3 | 658.4 | 100 | 0 | 0 | 30 | no | no | 8.45 | candidata | cumple criterios de cobertura |
| 15238 | DUITAMA | 15087 | BELÉN | 22.7 | 637.3 | 99.54 | 7 | 3 | 30 | no | no | 30.19 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 41001 | NEIVA | 230.6 | 624.6 | 100 | 0 | 0 | 30 | sí | sí | 2.08 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05686 | SANTA ROSA DE OSOS | 46.1 | 608.6 | 100 | 3 | 0 | 30 | no | no | 10.54 | candidata | cumple criterios de cobertura |
| 08001 | BARRANQUILLA | 47001 | SANTA MARTA | 71.8 | 605.8 | 100 | 1 | 0 | 30 | sí | sí | 42.33 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05887 | YARUMAL | 81.8 | 578.3 | 100 | 3 | 0 | 30 | sí | no | 13.54 | candidata | cumple criterios de cobertura |
| 63001 | ARMENIA | 63190 | CIRCASIA | 10.3 | 574.8 | 100 | 0 | 0 | 30 | no | no | 45.33 | candidata | cumple criterios de cobertura |
| 11001 | BOGOTÁ, D.C. | 25295 | GACHANCIPÁ | 46 | 568.9 | 99.63 | 6 | 3 | 30 | no | no | 48.11 | candidata | cumple criterios de cobertura |
| 73001 | IBAGUÉ | 73283 | FRESNO | 82.1 | 569.8 | 99.09 | 3 | 5 | 30 | no | no | 14.82 | candidata | cumple criterios de cobertura |
| 52001 | PASTO | 52240 | CHACHAGÜÍ | 16.5 | 563.4 | 99.82 | 0 | 1 | 30 | no | no | 51.29 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 68001 | BUCARAMANGA | 287.3 | 561.6 | 100 | 2 | 0 | 30 | sí | no | 4.1 | candidata | cumple criterios de cobertura |
| 05001 | MEDELLÍN | 05490 | NECOCLÍ | 277.2 | 523.9 | 99.54 | 1 | 3 | 30 | no | no | 3.26 | candidata | cumple criterios de cobertura |
| 66001 | PEREIRA | 66400 | LA VIRGINIA | 20.5 | 512.7 | 99.63 | 0 | 2 | 30 | no | no | 14.52 | candidata | cumple criterios de cobertura |

Rutas que cumplen cobertura pero están marcadas (sospechosas, en investigación o excluidas):

| origen | municipio_origen | destino | municipio_destino | distancia_km | pasajeros_dia_media | pct_dias_observados | dias_cero_observado | racha_max_faltante | prueba_dias_observados | inverso_existe | par_ida_vuelta_candidato | pct_reduccion_sin_dup | estado_candidata | motivo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11001 | BOGOTÁ, D.C. | 25740 | SIBATÉ | 24.1 | 983 | 100 | 243 | 0 | 30 | no | no | 78.15 | excluida_por_decision | N1: Bogotá -> Sibaté, cambio anómalo de registro (≥ 89 % de filas en 0 hasta abril de 2023) |
| 11001 | BOGOTÁ, D.C. | 25873 | VILLAPINZÓN | 84.8 | 320.4 | 99.63 | 33 | 4 | 30 | no | no | 17.6 | excluida_por_decision | N1: Bogotá -> Villapinzón, cambio anómalo de registro (18 meses con ≥ 80 % de filas en 0, 2021-01 a 2022-10) |
| 68755 | SOCORRO | 68001 | BUCARAMANGA | 73.9 | 222.6 | 99.36 | 0 | 2 | 30 | sí | no | 18.04 | sospechosa_D3 | origen_distinto_a_terminal |
| 05001 | MEDELLÍN | 70820 | SANTIAGO DE TOLÚ | 364.6 | 198.2 | 99.63 | 4 | 4 | 30 | no | no | 4.71 | sospechosa_D3 | sin_rastro_intermedio |

## 2. Evidencia D3

Referencia (rutas largas con 2+ terminales): {'despachos_por_dia_max': np.float64(59.006554307116104), 'despachos_por_dia_p95': np.float64(23.167041002872786), 'pct_nocturnas_p5': np.float64(0.0), 'pct_nocturnas_mediana': np.float64(23.515148716053943), 'pas_por_despacho_mediana': np.float64(17.340425531914892), 'rutas_referencia': 167}

| origen | municipio_origen | destino | municipio_destino | distancia_km | terminales_todas_etapa1 | despachos_por_dia_observado | pas_por_despacho | pct_filas_nocturnas | pct_filas_basico | clase_dominante | pct_dias_observados | primera_fecha_observada | homonimo_nombre | homonimo_km_al_origen | alerta_frecuencia_sobre_max_referencia | alerta_nocturnas_bajo_p5_referencia | contradiccion_fuerte_propuesta | pasajeros |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 76001 | SANTIAGO DE CALI | 47570 | PUEBLOVIEJO | 878.4 | 1 | 315.9 | 7.3 | 7.4 | 100 | BUS | 97.8 | 2021-01-01 |  |  | sí | no | sí | 2,474,405 |
| 76001 | SANTIAGO DE CALI | 70713 | SAN ONOFRE | 711.7 | 1 | 96.7 | 11.1 | 4.4 | 100 | MICROBUS | 96.3 | 2021-01-01 |  |  | sí | no | sí | 1,130,258 |
| 76001 | SANTIAGO DE CALI | 15518 | PAJARITO | 472.1 | 1 | 68.4 | 7.9 | 7.4 | 100 | BUS | 95 | 2021-01-01 |  |  | sí | no | sí | 563,184 |
| 76001 | SANTIAGO DE CALI | 70110 | BUENAVISTA | 678.6 | 1 | 62.6 | 9.2 | 6 | 100 | BUS | 53.3 | 2022-05-23 | BUENAVISTA (QUINDÍO) | 136.4 | sí | no | sí | 336,849 |
| 76001 | SANTIAGO DE CALI | 08141 | CANDELARIA | 804.4 | 1 | 62.7 | 4.9 | 2.8 | 100 | MICROBUS | 95.4 | 2021-01-02 | CANDELARIA (VALLE DEL CAUCA) | 19.4 | sí | no | sí | 320,713 |
| 41001 | NEIVA | 20517 | PAILITAS | 694.3 | 1 | 26.4 | 14.5 | 3.5 | 100 | MICROBUS | 75.2 | 2021-09-30 |  |  | no | no | no | 315,631 |
| 76001 | SANTIAGO DE CALI | 05120 | CÁCERES | 480.8 | 1 | 35.3 | 8 | 6 | 99.3 | MICROBUS | 96.5 | 2021-01-01 |  |  | no | no | no | 299,721 |
| 76001 | SANTIAGO DE CALI | 18756 | SOLANO | 333.1 | 1 | 44.6 | 6.1 | 2 | 100 | MICROBUS | 96.3 | 2021-01-01 |  |  | no | no | no | 288,687 |
| 05001 | MEDELLÍN | 70820 | SANTIAGO DE TOLÚ | 364.6 | 1 | 8.3 | 24 | 71.2 | 0.4 | BUS | 99.6 | 2021-01-01 |  |  | no | no | no | 216,192 |
| 76001 | SANTIAGO DE CALI | 05240 | EBÉJICO | 334.4 | 1 | 17 | 11.5 | 0.1 | 100 | MICROBUS | 93.4 | 2021-01-04 |  |  | no | no | no | 200,413 |
| 11001 | BOGOTÁ, D.C. | 47318 | GUAMAL | 500 | 4 | 5.2 | 21.2 | 20.1 | 0 | BUS | 98.6 | 2021-01-01 | GUAMAL (META) | 93.4 | no | no | no | 118,206 |
| 41298 | GARZÓN | 08078 | BARANOA | 959.3 | 1 | 12.9 | 6.5 | 2.5 | 98.8 | CAMIONETA | 94.6 | 2021-01-31 |  |  | no | no | no | 87,521 |
| 76001 | SANTIAGO DE CALI | 70473 | MORROA | 671.6 | 1 | 9.9 | 7.9 | 0.1 | 100 | MICROBUS | 94.6 | 2021-01-01 |  |  | no | no | no | 81,128 |
| 41298 | GARZÓN | 17524 | PALESTINA | 313.7 | 1 | 14.5 | 5 | 0.4 | 82.8 | CAMIONETA | 95.3 | 2021-01-31 | PALESTINA (HUILA) | 77 | no | no | no | 76,431 |
| 76001 | SANTIAGO DE CALI | 70508 | OVEJAS | 694.6 | 1 | 11.4 | 5.8 | 0.2 | 100 | BUSETA | 97 | 2021-01-01 |  |  | no | no | no | 70,587 |
| 76001 | SANTIAGO DE CALI | 23570 | PUEBLO NUEVO | 577 | 1 | 5.2 | 10.7 | 49.5 | 63.7 | MICROBUS | 95.5 | 2021-01-01 |  |  | no | no | no | 57,607 |
| 41298 | GARZÓN | 08433 | MALAMBO | 967.6 | 1 | 7.8 | 6.3 | 0.7 | 93 | CAMIONETA | 94.8 | 2021-01-31 |  |  | no | no | no | 51,544 |
| 41298 | GARZÓN | 05315 | GUADALUPE | 515.4 | 1 | 6.6 | 6.6 | 0.2 | 100 | CAMIONETA | 92.1 | 2021-02-01 | GUADALUPE (HUILA) | 24 | no | no | no | 43,839 |
| 44430 | MAICAO | 70001 | SINCELEJO | 415 | 1 | 2.9 | 13.3 | 28.6 | 0 | BUS | 91.1 | 2021-01-07 |  |  | no | no | no | 38,235 |
| 20011 | AGUACHICA | 11001 | BOGOTÁ, D.C. | 410.3 | 1 | 3.3 | 10.6 | 16.2 | 0 | BUS | 97.9 | 2021-01-02 |  |  | no | no | no | 37,563 |
| 08001 | BARRANQUILLA | 20710 | SAN ALBERTO | 390.2 | 1 | 4.3 | 6.7 | 24.4 | 0 | BUS | 99.6 | 2021-01-02 |  |  | no | no | no | 31,609 |
| 05380 | LA ESTRELLA | 86001 | MOCOA | 566.6 | 1 | 5.3 | 7.2 | 6 | 100 | CAMIONETA | 68.1 | 2021-09-30 |  |  | no | no | no | 28,352 |
| 08001 | BARRANQUILLA | 73001 | IBAGUÉ | 729 | 1 | 1.8 | 11.4 | 62 | 0 | BUS | 98.2 | 2021-01-01 |  |  | no | no | no | 21,831 |
| 86885 | VILLAGARZÓN | 73675 | SAN ANTONIO | 344.8 | 1 | 16.5 | 5.2 | 0.3 | 0 | CAMIONETA | 17.3 | 2021-01-02 |  |  | no | no | no | 16,192 |
| 66001 | PEREIRA | 47707 | SANTA ANA | 518.4 | 1 | 1 | 13.5 | 0.6 | 0 | BUSETA | 89.1 | 2021-01-02 |  |  | no | no | no | 13,479 |
| 50001 | VILLAVICENCIO | 99773 | CUMARIBO | 425.8 | 1 | 1 | 15.7 | 27.4 | 0 | BUS | 60.1 | 2021-01-02 |  |  | no | no | no | 10,764 |
| 41298 | GARZÓN | 05093 | BETULIA | 437.5 | 1 | 2.5 | 4.1 | 0.7 | 69.6 | CAMIONETA | 87.9 | 2021-01-31 | BETULIA (SANTANDER) | 583.9 | no | no | no | 9956 |
| 05001 | MEDELLÍN | 76520 | PALMIRA | 312.2 | 1 | 1.4 | 19 | 29.4 | 0 | BUS | 27.5 | 2021-01-02 |  |  | no | no | no | 7759 |
| 19001 | POPAYÁN | 05145 | CARAMANTA | 359.4 | 1 | 2.6 | 10.4 | 0.3 | 100 | CAMIONETA | 25.9 | 2022-07-11 |  |  | no | no | no | 7689 |
| 76001 | SANTIAGO DE CALI | 23417 | LORICA | 652.6 | 1 | 2.6 | 6.1 | 2.6 | 100 | MICROBUS | 39.2 | 2022-05-23 |  |  | no | no | no | 6818 |
| 76834 | TULUÁ | 99524 | LA PRIMAVERA | 659.9 | 1 | 1.1 | 4.1 | 0 | 100 | MICROBUS | 74.1 | 2021-01-02 |  |  | no | no | no | 3795 |
| 44430 | MAICAO | 13430 | MAGANGUÉ | 362.7 | 1 | 1 | 8.8 | 0 | 0 | BUS | 39.1 | 2021-01-01 |  |  | no | no | no | 3788 |
| 20011 | AGUACHICA | 13001 | CARTAGENA DE INDIAS | 309.9 | 1 | 1.3 | 4.6 | 29.2 | 0 | BUS | 51.1 | 2021-01-04 |  |  | no | no | no | 3284 |
| 44430 | MAICAO | 23417 | LORICA | 457.5 | 1 | 5.2 | 11.7 | 16.2 | 0 | BUS | 4.7 | 2021-11-11 |  |  | no | no | no | 3114 |
| 20011 | AGUACHICA | 05001 | MEDELLÍN | 315.6 | 1 | 2.8 | 4.2 | 77.8 | 0 | BUS | 23.3 | 2021-01-02 |  |  | no | no | no | 2938 |
| 50001 | VILLAVICENCIO | 99001 | PUERTO CARREÑO | 717 | 1 | 1 | 16.8 | 42.2 | 0 | BUS | 12.3 | 2021-01-02 |  |  | no | no | no | 2283 |
| 41298 | GARZÓN | 13430 | MAGANGUÉ | 791.6 | 1 | 1.2 | 9.2 | 16.7 | 95.1 | CAMIONETA | 18.8 | 2021-01-31 |  |  | no | no | no | 2253 |
| 05380 | LA ESTRELLA | 86571 | PUERTO GUZMÁN | 582.6 | 1 | 1 | 5.1 | 0.2 | 100 | CAMIONETA | 39.5 | 2021-10-01 |  |  | no | no | no | 2227 |
| 05380 | LA ESTRELLA | 52001 | PASTO | 577.9 | 1 | 1.2 | 10.6 | 27.7 | 100 | CAMIONETA | 15.3 | 2021-10-20 |  |  | no | no | no | 2068 |
| 44430 | MAICAO | 13468 | SANTA CRUZ DE MOMPOX | 336.9 | 1 | 1.1 | 12.1 | 2.7 | 0 | BUS | 13.5 | 2022-12-24 |  |  | no | no | no | 1885 |

## 3. Sensibilidad a duplicados (D1)

{'pasajeros_origen': 227289969, 'pasajeros_origen_sin_dup': 191781055, 'pct_reduccion_total': 15.622736962932137, 'pct_reduccion_diaria_total': {'count': 1095.0, 'mean': 15.128, 'std': 2.918, 'min': 5.976, '5%': 10.874, '50%': 14.749, '95%': 20.65, 'max': 27.365}, 'corr_serie_total_con_vs_sin_dup': 0.9938190249318274, 'rutas_cobertura_pct_reduccion': {'count': 419.0, 'mean': 8.45, 'std': 13.21, 'min': 0.0, '5%': 0.01, '25%': 0.46, '50%': 2.1, '75%': 10.51, '95%': 39.19, 'max': 78.15}, 'rutas_cobertura_corr_diaria': {'count': 419.0, 'mean': 0.9761, 'std': 0.0459, 'min': 0.6839, '5%': 0.8739, '25%': 0.9787, '50%': 0.9949, 'max': 1.0}}

## 4. Bogotá → Sibaté (D6)

{'filas_origen': 859958, 'dias_con_registro': 1533, 'dias_suma_cero': 256, 'primera_fecha': '2020-12-30', 'ultima_fecha': '2026-04-06', 'racha_cero_mas_larga': {'inicio': '2022-04-23', 'fin': '2022-04-28', 'dias': '6'}, 'estado_dataset_en_dias_cero': {'normal': 239, 'captura_muy_baja': 12, 'atipico_bajo': 5}, 'terminal_principal': 'T.T. DE BOGOTÁ SALITRE', 'otras_rutas_misma_terminal_pas_medio_dias_cero': 19232.94921875, 'otras_rutas_misma_terminal_pas_medio_dias_con_pasajeros': 19905.670321064998, 'pct_filas_cero_total': 60.04479288523393}

Mensual:

| mes | dias_con_registro | dias_suma_cero | filas | filas_cero | pasajeros | pct_filas_cero |
|---|---|---|---|---|---|---|
| 2020-12 | 2 | 2 | 4 | 4 | 0 | 100 |
| 2021-01 | 31 | 1 | 15,331 | 13,624 | 3472 | 88.9 |
| 2021-02 | 28 | 1 | 17,283 | 16,506 | 1869 | 95.5 |
| 2021-03 | 31 | 3 | 19,217 | 18,754 | 992 | 97.6 |
| 2021-04 | 30 | 2 | 16,743 | 16,593 | 637 | 99.1 |
| 2021-05 | 31 | 6 | 14,126 | 13,663 | 1966 | 96.7 |
| 2021-06 | 30 | 1 | 16,165 | 15,928 | 1272 | 98.5 |
| 2021-07 | 31 | 1 | 17,694 | 16,873 | 1611 | 95.4 |
| 2021-08 | 31 | 11 | 17,974 | 17,628 | 869 | 98.1 |
| 2021-09 | 30 | 11 | 18,706 | 18,190 | 2006 | 97.2 |
| 2021-10 | 31 | 10 | 18,036 | 17,954 | 234 | 99.5 |
| 2021-11 | 30 | 13 | 17,132 | 17,077 | 152 | 99.7 |
| 2021-12 | 31 | 10 | 16,511 | 16,390 | 350 | 99.3 |
| 2022-01 | 31 | 9 | 15,871 | 15,443 | 1334 | 97.3 |
| 2022-02 | 28 | 10 | 17,210 | 17,106 | 345 | 99.4 |
| 2022-03 | 31 | 9 | 19,039 | 18,946 | 249 | 99.5 |
| 2022-04 | 30 | 16 | 16,855 | 16,397 | 1445 | 97.3 |
| 2022-05 | 31 | 14 | 19,004 | 18,750 | 510 | 98.7 |
| 2022-06 | 30 | 11 | 17,391 | 17,105 | 803 | 98.4 |
| 2022-07 | 31 | 14 | 17,670 | 17,592 | 343 | 99.6 |
| 2022-08 | 31 | 13 | 18,228 | 18,009 | 568 | 98.8 |
| 2022-09 | 30 | 8 | 19,170 | 19,022 | 389 | 99.2 |
| 2022-10 | 31 | 13 | 17,042 | 16,967 | 215 | 99.6 |
| 2022-11 | 30 | 10 | 18,412 | 18,254 | 450 | 99.1 |
| 2022-12 | 31 | 10 | 17,683 | 17,277 | 868 | 97.7 |
| 2023-01 | 31 | 11 | 17,007 | 16,876 | 412 | 99.2 |
| 2023-02 | 28 | 6 | 17,551 | 17,507 | 167 | 99.7 |
| 2023-03 | 31 | 7 | 19,061 | 18,880 | 1332 | 99.1 |
| 2023-04 | 30 | 8 | 17,344 | 17,236 | 281 | 99.4 |
| 2023-05 | 31 | 4 | 18,792 | 14,324 | 39,235 | 76.2 |
| 2023-06 | 30 | 0 | 17,549 | 3443 | 178,701 | 19.6 |
| 2023-07 | 31 | 0 | 18,046 | 2781 | 180,620 | 15.4 |
| 2023-08 | 31 | 0 | 20,104 | 1293 | 137,823 | 6.4 |
| 2023-09 | 30 | 0 | 20,048 | 952 | 126,550 | 4.7 |
| 2023-10 | 31 | 0 | 19,195 | 1482 | 121,207 | 7.7 |
| 2023-11 | 30 | 0 | 19,041 | 1090 | 131,273 | 5.7 |
| 2023-12 | 31 | 0 | 18,195 | 891 | 135,851 | 4.9 |
| 2024-12 | 1 | 1 | 1 | 1 | 0 | 100 |
| 2025-01 | 31 | 0 | 15,489 | 384 | 123,786 | 2.5 |
| 2025-02 | 28 | 0 | 16,678 | 239 | 149,123 | 1.4 |
| 2025-03 | 31 | 0 | 17,327 | 480 | 182,342 | 2.8 |
| 2025-04 | 30 | 0 | 15,869 | 325 | 163,755 | 2 |
| 2025-05 | 31 | 0 | 17,191 | 417 | 176,808 | 2.4 |
| 2025-06 | 30 | 0 | 15,584 | 430 | 170,121 | 2.8 |
| 2025-07 | 31 | 0 | 16,336 | 427 | 184,966 | 2.6 |
| 2025-08 | 31 | 0 | 16,838 | 437 | 189,767 | 2.6 |
| 2025-09 | 30 | 0 | 16,757 | 482 | 186,811 | 2.9 |
| 2025-10 | 31 | 0 | 15,795 | 403 | 143,798 | 2.6 |
| 2025-11 | 29 | 0 | 15,059 | 403 | 134,855 | 2.7 |
| 2025-12 | 10 | 8 | 22 | 20 | 38 | 90.9 |
| 2026-01 | 31 | 0 | 13,309 | 629 | 127,141 | 4.7 |
| 2026-02 | 28 | 1 | 12,162 | 784 | 101,321 | 6.4 |
| 2026-03 | 31 | 1 | 14,511 | 3619 | 87,014 | 24.9 |
| 2026-04 | 2 | 0 | 600 | 73 | 2663 | 12.2 |

Rachas de días con suma cero (top 15):

| inicio | fin | dias |
|---|---|---|
| 2022-04-23 | 2022-04-28 | 6 |
| 2022-07-10 | 2022-07-15 | 6 |
| 2022-12-08 | 2022-12-12 | 5 |
| 2022-04-14 | 2022-04-18 | 5 |
| 2023-01-10 | 2023-01-14 | 5 |
| 2022-11-12 | 2022-11-16 | 5 |
| 2021-12-26 | 2021-12-29 | 4 |
| 2022-05-11 | 2022-05-14 | 4 |
| 2021-09-13 | 2021-09-15 | 3 |
| 2021-08-29 | 2021-08-31 | 3 |
| 2021-11-06 | 2021-11-08 | 3 |
| 2022-08-19 | 2022-08-21 | 3 |
| 2022-04-30 | 2022-05-02 | 3 |
| 2022-05-04 | 2022-05-06 | 3 |
| 2022-02-19 | 2022-02-21 | 3 |

Comparación de días:

| tipo_de_dia | dias | filas | filas_por_dia | pct_filas_duplicadas_excedentes | terminales | clases | niveles | horas_mas_frecuentes |
|---|---|---|---|---|---|---|---|---|
| con_pasajeros | 1277 | 722,751 | 566 | 80.79 | T.T. DE BOGOTÁ SALITRE, T.T. DE BOGOTÁ SUR | MICROBUS:421407; BUSETA:213125; BUS:88219 | LUJO:722751 | 08:54232; 16:53297; 09:49525; 15:48845; 14:48778 |
| suma_cero | 256 | 137,207 | 536 | 87.53 | T.T. DE BOGOTÁ SALITRE, T.T. DE BOGOTÁ SUR | MICROBUS:81254; BUSETA:41024; BUS:14929 | LUJO:137207 | 08:10329; 16:10285; 14:9640; 09:9462; 15:9407 |

## 5. Periodo de prueba (D7)

{'inicio': '2023-12-02', 'fin': '2023-12-31', 'dias': 30, 'estados_dia': {'normal': 29, 'atipico_bajo': 1}, 'terminales_activas_min': 46, 'dias_incompletos': 0, 'rutas_con_30_de_30_dias_observados': 713, 'origen_del_pronostico': '2023-12-01'}

| fecha | dia_semana | estado | filas | ratio_filas | terminales_activas | mediana_movil_terminales | pasajeros |
|---|---|---|---|---|---|---|---|
| 2023-12-02 | sábado | normal | 36,453 | 1.07 | 49 | 49 | 353,553 |
| 2023-12-03 | domingo | normal | 29,702 | 0.87 | 49 | 49 | 297,835 |
| 2023-12-04 | lunes | normal | 33,568 | 0.98 | 49 | 49 | 313,279 |
| 2023-12-05 | martes | normal | 35,524 | 1.03 | 49 | 49 | 329,473 |
| 2023-12-06 | miércoles | normal | 35,784 | 1.03 | 50 | 49 | 346,589 |
| 2023-12-07 | jueves | normal | 35,365 | 1 | 50 | 49 | 353,091 |
| 2023-12-08 | viernes | normal | 31,645 | 0.89 | 49 | 49 | 298,681 |
| 2023-12-09 | sábado | normal | 33,148 | 0.93 | 49 | 49 | 293,006 |
| 2023-12-10 | domingo | normal | 30,845 | 0.87 | 49 | 49 | 305,236 |
| 2023-12-11 | lunes | normal | 36,300 | 1.02 | 49 | 49 | 349,421 |
| 2023-12-12 | martes | normal | 36,312 | 1.02 | 50 | 49 | 326,769 |
| 2023-12-13 | miércoles | normal | 35,781 | 1 | 49 | 49 | 309,622 |
| 2023-12-14 | jueves | normal | 34,007 | 0.95 | 50 | 49 | 291,898 |
| 2023-12-15 | viernes | normal | 37,585 | 1.05 | 49 | 49 | 342,526 |
| 2023-12-16 | sábado | normal | 37,112 | 1.04 | 49 | 49 | 351,348 |
| 2023-12-17 | domingo | normal | 32,451 | 0.91 | 49 | 49 | 317,928 |
| 2023-12-18 | lunes | normal | 37,313 | 1.04 | 49 | 49 | 357,129 |
| 2023-12-19 | martes | normal | 36,866 | 1.03 | 49 | 49 | 336,592 |
| 2023-12-20 | miércoles | normal | 36,715 | 1.02 | 49 | 49 | 340,654 |
| 2023-12-21 | jueves | normal | 38,077 | 1.05 | 50 | 49 | 355,719 |
| 2023-12-22 | viernes | normal | 38,322 | 1.06 | 49 | 49 | 404,879 |
| 2023-12-23 | sábado | normal | 38,144 | 1.05 | 49 | 49 | 425,288 |
| 2023-12-24 | domingo | normal | 26,005 | 0.71 | 49 | 49 | 213,930 |
| 2023-12-25 | lunes | atipico_bajo | 17,274 | 0.47 | 47 | 49 | 189,985 |
| 2023-12-26 | martes | normal | 35,653 | 0.97 | 49 | 49 | 363,529 |
| 2023-12-27 | miércoles | normal | 39,154 | 1.06 | 49 | 49 | 393,158 |
| 2023-12-28 | jueves | normal | 38,814 | 1.05 | 50 | 49 | 401,883 |
| 2023-12-29 | viernes | normal | 35,540 | 0.96 | 49 | 49 | 437,159 |
| 2023-12-30 | sábado | normal | 39,440 | 1.07 | 46 | 49 | 531,826 |
| 2023-12-31 | domingo | normal | 25,910 | 0.7 | 46 | 49 | 284,913 |

Días de prueba observados por estado de candidatura:

| estado_candidata | count | min | 50% | max |
|---|---|---|---|---|
| candidata | 415 | 30 | 30 | 30 |
| cobertura_insuficiente | 1220 | 0 | 26 | 30 |
| excluida_por_decision | 7 | 23 | 27 | 30 |
| sospechosa_D3 | 219 | 0 | 1 | 30 |
