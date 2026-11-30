# Etapa 3 — Análisis descriptivo de las 16 series (Módulo 1)

Se reproduce con `python run.py eda`, que tarda unos 5 s (configuración en `configs/eda.json`). Las tablas están en `resultados/eda/`, las figuras en `resultados/eda/figuras/` y el reporte automático con todas las cifras en `resultados/eda/reporte_eda.md`.

Convención: **Hecho** = medido en los datos. **Observación** = patrón derivado. **Hipótesis** = explicación que hay que comprobar.

## 0. Cierre de la selección y reglas de esta etapa

- **Cierre de la selección:** la alerta del 80 % de filas en cero quedó como indicador de revisión, no como exclusión. `python run.py etapa2` evaluó los 8 pares: los 8 cumplen y las 10 validaciones pasan. Ningún sentido seleccionado tiene esa alerta. Sibaté y Villapinzón siguen excluidas, pero por la decisión N1, no por el umbral.
- **Datos usados:** solo del 2021-01-01 al **2023-12-01**. Las filas del 2 al 31 de diciembre de 2023 se descartan al cargar los datos, y el script verifica con un `assert` que no quede ninguna. Diciembre de 2023 aporta un solo día (el 1). El índice mensual de diciembre se calcula con 2021 y 2022.
- **Faltantes:** no se imputó nada. Los días faltantes aparecen como huecos en las figuras y se excluyen de cada estadística.
- **Validaciones automáticas** (`00_validaciones.csv`): último día usado anterior al periodo de prueba, 16 rutas presentes, faltantes del panel iguales a los NaN de las series y 7 figuras generadas. Las cuatro dan OK.

## 1. Figuras

| Figura | Contenido |
|---|---|
| `fig01_series_diarias_16_rutas.png` | Las 16 series diarias con media móvil de 28 días, días faltantes en rojo y el periodo de prueba sombreado sin datos |
| `fig02_tendencia_mensual_indice.png` | Media mensual de cada ruta como índice (2022 = 100), separada en ida y vuelta |
| `fig03_estacionalidad_semanal_mensual.png` | Índices por día de la semana y por mes (1,00 = media de la ruta) |
| `fig04_autocorrelacion.png` | Autocorrelación de 1 a 60 días |
| `fig05_distribuciones.png` | Distribución de pasajeros diarios y de pasajeros por despacho |
| `fig06_revisiones_especificas.png` | Villavicencio → Bogotá (junio a octubre de 2023), faltantes de Bucaramanga → Bogotá y Duitama → Sogamoso con y sin duplicados |
| `fig07_sensibilidad_duplicados.png` | Reducción de pasajeros al quitar duplicados, por ruta, con su rango mensual |

## 2. Estadísticas por ruta (`01_estadisticas_por_ruta.csv`)

| Ruta | Media/día | Mediana | CV | Var/media | Faltantes | Ceros |
|---|---|---|---|---|---|---|
| Bogotá → Villavicencio | 1.010 | 984 | 0,49 | 240 | 0 | 0 |
| Villavicencio → Bogotá | 2.368 | 2.150 | 0,49 | 564 | 4 | 4 |
| Bogotá → Ibagué | 822 | 724 | 0,52 | 219 | 0 | 0 |
| Ibagué → Bogotá | 1.630 | 1.539 | 0,40 | 258 | 0 | 3 |
| Bogotá → Girardot | 951 | 745 | 0,81 | 619 | 0 | 0 |
| Girardot → Bogotá | 1.538 | 1.403 | 0,48 | 352 | 0 | 2 |
| Bogotá → Neiva | 607 | 522 | 0,57 | 198 | 0 | 0 |
| Neiva → Bogotá | 1.017 | 911 | 0,51 | 269 | 6 | 1 |
| Bogotá → Bucaramanga | 712 | 643 | 0,47 | 156 | 1 | 0 |
| Bucaramanga → Bogotá | 739 | 714 | 0,40 | 120 | 40 | 3 |
| Pereira → Armenia | 2.118 | 2.099 | 0,24 | 127 | 0 | 0 |
| Armenia → Pereira | 1.149 | 1.126 | 0,23 | 62 | 0 | 0 |
| Duitama → Sogamoso | 1.567 | 1.552 | 0,34 | 180 | 1 | 7 |
| Sogamoso → Duitama | 1.150 | 1.170 | 0,26 | 78 | 2 | 2 |
| Cartagena → Barranquilla | 1.304 | 1.272 | 0,39 | 195 | 2 | 0 |
| Barranquilla → Cartagena | 818 | 771 | 0,45 | 169 | 0 | 0 |

