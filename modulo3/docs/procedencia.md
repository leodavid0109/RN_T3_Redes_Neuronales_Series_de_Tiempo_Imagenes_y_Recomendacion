# Procedencia de los datos M3

**ID:** M3-02; apoyo a M3-03 y C-19. Consulta: **2026-11-29**, calendario de America/Bogota. No se atribuye una hora de consulta no registrada.

## Fuente consultada

- Publicador/propietario observado: **Aman Mehra**, cuenta `amanmehra23`. El apartado Authors de los metadatos está vacío; no se infieren autores adicionales.
- [Ficha oficial Travel Recommendation Dataset](https://www.kaggle.com/datasets/amanmehra23/travel-recommendation-dataset). El título interno de su descripción es India Travel Recommender System Dataset. Es la fuente exigida por el enunciado, pp. 5–6.
- Versión mostrada por Data Explorer y seleccionada para descarga: **1**. La página muestra actualización **2024-01-23**. Esta fecha es metadato de publicación, no fecha de cada interacción.
- Se abrió Data Card y se expandieron los metadatos de autoría, cobertura, procedencia y licencia. No aparecen metodología de recolección, fuentes primarias, citas, cobertura temporal ni DOI completados.
- Se revisaron las fichas de los cuatro archivos en Data Explorer: sus apartados de descripción están vacíos. No se encontró allí una definición de anclajes de las calificaciones.
- Acceso: inicialmente fallaron consultas directas por conectividad y la descarga requirió sesión. El usuario realizó el inicio de sesión; después se descargó el ZIP desde el control oficial. No se instalaron clientes Kaggle ni se copiaron credenciales.

La búsqueda local previa fue acotada al repositorio, su directorio padre y ubicaciones habituales de datos/descargas, sin recorrer uniones ni abrir datasets ajenos. No se localizó una copia identificable de esta fuente antes de descargarla. Esto no prueba que no existan otras copias en el equipo.

## Construcción y naturaleza

La descripción agrupa cuatro componentes: catálogo de destinos, perfiles, reseñas e historial. Describe contenido turístico y preferencias/demografía; menciona enriquecimiento de perfiles. No publica población de origen, protocolo de muestreo, instrumentos, generador ni código de construcción.

Evidencia literal breve del apartado Acknowledgements:

> This dataset was generated for educational and research purposes

**Conclusión: no determinado.** Esa frase sugiere una elaboración educativa, pero no precisa si la generación fue sintética, recopilada o una mezcla. No basta para confirmar observaciones de personas reales ni un mecanismo sintético concreto. Faltan declaración inequívoca y documentación de origen/generación. Los patrones regulares encontrados se registran como limitaciones, no como prueba autónoma de síntesis.

El nombre de cuenta, el título y los metadatos identifican al publicador; no validan la realidad de los viajes. No se deduce autenticidad por nombres plausibles ni se utilizan correos como identificación de personas reales.

## Licencia: inconsistencia documental

En la misma ficha, los metadatos seleccionan **MIT**, la descripción declara **CC0: Public Domain** y el apartado Usage restringe el uso comercial. Son declaraciones incompatibles; no se elige una silenciosamente. Se conserva la atribución y queda pendiente aclaración del publicador/profesor antes de decidir redistribución pública o uso comercial. Esta revisión no resuelve derechos ni activa publicación alguna.

## Originales conservados e identificación

Se conserva el ZIP descargado (local no distribuido: `../data/raw/travel-recommendation-dataset-v1.zip`), sin alterar ni extraer sus archivos al disco. El navegador guardó primero `C:/Users/david/Downloads/archive.zip`; se realizó una copia byte a byte al módulo. La herramienta posterior usa solo la copia del repositorio y no depende de esa ubicación externa.

ZIP: **34.679 bytes**. SHA-256:

`117e3135b2fb8ff1ecb1e3a2d4b57315273f7954520567bbb5663af2912d004d`

| Miembro original | Bytes sin comprimir | SHA-256 del contenido original |
|---|---:|---|
| Expanded_Destinations.csv | 60768 | `5e311d3df9ebd626df28c90060b4804cfaeaee11012e1ffcfcc27c1817179766` |
| Final_Updated_Expanded_Users.csv | 58535 | `a3c51b1583ed727fed42278af77bde007aeba2a71fc1fd17c477080e275aaeac` |
| Final_Updated_Expanded_Reviews.csv | 33710 | `bd9a10fb063592418511fa05350862fc6e8e81d6ab087422992ce64a066aca48` |
| Final_Updated_Expanded_UserHistory.csv | 24683 | `df8a5b21e0c1f45ca9e48dfe98db83ae291a45ee0f8be800bd4274a81ac7307b` |

No contiene README, licencia ni diccionario adicional: se observaron exactamente esos cuatro miembros CSV. El inventario verifica la huella del ZIP, la lista/esquema de miembros y CRC al leerlos. Las huellas se recalculan al ejecutar; no garantizan por sí solas la metodología del publicador.

El resultado estructurado (local no distribuido: `../resultados/inventario.json`) incluye huellas de originales, configuración y herramienta. La [configuración](../configs/inventario.json) fija la versión auditada; una nueva descarga con otra huella obliga a revisar la procedencia antes de reutilizar el informe.

## Trazabilidad a fuentes del trabajo

- Enunciado oficial, pp. 5–7: selección del dataset, inventario y caso de uso. Documento ya identificado en la conversación, situado fuera del repositorio; no se crea una copia ni enlace a un archivo inexistente aquí.
- [Matriz](../../outputs/matrices_trabajo3/Matrices_cumplimiento_Trabajo3_PersonaC.xlsx), hoja Persona C, M3-01 a M3-03.
- [Contrato documental](../../docs/integracion/contratos.md): límites de responsabilidades y propuestas de interfaz, aún sin confirmar. El reparto asigna M3 a C; no se necesitan modelos de A/B para este inventario.

Las cifras y rangos proceden de los CSV, no de conteos de la página. La ficha fuente respalda las descripciones generales; las interpretaciones de columnas se identifican por separado en el diccionario.
