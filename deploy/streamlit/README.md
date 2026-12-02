# Preparación de Streamlit Community Cloud — sin desplegar

**Actualización de integración:** la aplicación ya dispone de URL en https://rnt3app.streamlit.app/. M1 se incluye en la instalación y M3 se aprovisiona mediante configuración privada. Utilizar [la guía vigente de recursos](RECURSOS_M3.md); el texto inferior conserva el estado histórico de preparación. La prueba de instalación limpia comprobó los tres módulos con recepción privada M3 en este mismo equipo, sin validar una instalación Linux nueva.

Estado 1 de diciembre de 2026: primera opción mantenida. Se preparan dependencias/configuración y recursos; **no se ha validado una instalación Linux ni el alojamiento**. No hay Docker ni Linux/WSL utilizable en esta máquina. No se instalaron.

Actualización documental: Final de B (`1589543`) está integrado mediante merge normal; modifica su reporte/registros y añade un Word, sin cambiar modelos o servicio. Se reutilizan los 34 controles funcionales válidos y se comprobó arranque local en `http://127.0.0.1:8501`; Windows no valida Linux. M1 continúa sin adaptador/API y página propios. La [guía de entregables](../../GUIA_ENTREGABLES.md) distingue informe local completo, compartible y revisión manual. No hay nuevos secretos, recursos públicos, enlaces de descarga ni automatismos de despliegue.

## Entrada, instalación y CPU

Entrada: app/Inicio.py. Desde la raíz, con el entorno Windows CPU activado:

    python -m streamlit run app/Inicio.py --server.address 127.0.0.1

La configuración local .streamlit/config.toml sigue en loopback; no se expuso la app al exterior. El lock requirements-app-cpu.lock.txt se comprobó en Windows x64, Python3.14.7; no es un lock Linux. Se conserva sin actualizar las versiones de B.

El nuevo requirements.txt raíz es una **propuesta Linux x86_64/CPython3.14**, con seis dependencias directas de servicio y paquete editable. torch2.11.0+cpu y torchvision0.26.0+cpu usan URL y digest exactos de las ruedas manylinux_2_28 del índice CPU oficial, consultado sin descargar ruedas. Esto impide resolverlos silenciosamente como CUDA; las restricciones CPU también se mantienen. Las dependencias transitivas Linux aún no tienen un lock verificado. No incluye TensorFlow, torchaudio, scikit-learn/joblib ni herramientas de entrenamiento: la API M2 sirve transfer, las referencias M3 se leen desde JSON y M1 aún no tiene adaptador.

Cuando se disponga de un Linux adecuado y aislado (no disponible en esta máquina):

    python3.14 -m venv .venv-app-cpu
    . .venv-app-cpu/bin/activate
    python -m pip install -r requirements.txt
    python -m pip check
    python -B tools/integracion/verificar_preparacion.py
    python -B tools/integracion/verificar_app.py --con-recursos
    python -m streamlit run app/Inicio.py --server.address 127.0.0.1

No activar entrenamiento ni repetir prueba para resolver incompatibilidades. Comprobar versión, arquitectura, glibc compatible, RAM/pico de carga M2 y tiempo de arranque. Confirmar que Community Cloud ofrece Python3.14 en sus opciones avanzadas; no se conectó un servicio para verificarlo. Si no lo ofrece, el bloqueo es la versión de Python fijada en el paquete: proponer y validar otra versión en una fase explícita, sin cambiarla silenciosamente.

## Escucha en alojamiento

deploy/streamlit/config.toml contiene address=0.0.0.0 para el servidor del alojamiento. **No se copió encima del archivo local**. Cuando se autorice desplegar, activar esa configuración en el checkout destinado al alojamiento o configurar STREAMLIT_SERVER_ADDRESS=0.0.0.0; conciliar el puerto que requiera la plataforma y sus argumentos de arranque.

El comando de servidor preparado es:

    python -m streamlit run app/Inicio.py --server.address 0.0.0.0

Este comando es para alojamiento futuro; no se ejecutó. Community Cloud gestiona su proceso de arranque: revisar sus argumentos efectivos y la prioridad de configuración antes de certificar acceso. Mantener loopback explícito en las pruebas locales.

## Recursos por módulo

- **M1:** handoff, catálogo de16 rutas, CSV comprimidos de pronósticos y P90 y configuración operativa ya están en Git. Aún se necesita de A forecast/size_fleet y página/controles acordados o una entrega explícita de adaptador. La opción de consumo de CSV evita TensorFlow; C no implementa su lógica científica para cerrar el hueco.
- **M2:** modulo2/models/transfer_final.pt y modulo2/resultados/evaluacion.json, presentes en Git desde B. La API reconstruye sin pesos preentrenados descargados, carga CPU y conserva alerta0,82 según su política. Git no acredita por sí solo permiso para alojar pesos/datos. No añadir imágenes de State Farm de ejemplo.
- **M3:** ocho archivos adicionales definidos en modulo3/serving/manifiesto.json: catálogo, train, frecuencias, kNN, vocabularios, selección, representante0 y registro de IDs. Recepción local:

      python -B tools/integracion/recibir_recursos_m3.py --origen "CARPETA_LOCAL_MODULO3"

  Deben aprovisionarse por un canal autorizado **antes de servir**. No se creó un canal externo, enlace público, descarga automática ni datos de sustitución. Sin ellos se muestra el error de artefactos ausentes. No copiar30 redes para servir.

La aclaración de condiciones del dataset turístico y de procedencia State Farm sigue pendiente. No se declara prohibición ni autorización automática. La consulta al profesor orienta la entrega académica, no concede derechos de terceros.

## Variables y secretos

Las APIs actuales no requieren claves externas. app/enlaces.toml contiene URLs de reporte/videos vacías mientras no existan. No hay valores reales de secretos versionados. Si se acuerda un canal privado para recursos, definir en esa tarea su autenticación/provisión; no inventar aquí claves o nombres de variables consumidos por código inexistente. Un eventual .streamlit/secrets.toml local queda excluido específicamente.

No se añadieron workflows ni se conectó Community Cloud/GitHub Pages. Enviar cambios a main no debe considerarse autorización para publicar.

## Criterios pendientes antes del despliegue

1. Revisión de redistribución/provisión de recursos y de material ya presente en Git.
2. Instalación y controles en Linux con Python disponible; registrar resolución y medidas de recursos.
3. Recepción funcional M1 o alcance parcial acordado y visible.
4. Prueba de M2/M3 en otro equipo, revisión humana y enlaces/videos finales.
5. Aprobación expresa para activar configuración de alojamiento y publicar.

Fuentes primarias consultadas: [dependencias Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), [configuración Streamlit](https://docs.streamlit.io/develop/api-reference/configuration/config.toml), [índice torch CPU](https://download.pytorch.org/whl/cpu/torch/), [índice torchvision CPU](https://download.pytorch.org/whl/cpu/torchvision/). Existencia de ruedas no acredita compatibilidad del conjunto ni recursos suficientes en Cloud.
