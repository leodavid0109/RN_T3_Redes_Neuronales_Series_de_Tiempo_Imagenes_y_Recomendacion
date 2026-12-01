# Cierre documental integrado — revisión del 1 de diciembre de 2026

## Recepción e integración

Fetch confirmó `origin/main` en1589543 («Final» de B), frente a main local f3b7bea con dos commits propios. Se integró mediante merge normal **d68c8b254bf7b0dee5caf00a4b7b38f8228e509c** sin conflictos, sin rebase/reset ni descarte. Conserva ambos aportes. Los respaldos y worktrees anteriores no se recrearon ni mezclaron.

GitHub Desktop se comprobó mediante interfaz y captura observada: repositorio y worktree principales, rama **main**, historial con merge y Final. No se pulsó Push ni se alteraron cuentas. El conteo visual de tres commits pendientes corresponde al momento anterior al commit documental de esta fase.

## Fuentes y cambios propios de C

Los dos Word son M2. El ampliado coincide con el objeto remoto y conserva112 ecuaciones OMML/40 tablas/18 imágenes; el reducido33/38/18. Las imágenes son las mismas. No se modificaron los originales. [Comparación y decisiones](../reporte_final/comparacion_fuentes.md), [inventario estructurado](../reporte_final/comparacion_word.json).

Se elige Markdown Final de B para el cuerpo, comunes una vez y originales/anexos accesibles. Las propuestas M3 se precisan en copias con configuración n05,13→4→1,2137 parámetros, logit, dropout0, BCE ponderada/1104, AdamW desacoplado, representante0 y30 semillas sobre la misma población. No se cambia la conclusión desfavorable de ranking de prueba. M1 utiliza el informe de cierre de A y conserva las desviaciones declaradas. H2-5/H2-7 ya documentan correcciones en Final; otros faltantes se mantienen.

Se creó ubicación canónica [reporte_final](../reporte_final/README.md) y [guía raíz](../../GUIA_ENTREGABLES.md). La recepción inicial copió una lista acotada de insumos C, sin entornos/ejecutables; regeneraciones posteriores desde esa copia local se completaron sin depender del worktree anterior. El informe local conserva cinco fichas, interpretabilidad y PCA; el compartible declara exclusiones y no lo sustituye. No se incorporan esos recursos sensibles a commits nuevos.

## Comprobaciones y límites

- Pandoc3.14/citeproc/CSL APA7: dos renders sin advertencias,38 claves únicas y citadas; no se declara verificación bibliográfica completa por pasar el motor.
- Completo: doce partes,81 tablas con captions únicos,48 imágenes incrustadas,214 elementos MathML, cero enlaces rotos/anchors duplicados y cinco fichas locales.
- Compartible:41 tablas,41 imágenes incluidas y7 recursos excluidos,214 MathML; conserva fuera de distribución fichas/prompts/fotos/vectores.
- Revisión visual: muestras de las doce partes, ecuaciones M1/M3, imágenes M2, PCA, APA y anexos;48/48 y41/41 imágenes cargadas, sin desbordamiento a1280px. No es lectura exhaustiva ni aprobación científica. La última apertura por protocolo file: fue bloqueada; no se eludió. Tres ajustes finales de texto se comprobaron estáticamente; huellas anteriores/actuales diferenciadas en los registros visuales.
- Guía:21 vínculos comprobados, notebook copiado con salidas sin ejecutar; checklist humana sin marcar. La ruta local8501 se observó con health/Inicio/tres páginas HTTP200. HTTP no acredita contenido funcional: se reutilizan los34 controles previos válidos, sin repetirlos tras cambios exclusivamente documentales.
- Conservación:96 archivos previos sin seguimiento siguen presentes; ocho recursos M3 coinciden con manifiesto; matriz/enunciado conservan huellas; módulos/app/lock/config iguales a d68c8b2. La comparación inicial con origin/main detectaba solamente el README M3 del commit C previo; el control de esta fase usa la base tras merge, sin retirar protección.
- Incidencias conservadas: extractor PDF sin biblioteca disponible; se leyeron las once páginas ya renderizadas, contrastando la huella del PDF. El primer control del completo detectó el enlace aún no creado a GUIA_ENTREGABLES.md; se creó la guía y el control pasó. No se presentan estos incidentes como nuevos hallazgos de cacería.
- Los servidores locales fueron detenidos. Sin instalaciones nuevas, entrenamiento, reajuste, inferencia sobre prueba, nueva evaluación final, push, despliegue o publicación.

## Responsabilidades pendientes

**A:** API/página o adaptador propio para forecast/size_fleet; compatibilidad numpy/pandas con entorno común; evidencia literal IA, normativa/bibliografía y revisión M3. Los trece marcadores antiguos están resueltos, no se vuelven a pedir.

**B:** revisar adaptaciones matemáticas/editoriales, contexto/literales pendientes de candidatos, metadatos bibliográficos y condiciones de imágenes/pesos. Su medida de uso académico no se transforma en permiso de terceros. No se le atribuye aprobación científica o jurídica.

**C/equipo:** confirmar autorías/portada, completar revisión humana/científica, vías de recepción académica permitida, videos y evidencia desde otra máquina. Validar Linux/Cloud y provisión de recursos antes de autorizar publicación.

Avance parcial documental en M3-20/M3-21 y C-16–C-26/C-30; los contenidos analíticos M3-14/M3-15/M3-17/M3-18/M3-19 tienen vía local de revisión, sin nuevo experimento. C-08, videos, prueba externa y publicación siguen pendientes. La matriz no se modificó. La lista de archivos seleccionados y las exclusiones se registra aparte; no añadir todo desde Desktop.
