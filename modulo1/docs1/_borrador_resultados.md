## 6. Resultados de validación (11 orígenes, n = 5.256)

**Tabla 6.** Validación con origen rodante. Fuentes: `resultados/mlp/03_metricas_globales.csv` y `resultados/gru/03_metricas_globales.csv`.

| Modelo | Parámetros | MAE | RMSE | MASE |
|---|---|---|---|---|
| Naive estacional | 0 | 378,7 | 642,5 | 1,345 |
| Promedio 4 semanas | 0 | 351,7 | 565,0 | 1,206 |
| Ridge sin tope | 23 por ruta y horizonte | 279,8 | 617,5 | 0,924 |
| **Ridge con tope** | 23 por ruta y horizonte | 271,2 | 484,8 | **0,907** |
| MLP (media ± desv., 5 semillas) | 94.494 | 278,0 ± 5,7 | 460,6 ± 7,4 | 0,947 ± 0,020 (0,919–0,975) |
| MLP, ensamble de 5 semillas | 94.494 × 5 | 271,0 | **451,6** | 0,920 |
| GRU (media ± desv., 5 semillas) | ⟨GRU_PAR⟩ | ⟨GRU_MAE⟩ | ⟨GRU_RMSE⟩ | ⟨GRU_MASE⟩ |
| GRU, ensamble de 5 semillas | ⟨GRU_PAR⟩ × 5 | ⟨GRUE_MAE⟩ | ⟨GRUE_RMSE⟩ | ⟨GRUE_MASE⟩ |

⟨GRU_TEXTO⟩

**Figuras de validación:**

- Error por horizonte: `resultados/mlp/figuras/figM1_mase_por_horizonte.png` (Fig. 6) y `resultados/gru/figuras/figG2_mase_por_horizonte.png` (Fig. 7).
- MASE por ruta: `figM2_mase_por_ruta.png` (Fig. 8).
- Real frente a pronóstico con banda P90: `figM3_real_vs_pronostico.png` (Fig. 9).
- Curvas de aprendizaje y búsqueda: `figM4_curva_aprendizaje_y_busqueda.png` (Fig. 10) y `figG1_curva_aprendizaje_y_busqueda.png` (Fig. 11).
- Distribución entre semillas: `figG3_semillas_mase.png` (Fig. 12).
- Arquitecturas: `figuras/figA1_arquitecturas.png` (Fig. 13).

**Modelos congelados antes de abrir la prueba:**

- Naive estacional y promedio de 4 semanas.
- Ridge desde 2021-07 con tope. La versión sin tope se mantiene solo como referencia.
- MLP cfg5 (128-64, dropout 0,1, Poisson), ensamble de las semillas 0–4.
- GRU gcfg1 (64 unidades, dropout 0,1, Dense 64, Poisson), ensamble de las semillas 0–4.
- P90: MLP cfg5 con pérdida pinball τ = 0,9, semilla 0.

La configuración de la GRU quedó fijada en `configs/prueba.json` con la búsqueda terminada, antes de ejecutar `python run.py prueba`.

## 7. Prueba final: diciembre de 2023 (evaluada una vez)

- **Origen y horizonte:** origen 2023-12-01; horizonte del 2023-12-02 al 2023-12-31. Cada red se reentrenó con datos hasta el origen. La serie se enmascaró después del origen y el script lo verifica (`resultados/prueba/00_validaciones.csv`: 4 de 4 OK).
- **Muestra:** n = 480, es decir, 16 rutas × 30 días, todas observadas.
- **Fuente:** `resultados/prueba/01_metricas_globales.csv`.

**Tabla 7.** Prueba global, con la comparación frente a validación (`10_validacion_vs_prueba.csv`).

| Modelo | MAE | RMSE | MASE | Sesgo | MASE en validación |
|---|---|---|---|---|---|
| Naive estacional | 454,5 | 763,8 | 1,632 | −13,6 % | 1,345 |
| Promedio 4 semanas | 467,4 | 739,2 | 1,692 | −17,3 % | 1,206 |
| **Ridge con tope** | **376,3** | **546,3** | **1,321** | −4,5 % | 0,907 |
| Ridge sin tope | 378,1 | 549,0 | 1,331 | −4,3 % | 0,924 |
| GRU, ensamble de 5 semillas | 430,5 | 701,8 | 1,387 | +11,9 % | ⟨GRUE_MASE⟩ |
| MLP, ensamble de 5 semillas | 565,5 | 876,7 | 1,975 | +24,0 % | 0,920 |

