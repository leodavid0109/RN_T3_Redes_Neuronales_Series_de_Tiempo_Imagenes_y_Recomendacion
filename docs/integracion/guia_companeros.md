# Reproducir la aplicación y devolver evidencia de recepción

Rama base compartida: **main** (PR1 integrado). Esta continuación prepara cambios adicionales solo en main local; no se enviaron al remoto. Estado de esta revisión: M2 conectado y
comprobado técnicamente; M3 conectado con recursos locales adicionales; M1 tiene
entregables científicos, pero su API/página pública aún no están integradas.
No es una entrega académica completa ni una aplicación desplegada.

## 1. Obtener la rama en una carpeta nueva

Clonar en una carpeta nueva; no sobrescribir árboles existentes. La antigua main divergente del autor ya está preservada bajo una referencia de respaldo, no es la main vigente.

```powershell
git clone --single-branch --branch main https://github.com/leodavid0109/RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion.git
cd RN_T3_Redes_Neuronales_Series_de_Tiempo_Imagenes_y_Recomendacion
git status --short --branch
git rev-parse HEAD
```

El checkout incluye recursos de A/B que ya estaban en el repositorio. Su presencia
en Git no acredita sus condiciones de uso. No usar imágenes del dataset como
ejemplos: para comprobaciones propias, emplear imágenes con permiso de uso o el
fixture geométrico del comprobador (solo verificación técnica).

## 2. Preparar el entorno CPU

Con Python3.14 seleccionado, desde la raíz:

```powershell
python --version
python -B -X utf8 tools/integracion/preparar_entorno.py
.\.venv-app-cpu\Scripts\Activate.ps1
python -B -m pip check
```

El preparador crea un entorno local, instala torch2.11.0+cpu y torchvision0.26.0+cpu
desde el índice CPU oficial, resuelve el lock y el paquete editable. Requiere red
para dependencias; **no descarga datos ni pesos**. No cambia el entorno GPU de B.
Versiones comprobadas aquí: Python3.14.7 y Streamlit1.67.0. El lock se obtuvo en
Windows x64; otra plataforma debe aportar su propia evidencia de instalación.

## 3. Saber qué recursos hacen falta

| Módulo | Disponible solo con Git | Recursos/entrega adicional |
|---|---|---|
| M1 | Código, handoff, configuración, catálogo de16 rutas, predicciones y P90 guardados | A debe entregar/adaptar forecast y size_fleet y la página; C recibe e integra. No inventar pronósticos |
| M2 | API, página, transfer_final.pt y resultados/evaluacion.json para recuperar la política de alerta | Una imagen de uso permitido para consultar. No hacen falta nuevos pesos ni ejemplos del dataset |
| M3 | API, página, código y manifiesto de ocho recursos | Copia local de esos ocho archivos exactos. No se recibe ZIP original ni30 checkpoints para servir la app |

Para M2, el entorno editable lee los dos recursos desde modulo2 del checkout.
La rueda de comprobación no los incorpora: el comprobador los copia del checkout
a su instalación temporal. No se generan ni modifican modelos/resultados de B.

Los ocho recursos de M3 y la pregunta pendiente de redistribución se explican en
[recursos_m3.md](recursos_m3.md). No se ofrecen enlaces de descarga públicos ni se
supone que el compañero ya haya recibido una copia.

## 4. Recibir M3 localmente

Con el entorno activado, sustituir el argumento por una carpeta modulo3 local
que contenga los archivos exactos y cuyo uso local esté permitido:

```powershell
python -B tools/integracion/recibir_recursos_m3.py --origen "RUTA_LOCAL_A_MODULO3"
```

Valida todas las huellas antes de copiar. No modifica esperados, no sobrescribe
recursos diferentes y no regenera modelos, codificadores o particiones. Un error
debe conservarse y comunicarse; no arreglarlo entrenando o cambiando el manifiesto.
Los recursos recibidos en el checkout quedan visibles en Git: **no añadirlos al
commit compartido**. El manifiesto ya está versionado; no es uno de los ocho archivos
adicionales. Si se usa una rueda aislada, --destino señala su carpeta modulo3.

## 5. Arrancar

```powershell
python -m streamlit run app/Inicio.py
```

- M1 debe mostrar que el módulo y sus artefactos llegaron, con API/página pendientes.
- M2 debe abrir el selector de imagen, umbral guardado y opacidad. La imagen se
  procesa en memoria; no incluir ejemplos personales en commits o reportes de pruebas.
