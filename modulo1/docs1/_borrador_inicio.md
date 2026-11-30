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
