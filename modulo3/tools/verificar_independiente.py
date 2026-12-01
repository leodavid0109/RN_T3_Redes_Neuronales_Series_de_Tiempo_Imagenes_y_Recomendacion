"""Contraste pequeño con SQL y CSV, sin importar preparación/evaluador de M3."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import zipfile

MODULO = Path(__file__).absolute().parents[1]


def verificar():
    cfg = json.loads((MODULO / 'configs/inventario.json').read_bytes())
    original = MODULO / cfg['archivo_zip']
    assert hashlib.sha256(original.read_bytes()).hexdigest() == cfg['sha256_zip_esperado']
    with zipfile.ZipFile(original) as z:
        tablas = {s['rol']: list(csv.DictReader(io.StringIO(z.read(s['archivo']).decode('utf-8-sig')))) for s in cfg['tablas']}
    sql = sqlite3.connect(':memory:')
    sql.execute('CREATE TABLE destinos(id TEXT PRIMARY KEY, nombre TEXT, estado TEXT, tipo TEXT, temporada TEXT, grupo TEXT)')
    for d in tablas['destinos']:
        tupla = [d[k] for k in ['Name', 'State', 'Type', 'BestTimeToVisit']]
        g = 'gd_' + hashlib.sha256(json.dumps(tupla, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
        sql.execute('INSERT INTO destinos VALUES(?,?,?,?,?,?)', [d['DestinationID'], *tupla, g])
    sql.execute('CREATE TABLE historial(id TEXT, usuario TEXT, destino TEXT)')
    sql.executemany('INSERT INTO historial VALUES(?,?,?)', [(r['HistoryID'], r['UserID'], r['DestinationID']) for r in tablas['historial']])
    n_grupos = sql.execute('SELECT count(*) FROM (SELECT nombre,estado,tipo,temporada FROM destinos GROUP BY 1,2,3,4)').fetchone()[0]
    esperados = {(u, g): n for u, g, n in sql.execute('SELECT h.usuario,d.grupo,count(*) FROM historial h JOIN destinos d ON h.destino=d.id GROUP BY 1,2')}
    base = MODULO / 'data/processed/protocolo_v1'
    def leer(nombre):
        with (base / nombre).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f))
    mapa = leer('mapa_destinos.csv')
    assert len(mapa) == len(tablas['destinos'])
    assert {r['DestinationID']: r['GrupoDescriptivoID'] for r in mapa} == dict(sql.execute('SELECT id,grupo FROM destinos'))
    pares = leer('pares.csv'); trazas = leer('trazas_historial.csv'); train = leer('train.csv'); users = leer('usuarios.csv')
    assert len(pares) == len(esperados)
    assert {(r['UserID'], r['GrupoDescriptivoID']): int(r['registros_originales']) for r in pares} == esperados
    assert len(trazas) == len(tablas['historial'])
    def valores(r):
        return tuple(r[k] for k in ['HistoryID', 'UserID', 'DestinationID', 'VisitDate', 'ExperienceRating'])
    assert sorted(map(valores, trazas)) == sorted(map(valores, tablas['historial']))
    sql.execute('CREATE TABLE trazas(usuario TEXT,grupo TEXT,particion TEXT)')
    sql.executemany('INSERT INTO trazas VALUES(?,?,?)', [(r['UserID'], r['GrupoDescriptivoID'], r['particion']) for r in trazas])
    assert sql.execute('SELECT count(*) FROM (SELECT usuario,grupo FROM trazas GROUP BY 1,2 HAVING count(DISTINCT particion)<>1)').fetchone()[0] == 0
    asig = {(r['UserID'], r['GrupoDescriptivoID']): r['particion'] for r in pares}
    assert all(asig[r['UserID'], r['GrupoDescriptivoID']] == r['particion'] for r in trazas)
    train_set = {(r['UserID'], r['GrupoDescriptivoID']) for r in train}
    assert len(train) == len(train_set)
    assert train_set == {p for p, c in asig.items() if c == 'train'}
    cold = {r['UserID'] for r in users if r['cohorte'].startswith('cold_')}
    assert not cold & {u for u, g in train_set}
    ev = json.loads((base / 'evaluacion.json').read_bytes())
    cat = {g for (g,) in sql.execute('SELECT DISTINCT grupo FROM destinos')}
    vistos = set()
    for c, e in ev['cohortes'].items():
        us = set(e['usuarios']); assert not vistos & us; vistos |= us
        for u in us:
            contexto = {g for user, g in train_set if user == u}
            objetivos = {g for (user, g), split in asig.items() if user == u and split == c}
            assert set(e['contexto'][u]) == contexto
            assert set(e['candidatos'][u]) == cat - contexto
            assert set(e['relevantes'][u]) == objetivos and objetivos and objetivos <= cat - contexto
            assert len(e['candidatos'][u]) >= 2
    filas_split = dict(sql.execute('SELECT particion,count(*) FROM trazas GROUP BY 1'))
    pares_split = {c: sum(split == c for split in asig.values()) for c in sorted(set(asig.values()))}
    assert sum(pares_split.values()) == len(esperados) and sum(filas_split.values()) == len(tablas['historial'])
    return {'metodo': 'SQLite en memoria + comparación directa CSV, sin importar funciones M3',
            'grupos': n_grupos, 'mapa_ids': len(mapa), 'pares_unicos': len(esperados), 'filas_originales': len(trazas),
            'pares_por_asignacion': pares_split, 'filas_por_asignacion': filas_split,
            'cold_en_train': 0, 'pares_con_asignacion_multiple': 0,
            'candidatos_y_objetivos_reconciliados': True, 'valores_originales_conservados': True}


if __name__ == '__main__':
    resultado = verificar()
    texto = json.dumps(resultado, ensure_ascii=False, indent=2) + '\n'
    (MODULO / 'resultados/verificacion_independiente.json').write_text(texto, encoding='utf-8')
    print(texto, end='')