- M3, tras recibir recursos, debe abrir ID/contexto permitido y perfil nuevo/Type.
  Usa la representante0 prefijada; las preferencias OR+popularidad no heredan las
  métricas offline. Sin recursos debe mostrar ARTEFACTO_AUSENTE, sin resultados ficticios.

## 6. Ejecutar comprobaciones

Solo con Git y dependencias, antes de recibir M3:

```powershell
python -B tools/integracion/verificar_app.py
python -B tools/integracion/verificar_servidor.py
```

El primer comando espera M3 ausente. Después de recibirlo, usar --con-recursos:

```powershell
python -B tools/integracion/verificar_app.py --con-recursos
python -B -m unittest discover -s modulo3/tests -p test_api.py -v
python -B -m unittest discover -s modulo3/tests -p test_pagina_m3.py -v
python -B -m unittest discover -s tools/integracion -p test_recepcion.py -v
```

El test de concordancia con predicciones warm-dev puede omitirse explícitamente
si no están sus resultados locales adicionales; no contar esa omisión como aprobado.
No se necesita esa evidencia dev para recomendar. No ejecutar discover sobre todos
los tests científicos: algunos pertenecen al desarrollo/entrenamiento previo.

Para comprobar una instalación aislada del paquete, con los ocho recursos de origen:

```powershell
python -B tools/integracion/comprobar_recepcion.py --origen-m3 "RUTA_LOCAL_A_MODULO3"
```

Construye desde una copia nueva y acotada de los paquetes declarados, instala
sin resolver dependencias en una carpeta ignorada y prueba fuera de la raíz.
Evita reutilizar un build/lib antiguo; verifica que el manifiesto incluido en la
rueda sea idéntico. Cada intento conserva resultado.json y logs separados bajo
.runtime-integracion/recepcion_v1. No entrena, evalúa prueba o descarga datos/pesos.
Las dependencias existentes se reutilizan: **no equivale a otro equipo**.
La imagen geométrica verifica bytes, EXIF, CPU, alerta y mapa; no desempeño real.

## 7. Qué devolver para acreditar otra máquina

El equipo aún no ha recibido esta evidencia. Registrar, sin credenciales ni datos personales:

- Commit exacto, rama, sistema operativo/arquitectura y versión completa de Python.
- Resultado de preparación, pip check y versiones torch/torchvision/Streamlit;
  indicar build CPU y cualquier error o dependencia adicional.
- Si M3 se recibió: ocho archivos verificados, huella del manifiesto y comando
  usado con la ruta privada ocultada. Si no se recibió, marcarlo pendiente.
- Resultados y omisiones de cada comprobador. No enviar rueda/recursos/modelos
  como parte del informe; revisar los logs antes de compartirlos porque contienen rutas locales.
- Revisión manual: M1 pendiente; M2 subida de imagen propia/permitida, imagen orientada,
  todas las clases, alerta y mapa alineado; M3 consulta existente y perfil nuevo
  con preferencias/lista reducida. Anotar errores y capturas sin información sensible.
- Confirmar que no entrenó, descargó pesos, repitió la evaluación final ni publicó.

En esta máquina se revisaron visualmente los dos flujos M3 y el formulario M2.
El control automatizado del selector de archivos del navegador falló; no se acredita
la subida M2 manual completa con esa revisión. AppTest sí comprobó la página con
bytes reales en memoria y API real. Son evidencias distintas.

Detalle de recepción, incidencias y límites: [recepcion_funcional.md](recepcion_funcional.md).


## Continuación del 1 de diciembre de 2026

La carpeta principal del integrador está en main. Las ramas divergentes y el reporte completo permanecen respaldados; no incorporarlas mediante pull/merge para obtener recursos. El informe M1 disponible es modulo1/informe_cierre_modulo1.md: sus marcadores antiguos ya están resueltos, pero faltan literales IA y revisión normativa. El handoff sigue sin API pública.

Desde Git remoto se reproduce la base del PR1. El nuevo reporte preparado y la guía de alojamiento de esta continuación requieren recibir posteriormente sus commits autorizados: no se presume que ya estén en GitHub. Ver [consolidación](consolidacion_main.md), [reporte](../reporte_compartible/README.md) y [alojamiento preparado](../../deploy/streamlit/README.md).

Comprobación nueva local: 34 tests sin omisiones, rueda e importación externa en el mismo equipo; no prueba en otra máquina. La preparación Linux sigue pendiente. El handoff A propone numpy2.5.5/pandas3.1.1, mientras el entorno común comprobado conserva numpy2.5.3/pandas3.0.5 de B: A debe confirmar el futuro adaptador en el entorno común, sin cambiar paquetes globales ni resultados.
