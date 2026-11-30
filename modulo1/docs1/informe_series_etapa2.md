# Etapa 2 — Construcción y validación de series diarias (Módulo 1)

Todas las cifras provienen de `resultados/series/` y `data/processed/`, y se regeneran con `python run.py series` (desde `modulo1/`). El reporte automático con todas las tablas es `resultados/series/reporte_series.md`.

Convención: **Hecho** = verificado en los datos. **Observación** = patrón derivado. **Hipótesis** = explicación sin comprobar. **Decisión** = requiere aprobación.

---

> **Actualización tras la aprobación de N1–N5.** Las series se regeneraron con las decisiones N1, N2 y N4 (ver `docs1/informe_seleccion_rutas.md`, sección 1). Los conteos de candidatas de este documento corresponden a la versión anterior: antes había 392 candidatas y 394 rutas en el panel; ahora hay 415 y 419. Las demás cifras (agregación, duplicados, Sibaté y periodo de prueba) no cambian. Las cifras vigentes están en `resultados/series/resumen_series.json`.

## 1. Decisiones aplicadas (aprobadas tras la Etapa 1)

| ID | Decisión aprobada | Cómo se aplicó en esta etapa |
|---|---|---|
| D1 | Conservar duplicados; variante sin duplicados exactos solo para sensibilidad | Cada agregado tiene una columna `*_sin_dup` calculada con la primera aparición de cada fila idéntica. La serie principal es la que conserva todas las filas |
| D2 | Excluir las 3 fechas imposibles sin corregirlas | Quedan fuera de toda agregación: 3 filas, 26 pasajeros (`00_fechas_excluidas_D2.csv`) |
| D3 | Rutas largas de una sola terminal: marcar, evaluar evidencia, excluir solo contradicciones fuertes documentadas | Se marcan como `sospechosa_D3` y se reúne la evidencia en `evidencia_D3_rutas_sospechosas.csv`. Se propone un criterio de contradicción fuerte (sección 6), pero no se aplica |
| D4 | Días atípicos de calendario = demanda real | Se conservan como observaciones válidas, con la marca `dia_atipico_calendario` |
| D5 | Días sin registros = faltante, nunca cero | Estados `sin_registro_terminal_activa` y `sin_cobertura_terminal`, con pasajeros vacíos |
| D6 | Investigar Bogotá → Sibaté; no incluirla hasta comprenderla | Estado `en_investigacion` y análisis en la sección 7 |
| D7 | Prueba de temporada alta: 2023-12-02 a 2023-12-31 | Solo se verifica la cobertura (sección 8); no se usan los valores de demanda de ese periodo |
| D8 | Umbrales = alertas, sin eliminación automática | Los umbrales producen etiquetas y alertas. Ninguna ruta se elimina de los archivos |

Se mantiene la exclusión previa de **Cali → 47570** (decisión aprobada en la Etapa 0, punto 4): estado `excluida_por_decision`.

---

## 2. Definiciones

- **Ruta:** par (MUNICIPIO_ORIGEN_RUTA, MUNICIPIO_DESTINO_RUTA), con los códigos DIVIPOLA como texto de 5 caracteres (`05001`, no `5001`). Los dos sentidos son series distintas.
- **Serie principal:** suma diaria de PASAJEROS de los despachos `TIPO_DESPACHO = ORIGEN` de la ruta, sumando todas las terminales, clases y niveles.
- **Serie complementaria:** la misma suma para `TRANSITO`, en un archivo aparte. Nunca se suma a ORIGEN. Sus despachos no deben usarse para dimensionar flota (el mismo vehículo aparece en varias terminales).
- **Ventana:** del 2021-01-01 al 2023-12-31 (1.095 días). Según la Etapa 1 tiene 1.085 días normales, 10 días atípicos de calendario y 0 días incompletos.
- **Estado de cada ruta-día:**

