# Informe de cierre — Módulo 1: pronóstico de demanda y planeación de la operación

Trabajo 3, Redes Neuronales y Algoritmos Bioinspirados (UNAL, 2026-02). Este documento consolida las etapas 1–8. El detalle de cada etapa está en `docs1/informe_*_etapa*.md` y en los reportes automáticos de `resultados/*/reporte_*.md`. Todas las cifras de este informe salen de archivos del repositorio, y se indica cuál.

**Convención:** *Resultado* = medido en este proyecto. *Supuesto* = decisión de modelado razonada y editable. *Hipotético* = valor ilustrativo, no es dato de ninguna empresa. *Normativo* = tomado de una norma citada. *Limitación* = lo que el resultado no permite afirmar.

## 1. Problema y caso de uso

- **Quién lo usa:** el área de planeación de operaciones de una empresa de transporte intermunicipal (ficticia).
- **Qué decide:** cuántos despachos programar por ruta y día durante los próximos 30 días. De ahí salen cuántos vehículos asignar a cada corredor (propios, arrendados o por convenio) y cuántos conductores programar en turnos.
- **Cuándo:** el último día de cada mes (origen o) se planea el mes siguiente (o + 1 … o + 30). Treinta días bastan para gestionar arriendos, convenios y turnos.
- **Información disponible en o:**
  - pasajeros por ruta y día hasta o (con faltantes);
  - el calendario oficial de festivos, que se conoce con años de anticipación;
  - las variables de calendario derivadas: puentes, Semana Santa, fin de año.
- **Qué no se usa:** clima, eventos ni información posterior a o. Ninguna entrada depende de algo desconocido 30 días antes.
- **Costo del error:** quedarse corto deja pasajeros en la terminal; pasarse deja vehículos y conductores ociosos. Por eso se pronostica la media y además el P90.

## 2. Datos

| Concepto | Valor | Fuente |
|---|---|---|
| Conjunto | Operación de pasajeros y despacho de vehículos en la modalidad de transporte de pasajeros por carretera (Superintendencia de Transporte, datos.gov.co), descargado el 2026-11-26 | `docs1/informe_auditoria_etapa1.md` |
| Registros y variables | 49.202.812 filas, 10 variables, 0 líneas malformadas | `resultados/auditoria/resumen_auditoria.json` |
| Periodo útil | 2021-01-01 a 2023-12-31, sin días incompletos. 2024 y diciembre de 2025 tienen captura muy baja | Etapa 1, §1 |
| Diccionario | Transcrito en `docs1/diccionario_variables.md` | Portal del conjunto |
| DIVIPOLA | Códigos de origen 100 % válidos y de destino 99,95 % (DANE) | `resultados/seleccion/01_codigos_divipola.csv` |
| Rutas analizadas | 8 pares en ambos sentidos = 16 series (tabla 2) | `data/processed/rutas_seleccionadas_propuesta.csv` |

**Inconsistencias entre el diccionario y los datos (documentadas en la Etapa 1):**

1. Según el diccionario, `MUNICIPIO_DESTINO_RUTA` es un código "del departamento". En los datos siempre es un código **municipal** de 5 dígitos.
2. El 19,21 % de las filas son copias exactas de otra fila (13,87 % de los pasajeros). Se conservan, y hay una variante sin duplicados para medir la sensibilidad.
3. Hay rutas largas desde Cali con destinos geográficamente inconsistentes (por ejemplo, 47570 Puebloviejo). Se excluyeron.
4. En TRANSITO, el municipio de origen casi nunca coincide con la terminal. Solo se usan los despachos ORIGEN.

**Tabla 2. Pares de rutas** (distancia en línea recta entre cabeceras DIVIPOLA):

| Par | Ruta | km |
|---|---|---|
| 1 | Bogotá ↔ Villavicencio | 79 |
| 2 | Bogotá ↔ Ibagué | 123 |
| 3 | Bogotá ↔ Girardot | 85 |
| 4 | Bogotá ↔ Neiva | 231 |
| 5 | Bogotá ↔ Bucaramanga | 295 |
| 6 | Pereira ↔ Armenia | 30 |
| 7 | Duitama ↔ Sogamoso | 16 |
| 8 | Cartagena ↔ Barranquilla | 99 |

## 3. Construcción de las series, faltantes y anomalías

- **Variable objetivo:** suma diaria de `PASAJEROS` de los despachos ORIGEN de cada ruta, en todas las terminales, clases y niveles de servicio.
- **Días sin registro:** son **faltantes** (NaN), nunca cero. No se imputan, no entran como objetivo de entrenamiento (se enmascaran en la pérdida) y no se evalúan. Las redes reciben además una máscara de observación.
- **Ceros y anomalías:** los ceros observados se conservan (de 0 a 7 por ruta). Los "casi ceros" de Villavicencio → Bogotá y el choque de oferta del corredor Bogotá–Villavicencio (julio–octubre de 2023) se **marcan**, pero no se eliminan. Sirven para medir la sensibilidad de la evaluación. Los días atípicos de calendario (Viernes Santo, 25 de diciembre y 1 de enero) son demanda real.
- **Exclusiones documentadas:** Cali → Puebloviejo y 4 rutas largas desde Cali (contradicción geográfica). Bogotá → Sibaté y Bogotá → Villapinzón (cambio anómalo de registro). Ver `configs/series.json`.
- **Partición temporal:**

| Uso | Periodo |
|---|---|
| Entrenamiento | 2021-07-01 en adelante (decidido en validación) |
| Validación de origen rodante | 11 orígenes mensuales, del 2022-12-31 al 2023-10-31; cada uno pronostica 30 días |
| Prueba (temporada alta) | Origen 2023-12-01; pronóstico del 2023-12-02 al 2023-12-31 |

## 4. Análisis descriptivo e hipótesis

