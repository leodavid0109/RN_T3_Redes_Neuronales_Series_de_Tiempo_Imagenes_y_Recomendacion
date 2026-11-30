# Lista de figuras para el Docs del equipo

Orden en que el informe de cierre las cita. Sube cada PNG desde la ruta indicada (relativa a `modulo1/`).
Todas las rutas usan `/`; en el Explorador de Windows es `\`.

## Figuras citadas en el informe (súbelas en este orden)

| Fig. | Sección del informe | Archivo | Título sugerido |
|---|---|---|---|
| 1 | §4 EDA | `resultados/eda/figuras/fig01_series_diarias_16_rutas.png` | Series diarias de pasajeros de las 16 rutas |
| 2 | §4 EDA | `resultados/eda/figuras/fig02_tendencia_mensual_indice.png` | Índice de tendencia mensual por ruta |
| 3 | §4 EDA | `resultados/eda/figuras/fig03_estacionalidad_semanal_mensual.png` | Estacionalidad semanal y mensual |
| 4 | §4 EDA | `resultados/eda/figuras/fig04_autocorrelacion.png` | Autocorrelación por ruta |
| 5 | §4 EDA | `figuras/figD1_descomposicion_ruta.png` | Descomposición de Bogotá → Ibagué (tendencia, anual, semanal, residuo) |
| 6 | §6 Validación | `resultados/mlp/figuras/figM1_mase_por_horizonte.png` | MASE por horizonte en validación (MLP y baselines) |
| 7 | §6 Validación | `resultados/gru/figuras/figG2_mase_por_horizonte.png` | MASE por horizonte en validación (GRU) |
| 8 | §6 Validación | `resultados/mlp/figuras/figM2_mase_por_ruta.png` | MASE por ruta: Ridge frente a MLP |
| 9 | §6 Validación | `resultados/mlp/figuras/figM3_real_vs_pronostico.png` | Real frente a pronóstico en validación, con banda P90 |
| 10 | §6 Validación | `resultados/mlp/figuras/figM4_curva_aprendizaje_y_busqueda.png` | MLP: curva de aprendizaje y búsqueda de hiperparámetros |
| 11 | §6 Validación | `resultados/gru/figuras/figG1_curva_aprendizaje_y_busqueda.png` | GRU: curva de aprendizaje y búsqueda de hiperparámetros |
| 12 | §6 Validación | `resultados/gru/figuras/figG3_semillas_mase.png` | Distribución del MASE entre las 5 semillas (validación) |
| 13 | §5 Modelos | `figuras/figA1_arquitecturas.png` | Diagramas de las arquitecturas MLP y GRU |
| 14 | §7 Prueba | `resultados/prueba/figuras/figT2_error_por_horizonte_prueba.png` | Error por horizonte en la prueba (MAE y MASE) |
| 15 | §7 Prueba | `resultados/prueba/figuras/figT1_real_vs_pronostico_prueba.png` | Prueba: real frente a pronóstico por ruta, con banda P90 |
| 16 | §8 Operación | `resultados/operacion/figuras/figO1_flota_conductores_por_dia.png` | Flota y conductores requeridos por día (diciembre) |
| 17 | §8 Operación | `resultados/operacion/figuras/figO2_sensibilidad_flota.png` | Sensibilidad de la flota a cada parámetro |
| 18 | §8 Operación | `resultados/operacion/figuras/figO3_temporada_alta_y_costos.png` | Temporada alta frente a semana normal y decisión por costos |
| 19 | §7 Prueba | `resultados/prueba/figuras/figT4_30_semillas_prueba.png` | MASE de las 30 semillas por red en la prueba |

## Figuras que EXISTEN pero el informe NO cita (opcionales)

El enunciado penaliza las figuras "huérfanas" (en el Docs, sin mención en el texto). Si subes alguna de estas,
agrégale una frase que la cite; si no, déjalas fuera.

| Archivo | Qué muestra | Sugerencia |
|---|---|---|
| `resultados/prueba/figuras/figT3_comparacion_modelos.png` | Validación frente a prueba y boxplot de semillas (prueba) | Útil en §7; se puede citar como figura extra de la prueba |
| `resultados/eda/figuras/fig05_distribuciones.png` | Distribuciones de demanda por ruta | Opcional para el EDA |
| `resultados/eda/figuras/fig06_revisiones_especificas.png` | Revisiones de Villavicencio, Bucaramanga, Duitama | Opcional para el EDA |
| `resultados/eda/figuras/fig07_sensibilidad_duplicados.png` | Original frente a variante sin duplicados | Opcional para el EDA |
| `resultados/baselines/figuras/figB1_mase_por_horizonte.png` | MASE por horizonte de los baselines | Redundante con la Fig. 6 (que ya incluye baselines) |
| `resultados/baselines/figuras/figB2_mase_por_ruta.png` | MASE por ruta de los baselines | Redundante con la Fig. 8 |
| `resultados/baselines/figuras/figB3_real_vs_pronostico.png` | Real frente a pronóstico de los baselines | Redundante con la Fig. 9 |

## Notas

- Son **19 figuras citadas** (de 27 PNG en total). Las 8 restantes son opcionales o redundantes.
- El informe menciona `fig02`, `fig03` y `fig04` dentro del texto de la "Fig. 1", pero son figuras distintas: aquí van numeradas 2, 3 y 4.
- Si cambias el orden al armar el Docs, actualiza los números "Fig. N" en el texto para que coincidan. El enunciado exige que cada figura esté citada y numerada.
