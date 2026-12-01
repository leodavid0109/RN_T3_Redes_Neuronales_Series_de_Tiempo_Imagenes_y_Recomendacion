# Ocho recursos M3 y aclaración pendiente

La API necesita una copia local de los ocho archivos identificados por el
[manifiesto de servicio](../../modulo3/serving/manifiesto.json). Las huellas
identifican la versión recibida; no se recalculan los esperados para aceptar otra.
No se publica una copia de estos recursos con esta tarea.

| Archivo relativo a modulo3 | Función al recomendar |
|---|---|
| data/processed/protocolo_v1/catalogo.csv | Cinco grupos descriptivos y atributos Type; opciones visibles, sin confirmar entidades físicas |
| data/processed/protocolo_v1/train.csv | Contexto permitido de entrenamiento:552 pares de514 IDs; excluye vistos sin consultar reservas |
| serving/usuarios.json | Registro de IDs reconocidos; sin nombres/correos o roles de evaluación |
| models/referencias_v1/popularidad.json | Frecuencias guardadas de entrenamiento; referencia y respaldo |
| models/referencias_v1/item_knn.json | Similitudes y vecinos de la referencia seleccionada |
| models/neuronal_v1/entradas.json | Vocabularios, contenido Type y correspondencias del modelo guardado |
| models/neuronal_v1/seleccion_final.json | Arquitectura/configuración seleccionadas y trazabilidad; no selecciona con prueba al servir |
| models/neuronal_v1/semillas/s00.pt | Pesos de la representante0 prefijada; no requiere cargar las otras29 redes |

El manifiesto propio ya está en Git y no cuenta como recurso adicional. Solo se
sirven estos archivos: no hace falta ZIP original, nombres/correos, reseñas,
etiquetas retenidas o resultados finales por usuario. La API no ajusta ni descarga.

## Qué sigue sin determinarse

La [auditoría de procedencia](../../modulo3/docs/procedencia.md) registró en la
ficha de Aman Mehra versión1 tres declaraciones: metadatos MIT, descripción CC0 y
apartado Usage con restricción comercial. Esta tarea no volvió a resolver ni
reinterpretó esas declaraciones. **No se concluye automáticamente que compartir
esté prohibido ni autorizado.** Es una incertidumbre documental que debe aclararse.

Pregunta precisa para el publicador o quien pueda acreditar los derechos:

> ¿Qué licencia y condiciones rigen los CSV de la versión1 y su redistribución?
> ¿Cómo se aplican a una entrega pública académica que incluya catálogo agrupado,
> pares con IDs, vocabularios, estadísticas/similitudes y pesos entrenados?
> ¿Qué atribución o restricciones corresponden y cómo se concilian MIT, CC0 y la
> restricción comercial declaradas en la ficha?

Conservar la respuesta o licencia aclaratoria y su alcance. El profesor puede
orientar los criterios y condiciones de entrega académica, pero su orientación
**no sustituye permiso de terceros ni acredita por sí sola derechos del publicador**.
No se presume respuesta del profesor, publicador o integrantes; no se enviaron mensajes.

Mientras se aclara, continúan las comprobaciones locales autorizadas, la revisión
del código y las guías. La incertidumbre no bloquea esas tareas. No preparar enlaces
de descarga públicos, subir recursos a servicios externos ni incorporarlos a commits.
La recepción local documentada en [la guía](guia_companeros.md) comprueba identidad
técnica, no concede permisos de uso o redistribución.
