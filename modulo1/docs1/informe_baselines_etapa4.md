# Etapa 4 — Preparación de forecasting y modelos de referencia (Módulo 1)

**Reproducción:**

```bat
cd modulo1
.venv\Scripts\activate
python run.py baselines
```

El comando genera el calendario y ejecuta los baselines en unos 15 s. Si se parte desde cero, primero hay que correr `python run.py todo` (requiere el CSV original). Configuración: `configs/baselines.json`. Salidas: `data/external/calendario_colombia.csv`, `resultados/baselines/` (tablas, predicciones, figuras y `reporte_baselines.md`).

Todas las cifras son de **validación**, con 11 orígenes mensuales de 2023. El periodo de prueba (2023-12-02 a 2023-12-31) **no se cargó**.

---

## 1. Calendario (`src/m1/calendario.py` → `data/external/calendario_colombia.csv`)

- **Fuente primaria:** artículo 177 del Código Sustantivo del Trabajo, modificado por el artículo 1 de la Ley 51 de 1983. Texto vigente publicado por la [Secretaría General del Senado](http://www.secretariasenado.gov.co/senado/basedoc/codigo_sustantivo_trabajo_pr006.html).
- **Festivos (18 por año):**
  - **Fijos:** 1 ene, 1 may, 20 jul, 7 ago, 8 dic, 25 dic, Jueves Santo y Viernes Santo.
  - **Trasladados al lunes siguiente** cuando no caen en lunes: 6 ene, 19 mar, 29 jun, 15 ago, 12 oct, 1 nov, 11 nov, Ascensión (Pascua + 39), Corpus Christi (Pascua + 60) y Sagrado Corazón (Pascua + 68).
  - **Domingo de Pascua:** se calcula con el algoritmo gregoriano de Meeus/Jones/Butcher.
- **Control automático:** los 18 festivos de 2023 calculados coinciden con la lista de control, verificada con [calendariodecolombia.com](https://www.calendariodecolombia.com/calendario-2023.html). Si no coincidieran, el script se detiene.
  - Dos festivos pueden caer el mismo lunes (por ejemplo, el 2019-07-01). En ese caso se guardan como una sola fecha con los dos nombres.
  - Desde 2026 hay un festivo adicional que estas reglas no incluyen. El script rechaza cualquier rango de fechas que llegue a 2026.
- **Variables derivadas.** Las definiciones son de este proyecto, no de la norma:

| Variable | Definición |
|---|---|
| `festivo` | Día festivo nacional |
| `no_laborable` | Sábado, domingo o festivo |
| `en_puente` | Día dentro de un bloque de 3 o más días no laborables seguidos |
| `dia_previo_puente` | Día laborable inmediatamente anterior a un puente |
| `ultimo_dia_puente` | Último día del puente (día típico de regreso) |
| `dia_antes_festivo`, `dia_despues_festivo` | Día anterior y posterior a un festivo |
| `semana_santa` | De Domingo de Ramos a Domingo de Pascua |
| `jueves_viernes_santo` | Jueves o Viernes Santo |
| `temporada_fin_anio` | Del 15 de diciembre al 10 de enero (definición heurística) |
| `navidad`, `anio_nuevo` | 24–25 de diciembre; 31 de diciembre y 1 de enero |

- **Disponibilidad:** todas estas variables se conocen con años de anticipación, así que se pueden usar como predictores de la fecha objetivo sin fuga de información.

## 2. Preparación de datos

- **Series:** las 16 series aprobadas, desde `data/processed/series_origen_panel_cobertura.csv.gz`, del 2021-01-01 al **2023-12-01**. El script comprueba que ninguna fecha cargada sea posterior al 2023-12-01.
- **Variantes:**
  - `principal`: con duplicados.
  - `sin_dup`: sin duplicados, solo para sensibilidad.
  - Las dos usan exactamente el mismo pipeline.
- **Faltantes:** son NaN. No se imputan ni se tratan como ceros.
  - Un día faltante no se usa como objetivo de entrenamiento ni se evalúa.
  - Si un predictor necesario falta, ese día queda sin pronóstico.
  - En esta validación todos los modelos produjeron pronóstico para todos los días; los únicos días no evaluados (24 de 5.280) son los faltantes reales.
- **Choques de oferta** (`choques` en la configuración):

| Rutas | Periodo | Motivo |
|---|---|---|
| Corredor Bogotá ↔ Villavicencio | 2023-07-18 a 2023-10-31 | Reducción de operación observada en el EDA |
| Villavicencio → Bogotá | 2021-12-19 a 2021-12-22 | Días con casi 0 pasajeros |
| Villavicencio → Bogotá | 2022-03-13 a 2022-03-28 | Días con casi 0 pasajeros |
| Todas | 2021-04-28 a 2021-05-31 | Caída general de mayo de 2021 |

  - **No se usan como predictores**, porque son marcas retrospectivas que no se conocerían en el origen del pronóstico.
  - Solo sirven para un análisis de sensibilidad: métricas calculadas excluyendo esos días.

## 3. Diseño de validación

| Elemento | Definición |
|---|---|
| Origen (o) | Último día con información. Hay 11 orígenes: el último día de cada mes, de 2022-12-31 a 2023-10-31 |
| Horizonte | h = 1..30; fecha objetivo t = o + h. El último día pronosticado es 2023-11-30, anterior al origen de la prueba (2023-12-01), y el script lo comprueba |
| Información usable | Solo y(s) con s ≤ o. En el entrenamiento de la regresión, cada fila objetivo j usa solo datos hasta j − h |
| Grupos de horizonte | Días 1–7, 8–14 y 15–30 |
| Muestra común | Las fechas con valor real observado y pronóstico de **todos** los modelos: 5.256 por variante, iguales para los cuatro |
| Escala del MASE | Error medio del naive de 7 días, calculado en la muestra disponible en cada origen, por ruta |
| Prueba | Del 2023-12-02 al 2023-12-31, con origen el 2023-12-01. No se cargó ni se usó para ninguna decisión |

## 4. Modelos

**Rezagos seguros.** El último valor del mismo día de la semana que se conoce en el origen es el de t − 7k, con k = ⌈h/7⌉. Por eso, para h > 7 no es posible usar literalmente "el valor de hace 7 días": ese día todavía no ha ocurrido en el origen. Los modelos A y B usan la versión segura.

| Modelo | Definición |
|---|---|
| **A. Naive estacional** | y(t − 7k). Si ese valor falta, se usa el mismo día de la semana anterior, hasta 4 semanas atrás |
| **B. Promedio de 4 semanas** | Media de los valores disponibles en t − 7k, t − 7(k+1), t − 7(k+2) y t − 7(k+3) |
| **C. Regresión directa multi-horizonte** | Una regresión ridge por ruta, por horizonte h (30 modelos) y por origen. Se reentrena en cada origen. El objetivo es log1p(pasajeros) |

**Detalle del modelo C:**
- **Predictores:**
  - log1p de los pronósticos A y B en la fecha objetivo (rezagos seguros).
  - log1p del nivel medio de los 28 y de los 7 días previos al origen. Se exigen al menos 14 y 4 días observados.
  - Día de la semana de la fecha objetivo (6 indicadoras).
  - Las 11 variables de calendario de la fecha objetivo.
- **Ajuste:** regresión ridge con α = 1 y variables estandarizadas con la media y la desviación del entrenamiento. El intercepto no se penaliza.
- **Entrenamiento:** objetivos con fecha ≤ o y con todos sus predictores observados. Se probaron dos inicios: 2021-01-01 y 2021-07-01.
- **Predicción:** se aplica expm1 a la salida y se recorta a ≥ 0. Esto estima la **mediana condicional**, no la media.
- **Tope de seguridad (decidido con validación):** la predicción no puede superar el máximo observado de la ruta en su entrenamiento, que es un dato conocido en el origen.
  - **Motivo:** sin el tope, en escala logarítmica los efectos de calendario se multiplican. Con solo 1 o 2 Semanas Santas para aprender, el modelo pronosticó 30.109 pasajeros para Villavicencio → Bogotá el 2023-04-09, cuando hubo 6.372.
  - **Efecto:** el tope actuó en 12 de 5.256 predicciones (inicio 2021-07). Baja el RMSE de 617,5 a 484,8 y el MASE de 0,924 a 0,907 (`07_regresion_sin_tope.csv`).
- **Elección del inicio:** se eligió **2021-07-01** por su menor MASE de validación (0,907 frente a 0,957). La prueba no intervino.

## 5. Resultados de validación

### Global, variante principal (n = 5.256 en cada modelo)

| Modelo | MAE | RMSE | MASE | Sesgo medio |
|---|---|---|---|---|
| A naive estacional | 378,7 | 642,5 | 1,345 | −50,5 |
| B promedio 4 semanas | 351,7 | 565,0 | 1,206 | +17,3 |
| C regresión (desde 2021-01) | 281,5 | 482,9 | 0,957 | −96,2 |
| **C regresión (desde 2021-07)** | **271,2** | 484,8 | **0,907** | −55,7 |

### MASE por grupo de horizonte (variante principal)

| Modelo | Días 1–7 | Días 8–14 | Días 15–30 |
|---|---|---|---|
| A | 1,304 | 1,381 | 1,348 |
| B | 1,226 | 1,194 | 1,202 |
| C (2021-01) | 1,038 | 0,966 | 0,918 |
| **C (2021-07)** | **0,996** | **0,951** | **0,850** |

- **Hecho:** el error no crece con el horizonte (Fig. B1). Como todos los orígenes son finales de mes, cada valor de h cae en días del calendario parecidos. Por ejemplo, los días 15–30 incluyen muchos lunes festivos y fines de semana sin festivo. El error por horizonte refleja tanto la distancia al origen como el tipo de día.

### Por ruta (MASE, variante principal)

| Ruta | A | B | C 2021-07 |
|---|---|---|---|
| Bogotá → Girardot | 1,385 | 1,190 | **0,687** |
| Bogotá → Ibagué | 1,472 | 1,077 | **0,743** |
| Bogotá → Bucaramanga | 1,495 | 1,222 | **0,747** |
| Bogotá → Neiva | 1,770 | 1,234 | **0,783** |
| Armenia → Pereira | 1,284 | 0,997 | **0,805** |
| Pereira → Armenia | 1,330 | 1,071 | **0,805** |
| Neiva → Bogotá | 1,166 | 1,435 | **0,805** |
| Bucaramanga → Bogotá | 1,281 | 1,219 | **0,833** |
| Barranquilla → Cartagena | 1,112 | 1,014 | **0,871** |
| Cartagena → Barranquilla | 1,296 | 1,024 | **0,925** |
| Girardot → Bogotá | 1,151 | 1,424 | **0,938** |
| Ibagué → Bogotá | 1,196 | 1,363 | **0,980** |
| Duitama → Sogamoso | 1,380 | 1,112 | **0,983** |
| Sogamoso → Duitama | 1,134 | 1,036 | 1,016 |
| Bogotá → Villavicencio | 1,562 | 1,380 | 1,097 |
| Villavicencio → Bogotá | 1,506 | 1,492 | 1,493 |

- **Hecho:** la regresión desde 2021-07 es el mejor modelo en 14 rutas; la de 2021-01, en las otras 2 (`resumen_baselines.json`).

### Sensibilidad

- **Sin días de choque** (n = 5.050): el orden de los modelos no cambia. Los MASE son 1,352 (A), 1,201 (B), 0,952 (C 2021-01) y 0,899 (C 2021-07).
- **Variante sin duplicados:** el MASE es casi igual (A 1,345; B 1,204; C 2021-07 0,907). El MAE baja de 271 a 215 porque el nivel de la serie es menor. La comparación entre modelos no depende de la hipótesis sobre los duplicados.
- **Por origen** (`05_metricas_por_origen.csv`): los orígenes más difíciles son:
  - **2022-12-31:** pronostica enero, el regreso de vacaciones. El naive de diciembre falla mucho (MASE 2,97); C obtiene 1,38.
  - **2023-03-31:** pronostica abril, con Semana Santa.
  - **2023-06-30:** pronostica julio, con vacaciones y puentes.

## 6. Qué baseline funciona mejor y por qué

**C, la regresión directa desde 2021-07, es el mejor baseline.** Tiene un MASE de 0,907: un 33 % menos error escalado que el naive (1,345) y un 25 % menos que el promedio de 4 semanas (1,206). Gana en los tres grupos de horizonte y en 14 de las 16 rutas.

**Por qué:**
1. **Calendario:** A y B no saben que una fecha es festivo o puente. Copian lo que pasó 1 a 4 semanas antes. Los mayores errores de A y B son días de puente (por ejemplo, Bogotá → Girardot el 2023-07-01: 8.411 pasajeros reales frente a 1.573 pronosticados). C usa el calendario de la fecha objetivo, que se conoce de antemano.
2. **Estabilidad:** B es mejor que A porque promedia el ruido de una sola semana. Pero B es peor que A en las llegadas a Bogotá (Girardot, Ibagué y Neiva → Bogotá), porque promedia semanas con y sin lunes festivo.
3. **Inicio en 2021-07:** al excluir la recuperación y la caída de abril–mayo de 2021, el sesgo medio pasa de −96 a −56 pasajeros. Coincide con lo observado en el EDA: hubo un cambio de régimen en 2021.

**Dónde falla:**
- **Corredor Villavicencio ↔ Bogotá:** MASE de 1,10 y 1,49. Coincide con el choque de oferta de 2023 y con los días de casi cero pasajeros. Ningún modelo puede anticiparlos.
- **Sogamoso → Duitama:** MASE de 1,02. Es una ruta de alta frecuencia y poca variación, donde el naive ya es difícil de superar.
- **Sesgo negativo:** C subestima en promedio (−56). Era esperable, porque log1p y expm1 estiman la mediana y la distribución tiene cola derecha (puentes). Afecta directamente al dimensionamiento de flota.

## 7. Limitaciones

1. **Poco historial para efectos anuales:** solo hay 1 o 2 Semanas Santas y diciembres para aprender. Los coeficientes de calendario son inestables, de ahí el tope.
2. **Tope del modelo C:** es una salvaguarda ad hoc, decidida con validación. Una red o una regresión de conteo con regularización más fuerte debería no necesitarlo.
3. **Validación de un solo año** (11 orígenes de 2023), sin repeticiones independientes.
4. **Punto de comparación limitado:** el MASE usa la escala del naive de 7 días dentro de la muestra. Un MASE menor que 1 significa que el modelo es mejor que el naive con información perfecta de hace 7 días, que es una comparación exigente.
5. **Sin incertidumbre:** no hay P90 ni intervalos. Construirlos a partir de los errores de estas mismas predicciones de validación mezclaría calibración y evaluación. Queda para la siguiente etapa, con una pérdida cuantílica o una distribución explícita.
6. **Sin ETS:** no se agregó para priorizar los tres baselines pedidos.
7. **Choques de oferta:** no se modelan, solo se analizan en sensibilidad.
8. **Demanda observada:** sigue limitada por la oferta y solo incluye abordajes en el origen.

## 8. Archivos

| Archivo | Contenido |
|---|---|
| `src/m1/calendario.py`, `data/external/calendario_colombia.csv` | Calendario de 2020-12-01 a 2024-01-31 |
| `src/m1/baselines.py`, `configs/baselines.json` | Pipeline y configuración |
| `resultados/baselines/predicciones_validacion.csv.gz` | Todas las predicciones (variante, modelo, origen, fecha, h, ruta, real, predicción, escala, choque, evaluable) |
| `00_validaciones.csv`, `00_cobertura_evaluacion.csv` | 6 validaciones (todas OK) y cobertura de la evaluación |
| `01` a `07_*.csv` | Métricas globales, por grupo de horizonte, por ruta, por día de horizonte, por origen, sin choques y sin tope |
| `figuras/figB1_mase_por_horizonte.png` | MASE por horizonte (1–30), por modelo y variante |
| `figuras/figB2_mase_por_ruta.png` | MASE por ruta |
| `figuras/figB3_real_vs_pronostico.png` | Real frente a pronóstico (enero a noviembre de 2023) en las 16 rutas |

## 9. Siguiente etapa propuesta: red neuronal y pronóstico probabilístico

1. **Mismo marco de evaluación:** mismas 16 series, mismos orígenes, mismos rezagos seguros, mismas variables de calendario y misma muestra común. La regresión C (desde 2021-07) es la referencia a superar.
2. **Modelo global multiserie:** un MLP con ventana de rezagos seguros, calendario de la fecha objetivo e identificador de ruta (embedding). Comparte información entre las 16 series, lo cual ayuda con efectos raros como la Semana Santa. Se puede comparar con modelos por ruta.
3. **Arquitectura secuencial** (LSTM, GRU o CNN 1D): codifica las 8 semanas anteriores al origen y produce los 30 horizontes de una vez (salida directa multi-horizonte), con el calendario futuro como entrada adicional.
4. **Pérdida para conteos con sobredispersión:** binomial negativa (log-verosimilitud), justificada porque en el EDA la varianza es entre 62 y 619 veces la media.
5. **P90:** una cabeza con pérdida cuantílica (pinball) para τ = 0,9, o el cuantil de la binomial negativa ajustada. Se evaluaría con la cobertura empírica y la pérdida cuantílica, calibrando con validación y nunca con la prueba.
6. **Búsqueda de hiperparámetros con presupuesto declarado,** y 30 semillas para la configuración final, como exige el enunciado.
7. **Dependencias nuevas:** TensorFlow. Antes de instalarlo se revisará el espacio en disco, como se acordó. Si se usa ETS, también statsmodels.
8. **Prueba final:** solo al terminar se evaluarán en la prueba (2023-12-02 a 2023-12-31, origen 2023-12-01) el mejor baseline y la mejor red, una sola vez.
