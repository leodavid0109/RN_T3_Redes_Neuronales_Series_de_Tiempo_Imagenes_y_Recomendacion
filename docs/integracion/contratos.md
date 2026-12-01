# Contrato documental de integración

Estado: documento de coordinación. No acredita aceptación del equipo, implementación de interfaces ni funcionamiento de la aplicación. Los detalles nuevos permanecen pendientes de confirmación. Las entregas se siguen en el [registro de recepción](entregas.md).

**Actualización 2026-11-30:** las decisiones de integración de la sección 6 fueron adoptadas por persona C por instrucción del usuario. Las propuestas y estados de las secciones 1–5 se conservan como historia y se interpretan con esa actualización. No se inventan confirmaciones de A/B ni se considera completa la aplicación por disponer de un cascarón.

## 1. Responsabilidades y trazabilidad

### Fuentes y alcance

- **E — Enunciado oficial:** `Trabajo 03 Redes neuronales para series de tiempo, imágenes y recomendación.pdf`, documento de 11 páginas situado fuera del repositorio. M1: pp. 2–4; M2: pp. 4–5; M3: pp. 5–7; aplicación y comparación: p. 7; reporte y entorno: p. 8; reproducibilidad y videos: p. 9; hallazgos y sustentación: pp. 9–11.
- **D — Distribución registrada:** `reparticion redes neuronales 3.pdf`, documento de 5 páginas situado fuera del repositorio. Responsables: pp. 1–2; tareas comunes y contratos: pp. 3–4; contingencia y revisión cruzada: p. 5.
- **M — Matriz operativa:** [matriz de cumplimiento](../../outputs/matrices_trabajo3/Matrices_cumplimiento_Trabajo3_PersonaC.xlsx), hojas «Persona C» y «General». Sus comprobaciones concretan requisitos; no agregan mínimos oficiales. El archivo se encontró sin seguimiento de Git y no se modifica aquí.
- **P — Propuesta técnica nueva:** especificación de este documento que no consta con ese detalle en E/D. Requiere decisión del equipo antes de adoptarse.

Los IDs C y M3 corresponden a «Persona C»; los IDs M1, M2 y T permiten seguir dependencias en «General». Los PDF se identifican por nombre y página: no se crean enlaces internos a copias inexistentes ni se atribuyen a este repositorio.

### Responsables

| Compromiso y origen | Implementación y entrega | Integración | Verificación y corrección | IDs |
|---|---|---|---|---|
| M1 completo y su API/página. E pp. 2–4,7; D pp. 1–4. | A entrega datos procesados, modelos, código, configuración, página, texto y evidencias. | C conecta la entrega al entorno, navegación y comandos comunes. | A demuestra su módulo y corrige lógica/modelos; C comprueba el flujo integrado. B realiza revisión cruzada. | C-03, C-08, C-14; T-18, T-25; M1-01 a M1-20. |
| M2 completo y su API/página. E pp. 4–5,7; D pp. 1–4. | B entrega los componentes de M2. | C integra la entrega. | C revisa en lectura y registra observaciones; B responde y corrige; C comprueba integración. | C-03, C-09, C-30; T-19, T-25; M2-01 a M2-14. |
| M3 completo y su API/página. E pp. 5–7; D pp. 1–4. | C implementa y entrega M3 de principio a fin. | C conecta M3 a la infraestructura común. | C aporta evidencia; A revisa M3 y C resuelve observaciones. | M3-01 a M3-21; C-06, C-07, C-12 a C-21, C-31; T-20. |
| Raíz, entorno, contratos, cascarón y despliegue. D pp. 1,3–4; E pp. 7–9. | C mantiene archivos comunes; cada dueño declara dependencias e implementa sus adaptadores/páginas. | C. | C verifica conjuntamente con A/B; una propuesta documental no confirma compatibilidad. | C-01 a C-05, C-10, C-11, C-14, C-29; T-01, T-13 a T-17, T-21. |
| Matemática común y ética. E p. 8; D pp. 1–3,5. | B redacta la matemática común y el marco ético. A/B/C redactan matemática y ética propias; A/C informan técnicas a B. | C ensambla los textos; B mantiene coherencia del marco. | Cada autor respalda sus afirmaciones; C comprueba integridad y B ajusta el texto común. | C-16 a C-18, C-22; T-06, T-07. |
| Blog, numeración, bibliografía, IA y hallazgos. E pp. 8–10; D pp. 2–4. | Cada dueño entrega sección autónoma, captions, bibliografía verificada, prompts y hallazgos auténticos. | C consolida y publica el conjunto. | Autores corrigen contenido propio; C revisa cobertura, formato, enlaces y correspondencia entre piezas. | C-15, C-16, C-19 a C-26; T-08 a T-12. |
| Videos, prueba externa y sustentación. E pp. 9–11; D pp. 2–5. | Cada persona graba su video individual y clips; C ensambla el promocional. | C enlaza videos y coordina prueba externa; A/B participan. | Cada integrante demuestra aportes y puede explicar los tres módulos. | C-27 a C-32; T-21 a T-25. |
| Apoyo aislado de C a M1. D p. 5. | A conserva propiedad de M1. C solo apoya sensibilidad/temporada alta si existe acuerdo expreso y consume la API de A. | Según alcance activado. | Registrar activación y límites antes de intervenir. | C-33. **Condicional; fuera de la carga base.** |

### Mínimos oficiales frente a convenciones internas

