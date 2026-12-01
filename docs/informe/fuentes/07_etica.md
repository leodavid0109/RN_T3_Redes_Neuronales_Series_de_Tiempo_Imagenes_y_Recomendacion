# 7. Consideraciones éticas y límites de uso {#etica-integrada}

Los resultados pueden influir en oferta de transporte, revisión de conductores y exposición de destinos. Una evaluación predictiva no determina por sí sola qué decisión debe tomar una empresa. El análisis ético considera procedencia, privacidad, representatividad y consecuencias de los errores, con supervisión humana en las decisiones que afectan a personas.

## Procedencia y privacidad

Los registros de demanda son agregados públicos y no contienen identidades de pasajeros o conductores. Aun así, su cobertura depende de las terminales que reportan y no describe automáticamente a todos los usuarios de un corredor. El modelo aprende pasajeros atendidos y registrados, de modo que una reducción de oferta puede aparecer como menor demanda observada.

En conducción, la documentación del conjunto publicado en Mendeley Data [@afridi2024dataset; @afridi2025dib] difiere de la procedencia identificada mediante la auditoría. La mayor parte de las imágenes corresponde a State Farm [@statefarm2016]. La disponibilidad de una copia no equivale a autorización irrestricta de uso o redistribución. Por ello, esta versión de lectura excluye las fotografías individuales de conductores y presenta distribuciones, métricas y análisis derivados. En la aplicación, los archivos cargados se procesan en memoria.

En recomendación, el conjunto identifica perfiles mediante claves, pero no documenta una población de personas físicas ni un protocolo de recolección suficiente para establecer su naturaleza real o sintética. Las declaraciones MIT, CC0 y de restricción comercial que aparecen en la ficha son inconsistentes. El sitio presenta resultados agregados y no incorpora archivos originales, correos, nombres ni fichas individuales. Un identificador numérico por sí solo tampoco garantiza anonimato si puede enlazarse con otras fuentes.

## Representatividad y sesgos

En M1, las interrupciones de captura, los duplicados y la corta historia anual limitan la interpretación. Reducir oferta por un pronóstico bajo podría perjudicar conectividad de municipios pequeños y reforzar el círculo entre oferta limitada y demanda atendida. Los escenarios operativos deben leerse junto a la demanda no observada y la capacidad real de la empresa.

En M2, las escenas montadas de pocos conductores, una cámara fija y un vehículo dominan los datos. El cambio de cámara, iluminación, vehículo o población altera el desempeño observado. Los falsos positivos pueden producir fatiga de alertas y los falsos negativos una sensación de seguridad injustificada. Las métricas del experimento no autorizan vigilancia disciplinaria automática ni sanciones sobre conductores.

En M3, cinco grupos descriptivos representan un catálogo muy pequeño. La frecuencia observada mezcla exposición previa y selección desconocidas; un par ausente no implica desinterés. La concentración de recomendaciones puede limitar descubrimiento, mientras que una lista diversa sin recuperación relevante tampoco demuestra utilidad. Las diferencias entre segmentos de 71 y 15 perfiles tienen sensibilidades distintas a un único acierto.

## Decisiones operativas y supervisión

Los cálculos de vehículos y conductores incorporan supuestos de cuota de mercado, tiempos, ocupación y ausentismo. La jornada de 47 horas semanales corresponde al escenario histórico de diciembre de 2023 y la regla de segundo conductor se vincula al artículo 6 de la Resolución 315 de 2013 [@congreso2021ley2101; @ministerio2013res315]. El dimensionamiento no sustituye la verificación de turnos, descansos y condiciones de cada operación.

Las alertas de conducción deben interpretarse mediante revisión humana y validación con imágenes propias obtenidas para una finalidad definida. El acceso, la retención y el consentimiento se deben establecer para el contexto de uso; el estudio no acredita su implantación en una empresa. El mapa Grad-CAM describe una asociación con la salida del modelo y no una explicación causal completa.

Los scores de recomendación ordenan candidatos y no estiman respuesta comercial. Las tasas del ejemplo de campaña son supuestos de escenario: no hubo mensajes, exposición real ni conversiones observadas. La conclusión desfavorable a la red en la comparación global de M3 se mantiene para comunicar con precisión el resultado, sin generalizarlo a todos los datos o arquitecturas.