- **Hecho:** la varianza diaria es entre 62 y 619 veces la media.
- **Observación:** los conteos tienen una **sobredispersión** muy fuerte. Un modelo de Poisson, que supone varianza igual a la media, describiría mal la incertidumbre. Esto afecta a la elección de la función de pérdida y de la banda P90.
- **Hecho:** la variabilidad (CV) separa dos grupos:
  - Rutas cortas con flujo diario parejo (Eje Cafetero y Boyacá): CV de 0,23 a 0,34.
  - Corredores desde Bogotá con picos de fin de semana y festivos: CV de 0,40 a 0,81. Bogotá → Girardot es el extremo, con un máximo de 8.411 pasajeros frente a una mediana de 745.
- **Hecho:** la mediana de pasajeros por despacho va de 4,6 (Bogotá → Girardot) a 16,3 (Neiva → Bogotá). Sirve como referencia para la ocupación en el dimensionamiento de flota.

## 3. Tendencia (`02_tendencia_anual.csv`, Fig. 2)

- **Hecho:** de 2021 a 2022, todas las rutas crecen entre un 21 % (Bogotá → Ibagué) y un 106 % (Bogotá → Villavicencio).
- **Hecho:** de enero–noviembre de 2022 a enero–noviembre de 2023, los cambios van de −13 % (Barranquilla → Cartagena) a +11,5 % (Sogamoso → Duitama). Diez rutas están entre −8,6 % y +4,2 %.
- **Observación:** 2021 es un año de recuperación pospandemia con dos caídas fuertes. A partir de 2022 el nivel es aproximadamente estable.
  - **Abril–mayo de 2021:** el mínimo está en mayo, y coincide con la caída general de la Etapa 1 (hipótesis: Paro Nacional).
  - **Enero de 2021:** la caída es menor.
- **Implicación:** si el modelo aprende la pendiente de 2021, puede proyectar un crecimiento que ya no existe. Hay dos opciones:
  - empezar el entrenamiento en 2021-07;
  - usar toda la ventana y agregar variables que identifiquen el periodo de recuperación.

  Esta decisión se propone para la siguiente etapa (sección 9).

## 4. Estacionalidad (Fig. 3, `03_indice_*.csv`, `04_autocorrelacion.csv`)

**Patrón semanal.** Es el más fuerte de todos y casi no cambia entre años: la correlación del perfil semanal de cada año con el perfil global va de 0,95 a 1,00.

| Tipo de ruta | Patrón | Ejemplo |
|---|---|---|
| Salida desde Bogotá | Pico el viernes, y a veces el sábado | Bogotá → Girardot: viernes 1,41, sábado 1,61, martes 0,74 |
| Llegada a Bogotá | Pico el lunes y el domingo | Girardot → Bogotá: lunes 1,34, domingo 1,26, miércoles 0,80 |
| Corta de diario (Boyacá) | Días hábiles altos, domingo bajo | Duitama → Sogamoso: domingo 0,73 |
| Eje Cafetero y Caribe | Pico el sábado | Pereira → Armenia: 1,21; Cartagena → Barranquilla: 1,20 |

- **Observación:** cada par de ida y vuelta desde Bogotá muestra un patrón en espejo, consistente con viajes de fin de semana: se sale el viernes y se regresa el domingo o el lunes. Esto es relevante para el cálculo de vueltas y de flota.
- **Hecho:** la autocorrelación en el rezago 1 va de 0,55 a 0,77 y en el rezago 7 de 0,38 a 0,77, con picos cada 7 días en la Fig. 4.
- **Implicación:** el modelo ingenuo estacional de 7 días es una referencia natural y razonablemente fuerte.