| Tema | E: requisito oficial | D/M: acuerdo o criterio operativo |
|---|---|---|
| Comparación | Mismos datos/preprocesamiento/particiones por módulo; presupuesto de búsqueda explícito y parámetros entrenables. | M3-06 concreta candidatos, relevancia, K y exclusión de vistos. Se documentan diferencias propias de arquitectura. |
| Repeticiones | Al menos 30 semillas distintas para la configuración final de cada red; media, desviación, mejor y peor de cada métrica. | D propone semillas 0–29 y una semilla global documentada. La búsqueda no sustituye repeticiones finales. |
| Hallazgos | Al menos cinco totales, uno por módulo y tres categorías; seis campos por hallazgo. Si no se alcanzan, documentar verificaciones y resultados, sin fabricar. | D propone al menos dos por persona. No es un mínimo oficial de seis ni permite compensar módulos ausentes con más hallazgos de otro. |
| Aplicación | Pública, tres módulos, modelos guardados, sin reentrenamiento y un comando local. | D propone `api.py` por módulo y páginas separadas. Framework, formatos exactos y alojamiento siguen pendientes. |
| Ejecución | Un comando por experimento, parámetros externos y demo por módulo menor de 120 s; prueba en otra máquina. | D propone `make mN-demo`, `make mN-full`, `make mN-figs`. No existen como lanzador común en el estado inspeccionado. |
| Entorno | Versiones fijas. | D registra Python/PyTorch comunes y requirements raíz que incluye los de cada módulo. No hay versión común confirmada en esta documentación. |

Los hitos «día 0/2/3» del reparto son relativos. Aquí no se convierten en fechas ni compromisos de duración.

## 2. Interfaces mínimas

### Estado y convenciones propuestas

**D pp. 3–4 registra los nombres y formas generales de las seis funciones siguientes.** La inspección previa no localizó `api.py` ni páginas de ninguno de los módulos, ni implementación de M1/M3. El código experimental de M2 no acredita esas API.

**P:** las firmas detalladas, nombres adicionales de columnas, tipos, unidades de intercambio, validaciones y códigos de error descritos abajo son propuestas, no interfaces ya implementadas o aprobadas.

- Interfaz propuesta: funciones Python locales; no se presupone HTTP ni servicio publicado por módulo.
- `Tabla[T]` significa tabla con columnas de un registro T. D usa `df`; confirmar si se adopta pandas DataFrame y cómo se serializa para la aplicación. No se fija biblioteca nueva aquí.
- IDs: cadenas opacas del catálogo, sin datos personales. No convertir automáticamente un usuario desconocido en un perfil nuevo.
- Fechas: cadena ISO `AAAA-MM-DD`, sin componente horario. A debe precisar fecha de corte y primer día pronosticado en configuración/metadatos.
- Valores numéricos de salida: finitos; las probabilidades están en [0,1]. El score M3 tiene escala documentada y no se presupone probabilidad de compra.
- Datos ausentes: declararlos; no reemplazarlos silenciosamente por ceros, historiales inventados o resultados simulados.
- **Errores P:** describir un código estable y un mensaje comprensible. Propuesta para Python: `ValueError` para entradas inválidas, `KeyError` para IDs desconocidos y `FileNotFoundError`/`RuntimeError` para artefactos ausentes o incompatibles. La representación final de errores y su traducción a la UI están pendientes. No devolver una lista vacía como sustituto de un error de carga.
- Los ejemplos son esquemas ilustrativos con variables simbólicas, no resultados del proyecto ni pruebas ejecutadas. Los valores como K=5 o cuantil=0.90 son ejemplos de entrada, no configuraciones finales acordadas. No muestran registros reales.

### M1: `forecast`

**Fuente D:** `forecast(ruta, cuantil) -> df[fecha, p50, p90, ...]`. **E p. 7:** pronóstico a 30 días y visualización de incertidumbre. **Responsable:** A implementa/entrega; C integra/comprueba. **IDs:** C-03, C-08; M1-08, M1-10 a M1-12; T-18.

**Firma P:** `forecast(ruta: str, cuantil: float) -> Tabla[PronosticoDia]`.

| Elemento P | Tipo y significado | Unidad/regla |
|---|---|---|
| `ruta` | `str`, ID de ruta y sentido del catálogo de A. | La orientación debe ser inequívoca. |
| `cuantil` | `float`, nivel solicitado, 0 < q < 1. | Solo aceptar niveles que el modelo realmente soporte; no interpolar o inventar incertidumbre sin método documentado. |
| `fecha` | `str` ISO por registro. | 30 fechas diarias consecutivas posteriores al corte declarado. |
| `demanda_puntual` | `float` no negativo. | Pasajeros/día para esa ruta. A documenta estimador puntual; no asumir que P50 es una media. |
| `demanda_cuantil`, `cuantil` | `float` no negativo y nivel q. | Pasajeros/día y nivel del cuantil. El cuantil alto no se presenta como intervalo bilateral. |
| `p50`, `p90` | Columnas nombradas en D. | Si existen, corresponden a esos niveles; confirmar el mapeo con las columnas P y qué cuantiles se ofrecen. |

Errores P: `RUTA_DESCONOCIDA`, `CUANTIL_INVALIDO`, `CUANTIL_NO_DISPONIBLE`, `ARTEFACTO_AUSENTE`, `ARTEFACTO_INCOMPATIBLE`, `HORIZONTE_NO_DISPONIBLE`. No entrenar para satisfacer un cuantil solicitado.

```python
# Esquema; ruta_valida, fecha_iso, puntual y alto se definen en la entrega de A.
pronostico = forecast(ruta=ruta_valida, cuantil=0.90)
# 30 registros; representación de uno:
# {"fecha": fecha_iso, "demanda_puntual": puntual,
#  "demanda_cuantil": alto, "cuantil": 0.90}
```

Pendiente de A/equipo: catálogo de rutas, corte, niveles soportados, mapeo de columnas y separación entre configuración de entrenamiento e inferencia. No se impone un número de rutas nuevo.

### M1: `size_fleet`

**Fuente D:** `size_fleet(df, config) -> df[fecha, despachos, vehiculos, conductores]`, función pura y rápida. **E pp. 3,7:** dimensionamiento y al menos dos controles operativos. **IDs:** C-03, C-08; M1-13 a M1-18; T-18.

**Firma P:** `size_fleet(df: Tabla[PronosticoDia], config: dict) -> Tabla[OperacionDia]`.