El detalle está en `docs1/informe_eda_etapa3.md`. Figuras: series de las 16 rutas (Fig. 1, `resultados/eda/figuras/fig01_series_diarias_16_rutas.png`), tendencia (Fig. 2, `fig02`), estacionalidad semanal y mensual (Fig. 3, `fig03`), autocorrelación (Fig. 4, `fig04`) y descomposición de Bogotá → Ibagué (Fig. 5, `figuras/figD1_descomposicion_ruta.png`).

| Hipótesis | Resultado | Evidencia |
|---|---|---|
| H1. El día de la semana determina la demanda | **Confirmada.** Es el patrón más fuerte y estable (correlación entre años de 0,95 a 1,00). Las salidas desde Bogotá tienen pico el viernes; los regresos, el domingo y el lunes. En Bogotá → Ibagué el viernes está un 36 % sobre la media | EDA §4, `figuras/D1_efecto_semanal.csv` |
| H2. Los festivos y puentes elevan la demanda | **Confirmada.** Hay picos el viernes o sábado previo a un lunes festivo en las salidas, y el lunes festivo en los regresos | EDA §4, Fig. 1 |
| H3. Semana Santa | **Confirmada.** Pico el miércoles santo y caída fuerte el Viernes Santo (0,25 a 0,7 de la mediana móvil) | EDA §4 |
| H4. Fin de año | **Confirmada.** Diciembre es el mes más alto en las salidas desde Bogotá (índice 1,45 a 1,80); enero lo es en los regresos | EDA §4, Fig. 5 |
| H5. Temporadas escolares (junio–julio, octubre) | **Parcial.** Hay índices altos en junio–julio y octubre, pero sin un calendario escolar verificado no se puede atribuir la causa | EDA §4 |
| H6. Recuperación pospandemia | **Confirmada.** De 2021 a 2022 la demanda crece entre 21 % y 106 %. Desde 2022 el nivel es estable (−13 % a +11,5 % interanual). Por eso el entrenamiento empieza en 2021-07 | EDA §3, Fig. 5 (tendencia) |

**Variables exógenas:** calendario de festivos de Colombia (`data/external/calendario_colombia.csv`). Lo genera `src/m1/calendario.py` a partir de la Ley 51 de 1983 (fuente primaria: Secretaría del Senado). Lo verifica una lista de control de 2023 y se guarda en el repositorio. Las variables derivadas (puente, día previo, último día del puente, Semana Santa, temporada de fin de año, Navidad y Año Nuevo) se conocen con años de anticipación.


## 5. Modelos

Todos los modelos usan las mismas 16 series, los mismos 11 orígenes de validación, el mismo horizonte de 30 días y la **misma muestra común** de evaluación: 5.256 pares (ruta, fecha) con valor real observado y pronóstico de todos los modelos. Ningún hiperparámetro se eligió con la prueba.

### 5.1 Baselines (Etapa 4, `src/m1/baselines.py`)

- **A. Naive estacional:** $\hat y_{t}=y_{t-7k}$ con $k=\lceil h/7\rceil$, el último mismo día de la semana conocido en el origen. Si falta, se usa la semana anterior.
- **B. Promedio de 4 semanas:** media de $y_{t-7(k+m)}$, m = 0..3.
- **C. Ridge directo:** una regresión por ruta, horizonte y origen sobre log1p(y). Las variables son A y B en log, los niveles de 28 y 7 días medidos en el origen, 6 indicadoras de día de la semana y 11 de calendario (23 coeficientes). La penalización es α = 1, sin búsqueda. Solo se compararon 2 inicios de entrenamiento y se eligió 2021-07 en validación.
- **Tope del Ridge:** $\hat y \le \max$ observado en el entrenamiento de la ruta, conocido en el origen. Se decidió en validación porque en escala log los efectos de calendario se multiplican, y con solo 1 o 2 Semanas Santas el modelo sin tope produjo errores enormes. En validación, el RMSE baja de 617,5 a 484,8 (`resultados/baselines/07_regresion_sin_tope.csv`).
  - **Ventaja:** evita explosiones.
  - **Limitación:** impide pronosticar un récord, como un diciembre por encima de todo lo visto. Por eso se reportan las dos versiones también en la prueba.

### 5.2 MLP global (Etapa 5, `src/m1/mlp.py`)

- **Forma:** una red para las 16 rutas con embedding de ruta y salida directa de 30 días. Las entradas y las ecuaciones están en §9.2.
- **Pérdida:** Poisson enmascarada.
- **Entrenamiento:** Adam (lr = 10⁻³), lotes de 256, L2 = 10⁻⁴ y parada temprana con paciencia de 15 sobre una validación interna temporal. La red se reentrena en cada origen.
- **Configuración final:** cfg5 (128-64, dropout 0,1, Poisson), con **94.494 parámetros**.

### 5.3 GRU global (Etapa 6, `src/m1/gru.py`, nueva)

- **Qué se reutiliza:** la preparación del MLP sin cambios (ventanas, nivel, máscara, filtros, validación interna, orígenes y muestra común).
- **Qué cambia:**
  - la historia entra como secuencia de 56 pasos con 20 variables por paso, lo que incluye el calendario de cada día pasado;
  - la memoria de esa secuencia la resume una capa GRU, cuyo último estado se combina con el calendario futuro;
  - la paciencia es de 10 y el máximo de épocas, 100, para que quepa en CPU (el MLP usa 15 y 200). Es una diferencia declarada.
- **Pérdida:** Poisson, heredada de la búsqueda del MLP (donde Poisson ganó a mse_log en la misma muestra).

### 5.4 Búsqueda de hiperparámetros y presupuesto

