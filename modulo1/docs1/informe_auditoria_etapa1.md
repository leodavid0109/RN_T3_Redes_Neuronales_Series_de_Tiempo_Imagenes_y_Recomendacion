# Etapa 1 — Informe de auditoría de datos (Módulo 1)

Fuente auditada: `data/raw/Operación_de_pasajeros_y_despacho_de_vehículos_en_la_modalidad_de_transporte_de_pasajeros_por_carretera_20261126.csv` (Superintendencia de Transporte, datos.gov.co, descargado el 2026-11-26) y `data/raw/DIVIPOLA-_Códigos_municipios_20261126.csv`.

Todas las cifras provienen de `resultados/auditoria/` y se regeneran con `python run.py etapa1` (desde `modulo1/`). El informe automático con todas las tablas es `resultados/auditoria/reporte_auditoria.md`. Este documento las interpreta.

Convención: **Hecho** = verificado en los datos. **Observación** = patrón derivado de los datos. **Hipótesis** = explicación posible, aún sin comprobar. **Decisión** = requiere aprobación.

---

## 1. Resumen ejecutivo

1. **El archivo está íntegro.** 49.202.812 filas y 10 columnas; 0 líneas malformadas; 0 celdas vacías; todos los valores de DESPACHOS y PASAJEROS son enteros no negativos; todas las horas están entre 00 y 23; todas las fechas siguen un único formato.
2. **El 19,21 % de las filas son copias exactas de otra fila** (9.452.088 filas, 13,87 % de los pasajeros). La prueba de "carga repetida" no encontró ningún día de una terminal con todas sus filas duplicadas en pares. El patrón es compatible con varios vehículos que salen en la misma hora con el mismo conteo, pero los datos no permiten demostrarlo (no hay placa ni minuto).
3. **La cobertura temporal tiene tres tramos útiles y dos huecos grandes.** 2021-01-01 a 2023-12-31 (1.095 días, 0 días incompletos), 2025-01-01 a 2025-11-29 y 2026-01-01 a 2026-03-30 (con dos días anómalos: 31 de enero y 28 de febrero). 2024 completo y diciembre de 2025 tienen captura muy baja (1 a 2 terminales la mayor parte de 2024). La ventana aprobada (2021–2023) es la más limpia del dataset.
4. **La Semana Santa de 2026 no es utilizable**: del 31 de marzo al 5 de abril de 2026 reportan entre 18 y 35 terminales, frente a unas 46 habituales.
5. **Los códigos de origen son 100 % válidos en DIVIPOLA; los de destino, 99,95 %.** Los únicos no encontrados son 77101–77106 (24.364 filas, solo desde Cúcuta en 2025, fuera de la ventana principal). Ningún código es de departamento: la descripción del diccionario para MUNICIPIO_DESTINO_RUTA no corresponde a los datos.
6. **Hay rutas cuyo código de destino es geográficamente inconsistente.** Cali → 47570 (Puebloviejo, Magdalena; 878 km) tiene 331,6 despachos por día, 7,6 pasajeros por despacho, solo servicio básico y ninguna terminal intermedia que la registre; su perfil se parece al de Cali → Yumbo (14 km), no al de Cali → Bogotá (301 km). El patrón se repite en 14 rutas largas desde Cali que suman el 25,3 % de los pasajeros ORIGEN de Cali. El destino real no se puede determinar con estos archivos.
7. **ORIGEN y TRANSITO describen cosas distintas.** En ORIGEN el municipio de origen coincide con el de la terminal en el 98,8 % de las filas; en TRANSITO, solo en el 21,1 %. Sumar despachos de ambos tipos contaría varias veces el mismo vehículo.
8. **Algunos días con poca actividad son demanda real, no fallas de captura.** Los 4 Viernes Santos, el 25 de diciembre y el 1 de enero tienen menos de la mitad de las filas habituales, pero con todas las terminales reportando y un perfil horario normal.

---

## 2. Procedimiento y por qué

