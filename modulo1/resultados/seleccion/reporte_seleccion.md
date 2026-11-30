# Selección de rutas — reporte generado automáticamente

Generado por `python run.py seleccion`.
Estadísticas de demanda: 2021-01-01 a 2023-12-01 (sin el periodo de prueba). Cobertura: ventana completa. Periodo de prueba: 2023-12-02 a 2023-12-31 (solo conteo de días).

## Códigos DIVIPOLA

| par | codigo | nombre_esperado | nombre_divipola | departamento | cinco_digitos | coincide |
|---|---|---|---|---|---|---|
| 1 | 11001 | BOGOTÁ, D.C. | BOGOTÁ, D.C. | BOGOTÁ, D.C. | sí | sí |
| 1 | 50001 | VILLAVICENCIO | VILLAVICENCIO | META | sí | sí |
| 2 | 73001 | IBAGUÉ | IBAGUÉ | TOLIMA | sí | sí |
| 3 | 25307 | GIRARDOT | GIRARDOT | CUNDINAMARCA | sí | sí |
| 4 | 41001 | NEIVA | NEIVA | HUILA | sí | sí |
| 5 | 68001 | BUCARAMANGA | BUCARAMANGA | SANTANDER | sí | sí |
| 6 | 66001 | PEREIRA | PEREIRA | RISARALDA | sí | sí |
| 6 | 63001 | ARMENIA | ARMENIA | QUINDÍO | sí | sí |
| 7 | 15238 | DUITAMA | DUITAMA | BOYACÁ | sí | sí |
| 7 | 15759 | SOGAMOSO | SOGAMOSO | BOYACÁ | sí | sí |
| 8 | 13001 | CARTAGENA DE INDIAS | CARTAGENA DE INDIAS | BOLÍVAR | sí | sí |
| 8 | 08001 | BARRANQUILLA | BARRANQUILLA | ATLÁNTICO | sí | sí |

## Evaluación de los sentidos