**Patrón anual** (estimado con unos tres años; cada mes tiene solo 2 o 3 observaciones):
- **Diciembre** es el mes más alto en las salidas desde Bogotá, con índices de 1,45 a 1,80. En las llegadas a Bogotá es moderado (1,10 a 1,14).
- **Enero** es alto en las llegadas a Bogotá (1,09 a 1,30), por el regreso de vacaciones.
- **Febrero** es el mes más bajo en casi todas las rutas (0,69 a 0,94).
- **Junio y julio** son altos (1,06 a 1,28 en algunas rutas) y **octubre** también (1,06 a 1,20). Ambos coinciden con vacaciones escolares y la semana de receso, pero esto es una hipótesis sin calendario verificado.
- **Barranquilla → Cartagena:** su perfil mensual (bajo de agosto a noviembre) refleja un cambio de nivel a finales de 2021 (Fig. 1), no una estacionalidad. Hay que interpretarlo con cautela.
- **Rezago 364:** la autocorrelación llega a 0,54–0,61 en Bogotá → Girardot, Bogotá → Neiva y Neiva → Bogotá. Indica que los picos de calendario se repiten de un año a otro.

**Festivos y puentes.** Es el efecto más visible en la Fig. 1. La lista de días con más del doble de su mediana móvil está en `06_dias_anomalos_revision.csv`.
- **Hecho:** en las salidas desde Bogotá, los picos caen en el viernes o sábado previo a un lunes festivo, y en las llegadas, en el lunes festivo. Por ejemplo, Bogotá → Villavicencio en 2021-03-20, 2021-08-14, 2021-10-16 y 2021-11-13; Villavicencio → Bogotá en 2021-08-16, 2021-10-18, 2021-11-01 y 2021-11-15. Hay también picos el miércoles de Semana Santa (2021-03-31, 2022-04-13, 2023-04-05) y entre Navidad y Año Nuevo.
- **Hecho:** en los días atípicos de calendario (`05_ratio_dias_atipicos_calendario.csv`):
  - La demanda del Viernes Santo, el 25 de diciembre y el 1 de enero baja a entre 0,25 y 0,7 veces la mediana móvil.
  - Duitama ↔ Sogamoso casi se detiene esos días (0,02 a 0,3), lo cual es coherente con una ruta de movilidad laboral.
- **Implicación:** un calendario de festivos con fuente primaria es probablemente la variable exógena con más valor. En particular, los lunes festivos y los días anteriores y posteriores (Ley 51 de 1983) y la Semana Santa. Se conoce con años de anticipación, así que no hay fuga de información a 30 días.

## 5. Faltantes, ceros y anomalías (`07_faltantes_y_ceros.csv`, `06_dias_anomalos_revision.csv`)

- **Hecho:** 9 de los 16 sentidos no tienen ningún faltante. Neiva → Bogotá tiene 6, todos en mayo de 2021. Bucaramanga → Bogotá tiene 40 (sección 6.2).
- **Hecho:** hay pocos ceros observados: entre 0 y 7 por ruta.
- **Hallazgo nuevo — Villavicencio → Bogotá con "casi ceros":** del 13 al 28 de marzo de 2022 y del 19 al 22 de diciembre de 2021 hay días con registros pero 0 a 32 pasajeros, frente a una mediana móvil de 556 a 2.108.
  - Como suman más de cero, cuentan como demanda observada y no los detectó la revisión de ceros.
  - **Hipótesis:** un cierre de la vía o una falla de registro. No hay fuente para confirmarlo.
  - **Implicación:** se proponen tratamientos en la sección 9, sin imputar.

## 6. Revisiones específicas (Fig. 6)

### 6.1 Villavicencio → Bogotá, agosto de 2023 (`08_revision_villavicencio_bogota.csv`)

| Mes | Filas/día | Despachos/día | Pasajeros/día | Pasajeros por despacho | Filas/día de las otras rutas desde Villavicencio |
|---|---|---|---|---|---|
| 2023-06 | 189 | 215 | 2.976 | 13,8 | 467 |
| 2023-07 | 131 | 155 | 2.682 | 17,3 | 485 |
| 2023-08 | 87 | 97 | 1.759 | 18,1 | 515 |
| 2023-09 | 110 | 124 | 1.869 | 15,1 | 523 |
| 2023-10 | 183 | 189 | 2.938 | 15,5 | 539 |

