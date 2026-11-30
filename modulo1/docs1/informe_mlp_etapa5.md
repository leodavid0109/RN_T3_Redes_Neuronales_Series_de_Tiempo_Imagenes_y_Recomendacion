# Etapa 5 — MLP global para el pronóstico de pasajeros (Módulo 1)

**Reproducción** (desde `modulo1/`, con el entorno activado):

```bat
python run.py baselines
python run.py mlp
```

Los baselines tardan unos 15 s. El MLP hace 114 entrenamientos y tardó unos 62 min en CPU. La configuración está en `configs/mlp.json` y todo parámetro se puede cambiar con `--set`. Salidas:
- `resultados/mlp/`: tablas, predicciones de validación, figuras y `reporte_mlp.md`.
- `models/mlp/`: modelo guardado de referencia (semilla 0, último origen).

Todas las cifras son de **validación**: 11 orígenes mensuales de 2022-12-31 a 2023-10-31, la misma muestra de 5.256 fechas que en la Etapa 4. El periodo de prueba (2023-12-02 a 2023-12-31) **no se cargó**.

## 1. Entorno

- **TensorFlow:** 2.21.0 con Keras 3.15.1, instalado en el entorno del módulo. TensorFlow 2.21 publica ruedas para Python 3.12 en Windows.
- **Espacio en disco:** antes de instalar había 5,4 GB libres en C:. Se instaló sin caché de pip para no ocupar espacio extra.
- **GPU:** el equipo tiene una RTX 3050, pero TensorFlow 2.11 o posterior no usa GPU en Windows nativo (requeriría WSL2). Todo se ejecutó en CPU.
- **Reproducibilidad:** se fijan las semillas con `tf.keras.utils.set_random_seed` y se activa `enable_op_determinism`.

## 2. Diseño del modelo

| Elemento | Decisión |
|---|---|
| Tipo | MLP **global**: una sola red para las 16 rutas, con parámetros compartidos |
| Identificador de ruta | Embedding de dimensión 4 |
| Salida | **Directa de 30 valores** (h = 1..30). Ninguna predicción se realimenta como dato |
| Historia | log1p(pasajeros) de los 56 días hasta el origen (8 semanas), menos el nivel L |
| Máscara | 56 indicadores (1 = día observado). Un día faltante vale 0 en la historia **y** se marca en la máscara; no es demanda cero |
| Nivel | L = log1p(media de los últimos 28 días observados), con al menos 14. Entra como L/10 |
| Calendario futuro | Para cada uno de los 30 días: día de la semana (7) + 11 variables del calendario de la Etapa 4, en total 540 entradas. Se conocen con anticipación |
| Capas | Densas con ReLU y dropout; L2 = 1e-4 en todos los pesos |
| Optimizador | Adam, tasa de aprendizaje 1e-3, lotes de 256 |

## 3. Normalización e inversión

- **Normalización por ventana:** cada ventana se expresa respecto a su propio nivel de 28 días, medido en el origen. No usa estadísticas globales, futuras ni de la prueba. No hace falta guardar escalas por ruta: la escala viaja con cada ventana.
- **Pérdida `mse_log`:** la red predice z = log1p(y) − L. Para obtener pasajeros: ŷ = expm1(z + L).
- **Pérdida `poisson`:** la red predice log de la tasa relativa, con objetivo y / media28. La pérdida es la deviance de Poisson sin constante. Para obtener pasajeros: ŷ = exp(salida) × media28. Estima la **media** condicional.
- **P90:** la red predice log del cuantil relativo con pérdida pinball, τ = 0,9. Para obtener pasajeros: q̂ = exp(salida) × media28.
- **No negatividad:** las predicciones no pueden ser negativas por construcción, y además se recortan a ≥ 0.

## 4. Ventanas, faltantes y fuga de información

- **Ventana:** una por par (origen t, ruta).
- **Ventanas descartadas en el entrenamiento:**
  - nivel no calculable (menos de 14 de 28 días observados);
  - historia con menos de 42 de 56 días observados;
  - objetivo con menos de 28 de 30 días observados.
