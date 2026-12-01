# Marco ético

El sistema integra tres modelos que toman datos de personas (pasajeros, conductores y clientes) y orientan decisiones que las afectan. Esta sección fija un marco común de cuatro ejes, que cada módulo aplica en su sección, y lo aplica al Módulo 2.

## Marco común

1. **Manejo y procedencia de los datos.** ¿De dónde vienen los datos, con qué licencia y con qué fin se recolectaron? ¿El uso que se les da es compatible con ese fin? ¿Lo que dice la documentación coincide con lo que contienen los datos?
2. **Privacidad.** ¿Los datos permiten identificar a personas? ¿Qué se almacena, durante cuánto tiempo y quién accede? ¿Hay consentimiento?
3. **Sesgos.** ¿Qué poblaciones, lugares o condiciones están sub- o sobrerrepresentados? ¿Cómo cambia el desempeño entre grupos? ¿La variable observada mide lo que se cree?
4. **Riesgos de implementación.** ¿Qué pasa cuando el modelo se equivoca, y a quién afecta? ¿Quién supervisa las decisiones? ¿El sistema puede usarse para fines distintos de los previstos?

Principios transversales del equipo:

- reportar el desempeño por subgrupos y no solo en promedio;
- documentar la procedencia real de los datos;
- mantener una supervisión humana en las decisiones que afectan a personas;
- no presentar como real lo que es sintético o montado.

## Aplicación al Módulo 2: conducción distractiva

1. **Datos:** el 91 % del conjunto proviene de la competencia State Farm, cuyas reglas limitan su uso, y se redistribuye con licencia CC BY 4.0 sin declararlo. Medidas de precaución: uso solo académico, la aplicación no muestra imágenes del conjunto y la procedencia real se declara en este informe.
2. **Privacidad:** las imágenes muestran rostros identificables en el lugar de trabajo. Un despliegue real requiere consentimiento, procesamiento a bordo sin almacenar imágenes por defecto y retención mínima.
3. **Sesgos:** 26 conductores en EE. UU., en escenas montadas, dominan el entrenamiento. El desempeño cae cerca del azar en fotos de otra procedencia.
4. **Riesgos:** fatiga por falsas alarmas, falsa seguridad por distracciones no detectadas, sanciones automáticas injustas y vigilancia permanente. Por eso se exige revisión humana y un uso preventivo, no disciplinario.

El análisis detallado está en las secciones «Ética del módulo» y «Limitaciones» del Módulo 2.