| Estado | Condición | Pasajeros en el panel |
|---|---|---|
| `demanda_observada` | Hay filas ORIGEN de la ruta y suman > 0 | Valor observado |
| `cero_observado` | Hay filas y suman 0 | 0 (observado) |
| `sin_registro_terminal_activa` | No hay filas, pero alguna terminal que despacha la ruta reportó ese día | Vacío (faltante) |
| `sin_cobertura_terminal` | Ninguna terminal que despacha la ruta reportó ese día | Vacío (faltante) |
| `periodo_incompleto` | Día marcado en la Etapa 1 como sin registros, captura muy baja o incompleto | Vacío (faltante). En esta ventana no ocurre |

"Terminales que despachan la ruta" son las que tienen al menos una fila ORIGEN de esa ruta en la ventana.

---

## 3. Archivos producidos

### Datos procesados (`data/processed/`, versionables: 15,6 MB en total)

| Archivo | KB | Contenido |
|---|---|---|
| `series_origen_registros.csv.gz` | 9.617 | Una fila por ruta-día **con registros** ORIGEN (1.368.750 filas, todas las rutas). Columnas: `fecha, origen, destino, filas, despachos, pasajeros, filas_pasajeros_cero, filas_sin_dup, despachos_sin_dup, pasajeros_sin_dup` |
| `series_transito_registros.csv.gz` | 3.202 | Igual, para TRANSITO (601.193 filas): `fecha, origen, destino, filas, despachos, pasajeros, pasajeros_sin_dup` |
| `series_origen_panel_cobertura.csv.gz` | 2.823 | Panel **denso** (una fila por ruta y día del calendario) para las 394 rutas que cumplen los criterios de cobertura: `fecha, origen, destino, estado_dia, pasajeros, pasajeros_sin_dup, despachos, dia_atipico_calendario`. En los días faltantes, los pasajeros quedan vacíos, no en 0 |

Al leerlos, los códigos deben cargarse como texto: `pd.read_csv(..., dtype={"origen": str, "destino": str})`.

### Resultados (`resultados/series/`)

| Archivo | Contenido |
|---|---|
| `rutas_cobertura_y_candidatas.csv` | Una fila por ruta ORIGEN (1.861): cobertura por estado, rachas, tramos, demanda media, CV, sensibilidad a duplicados, prueba de diciembre, sentido inverso, marcas geográficas, alertas, `estado_candidata` y `motivo` |
| `evidencia_D3_rutas_sospechosas.csv` | Evidencia geográfica, temporal y operativa de las rutas largas sin rastro intermedio o con homónimo cercano |
| `duplicados_total_diario_origen.csv` | Total diario con y sin duplicados |
| `rutas_pct_filas_cero_mensual.csv.gz` | Porcentaje de filas con 0 pasajeros por ruta y mes (alerta de régimen de ceros) |
| `sibate_*.csv` | Investigación D6 (diario, mensual, rachas, comparación de días) |
| `prueba_dic2023_cobertura_diaria.csv` | Estado de captura de cada día del periodo de prueba |
| `00_fechas_excluidas_D2.csv` | Fechas excluidas |
| `resumen_series.json`, `reporte_series.md`, `config_efectiva_series.json` | Resumen, reporte automático y configuración usada |

---

## 4. Agregación y controles

- **Hecho:** en la ventana hay 34.285.476 filas. La agregación conserva exactamente el número de filas y la suma de pasajeros; el script lo verifica con un `assert`.
- **Hecho:** totales en la ventana:
  - ORIGEN: 227.289.969 pasajeros y 28.303.555 despachos.
  - TRANSITO: 50.100.279 pasajeros y 7.063.550 despachos.
- **Hecho:** 1.861 rutas tienen al menos un despacho ORIGEN en la ventana.
- **Reutilización:** la interpretación de fechas, la clave de fila completa y la distancia se movieron a `src/m1/base.py`, que comparten la auditoría y las series. Tras el cambio se volvió a ejecutar la auditoría: los 41 CSV y el resumen JSON son **idénticos byte a byte** a los de la Etapa 1.

---

## 5. Cobertura por ruta y candidatas

**Criterios de cobertura** (configurables en `configs/series.json`; son alertas, D8):