| Paso | Qué se hizo | Por qué |
|---|---|---|
| Conteo de líneas | Se cuentan los saltos de línea en binario (6 s) | Para comprobar que pandas leyó todas las filas: 49.202.813 líneas = 49.202.812 filas + encabezado |
| Lectura por bloques | `read_csv(dtype=str, keep_default_na=False, chunksize=2.000.000, on_bad_lines="warn")` | Como texto, el archivo ocuparía ≈ 28,3 GB en memoria. `dtype=str` conserva los ceros iniciales; `keep_default_na=False` impide que pandas convierta textos como "NA" en faltantes sin avisar; las líneas malformadas se registran en lugar de descartarse en silencio |
| Codificación sin pérdida | Cada columna de texto se reemplaza por un entero que apunta a un catálogo de valores únicos | 49 M filas caben en 0,98 GB y se recupera el texto original exacto. Se guarda en `data/interim/` (ignorado por Git) para no releer los 5 GB |
| Estadísticas exactas | Media, desviación y percentiles calculados desde la tabla de frecuencias completa | No hay muestreo: las cifras son exactas para las 49 M filas |
| Duplicados exactos | Las 10 columnas se combinan en un único entero (base mixta) y se cuentan repeticiones | Es exacto, sin el riesgo de colisión de un hash |
| Distancias | Línea recta entre las coordenadas DIVIPOLA de origen y destino | Sirve como evidencia objetiva para detectar rutas geográficamente inconsistentes |

Nada se elimina, corrige ni imputa. El CSV original solo se abre en modo lectura.

---

## 3. Hallazgos por sección

### 3.1 Inspección (`01_columnas.csv`)

- **Hecho:** 10 columnas, 49.202.812 filas, 0 faltantes, 0 espacios sobrantes, 0 líneas malformadas.
- **Hecho:** si se lee sin indicar tipos, pandas infiere `int64` para MUNICIPIO_ORIGEN_RUTA, MUNICIPIO_DESTINO_RUTA y HORA_DESPACHO; eso convierte `05001` (Medellín) en `5001`. Los códigos deben leerse siempre como texto.
- **Hecho:** valores únicos: TERMINAL 52, CLASE_VEHICULO 6, NIVEL_SERVICIO 3, origen 369, destino 839, fechas 2.074, horas 24, TIPO_DESPACHO 2, DESPACHOS 20, PASAJEROS 264.
- **Hecho:** memoria estimada: 28,3 GB como texto; 0,84 GB con tipos recomendados (categorías e `int16`).

### 3.2 Variables numéricas (`02_*.csv`)

| | mín | máx | media | mediana | desv. | p90 | p99 | p99,9 | ceros |
|---|---|---|---|---|---|---|---|---|---|
| DESPACHOS | 1 | 20 | 1,033 | 1 | 0,229 | 1 | 2 | 4 | 0 |
| PASAJEROS | 0 | 640 | 8,546 | 7 | 8,501 | 19 | 39 | 56 | 6.576.784 (13,37 %) |

- **Hecho:** no hay negativos. El 97,3 % de las filas tiene DESPACHOS = 1.
- **Observación:** los valores grandes de PASAJEROS (hasta 640) aparecen en filas con varios despachos. **Por despacho**, el máximo es 70 (BUS), 36 (BUSETA), 23 (MICROBUS), 12 (CAMIONETA y CAMPERO) y 10 (AUTOMOVIL). Las 30 filas con más pasajeros por despacho están en `02_extremos_pasajeros_por_despacho.csv`; casi todas son buses de 70 pasajeros, muchas de Ipiales → Cali en PREFERENCIAL DE LUJO.
- **Observación:** la distribución de PASAJEROS tiene picos en 8 (4,55 M filas, el valor positivo más frecuente), 19 y 40. En MICROBUS, el p99 y el p99,9 valen 19.
- **Hipótesis:** esos picos corresponden a vehículos que salen llenos (capacidad de la clase). No se puede confirmar sin una fuente de capacidades por clase.
- **Valores extremos:** con la regla de Tukey (Q3 + 3·IQR = 39), 476.277 filas quedan por encima. No se marcan como error: la regla no considera la clase ni el número de despachos.

### 3.3 Duplicados (`03_*.csv`)

**Hechos**