- Entrada `df`: salida validada de `forecast`, con ruta/sentido inequívocos mediante contexto o columna acordada. **P:** `config.demanda_base` selecciona `demanda_puntual` o `demanda_cuantil`, sin volver a pronosticar.
- Entrada `config`: parámetros operativos con unidad y fuente. Esquema P: capacidad en pasajeros/vehículo; ocupación objetivo en (0,1]; ciclo en horas/vuelta; operación en horas/día; jornada y descansos con su periodo explícito; ausentismo como fracción [0,1); costos con moneda y unidad declaradas. A define claves finales y fórmulas, tratamiento de regresos y normativa de fuente primaria. No se fijan valores ni normas aquí.
- Salida: `fecha: str`; `despachos`, `vehiculos`, `conductores: int` no negativos. Unidades: despachos/día, vehículos requeridos/día y conductores requeridos/día según la cobertura de turnos documentada. Conservar relación con ruta y demanda usada.
- Errores P: `TABLA_INVALIDA`, `PARAMETRO_FALTANTE`, `PARAMETRO_FUERA_DE_RANGO`, `UNIDADES_INCOMPATIBLES`. Explicar el campo y rango; no aplicar valores ocultos de respaldo.

```python
# Esquema: configuracion_operativa contiene parámetros documentados por A.
plan = size_fleet(df=pronostico, config=configuracion_operativa)
# Cada registro: {"fecha": fecha_iso, "despachos": n_despachos,
#                "vehiculos": n_vehiculos, "conductores": n_conductores}
```

Pendiente: claves finales, redondeos, dos controles de la página y evidencia de que sus cambios actualizan el plan. Si se ofrece cuantil como control, depende de los niveles soportados por `forecast`.

### M2: `predict`

**Fuente D:** `predict(imagen, umbral) -> {clase, probabilidades, alerta, gradcam}`. **E p. 7:** imagen, clase, probabilidades por clase, alerta y mapa. **Responsable:** B entrega; C integra/revisa. **IDs:** C-03, C-09, C-30; M2-07, M2-09, M2-10; T-19.

**Firma P:** `predict(imagen: bytes, umbral: float) -> dict`.

| Elemento P | Tipo | Regla/unidad |
|---|---|---|
| `imagen` | Bytes de una imagen codificada; no una ruta arbitraria del usuario. | B define formatos, tamaño máximo, decodificación, orientación, RGB, geometría y normalización acordes con el modelo. |
| `umbral` | `float` en [0,1]. | Umbral del score de distracción definido por B. |
| `clase` | `str`, clave de etiqueta canónica. | Debe pertenecer al mismo catálogo que las probabilidades. |
| `probabilidades` | `dict[str, float]`. | Todas las clases, valores [0,1], suma 1 dentro de tolerancia numérica acordada. No afirmar calibración sin evaluación. |
| `alerta` | `bool`. | Propuesta: `1 - P(conduccion_segura) >= umbral`; confirmar política y regla en el límite. El código de evaluación M2 usa el score complementario, pero no acredita una API. |
| `gradcam` | Matriz numérica H×W, valores [0,1]. | Propuesta: mapa alineado con imagen orientada; B declara clase objetivo y transformación espacial. Codificación de transporte y metadatos pendientes. |

Errores P: `IMAGEN_INVALIDA`, `FORMATO_NO_ADMITIDO`, `IMAGEN_DEMASIADO_GRANDE`, `UMBRAL_INVALIDO`, `ARTEFACTO_AUSENTE`, `ARTEFACTO_INCOMPATIBLE`, `MAPA_NO_DISPONIBLE`. No declarar flujo completo si falta el mapa.

```python
# Esquema: bytes_imagen procede de una entrada válida y limitada por la página.
resultado = predict(imagen=bytes_imagen, umbral=umbral_elegido)
# {"clase": etiqueta, "probabilidades": probabilidades_por_clase,
#  "alerta": decision_booleana, "gradcam": matriz_alineada}
```

Pendiente de B: firma final, clases/orden, tolerancia, política y umbral operativo justificados, objetivo del mapa, límites de imagen y carga local comprobada. La política no se selecciona observando resultados de prueba.

### M3: `list_preferences`

**Fuente D:** `list_preferences()`; **E p. 7:** listado seleccionable que afecte recomendaciones. **Responsable:** C. **IDs:** C-03, C-06, C-07; M3-01, M3-09, M3-16; T-20.

**Firma P:** `list_preferences() -> list[dict]`.

- Sin entradas. Salida P: elementos `{id: str, nombre: str, categoria: str}` de un vocabulario local. Categoría describe el atributo real del dataset; no se inventa antes de inspeccionarlo.
- Sin unidades físicas. IDs estables que `recommend` acepta. Debe documentarse selección múltiple, compatibilidad y opcionalidad de preferencias.
- Errores P: `CATALOGO_AUSENTE`, `CATALOGO_INCOMPATIBLE`; no sustituir un catálogo faltante por preferencias ficticias.

```python
preferencias = list_preferences()
# [{"id": id_preferencia, "nombre": etiqueta_visible, "categoria": atributo_real}, ...]
```

Pendiente: variables realmente disponibles, vocabulario, traducción de etiquetas y tratamiento de desconocidos. La existencia de un selector no acredita que la red utilice contenido.

### M3: `get_history`

**Fuente D:** `get_history(user_id)`; **E p. 7:** historial junto con recomendaciones. **IDs:** C-03, C-06, C-07; M3-03, M3-05, M3-15, M3-16; T-20.

**Firma P:** `get_history(user_id: str | None) -> Tabla[InteraccionVisible]`.