| Familia | Configuraciones | Entrenamientos | Cómputo (CPU) | Método |
|---|---|---|---|---|
| Naive, promedio | 0 | 0 | < 1 s | — |
| Ridge | 2 (inicio 2021-01 o 2021-07) | 2 × 16 rutas × 30 h × 11 orígenes (cerrado) | ~15 s | Comparación en validación |
| MLP | 8 = {[64], [128, 64]} × dropout {0,1; 0,3} × pérdida {mse_log, Poisson} | 48 de búsqueda + 55 finales + 11 P90 = 114 | 3.709 s | Rejilla completa, 6 orígenes de búsqueda, 1 semilla, criterio MASE |
| GRU | 2 = unidades {32, 64}, dropout 0,1, Dense 64 (MASE de búsqueda 1,107 y 0,992) | 12 de búsqueda + 49 finales = 61 (+5 en la prueba) | 4.459 s (CPU compartida) | Rejilla mínima, mismos 6 orígenes y criterio |

- **Por qué una rejilla pequeña:** cada entrenamiento cuesta entre 30 s y 2,5 min en CPU. Con 11 orígenes de reentrenamiento, una búsqueda aleatoria o bayesiana amplia no cabía en el tiempo disponible.
- **Por qué los 6 primeros orígenes:** la selección se hace solo con ellos. Los 5 orígenes restantes funcionan como control de sobreajuste a la búsqueda.
- **Por qué un modelo global:** con unas 850 ventanas por ruta, una red por ruta tendría pocos datos. El modelo global comparte los patrones semanales y de puentes entre rutas (patrón en espejo, EDA §4) y distingue cada ruta con el embedding.


## 6. Resultados de validación (11 orígenes, n = 5.256)

**Tabla 6.** Validación con origen rodante. Fuentes: `resultados/mlp/03_metricas_globales.csv` y `resultados/gru/03_metricas_globales.csv`.

| Modelo | Parámetros | MAE | RMSE | MASE |
|---|---|---|---|---|
| Naive estacional | 0 | 378,7 | 642,5 | 1,345 |
| Promedio 4 semanas | 0 | 351,7 | 565,0 | 1,206 |
| Ridge sin tope | 23 por ruta y horizonte | 279,8 | 617,5 | 0,924 |
| **Ridge con tope** | 23 por ruta y horizonte | 271,2 | 484,8 | **0,907** |
| MLP (media ± desv., 5 semillas) | 94.494 | 278,0 ± 5,7 | 460,6 ± 7,4 | 0,947 ± 0,020 (0,919–0,975) |
| MLP, ensamble de 5 semillas | 94.494 × 5 | 271,0 | 451,6 | 0,920 |
| GRU (media ± desv., 5 semillas) | 57.566 | 287,6 ± 5,5 | 460,9 ± 5,7 | 1,000 ± 0,024 (0,979–1,034) |
| GRU, ensamble de 5 semillas | 57.566 × 5 | 278,5 | **447,6** | 0,966 |

- **Resultado de la GRU en validación:** el ensamble GRU tiene el **menor RMSE** de todos los modelos (447,6), pero su MASE (0,966) es peor que el del MLP (0,920) y que el del Ridge con tope (0,907). Ninguna semilla de la GRU supera al Ridge en MASE.
- **Por ruta:** gana al Ridge en 5 de 16 rutas (Bogotá → Villavicencio, Villavicencio → Bogotá, Bogotá → Girardot, Cartagena → Barranquilla e Ibagué → Bogotá) y al MLP en 6 (`resultados/gru/05_metricas_por_ruta.csv`).
- **Lectura:** la arquitectura secuencial funciona y es competitiva en errores grandes, pero no mejora la métrica principal.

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
| GRU, ensamble de 5 semillas | 430,5 | 701,8 | 1,387 | +11,9 % | 0,966 |
| MLP, ensamble de 5 semillas | 565,5 | 876,7 | 1,975 | +24,0 % | 0,920 |

**Por semilla (prueba, `06_metricas_por_semilla.csv`):**

| Red | MASE por semilla | Media ± desv. |
|---|---|---|
| GRU | 1,445; 1,436; 1,374; 1,745; 1,367 | 1,47 ± 0,16 |
| MLP | 1,929; 2,151; 2,128; 1,684; 2,267 | 2,03 ± 0,23 |

Ninguna semilla de las dos redes supera al Ridge con tope (1,321). Con las semillas adicionales (solo para medir dispersión, `14_resumen_30_semillas.csv`, Fig. 19 `figT4_30_semillas_prueba.png`): GRU: n = 30, MASE 1.496 ± 0.191 (mejor 1.222, peor 1.869); MLP: n = 30, MASE 1.900 ± 0.290 (mejor 1.434, peor 2.705).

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

Todos los parámetros operativos son **supuestos o hipotéticos**: cuota de mercado del 20 %, buses de 40 sillas, busetas de 25 y microbuses de 16, ocupación objetivo de 0,85, recorridos de 0,5 a 8,5 h, alistamiento de 0,5 h por tramo y ventana de operación de 18 h. Los **normativos** son la jornada de 47 h semanales en 6 días (Ley 2101 de 2021) y el segundo conductor en recorridos de más de 8 h (Res. 315 de 2013). Las fórmulas están en §9.8. Se dimensiona con el **modelo principal congelado (Ridge con tope)**. La "mejor red" para comparar se elige por MASE de validación: el MLP, con ensamble MASE 0,920 frente a 0,966 de la GRU (`operacion.pronostico_red = auto`).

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


## 8.5 Discusión: ¿qué aportó la red neuronal?

| Criterio | Ridge con tope | MLP (ensamble) | GRU (ensamble) |
|---|---|---|---|
| MASE en validación | **0,907** | 0,920 | 0,966 |
| RMSE en validación | 484,8 | 451,6 | **447,6** |
| MASE en la prueba | **1,321** | 1,975 | 1,387 |
| Desviación del MASE entre semillas (validación / prueba) | 0 / 0 | 0,020 / 0,23 | 0,024 / 0,16 |
| Parámetros entrenables | 23 por ruta y horizonte | 94.494 | 57.566 |
| Cómputo (11 orígenes, 5 semillas) | ~15 s | ~62 min | ~74 min |
| Interpretabilidad | Coeficientes de calendario legibles | Baja | Baja |