- 9.452.088 filas excedentes (19,21 %) en 5.229.454 grupos; un grupo llega a 79 filas idénticas (Pereira → Santa Rosa de Cabal, BUSETA, 0 pasajeros, 2022-05-31, hora 09).
- Contienen 58.317.646 pasajeros (13,87 %) y 9.584.710 despachos.
- Tasa de filas excedentes: 35,04 % si PASAJEROS = 0; 16,77 % si PASAJEROS > 0. Es alta en 8 pasajeros (27,6 %) y en 19 (30,9 %).
- Por hora: 5,7–6,8 % entre las 00 y las 03; 20–23 % entre las 06 y las 17.
- Por terminal: desde 0,08 % (Quibdó) hasta 38,5 % (Santa Marta).
- Por mes: 17–23 % en todos los meses de 2021–2023 y 2025–2026; menos del 6 % en 2024, cuando hay muy pocas filas.
- **Subconjunto sin DESPACHOS ni PASAJEROS** (misma terminal, clase, nivel, ruta, fecha, hora y tipo): 9.163.569 grupos tienen 2 o más filas. En 7.350.628 de ellos los pasajeros varían entre filas. De los 5.229.454 grupos duplicados exactos, 3.416.513 (65 %) conviven con otras filas distintas en ese mismo grupo.
- **Subconjunto terminal-ruta-fecha-hora:** hasta 417 filas en una sola combinación.
- **Prueba de carga repetida:** si un día de una terminal se hubiera cargado dos veces, todas sus filas tendrían un gemelo exacto. De 74.696 días-terminal con 20 o más filas, **0** cumplen esa condición y 476 tienen 50 % o más de filas excedentes. La mediana es 13,8 % por día-terminal.

**Interpretación**

- **Observación:** los duplicados se concentran donde hay muchas salidas por hora (horas pico, rutas suburbanas frecuentes) y en conteos típicos (0, o vehículo lleno). Es lo esperable si cada fila es una salida de un vehículo y la fuente no registra placa ni minuto.
- **Hipótesis H1 (se mantiene):** los duplicados son despachos legítimos. La evidencia la apoya, pero **no la demuestra**: los datos no permiten descartar duplicaciones parciales.
- **Limitación:** sin identificador de vehículo, minuto de salida o número de planilla, es imposible distinguir dos buses iguales de una fila copiada.

### 3.4 Fechas y horas (`04_*.csv`, `08_cobertura_diaria.csv`, `08_periodos_no_normales.csv`)

- **Hecho:** formato único `AAAA Mmm DD 12:00:00 AM`; la hora siempre es 12:00:00 AM y la hora real está en HORA_DESPACHO. El diccionario dice `DD/MM/YYYY`.
- **Hecho:** 3 filas tienen fechas posteriores a la descarga: 2202-02-20, 2222-09-02 y 6202-04-13. Las tres son Buenaventura → Cali, ORIGEN, y suman 26 pasajeros. No se corrigen.
- **Hecho:** rango válido del 2019-08-04 al 2026-04-07; 2.439 días calendario, 2.071 con registros, 368 sin ningún registro.
- **Hecho:** horas 00–23 sin valores inválidos; 0 faltantes en fecha y hora.

**Clasificación de días** (umbrales configurables en `configs/auditoria.json`):

| Estado | Criterio | Días |
|---|---|---|
| normal | — | 1.504 |
| sin_registros | 0 filas | 368 |
| captura_muy_baja | filas < 10 % de la mediana global de días con registros | 547 |
| incompleto_captura | filas < 0,5 × mediana móvil de 29 días **y** (terminales < 0,8 × su mediana **o** % de filas desde las 18 h < 0,5 × su mediana) | 5 |
| atipico_bajo | filas < 0,5 × mediana móvil, **sin** evidencia de captura parcial | 13 |
| terminales_faltantes | volumen normal, pero terminales < 0,8 × su mediana | 2 |

**Periodos no normales** (rachas):

| Periodo | Días | Qué pasa |
|---|---|---|
| 2019-08-04 a 2020-12-31 | 516 | Casi sin datos; en diciembre de 2020 se llega a 38 terminales |
| 2024-01-01 a 2024-12-31 | 366 | Enero sin filas; de febrero a octubre, 1 o 2 terminales (≈ 450 pasajeros/día); diciembre ≈ 1.500 filas/día |
| 2025-11-30 a 2025-12-31 | 32 | Captura muy baja (≈ 1.000 pasajeros/día) |
| 2026-02-28 | 1 | 2.479 filas |
| 2026-03-31 a 2026-04-05 | 6 | Solo 18–35 terminales reportando |
| 2026-04-07 | 1 | Último día; sin filas después de las 18 h |

