# Selección de rutas para el experimento (Módulo 1)

Se reproduce con `python run.py etapa2`, que reconstruye las series con las decisiones aplicadas y evalúa la selección, o con `python run.py seleccion`, que solo hace la evaluación. Configuración: `configs/series.json` y `configs/seleccion.json`. Salidas: `resultados/seleccion/` y `data/processed/rutas_seleccionadas_propuesta.csv`. El reporte automático es `resultados/seleccion/reporte_seleccion.md`.

## 1. Decisiones aplicadas

| ID | Decisión | Implementación |
|---|---|---|
| N1 | Excluir Bogotá → Sibaté (11001-25740) y Bogotá → Villapinzón (11001-25873) por cambios anómalos de registro | Las dos rutas están en `rutas_excluidas_por_decision` de `configs/series.json` con su motivo, y su estado es `excluida_por_decision`. Sus datos siguen en los archivos de series |
| N2 | Excluir las 5 rutas anómalas desde Cali | 76001-47570, 76001-70713, 76001-15518, 76001-70110 y 76001-08141 quedan en la misma lista y con el mismo estado. No se eliminó ningún dato |
| N3 | Duplicados: escenario principal con todas las filas; la variante sin duplicados solo para sensibilidad | El impacto de los duplicados se reporta, pero no interviene en ningún criterio de selección |
| N4 | Criterios: ≥ 95 % de días observados, racha de faltantes ≤ 7 y 30/30 días en diciembre de 2023. Ceros y rachas de ceros solo para revisión. Se mantiene la alerta del 80 % | `criterios_cobertura` en `configs/series.json`. Los ceros pasaron a la columna `revisar_ceros`, que no excluye. La alerta del 80 % sí excluye, porque indica una anomalía de registro |
| N5 | Evaluar 8 pares provisionales sin forzar su inclusión | La lista está en `configs/seleccion.json`. Cada sentido se evalúa por separado, y un par solo se selecciona si sus dos sentidos cumplen |

**Efecto de N4 sobre la Etapa 2.** Al dejar de excluir por ceros, cambian los conteos generales de candidatas:

| | Antes | Ahora |
|---|---|---|
| Candidatas | 392 | 415 |
| Rutas en el panel denso | 394 | 419 |
| Candidatas con alerta de régimen de ceros | 3 | 19 |

Las nuevas candidatas con alerta son rutas que antes se excluían por sus ceros. Ninguna de ellas está en la lista evaluada.

## 2. Reglas para evitar fuga de información

- **Separación de datos:** las estadísticas de **demanda** (pasajeros, despachos, ceros, duplicados y volumen de filas) se calculan solo con días **anteriores** al periodo de prueba, del 2021-01-01 al 2023-12-01. Una validación automática comprueba que el último día usado sea el 2023-12-01.
- **Uso del periodo de prueba:** del 2 al 31 de diciembre de 2023 solo se cuenta cuántos días tienen registros (cobertura e integridad). No se miró ningún valor de pasajeros de ese periodo.
- **Origen del pronóstico:** 2023-12-01. Los modelos deberán entrenarse solo con datos hasta esa fecha. Diciembre de 2023 no podrá usarse para ajustar hiperparámetros, seleccionar variables ni elegir modelos.

## 3. Verificación de códigos DIVIPOLA (`01_codigos_divipola.csv`)

| Municipio | Código | Departamento |
|---|---|---|
| Bogotá, D.C. | 11001 | Bogotá, D.C. |
| Villavicencio | 50001 | Meta |
| Ibagué | 73001 | Tolima |
| Girardot | 25307 | Cundinamarca |
| Neiva | 41001 | Huila |
| Bucaramanga | 68001 | Santander |
| Pereira | 66001 | Risaralda |
| Armenia | 63001 | Quindío |
| Duitama | 15238 | Boyacá |
| Sogamoso | 15759 | Boyacá |
| Cartagena de Indias | 13001 | Bolívar |
| Barranquilla | 08001 | Atlántico |

