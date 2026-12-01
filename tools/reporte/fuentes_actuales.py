"""Adaptaciones editoriales de las entregas actuales; nunca escribe en sus originales."""
from pathlib import Path


def comun_actual(repo: Path):
    text = (repo/'docs/reporte/matematica_comun.md').read_text(encoding='utf-8')
    text = text.replace('# Fundamentación matemática común', '# Fundamentación matemática común {#matematica-comun}', 1)
    text = text.replace('La @tbl-mat-1', 'La [Tabla COM-T01](#tbl-com-t01)')
    text = text.replace('@tbl-mat-2', '[Tabla COM-T02](#tbl-com-t02)')
    text = text.replace('{#tbl-mat-1}', '{#tbl-com-t01}').replace('{#tbl-mat-2}', '{#tbl-com-t02}')
    text = text.replace(': Elementos matemáticos usados', ': Tabla COM-T01. Elementos matemáticos usados')
    text = text.replace(': Funciones de activación', ': Tabla COM-T02. Funciones de activación')
    text = text.replace('ReLU (capas ocultas); sigmoide (salida, aplicada al logit)',
                        'ReLU oculta; salida lineal de un logit, sin capa sigmoide adicional')
    text = text.replace('| *Weight decay*, dropout, parada temprana |',
                        '| AdamW desacoplado y parada temprana; dropout final 0 (identidad) |')
    text = text.replace('salida binaria (M3)', 'formulación Bernoulli de M3, no una capa extra en forward')
    text = text.replace('un *embedding* (M3) es una capa afín aplicada a un vector *one-hot*, es decir, una tabla de búsqueda',
                        'un *embedding* (M3) selecciona una fila mediante un vector *one-hot*, sin sesgo adicional en esta implementación')
    marker='3. **Propagación hacia atrás:**'
    text = text.replace(marker, 'Para M3, la BCE ponderada multiplica el gradiente por el peso del par y normaliza por la suma de pesos: $w_{ui}(\\sigma(z_{ui})-y_{ui})/1104$. La media uniforme anterior es el caso genérico, no su pérdida de ajuste.\n\n'+marker)
    text = text.replace('los parámetros con gradientes grandes se regularizarían menos',
                        'el término L2 pasaría por los momentos y el escalado adaptativo, en lugar de aplicar un encogimiento separado uniforme')
    note = ('\n\n**Autoría y precisión de la copia:** texto común de B, entrega `1589543`; adaptaciones de C, pendientes de revisión de B. '
            'M3 usa n05, embeddings 4+4 y Type one-hot de cinco columnas, cabeza 13→4→1, 2.137 parámetros, logit, dropout 0 y BCE ponderada con denominador train 1.104. '
            'AdamW es desacoplado. Se conserva representante 0 y treinta semillas sobre la misma población; no se incorpora otra selección. '
            'Los valores M1 se atribuyen al informe de cierre de A; la verificación editorial no certifica su validez científica.\n\n')
    text = text.replace('\n\n', note, 1)
    text += '\nEn M3 la parada usa NDCG@1 warm-dev, paciencia 12, máximo 100 épocas y mejora estricta. Dropout p=0 no aporta regularización activa. La formulación y los resultados específicos se desarrollan en M3.\n'
    return text


def etica_actual(repo: Path, etica_m1, etica_m2, anterior):
    raw = (repo/'docs/reporte/etica.md').read_text(encoding='utf-8')
    common = raw.split('## Aplicación al Módulo 2:')[0]
    common = common.replace('# Marco ético', '# Ética común y análisis por módulo {#etica-integrada}', 1)
    common = common.replace('y lo aplica al Módulo 2', 'y se aplica aquí a los tres módulos')
    m3 = anterior[anterior.index('## Aplicación específica a M3'):]
    return common+'\nAutoría del marco: B (1589543); aplicaciones atribuidas a A/B/C. La precaución académica no constituye autorización de terceros para distribuir datos o pesos.\n\n'+etica_m1+'\n'+etica_m2+'\n'+m3