**Días atípicos bajos** (`08_dias_baja_actividad.csv`):

- **Hecho:** 2021-04-02, 2022-04-15, 2023-04-07 y 2025-04-18 son Viernes Santo; 2021-12-25, 2023-12-25, 2022-01-01 y 2023-01-01 son Navidad y Año Nuevo. En todos reportan 44–48 terminales (de una mediana de 47–51) y el porcentaje de filas desde las 18 h es igual o mayor al habitual.
- **Observación:** son caídas reales de actividad por calendario, no fallas de captura, y por eso no se marcan como incompletos.
- **Hipótesis:** 2021-05-02, 2021-05-05 y 2021-05-06 coinciden con el Paro Nacional de 2021. Requiere fuente primaria.
- **Pendiente:** 2025-10-31 y 2026-01-31 no tienen explicación clara con estos datos.

**Ventana principal 2021–2023:** 1.085 días normales y 10 atípicos bajos (calendario y mayo de 2021), **0** días sin registros o incompletos.

**Día de la semana** (pasajeros medios por día, solo días normales, todas las rutas): sábado 305.617, viernes 303.387, lunes 284.955, martes 266.983, domingo 261.199, jueves 260.654, miércoles 256.180. Es una primera evidencia para la hipótesis de estacionalidad semanal; hay que verificarla ruta por ruta.

### 3.5 Geografía y DIVIPOLA (`05_*.csv`)

- **Hecho (DIVIPOLA):**
  - 1.122 códigos de 5 dígitos, únicos; 33 departamentos.
  - El prefijo del código municipal coincide siempre con el departamento; no faltan coordenadas.
  - 66 nombres de municipio se repiten en varios departamentos, así que el cruce debe hacerse por código, no por nombre.
- **Hecho (origen):** 369 de 369 códigos son municipios válidos (100 % de las filas).
- **Hecho (destino):**
  - 833 de 839 códigos son válidos (99,95 % de las filas).
  - Ningún código tiene formato incorrecto y ninguno coincide con un código de departamento de 2 dígitos.
- **Hecho (771xx):**
  - Los códigos 77101–77106 no existen en DIVIPOLA, y tampoco existe el departamento 77.
  - Suman 24.364 filas y 162.054 pasajeros, todos de la terminal de Cúcuta, ORIGEN, con origen 54001, entre el 2025-01-01 y el 2025-09-29.
  - Son mayoritariamente AUTOMOVIL (77104, 77105, 77106) y BUS (77101, 77103).
  - **Estado: pendiente de investigación.** No hay información en los archivos que permita asignarles un lugar. Están fuera de la ventana 2021–2023.
- **Hecho (terminal → municipio):**
  - Se infirió por coincidencia del nombre de la terminal con el nombre DIVIPOLA de uno de sus orígenes (`05_terminal_municipio.csv`).
  - Quedan confirmadas 51 de 52. **T.T. de Socorro** queda sin confirmar porque hay 2 candidatos.
- **Hecho (ORIGEN con origen ≠ municipio de la terminal)** (`06_origen_distinto_a_terminal.csv`):

  | Terminal | Filas | Orígenes registrados |
  |---|---|---|
  | Villagarzón | 186.479 | Puerto Asís, Puerto Guzmán, Valle del Guamuez, Orito y La Estrella (Antioquia, 579 km) |
  | Espinal | 96.946 | Purificación, Ortega y otros de Tolima; Cumaribo (Vichada, 565 km) |
  | Melgar | 29.994 | — |
  | Garzón | 16.988 | — |
  | Buga | 15.718 | Melgar, Tolima, 187 km |

  - **Hipótesis:** algunas terminales registran como ORIGEN a vehículos que inician ruta en municipios cercanos. Los casos a más de 500 km son inconsistentes.

### 3.6 Tipo de despacho (`06_*.csv`)

| | Filas | Despachos | Pasajeros | % filas con 0 | Pasajeros/despacho | % origen = municipio de la terminal |
|---|---|---|---|---|---|---|
| ORIGEN | 39.124.098 | 40.536.104 | 334.120.793 | 11,28 | 8,24 | 98,8 |
| TRANSITO | 10.078.714 | 10.302.996 | 86.373.986 | 21,45 | 8,38 | 21,07 |