- **Hecho:** desde aproximadamente el **18 de julio de 2023**, los despachos diarios de la ruta bajan de unos 200 a unos 50. Se recuperan gradualmente durante septiembre y octubre (Fig. 6).
- **Hecho:** en el mismo periodo, las demás rutas que salen de Villavicencio **no bajan**; incluso suben, de 467 a 539 filas por día.
- **Hecho:** los pasajeros por despacho suben (de 13,8 a 18,1), así que la demanda cae menos que la oferta. La ruta inversa, Bogotá → Villavicencio, también baja en agosto y septiembre (Fig. 1).
- **Observación:** no es un fallo de captura de la terminal ni un cambio de régimen como el de Sibaté. Es una reducción de la operación propia del corredor Bogotá–Villavicencio, en ambos sentidos.
- **Hipótesis:** una restricción de la vía al Llano a mediados de julio de 2023. Hay que confirmarla con una fuente primaria (por ejemplo, la Agencia Nacional de Infraestructura, ANI) antes de citarla.
- **Implicación:** es un choque de oferta. Confirma la limitación del enunciado: "la demanda observada está limitada por la oferta". El modelo no podrá anticiparlo, y conviene marcar el periodo en la evaluación y en el análisis de errores.

### 6.2 Bucaramanga → Bogotá, días faltantes (`09_revision_bucaramanga_bogota_faltantes.csv`)

- **Hecho:** hay 40 días sin registros de la ruta. Aparecen en bloques: del 14 al 24 de julio de 2022, del 4 al 9 de enero de 2023, del 2 al 13 de marzo de 2023 y varios fines de semana de agosto y septiembre de 2023.
- **Hecho:** en **38 de los 40 días**, las demás rutas que salen de Bucaramanga tampoco tienen registros (0 a 2 filas, cuando la mediana es de 461 por día). La ruta figuraba como "terminal activa" solo porque San Gil, la otra terminal que la despacha, sí reportó.
- **Observación:** los faltantes son interrupciones de captura de la terminal de Bucaramanga, no días sin demanda. Esto confirma que tratarlos como faltantes y no como ceros (D5) es lo correcto.
- **Implicación:** los modelos con rezagos tendrán que manejar huecos de hasta 6 días. La forma de hacerlo se propone en la sección 9.

### 6.3 Duitama → Sogamoso, impacto de duplicados (`10_revision_duitama_sogamoso_duplicados.csv`)

- **Hecho:** la reducción de pasajeros al quitar duplicados **crece con el tiempo**: 29 % en enero de 2021, unos 54 % en 2022 y 67 % en noviembre de 2023.
- **Hecho:** con duplicados, los pasajeros mensuales pasan de 24.600 (enero de 2021) a 55.700 (noviembre de 2023). Sin duplicados, se mantienen entre 22.000 y 29.000 desde mediados de 2021.
- **Hecho:** el perfil semanal es casi idéntico en las dos variantes (correlación 0,995).
- **Observación:** **todo el crecimiento de la ruta desde 2022 proviene de filas duplicadas.** Si la hipótesis H1 (duplicados legítimos) es cierta, la ruta duplicó su demanda. Si no lo es, la demanda está estable. La forma semanal no cambia, pero el nivel y la tendencia sí.
- **Implicación:** en esta ruta, la flota dimensionada puede variar más de 2 veces según la variante. Por eso es el caso a reportar en el análisis de sensibilidad (N3).

## 7. Datos originales frente a la variante sin duplicados (`11_sensibilidad_duplicados.csv`, Fig. 7)

| Grupo | Rutas | Reducción | Correlación diaria |
|---|---|---|---|
| Poco sensibles | Las 5 salidas desde Bogotá, Ibagué, Neiva y Bucaramanga hacia Bogotá | 2,0–5,9 % | ≥ 0,993 |
| Moderadas | Girardot → Bogotá, Armenia → Pereira, Sogamoso → Duitama, Cartagena → Barranquilla | 12,8–17,2 % | 0,88–0,99 |
| Muy sensibles | Villavicencio → Bogotá, Barranquilla → Cartagena, Pereira → Armenia, Duitama → Sogamoso | 25,4–51,1 % | 0,69–0,92 |