**Por semilla (prueba, `06_metricas_por_semilla.csv`):**

| Red | MASE por semilla | Media ± desv. |
|---|---|---|
| GRU | 1,445; 1,436; 1,374; 1,745; 1,367 | 1,47 ± 0,16 |
| MLP | 1,929; 2,151; 2,128; 1,684; 2,267 | 2,03 ± 0,23 |

Ninguna semilla de las dos redes supera al Ridge con tope (1,321). ⟨SEMILLAS30⟩

**Tabla 8.** MASE por grupo de horizonte en la prueba (`02_metricas_por_horizonte.csv`; Fig. 14, `resultados/prueba/figuras/figT2_error_por_horizonte_prueba.png`).

| Modelo | 1–7 (2–8 dic) | 8–14 (9–15 dic) | 15–30 (16–31 dic) |
|---|---|---|---|
| Naive estacional | 1,141 | 0,857 | 2,186 |
| Ridge con tope | 1,210 | 1,226 | **1,412** |
| GRU, ensamble | **0,795** | **0,828** | 1,890 |
| MLP, ensamble | 0,866 | 1,187 | 2,805 |

**Tabla 9.** MASE por tipo de día (`05_metricas_por_tipo_de_dia.csv`).

| Tipo de día | n | Ridge con tope | GRU | MLP | Naive |
|---|---|---|---|---|---|
| Diciembre normal (antes del 15) | 160 | 1,135 (−16,7 %) | **0,787** (−1,1 %) | 0,886 | 0,982 |
| Festivo o puente (8 dic, puentes) | 80 | 1,707 | **1,541** | 2,078 | 2,200 |
| Temporada de fin de año, otros días | 192 | **1,239** | 1,416 | 2,288 | 1,837 |
| 24–25 y 31 de diciembre | 48 | **1,630** | 3,008 (+73 %) | 4,179 (+102 %) | 2,038 |

**Interpretación (resultados, sin ajustar ningún modelo):**

1. **La prueba es más difícil que la validación para todos los modelos.** Todos tienen MASE > 1 en el agregado, porque diciembre combina puentes, temporada y Navidad con solo dos diciembres de entrenamiento.
2. **El Ridge con tope es el mejor modelo global en la prueba,** igual que en validación. Su ventaja viene de los días 15–30, en la temporada de fin de año.
   - El tope casi no se activó: sin tope, el MASE es 1,331, casi igual.
   - Su sesgo global es pequeño (−4,5 %), pero subestima la primera quincena (−16,7 %).
3. **La GRU es la mejor en los primeros 14 días y en los días normales de diciembre** (MASE 0,79 frente a 1,21 del Ridge), y gana en 7 de 16 rutas, sobre todo en las salidas desde Bogotá (Neiva 0,97 frente a 1,83; Girardot 1,28 frente a 1,77). Pero sobrestima mucho el 24, el 25 y el 31 de diciembre: espera picos como los de 2022 que en 2023 fueron menores en varios regresos a Bogotá (Fig. 15, `figT1_real_vs_pronostico_prueba.png`).
4. **El MLP se degradó fuerte frente a la validación** (MASE de 0,920 a 1,975), con un sesgo de +24 %. En Barranquilla → Cartagena pronostica más del doble de lo real (MASE 5,0), porque la escala relativa a la media de 28 días amplificó el patrón de fin de año. **Este resultado contradice la ventaja en RMSE que el MLP tenía en validación** y se reporta tal cual.
5. **Variabilidad:** las semillas de la prueba varían mucho (desviación del MASE entre 0,16 y 0,23), así que una sola corrida de red no es fiable para planear.

**P90 (MLP, `07_p90_cobertura_y_perdida.csv`)**

| Conjunto | Cobertura | Pérdida cuantílica | P90 / puntual |
|---|---|---|---|
| Validación | 0,891 | 77,4 | 1,30 |
| Prueba, total | **0,965** | 140,3 | 1,47 |
| Prueba 1–7 / 8–14 / 15–30 | 0,938 / 0,973 / 0,973 | 70,7 / 98,7 / 188,9 | — |
| Prueba, 24–25 y 31 dic | 1,000 | 301,2 | 1,79 |