- **Hecho:** no hay valores distintos de ORIGEN y TRANSITO.
- **Hecho:** en TRANSITO, el origen coincide con la terminal sobre todo en Bogotá Sur (1.063.524 filas, el 93,9 % de esa terminal) y Bogotá Norte (905.836 filas).
- **Hipótesis:** son vehículos que salen de otra terminal de Bogotá y recogen pasajeros en Sur o Norte.
- **Hecho:** 920 rutas O-D tienen registros de ambos tipos. Ejemplo, Bogotá → Cali:

  | | Pasajeros | Despachos |
  |---|---|---|
  | ORIGEN | 1.832.600 | 90.103 |
  | TRANSITO | 3.619.433 | — |
  | Total de la ruta (14 terminales en total) | 5.452.033 | 414.467 |
- **Hecho:** hay rutas que **solo** existen como TRANSITO (`07_rutas_solo_transito_top.csv`):
  - Malambo → Tumaco: 899.335 pasajeros, solo en la terminal de Garzón, 1.098 km.
  - Cartago → Manizales: 721.886 pasajeros, solo en la terminal de Pereira.
- **Implicaciones** (sin cambiar la variable objetivo aprobada):
  - **Pasajeros:** según el diccionario, cada terminal reporta quienes abordan en ella. Sumar ORIGEN y TRANSITO cuenta abordajes en distintos puntos, no personas duplicadas.
  - **Despachos:** sumar DESPACHOS de ambos tipos cuenta el mismo vehículo en cada terminal donde para. Con esa suma, la flota quedaría sobrestimada.
  - **Variable objetivo:** la variable ORIGEN subestima la ocupación real de los vehículos que recogen en tránsito. Es una limitación para el dimensionamiento.

### 3.7 Rutas (`07_*.csv`)

- **Hecho:** número de rutas según la definición:

  | Definición | Rutas |
  |---|---|
  | Pares O-D (todas las filas) | 3.614 |
  | Terminal-origen-destino | 5.869 |
  | O-D por tipo | 4.534 |
  | O-D con despachos ORIGEN | 1.995 |

- **Hecho:** 112, 355 y 562 rutas concentran el 50 %, 80 % y 90 % de los pasajeros ORIGEN.
- **Hecho:** de las rutas ORIGEN, 851 tienen el sentido inverso en algún tipo y 572 lo tienen con despachos ORIGEN.

**Historial en la ventana 2021–2023** (días con registro):

| Días | 0–30 | 31–180 | 181–365 | 366–730 | 731–1000 | 1001–1050 | 1051–1095 |
|---|---|---|---|---|---|---|---|
| Rutas | 408 | 138 | 90 | 145 | 252 | 184 | 778 |

- **Hecho:** 853 rutas tienen registros en el 95 % o más de los días de la ventana. 729 rutas tienen 365 o más días y están partidas en más de un tramo (huecos de más de 7 días).
- **Hecho:** las 20 rutas con más pasajeros tienen registros en el 96,5–100 % de los días de la ventana principal.
- **Observación (ceros observados prolongados):** Bogotá → Sibaté tiene 243 días de la ventana con filas, pero 0 pasajeros. Apartadó → Turbo tiene 62 y Apartadó → Chigorodó 66. Son días con registro y suma cero, no días sin registro.

**Caso Cali → 47570** (`07_caso_*.csv`, `07_rutas_largas_y_homonimos.csv`)

| Ruta desde Cali | km | Despachos/día | Pasajeros/despacho | Terminales que la reportan |
|---|---|---|---|---|
| → 47570 Puebloviejo (Magdalena) | 878 | 331,6 | 7,6 | 1 (solo Cali) |
| → Yumbo | 14 | 247,1 | 6,5 | 1 |
| → Jamundí | 17 | 178,6 | 6,9 | 1 |
| → Bogotá | 301 | 58,5 | 20,2 | 13 |
| → Ipiales | 314 | 50,1 | 23,5 | 4 |
| → Medellín | 332 | 31,8 | 19,7 | 7 |