- **Hecho:** los 12 códigos tienen 5 dígitos y su nombre en DIVIPOLA coincide con el esperado.
- **Hecho:** tres nombres tienen homónimos en DIVIPOLA, y todos se identifican sin ambigüedad por el código:
  - Girardot (25307) frente a Girardota (05308, Antioquia).
  - Armenia (63001) frente a Armenia (05059, Antioquia).
  - Cartagena de Indias (13001) frente a Cartagena del Chairá (18150, Caquetá).

## 4. Evaluación de los 16 sentidos (`02_evaluacion_sentidos.csv`)

Las columnas de demanda (pasajeros totales, media, mediana, despachos, ceros, racha de ceros y reducción sin duplicados) cubren del 2021-01-01 al 2023-12-01 (1.065 días). La cobertura, la racha de faltantes y los días observados cubren toda la ventana (1.095 días). "Dic. 2023" es el número de días con registro entre el 2 y el 31 de diciembre de 2023.

| Par | Ruta | Origen → destino | km | Pasajeros | Media/día | Mediana/día | Despachos | Días obs. | % cob. | Racha falt. | Días en 0 | Racha 0 | Dic. 2023 | % reducción sin dup. | Estado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 11001-50001 | Bogotá → Villavicencio | 79 | 1.075.768 | 1.010 | 984 | 116.680 | 1.095 | 100,0 | 0 | 0 | 0 | 30 | 5,0 | seleccionada |
| 1 | 50001-11001 | Villavicencio → Bogotá | 79 | 2.512.804 | 2.368 | 2.150 | 205.822 | 1.091 | 99,6 | 3 | 4 | 2 | 30 | 25,4 | seleccionada |
| 2 | 11001-73001 | Bogotá → Ibagué | 123 | 874.986 | 822 | 724 | 126.345 | 1.095 | 100,0 | 0 | 0 | 0 | 30 | 3,5 | seleccionada |
| 2 | 73001-11001 | Ibagué → Bogotá | 123 | 1.736.244 | 1.630 | 1.539 | 121.173 | 1.095 | 100,0 | 0 | 3 | 3 | 30 | 5,9 | seleccionada |
| 3 | 11001-25307 | Bogotá → Girardot | 85 | 1.012.493 | 951 | 745 | 180.874 | 1.095 | 100,0 | 0 | 0 | 0 | 30 | 7,1 | seleccionada |
| 3 | 25307-11001 | Girardot → Bogotá | 85 | 1.637.818 | 1.538 | 1.403 | 179.880 | 1.095 | 100,0 | 0 | 2 | 2 | 30 | 12,8 | seleccionada |
| 4 | 11001-41001 | Bogotá → Neiva | 231 | 646.964 | 607 | 522 | 56.994 | 1.095 | 100,0 | 0 | 0 | 0 | 30 | 2,0 | seleccionada |
| 4 | 41001-11001 | Neiva → Bogotá | 231 | 1.077.174 | 1.017 | 911 | 62.943 | 1.089 | 99,5 | 4 | 1 | 1 | 30 | 2,0 | seleccionada |
| 5 | 11001-68001 | Bogotá → Bucaramanga | 295 | 757.991 | 712 | 643 | 51.290 | 1.094 | 99,9 | 1 | 0 | 0 | 30 | 4,1 | seleccionada |
| 5 | 68001-11001 | Bucaramanga → Bogotá | 295 | 757.745 | 739 | 714 | 54.634 | 1.055 | 96,4 | 6 | 3 | 1 | 30 | 2,8 | seleccionada |
| 6 | 66001-63001 | Pereira → Armenia | 30 | 2.255.904 | 2.118 | 2.099 | 187.307 | 1.095 | 100,0 | 0 | 0 | 0 | 30 | 29,0 | seleccionada |
| 6 | 63001-66001 | Armenia → Pereira | 30 | 1.223.172 | 1.149 | 1.126 | 109.742 | 1.095 | 100,0 | 0 | 0 | 0 | 30 | 16,1 | seleccionada |
| 7 | 15238-15759 | Duitama → Sogamoso | 16 | 1.666.866 | 1.567 | 1.552 | 203.508 | 1.094 | 99,9 | 1 | 7 | 2 | 30 | 51,1 | seleccionada |
| 7 | 15759-15238 | Sogamoso → Duitama | 16 | 1.222.727 | 1.150 | 1.170 | 195.237 | 1.093 | 99,8 | 2 | 2 | 1 | 30 | 17,2 | seleccionada |
| 8 | 13001-08001 | Cartagena → Barranquilla | 99 | 1.388.369 | 1.304 | 1.272 | 105.874 | 1.095 | 100,0 | 0 | 2 | 2 | 30 | 16,1 | seleccionada |
| 8 | 08001-13001 | Barranquilla → Cartagena | 99 | 870.893 | 818 | 771 | 127.286 | 1.095 | 100,0 | 0 | 0 | 0 | 30 | 26,9 | seleccionada |