| Criterio | Umbral |
|---|---|
| Días observados (demanda o cero) en la ventana | ≥ 95 % |
| Racha máxima de días faltantes | ≤ 7 |
| Días observados en el periodo de prueba | 30 de 30 |
| Días con cero observado | ≤ 5 % de los días observados |
| Racha máxima de ceros observados | ≤ 7 |

**Resultados** (`estado_candidata` se asigna en este orden de prioridad):

| Estado | Rutas | Significado |
|---|---|---|
| `candidata` | 392 | Cumple todos los criterios y no tiene marcas geográficas |
| `cobertura_insuficiente` | 1.244 | Incumple al menos un criterio |
| `sospechosa_D3` | 223 | Tiene alguna marca geográfica: 156 con origen distinto a la terminal, 56 sin rastro intermedio, 7 con ambas, 3 sin rastro y con homónimo, 1 con homónimo. Solo 2 de ellas cumplen la cobertura |
| `excluida_por_decision` | 1 | Cali → 47570 |
| `en_investigacion` | 1 | Bogotá → Sibaté |

- **Hecho:** las fallas de cobertura más frecuentes son la racha de faltantes > 7 días (1.035 rutas), la prueba incompleta (942), menos del 95 % de días observados (810), más del 5 % de ceros (418) y rachas de ceros > 7 (118). Una ruta puede tener varias.
- **Hecho:** de las 392 candidatas, **53 tienen su sentido inverso también como candidata** (`par_ida_vuelta_candidato`). Ninguna de esas 53 tiene alerta de régimen de ceros.
- **Hecho:** en el panel de 394 rutas × 1.095 días hay 426.486 días con demanda observada, 2.061 con cero observado, 2.738 sin registro con la terminal activa y 145 sin cobertura de terminal.
- **Alerta nueva (régimen de ceros):** la encontré al investigar Sibaté (sección 7). Se activa en los meses con 30 o más filas en los que al menos el 80 % de las filas registra 0 pasajeros. Los criterios diarios no la detectan, porque un día puede sumar unos pocos pasajeros y contar como "demanda observada". Hay 3 candidatas con alerta:
  - **Bogotá → Villapinzón:** 18 meses, de 2021-01 a 2022-10. Es el mismo patrón que Sibaté.
  - **Villavicencio → Acacías** y **Villavicencio → Fuente de Oro:** 1 mes cada una (2021-10).

  Siguen como `candidata`, pero con la alerta escrita en `motivo`.

**Candidatas con par ida y vuelta, por demanda media diaria** (extracto; la lista completa está en `rutas_cobertura_y_candidatas.csv`):

| Ruta | km | Pasajeros/día (media) | % días observados | Ceros | Prueba (días) | % reducción sin duplicados |
|---|---|---|---|---|---|---|
| Villavicencio → Bogotá | 79 | 2.384 | 99,6 | 4 | 30 | 25,5 |
| Bogotá → Villavicencio | 79 | 1.028 | 100 | 0 | 30 | 5,1 |
| Pereira → Armenia | 30 | 2.135 | 100 | 0 | 30 | 29,3 |
| Armenia → Pereira | 30 | 1.154 | 100 | 0 | 30 | 16,2 |
| Ibagué → Bogotá | 123 | 1.636 | 100 | 3 | 30 | 5,9 |
| Bogotá → Ibagué | 123 | 838 | 100 | 0 | 30 | 3,6 |
| Duitama → Sogamoso | 16 | 1.576 | 99,9 | 7 | 30 | 51,6 |
| Sogamoso → Duitama | 16 | 1.160 | 99,8 | 2 | 30 | 17,7 |
| Girardot → Bogotá | 85 | 1.546 | 100 | 2 | 30 | 13,1 |
| Bogotá → Girardot | 85 | 972 | 100 | 0 | 30 | 7,3 |
| Sogamoso → Bogotá | 177 | 1.304 | 99,6 | 2 | 30 | 6,6 |
| Bogotá → Sogamoso | 177 | 930 | 99,7 | 0 | 30 | 8,6 |
| Cartagena → Barranquilla | 99 | 1.315 | 100 | 2 | 30 | 16,4 |
| Barranquilla → Cartagena | 99 | 824 | 100 | 0 | 30 | 27,0 |
| Neiva → Bogotá | 231 | 1.024 | 99,5 | 1 | 30 | 2,0 |
| Bogotá → Neiva | 231 | 625 | 100 | 0 | 30 | 2,1 |
| Bucaramanga → Bogotá | 295 | 743 | 96,3 | 3 | 30 | 2,8 |
| Bogotá → Bucaramanga | 295 | 726 | 99,9 | 0 | 30 | 4,3 |