- **Hecho:** Cali → 47570 suma 491.219 filas y 3.796.646 pasajeros ORIGEN, todas de nivel BASICO, entre el 2020-12-31 y el 2026-04-07. Sus 16.954 filas TRANSITO también se registran en la terminal de Cali y en ninguna otra.
- **Hecho:** desde Buga también hay una ruta a 47570: 163.918 pasajeros y 52 despachos por día.
- **Observación:** el perfil de Cali → 47570 corresponde a una ruta corta de alta frecuencia y no a un viaje de 878 km. Una ruta larga real deja rastro en terminales intermedias (Cali → Medellín aparece en Tulúa, Buga y Pereira).
- **Hecho:** DIVIPOLA no tiene ningún otro municipio llamado Puebloviejo, así que no hay homónimo que sugiera un destino alternativo.
- **Estado: pendiente de investigación.** Hay una probable codificación errónea del destino, pero el municipio real no se puede determinar. No se asigna ninguna equivalencia.

**Patrón general.** Se marcan como "sin rastro intermedio" las rutas a más de 300 km que solo reporta una terminal:

- **Hecho:** hay 96 rutas así, con 11.174.128 pasajeros ORIGEN (3,3 % del total).
- **Hecho:** por origen (`07_rutas_largas_sin_rastro_por_origen.csv`):

  | Origen | Rutas | Pasajeros ORIGEN | % de los pasajeros ORIGEN de ese origen |
  |---|---|---|---|
  | Cali | 14 | 9.040.407 | 25,3 % |
  | Neiva | 5 | 460.075 | 5,5 % |
  | Garzón | 10 | 386.606 | 52,8 % |
  | Cumaribo | 3 | 183.607 | 100 % |

- **Hecho:** 8 rutas largas tienen un homónimo DIVIPOLA a menos de 100 km del origen. Ejemplo: Cali → 08141 Candelaria (Atlántico, 804 km), cuando existe 76130 Candelaria (Valle del Cauca) a 19,4 km de Cali. Además, Cali → 76130 también aparece en los datos, con 1.303.700 pasajeros.
- **Hipótesis:** algunos destinos se codificaron eligiendo mal entre municipios homónimos o con nombres parecidos. Es una pista, no una prueba; no se reasigna nada.

### 3.8 Cobertura temporal (`08_*.csv`)

Definiciones aplicadas por ruta (despachos ORIGEN), en `07_rutas_od_origen.csv`:

| Categoría | Definición | ¿Qué valor tendría en la serie? |
|---|---|---|
| Demanda observada > 0 | Hay filas y la suma de pasajeros es mayor que 0 | El valor observado |
| **Cero observado** | Hay filas y la suma es 0 | 0 observado; se debe revisar si es prolongado |
| **Ausencia de registros** | No hay filas de la ruta, pero alguna de sus terminales reportó ese día | Ambiguo: puede ser falta de servicio o un registro omitido. No es 0 automático |
| **Falta de cobertura** | Ninguna terminal de la ruta reportó ese día | Faltante |
| **Periodo incompleto** | El día está marcado a nivel de todo el dataset como sin registros, captura muy baja o incompleto | Faltante |

- **Hecho:** en la ventana principal no hay días de periodo incompleto, y las 20 rutas principales tienen 0–31 días de ausencia de registros y 0–12 días sin cobertura.
- **Hecho:** la ventana 2025-01-01 a 2026-04-07 tiene 38 días de periodo incompleto a nivel de dataset (los mismos para todas las rutas). En las 20 rutas principales hay además entre 20 y 36 días sin cobertura de terminal.
- **Hecho (terminales):**
  - Quibdó solo reporta 25 días (noviembre de 2020).
  - Algunas terminales empiezan dentro de la ventana: Cartagena Norte desde el 2022-11-21, Yarumal desde el 2022-06-17 y Planeta Rica desde el 2022-04-01.
  - Pamplona reporta 485 de 1.095 días de la ventana y Popayán 964.
  - Las demás terminales reportan entre 1.054 y 1.095 días.

---

## 4. Registro de anomalías