**Aprendizajes:**

1. **Un modelo lineal con buen calendario es difícil de superar** con unos 2,5 años de historia diaria. Las redes no aprenden mejor los efectos de diciembre porque solo han visto dos diciembres.
2. **Una ventaja en validación no se trasladó a la prueba.** El MLP tenía el mejor RMSE de validación y en la prueba fue el peor modelo aprendido. La validación de enero a noviembre no representa diciembre.
3. **La GRU generaliza algo mejor que el MLP en la prueba** (1,387 frente a 1,975). La secuencia con el calendario de cada día pasado parece estabilizar el nivel. Aun así, sobrestima la Navidad.
4. **El sesgo importa más que el MASE para operar:** subestimar deja pasajeros, y sobrestimar cuesta vehículos. Un colchón fijo sobre el Ridge, medido en validación, cumple casi el mismo papel que la red.
5. **La variabilidad entre semillas en la prueba es grande.** Hay que promediar varias semillas y reportar su dispersión.
6. **Reproducibilidad en CPU:** aun con `enable_op_determinism`, la búsqueda de la GRU dio MASE de 0,9993 en la primera corrida (interrumpida) y de 0,9918 en la segunda. La elección fue la misma. Las cifras de las redes pueden variar en el tercer decimal entre corridas.


## 9. Fundamentación matemática (coincide con el código de `src/m1/`)

### 9.1 Serie y horizonte

Para la ruta r, $y_{r,t} \in \{0,1,2,\dots\}$ es el número de pasajeros que abordan en la terminal de origen el día t (suma de `PASAJEROS` con `TIPO_DESPACHO = ORIGEN`). Si no hay registro ese día, el valor es faltante (NaN), no cero. En el origen o se pronostica $\hat y_{r,o+h}$ para $h = 1,\dots,30$ con estrategia **directa**: una salida por horizonte y ninguna predicción realimentada. Una entrada es válida solo si se conoce en o (rezagos $\le o$ y calendario) o con años de anticipación (festivos).

### 9.2 Neurona, activaciones y MLP

Una neurona calcula $a = g(\mathbf w^\top \mathbf x + b)$. Activaciones usadas:

- ReLU, $g(z)=\max(0,z)$, en las capas ocultas densas.
- Sigmoide, $\sigma(z) = 1/(1+e^{-z})$, y tangente hiperbólica, $\tanh$, dentro de la GRU.
- Lineal (identidad) en la salida. La salida es el logaritmo de una tasa, así que $\exp(\cdot)$ garantiza $\hat y \ge 0$.

MLP cfg5: $\mathbf h_1=\mathrm{ReLU}(W_1\mathbf x+\mathbf b_1)$ (128), $\mathbf h_2=\mathrm{ReLU}(W_2 D(\mathbf h_1)+\mathbf b_2)$ (64), $\boldsymbol\eta = W_3 D(\mathbf h_2)+\mathbf b_3$ (30), donde D es dropout. El vector $\mathbf x$ (657) concatena:

- la historia $\log(1+y_{t-55..t}) - L$, con $L=\log(1+\bar y^{(28)})$ y $\bar y^{(28)}$ la media de los últimos 28 días observados;
- la máscara de observación (56);
- el calendario de los 30 días objetivo (30 × 18);
- el nivel L/10;
- el embedding de la ruta (4).

Pronóstico: $\hat y_{t+h} = \exp(\eta_h)\,\bar y^{(28)}$.

### 9.3 GRU (arquitectura secuencial)

En cada paso $s = 1..56$, $\mathbf x_s$ = [log1p(y_s) − L, máscara_s, 7 indicadoras de día de la semana, 11 variables de calendario del día s]. Las ecuaciones siguen la implementación de Keras, con `reset_after=True`, que es el valor por defecto:

$$\mathbf z_s=\sigma(W_z\mathbf x_s+U_z\mathbf h_{s-1}+\mathbf b_z),\qquad \mathbf r_s=\sigma(W_r\mathbf x_s+U_r\mathbf h_{s-1}+\mathbf b_r)$$
$$\tilde{\mathbf h}_s=\tanh\!\big(W_h\mathbf x_s+\mathbf r_s\odot(U_h\mathbf h_{s-1}+\mathbf b^{(r)}_h)+\mathbf b_h\big),\qquad \mathbf h_s=\mathbf z_s\odot\mathbf h_{s-1}+(1-\mathbf z_s)\odot\tilde{\mathbf h}_s$$

- **Compuerta de actualización z:** decide cuánto del estado anterior se conserva, y así deja pasar memoria de varias semanas.
- **Compuerta de reinicio r:** decide cuánto del pasado entra al candidato $\tilde{\mathbf h}$.
- **Parámetros:** $3(d_x u + u^2 + 2u)$. Con $d_x=20$ y $u=32$ son 5.184.

Luego $\mathbf h_{56}$ se concatena con el calendario futuro (540), el nivel y el embedding, y pasa por una Dense de 64 con ReLU, dropout y una Dense lineal de 30. La salida se invierte igual que en el MLP.

### 9.4 Pérdida para conteos (Poisson) y su derivación

Si $y\mid\mathbf x \sim \mathrm{Poisson}(\mu)$ con $\mu = \bar y^{(28)} e^{\eta}$, la log-verosimilitud es $\ell=y\log\mu-\mu-\log y!$. Minimizar $-\ell$ respecto a η, sin la constante y dividiendo por $\bar y^{(28)}$, da la pérdida implementada en escala relativa $z = y/\bar y^{(28)}$:

$$\mathcal L_{\text{Pois}}=\frac{\sum_{i,h} m_{i,h}\,\big(e^{\eta_{i,h}}-z_{i,h}\,\eta_{i,h}\big)}{\sum_{i,h} m_{i,h}}$$

donde $m_{i,h}=1$ si el objetivo fue observado; un día faltante no aporta gradiente. Como $\partial\mathcal L/\partial\eta = e^{\eta}-z$, el óptimo cumple $e^{\eta}=\mathbb E[z\mid\mathbf x]$: la red estima la **media** condicional.

**Limitación:** la Poisson supone varianza = media, pero el EDA midió sobredispersión fuerte (varianza cientos de veces la media). La pérdida sigue siendo una estimación consistente de la media (cuasi-verosimilitud). Lo que no sirve son los intervalos derivados de la Poisson, y por eso el P90 se estima aparte, con pérdida cuantílica.

### 9.5 Pérdida cuantílica (P90) desde un modelo probabilístico

Si el error sigue una distribución de Laplace asimétrica con parámetro τ, la negativa de su log-verosimilitud es, salvo constantes, la pérdida *pinball*:

$$\rho_\tau(u)=\max(\tau u,(\tau-1)u),\qquad u=y-q$$

Su riesgo esperado $\mathbb E[\rho_\tau(Y-q)]$ tiene derivada $F(q)-\tau$, así que se minimiza en $q = F^{-1}(\tau)$, el cuantil τ. En el código, $q = e^{\eta}\bar y^{(28)}$, se usa τ = 0,9 y la misma máscara de faltantes.

### 9.6 Backpropagation, Adam y regularización

**Backpropagation.** Para la capa l, con $\mathbf a^{(l)} = g(\mathbf z^{(l)})$ y $\mathbf z^{(l)} = W^{(l)}\mathbf a^{(l-1)}+\mathbf b^{(l)}$:

$$\boldsymbol\delta^{(L)}=\partial\mathcal L/\partial\mathbf z^{(L)},\quad \boldsymbol\delta^{(l)}=(W^{(l+1)})^\top\boldsymbol\delta^{(l+1)}\odot g'(\mathbf z^{(l)}),\quad \partial\mathcal L/\partial W^{(l)}=\boldsymbol\delta^{(l)}(\mathbf a^{(l-1)})^\top$$

En la GRU el gradiente se propaga por los 56 pasos (*backpropagation through time*), y el término $\mathbf z_s\odot\mathbf h_{s-1}$ ofrece un camino aditivo que atenúa el desvanecimiento del gradiente.

**Adam** (tasa α = 10⁻³, β₁ = 0,9, β₂ = 0,999 y ε = 10⁻⁷, valores por defecto de Keras):

$$m_t=\beta_1 m_{t-1}+(1-\beta_1)g_t,\quad v_t=\beta_2 v_{t-1}+(1-\beta_2)g_t^2,\quad \hat m_t=\frac{m_t}{1-\beta_1^t},\ \hat v_t=\frac{v_t}{1-\beta_2^t},\quad \theta_t=\theta_{t-1}-\alpha\frac{\hat m_t}{\sqrt{\hat v_t}+\epsilon}$$

**Regularización.**

- **L2:** $\mathcal L + \lambda\sum\|W\|^2$ con λ = 10⁻⁴, en todos los kernels; en la GRU también en los pesos recurrentes U.
- **Dropout (invertido):** durante el entrenamiento $D(\mathbf h)=\mathbf h\odot\mathbf m/(1-p)$ con $m_j\sim\mathrm{Bernoulli}(1-p)$, y en la predicción es la identidad.
- **Parada temprana:** las ventanas de los últimos 28 orígenes antes de o − 30 forman una validación interna que no ajusta pesos. Con paciencia de 15 épocas en el MLP y 10 en la GRU, se restauran los pesos de la mejor época.

### 9.7 Métricas

Sobre el conjunto común de pares (ruta, fecha) evaluables E, es decir, con valor real observado y pronóstico de todos los modelos:

$$\mathrm{MAE}=\frac1{|E|}\sum|y-\hat y|,\qquad \mathrm{RMSE}=\sqrt{\frac1{|E|}\sum(y-\hat y)^2},\qquad \mathrm{MASE}=\frac1{|E|}\sum\frac{|y_{r,t}-\hat y_{r,t}|}{s_{r,o}},\quad s_{r,o}=\mathrm{media}_{j\le o}|y_{r,j}-y_{r,j-7}|$$

La escala $s_{r,o}$ es el error del naive estacional de 7 días dentro de la muestra disponible en el origen. MASE < 1 significa mejor que ese naive a un paso dentro de la muestra.

$$\text{Cobertura}=\frac1{|E|}\sum\mathbb 1[y\le\hat q_{0,9}],\qquad \text{Pérdida cuantílica}=\frac1{|E|}\sum\rho_{0,9}(y-\hat q_{0,9})$$

### 9.8 Dimensionamiento de flota y conductores

Para el par p con sentidos a y b, el día d:

$$n_{s,d}=\Big\lceil\frac{c\,y_{s,d}}{C_p\,\varphi}\Big\rceil,\qquad T_{p,d}=2\max(n_{a,d},n_{b,d}),\qquad k_p=\max\!\Big(1,\Big\lfloor\frac{H_{op}}{t_p+t_{al}}\Big\rfloor\Big),\qquad V_{p,d}=\Big\lceil\frac{T_{p,d}}{k_p}\Big\rceil$$

- **c, cuota de mercado:** la empresa ficticia atiende una fracción de la demanda total del corredor (supuesto).
- **$C_p$, sillas:** capacidad de la clase de vehículo del par.
- **φ, ocupación objetivo:** fracción de las sillas que se planea llenar; deja holgura para la variación dentro del día.
- **$T_{p,d}$, tramos:** se toma el máximo de los dos sentidos porque el vehículo que sale debe regresar en el día. El sentido con menos demanda viaja con sillas libres. Así se incorpora el sentido de regreso, que es otra serie.
- **$k_p$, tramos por vehículo y día:** caben en la ventana de operación $H_{op}$ según el tiempo de recorrido $t_p$ y el de alistamiento $t_{al}$.