**Observación:** en casi todos los pares, el sentido que sale de Bogotá tiene menos pasajeros ORIGEN que el que llega. Puede deberse a que en Bogotá la salida se reparte entre tres terminales y parte de los pasajeros se registra como TRANSITO (Etapa 1, A10). Esto es una hipótesis.

---

## 6. Evidencia para rutas sospechosas (D3)

**Referencia:** las 167 rutas de más de 300 km registradas por **2 o más terminales**. Tienen rastro intermedio, así que son verificables. En ellas:
- La frecuencia máxima es de 59,0 despachos por día observado (p95: 23,2).
- La mediana es de 17,3 pasajeros por despacho.
- La mediana de filas nocturnas (20 h a 4 h) es del 23,5 %.

**Hecho:** 5 rutas son largas, las reporta una sola terminal y tienen una frecuencia **mayor que la de cualquier** ruta larga verificable. Todas salen de Cali:

| Ruta | km | Despachos/día | Pasajeros/despacho | % filas nocturnas | % BÁSICO | Observación |
|---|---|---|---|---|---|---|
| Cali → 47570 Puebloviejo | 878 | 315,9 | 7,3 | 7,4 | 100 | Ya excluida por decisión |
| Cali → 70713 San Onofre | 712 | 96,7 | 11,1 | 4,4 | 100 | |
| Cali → 15518 Pajarito | 472 | 68,4 | 7,9 | 7,4 | 100 | |
| Cali → 70110 Buenavista | 679 | 62,6 | 9,2 | 6,0 | 100 | Homónimo Buenavista (Quindío) a 136 km; datos solo desde 2022-05-23 |
| Cali → 08141 Candelaria | 804 | 62,7 | 4,9 | 2,9 | 100 | Homónimo Candelaria (Valle) a 19,4 km |

- **Observación:** las cinco tienen 100 % de servicio BÁSICO y menos del 8 % de salidas nocturnas, frente a 23,5 % en la referencia. Sus pasajeros por despacho (4,9–11,1) están por debajo de los 17,3 de la referencia. El perfil es de rutas cortas de alta frecuencia.
- **Propuesta (no aplicada):** definir "contradicción fuerte" como ruta larga + una sola terminal + frecuencia mayor que el máximo de la referencia. Con ese criterio entran exactamente estas 5 rutas.
- No incluí el porcentaje de salidas nocturnas en el criterio, porque el p5 de la referencia es 0 % y no discrimina; se reporta solo como evidencia.
- Las demás rutas sospechosas siguen marcadas sin exclusión. Ninguna de estas cinco cumple hoy el estado `candidata`, porque las marcas geográficas tienen prioridad.

---

## 7. Investigación Bogotá → Sibaté (D6)

**Hechos:**
- **Volumen y terminales:** hay 859.958 filas ORIGEN entre el 2020-12-30 y el 2026-04-06, con 1.533 días con registro. Todas son de nivel LUJO, de las terminales Salitre y Sur, y en su mayoría MICROBUS.
- **Régimen mensual:**

  | Periodo | % de filas con 0 pasajeros | Pasajeros por mes | Días con suma 0 por mes |
  |---|---|---|---|
  | 2021-01 a 2023-04 | 89–99,8 % | 150–3.500 | 1–16 |
  | 2023-05 (transición) | 76 % | 39.235 | 4 |
  | 2023-06 a 2023-12 | 4,8–19,6 % | 121.000–181.000 | 0 |
  | 2025 | 1,4–2,9 % | 124.000–190.000 | 0 |