| ID | Anomalía | Magnitud | Evidencia (archivo) | Estado |
|---|---|---|---|---|
| A01 | Filas duplicadas exactas | 9.452.088 filas (19,21 %); 13,87 % de pasajeros | `03_*.csv` | Hipótesis H1: legítimas; no demostrable |
| A02 | Fechas con año 2202, 2222, 6202 | 3 filas, 26 pasajeros (Buenaventura → Cali) | `04_filas_fecha_no_valida.csv` | Sin corregir |
| A03 | Huecos y captura muy baja: 2019–2020, 2024, 30-nov a 31-dic de 2025 | 368 días sin registros y 547 de captura muy baja | `08_periodos_no_normales.csv` | Confirmado como falta de cobertura |
| A04 | Captura incompleta del 31-mar al 5-abr de 2026 y el 7-abr de 2026 | 7 días; 18–35 terminales | `08_dias_baja_actividad.csv` | Confirmado |
| A05 | Días atípicos bajos por calendario (Viernes Santo, 25-dic, 1-ene) y mayo de 2021 | 13 días | `08_dias_baja_actividad.csv` | Demanda real (calendario); mayo de 2021 como hipótesis |
| A06 | Destinos 77101–77106 fuera de DIVIPOLA | 24.364 filas, 162.054 pasajeros | `05_caso_destinos_771xx*.csv` | Pendiente de investigación |
| A07 | Cali → 47570 con perfil de ruta corta | 3.796.646 pasajeros ORIGEN | `07_caso_*.csv` | Pendiente; excluida de la selección (decisión aprobada) |
| A08 | 96 rutas a más de 300 km sin rastro intermedio | 11.174.128 pasajeros ORIGEN | `07_rutas_largas_*.csv` | Pendiente |
| A09 | ORIGEN con origen distinto a la terminal (Villagarzón, Espinal, Melgar…) | 469.829 filas; 352.142 sin contar Socorro, cuyo municipio no está confirmado (suma de la columna `origen_con_origen_distinto_a_terminal`) | `06_tipo_despacho_por_terminal.csv`, `06_origen_distinto_a_terminal.csv` | Pendiente |
| A10 | TRANSITO con origen igual a la terminal (Bogotá Sur y Norte) | 1.969.360 filas en Bogotá | `06_tipo_despacho_por_terminal.csv` | Hipótesis: tránsito entre terminales de la misma ciudad |
| A11 | Rutas que solo existen en TRANSITO, algunas geográficamente extrañas (Malambo → Tumaco) | p. ej. 899.335 pasajeros | `07_rutas_solo_transito_top.csv` | Pendiente; fuera de la variable objetivo |
| A12 | Ceros observados prolongados (Bogotá → Sibaté, 243 días) | Por ruta | `07_rutas_od_origen.csv` | Revisar en la Etapa 2 |
| A13 | NIVEL_SERVICIO "PREFERENCIAL DE LUJO", que no está en el diccionario | 5.478 filas | `01_columnas.csv` | Discrepancia con el diccionario |
| A14 | CLASE_VEHICULO, TIPO_DESPACHO y FECHA con formato distinto al del diccionario | Todas las filas | `01_columnas.csv` | Discrepancia con el diccionario |
| A15 | MUNICIPIO_DESTINO_RUTA descrito como "código del departamento" | Todas las filas | `05_codigos_destino.csv` | Discrepancia comprobada: son municipios |

---

## 5. Decisiones que requieren aprobación

**D1. Duplicados en las series (A01).**
- (a) Conservar todas las filas. Ventaja: respeta la hipótesis H1 y la decisión ya aprobada. Desventaja: si hubiera duplicación parcial, la demanda quedaría inflada hasta en ≈ 14 %.
- (b) Construir además una variante sin filas excedentes, solo para análisis de sensibilidad. Ventaja: cuantifica el impacto en las rutas seleccionadas. Desventaja: duplica el trabajo de validación.
- **Recomendación:** (a) como serie principal y (b) como sensibilidad en las rutas elegidas.

**D2. Fechas imposibles (A02).**
- (a) Excluirlas de las series y registrarlas. Ventaja: no inventa una fecha. Desventaja: se pierden 3 filas (26 pasajeros).
- (b) Intentar corregirlas (por ejemplo, 2202 → 2022). Desventaja: es una suposición sin evidencia.
- **Recomendación:** (a).

**D3. Cali → 47570 y rutas largas sin rastro (A07, A08).**
- (a) Excluir de la selección solo Cali → 47570. Desventaja: deja pasar casos similares.
- (b) Excluir de la selección todas las rutas marcadas "sin rastro intermedio". Ventaja: criterio objetivo y reproducible. Desventaja: puede excluir alguna ruta larga legítima reportada por una sola terminal.
- (c) Conservarlas como serie de "código reportado", sin interpretación geográfica. Desventaja: el dimensionamiento de flota necesita distancia y tiempo de ciclo reales.
- **Recomendación:** (b) para la selección de rutas del Módulo 1.

