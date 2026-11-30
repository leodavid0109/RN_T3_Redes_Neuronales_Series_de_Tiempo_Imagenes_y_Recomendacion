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
| Arquitectura secuencial (LSTM, GRU o Conv1D) | ⟨EST_GRU⟩ | `src/m1/gru.py`, `resultados/gru/` | ⟨ACC_GRU⟩ |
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