- **Actividad registrada:** los días con suma 0 tienen el mismo volumen de filas (536 por día) que los días con pasajeros (566). También coinciden las terminales, la mezcla de clases (≈ 59 % MICROBUS, 30 % BUSETA, 11 % BUS) y las horas pico (08 y 16 h).
- **Estado del dataset:** 239 de los 256 días con suma 0 son días normales a nivel de dataset.
- **Resto de la terminal:** los otros despachos ORIGEN de Bogotá Salitre tienen casi la misma suma diaria los días en que Sibaté suma 0 (19.233 pasajeros) que los demás días (19.906).
- **Duplicados:** el 78 % de los pasajeros de la ruta en la ventana desaparece en la variante sin duplicados. Es más que la reducción máxima de las 394 rutas con cobertura (61,2 %). El 80,8 % de las filas de los días con pasajeros son excedentes, porque las filas en 0 se repiten mucho.
- **Rachas:** la racha más larga de días con suma 0 es de 6 días (2022-04-23 a 2022-04-28). Por eso la ruta no superaba el umbral de rachas de ceros (7), pero sí el de porcentaje de días en cero (22 %).

**Interpretación:**
- **Observación:** hasta abril de 2023 la ruta registra unos 570 despachos diarios con casi ningún pasajero. Desde junio de 2023 registra 120.000–180.000 pasajeros por mes, con el mismo número de despachos, las mismas horas y las mismas terminales.
- **Hipótesis:** un cambio en el reporte de pasajeros de esta ruta en mayo de 2023. Los despachos se registraban, pero los pasajeros no se capturaban. Sería una falla de registro y no una demanda nula: una operación de 570 despachos diarios durante 28 meses con casi cero pasajeros no es plausible. Los datos no permiten confirmar la causa.
- **Consecuencia:** en 2021–2023, la serie de Sibaté mezcla dos regímenes de medición. Modelarla en esa ventana enseñaría al modelo un "salto" de demanda que es un artefacto de registro.
- **Hallazgo general:** Bogotá → Villapinzón tiene el mismo patrón entre 2021-01 y 2022-10. Por eso agregué la alerta mensual de régimen de ceros (sección 5).

---

## 8. Periodo de prueba: 2023-12-02 a 2023-12-31 (D7)

- **Hecho:** de los 30 días, 29 son normales y 1 es atípico de calendario (2023-12-25, que por D4 es demanda real). Ningún día está incompleto y reportan como mínimo 46 terminales.
- **Hecho:** 713 rutas tienen los 30 días observados. Por construcción, todas las candidatas los tienen.
- **Origen del pronóstico:** 2023-12-01. Con un horizonte de 30 días, el modelo usaría información hasta el 1 de diciembre para pronosticar del 2 al 31.
- **Sin fuga de información:** de este periodo solo se usó si hay registros o no (disponibilidad de datos), nunca los valores de demanda. La selección de rutas no depende de la demanda de diciembre de 2023.
- **Conclusión:** la cobertura del periodo de prueba es adecuada.

---

## 9. Sensibilidad a duplicados (D1)

- **Hecho (total ORIGEN de la ventana):** quitar los duplicados exactos reduce los pasajeros de 227.289.969 a 191.781.055 (−15,6 %).
  - La reducción diaria va de 10,9 % (p5) a 20,7 % (p95); la mediana es 14,7 %.
  - La correlación entre la serie total con y sin duplicados es 0,994.
- **Hecho (394 rutas con cobertura):**
  - La reducción mediana es 2,1 %, con p75 de 10,5 %, p95 de 37,2 % y máximo de 61,2 %.
  - La correlación diaria entre las dos variantes tiene mediana 0,995, p5 de 0,874 y mínimo de 0,684.
- **Observación:** en la mayoría de las rutas, los duplicados cambian poco el nivel y casi nada la forma de la serie. En algunas rutas cortas de alta frecuencia el efecto es grande: Duitama → Sogamoso −51,6 %, Duitama → Tunja −42,4 % y Barranquilla → Santa Marta −42,3 %. En esas rutas, la elección entre las dos variantes afecta directamente la flota.