**D4. Días atípicos bajos (A05).**
- (a) Tratarlos como demanda real observada. Ventaja: son efectos de calendario que el modelo debe aprender. Desventaja: mayo de 2021 puede ser un evento no repetible.
- (b) Marcarlos como faltantes. Desventaja: se borra información de festivos.
- **Recomendación:** (a), con una variable de calendario y una marca específica para mayo de 2021.

**D5. Ausencia de registros con la terminal activa.**
- (a) Tratarla como faltante. Ventaja: no inventa ceros.
- (b) Tratarla como 0. Desventaja: riesgo de confundir una falla de registro con falta de demanda.
- **Recomendación:** (a) para las rutas de alta frecuencia seleccionadas; revisar caso por caso si aparecen muchos días así.

**D6. Ceros observados prolongados (A12).** Antes de decidir, inspeccionar en la Etapa 2 la serie de Bogotá → Sibaté para ver si los ceros se concentran en un periodo (posible falla de reporte) o están dispersos (posible demanda real nula).

**D7. Temporada alta en prueba.** La Semana Santa de 2026 queda descartada (A04). Dentro de la ventana aprobada, la temporada alta disponible para el conjunto de prueba es el fin de año de 2023 (diciembre es el mes con más pasajeros por día en 2021, 2022 y 2023). Propuesta: que la prueba incluya diciembre de 2023.

**D8. Umbrales de la auditoría.** Los umbrales (0,5 de la mediana móvil, 0,8 de terminales, 10 % de la mediana global, 300 km, 7 días de hueco) son criterios heurísticos y configurables. Los resultados cambian si se modifican; se pide aprobarlos o ajustarlos.

---

## 6. Recomendaciones para la Etapa 2

1. Construir las series diarias desde `data/interim/auditoria_codigos.npz`, sin releer el CSV, usando solo despachos ORIGEN y la ventana 2021–2023.
2. Usar `08_cobertura_diaria.csv` como máscara: `sin_registros`, `captura_muy_baja` e `incompleto_captura` como faltantes; `atipico_bajo` como observación válida con marca.
3. Proponer la selección de 10 a 20 rutas con estos criterios, todos calculables desde `07_rutas_od_origen.csv`:
   - registros en el 95 % o más de los días de la ventana;
   - sentido inverso con despachos ORIGEN;
   - sin códigos desconocidos ni marca "sin rastro intermedio";
   - origen igual al municipio de la terminal;
   - revisión de ceros observados prolongados.
4. Calcular la variante con TRANSITO solo para pasajeros, nunca sumando despachos.
5. Obtener el calendario de festivos de Colombia de una fuente primaria (la Ley 51 de 1983 y los decretos que fijan las fechas) y guardarlo en `data/external/`.
6. Las figuras de la auditoría y de la Etapa 3 requieren **matplotlib**, que no está instalado. Pido autorización para instalarlo al inicio de la Etapa 2 o 3. En esta etapa no se generaron gráficas.

---

## 7. Limitaciones de esta auditoría

- **Duplicados:** su legitimidad no es demostrable con las variables disponibles.
- **Distancias:** son en línea recta entre las coordenadas DIVIPOLA, no distancias por carretera. Sirven para detectar inconsistencias, no para calcular tiempos de ciclo.
- **Terminales:** la correspondencia terminal → municipio es una inferencia por nombre; Socorro queda sin confirmar.
- **Interpretación de anomalías:** las explicaciones de A05 (mayo de 2021), A06, A07, A08, A10 y A11 son hipótesis y deben investigarse con la fuente antes de usarlas como hechos.

## 8. Reproducción

```bat
cd modulo1
.venv\Scripts\activate
python run.py etapa1          :: lectura (~2,5 min) + auditoría (~1,5–2 min)
python run.py auditoria       :: solo auditoría, reutiliza data/interim
python run.py auditoria --set auditoria.distancia_larga_km=500
```

La auditoría usa varios GB de RAM: se midieron unos 5,8 GB durante la ejecución. El equipo de desarrollo tiene 23,7 GB.