- **El P90 sobrecubre en la prueba** (96,5 % frente al 90 % nominal), porque hereda la sobreestimación del MLP.
- **Su pérdida cuantílica casi se duplica** frente a validación. La banda es conservadora en diciembre.
- **Cartagena → Barranquilla** es la única ruta con baja cobertura (70 %). El MLP subestimó esa ruta (−19,6 %).
- **Limitación:** este P90 tiene una sola semilla y no se recalibró. No es una garantía de cobertura.

## 8. Análisis operativo (`python run.py operacion`; `configs/operacion.json`)

Todos los parámetros operativos son **supuestos o hipotéticos**: cuota de mercado del 20 %, buses de 40 sillas, busetas de 25 y microbuses de 16, ocupación objetivo de 0,85, recorridos de 0,5 a 8,5 h, alistamiento de 0,5 h por tramo y ventana de operación de 18 h. Los **normativos** son la jornada de 47 h semanales en 6 días (Ley 2101 de 2021) y el segundo conductor en recorridos de más de 8 h (Res. 315 de 2013). Las fórmulas están en §9.8. Se dimensiona con el **modelo principal congelado (Ridge con tope)**. La "mejor red" para comparar se elige por MASE de validación: ⟨RED_VAL⟩.

### 8.1 Despachos, flota y conductores (2–31 dic 2023)

**Tabla 10.** Resumen por par (`resultados/operacion/03_resumen_por_par.csv`) y por día (`01_plan_diario_por_par.csv`, Fig. 16 `figO1_flota_conductores_por_dia.png`).

| Par | Despachos/día por sentido (media) | Vueltas por vehículo y día | Vehículos (pico) | Conductores por tramo | Plantilla de conductores |
|---|---|---|---|---|---|
| Bogotá – Villavicencio | 10,4 | 5 | 13 | 1 | 31 |
| Bogotá – Ibagué | 7,7 | 4 | 10 | 1 | 25 |
| Bogotá – Girardot | 15,7 | 5 | 16 | 1 | 37 |
| Bogotá – Neiva | 6,3 | 2 | 19 | 1 | 34 |
| Bogotá – Bucaramanga | 7,0 | 2 | 15 | **2** (> 8 h) | 73 |
| Pereira – Armenia | 40,2 | 12 | 9 | 1 | 23 |
| Duitama – Sogamoso | 27,1 | 18 | 4 | 1 | 11 |
| Cartagena – Barranquilla | 14,7 | 7 | 7 | 1 | 16 |
| **Total del mes** | 7.250 despachos | — | **88** (pico del sistema) | — | **250** |

Bucaramanga necesita el doble de conductores por vehículo porque su recorrido supuesto (8,5 h) supera el umbral de 8 h.

### 8.2 Escenarios y sensibilidad

**Tabla 11.** Escenarios (`04_escenarios.csv`).

| Escenario | Flota pico | Vehículos-día del mes | Plantilla de conductores |
|---|---|---|---|
| Pronóstico Ridge | 88 | 1.613 | 250 |
| Demanda +10 % | 98 | 1.757 | 274 |
| Demanda −10 % | 79 | 1.466 | 224 |
| P90 del MLP | 189 | 3.025 | 506 |
| Real (ex post, solo como referencia) | 105 | 1.709 | 301 |

**Sensibilidad a ±10 % de cada parámetro** (`05_sensibilidad_parametros.csv`, Fig. 17 `figO2_sensibilidad_flota.png`). El rango del cambio en vehículos-día fue:

| Parámetro | Rango |
|---|---|
| **Horas de operación diarias** | **33,5 %** (−10 % → +28 %) |
| Tiempo de recorrido | 31,6 % |
| Alistamiento | 19,2 % |
| Capacidad y ocupación | 18,1 % |
| Demanda | 18,0 % (±9 %) |

- **El parámetro más influyente es la ventana de operación (y, casi igual, el tiempo de ciclo).** Ambos determinan las vueltas por vehículo, $k_p=\lfloor H_{op}/(t_p+t_{al})\rfloor$. Por el redondeo hacia abajo, en las rutas largas (Neiva, Bucaramanga: 2 vueltas) un pequeño aumento del ciclo quita una vuelta entera y dispara la flota. El efecto es asimétrico y escalonado.
- **La demanda escala la flota casi en proporción:** ±10 % de demanda da ±9 % de vehículos-día y entre −9 y +10 vehículos pico.

