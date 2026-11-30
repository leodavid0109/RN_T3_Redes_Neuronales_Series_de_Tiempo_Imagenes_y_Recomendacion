# Diccionario de variables — Dataset de operación de pasajeros

Fuente: Diccionario de variables publicado en el portal de descarga del conjunto de datos de operación en terminales de transporte terrestre de pasajeros.

| Variable | Nombre API | Descripción oficial | Tipo |
|---|---|---|---|
| TERMINAL | terminal | Corresponde a la sede del terminal desde donde se realizan y reportan los despachos | Texto |
| CLASE_VEHICULO | clase_vehiculo | Identificador numérico dado por el RUNT | Texto |
| NIVEL_SERVICIO | nivel_servicio | 1 BÁSICO - CORRIENTE, 2 LUJO, 3 CORRIENTE DIRECTO | Texto |
| MUNICIPIO_ORIGEN_RUTA | municipio_origen_ruta | Código Divipola del municipio de origen de la ruta | Texto |
| MUNICIPIO_DESTINO_RUTA | municipio_destino_ruta | Código Divipola del departamento de destino de la ruta | Texto |
| FECHA_DESPACHO | fecha_despacho | Fecha de realización del despacho. Date (DD/MM/YYYY) | Marca de tiempo variable |
| HORA_DESPACHO | hora_despacho | Hora 24H (hh) | Texto |
| TIPO_DESPACHO | tipo_despacho | 1 = Si el despacho de la ruta es en origen, y 2 = Si el despacho de la ruta es en tránsito | Texto |
| DESPACHOS | despachos | Número de vehículos de transporte de pasajeros por carretera que salen desde la terminal | Número |
| PASAJEROS | pasajeros | Número de pasajeros que abordaron viaje desde la terminal de transporte. Las terminales de salida deben reportar los pasajeros que abordaron el vehículo en dicha terminal. | Número |

Nota: Las descripciones anteriores se transcriben del diccionario del dataset. No representan interpretaciones adicionales ni verificaciones independientes de los datos.