- `user_id`: ID existente; **P:** `None` representa explícitamente un perfil nuevo y devuelve tabla vacía con esquema, sin persistir un usuario.
- Salida P: `destino_id: str`, `destino: str`, `calificacion: float | null`, `fecha: str | null`. Escala de calificación según fuente; fecha solo si existe. Confirmar cómo representar interacciones sin calificación.
- El historial visible debe tener una política explícita de corte. **P:** usar historial permitido por el protocolo para las demostraciones evaluadas; no exponer interacciones reservadas al inferir durante evaluación. Separar una eventual modalidad posterior con más datos de los resultados académicos reportados.
- Errores P: `USUARIO_DESCONOCIDO`, `HISTORIAL_AUSENTE`, `ARTEFACTO_INCOMPATIBLE`. Un ID desconocido no devuelve un historial nuevo ficticio.

```python
historial = get_history(user_id=usuario_existente)
# Registros: {"destino_id": id_destino, "destino": nombre_destino,
#            "calificacion": valor_o_none, "fecha": fecha_o_none}
historial_nuevo = get_history(user_id=None)
# Tabla vacía: el perfil nuevo no tiene historial.
```

Pendiente: esquema/escala reales, fecha/corte disponibles y política de exposición de historial y privacidad.

### M3: `recommend`

**Fuente D:** `recommend(user_id | perfil, K) -> df[destino, score]`. **E pp. 6–7:** usuario existente o perfil nuevo, preferencias e historial. **IDs:** C-03, C-06, C-07; M3-06, M3-09, M3-13, M3-16; T-20.

**Firma P:** `recommend(usuario_o_perfil: str | dict, K: int) -> Tabla[Recomendacion]`.

- Entrada `str`: ID existente; contenido y antecedentes permitidos se recuperan localmente. Entrada `dict`: **P:** `{user_id: str | None, preferencias: list[str]}`. Con `user_id=None` es perfil nuevo; con ID válido permite preferencias explícitas de un usuario existente. Confirmar política de combinación; no reutilizar embeddings personales aprendidos para simular usuarios nuevos.
- K: entero positivo, excluir booleanos; no superior al número de candidatos elegibles. **P:** rechazar K excesivo con límite disponible en el mensaje, sin rellenar con repetidos. Confirmar comportamiento final y límite de UI.
- Salida P: `destino_id: str`, `destino: str`, `score: float` finito, `posicion: int` desde 1. D solo nombra destino/score; ID y posición son extensiones propuestas. Orden descendente de score; desempate estable propuesto por ID; destinos únicos y permitidos por el protocolo.
- Sin unidades físicas en score. Documentar su función/escala por modelo y estrategia de usuario nuevo. No comparar scores entre modelos como si compartieran calibración ni interpretarlos como conversiones.
- Errores P: `USUARIO_DESCONOCIDO`, `PERFIL_INVALIDO`, `PREFERENCIA_DESCONOCIDA`, `K_INVALIDO`, `K_SUPERA_CANDIDATOS`, `SIN_CANDIDATOS`, `ARTEFACTO_AUSENTE`, `ARTEFACTO_INCOMPATIBLE`. La ausencia de preferencias sigue una estrategia explícita, pendiente de elegir.

```python
lista_existente = recommend(usuario_o_perfil=usuario_existente, K=5)
lista_nueva = recommend(
    usuario_o_perfil={"user_id": None, "preferencias": preferencias_elegidas}, K=5
)
# Registros: {"destino_id": id_destino, "destino": nombre_destino,
#            "score": puntuacion, "posicion": posicion}
# Ejemplo requiere al menos cinco candidatos elegibles; no es una salida real.
```

Pendiente de C: relevancia, candidatos, vistos, K, atributos, puntuación, desempate y al menos dos estrategias evaluadas de usuarios nuevos. Estos puntos pueden resolverse en M3 sin esperar modelos M1/M2.

## 3. Artefactos y ejecución

### Paquete de recepción por módulo

**E pp. 8–9:** datos procesados locales, modelos guardados, figuras regenerables, versiones fijas y semillas documentadas. **D pp. 2–4:** cada dueño entrega su módulo. **P:** organizar la recepción mediante un manifiesto lógico; su formato/archivo físico queda pendiente. IDs: C-02, C-12 a C-15, C-29; T-02 a T-04, T-14 a T-16.

| Pieza exigida para recepción | Evidencia y propuesta de detalle | Responsable |
|---|---|---|
| Identidad del modelo | Familia, arquitectura, configuración final, semilla, archivo, procedencia y relación con resultados. P: registrar identificador o hash de configuración/splits/artefacto para detectar mezclas. | Dueño del módulo. |
| Configuración | Entrenamiento, inferencia y negocio diferenciados; parámetros y unidades explícitos. Sin valores normativos o versiones inventados. | Dueño; C consolida convenciones. |
| Preprocesamiento | Transformaciones, orden, parámetros aprendidos, ajuste solo con entrenamiento y procedimiento idéntico en inferencia. | Dueño. |
| Etiquetas/codificadores | M1: catálogo de rutas/sentidos y transformaciones; M2: clases/orden, geometría/normalización; M3: usuarios/destinos, vocabulario de contenido y desconocidos. | A/B/C, respectivamente. |
| Datos locales | Datos procesados que usan los modelos, splits y catálogos. M3 añade historial permitido. Si corresponde, compresión y procedimiento de obtención. No pedir descarga para el uso normal. | Dueño entrega; C comprueba disponibilidad. |
| Entorno | Versiones fijas, Python/framework, plataforma y procedimiento CPU/GPU documentados. D propone un entorno común; versiones y compatibilidad aún pendientes. | Dueño declara; C integra; dueños resuelven incompatibilidades propias. |
| Carga | Instrucciones locales, rutas relativas, construcción de arquitectura y lectura de pesos sin inicializaciones descargadas. Comprobar que no entrena ni escribe resultados al interactuar. | Dueño implementa; C acepta integración tras comprobación. |
| Resultados/figuras | Predicciones, métricas y registros que permitan regenerar figuras sin entrenar; semillas completas y búsqueda diferenciadas. | Dueño. |
| Ejemplos/errores | Entrada válida por flujo, entradas inválidas y resultado esperado de validación; no sustituir evidencia por archivos vacíos o ejemplos simulados. | Dueño; C revisa el contrato. |

