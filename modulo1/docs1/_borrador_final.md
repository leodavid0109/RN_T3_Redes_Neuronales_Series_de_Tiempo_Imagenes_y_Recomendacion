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