| par | ruta | municipio_origen | municipio_destino | distancia_km | pasajeros_entreno | pasajeros_dia_media_entreno | pasajeros_dia_mediana_entreno | despachos_entreno | dias_observados_ventana | pct_cobertura | racha_max_faltante | dias_cero_entreno | racha_max_ceros_entreno | prueba_dias_observados | pct_reduccion_sin_dup_entreno | estado_final | motivo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 11001-50001 | BOGOTÁ, D.C. | VILLAVICENCIO | 79.1 | 1,075,768 | 1010 | 984 | 116,680 | 1095 | 100 | 0 | 0 | 0 | 30 | 5 | seleccionada | cumple todos los criterios |
| 1 | 50001-11001 | VILLAVICENCIO | BOGOTÁ, D.C. | 79.1 | 2,512,804 | 2368 | 2150 | 205,822 | 1091 | 99.6 | 3 | 4 | 2 | 30 | 25.4 | seleccionada | cumple todos los criterios |
| 2 | 11001-73001 | BOGOTÁ, D.C. | IBAGUÉ | 122.9 | 874,986 | 821.6 | 724 | 126,345 | 1095 | 100 | 0 | 0 | 0 | 30 | 3.5 | seleccionada | cumple todos los criterios |
| 2 | 73001-11001 | IBAGUÉ | BOGOTÁ, D.C. | 122.9 | 1,736,244 | 1630 | 1539 | 121,173 | 1095 | 100 | 0 | 3 | 3 | 30 | 5.9 | seleccionada | cumple todos los criterios |
| 3 | 11001-25307 | BOGOTÁ, D.C. | GIRARDOT | 85.3 | 1,012,493 | 950.7 | 745 | 180,874 | 1095 | 100 | 0 | 0 | 0 | 30 | 7.1 | seleccionada | cumple todos los criterios |
| 3 | 25307-11001 | GIRARDOT | BOGOTÁ, D.C. | 85.3 | 1,637,818 | 1538 | 1403 | 179,880 | 1095 | 100 | 0 | 2 | 2 | 30 | 12.8 | seleccionada | cumple todos los criterios |
| 4 | 11001-41001 | BOGOTÁ, D.C. | NEIVA | 230.6 | 646,964 | 607.5 | 522 | 56,994 | 1095 | 100 | 0 | 0 | 0 | 30 | 2 | seleccionada | cumple todos los criterios |
| 4 | 41001-11001 | NEIVA | BOGOTÁ, D.C. | 230.6 | 1,077,174 | 1017 | 911 | 62,943 | 1089 | 99.5 | 4 | 1 | 1 | 30 | 2 | seleccionada | cumple todos los criterios |
| 5 | 11001-68001 | BOGOTÁ, D.C. | BUCARAMANGA | 294.8 | 757,991 | 712.4 | 643 | 51,290 | 1094 | 99.9 | 1 | 0 | 0 | 30 | 4.1 | seleccionada | cumple todos los criterios |
| 5 | 68001-11001 | BUCARAMANGA | BOGOTÁ, D.C. | 294.8 | 757,745 | 739.3 | 714 | 54,634 | 1055 | 96.3 | 6 | 3 | 1 | 30 | 2.8 | seleccionada | cumple todos los criterios |
| 6 | 66001-63001 | PEREIRA | ARMENIA | 30.2 | 2,255,904 | 2118 | 2099 | 187,307 | 1095 | 100 | 0 | 0 | 0 | 30 | 29 | seleccionada | cumple todos los criterios |
| 6 | 63001-66001 | ARMENIA | PEREIRA | 30.2 | 1,223,172 | 1148 | 1126 | 109,742 | 1095 | 100 | 0 | 0 | 0 | 30 | 16.1 | seleccionada | cumple todos los criterios |
| 7 | 15238-15759 | DUITAMA | SOGAMOSO | 16.1 | 1,666,866 | 1567 | 1552 | 203,508 | 1094 | 99.9 | 1 | 7 | 2 | 30 | 51.1 | seleccionada | cumple todos los criterios |
| 7 | 15759-15238 | SOGAMOSO | DUITAMA | 16.1 | 1,222,727 | 1150 | 1170 | 195,237 | 1093 | 99.8 | 2 | 2 | 1 | 30 | 17.2 | seleccionada | cumple todos los criterios |
| 8 | 13001-08001 | CARTAGENA DE INDIAS | BARRANQUILLA | 99.4 | 1,388,369 | 1304 | 1272 | 105,874 | 1095 | 100 | 0 | 2 | 2 | 30 | 16.1 | seleccionada | cumple todos los criterios |
| 8 | 08001-13001 | BARRANQUILLA | CARTAGENA DE INDIAS | 99.4 | 870,893 | 817.7 | 771 | 127,286 | 1095 | 100 | 0 | 0 | 0 | 30 | 26.9 | seleccionada | cumple todos los criterios |

Indicadores de revisión (no excluyen):

| ruta | municipio_origen | municipio_destino | revisar_ceros | meses_volumen_filas_atipico | lista_meses_volumen_atipico | terminales_cobertura_parcial | dias_sin_registro_terminal_activa | dias_sin_cobertura_terminal | corr_con_vs_sin_dup_entreno |
|---|---|---|---|---|---|---|---|---|---|
| 11001-50001 | BOGOTÁ, D.C. | VILLAVICENCIO | no | 1 | 2021-05 |  | 0 | 0 | 0.995 |
| 50001-11001 | VILLAVICENCIO | BOGOTÁ, D.C. | no | 2 | 2021-05, 2023-08 |  | 1 | 3 | 0.921 |
| 11001-73001 | BOGOTÁ, D.C. | IBAGUÉ | no | 0 |  |  | 0 | 0 | 0.998 |
| 73001-11001 | IBAGUÉ | BOGOTÁ, D.C. | no | 0 |  |  | 0 | 0 | 0.993 |
| 11001-25307 | BOGOTÁ, D.C. | GIRARDOT | no | 0 |  |  | 0 | 0 | 0.998 |
| 25307-11001 | GIRARDOT | BOGOTÁ, D.C. | no | 0 |  |  | 0 | 0 | 0.993 |
| 11001-41001 | BOGOTÁ, D.C. | NEIVA | no | 1 | 2021-05 |  | 0 | 0 | 0.999 |
| 41001-11001 | NEIVA | BOGOTÁ, D.C. | no | 1 | 2021-05 |  | 6 | 0 | 0.998 |
| 11001-68001 | BOGOTÁ, D.C. | BUCARAMANGA | no | 0 |  |  | 1 | 0 | 0.996 |
| 68001-11001 | BUCARAMANGA | BOGOTÁ, D.C. | no | 0 |  |  | 40 | 0 | 0.997 |
| 66001-63001 | PEREIRA | ARMENIA | no | 0 |  |  | 0 | 0 | 0.862 |
| 63001-66001 | ARMENIA | PEREIRA | no | 0 |  |  | 0 | 0 | 0.881 |
| 15238-15759 | DUITAMA | SOGAMOSO | no | 1 | 2021-05 |  | 1 | 0 | 0.693 |
| 15759-15238 | SOGAMOSO | DUITAMA | no | 1 | 2021-05 |  | 1 | 1 | 0.934 |
| 13001-08001 | CARTAGENA DE INDIAS | BARRANQUILLA | no | 0 |  |  | 0 | 0 | 0.968 |
| 08001-13001 | BARRANQUILLA | CARTAGENA DE INDIAS | no | 0 |  |  | 0 | 0 | 0.875 |