Conductores:

$$W_{p,d}=T_{p,d}(t_p+t_{al})\,c_p,\quad c_p=\begin{cases}2&t_p>8\text{ h}\\1&\text{si no}\end{cases},\qquad K_{p,d}=\Big\lceil\frac{W_{p,d}}{j}\Big\rceil,\ j=\frac{47}{6}\text{ h}$$
$$P_p=\Big\lceil\frac{\max\big(\tfrac16\sum_{d\in\text{semana}}K_{p,d},\ \max_d K_{p,d}\big)}{1-a}\Big\rceil$$

- **$c_p$:** el segundo conductor se exige cuando el recorrido supera ocho horas (Res. 315 de 2013, art. 6).
- **j, jornada diaria equivalente:** 47 h semanales (Ley 2101 de 2021, art. 3, vigente en diciembre de 2023) repartidas en 6 días, con el día de descanso que exige el art. 161 del CST.
- **$P_p$, plantilla:** cubre la carga semanal con un día de descanso por conductor, cubre el día pico y suma el ausentismo a.


## 10. Uso de IA y cacería de la alucinación (Módulo 1)

El código y los informes del módulo se escribieron con asistencia de Kiro, un agente de IA en VS Code. El enunciado pide el **prompt literal** de cada hallazgo, y solo el equipo tiene el historial completo de prompts. Por eso esta sección registra únicamente hallazgos con evidencia en el repositorio y deja un espacio para que el equipo complete los prompts. No se inventa ningún hallazgo.

| # | Categoría | Qué generó la IA | Cómo se detectó | Evidencia | Corrección | Lección |
|---|---|---|---|---|---|---|
| 1 | Código | En `prueba.py`, la IA escribió `cal.loc[f_obj].reset_index()` y asumió que la columna se llamaría `fecha`. El índice venía de `pd.date_range` sin nombre, así que la columna quedó como `index` | Ensayo en seco con un origen de validación (`tools/ensayo_seco_prueba.py`) antes de tocar la prueba | `AttributeError: 'DataFrame' object has no attribute 'fecha'` | `rename_axis("fecha")` antes de `reset_index()` | Ejecutar un ensayo en seco con datos ya vistos antes de una evaluación que solo se puede correr una vez |
| 2 | Código | Al unir las 30 semillas con la muestra común, la IA unió una tabla que ya tenía la columna `evaluable` con otra que también la tenía. Pandas creó `evaluable_x` y `evaluable_y`, y el filtro fallaba | Mismo ensayo en seco | `AttributeError ... Did you mean: 'evaluable_x'?` | Eliminar la columna antes del `merge` | Revisar las columnas que se repiten en cada `merge` |
| 3 | Datos del mundo real (verificación, no es un error) | Para la jornada de los conductores, una búsqueda devolvió una fuente secundaria actual (gerencie.com, 2026) que da 42 h semanales | Diciembre de 2023 cae en la implementación gradual | Ley 2101 de 2021, art. 3 (compilación jurídica de la Procuraduría): 47 h desde el 15-jul-2023 | Se usa 47 h | Fijar la vigencia de la norma al periodo analizado; un valor "actual" puede no aplicar a datos históricos |
| 4 | Datos del mundo real (pendiente) | Es común leer que la Resolución 315 de 2013 fija horas máximas de conducción. Según fuentes secundarias, su art. 6 solo exige un segundo conductor en recorridos de más de 8 h | Búsqueda: varias fuentes secundarias coinciden | Ámbito Jurídico; logitools.co | Se usa solo la regla de 8 h para el segundo conductor | **Pendiente:** verificar el texto primario del Ministerio de Transporte |

*Para completar por el equipo:* el prompt literal de cada hallazgo y los hallazgos de las etapas 1–5. La auditoría (Etapa 1) ya documenta una discrepancia entre el diccionario y los datos (destino "departamental" que en realidad es municipal), aunque no fue un error de la IA. El enunciado exige al menos 5 hallazgos entre los tres módulos.


## 11. Limitaciones

1. **Solo abordajes en la terminal de origen.** Quien sube en la vía no aparece en los datos, así que la flota calculada es un piso para corredores con paradas intermedias.
2. **La demanda observada está limitada por la oferta.** Si no hay sillas, el pasajero no aparece. Los picos de diciembre y de los puentes pueden estar recortados. El choque de Bogotá–Villavicencio de 2023 muestra que una caída de oferta parece una caída de demanda. El pronóstico aprende la demanda *atendida*, no la potencial.
3. **Sentido de regreso.** Cada sentido es una serie aparte. En la flota se combinan con $T = 2\max(n_a, n_b)$, que supone que el vehículo vuelve en el día. Si los vehículos pueden pernoctar en el destino (`balance_flota = suma`), la flota baja. El supuesto `max` es conservador para los corredores radiales desde Bogotá, que tienen demanda en espejo (salida el viernes, regreso el domingo o el lunes).
4. **Duplicados:** el 19 % de las filas son duplicados exactos. En Duitama ↔ Sogamoso, todo el crecimiento desde 2022 sale de esas filas. Las conclusiones de flota de esa ruta dependen de la hipótesis H1 de la Etapa 1.
5. **Historial corto para lo anual:** hay solo dos diciembres de entrenamiento (2021 y 2022), y el de 2021 está en recuperación.
6. **Una sola prueba:** 30 días y un solo origen. Las diferencias pequeñas entre modelos en la prueba no son estadísticamente concluyentes.
7. **Parámetros operativos:** la clase de vehículo, los tiempos de recorrido, la cuota de mercado, el ausentismo y los costos son supuestos o hipotéticos (ver `configs/operacion.json`). No son datos de una empresa real.
8. **Normativa:** la Resolución 315 de 2013 se verificó en una fuente secundaria (Ámbito Jurídico), no en el texto primario. No se modelaron las horas extra ni los recargos.

