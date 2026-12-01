# Informe académico local vigente

Abrir [reporte_final.html](reporte_final.html), generado localmente y excluido de Git. Incluye M1/M2/M3, comunes y anexos académicos; no implica aprobación científica o publicación. La [versión compartible](../reporte_compartible/README.md) es distinta y omite recursos enumerados.

Desde la raíz, después de recibir una vez los insumos documentales C:

```powershell
python -B tools/reporte/ensamblar_final.py --pandoc "tmp/reporte-pandoc/pandoc.exe"
python -B tools/reporte/verificar_final.py
```

La primera recepción utiliza además `--ensamblaje-local ".runtime-integracion/reporte-local/docs/reporte_integrado"`. Copia una lista acotada a `insumos_locales/base_c`; las regeneraciones posteriores ya no dependen de ese worktree. No copia entornos ni ejecutables, ni ejecuta modelos. Sin esos insumos, Git por sí solo no reproduce el informe completo.

La guía raíz explica notebook, resultados y anexos. La [comparación Word](comparacion_fuentes.md) distingue variantes, ecuaciones OMML y decisiones editoriales. La [cobertura](cobertura_enunciado.md) registra faltantes contra el enunciado; los requisitos de publicación, videos y prueba externa continúan pendientes. Las carpetas locales de insumos/anexos contienen material cuya distribución debe revisarse, aunque no tenga nombres o correos.