La existencia de un checkpoint, CSV o página solo permite registrar un candidato. La carga real, compatibilidad, correspondencia modelo/resultado y demo necesitan evidencia adicional. No se carga un modelo serializado en esta etapa documental.

### Clases de comandos

| Uso | Comportamiento esperado | Situación y origen |
|---|---|---|
| Entrenamiento/búsqueda/finales | Puede generar pesos, métricas y registros; parámetros externos. Mantener búsqueda separada de las 30 semillas finales. | E pp. 7–9. Cada dueño expone comandos. No se ejecutan aquí. |
| Demostración académica | Flujo real declarado, un comando por módulo y duración medida menor de 120 s. Si reduce épocas/datos, declararlo; no usar stubs como demo del modelo. | E p. 9. Falta acreditar comandos/duraciones de la entrega conjunta. |
| Figuras | Leer artefactos guardados y regenerar figuras, sin reentrenar. Puede escribir únicamente las salidas declaradas. | E p. 9. Declarar insumos y comandos por grupo de figuras. |
| Inicio de aplicación | Un comando local abre los tres módulos; interacciones usan modelos guardados, sin entrenar ni descargar datos/pesos. | E p. 7; D pp. 3–4. Entrada/framework aún pendientes. |

D propone los alias `make mN-demo`, `make mN-full` y `make mN-figs`; son nombres registrados, no comandos disponibles ni elección definitiva de lanzador. Confirmar alternativa portable para el entorno del equipo.

**Hecho observado en M2:** [run.py](../../modulo2/run.py) ofrece pasos `entrenar`, `busqueda`, `semillas`, `figuras` y `evaluacion`, además del flujo de datos; admite `--config`/`--set` y escribe configuración efectiva. No ofrece alias explícitos demo/full ni arranque de aplicación. No usar sus pasos experimentales como si fueran una API sin efectos laterales. El [README M2](../../modulo2/README.md) y los [captions](../../modulo2/figuras/captions.md) necesitan reconciliarse con esos pasos por B.

## 4. Integración progresiva

**D pp. 3–4** registra stubs por módulo y cascarón temprano. **P:** aplicar el siguiente procedimiento y registrar evidencia en [entregas](entregas.md). IDs: C-03, C-04, C-06 a C-11, C-29 a C-31.

1. **Contrato documentado:** acordar esquema y ejemplos. Una propuesta pendiente no pasa automáticamente a acuerdo confirmado.
2. **Stub entregado:** cada dueño aporta su adaptador simulado y C el de M3. P: declarar modo `simulado` en configuración/metadatos y mostrar «Datos simulados: sin inferencia de modelo» en cada flujo afectado. No inventar métricas o conversiones para presentarlas como resultados.
3. **Cascarón conectado:** C verifica navegación, entradas/errores y esquema con stubs identificados. Esto acredita solo integración estructural.
4. **Adaptador real candidato:** el dueño sustituye el origen simulado por carga local de artefactos manteniendo el contrato acordado. Adjunta identidad de modelo, configuración, preprocesamiento y ejemplos reales. Los cambios de interfaz se registran y revisan con consumidores antes de adoptarse.
5. **Recepción funcional:** dueño y C comprueban flujo completo y errores en el entorno acordado, con evidencia. Las correcciones internas corresponden al dueño; C corrige infraestructura común.
6. **Entrega final:** los tres flujos obligatorios deben usar modelos guardados. Un stub no satisface el requisito aunque esté señalado. P: retirar los stubs de las rutas finales; si se conservan ejemplos simulados auxiliares, mantenerlos separados y señalados, fuera del flujo evaluado. Ninguna sustitución silenciosa por datos falsos cuando falle la carga.
7. **Verificación conjunta y publicación:** medir demos, regenerar figuras, probar clon limpio en otra máquina y comprobar despliegue/enlaces. No registrar como realizado un paso planeado.

M3 puede avanzar con su propio dataset, partición, ranking, referencias y contenido. No consume predicciones M1 ni clasificaciones M2 como dependencia base. La simulación de integración tampoco justifica postergar la implementación propia de M3.

## 5. Decisiones pendientes del equipo

Todos los puntos siguientes están **pendientes**, sin aprobación implícita por este documento.

| Clave | Decisión | Participantes | IDs afectados |
|---|---|---|---|
| P-01 | Confirmar tipos/tablas, errores, firmas y ejemplos propuestos; delimitar extensiones de las funciones de D. | A/B/C. | C-01, C-03. |
| P-02 | Framework de aplicación, entrada local, lanzador portable y alojamiento/recursos. | C coordina; A/B aportan restricciones. | C-04, C-10, C-11, C-14. |
| P-03 | Python/PyTorch y versiones comunes, plataforma CPU/GPU y estrategia de distribución de pesos. | A/B/C. | C-02, C-12, C-29. |
| P-04 | Corte, catálogo de rutas, columnas, cuantiles soportados, parámetros/unidades y dos controles M1. | A define; C confirma consumo. | C-03, C-08. |
| P-05 | Formatos/límites de imagen, etiquetas, mapa, tolerancias y política/umbral M2; responder observaciones del registro. | B define/corrige; C revisa integración. | C-03, C-09, C-30. |
| P-06 | Dataset/escala/contenido M3, relevancia/candidatos/K, historial visible, desconocidos, scores y estrategias nuevas. | C define M3; equipo confirma interfaz compartida. | M3-01 a M3-18; C-06, C-07. |
| P-07 | Convención de configuración, manifiesto, identificación de stubs, captions, evidencias y control de cambios. | C propone; A/B/C acuerdan. | C-04, C-05, C-12, C-23. |
| P-08 | Recepción de textos, bibliografía, originales de IA, hallazgos, clips y cobertura de matemática/ética comunes. | Cada autor entrega; B redacta partes comunes; C ensambla. | C-16 a C-28. |
| P-09 | Máquina externa y procedimiento de aceptación, revisión cruzada y ensayo. | C coordina; A/B participan. | C-29 a C-32. |