- **Objetivos incompletos aceptados:** los días faltantes se **enmascaran en la pérdida** y no aportan gradiente.
- **Entrenamiento para el origen o:** solo ventanas con t + 30 ≤ o, es decir, con todos sus objetivos conocidos en o. El primer objetivo debe ser ≥ 2021-07-01, el mismo inicio que el Ridge elegido.
- **Parada temprana:** las 28 ventanas más recientes (t entre o − 57 y o − 30) se reservan como validación interna y no ajustan pesos. Paciencia de 15 épocas, máximo de 200, y se restauran los mejores pesos.
- **Reentrenamiento:** la red se entrena de nuevo en cada origen.
- **Muestra común:** las métricas usan solo fechas con valor real observado y pronóstico de todos los modelos y todas las semillas.
- **Validaciones automáticas (6, todas OK):**
  - datos cortados en 2023-12-01;
  - último día pronosticado ≤ 2023-12-01;
  - ningún faltante evaluado;
  - misma muestra para todos los modelos y semillas;
  - selección de hiperparámetros solo con los orígenes de búsqueda;
  - 5 semillas evaluadas.

## 5. Búsqueda de hiperparámetros (presupuesto declarado)

- **Presupuesto:** 8 configuraciones × 6 orígenes de búsqueda (2022-12-31 a 2023-05-31) × 1 semilla = **48 entrenamientos**, en unos 14 min.
- **Criterio:** MASE medio sobre la muestra común de esos orígenes (2.864 fechas).
- **Ventaja de la búsqueda frente al Ridge:** el Ridge no tuvo búsqueda; solo se compararon 2 inicios de entrenamiento.

| Configuración | Capas | Dropout | Pérdida | Parámetros | MASE (búsqueda) |
|---|---|---|---|---|---|
| **cfg5 (elegida)** | 128 → 64 | 0,1 | Poisson | 94.494 | **0,976** |
| cfg6 | 128 → 64 | 0,3 | mse_log | 94.494 | 1,037 |
| cfg4 | 128 → 64 | 0,1 | mse_log | 94.494 | 1,050 |
| cfg7 | 128 → 64 | 0,3 | Poisson | 94.494 | 1,071 |
| cfg1 | 64 | 0,1 | Poisson | 44.126 | 1,081 |
| cfg2 | 64 | 0,3 | mse_log | 44.126 | 1,094 |
| cfg3 | 64 | 0,3 | Poisson | 44.126 | 1,125 |
| cfg0 | 64 | 0,1 | mse_log | 44.126 | 1,131 |

**Configuración final:** cfg5 con 5 semillas (0 a 4) en los 11 orígenes, **55 entrenamientos**. Además, 11 entrenamientos para el P90. En total hubo 114 entrenamientos y 3.709 s de cómputo.

## 6. Resultados de validación

### Global (n = 5.256)

| Modelo | MAE | RMSE | MASE | Sesgo medio |
|---|---|---|---|---|
| A naive estacional | 378,7 | 642,5 | 1,345 | −50,5 |
| B promedio 4 semanas | 351,7 | 565,0 | 1,206 | +17,3 |
| C Ridge 2021-07 sin tope | 279,8 | 617,5 | 0,924 | −47,1 |
| **C Ridge 2021-07 con tope** | **271,2** | 484,8 | **0,907** | −55,7 |
| MLP global (media ± desv., 5 semillas) | 278,0 ± 5,7 | 460,6 ± 7,4 | 0,947 ± 0,020 | +26,6 |
| MLP global: rango de las 5 semillas (MASE) | — | — | 0,919 a 0,975 | — |
| MLP, promedio de las predicciones de 5 semillas | 271,0 | **451,6** | 0,920 | +26,6 |

MASE por semilla: 0,919, 0,940, 0,975, 0,949 y 0,952. **Ninguna semilla supera al Ridge con tope en MASE.**

### Por grupo de horizonte (MASE)

| Modelo | 1–7 | 8–14 | 15–30 |
|---|---|---|---|
| Ridge con tope | 0,996 | 0,951 | **0,850** |
| MLP (media de 5 semillas) | 1,014 ± 0,025 | 0,954 ± 0,035 | 0,915 ± 0,015 |
| MLP (promedio de predicciones) | **0,989** | **0,929** | 0,886 |

### Por bloque de orígenes (MASE)

| Bloque | Ridge con tope | MLP (media) | MLP (promedio) |
|---|---|---|---|
| Orígenes de búsqueda (6) | 0,996 | 1,018 | 0,987 |
| Orígenes no usados en la búsqueda (5) | **0,801** | 0,862 | 0,839 |

En los 5 orígenes que la búsqueda no vio, la ventaja del Ridge es mayor. El MLP no se sobreajustó a la búsqueda, pero tampoco gana fuera de ella.

### Por ruta (MASE)

