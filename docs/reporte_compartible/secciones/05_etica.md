# Ética integrada {#etica-integrada}

**Marco común: B. Aplicación M3 e integración editorial: C.** Adaptación explícita de `docs/reporte/etica.md`; no sustituye ni modifica el original. Los datos turísticos no permiten confirmar que cada fila represente a una persona física. Por ello se reemplaza aquí la afirmación general de que los tres modelos toman datos personales confirmados por una evaluación del riesgo según cada fuente.

## Marco transversal

Se conservan los cuatro ejes propuestos por B: procedencia y condiciones de uso; privacidad y retención; sesgos y validez de la variable observada; riesgos y supervisión de decisiones. Las medidas comunes son documentar las fuentes, reportar subgrupos cuando exista soporte, distinguir hechos de simulaciones y reservar decisiones que afecten personas para revisión humana.

La supervisión humana no corrige por sí sola un dataset no representativo, una licencia incierta o una interpretación errónea del objetivo. La autorización académica y los permisos de terceros son cuestiones distintas.

## Ética específica M1 — autoría A

- **Datos:**
  - son agregados públicos de la Superintendencia de Transporte, sin datos personales;
  - no hay placas, conductores ni pasajeros identificables.
- **Uso de los pronósticos:**
  - si se usan para recortar la oferta en rutas de baja demanda, pueden reducir la conectividad de municipios pequeños;
  - como la demanda observada está censurada por la oferta, menos oferta produce menos demanda registrada y luego menos oferta (un círculo vicioso);
  - antes de recortar un servicio conviene revisar la demanda no atendida.
- **Conductores:**
  - A plantea un dimensionamiento con jornada histórica y segundo conductor en recorridos de más de 8 horas; la fuente primaria de esta última regla sigue pendiente;
  - un uso indebido sería programar en el límite legal sin holgura, lo que eleva la fatiga y el riesgo vial;
  - la plantilla incluye ausentismo y día de descanso.
- **Sesgo de los datos:** las rutas cubiertas dependen de qué terminales reportan; Bucaramanga, por ejemplo, tiene interrupciones de captura. Los municipios sin terminal habilitada no aparecen.


Nota de C: son supuestos y riesgos documentados por A; no se certifica cumplimiento normativo u operativo. Las 47 horas corresponden al periodo diciembre de 2023, no a una jornada actual universal.

## Ética específica M2 — autoría B

- **Procedencia y licencia de los datos:** el conjunto se publica con licencia CC BY 4.0 [@afridi2024dataset], pero el 91 % de sus imágenes proviene de una competencia cuyas reglas limitan el uso de los datos a la competencia [@statefarm2016]. Afridi et al. no lo declaran. Se informó al equipo y se consultó al profesor el alcance permitido para los datos y los pesos [pendiente: respuesta]. La aplicación local no muestra imágenes de ejemplo del conjunto, y el uso del modelo se limita a fines académicos.
- **Privacidad de los conductores:**
  - las imágenes son rostros identificables tomadas en el lugar de trabajo;
  - en una implementación real se requiere consentimiento informado, procesamiento a bordo sin almacenar imágenes por defecto y retención mínima solo de los eventos de alerta, con acceso restringido;
  - la aplicación de este trabajo procesa las imágenes en memoria y no las guarda.
- **Sesgos:** 26 conductores en EE. UU., en escenas montadas y con un solo vehículo, dominan el entrenamiento. El modelo puede funcionar peor con personas, vestimentas, vehículos o condiciones de luz poco representados, como ya se observa en las fotos de 2024.
- **Riesgos de implementación:**
  - *falsas alarmas*: fatiga de alertas y desconfianza en el sistema;
  - *distracciones no detectadas*: falsa sensación de seguridad;
  - *uso disciplinario automático*: sanciones injustas por errores del modelo;
  - *vigilancia permanente*: deterioro del clima laboral.
  Mitigaciones: validación con datos propios, revisión humana obligatoria y uso del sistema para prevención y capacitación.


Nota de C: la discrepancia de procedencia y condiciones se conserva atribuida a B; no se resuelve con omitir ejemplos. No se certifica publicación ni permiso de terceros.

## Aplicación específica a M3

**Procedencia y validez.** Travel Recommendation Dataset versión 1 no permite determinar de forma documentada si los registros son reales o sintéticos. La auditoría registró declaraciones MIT, CC0 y restricción comercial sin reconciliarlas. No se elige la más permisiva ni se concluye prohibición automática. Debe aclararse el alcance para CSV, derivados, pares por perfil, vocabularios y pesos. El profesor puede orientar la entrega académica, pero no conceder derechos de terceros.

**Privacidad.** Nombres y correos no entran al modelo ni a las salidas de la aplicación. IDs, contextos, fichas y audiencia pueden seguir siendo enlazables: no equivalen a anonimización garantizada. En una aplicación real harían falta finalidad, consentimiento cuando corresponda, retención mínima, control de acceso y opción de excluirse del perfilado. No se enviaron mensajes ni ejecutó una campaña.

**Representatividad y sesgo.** Los cinco grupos analíticos no son entidades físicas confirmadas ni un catálogo de turismo completo. La frecuencia observada mezcla exposición previa, disponibilidad y elección desconocidas. No observar un destino no demuestra desinterés. El segmento de contexto dos tiene solo 15 perfiles en prueba; no sustenta conclusiones estables sobre una población real.

**Exposición y negocio.** HHI y cobertura describen lo que se recomendaría en pantalla, no viajes, capacidad consumida o ingresos. El top1 cold de popularidad se concentra en Kerala; su mayor recuperación que uniforme no invalida la preocupación por descubrimiento. No existe un mapa acreditado entre destinos de India y rutas colombianas de M1. La campaña mantiene tasas asumidas; los scores no son probabilidades de compra.

**Usuarios nuevos y preferencias.** kNN y red0 usan el respaldo de popularidad cuando no hay contexto/embedding aprendido. No se presenta como personalización neuronal. El filtro Type OR + popularidad responde a preferencias declaradas, cambia candidatos y no hereda métricas cold/warm offline. En una validación futura deberá evaluarse por separado con datos de exposición y respuesta adecuados.

La conclusión experimental desfavorable a la red se conserva. Ocultarla para favorecer una solución compleja sería un riesgo de comunicación y de uso de recursos; tampoco autoriza a generalizar que ninguna red puede servir para recomendación.
