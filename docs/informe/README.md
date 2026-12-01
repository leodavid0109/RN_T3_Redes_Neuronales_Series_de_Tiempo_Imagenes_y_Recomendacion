# Informe con formato APA y versión web

Abrir [el informe](sitio/index.html). La edición utiliza el estilo académico del ZIP de referencia: portada institucional, Times New Roman de 12 puntos, interlineado doble, jerarquía de títulos y citas de autor y año. Las tablas y figuras llevan numeración continua; la bibliografía utiliza APA 7 y sangría francesa. En impresión, la hoja es carta, con márgenes de 2,54 cm y numeración de página. La navegación y el desplazamiento horizontal de tablas adaptan el documento a la lectura web.

La portada conserva los tres autores confirmados: Sebastián Estrada Villa, José Nicolás Duque Linares y Leonard David Vivas Dallos. El informe presenta resultados y límites científicos. Las secciones 9, «Uso de IA», y 10, «Cacería de alucinaciones», reúnen la documentación de asistencia y errores; el resto del desarrollo conserva la redacción científica revisada, sin alusiones a las herramientas. Las notas de coordinación y decisiones editoriales permanecen en las fuentes históricas, fuera de la edición de lectura.

## Editar y regenerar

Las fuentes editables están en [fuentes](fuentes/). M3 corresponde a [05_recomendacion.md](fuentes/05_recomendacion.md). La bibliografía se modifica en [referencias.bib](fuentes/referencias.bib), el formato en [apa.css](apa.css) y la portada en [plantilla.html](plantilla.html).

Las dos secciones recuperadas se editan en [09_uso_ia.md](fuentes/09_uso_ia.md) y [10_caceria.md](fuentes/10_caceria.md). La cacería distingue ocho registros con respaldo documental de los casos incompletos y las verificaciones sin error. No presenta esa cifra como cumplimiento de la cobertura de M1 ni como aprobación externa.

Desde la raíz del repositorio:

```powershell
.\.venv-app-cpu\Scripts\python.exe -X utf8 tools/reporte/renderizar_editorial.py --pandoc tmp/reporte-pandoc/pandoc.exe
.\.venv-app-cpu\Scripts\python.exe -X utf8 tools/reporte/revisar_editorial.py
```

En otro equipo basta Python 3 y Pandoc compatible, indicando su ruta en `--pandoc`. La compilación solo lee documentos, bibliografía e imágenes; no entrena ni evalúa modelos. El compilador actualiza `sitio/index.html` y el punto de entrada histórico `docs/reporte_final/reporte_final.html` con la misma edición. Para reconstruir esta versión se utiliza este compilador, no el ensamblador histórico de anexos.

La revisión completa compara los valores numéricos con [base_verificacion_m3.json](base_verificacion_m3.json), una matriz derivada de las doce tablas originales de M3. No necesita los archivos de datos ni ejecutar los modelos. La validación del sitio distribuible también comprueba la huella de la edición revisada:

```powershell
python tools/reporte/revisar_editorial.py --solo-sitio
```

Los informes [revision_contenido.json](revision_contenido.json) y [verificacion_editorial.json](verificacion_editorial.json) registran conteos, conservación de valores de M3, enlaces internos y huella del HTML. Una edición del contenido requiere regenerar y actualizar la revisión antes de publicar.

## Conectar a GitHub Pages

El informe queda preparado localmente. El commit y la configuración no activan por sí solos una publicación.

El archivo de entrada es `docs/informe/sitio/index.html`. El flujo `.github/workflows/informe-pages.yml` publica el contenido de `docs/informe/sitio` como raíz del sitio. El documento conserva su ubicación dentro del repositorio; la dirección pública del informe se obtiene al completar el despliegue.

### 1. Enviar el commit a GitHub

Desde la carpeta raíz del proyecto y en la rama `main`:

```powershell
git push origin main
```

El envío incluye los commits locales de `main` que todavía no estén en GitHub. Para consultar esa lista antes de enviarla:

```powershell
git log --oneline origin/main..main
```

### 2. Seleccionar el origen de Pages

Abrir [Settings → Pages del repositorio](https://github.com/leodavid0109/RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion/settings/pages). En **Build and deployment → Source**, seleccionar **GitHub Actions**.

Esta configuración permite usar la subcarpeta actual. La opción **Deploy from a branch** solo permite elegir la raíz de una rama o su carpeta `/docs`; no permite seleccionar directamente `docs/informe/sitio`. Por ello se utiliza el flujo de Actions. [Documentación oficial de los orígenes de publicación](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

### 3. Publicar el informe

1. Abrir [Actions del repositorio](https://github.com/leodavid0109/RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion/actions).
2. Seleccionar **Publicar informe en GitHub Pages**.
3. Pulsar **Run workflow**, elegir la rama **main** y confirmar con **Run workflow**.
4. Esperar a que terminen los trabajos **verificar-y-preparar** y **publicar**. El primero valida el informe y prepara el contenido de la carpeta; el segundo lo publica.
5. Abrir la dirección que muestre el trabajo **publicar** o el apartado **Settings → Pages**. Esa es la dirección que puede compartirse.

El flujo utiliza la publicación mediante artefactos de GitHub Pages, con el entorno `github-pages`. [Documentación oficial de flujos personalizados](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

### 4. Publicar una actualización

Editar las fuentes, regenerar el HTML y ejecutar la revisión local. Incorporar al siguiente commit el HTML, las fuentes o figuras modificadas y los dos archivos JSON de verificación. Después enviar el commit y ejecutar de nuevo **Run workflow**. Un envío a GitHub no publica automáticamente: el flujo se inicia manualmente.

El flujo publica exclusivamente `docs/informe/sitio`. No incluye carpetas de datos, pesos, fichas individuales ni documentos históricos del repositorio. El HTML incrusta sus imágenes y estilo para poder abrirlo también como archivo independiente. Las fotografías individuales y las superposiciones sobre imágenes de conductores se excluyen de esta versión.

### Qué contiene el commit del informe

- La carpeta `docs/informe`, con HTML, fuentes editables, figuras, estilo APA, bibliografía y comprobaciones.
- `.github/workflows/informe-pages.yml`, que publica solo la carpeta del sitio.
- Los compiladores `renderizar_editorial.py`, `revisar_editorial.py` y `empaquetar_editorial.py` de `tools/reporte`.
- Los enlaces de entrada en los documentos de orientación del proyecto y las reglas para conservar los bytes del informe.

Los ZIP de distribución, los videos, los entornos de ejecución y los datos o pesos locales no son necesarios para este commit de publicación del informe. Los ZIP pueden generarse con `tools/reporte/empaquetar_editorial.py`.

El video promocional y la aplicación se mantienen como entregables separados; no se agregaron enlaces públicos que todavía no existen.

## Criterios de formato y fuentes de verificación

- [Guía oficial de formato APA](https://apastyle.apa.org/style-grammar-guidelines/paper-format/) y [guía para trabajos de estudiantes](https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf).
- [Publicación mediante flujos de GitHub Pages](https://github.com/actions/deploy-pages) y [preparación del artefacto](https://github.com/actions/upload-pages-artifact).
- [Resolución 315 de 2013, artículo 6](https://www.alcaldiabogota.gov.co/sisjur/normas/Norma1.jsp?dt=S&i=51704), [Ley 2101 de 2021](https://apps.procuraduria.gov.co/normograma/compilacion/docs/ley_2101_2021.htm) y [Ley 51 de 1983](https://apps.procuraduria.gov.co/guia/gd_1952/docs/l0051_83.htm).