- **Hecho:** los 16 sentidos existen y cumplen todos los criterios. El motivo registrado para cada uno es "cumple todos los criterios".
- **Hecho:** ningún sentido tiene exclusión por decisión, marca geográfica (código desconocido, sin rastro intermedio, origen distinto a la terminal u homónimo cercano) ni alerta de régimen de ceros.
- **Hecho:** ningún sentido supera los umbrales de revisión de ceros. El máximo es Duitama → Sogamoso, con 7 días en 0 y una racha de 2.
- **Hecho:** no hizo falta proponer reemplazos (`03_reemplazos_propuestos.csv` está vacío). El procedimiento de reemplazo quedó implementado: busca pares candidatos con distancia y demanda parecidas y no los incorpora automáticamente.

## 5. Anomalías conocidas y cambios de registro (indicadores de revisión)

No excluyen. El detalle está en `02b_detalle_indicadores_revision.csv`.

**Volumen mensual de filas atípico.** Señala los meses completos con un promedio de filas por día observado fuera del rango de 0,5 a 1,5 veces la mediana mensual de la ruta. Se calcula solo con datos anteriores al periodo de prueba.

| Ruta | Mes | Filas/día en el mes | Mediana de los meses | Lectura |
|---|---|---|---|---|
| Bogotá → Villavicencio | 2021-05 | 46,6 | 115,7 | Coincide con la caída de mayo de 2021 en todo el dataset (Etapa 1, A05; hipótesis: Paro Nacional) |
| Villavicencio → Bogotá | 2021-05 | 80,7 | 175,4 | Igual |
| Villavicencio → Bogotá | **2023-08** | 87,0 | 175,4 | **Específico de esta ruta.** No es un cambio de régimen como el de Sibaté: no hay meses consecutivos ni alerta de ceros. Hay que revisarlo en el análisis descriptivo |
| Bogotá → Neiva, Neiva → Bogotá | 2021-05 | 24–27 | 53–59 | Caída de mayo de 2021 |
| Duitama ↔ Sogamoso | 2021-05 | 66–76 | 161–190 | Caída de mayo de 2021 |

**Días faltantes con terminal activa.** El caso que más vigilar es **Bucaramanga → Bogotá**: 40 días en la ventana (5 en 2021, 12 en 2022 y 23 en 2023), con una racha máxima de 6, cerca del límite de 7. Su cobertura (96,4 %) es la más baja de los 16 sentidos. Cumple los criterios aprobados, pero es el sentido con más faltantes que el modelo tendrá que manejar.

**Cambios de registro sin resolver.** Ningún sentido seleccionado tiene la alerta de régimen de ceros, que es el patrón de Sibaté y Villapinzón. El único cambio específico pendiente es el de agosto de 2023 en Villavicencio → Bogotá: un mes, sin ceros anómalos.

**Diciembre de 2023.** Los 16 sentidos tienen 30 de 30 días con registro. A nivel de dataset, hay 29 días normales y 1 atípico de calendario (25 de diciembre, que se conserva como demanda real por D4), sin captura incompleta y con al menos 46 terminales.