C-33 permanece condicional: cualquier activación requiere otro acuerdo expreso con A, alcance acotado y su API disponible. No se considera una decisión ya tomada ni un bloqueo para empezar M3.

## 6. Decisiones adoptadas por C para integración — 2026-11-30

Origen **U**: instrucción explícita del usuario/persona C en esta fase. Son decisiones operativas de integración, diferenciadas de E (mínimos oficiales), D (distribución previa), M (criterios de matriz) y propuestas restantes. No acreditan aceptación o entrega de A/B. Fecha de entrega indicada: **1 de diciembre de 2026**; recepción documental prevista: **30 de noviembre**; comprobación final prevista: **1 de diciembre**, sin inventar horas ni registrar esas actividades como realizadas.

| Decisión vigente | Alcance y responsable | Trazabilidad y pendientes |
|---|---|---|
| Aplicación CPU con Python 3.14, Streamlit 1.67.0, torch 2.11.0 y torchvision 0.26.0 | C prepara un entorno aislado. Se requieren builds `2.11.0+cpu` y `0.26.0+cpu` del índice oficial. Parche e importaciones se registran en evidencias, no se infiere compatibilidad por números | P-02/P-03 adoptadas para esta fase; C-02, C-10, C-29. GPU de B conserva su entorno documentado, sin reemplazo |
| Entrada y páginas | `app/Inicio.py`; `app/pages/1_demanda.py`, `2_conduccion.py`, `3_recomendacion.py`; interfaz española, navegación lateral y estilo común | C mantiene cascarón; cada dueño entrega/corrige API y página funcional de su módulo. C-04, C-07 a C-10 |
| Inicio desde raíz | Con entorno activado: `python -m streamlit run app/Inicio.py` | Comandos principales Python, sin dependencia de Make. P-02 y parte C-14; no sustituye demos científicas |
| Paquete e imports | Instalación editable mediante pyproject; importaciones públicas previstas `from moduloN.api import ...`, APIs independientes de Streamlit, sin repartir cambios de sys.path en páginas | C integra empaquetado, A/B/C implementan su API. Si aparece un módulo nuevo, reinstalar paquete y comprobar sus imports. C-02/C-03 |
| Carga diferida | Inicio y navegación no cargan todos los modelos. Una ausencia de API se muestra como pendiente, sin resultados ficticios | C-04, C-08/C-09. Las pruebas CPU son herramientas separadas, no una API científica sustituta |
| Reporte | Secciones Markdown y bibliografía .bib; ensamblaje previsto con Quarto y CSL APA 7; publicación prevista en GitHub Pages | C ensambla, autores entregan; B redacta matemática común y marco ético. C-22/C-24. Quarto/CSL/publicación aún no implementados por esta fase |
| Alojamiento | Streamlit Community Cloud previsto | C-11; recursos, sistema operativo, versiones instalables y configuración pendientes. El entorno Windows local no certifica ese alojamiento |
| Revisión cruzada | B revisa M1; C revisa M2; A revisa M3 | P-09: reparto adoptado, revisiones/recepción funcional aún requieren evidencia. Dueños corrigen sus módulos; C comprueba integración |
| Enlaces | Reporte y videos en app/enlaces.toml, vacíos y visibles como pendientes hasta existir | No se inventan URLs ni se publica en esta fase. C-11/C-27/C-28 |
| M3 | Se respeta su protocolo congelado de grupo+historial+presencia, K1/2 | [Protocolo M3](../../modulo3/docs/protocolo.md). Arquitectura, técnicas neuronales, modelos y API siguen pendientes/propuestos. No activar contingencia M1 |

### Interfaz M2 vigente para recepción

Se mantiene `predict(imagen: bytes, umbral: float) -> {clase, probabilidades, alerta, gradcam}`. **B implementa y documenta; C integra/verifica.** C-03/C-09/C-30; P-05 parcialmente especificada. La fórmula ilustrativa de alerta de la sección 2 es histórica: no se adopta una nueva política ni un umbral para hacer funcionar la página.

| Campo/aspecto | Contrato adoptado para integración | Evidencia que debe entregar B |
|---|---|---|
| Imagen | Bytes de una imagen codificada; no ruta arbitraria ni tensor sin especificación | Formatos/límites y errores; decodificación, orientación EXIF, conversión RGB y preprocesamiento dentro de la API, coherentes con entrenamiento |
| Umbral | float finito según dominio/política documentados por B; no hay default operativo nuevo en el cascarón | Política fijada: score, clases con/sin alerta, relación en el límite, valor/procedencia del umbral y selección sin prueba |
| Clase y probabilidades | Clase canónica; dict con **todas** las clases, valores finitos en [0,1], orden/etiquetas inequívocos y suma unitaria con tolerancia declarada | Catálogo de clases y tolerancia; no asumir calibración |
| Alerta | bool, resultado de la regla documentada por B | No cambiar agrupación de `giro` ni interpretar su nombre como conducta segura. Resolver observaciones de procedencia/política |
| Grad-CAM | Arreglo H×W finito, normalizado a [0,1], alineado con la imagen orientada; clase explicada identificada | Transformaciones geométricas, referencia de dimensiones y etiqueta de clase objetivo. Se propone metadato adicional `clase_explicada`; B debe confirmar su representación sin convertir `gradcam` en una imagen ya mezclada |
| Presentación del mapa | La página superpone el mapa sobre la imagen orientada en memoria | B entrega página o metadatos suficientes para alinear imagen y mapa. No guardar subidas por defecto |
| Errores | Mensajes comprensibles para bytes inválidos, formato/límites, umbral inválido y artefactos ausentes/incompatibles | API independiente de Streamlit; página traduce fallos sin inventar probabilidades/mapas ni entrenar/descargar |

