# Lista de tablas para el Docs del equipo

El informe de cierre numera las tablas de 2 a 13, pero **se saltó la 1, 3, 4 y 5**.
Al pasarlas al Docs conviene **renumerarlas 1–9** (columna "Nº en el Docs").
Cada tabla ya está escrita en Markdown dentro de `informe_cierre_modulo1.md` (columna "Línea");
reconstrúyela desde ahí, no desde el CSV. El CSV es solo la fuente verificable (tiene columnas extra).

| Nº en el Docs | Nº actual en el informe | Línea del .md | Contenido | CSV de origen |
|---|---|---|---|---|
| 1 | Tabla 2 | ~37 | Pares de rutas y distancia (16 series) | `data/processed/rutas_seleccionadas_propuesta.csv` |
| 2 | Tabla 6 | ~125 | Resultados de validación (MAE, RMSE, MASE, parámetros) | `resultados/mlp/03_metricas_globales.csv` + `resultados/gru/03_metricas_globales.csv` |
| 3 | Tabla 7 | ~167 | Prueba global, con comparación validación vs. prueba | `resultados/prueba/01_metricas_globales.csv` + `10_validacion_vs_prueba.csv` |
| 4 | Tabla 8 | ~187 | MASE por grupo de horizonte en la prueba | `resultados/prueba/02_metricas_por_horizonte.csv` |
| 5 | Tabla 9 | ~196 | MASE por tipo de día (normal, festivo, fin de año, Navidad) | `resultados/prueba/05_metricas_por_tipo_de_dia.csv` |
| 6 | Tabla 10 | ~235 | Resumen operativo por par (despachos, vehículos, conductores) | `resultados/operacion/03_resumen_por_par.csv` |
| 7 | Tabla 11 | ~253 | Escenarios de demanda (principal, ±10 %, P90, real) | `resultados/operacion/04_escenarios.csv` |
| 8 | Tabla 12 | ~278 | Valor del pronóstico: puntual frente a P90 | `resultados/operacion/07_valor_del_pronostico.csv` (+ `08_decision_segun_costos.csv`) |
| 9 | Tabla 13 | ~307 | Temporada alta frente a semana normal | `resultados/operacion/09_temporada_alta_vs_normal.csv` |

## Tablas por semilla (en el texto, sin número; opcionales)

- **Por semilla en validación** (5 semillas): `resultados/mlp/02_metricas_por_semilla.csv`, `resultados/gru/02_metricas_por_semilla.csv`.
- **30 semillas en la prueba** (media, desv., mejor, peor): `resultados/prueba/14_resumen_30_semillas.csv`. Ya aparece en el texto de §7.

## Notas

- Son **9 tablas numeradas** para el Docs (renumeradas 1–9).
- Hay más tablas de detalle en el informe sin número (por ruta, por horizonte diario, P90 por ruta). Súbelas solo si tu equipo las necesita; si lo haces, dales número y cítalas.
- Al renumerar, cambia también las menciones "Tabla N" en el texto del informe para que coincidan.
- El Markdown con `|` no se pega como tabla en Google Docs: usa Insertar → Tabla, o pega primero en Google Sheets.