## 6. Validaciones automáticas (`04_validaciones.csv`)

| Validación | Resultado |
|---|---|
| Códigos DIVIPOLA de 5 dígitos con el nombre esperado | OK |
| Cada par seleccionado tiene sus dos sentidos | OK |
| Cobertura ≥ 95 % | OK |
| Racha de faltantes ≤ 7 | OK |
| Periodo de prueba 30/30 | OK |
| Ninguna ruta excluida por decisión (N1, N2, Etapa 0) | OK |
| Sin marcas geográficas | OK |
| Sin alerta de régimen de ceros (80 %) | OK |
| Estadísticas de demanda sin días del periodo de prueba (último día usado: 2023-12-01) | OK |
| Días de prueba sin captura incompleta (Etapa 1) | OK |

Si alguna validación falla, el script se detiene con un error y no escribe la lista de rutas propuestas.

## 7. Propuesta de rutas y diversidad de la muestra

**Propuesta:** los 8 pares completos, es decir, 16 series, guardados en `data/processed/rutas_seleccionadas_propuesta.csv`. Queda pendiente de tu aprobación.

| Dimensión | Rango en la muestra |
|---|---|
| Distancia en línea recta | 16 km (Duitama ↔ Sogamoso) a 295 km (Bogotá ↔ Bucaramanga) |
| Demanda media diaria (hasta 2023-12-01) | 607 (Bogotá → Neiva) a 2.368 (Villavicencio → Bogotá) pasajeros |
| Asimetría ida/vuelta (sentido mayor ÷ menor) | 1,04 (Bogotá ↔ Bucaramanga) a 2,34 (Bogotá ↔ Villavicencio) |
| Impacto de los duplicados | 2,0 % (Bogotá ↔ Neiva) a 51,1 % (Duitama → Sogamoso) |
| Departamentos | 11: Atlántico, Bogotá D.C., Bolívar, Boyacá, Cundinamarca, Huila, Meta, Quindío, Risaralda, Santander y Tolima |
| Tipo de corredor | 5 radiales de Bogotá (Llanos, Tolima, Cundinamarca, Huila, Santander), 2 intermedios del Eje Cafetero y Boyacá, 1 en la Costa Caribe |
| Terminales | De una sola terminal por sentido (Pereira, Armenia, Cartagena, Barranquilla, Duitama, Sogamoso) hasta cuatro (Bogotá → Bucaramanga) |

**Justificación:**
- **Distancias:** la muestra cubre rutas cortas de alta frecuencia y corredores de media distancia. Eso afecta el tiempo de ciclo y, por lo tanto, el dimensionamiento de la flota.
- **Pares completos:** todos los pares tienen sus dos sentidos, como exige el enunciado para calcular vueltas y flota.
- **Bogotá:** cinco pares comparten Bogotá. Eso permite estudiar el efecto de las salidas repartidas entre terminales y el tránsito (Etapa 1, A10), pero concentra la muestra en un nodo. Los tres pares regionales compensan en parte esa concentración.
- **Duplicados:** se incluyen pares con alta sensibilidad (Duitama ↔ Sogamoso, Pereira ↔ Armenia, Cartagena ↔ Barranquilla), como se pidió en N3, junto con pares casi insensibles (Neiva, Bucaramanga, Ibagué).
- **Limitación:** no hay rutas de más de 300 km ni rutas de departamentos con menos cobertura (por ejemplo, Nariño o Caquetá). Las conclusiones aplican a corredores de hasta unos 300 km bien registrados.

## 8. Pendiente de aprobación

1. Aprobar los 8 pares (16 sentidos) como conjunto del experimento.
2. Decidir si el mes de agosto de 2023 de Villavicencio → Bogotá y los 40 días faltantes de Bucaramanga → Bogotá se revisan en el análisis descriptivo antes del modelado. Mi propuesta es que sí, sin excluirlos.
3. Matplotlib sigue sin instalarse. Las figuras de las series seleccionadas serán la primera tarea de la etapa de análisis descriptivo, cuando la autorices.
