# Módulo 1 — Pronóstico de demanda y planeación de la operación

Estado: cierre técnico. Hay baselines, un MLP global y una GRU global evaluados con validación de origen rodante. La prueba de diciembre de 2023 se evaluó **una sola vez** con los modelos congelados. También está el análisis operativo de flota y conductores. El informe de cierre es `informe_cierre_modulo1.md`, y su sección 14 lista qué falta.

## Ejecución

Desde `modulo1/`, con el entorno activado (`.venv\Scripts\activate`):

| Comando | Qué hace | Tiempo aprox. (CPU) |
|---|---|---|
| `python run.py demo` | **Demostración**: figuras + análisis operativo con los pronósticos guardados | < 1 min |
| `python run.py demo --set operacion.ocupacion_objetivo.valor=0.7` | Demostración cambiando un parámetro operativo | < 1 min |
| `python run.py operacion` | Despachos, flota, conductores, escenarios y sensibilidad (`configs/operacion.json`) | ~10 s |
| `python run.py figuras` | Descomposición de una ruta y diagramas de arquitectura | ~5 s |
| `python run.py baselines` | Calendario y baselines (naive, promedio 4 semanas, Ridge) en validación | ~15 s |
| `python run.py mlp` | MLP: búsqueda (8 configuraciones) + 5 semillas + P90 en validación | ~1 h |
| `python run.py gru` | GRU: búsqueda (2 configuraciones) + semillas en validación (requiere `mlp`) | ~1–2 h |
| `python run.py gru --set gru.modo=benchmark` | Un solo entrenamiento GRU para medir el costo | ~1 min |
| `python run.py prueba` | Evaluación **única** del test (2023-12-02 a 2023-12-31) con los modelos congelados | ~18 min |
| `python run.py semillas` | Semillas 5–29 por red en el test (solo dispersión; reanudable) | ~50 min |
| `python tools\armar_informe.py` | Reconstruye `informe_cierre_modulo1.md` desde `docs1/_borrador_*.md` | < 1 s |
| `python run.py eda`, `series`, `seleccion`, `etapa1` | Etapas 1–3 (la auditoría vuelve a leer el CSV de 5 GB: ~5 min) | — |

`python run.py prueba` se niega a correr de nuevo si existe `resultados/prueba/PRUEBA_EJECUTADA.json`. Así no se "reevalúa" el test por accidente. Para reproducirlo a propósito, use `--set prueba.permitir_reejecucion=true`. Las semillas están fijas y `enable_op_determinism` está activo, pero en CPU las cifras de las redes pueden variar en el tercer decimal entre corridas: la búsqueda de la GRU dio 0,9993 y luego 0,9918. Los baselines y el Ridge son exactos.

`python run.py semillas` entrena las semillas 5–29 de MLP y GRU en el origen de prueba, solo para reportar la dispersión con 30 semillas. Es reanudable: guarda cada semilla al terminarla.

Cualquier parámetro se cambia sin editar código: `--set seccion.clave=valor`. Por ejemplo, `--set gru.semillas=[0,1,2]` o `--set operacion.cuota_mercado.valor=0.3`.

## Configuración

| Archivo | Contenido |
|---|---|
| `configs/auditoria.json`, `series.json`, `seleccion.json`, `eda.json` | Datos, auditoría, series y rutas |
| `configs/baselines.json` | Calendario, orígenes de validación, Ridge (alpha, tope) |
| `configs/mlp.json` | Ventana, nivel, búsqueda del MLP, semillas, P90 |
| `configs/gru.json` | Búsqueda y semillas de la GRU (reutiliza la preparación de `mlp.json`) |
| `configs/prueba.json` | Origen de la prueba, configuraciones congeladas, semillas extra (dispersión con 30) |
| `configs/operacion.json` | Parámetros operativos. Cada uno está marcado como VERIFICABLE, NORMATIVO, SUPUESTO o HIPOTETICO |

## Salidas

| Carpeta | Contenido |
|---|---|
| `resultados/baselines/`, `mlp/`, `gru/` | Validación: métricas, predicciones, figuras y reportes automáticos |
| `resultados/prueba/` | Test: métricas globales, por ruta, por horizonte y por tipo de día; P90; 30 semillas; figuras T1–T4 |
| `resultados/operacion/` | Plan diario, escenarios, sensibilidad, valor del pronóstico, temporada alta; figuras O1–O3 |
| `figuras/` | Descomposición (D1) y arquitecturas (A1) |
| `models/mlp/`, `models/gru/` | Modelos de referencia de validación (semilla 0, origen 2023-10-31) |
| `models/prueba/` | Modelos entrenados con datos hasta el 2023-12-01 (MLP, MLP-P90, GRU; semilla 0) |
| `docs1/` | Diccionario de variables e informes de las etapas 1–5 |

## Datos

1. **Operación de pasajeros y despacho de vehículos en la modalidad de transporte de pasajeros por carretera** (Superintendencia de Transporte, datos.gov.co). Archivo esperado: `data/raw/Operación_de_pasajeros_y_despacho_de_vehículos_en_la_modalidad_de_transporte_de_pasajeros_por_carretera_20261126.csv` (~5 GB, descargado el 2026-11-26). **No se versiona.** Solo lo necesitan las etapas 1–2.
2. **DIVIPOLA**, códigos de municipios (DANE, exportado desde datos.gov.co): `data/raw/DIVIPOLA-_Códigos_municipios_20261126.csv`. Sí se versiona.
3. **Datos procesados** (`data/processed/`, ~16 MB, versionados): bastan para correr las etapas 3–8 sin el CSV original ni internet.
4. **Calendario** (`data/external/calendario_colombia.csv`): generado por `src/m1/calendario.py` a partir de la Ley 51 de 1983.

`data/interim/` (~940 MB) se regenera desde el CSV y no se versiona.

## Entorno

Requiere Python 3.12, porque TensorFlow 2.21.0 no publica ruedas para Python 3.14 en Windows. Todo corre en CPU.

```bat
cd modulo1
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Semillas: 0–4 para los ensambles y 5–29 solo para medir la dispersión en la prueba. Además, `enable_op_determinism` está activado.