---

## 10. Decisiones que requieren aprobación

**N1. Bogotá → Sibaté y Bogotá → Villapinzón.**
- (a) Excluirlas de las candidatas en la ventana 2021–2023. Ventaja: evita modelar un artefacto de registro. Desventaja: se pierde una ruta de alta frecuencia.
- (b) Usar solo el tramo posterior al cambio de régimen (Sibaté desde 2023-06). Desventaja: quedan unos 7 meses dentro de la ventana, lo cual es insuficiente para la estacionalidad anual.
- (c) Mantenerlas con una variable indicadora del cambio de régimen. Desventaja: complica la comparación justa entre modelos.
- **Recomendación:** (a).

**N2. Las 5 rutas de Cali con contradicción fuerte propuesta (sección 6).**
- (a) Aprobar el criterio y excluirlas de la selección inicial. Ventaja: el criterio es objetivo, reproducible y documentado.
- (b) Mantenerlas como sospechosas, sin exclusión formal. En la práctica tampoco serían seleccionadas.
- **Recomendación:** (a).

**N3. Sensibilidad a duplicados como criterio de selección.**
- (a) Preferir rutas con reducción sin duplicados menor al 20 %. Ventaja: las conclusiones de flota serían menos dependientes de la hipótesis H1. Desventaja: excluye pares importantes como Pereira ↔ Armenia y Duitama ↔ Sogamoso.
- (b) No usarla como criterio; reportar ambas variantes en las rutas elegidas.
- **Recomendación:** (b), e incluir al menos un par con alta sensibilidad para mostrar el efecto.

**N4. Criterios de cobertura de la sección 5.** Aprobar o ajustar los umbrales (95 %, 7 días, 30/30, 5 %, 7 días y la alerta de 80 %).

**N5. Preselección de rutas** (todavía no es una selección). Propuesta para revisar en la siguiente etapa: entre 6 y 9 pares de ida y vuelta (12–18 series) de la tabla de la sección 5. Priorizaría:
- variedad de distancia (16–295 km) y de nivel de demanda;
- pares sin alerta;
- al menos un par con alta sensibilidad a duplicados.

Por ejemplo: Villavicencio ↔ Bogotá, Pereira ↔ Armenia, Ibagué ↔ Bogotá, Duitama ↔ Sogamoso, Girardot ↔ Bogotá, Cartagena ↔ Barranquilla, Neiva ↔ Bogotá y Bucaramanga ↔ Bogotá. Necesito tu criterio para fijar la lista.

**N6. Modelo global o por ruta.** Las 392 candidatas permitirían entrenar un modelo global con muchas más series que las 10–20 que se evaluarían. Esta decisión corresponde a la etapa de modelos; solo la dejo señalada.

---

## 11. Limitaciones

- La serie ORIGEN mide abordajes en la terminal de origen; no incluye a quienes suben en tránsito ni en la vía, y está limitada por la oferta.
- La legitimidad de los duplicados sigue sin poder demostrarse (H1).
- "Sin registro con terminal activa" puede ser falta real de servicio o un registro omitido. Por D5 se trata como faltante.
- Los cambios de régimen de registro (Sibaté, Villapinzón) solo se detectan si afectan a la mayoría de las filas de un mes. Cambios más sutiles pueden pasar desapercibidos.
- No generé figuras porque matplotlib no está instalado. Pido autorización para instalarlo en la Etapa 3: análisis descriptivo, series por ruta y descomposición de tendencia y estacionalidad.

## 12. Reproducción desde cero

```bat
cd modulo1
.venv\Scripts\activate
python run.py todo      :: lectura (~2,5 min) + auditoría (~1,5 min) + series (~1 min)
python run.py series    :: solo series; si faltan las salidas de la Etapa 1, las genera
python run.py series --set series.criterios_cobertura.pct_dias_observados_min=90
```

Los tiempos son los medidos por el script. En este equipo, con otras aplicaciones abiertas, la ejecución completa tomó más tiempo real. La lectura necesita el CSV original en `data/raw/`; la etapa de series necesita unos 5 GB de RAM.