La API/página de M2 aún deben recibirse. Carga de pesos y cálculo sintético CPU solo prueban compatibilidad técnica parcial. Grad-CAM necesita gradientes; no envolver su cálculo indiscriminadamente en inference_mode. El forward ordinario sí puede usar ese contexto.

### Instalación, dependencias y evidencia

[Preparación del entorno](../../tools/integracion/preparar_entorno.py), [dependencias](../../requirements-app-cpu.txt), [restricciones CPU](../../constraints-app-cpu.txt) y guía de comprobación (local no distribuido: `comprobacion_cpu.md`). Se descarga torch/torchvision con `--no-deps` del índice CPU oficial y luego se resuelven las dependencias PyPI manteniendo restricciones `+cpu`; los reportes pip conservan URL y SHA-256 de las ruedas. Una instalación posterior debe conservar esas restricciones; el verificador rechaza otra build o versión.

Se conservan las versiones declaradas por B, especialmente scikit-learn 1.9.1; el propio artefacto logístico contiene esa versión. Joblib de guardado no está documentado: registrar la versión de carga, probar y solicitar a B el entorno original, sin afirmar identidad. No se incluye ImageHash (solo inventario/deduplicación), torchaudio ni herramientas de entrenamiento innecesarias. M3 mantiene sus dependencias EDA separadas: no se unifican silenciosamente numpy/pillow de ambos ámbitos.

### Procedencia y publicación: pendiente expreso

La [bitácora de B, sección 9](../registro/registro_modulo2.md) declara coincidencias con State Farm y discrepancia entre la clase `giro` del artículo y *reaching behind*. C registra esa evidencia atribuida; esta fase no recalcula las coincidencias ni resuelve condiciones de uso. **Consulta al profesor pendiente**: uso académico del conjunto redistribuido, atribución/condiciones de imágenes y alcance permitido de publicación de datos procesados y pesos. No se presume respuesta ni autorización.

No mostrar ejemplos en pantalla limita la exposición durante esta comprobación, pero **no resuelve por sí solo** las condiciones de uso ni la publicación de pesos. No se eliminan archivos o reescribe historia. No se publica ningún servicio, repositorio, imagen, peso, reporte o video.

## 7. API M3 y preferencias adoptadas para esta integración

2026-11-30. Fuente: instrucción expresa del usuario de conectar M3 después de su evaluación final. Implementación/entrega de C, sin confirmaciones inventadas de A/B. Esta sección actualiza el estado M3; las anteriores conservan la historia y sus propuestas iniciales. IDs: C-02/C-03/C-06/C-07/C-12, T-15/T-20; M3-16 en aplicación. La entrega conjunta C-08/C-09/C-10 continúa parcial porque faltan APIs funcionales A/B.

Contrato implementado y ejemplos: [API M3](../../modulo3/docs/api.md). `list_preferences()` entrega IDs estables y Type original. `get_history(user_id)` sirve solo train, con fechas/calificaciones ausentes explícitas; None es nuevo, str desconocido genera error. `recommend(usuario_o_perfil, K, *, modelo=None, modo=None)` devuelve DataFrame destino_id/destino/score/posicion y extensión tipo, con metadatos en attrs['m3']. Auxiliar `list_users` expone solo IDs, sin roles, nombres o correos. No se consideran identidades físicas confirmadas.

Entrada ID str: modo académico, red representante0 inicial; alternativas popularidad y kNN guardados. Conserva exclusión de contexto, score descendente/ID ascendente y respaldos establecidos. K académico positivo/entero, no booleano y no excesivo; errores claros. No se cambia por resultados de prueba ni se usa ensemble.

Entrada perfil dict: por defecto **Preferencias declaradas + popularidad**. Política adoptada: Type con OR, excluir contexto si existe, ordenar coincidencias por popularidad train; sin preferencias, popularidad global. K excesivo frente a coincidencias devuelve lista corta o vacía explicada, sin rellenos. Esta es una extensión de producto respecto del K estricto académico y de las propuestas anteriores. No es personalización neuronal y no tiene atribuidas las métricas offline. Preferencias desconocidas generan error; no se utilizan etiquetas para fabricarlas. Temporada no implementada en esta política Type.