| Ruta | Ridge con tope | MLP (media) | MLP (promedio) | ¿Gana el MLP (media)? |
|---|---|---|---|---|
| Bogotá → Ibagué | 0,743 | **0,642** | 0,620 | sí |
| Bogotá → Girardot | 0,687 | **0,662** | 0,634 | sí |
| Bogotá → Neiva | 0,783 | **0,767** | 0,744 | sí |
| Bogotá → Villavicencio | 1,097 | **0,962** | 0,931 | sí |
| Villavicencio → Bogotá | 1,493 | **1,266** | 1,253 | sí |
| Sogamoso → Duitama | 1,016 | **1,012** | 0,971 | sí (empate) |
| Bogotá → Bucaramanga | **0,747** | 0,843 | 0,815 | no |
| Armenia → Pereira | **0,805** | 0,882 | 0,848 | no |
| Pereira → Armenia | **0,805** | 0,926 | 0,867 | no |
| Barranquilla → Cartagena | **0,871** | 0,985 | 0,962 | no |
| Cartagena → Barranquilla | **0,925** | 0,959 | 0,928 | no |
| Neiva → Bogotá | **0,805** | 0,923 | 0,906 | no |
| Bucaramanga → Bogotá | **0,833** | 0,984 | 0,962 | no |
| Girardot → Bogotá | **0,938** | 1,112 | 1,089 | no |
| Ibagué → Bogotá | **0,981** | 1,056 | 1,032 | no |
| Duitama → Sogamoso | **0,983** | 1,174 | 1,157 | no |

El MLP gana en **6 de 16 rutas**. Solo en **3** de ellas lo superan las 5 semillas por separado.

## 7. P90 (experimento separado)

- **Modelo:** misma arquitectura, pérdida pinball con τ = 0,9 y semilla 0. Se evaluó sobre las mismas 5.256 fechas.

| Horizonte | Cobertura (objetivo 0,90) | Pérdida cuantílica | P90 / pronóstico puntual |
|---|---|---|---|
| 1–7 | 0,887 | 90,7 | 1,33 |
| 8–14 | 0,876 | 75,9 | 1,28 |
| 15–30 | 0,900 | 72,2 | 1,29 |
| **Total** | **0,891** | **77,4** | **1,30** |

- **Calibración:** la cobertura de validación (89,1 %) está cerca del 90 % nominal. No se recalibró, porque cualquier ajuste con estas mismas fechas mezclaría calibración y evaluación.
- **Uso:** el P90 queda en promedio un 30 % por encima del pronóstico puntual. Es directamente usable para el dimensionamiento con un colchón de seguridad.
- **Archivos:** coberturas por ruta en `08_p90_cobertura_por_ruta.csv`; predicciones en `predicciones_p90_validacion.csv.gz`.

## 8. Respuestas

1. **¿El MLP supera al Ridge?** **No en la métrica principal.** MASE 0,947 ± 0,020 frente a 0,907. Ninguna de las 5 semillas lo supera (la mejor obtiene 0,919). El promedio de las 5 semillas (0,920) tampoco. El MLP sí tiene **menor RMSE**: 460,6 frente a 484,8, y 451,6 con el promedio. Comete menos errores muy grandes, y lo logra sin el tope ad hoc que necesita el Ridge.
2. **¿En cuántas rutas?** En 6 de 16 por MASE medio, y en solo 3 de forma robusta (las 5 semillas).
3. **¿Qué horizontes mejoran?** El promedio de las 5 semillas mejora levemente en los días 1–7 (0,989 frente a 0,996) y 8–14 (0,929 frente a 0,951). Empeora en los días 15–30 (0,886 frente a 0,850), que es el grupo con más días. La media por semilla es peor o igual en los tres grupos.
4. **¿Es estable entre semillas?** Moderadamente. La desviación del MASE es 0,020 y el rango va de 0,919 a 0,975. La varianza entre semillas es del mismo orden que la diferencia con el Ridge (0,04).
5. **¿Qué rutas siguen siendo difíciles?**
   - **Villavicencio → Bogotá** (1,27): el choque de oferta de 2023 y los días con casi cero pasajeros. El MLP mejora al Ridge aquí, pero sigue peor que el naive.
   - **Duitama → Sogamoso** (1,17): la ruta más afectada por los duplicados.
   - **Girardot → Bogotá** (1,11) e **Ibagué → Bogotá** (1,06): los regresos de puente, sensibles a qué lunes es festivo.