## 12. Ética

- **Datos:**
  - son agregados públicos de la Superintendencia de Transporte, sin datos personales;
  - no hay placas, conductores ni pasajeros identificables.
- **Uso de los pronósticos:**
  - si se usan para recortar la oferta en rutas de baja demanda, pueden reducir la conectividad de municipios pequeños;
  - como la demanda observada está censurada por la oferta, menos oferta produce menos demanda registrada y luego menos oferta (un círculo vicioso);
  - antes de recortar un servicio conviene revisar la demanda no atendida.
- **Conductores:**
  - el dimensionamiento respeta la jornada legal y el segundo conductor en recorridos de más de 8 horas;
  - un uso indebido sería programar en el límite legal sin holgura, lo que eleva la fatiga y el riesgo vial;
  - la plantilla incluye ausentismo y día de descanso.
- **Sesgo de los datos:** las rutas cubiertas dependen de qué terminales reportan; Bucaramanga, por ejemplo, tiene interrupciones de captura. Los municipios sin terminal habilitada no aparecen.

## 13. Referencias (APA 7)

Todas se verificaron en línea durante este cierre (búsqueda o consulta de la fuente). En las normas se indica la fuente consultada.

- Cho, K., van Merriënboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., & Bengio, Y. (2014). Learning phrase representations using RNN encoder–decoder for statistical machine translation. En *Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing (EMNLP)* (pp. 1724–1734). Association for Computational Linguistics. https://doi.org/10.3115/v1/D14-1179
- Congreso de Colombia. (1983). *Ley 51 de 1983, por la cual se traslada el descanso remunerado de algunos días festivos*. Texto del art. 177 del Código Sustantivo del Trabajo en la Secretaría General del Senado. http://www.secretariasenado.gov.co/senado/basedoc/codigo_sustantivo_trabajo_pr006.html
- Congreso de Colombia. (2021). *Ley 2101 de 2021, por medio de la cual se reduce la jornada laboral semanal de manera gradual* (Diario Oficial n.º 51.736). Consultada en la compilación jurídica de la Procuraduría General de la Nación: https://apps.procuraduria.gov.co/normograma/compilacion/docs/ley_2101_2021.htm
- Departamento Administrativo Nacional de Estadística [DANE]. (s. f.). *Codificación de la División Político Administrativa de Colombia – DIVIPOLA*. https://www.dane.gov.co/index.php/sistema-estadistico-nacional-sen/normas-y-estandares/nomenclaturas-y-clasificaciones/nomenclaturas/codificacion-de-la-division-politico-administrativa-de-colombia-divipola
- Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3.ª ed.). OTexts. https://otexts.com/fpp3/
- Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting, 22*(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001
- Kingma, D. P., & Ba, J. (2015). Adam: A method for stochastic optimization. En *3rd International Conference on Learning Representations (ICLR)*. https://arxiv.org/abs/1412.6980
- Koenker, R., & Bassett, G. (1978). Regression quantiles. *Econometrica, 46*(1), 33–50. https://doi.org/10.2307/1913643
- Ministerio de Transporte. (2013). *Resolución 0315 de 2013, por la cual se adoptan unas medidas para garantizar la seguridad en el transporte público terrestre automotor*. Art. 6, verificado a través de Ámbito Jurídico (fuente secundaria): https://www.ambitojuridico.com/noticias/general/administracion-publica/para-rutas-de-mas-de-ocho-horas-terminales-deben-verificar
- Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature, 323*, 533–536. https://doi.org/10.1038/323533a0
- Srivastava, N., Hinton, G., Krizhevsky, A., Sutskever, I., & Salakhutdinov, R. (2014). Dropout: A simple way to prevent neural networks from overfitting. *Journal of Machine Learning Research, 15*(56), 1929–1958. https://jmlr.org/papers/v15/srivastava14a.html
- Superintendencia de Transporte. (2026). *Operación de pasajeros y despacho de vehículos en la modalidad de transporte de pasajeros por carretera* [Conjunto de datos]. Datos Abiertos Colombia. https://www.datos.gov.co (descargado el 2026-11-26; el enlace exacto del conjunto es el que da el enunciado)
- Yu, K., & Moyeed, R. A. (2001). Bayesian quantile regression. *Statistics & Probability Letters, 54*(4), 437–447. https://doi.org/10.1016/S0167-7152(01)00124-9


## 14. Cumplimiento del enunciado (Módulo 1)

| Requisito del enunciado | Estado | Evidencia/archivo | Acción pendiente |
|---|---|---|---|
| Registros, variables, periodo y rutas | Cumplido | `docs1/informe_auditoria_etapa1.md`, §2 de este informe | — |
| Diccionario de variables citado | Cumplido | `docs1/diccionario_variables.md` | — |
| DIVIPOLA citada de la fuente oficial | Cumplido | `resultados/seleccion/01_codigos_divipola.csv`, referencia DANE | — |
| Inconsistencias entre diccionario y datos | Cumplido | Etapa 1 §1 (destino "departamental", duplicados, rutas desde Cali) | — |
| Caso de uso (quién, decisión, anticipación, información) | Cumplido | §1 | — |
| Series diarias: agregación, días sin registro, anomalías | Cumplido | `docs1/informe_series_etapa2.md`, §3 | — |
| EDA con hipótesis y cuáles se confirman | Cumplido | `docs1/informe_eda_etapa3.md`, §4 | H5 (temporadas escolares) queda parcial, sin calendario escolar |
| Tendencia y estacionalidad de cada ruta | Cumplido | EDA figs. 1–4; Fig. 5 (descomposición de una ruta) | — |
| Variables exógenas guardadas y con fuente primaria | Cumplido | `data/external/calendario_colombia.csv`, `src/m1/calendario.py` (Ley 51 de 1983) | — |
| Baseline naive estacional + modelo lineal | Cumplido | `resultados/baselines/` | — |
| MLP con ventanas de rezagos, optimizado | Cumplido | `resultados/mlp/` | — |
| Arquitectura secuencial (LSTM, GRU o Conv1D) | Cumplido | `src/m1/gru.py`, `resultados/gru/` | La búsqueda fue mínima (2 configuraciones; no se varió la ventana ni el dropout) y no hay P90 con la GRU |
| Búsqueda justificada (ventana, capas, unidades, regularización, optimizador, lr) | Parcial | MLP: 8 configuraciones; GRU: 2 | La longitud de ventana (56), el optimizador (Adam) y la lr (10⁻³) quedaron fijos, sin búsqueda; se justifican pero no se optimizaron |
| Modelo global o por ruta, justificado | Cumplido | §5.4 | — |
| Pérdida justificada por conteo + cuantil alto | Cumplido | §9.4–9.5; P90 del MLP | El P90 solo se estimó para el MLP (no para la GRU ni el Ridge) |
| Origen rodante a 30 días; MAE, RMSE y MASE por ruta y agregados | Cumplido | `resultados/*/03_*`, `05_*` | — |
| Error por horizonte (1–7, 8–14, 15–30) | Cumplido | `04_metricas_por_horizonte.csv` (validación), `resultados/prueba/02_*` | — |
| Cobertura y pérdida cuantílica | Cumplido | `resultados/mlp/08_*`, `resultados/prueba/07_*` | — |
| Gráficas de pronóstico frente a real por ruta con temporada alta en la prueba | Cumplido | `resultados/prueba/figuras/figT1_*` | — |
| Prueba final evaluada una sola vez | Cumplido | `resultados/prueba/PRUEBA_EJECUTADA.json` | — |
| ≥ 30 semillas por red final (media, desv., mejor, peor) | Parcial | **Prueba: 30 semillas por red, completas** (`resultados/prueba/14_resumen_30_semillas.csv`: GRU 1,496 ± 0,191; MLP 1,900 ± 0,290). Validación: 5 semillas por red | Las 30 semillas en **validación** (~6 h de CPU) no se hicieron por tiempo: desviación declarada. La selección de la configuración y el ensamble se decidieron con las 5 semillas de validación |
| Presupuesto de búsqueda y tiempo de cómputo | Cumplido | §5.4 | — |
| Parámetros entrenables de cada modelo | Cumplido | §5, §7 | — |
| Configuración operativa en archivo, con normas citadas | Cumplido | `configs/operacion.json` | Verificar el texto primario de la Res. 315 de 2013 |
| Flota: despachos y vehículos por ruta y día, fórmula, ±10 %, parámetro más influyente | Cumplido | `resultados/operacion/01_*`, `04_*`, `05_*`, §8 | Los parámetros son supuestos |
| Conductores: jornada, descansos, ausentismo, normativa | Cumplido | §8, §9.8 | El ausentismo es hipotético |
| Valor del pronóstico (puntual frente a P90, costos relativos, mejor red y mejor baseline) | Cumplido | `resultados/operacion/07_*`, `08_*` | — |
| Temporada alta: vehículos y conductores adicionales; flota propia, arrendada o convenio | Cumplido | `resultados/operacion/09_*`, §8 | — |
| Limitaciones (abordaje en origen, sentido de regreso, demanda censurada) | Cumplido | §11 | — |
| Matemáticas (secuencial, Poisson, cuantílica, MASE, cobertura, flota, neurona, activaciones, backprop, Adam, regularización) | Cumplido | §9 | — |
| Figura: series de demanda | Cumplido | `resultados/eda/figuras/fig01_*` | — |
| Figura: descomposición semanal y anual de ≥ 1 ruta | Cumplido | `figuras/figD1_descomposicion_ruta.png` | — |
| Figura: pronóstico frente a real con banda del cuantil alto | Cumplido | `figT1_*` (prueba), `figM3_*` (validación) | — |
| Figura: error según el horizonte (1–30) por modelo | Cumplido | `figT2_*`, `figM1_*`, `figG2_*` | — |
| Figura: flota y conductores por día | Cumplido | `figO1_*` | — |
| Figura: sensibilidad de la flota | Cumplido | `figO2_*` | — |
| Figuras comunes: arquitectura, curvas de aprendizaje, búsqueda, boxplot de semillas | Cumplido | `figA1_*`, `figM4_*`, `figG1_*`, `figG3_*`, `figT4_*` | El boxplot de validación tiene solo 5 semillas |
| Figuras y tablas numeradas y citadas en el texto | Parcial | Este informe numera las figuras principales | Renumerar al integrar el blog final |
| Ética | Cumplido | §12 | — |
| Uso de IA y cacería de la alucinación | Parcial | §10 | Faltan los prompts literales y los hallazgos de los módulos 2 y 3 (mínimo 5 en total) |
| Referencias APA verificables | Cumplido | §13 | — |
| Reproducibilidad: un comando, config, semillas, modelos guardados, demo < 2 min | Cumplido | `README.md`, `python run.py demo` | Probar en un clon limpio en otra máquina |
| Datos procesados en el repositorio | Cumplido | `data/processed/` (~16 MB) | — |
| Historial de commits | No cumplido | Todo `modulo1/` está sin seguimiento en Git | El equipo debe hacer commits por etapas (no se hicieron por instrucción) |
| Aplicación web (ruta, banda, flota, 2 parámetros) | No cumplido | — | Fuera del alcance de este cierre; `operacion.py` y `models/prueba/` sirven de base |
