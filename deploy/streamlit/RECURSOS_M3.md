# Recursos de recomendación en Streamlit

La aplicación pública utiliza la API y página de M1 entregadas por A. La instalación
incluye `modulo1`, su código operativo y los cuatro archivos de consulta: catálogo,
configuración, pronósticos y P90. No necesita TensorFlow ni el CSV crudo para servir.

M3 recibe ocho archivos exactos mediante la configuración privada de la aplicación.
No se agregan originales, perfiles con nombres/correos ni resultados de prueba a Git.
El manifiesto versionado conserva sus huellas originales.

## Preparar y cargar los recursos

Desde una copia que ya tenga los ocho archivos verificados:

```powershell
.\.venv-app-cpu\Scripts\python.exe -B -X utf8 tools/integracion/preparar_recursos_cloud.py
```

Se genera `.runtime-integracion/m3_cloud_secrets.toml`, excluido de Git. En la
aplicación existente de Streamlit Community Cloud, abrir **Settings → Secrets** y
añadir el bloque `[m3]` de ese archivo, conservando las otras secciones existentes.
No pegarlo en el README, issues, registros públicos ni el código fuente.

1. Abrir el archivo generado con un editor de texto y copiar todo su contenido.
2. Entrar a https://share.streamlit.io/ con la cuenta que administra `rnt3app`.
3. Abrir el menú de tres puntos de la aplicación y seleccionar **Settings**.
4. Abrir **Secrets** y pegar el contenido completo. Si existe un bloque `[m3]`,
   reemplazar ese bloque; conservar los secretos de otras secciones.
5. Pulsar **Save**, esperar la aplicación y abrir **Recomendación de destinos**.
   Si no refleja el cambio, reiniciar con **Reboot** desde el menú de la aplicación.

El archivo ya contiene el encabezado y el valor completo entre comillas. No hace
falta descomprimirlo ni agregar comillas, etiquetas Markdown o rutas locales.

Al abrir Destinos, se valida todo el paquete antes de escribirlo en el servidor.
Se comprueban la lista exacta de archivos, sus tamaños y SHA-256. Una copia local
diferente se conserva y provoca un error: no se cambia el manifiesto ni se sustituye
un modelo. Con los ocho archivos presentes y correctos, no se vuelve a escribirlos.

La configuración privada persiste en Streamlit; los archivos recibidos pueden ser
temporales. Si se reinicia el alojamiento, la página los recibe de nuevo desde la
misma configuración. No se entrena ni descarga al recomendar.

## Verificar después de actualizar

- Demanda: escoger ruta y modelo; cambiar ocupación y escenario puntual/P90.
- Destinos: recomendar para el ID `1` con red, popularidad y kNN; excluir su historial.
- Perfil nuevo: elegir `Beach`, pedir dos destinos y comprobar la lista reducida a Goa.
- Conducción: comprobar una imagen propia, probabilidades, alerta y Grad-CAM.

El mecanismo de recepción no cambia las condiciones de uso de la fuente. Se
conservan la atribución y las limitaciones de `modulo3/docs/procedencia.md`.