6. **¿Aporta algo la red o solo agrega complejidad?** Con la evidencia de validación, el MLP **no justifica su complejidad** como pronóstico puntual principal:
   - **Costo:** 94.494 parámetros frente a 23 coeficientes por modelo Ridge, y 62 min de cómputo frente a menos de 15 s.
   - **Precisión:** peor MASE, y sin la interpretabilidad del Ridge.
   - **Sí aporta:**
     - en los corredores radiales de salida desde Bogotá (Ibagué, Girardot, Neiva, Villavicencio), con mejoras de 2 a 15 puntos de MASE;
     - un RMSE menor y estable sin necesidad de tope;
     - un P90 aprendido directamente, con cobertura cercana a la nominal.
   - **Interpretación:** el modelo global parece aprender mejor los picos de salida de fin de semana y de puente que comparten las rutas desde Bogotá. Peor aprende los regresos y las rutas cortas.
   - **Sesgo:** el MLP sobreestima en promedio (+26,6), porque la pérdida de Poisson estima la media. El Ridge subestima (−55,7), porque estima la mediana en escala log.

Es un resultado negativo para la red en la métrica principal y se reporta así.

## 9. Figuras (`resultados/mlp/figuras/`)

| Figura | Contenido |
|---|---|
| `figM1_mase_por_horizonte.png` | MASE por horizonte (1–30) de los 5 modelos, con el rango de las 5 semillas del MLP |
| `figM2_mase_por_ruta.png` | Ridge frente al MLP por ruta (media ± desviación de las semillas) |
| `figM3_real_vs_pronostico.png` | Real frente al Ridge y al promedio del MLP en 2023, con la banda puntual–P90 |
| `figM4_curva_aprendizaje_y_busqueda.png` | Curva de entrenamiento y validación interna con la época de parada temprana (origen 2023-10-31, semilla 0), y resultados de la búsqueda |

## 10. Limitaciones y problemas

1. **Solo CPU:** no hay GPU en Windows nativo y los tiempos por entrenamiento variaron entre 3 y 20 s por la carga del equipo. Una corrida completa tarda unos 1 h. Para una demostración de menos de 2 minutos habrá que usar el modelo guardado o un modo reducido, como pide el enunciado.
2. **Búsqueda pequeña y con una semilla:** con una desviación entre semillas de unos 0,02, la diferencia entre cfg5 y la siguiente configuración (0,06) es moderada pero no concluyente.
3. **Comparación de presupuestos:** el Ridge no tuvo búsqueda (solo 2 inicios) y aun así gana. El MLP no está en desventaja de presupuesto.
4. **Historial:** solo hay 1 o 2 ejemplos de Semana Santa y diciembre, poco para una red de 94.000 parámetros.
5. **Variante sin duplicados:** no se evaluó con el MLP. Queda como sensibilidad si el tiempo lo permite.
6. **P90:** con una sola semilla y sin calibración separada. La cobertura de validación es indicativa y no garantiza la cobertura en la prueba.
7. **Mensajes de TensorFlow:** aparecen avisos de "retracing" y de atributos desconocidos (`use_unbounded_threadpool`). No afectan los resultados.

## 11. Propuesta para cerrar el proyecto (camino más corto)

1. **Congelar los modelos** con lo decidido en validación:
   - **Pronóstico puntual principal:** Ridge 2021-07 con tope.
   - **Red de referencia:** MLP cfg5 con el promedio de las 5 semillas.
   - **Banda de incertidumbre:** P90 del MLP.
   - No se modifica ningún hiperparámetro.
2. **Prueba final, una sola vez:**
   - Origen 2023-12-01; pronóstico del 2023-12-02 al 2023-12-31.
   - Entrenar con todos los datos hasta el 2023-12-01 y evaluar MAE, RMSE, MASE, cobertura y pérdida cuantílica, por ruta y por horizonte.
   - Reportar el resultado sea cual sea.
3. **Análisis operativo de vehículos y conductores**, con los pronósticos de la prueba:
   - **Configuración:** capacidad por clase, ocupación objetivo, tiempo de ciclo por par de ida y vuelta, horas de operación, jornada máxima y descansos según la normativa vigente citada de su fuente oficial, ausentismo y costos.
   - **Fórmulas:** despachos = ⌈demanda / (capacidad × ocupación)⌉; vehículos = ⌈despachos del par / vueltas por vehículo y día⌉; conductores = vehículos × turnos ÷ (1 − ausentismo).
   - **Comparaciones:**
     - pronóstico puntual frente a P90: pasajeros no atendidos y vehículos-día sobrantes, para el mejor baseline y la mejor red;
     - sensibilidad a ±10 % de demanda y al parámetro más influyente;
     - temporada alta de diciembre frente a una semana normal.
