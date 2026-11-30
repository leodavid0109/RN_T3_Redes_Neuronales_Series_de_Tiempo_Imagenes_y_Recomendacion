# Ética

El sistema integra tres modelos que toman datos de personas (pasajeros, conductores y clientes) y orientan decisiones que las afectan. Esta sección fija un marco común de cuatro ejes y lo aplica a cada módulo. La versión detallada del Módulo 2 está en su sección.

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

## Módulo 1: pronóstico de demanda

[pendiente: A]. Puntos sugeridos según el marco:
1. Datos agregados por ruta y día, de fuente pública (Superintendencia de Transporte), sin datos personales.
2. Riesgo bajo de privacidad.
3. Sesgo por demanda censurada: si no hay sillas, el pasajero no aparece. Dimensionar con la demanda observada puede perpetuar una oferta insuficiente en rutas desatendidas.
4. Impacto de un pronóstico corto en pasajeros sin servicio, y de la planeación de conductores en sus jornadas: cumplir la normativa de descanso.

## Módulo 2: conducción distractiva

Resumen (detalle en la sección del Módulo 2):
1. **Datos:** el 91 % del conjunto proviene de la competencia State Farm, cuyas reglas limitan su uso, y se redistribuye con licencia CC BY 4.0 sin declararlo. La aplicación no muestra imágenes del conjunto, y el uso se limita a fines académicos.
2. **Privacidad:** rostros identificables en el lugar de trabajo. Se requiere consentimiento, procesamiento a bordo sin almacenar imágenes por defecto y retención mínima.
3. **Sesgos:** 26 conductores en EE. UU. y en escenas montadas dominan el entrenamiento. El desempeño cae cerca del azar en fotos de otra procedencia.
4. **Riesgos:** fatiga por falsas alarmas, falsa seguridad por distracciones no detectadas, sanciones automáticas injustas y vigilancia permanente. Se exige revisión humana y uso preventivo, no disciplinario.

## Módulo 3: recomendación de destinos

[pendiente: C]. Puntos sugeridos según el marco:
1. Indicar si el conjunto de Kaggle es real o sintético y qué implica para las conclusiones.
2. Historial y preferencias de los clientes como datos personales: consentimiento para el perfilado comercial y opción de excluirse.
3. Sesgo de popularidad, que concentra la demanda en pocos destinos, y desempeño desigual para usuarios con pocas interacciones.
4. Recomendaciones que favorezcan intereses comerciales sobre los del cliente, y efecto de la concentración sobre la capacidad de las rutas.