Detalle: meses con volumen de filas atípico y días faltantes por año:

| ruta | mes | filas_dia_mes | filas_dia_mediana_meses |
|---|---|---|---|
| 11001-50001 | 2021-05 | 46.6 | 115.7 |
| 50001-11001 | 2021-05 | 80.7 | 175.4 |
| 50001-11001 | 2023-08 | 87 | 175.4 |
| 50001-11001 | faltantes 2022 | 4 |  |
| 11001-41001 | 2021-05 | 24.3 | 52.6 |
| 41001-11001 | 2021-05 | 26.6 | 58.9 |
| 41001-11001 | faltantes 2021 | 6 |  |
| 11001-68001 | faltantes 2021 | 1 |  |
| 68001-11001 | faltantes 2021 | 5 |  |
| 68001-11001 | faltantes 2022 | 12 |  |
| 68001-11001 | faltantes 2023 | 23 |  |
| 15238-15759 | 2021-05 | 76.4 | 189.8 |
| 15238-15759 | faltantes 2021 | 1 |  |
| 15759-15238 | 2021-05 | 66.1 | 160.6 |
| 15759-15238 | faltantes 2021 | 2 |  |

## Validaciones automáticas

| validacion | resultado | detalle |
|---|---|---|
| códigos DIVIPOLA de 5 dígitos y nombre esperado | OK |  |
| cada par seleccionado tiene sus dos sentidos | OK |  |
| cobertura ≥ 95 % | OK |  |
| racha de faltantes ≤ 7 | OK |  |
| periodo de prueba 30/30 | OK |  |
| ninguna ruta excluida por decisión (N1, N2, Etapa 0) | OK |  |
| sin marcas geográficas | OK |  |
| alerta de régimen de ceros (80 %) registrada como revisión, no exclusión | OK | sentidos seleccionados con alerta: 0 |
| estadísticas de demanda sin días del periodo de prueba | OK | último día usado: 2023-12-01; inicio de prueba: 2023-12-02 |
| días de prueba sin captura incompleta (Etapa 1) | OK | normal: 29; atipico_bajo: 1 |

## Reemplazos propuestos (no incorporados)

Ningún par falló: no se requieren reemplazos.

## Resumen

{'pares_evaluados': 8, 'pares_seleccionados': 8, 'sentidos_seleccionados': 16, 'pares_no_seleccionados': [], 'distancia_km_rango': [16.1, 294.8], 'pasajeros_dia_media_entreno_rango': [np.float64(607.5), np.float64(2368.3)], 'pct_reduccion_sin_dup_rango': [np.float64(2.0), np.float64(51.1)], 'departamentos': ['ATLÁNTICO', 'BOGOTÁ, D.C.', 'BOLÍVAR', 'BOYACÁ', 'CUNDINAMARCA', 'HUILA', 'META', 'QUINDÍO', 'RISARALDA', 'SANTANDER', 'TOLIMA'], 'sentidos_con_indicadores_revision': 6, 'validaciones': {'OK': 10}, 'asimetria_ida_vuelta_max_sobre_min': {1: 2.34, 2: 1.98, 3: 1.62, 4: 1.67, 5: 1.04, 6: 1.84, 7: 1.36, 8: 1.59}}
