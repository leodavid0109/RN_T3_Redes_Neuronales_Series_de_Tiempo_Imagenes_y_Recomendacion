# Handoff del Módulo 1 para la app web

Para el encargado de la app y el Módulo 3. Todo lo de abajo está dentro de `modulo1/`.

## 0. Decisión que hay que tomar primero

Los modelos neuronales guardados (`.keras`) son **globales y de horizonte fijo de 30 días desde un origen concreto**:
predicen los 30 días siguientes a la fecha con la que se entrenaron, no una fecha cualquiera. Reconstruir sus
entradas (ventana de 56 días, nivel de 28, máscara de faltantes y calendario futuro) es complejo.

**Recomendado (Opción A):** la app NO carga TensorFlow ni reentrena. Lee las **predicciones ya guardadas** y
recalcula flota/conductores al vuelo. Cumple el enunciado ("usar los modelos guardados, sin reentrenar, levantar
con un solo comando, demo < 2 min") y no necesita GPU ni TF.

**Opción B (inferencia en vivo):** cargar el `.keras` y predecir. Solo si el profesor lo exige; obliga a copiar
el preprocesamiento de `src/m1/mlp.py` y `gru.py` en la app. No recomendada.

Lo de abajo asume la Opción A.

## 1. API / página del M1 (qué debe mostrar la app)

Según el enunciado, la sección "Demanda y operación" debe permitir:
- elegir una **ruta** (de las 16, ver punto 4);
- ver el **pronóstico a 30 días con su banda de incertidumbre** (puntual + P90);
- ver la **flota y los conductores** requeridos;
- cambiar al menos **dos parámetros operativos** (p. ej. ocupación objetivo y cuantil usado) y ver cómo cambian.

No hay un servidor API en el M1. La lógica está en funciones de Python que la app puede importar directamente:
- `src/m1/operacion.py` → `parametros(cfg)`, `dimensionar(demanda, sel, p)`, `resumen(op, p)`, `plantilla(op, p)`.
  Con esas funciones, la app recalcula flota/conductores sin tocar los modelos, al cambiar parámetros.
- Las fórmulas están documentadas en `informe_cierre_modulo1.md` §9.8.

## 2. Modelos y datos locales (todo versionado, sin internet)

**Datos que usa la app (ligeros, ya en el repo):**
- Pronósticos de diciembre de 2023 (puntual de todos los modelos, por ruta y día):
  `resultados/prueba/predicciones_prueba.csv.gz`
  columnas: `modelo, semilla, fecha, h, ruta, pred, real, escala, evaluable`
  modelos: `A_naive_estacional`, `B_promedio_4_semanas`, `C_ridge_2021-07_con_tope`,
  `MLP_ensamble_5`, `GRU_ensamble_5` (usar `semilla == -1` para los ensambles y baselines).
- Banda P90: `resultados/prueba/predicciones_p90_prueba.csv.gz`
  columnas: `fecha, h, ruta, real, pred_puntual, pred` (la columna `pred` es el P90).
- Resultados operativos ya calculados: `resultados/operacion/*.csv` (plan diario, escenarios, etc.).
- Catálogo de rutas: `data/processed/rutas_seleccionadas_propuesta.csv` (ver punto 4).

**Modelos entrenados (solo si se elige la Opción B):**
- `models/prueba/mlp_semilla0_origen2023-12-01.keras` (MLP puntual)
- `models/prueba/mlp_p90_semilla0_origen2023-12-01.keras` (MLP P90)
- `models/prueba/gru_semilla0_origen2023-12-01.keras` (GRU)
- `models/mlp/` y `models/gru/`: los de validación (origen 2023-10-31). No usar en la app.
- **Nota:** los `.keras` guardados son de la semilla 0; el ensamble de 5 semillas de las tablas NO está en un
  solo archivo. Por eso, para mostrar el pronóstico "oficial" del informe, usar el CSV de predicciones, no el .keras.

**El CSV original de 5 GB NO se necesita** para la app. Todo lo anterior está versionado.

## 3. Dependencias

- Para la **Opción A** la app solo necesita: `numpy`, `pandas` (y lo que use su framework web: Streamlit, Flask, etc.).
  NO necesita TensorFlow ni matplotlib.
- Para la **Opción B** se añade `tensorflow==2.21.0` y `keras==3.15.1`.
- Versiones exactas del M1 en `modulo1/requirements.txt` (Python 3.12).
- Si la app es un proyecto aparte, que fije al menos `numpy==2.5.5` y `pandas==3.1.1` para leer los `.csv.gz` igual.

## 4. Catálogo de rutas (16 series = 8 pares, ambos sentidos)

Fuente: `data/processed/rutas_seleccionadas_propuesta.csv`. Leer `origen` y `destino` como **texto** (tienen
ceros iniciales). La clave de ruta en los CSV de predicciones es `origen-destino` (p. ej. `11001-50001`).

| par | ruta (clave) | origen → destino | km |
|---|---|---|---|
| 1 | `11001-50001` / `50001-11001` | Bogotá ↔ Villavicencio | 79 |
| 2 | `11001-73001` / `73001-11001` | Bogotá ↔ Ibagué | 123 |
| 3 | `11001-25307` / `25307-11001` | Bogotá ↔ Girardot | 85 |
| 4 | `11001-41001` / `41001-11001` | Bogotá ↔ Neiva | 231 |
| 5 | `11001-68001` / `68001-11001` | Bogotá ↔ Bucaramanga | 295 |
| 6 | `66001-63001` / `63001-66001` | Pereira ↔ Armenia | 30 |
| 7 | `15238-15759` / `15759-15238` | Duitama ↔ Sogamoso | 16 |
| 8 | `13001-08001` / `08001-13001` | Cartagena ↔ Barranquilla | 99 |

## 5. Controles operativos (lo que el usuario puede mover en la app)

Todos viven en `configs/operacion.json`. La app puede exponer sliders que sobrescriban estos valores y vuelva a
llamar a `operacion.dimensionar(...)`. Los dos obligatorios del enunciado son **ocupación objetivo** y **cuantil**.

| Control | Clave en el JSON | Valor actual | Tipo |
|---|---|---|---|
| Ocupación objetivo | `ocupacion_objetivo.valor` | 0,85 | supuesto |
| Cuantil usado (puntual o P90) | `pronostico_principal` / `cuantil_alto` | Ridge / MLP P90 | — |
| Cuota de mercado | `cuota_mercado.valor` | 0,20 | hipotético |
| Capacidad por clase | `clases_vehiculo.*.capacidad` | 40 / 25 / 16 | supuesto |
| Horas de operación por día | `horas_operacion_dia.valor` | 18 | supuesto |
| Tiempo de recorrido por par | `pares.*.horas_recorrido` | 0,5–8,5 h | supuesto |
| Alistamiento por tramo | `horas_alistamiento_por_tramo.valor` | 0,5 h | supuesto |
| Balance ida/vuelta | `balance_flota.valor` | `max` | supuesto |
| Jornada semanal (conductores) | `conductores.jornada_semanal_horas.valor` | 47 | NORMATIVO (Ley 2101/2021) |
| Ausentismo | `conductores.ausentismo.valor` | 0,05 | hipotético |
| Costos (pasajero / vehículo) | `costos.*` | 60k / 450k COP | hipotético |

El parámetro más influyente en la flota es **horas de operación por día** (y el tiempo de recorrido); conviene
destacarlo en la demo de "modificación en vivo" que pide el profesor.

## Ejemplo mínimo (Opción A, recalcular flota al cambiar un parámetro)

```python
import sys, json; sys.path.insert(0, "modulo1/src")
import pandas as pd
from m1.operacion import parametros, dimensionar, resumen

co = json.load(open("modulo1/configs/operacion.json", encoding="utf-8"))["operacion"]
co["ocupacion_objetivo"]["valor"] = 0.70          # <- lo que mueva el usuario
p = parametros(co)

sel = pd.read_csv("modulo1/data/processed/rutas_seleccionadas_propuesta.csv", dtype={"origen": str, "destino": str})
sel["ruta"] = sel.origen + "-" + sel.destino
P = pd.read_csv("modulo1/resultados/prueba/predicciones_prueba.csv.gz")
dem = P[P.modelo == "C_ridge_2021-07_con_tope"].pivot_table(index="fecha", columns="ruta", values="pred")[sel.ruta.tolist()]
op = dimensionar(dem, sel, p)
print(resumen(op, p))   # flota pico, vehículos-día, conductores
```