La página captura metadatos antes de formar la vista de columnas y explica modelo solicitado/efectivo, semilla, respaldo, escala y K efectivo. Recursos diferidos/reutilizados; paquete explícito y datos mínimos, un checkpoint0. Sin sys.path en páginas, entrenamiento/descarga o escritura experimental en interacción. [Recepción funcional](entregas.md#7-recepción-local-de-api-y-página-m3).

## 8. Alcance de la rama de revisión

2026-11-30. El estado vigente se actualiza tras fetch de `origin/main` a `9423dc0`.
Se conserva la historia anterior; sus menciones de APIs ausentes no describen la
nueva entrega remota de B.

| Componente | Hecho observado | Recepción pendiente |
|---|---|---|
| A/M1 | Commit `23af971`, módulo, modelos y `modulo1/HANDOFF_APP_M1.md` presentes en remoto | API contractual forecast/size_fleet y página; decidir con A predicciones guardadas frente a inferencia de horizonte fijo. Su handoff propone leer predicciones, no constituye una API pública implementada |
| B/M2 | API predict(bytes, umbral=None) y `modulo2/pagina_conduccion.py` presentes; texto común de matemática/ética y bibliografía en `9423dc0` | La página llama preparar_pagina con un solo argumento y el estilo común requiere título e icono. Solicitar a B adaptar la llamada; no se modificó su archivo. Verificar funcionalmente decodificación/Grad-CAM/política antes de conectar |
| C/M3 | API/página implementadas; inferencia con recursos guardados, representante0 y referencias sin selección nueva | Revisión de A; distribución de datos/pesos pendiente. La rama pública entrega código y manifiesto; recepción de ocho recursos exclusivamente local |
| Infraestructura | Paquetes explícitos, lock CPU, arranque con Python y checker histórico actualizado | Instalación desde cero con red en otro equipo no comprobada en esta tarea. No despliegue |

C-02/C-03/C-04/C-06/C-07/C-10/C-12 avanzan en integración; M3-02 mantiene
incertidumbre de procedencia, C-22/C-24 dependen del ensamblaje/revisión del reporte.
No se considera recibido algo solo por localizar un archivo. No se activó apoyo
contingente de C a M1, ni se asumieron correcciones científicas de A/B.

La licencia de Kaggle presenta declaraciones inconsistentes según la auditoría
registrada. Por precaución de alcance, esta rama no agrega originales, derivados
por usuario ni pesos M3. Los nueve commits locales previos se conservan y no se
envían. Los materiales A/B ya presentes en origin/main se heredan sin cambios;
eso no certifica sus permisos. Continúa la consulta documentada sobre State Farm.

Ver [guía y comprobaciones de la revisión](revision_envio.md). No se publicaron
servicios, reportes o videos. Los estados de recepción funcional siguen separados
de la mera existencia de APIs y de cualquier decisión futura de publicación.

## 9. Recepción técnica posterior de la rama compartida

2026-11-30, C. M2 se conecta reutilizando la página de B, con ajuste mínimo de
preparar_pagina(titulo, icono); no cambian modelos, etiquetas, umbral o política.
La API real y página pasan controles técnicos con una imagen geométrica propia.
La subida manual completa en navegador sigue pendiente; no se acredita desempeño
con conductores por esa imagen. M1 conserva API/página pendientes, con pronósticos,
P90, catálogo y configuración ya recibidos. C no implementó el adaptador de A.

M3 se verifica con ocho recursos locales exactos, en instalación aislada del mismo
equipo, sin entrenar o repetir evaluación final. La aclaración de redistribución
es una pregunta documental pendiente, no una prohibición/autorización deducida ni
un permiso que conceda la orientación del profesor sobre derechos de terceros.

Alcances C-03/C-06/C-07/C-08/C-09/C-10/C-12/C-29/C-30:
[recepción y límites](recepcion_funcional.md), [guía](guia_companeros.md),
[función de los ocho recursos](recursos_m3.md). La prueba en otra máquina aún no
se recibió. Se conservan los estados históricos de las secciones anteriores.


## Actualización de consolidación local — 1 de diciembre de 2026

Se conserva el registro anterior como histórico. Fuente M1 localizada: informe_cierre_modulo1.md de A (commit23af971), con GRU/presupuesto completados y treinta semillas de prueba; cinco de validación declaradas. Los trece marcadores de los borradores ya no se consideran entrega faltante. Los prompts literales de sus candidatos IA siguen pendientes según su sección10. B mantiene sección M2/comunes/bibliografía de9423dc0 y recepción técnica de25fb276, sin nuevas aprobaciones científicas.

main local parte de b421fe2; recursos completos de C e historiales divergentes respaldados, sin mezclar sus commits. API/página M3, empaquetado y recepción M2 ya están en esa base; no se recrearon ni se alteraron modelos. La instalación aislada se repitió desde la carpeta principal:34 tests sin omisiones, recepción8/8, ausencia real de recursos, carga CPU, flujos API/AppTest y navegación. Son controles del mismo equipo. No se reentrenó ni se volvió a evaluar prueba.

M1 sigue requiriendo forecast/size_fleet y página o adaptador entregado por A; el handoff de CSV es utilizable como diseño sin TensorFlow, pero C no implementó su lógica pendiente. Hay diferencia de versiones numpy/pandas entre handoff A y entorno común B; no se cambiaron silenciosamente. M2 conserva su umbral y política; no se incorporaron nuevas imágenes. Revisión de derechos/procedencia y prueba externa permanecen separadas de recepción técnica.

La analítica secundaria M3 ya existe localmente; quedan revisión, ensamblaje compartible y evidencias de entrega. [Consolidación y respaldos](consolidacion_main.md), [reporte para revisión](../reporte_compartible/README.md) y [preparación de alojamiento](../../deploy/streamlit/README.md) detallan alcances. No se publicó ni envió esta continuación; no se declaran satisfechos despliegue o cierre académico.

## Recepción documental Final de B y guía vigente — 1 de diciembre de 2026

Se incorporó 1589543 mediante merge normal d68c8b2, conservando f7ff4e9/f3b7bea. Los dos Word recibidos son M2; el de Sebastián coincide byte a byte con el incorporado por B. La entrega actualiza comunes, ética, registros y correcciones H2-5/H2-7; estas correcciones no se siguen describiendo como pendientes. No cambió el servicio científico.

La [guía raíz](../../GUIA_ENTREGABLES.md) enlaza el [informe académico local canónico](../reporte_final/README.md), su [comparación de fuentes](../reporte_final/comparacion_fuentes.md), la versión compartible y comprobaciones manuales pendientes del usuario. Se conservan ocho recursos M3 adicionales, sin publicar. El reporte completo reúne doce partes y anexos locales; Git solo no incluye esos insumos.

M1 sigue pendiente de forecast/size_fleet y página/adaptador de A; no se transfirió esa implementación a C. La evidencia IA M1 no se da por recibida por existir el informe; se conserva la brecha concreta. B revisará adaptaciones y literales/contexto pendientes; C debe completar revisión y evidencias sin inventar hallazgos. C-08, C-27/C-28/C-29 y publicación siguen sin acreditarse. Avance documental parcial en C-16 a C-26 y C-30; no se modifica matriz.

Windows CPU y los 34 controles funcionales previos siguen siendo evidencia válida del mismo equipo. Se comprobó el arranque HTTP loopback en 127.0.0.1:8501; no es prueba en Linux, otra máquina, desempeño ni publicación. Los nuevos materiales se conservan en commits locales; no se hizo push ni despliegue.