### 8.3 Valor del pronóstico: puntual frente a cuantil alto

**Tabla 12.** Decisión evaluada contra la demanda real de la prueba (`07_valor_del_pronostico.csv`). "Sin atender" = demanda que superó las sillas programadas. "Sobrantes" = vehículos-día por encima de los que habría requerido la demanda real.

| Opción | Pasajeros sin atender | % de la demanda | Vehículos-día sobrantes | Vehículos-día planeados |
|---|---|---|---|---|
| Ridge puntual (mejor baseline) | 8.870 | 5,6 % | 139 | 1.613 |
| Ridge × 1,30 (colchón medido en validación) | 2.521 | 1,6 % | 415 | 2.049 |
| MLP puntual (ensamble) | 2.387 | 1,5 % | 418 | 2.052 |
| GRU puntual (ensamble) | 3.365 | 2,1 % | 252 | 1.831 |
| MLP P90 | 92 | 0,1 % | 1.318 | 3.025 |

**Cómo cambia la decisión con el costo relativo** k = costo de un vehículo-día sobrante / costo de un pasajero no atendido (`08_decision_segun_costos.csv`, Fig. 18 `figO3_temporada_alta_y_costos.png`):

| k | Opción más barata |
|---|---|
| ≤ 2 (quedarse corto es caro) | P90 |
| 3–5 | Pronóstico puntual con colchón (MLP o Ridge × 1,3) |
| 8–30 | GRU puntual |
| ≥ 50 (sobrar es caro) | Ridge puntual |

Con los costos hipotéticos de la configuración (60.000 COP por pasajero no atendido y 450.000 COP por vehículo-día sobrante, k = 7,5), la opción más barata en la prueba fue la GRU (315 M COP), seguida del MLP puntual y del Ridge × 1,3 (331–338 M COP). El Ridge puntual costó 595 M COP y el P90, 599 M COP.

**¿Justifica la red su complejidad?** No como modelo principal: en MASE pierde con el Ridge en validación y en la prueba.

- **Lo que sí aporta en operación:** en la prueba, la GRU subestimó menos que el Ridge en la primera quincena. Por eso dejó menos pasajeros sin atender con un sobrecosto de vehículos moderado. Esa ventaja depende del costo relativo y de un solo mes de prueba.
- **Lo que también funciona:** aplicar al Ridge un colchón fijo (×1,3, medido en validación) logra casi lo mismo que el MLP con un modelo interpretable.
- **Recomendación:** planear con el Ridge más un colchón, y usar la red como segunda opinión para los días normales.

### 8.4 Temporada alta frente a semana normal

**Tabla 13.** `09_temporada_alta_vs_normal.csv`. La semana normal es la última semana completa sin festivos antes del origen, con demanda **observada**.

| Semana | Flota pico | Plantilla de conductores | Vehículos adicionales | Conductores adicionales |
|---|---|---|---|---|
| Normal (20–26 nov, observada) | 52 | 142 | — | — |
| Alta, pronóstico Ridge (25–31 dic) | 79 | 232 | **+27** | **+90** |
| Alta, P90 del MLP | 189 | 507 | +137 | +365 |
| Alta, real (ex post) | 105 | 293 | +53 | +151 |

- **Planeación:** el pronóstico Ridge pide +27 vehículos (+52 %) y +90 conductores (+63 %) frente a una semana normal.
- **Lo que pasó en realidad:** la demanda real habría requerido +53 vehículos. El Ridge se quedó corto en la semana pico, y el P90 se excede por mucho.
- **Uso de la flota adicional:** en diciembre se usa en promedio el **15,6 %** del tiempo (vehículos-día sobre la flota normal, dividido entre el pico × 30 días).
- **Recomendación (supuesto razonado, sin datos de costos reales):**
  - **No comprar flota propia** para el pico. Se usaría unos 5 de cada 30 días.
  - Cubrir la base con flota propia (unos 52 vehículos).
  - Cubrir el excedente pronosticado (+27) con **arriendo temporal** contratado con 30 días de anticipación, que es la ventaja del horizonte de pronóstico.
  - Pactar **convenios con otras empresas** como reserva para la diferencia entre el pronóstico y el P90 en los días 22–24 y 29–31 de diciembre.
  - Para los conductores adicionales: contratación temporal o redistribución de turnos dentro del límite legal, sin programar al límite.
