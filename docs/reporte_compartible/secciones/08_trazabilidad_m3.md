# Tres hallazgos M3: seis campos y procedencia {#hallazgos-m3}

IDs documentales, no IDs de matriz. Consulta de mensajes, cambios y salidas de la conversación propia. No se exportaron razonamientos internos ni se provocaron otra vez los fallos. Respaldado significa evidencia localizada, no aprobación de A/B o del profesor.

## M3-INC-02 — respaldado

1. **Prompt literal:** modulo3/docs/ia/prompt_007_literal.txt (evidencia local no adjunta). SHA-256 `60120dfd91bebd4f02e4f8f9fb2996138717161b38e2bd5ad286d8f5bd2b8d84`. Tarea cold-dev y plan final; turno 01a22df3-3187-79d1-9764-0a5805324dd7.

2. **Código generado relevante:** `modulo3/tools/verificar_cold.py`, item `exec-0829512a-65db-4e6d-8afc-f4409103f81c`. Fragmento exacto:

```python
    snap=inventario.ruta_local('.runtime_eda/cold/antes.json');protegidos='sin instantánea local previa'
    if snap.exists():
        antes=json.loads(snap.read_bytes());ROOT=MODULO.parent
        assert all(huella((ROOT/p).read_bytes())==h for p,h in antes['sha256'].items())
        protegidos=len(antes['sha256'])
    reporte={'cohorte':'cold_dev','usuarios':64,'pares_relevantes':relevantes,'candidatos':320,
        'histograma_relevantes':dict(sorted(hist.items())),'sin_relevantes':hist.get(0,0),
        'conteo_independiente_por_usuario':True,'resumen_manual':resumen,'aciertos_primero':primeros,
        'esperanza_uniforme_acierto1':relevantes/(64*5),'protegidos_sin_cambio':protegidos,
        'ajustes':0,'metricas_prueba':False}
    inventario.ruta_local('resultados/cold_v1/verificacion.json').write_bytes(json_bytes(reporte))
```

3. **Detección:** La verificación posterior al plan advirtió la escritura del metadato protegido. La reproducción histórica se hizo en copia temporal, no sobre el resultado congelado.

4. **Evidencia histórica:** `{"archivo": "modulo3/docs/ia/correccion_plan_v2/incidencia.json", "sha256": "9ea8649cd64c7347f3624e6e5d91089af4e621e858474041dc029d717422ecc4", "incidencia": "verificador_sobrescribe_evidencia_por_metadato_local", "solo_copia_temporal": true, "antes_sha256": "d75d7d5754642f0376469b1e460d01b283c78d241a382dd06c1644279ea6f854", "despues_sha256": "241b7ae1a549f098f43aff2a557d9ee3ac2cba77db3817441f3586bbebcc067c", "campo_resultante": "sin instantánea local previa", "invalidaria_plan_v1": true, "metricas_predictivas_cambiadas": false}`.

5. **Corrección:** Guardia para conservar el archivo existente y comparar contenido numérico sin reescribir el metadato local; ajuste posterior de claves JSON int/string. Items exec-e122fae1-eca9-4857-8a29-89bf94e91144 y exec-5dec3dcc-e4f2-4059-b364-9d3ef3c218b6; test exec-5b64e4d4-82e2-489e-9c01-72538618bde0. Versión corregida f4fb13f; v1 preservada, v2 vigente.

6. **Lección y prevención:** Separar metadatos locales de evidencia congelada; verificar idempotencia en copia. No se afirma cambio de métricas ni se vuelve a ejecutar el reproductor.

## M3-INC-04 — respaldado

1. **Prompt literal:** insumos_locales/caceria_v2/prompt_analisis_recuperado_literal.txt (evidencia local no adjunta). SHA-256 `c8cedb879b55b8daeee94ca5a4de422a419f0da6ad0914c030e8333e13660ba5`. Solicitud de análisis secundario; texto recuperado literalmente del usuario.

2. **Código generado relevante:** `modulo3/src/m3/analisis_secundario.py`, item `exec-06ae1b8a-bcc4-4f69-95e8-d344f372b32d`. Fragmento exacto:

```python
fallbacks[cohorte][name]=dict(Counter(p['motivos_por_usuario'].values()))
```

3. **Detección:** La primera ejecución histórica falló al procesar uniforme, cuyo esquema no contiene motivos_por_usuario.

4. **Evidencia histórica:** `{"item": "exec-32779987-dfb7-4dbe-9de3-fb022964eb1e", "exitCode": 1, "error": "KeyError: 'motivos_por_usuario'", "alcance": "Antes de escribir resultados derivados; no una nueva evaluación final."}`.

5. **Corrección:** Rama explícita para uniforme, semilla 20261130 y mecanismo uniforme_fijado_sin_personalizacion; item exec-5f367d80-9119-4b37-bbfb-1a8228cded5b. Conservada en 5f59b4e y bitácora ejecución 009.

6. **Lección y prevención:** Validar esquema por estrategia; no imponer metadatos de respaldo a uniforme. Conservar contextos y resultados globales separados.

## M3-INC-05 — respaldado

1. **Prompt literal:** insumos_locales/caceria_v2/prompt_analisis_recuperado_literal.txt (evidencia local no adjunta). SHA-256 `c8cedb879b55b8daeee94ca5a4de422a419f0da6ad0914c030e8333e13660ba5`. La misma solicitud exigía conservar protocolo y archivos existentes.

2. **Código generado relevante:** `modulo3/.gitattributes`, item `exec-7f546176-c560-4f2a-9c6f-f478738e07fc`. Fragmento exacto:

```python
# Solo entregables nuevos de análisis: preservar bytes/huellas al hacer checkout.
configs/analisis_secundario_v1.json -text
src/m3/analisis_secundario.py -text
src/m3/figuras_analisis_secundario.py -text
src/m3/documentos_analisis_secundario.py -text
tools/analisis_secundario.py -text
tests/test_analisis_secundario.py -text
resultados/analisis_secundario_v1/** -text
reporte/analisis_secundario_v1/** -text

```

3. **Detección:** La guardia esperaba solo README.md y falló (exec-28f56c99-c60b-4cf9-a6dc-f3a46d33cb48). El diff mostró reemplazo de la regla amplia * -text.

4. **Evidencia histórica:** `{"diff_item": "exec-4266e58a-8ca2-46ec-995b-b056f990cb4e", "restauracion_item": "exec-8446b88a-3a1a-4931-8bb4-1dff12481360", "salida": "Regla previa M3 restaurada byte a byte", "regla_previa_commit": "265a7e8"}`.

5. **Corrección:** Restauración histórica exacta desde HEAD, comprobada byte a byte antes del commit del análisis. La regla previa ya cubría archivos nuevos; no se repite la restauración ahora.

6. **Lección y prevención:** Leer reglas existentes antes de añadir archivos con el mismo nombre y controlar el diff protegido. No hay evidencia de cambios en modelos, métricas o protocolo por este incidente.

El registro estructurado (evidencia local no adjunta) conserva IDs y huellas. Los extractos y prompts locales figuran en el inventario; requieren revisión antes de compartir. El prompt del análisis se recuperó del mensaje original, no de la bitácora resumida.


Esta versión de presentación omite los prompts literales, cuyos originales y huellas conserva C. Las descripciones del campo prompt son resúmenes de relación, no sustitutos literales. La acreditación completa requiere acceso permitido al anexo local; la cacería no se declara cerrada para esta copia.
