# Operación — reporte generado automáticamente (Etapa 8)

## Resumen por par

| par | par_nombre | despachos_dia_medio | vehiculos_pico | vehiculos_medio | conductores_turno_pico | tramos_por_vehiculo | conductores_por_tramo | plantilla_conductores |
|---|---|---|---|---|---|---|---|---|
| 1 | Bogotá – Villavicencio | 10.37 | 13 | 6.57 | 29 | 5 | 1 | 31 |
| 2 | Bogotá – Ibagué | 7.67 | 10 | 6.47 | 23 | 4 | 1 | 25 |
| 3 | Bogotá – Girardot | 15.73 | 16 | 9.3 | 35 | 5 | 1 | 37 |
| 4 | Bogotá – Neiva | 6.3 | 19 | 8.93 | 32 | 2 | 1 | 34 |
| 5 | Bogotá – Bucaramanga | 6.97 | 15 | 7.37 | 69 | 2 | 2 | 73 |
| 6 | Pereira – Armenia | 40.17 | 9 | 6.93 | 21 | 12 | 1 | 23 |
| 7 | Duitama – Sogamoso | 27.13 | 4 | 3.5 | 10 | 18 | 1 | 11 |
| 8 | Cartagena – Barranquilla | 14.73 | 7 | 4.7 | 15 | 7 | 1 | 16 |

## Escenarios

| escenario | flota_pico | vehiculos_dia | despachos | conductores_turno_pico | plantilla_conductores |
|---|---|---|---|---|---|
| pronostico_principal | 88 | 1613 | 7250 | 217 | 250 |
| demanda_+10% | 98 | 1757 | 7946 | 241 | 274 |
| demanda_-10% | 79 | 1466 | 6544 | 194 | 224 |
| p90_mlp | 189 | 3025 | 12,536 | 464 | 506 |
| red_puntual | 143 | 2052 | 8973 | 355 | 379 |
| real_ex_post | 105 | 1709 | 7508 | 255 | 301 |

## Sensibilidad

| parametro | cambio | flota_pico | vehiculos_dia | despachos | conductores_turno_pico | plantilla_conductores | delta_vehiculos_dia_pct | delta_flota_pico |
|---|---|---|---|---|---|---|---|---|
| demanda | -10% | 79 | 1466 | 6544 | 194 | 224 | -9.11 | -9 |
| demanda | +10% | 98 | 1757 | 7946 | 241 | 274 | 8.93 | 10 |
| capacidad | -10% | 98 | 1773 | 8014 | 241 | 280 | 9.92 | 10 |
| capacidad | +10% | 81 | 1481 | 6604 | 202 | 231 | -8.18 | -7 |
| ocupacion_objetivo | -10% | 98 | 1773 | 8014 | 241 | 280 | 9.92 | 10 |
| ocupacion_objetivo | +10% | 81 | 1481 | 6604 | 202 | 231 | -8.18 | -7 |
| horas_recorrido | -10% | 82 | 1534 | 7250 | 172 | 195 | -4.9 | -6 |
| horas_recorrido | +10% | 114 | 2043 | 7250 | 237 | 271 | 26.66 | 26 |
| horas_operacion_dia | -10% | 115 | 2068 | 7250 | 217 | 250 | 28.21 | 27 |
| horas_operacion_dia | +10% | 82 | 1527 | 7250 | 217 | 250 | -5.33 | -6 |
| horas_alistamiento_por_tramo | -10% | 88 | 1613 | 7250 | 216 | 247 | 0 | 0 |
| horas_alistamiento_por_tramo | +10% | 106 | 1923 | 7250 | 222 | 254 | 19.22 | 18 |

Parámetro más influyente: horas_operacion_dia

## Valor del pronóstico

| opcion | pares_dia_evaluados | pasajeros_sin_atender | pct_demanda_sin_atender | vehiculos_dia_sobrantes | vehiculos_dia_faltantes | vehiculos_dia_planeados | costo_total_cop |
|---|---|---|---|---|---|---|---|
| Ridge puntual | 240 | 8870 | 5.6 | 139 | 235 | 1613 | 594,750,000 |
| Ridge × 1.30 (colchón de validación) | 240 | 2521 | 1.6 | 415 | 75 | 2049 | 337,998,000 |
| MLP puntual (ensamble) | 240 | 2387 | 1.5 | 418 | 75 | 2052 | 331,332,000 |
| MLP P90 | 240 | 92.4 | 0.1 | 1318 | 2 | 3025 | 598,644,000 |
| GRU puntual (ensamble) | 240 | 3365 | 2.1 | 252 | 130 | 1831 | 315,312,000 |

| razon_costo_vehiculo_sobre_pasajero | Ridge puntual | Ridge × 1.30 (colchón de validación) | MLP puntual (ensamble) | MLP P90 | GRU puntual (ensamble) | mejor_opcion |
|---|---|---|---|---|---|---|
| 0 | 8940 | 2728 | 2596 | 751 | 3491 | MLP P90 |
| 1 | 9009 | 2936 | 2805 | 1410 | 3617 | MLP P90 |
| 2 | 9148 | 3351 | 3223 | 2728 | 3869 | MLP P90 |
| 3 | 9287 | 3766 | 3641 | 4046 | 4121 | MLP puntual (ensamble) |
| 5 | 9565 | 4596 | 4477 | 6682 | 4625 | MLP puntual (ensamble) |
| 8 | 9913 | 5633 | 5522 | 9977 | 5255 | GRU puntual (ensamble) |
| 10 | 10,260 | 6671 | 6567 | 13,272 | 5885 | GRU puntual (ensamble) |
| 15 | 10,955 | 8746 | 8657 | 19,862 | 7145 | GRU puntual (ensamble) |
| 20 | 11,650 | 10,821 | 10,747 | 26,452 | 8405 | GRU puntual (ensamble) |
| 30 | 13,040 | 14,971 | 14,927 | 39,632 | 10,925 | GRU puntual (ensamble) |
| 50 | 15,820 | 23,271 | 23,287 | 65,992 | 15,965 | Ridge puntual |
| 75 | 19,295 | 33,646 | 33,737 | 98,942 | 22,265 | Ridge puntual |
| 100 | 22,770 | 44,021 | 44,187 | 131,892 | 28,565 | Ridge puntual |

## Temporada alta

| semana | flota_pico | vehiculos_dia | despachos | conductores_turno_pico | plantilla_conductores | vehiculos_adicionales_vs_normal | conductores_adicionales_vs_normal |
|---|---|---|---|---|---|---|---|
| semana_normal_observada (2023-11-20 a 2023-11-26) | 52 | 309 | 1445 | 124 | 142 | 0 | 0 |
| semana_alta_pronostico (2023-12-25 a 2023-12-31) | 79 | 418 | 1854 | 203 | 232 | 27 | 90 |
| semana_alta_P90 | 189 | 1046 | 4051 | 464 | 507 | 137 | 365 |
| semana_alta_real_ex_post | 105 | 493 | 1978 | 255 | 293 | 53 | 151 |

Uso medio de la flota adicional en diciembre: 15.6%
