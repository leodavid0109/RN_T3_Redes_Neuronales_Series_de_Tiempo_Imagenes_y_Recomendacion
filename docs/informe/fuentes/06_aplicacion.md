# 6. Aplicación y alcance funcional {#aplicacion-reproducibilidad}

*Redes neuronales para decisiones* reúne los tres problemas en una aplicación local desarrollada con Streamlit. La navegación distingue demanda y operación, conducción y destinos. Los servicios consultan artefactos entrenados y resultados almacenados: una consulta no inicia entrenamiento ni utiliza objetivos reservados de evaluación.

**Tabla APP-T01. Funciones y alcance de la demostración local**

| Módulo | Función presentada | Alcance de interpretación |
|---|---|---|
| M1: demanda y operación | Pronósticos a treinta días, escenarios de mayor demanda y cálculo documentado de recursos | Los resultados se consultan en el informe; la interfaz de demostración no ejecuta este módulo |
| M2: conducción | Carga de imagen, clase, probabilidades, alerta, mapa Grad-CAM y cambio de umbral | La consulta demuestra el flujo funcional. El desempeño experimental corresponde a las particiones del módulo, no a una flota colombiana |
| M3: destinos | Recomendaciones con contexto, selector de modelos y preferencias para un perfil nuevo | El ordenamiento académico y la política de preferencias se identifican por separado; los puntajes no estiman compras |

*Nota.* Elaboración propia a partir de la ejecución de la aplicación local y de los resultados documentados en cada módulo.

## Consulta de una imagen de conducción

El usuario carga un archivo JPG o PNG y la aplicación aplica el preprocesamiento del modelo guardado. La salida muestra la conducta asignada, las probabilidades de las cinco clases y el puntaje de alerta. Este último es uno menos la probabilidad de conducción segura. La alerta se activa cuando ese puntaje alcanza el umbral configurado.

El control de umbral permite explorar la política de decisión con una misma imagen. Cambiarlo modifica la regla de alerta; no vuelve a entrenar el clasificador. Grad-CAM superpone las regiones asociadas a la clase explicada y permite revisar el resultado con una persona. La imagen se procesa en memoria y no se guarda. La demostración se realizó con una imagen ilustrativa de una persona ficticia; esa consulta no se utiliza como evidencia de exactitud o seguridad operacional.

## Recomendación de un perfil con historial

La consulta comienza al elegir un identificador. La aplicación muestra exclusivamente el contexto disponible en entrenamiento y excluye esos grupos de la lista de candidatos. Después se selecciona la forma de recomendar y la cantidad de destinos. El resultado informa el modelo solicitado, el modelo efectivamente utilizado, el número de candidatos y el tamaño de la lista.

La red representativa corresponde a la semilla 0 fijada antes de observar la prueba. Popularidad y kNN emplean sus artefactos guardados. Si un perfil carece de contexto o de una representación aprendida, el resultado identifica el respaldo de popularidad y explica su causa. La lista no presenta ese respaldo como una personalización neuronal.

## Perfil nuevo y preferencias declaradas

El flujo para un perfil nuevo permite seleccionar una o varias categorías de `Type`. La coincidencia se interpreta con una unión lógica: un destino es elegible si corresponde a cualquiera de los tipos seleccionados. Las coincidencias se ordenan con las frecuencias del entrenamiento. Sin una selección de tipo se utiliza popularidad global.

En el caso ilustrado, seleccionar `Beach` y solicitar $K=2$ produce una coincidencia, Goa Beaches. La aplicación conserva una lista de tamaño uno y muestra el aviso de lista reducida. Esta política responde a la preferencia declarada y evita incorporar opciones de otro tipo para completar artificialmente la cantidad. Como cambia el conjunto de candidatos, se describe como una función de producto y no se le atribuyen las métricas del protocolo académico.

## Reproducción y entorno de consulta

La aplicación se ejecutó en Windows y CPU con Python 3.14.7, Streamlit 1.67.0, PyTorch 2.11.0+cpu y torchvision 0.26.0+cpu. M2 y M3 separan la interfaz de las funciones de inferencia. Los recursos de servicio se validan al cargarlos y una ausencia de artefactos se comunica como error. Estas comprobaciones describen el entorno observado; no constituyen una medición de latencia en vehículos ni una validación en otras plataformas.

El informe web es estático. Su lectura requiere un navegador, sin iniciar la aplicación ni ejecutar experimentos. La publicación de este documento y el alojamiento de la aplicación son operaciones diferentes.
