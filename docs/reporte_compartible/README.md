# Copia preparada para revisión del equipo

Esta carpeta contiene fuentes seleccionadas; no es publicación ni aprobación de autores. El manifiesto enumera inclusiones/exclusiones y dependencias. M1 usa su informe de cierre, sin los trece marcadores antiguos.

El informe académico completo local vigente está en ../reporte_final/reporte_final.html. La guía raíz GUIA_ENTREGABLES.md distingue ambas versiones. Los insumos C recibidos tienen ubicación canónica en docs/reporte_final/insumos_locales/base_c; usar esa carpeta en --ensamblaje-local para no depender del worktree anterior.

Desde la raíz:

    python -B tools/reporte/preparar_compartible.py --ensamblaje-local "CARPETA_LOCAL_DOCS_REPORTE_INTEGRADO"
    python -B docs/reporte_compartible/renderizar.py --pandoc "RUTA_A_PANDOC"
    python -B tools/reporte/verificar_compartible.py

Preparar solo lee entregas y resultados documentales guardados. Requiere el ensamblaje local de C identificado en el manifiesto; no reconstruye ciencia. Las figuras copiadas son recursos enumerados para revisión, mantenidos sin commit en esta fase. Las fuentes de A/B ya presentes en Git no se modifican. El HTML incrusta las figuras incluidas para lectura local sin rutas del equipo; sus fuentes requieren insumos locales adicionales para regenerarlo.

El HTML queda local e ignorado. No mover al remoto fotos, fichas, vectores, prompts o archivos individuales sin resolver su distribución. La carpeta figuras está visible para revisión y **no debe añadirse indiscriminadamente**; metodología, código propio y bibliografía pueden avanzar separados de estos recursos. Se preserva el reporte académico completo en su árbol local.

La cacería tiene ocho respaldos documentales locales, pero falta M1 y el anexo de literales no se distribuye aquí. La versión no sustituye esos requisitos. No se entrenó ni se volvió a evaluar prueba. Ver secciones/09_revision.md.