- **Hecho:** el perfil semanal se mantiene en todas las rutas (correlación ≥ 0,966).
- **Observación:** quitar duplicados cambia sobre todo el **nivel** y, en algunas rutas, la **tendencia**. La estacionalidad casi no cambia. En las rutas muy sensibles, la proporción de duplicados varía mucho de un mes a otro (Villavicencio → Bogotá: del 6,8 % al 46 %).
- **Implicación:** las comparaciones de modelos con el escenario principal son válidas para la forma de la demanda. Las conclusiones de flota deben acompañarse de la variante sin duplicados en las rutas muy sensibles.

## 8. Qué pueden aprovechar los modelos y cuáles son las limitaciones

**Patrones aprovechables:**
1. **Estacionalidad semanal fuerte y estable.** Permite usar rezagos de 7, 14 y 28 días o variables de día de la semana.
2. **Festivos, puentes, Semana Santa y fin de año.** Son efectos grandes y conocidos con anticipación; son las variables exógenas más prometedoras.
3. **Patrón espejo ida/vuelta en las rutas de Bogotá.** Un modelo global o multiserie podría compartir información entre los dos sentidos de un par.
4. **Patrón anual moderado** (diciembre y enero altos, febrero bajo). Solo hay unos tres ciclos, así que conviene modelarlo con variables de calendario y no con rezagos de 365 días.
5. **Nivel estable desde 2022.** Facilita los pronósticos a 30 días.

**Limitaciones:**
1. **Poco historial para lo anual:** hay unos 2,9 años, y la prueba (diciembre de 2023) depende de solo dos diciembres de entrenamiento (2021 y 2022).
2. **Recuperación de 2021 y caída de abril–mayo de 2021:** es un régimen distinto al actual.
3. **Choques de oferta no anticipables:** el corredor Bogotá–Villavicencio en julio–octubre de 2023 y los casi ceros de Villavicencio → Bogotá en 2021–2022.
4. **Huecos de captura de terminal:** el caso principal es Bucaramanga → Bogotá.
5. **Sobredispersión fuerte:** la varianza llega a ser cientos de veces la media.
6. **Duplicados:** la tendencia de algunas rutas depende de la hipótesis H1.
7. **Demanda observada limitada por la oferta**, y solo con los abordajes en origen.

## 9. Propuesta de la siguiente etapa: preparación de datos y modelos de referencia (baseline)

**Preparación de datos** (decisiones que se propondrán con opciones):
1. **Calendario de festivos de Colombia 2021–2024** con su fuente primaria (Ley 51 de 1983 y la normativa que fija los festivos), guardado en `data/external/`. Variables derivadas: festivo, lunes de puente, días previos y posteriores, Semana Santa y temporada de fin de año. Todas se conocen 30 días antes.
2. **Inicio del entrenamiento:** comparar 2021-01 frente a 2021-07, siempre con validación y nunca con la prueba.
3. **Faltantes y choques:** no se imputan. Se proponen dos mecanismos:
   - **Máscara en la pérdida y en las métricas:** los días faltantes no cuentan ni para el entrenamiento ni para la evaluación.
   - **Indicador de choque de oferta** para los periodos documentados.
4. **Particiones temporales y origen rodante** dentro de 2021-01 a 2023-12-01, con horizonte de 30 días. Un ejemplo es usar orígenes mensuales en 2023 para validación. La prueba queda intacta: origen el 2023-12-01 y pronóstico del 2 al 31 de diciembre.
5. **Matriz de variables sin fuga:** a horizonte h, solo se usan rezagos iguales o mayores a h, o una estrategia directa. Hay que fijarlo antes de entrenar.

**Modelos de referencia** (la Etapa 4 empieza por aquí):
1. **Ingenuo estacional:** el valor del mismo día de la semana anterior, repetido a 30 días. También hay una variante que promedia las últimas 4 semanas.
2. **Modelo estadístico o lineal:** regresión lineal con día de la semana, calendario y rezagos de 28 días o más (o ETS/SARIMA). Requiere instalar `scikit-learn` o `statsmodels`, lo cual pediría en su momento.
3. **Métricas:** MAE, RMSE y MASE (con escala estacional de 7 días), por ruta y agregadas, y por horizonte (días 1–7, 8–14 y 15–30). Para el P90, cobertura y pérdida cuantílica.
