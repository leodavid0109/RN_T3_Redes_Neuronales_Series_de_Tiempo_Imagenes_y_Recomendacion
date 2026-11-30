"""Inventario local de M3; solo biblioteca estándar, sin limpiar ni entrenar.

Desde la raíz: python -B modulo3/tools/inventario.py
Lee el ZIP sin extraerlo y escribe únicamente resultados/inventario.json y .md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import stat
import sys
import zipfile
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath

MODULO = Path(__file__).absolute().parents[1]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def ruta_local(relativa: str) -> Path:
    """Rechaza escapes y enlaces/uniones antes de leer o escribir."""
    rel = Path(relativa)
    if rel.is_absolute() or '..' in rel.parts:
        raise ValueError('La ruta debe permanecer dentro de modulo3.')
    actual = MODULO
    for parte in rel.parts:
        actual = actual / parte
        if actual.exists() or actual.is_symlink():
            info = actual.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
                raise ValueError(f'No se recorren enlaces ni uniones: {relativa}')
    return actual


def tipo_observado(valor: str) -> str:
    if valor.strip() == '':
        return 'vacio'
    if re.fullmatch(r'[+-]?\d+', valor):
        return 'entero_lexico'
    try:
        num = Decimal(valor)
        if num.is_finite():
            return 'decimal_lexico'
    except InvalidOperation:
        pass
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', valor):
        try:
            date.fromisoformat(valor)
            return 'fecha_iso'
        except ValueError:
            pass
    return 'texto'


def duplicados(filas: list[dict], columnas: list[str]) -> dict:
    cuenta = Counter(tuple(f[c] for c in columnas) for f in filas)
    return {
        'grupos_repetidos': sum(n > 1 for n in cuenta.values()),
        'filas_en_grupos_repetidos': sum(n for n in cuenta.values() if n > 1),
        'filas_excedentes': sum(n - 1 for n in cuenta.values()),
    }


def resumen_tabla(data: bytes, spec: dict) -> tuple[dict, list[dict]]:
    # UTF-8 con BOM opcional. No adivinar silenciosamente una codificación alternativa.
    lector = csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), delimiter=',')
    registros = list(lector)
    if not registros:
        raise ValueError(f'CSV vacío: {spec["archivo"]}')
    columnas, cuerpo = registros[0], registros[1:]
    if columnas != spec['columnas'] or len(set(columnas)) != len(columnas):
        raise ValueError(f'Esquema inesperado en {spec["archivo"]}: {columnas}')
    if any(len(f) != len(columnas) for f in cuerpo):
        raise ValueError(f'Fila con anchura incorrecta en {spec["archivo"]}')
    filas = [dict(zip(columnas, f)) for f in cuerpo]
    perfiles = {}
    for c in columnas:
        cuenta = Counter(f[c] for f in filas)
        tipos = Counter(tipo_observado(f[c]) for f in filas)
        perfil = {
            'tipos_lexicos': dict(sorted(tipos.items())),
            'vacios_o_solo_espacios': sum(n for v, n in cuenta.items() if not v.strip()),
            'marcadores_textuales_a_revisar': {
                v: n for v, n in sorted(cuenta.items())
                if v.strip().lower() in {'na', 'n/a', 'null', 'none', 'nan'}
            },
            'valores_distintos_incluido_vacio': len(cuenta),
            'valores_con_espacio_en_bordes': sum(n for v, n in cuenta.items() if v != v.strip()),
        }
        # No reproducir nombres/correos personales en los perfiles publicados.
        if len(cuenta) <= 20 and c not in {'Name', 'Email'}:
            perfil['frecuencias'] = dict(sorted(cuenta.items()))
        perfiles[c] = perfil
    clave = spec['id']
    out = {
        'archivo': spec['archivo'], 'rol': spec['rol'], 'formato': 'CSV',
        'bytes': len(data), 'sha256': sha256(data), 'codificacion': 'UTF-8 (BOM opcional)',
        'separador': ',', 'filas': len(filas), 'numero_columnas': len(columnas),
        'columnas': columnas, 'perfil_columnas': perfiles,
        'duplicados_exactos_de_registro': duplicados(filas, columnas),
        'clave': {'columna': clave, 'distintos_no_vacios': len({f[clave] for f in filas if f[clave].strip()}),
                  'filas_vacias': sum(not f[clave].strip() for f in filas),
                  'duplicados': duplicados(filas, [clave])},
        'contenido_candidato_no_validado': spec.get('contenido_candidato', []),
        'fechas_observadas': {},
    }
    for c in spec.get('fechas', []):
        valores = [f[c] for f in filas if f[c].strip()]
        validos = [v for v in valores if tipo_observado(v) == 'fecha_iso']
        out['fechas_observadas'][c] = {
            'validas_iso': len(validos), 'invalidas_no_vacias': len(valores) - len(validos),
            'minimo': min(validos) if validos else None,
            'maximo': max(validos) if validos else None,
            'frecuencias': dict(sorted(Counter(valores).items())),
            'significado_documentado': 'Fecha de visita sugerida por el nombre; detalle no documentado.',
        }
    if 'calificacion' in spec:
        c = spec['calificacion']
        valores = [f[c] for f in filas if f[c].strip()]
        numericos = [Decimal(v) for v in valores if tipo_observado(v) in {'entero_lexico', 'decimal_lexico'}]
        out['calificacion'] = {
            'columna': c, 'escala_documentada': None,
            'minimo_observado': float(min(numericos)) if numericos else None,
            'maximo_observado': float(max(numericos)) if numericos else None,
            'valores_observados': dict(sorted(Counter(valores).items())),
            'no_numericos_no_vacios': len(valores) - len(numericos),
            'umbral_relevancia': None,
        }
    if spec.get('identidad_descriptiva'):
        cols = spec['identidad_descriptiva']
        out['identidad_descriptiva'] = {
            'columnas': cols, 'combinaciones': len({tuple(f[c] for c in cols) for f in filas}),
            'duplicados_sin_id_ni_popularidad': duplicados(filas, cols),
            'nombres_y_frecuencias': dict(sorted(Counter(f['Name'] for f in filas).items())),
        }
    return out, filas


def relaciones(tablas: dict[str, list[dict]], specs: list[dict]) -> dict:
    """Cuenta pares de IDs exactos; no fusiona reseñas/historial como eventos."""
    usuarios = {f['UserID'] for f in tablas['usuarios'] if f['UserID'].strip()}
    destinos = {f['DestinationID'] for f in tablas['destinos'] if f['DestinationID'].strip()}
    fuentes, pares, validos, filas_totales = {}, {}, {}, 0
    for spec in specs:
        if 'usuario' not in spec:
            continue
        rol = spec['rol']; filas = tablas[rol]; uc, dc = spec['usuario'], spec['destino']
        completas = [f for f in filas if f[uc].strip() and f[dc].strip()]
        cuenta = Counter((f[uc], f[dc]) for f in completas)
        pares[rol] = set(cuenta)
        validos[rol] = {p for p in cuenta if p[0] in usuarios and p[1] in destinos}
        hu = [f for f in completas if f[uc] not in usuarios]
        hd = [f for f in completas if f[dc] not in destinos]
        filas_totales += len(filas)
        fuentes[rol] = {
            'filas': len(filas), 'filas_con_claves_vacias': len(filas) - len(completas),
            'usuarios_distintos': len({p[0] for p in cuenta}),
            'destinos_distintos': len({p[1] for p in cuenta}),
            'pares_unicos_con_claves_completas': len(cuenta),
            'pares_unicos_validos_en_catalogos': len(validos[rol]),
            'pares_repetidos': sum(n > 1 for n in cuenta.values()),
            'filas_excedentes_por_par': sum(n - 1 for n in cuenta.values()),
            'filas_usuario_sin_correspondencia': len(hu),
            'filas_destino_sin_correspondencia': len(hd),
            'filas_con_alguna_clave_huerfana': sum(f[uc] not in usuarios or f[dc] not in destinos for f in completas),
            'usuarios_huerfanos_distintos': sorted({f[uc] for f in hu}),
            'destinos_huerfanos_distintos': sorted({f[dc] for f in hd}),
        }
    union = set().union(*validos.values())
    union_completa = set().union(*pares.values())
    denom = len(usuarios) * len(destinos)
    usuarios_activos = {p[0] for p in union}; destinos_activos = {p[1] for p in union}
    frecuencias_usuario = Counter(p[0] for p in union)
    frecuencias_destino = Counter(p[1] for p in union)
    return {
        'usuarios_catalogo_ids_unicos': len(usuarios),
        'destinos_catalogo_ids_unicos': len(destinos), 'fuentes': fuentes,
        'filas_resenas_mas_historial_sin_afirmar_eventos_independientes': filas_totales,
        'pares_unicos_union_claves_completas': len(union_completa),
        'pares_unicos_union_validos': len(union),
        'pares_compartidos_resenas_historial': len(pares['resenas'] & pares['historial']),
        'usuarios_activos_en_union': len(usuarios_activos),
        'destinos_activos_en_union': len(destinos_activos),
        'usuarios_catalogo_sin_interaccion': len(usuarios - usuarios_activos),
        'destinos_catalogo_sin_interaccion': len(destinos - destinos_activos),
        'histograma_pares_por_usuario_incluye_ceros': dict(sorted(Counter(frecuencias_usuario[u] for u in usuarios).items())),
        'histograma_pares_por_destino_incluye_ceros': dict(sorted(Counter(frecuencias_destino[d] for d in destinos).items())),
        'densidad': {
            'definicion': 'Unión de pares válidos de reseñas e historial / (IDs únicos no vacíos del catálogo de usuarios × IDs únicos no vacíos del catálogo de destinos).',
            'numerador': len(union), 'denominador': denom,
            'valor': len(union) / denom if denom else None,
            'porcentaje': 100 * len(union) / denom if denom else None,
            'incluye_catalogos_sin_interacciones': True,
            'unidad_destino': 'DestinationID sin fusionar nombres repetidos',
            'nota': 'Resumen de ocupación; no decide concatenar tablas para entrenar ni que cada fila sea un evento independiente.',
        },
    }


def auditar(config: dict) -> dict:
    archivo = ruta_local(config['archivo_zip'])
    datos_zip = archivo.read_bytes()
    if sha256(datos_zip) != config['sha256_zip_esperado']:
        raise ValueError('La huella del ZIP difiere de la versión auditada; revisar procedencia/configuración.')
    tablas, informes = {}, []
    with zipfile.ZipFile(io.BytesIO(datos_zip)) as z:
        miembros = z.infolist()
        nombres = [m.filename for m in miembros]
        if len(set(nombres)) != len(nombres):
            raise ValueError('ZIP con nombres de miembro repetidos.')
        for m in miembros:
            p = PurePosixPath(m.filename)
            if p.is_absolute() or '..' in p.parts or '\\' in m.filename or stat.S_ISLNK(m.external_attr >> 16):
                raise ValueError('ZIP con rutas inseguras o enlaces.')
        if set(nombres) != {s['archivo'] for s in config['tablas']}:
            raise ValueError('El ZIP no contiene exactamente los CSV declarados.')
        for spec in config['tablas']:
            # ZipFile.read verifica el CRC del miembro; nunca se extrae ni modifica.
            informe, filas = resumen_tabla(z.read(spec['archivo']), spec)
            tablas[spec['rol']] = filas; informes.append(informe)
    return {
        'estado': 'inventario_ejecutado_sin_limpieza', 'dataset': config['dataset'],
        'procedencia': config['procedencia'],
        'version': config['version'], 'naturaleza': config['naturaleza_documentada'],
        'archivo_zip': config['archivo_zip'], 'bytes_zip': len(datos_zip),
        'sha256_zip': sha256(datos_zip), 'tablas': informes,
        'relaciones': relaciones(tablas, config['tablas']),
        'metodo': {
            'valores': 'Se conservan cadenas CSV originales; tipos son observaciones léxicas, no conversiones de columnas.',
            'faltantes': 'Vacío o solo espacios; NA/null/etc. se cuentan aparte, sin imputar ni sustituir.',
            'duplicado_exacto': 'Igualdad de todos los campos del registro CSV decodificado; filas excedentes = suma(n-1).',
            'par_repetido': 'Igualdad de UserID y DestinationID, aunque otras columnas difieran.',
            'claves': 'Comparación exacta de cadenas, sin normalizar IDs ni eliminar filas.',
        },
    }


def markdown(r: dict) -> str:
    rel = r['relaciones']; dens = rel['densidad']
    lines = ['# Inventario de datos M3', '',
             'Informe generado por `python -B modulo3/tools/inventario.py` desde la raíz.',
             'Datos leídos del ZIP local sin extraer, limpiar, imputar, agregar ni cambiar calificaciones.', '',
             f'Dataset: `{r["dataset"]}`, versión {r["version"]}. Naturaleza: **{r["naturaleza"]}**.', '',
             '## Archivos y dimensiones', '', '| Archivo | Filas | Columnas | Bytes | Duplicados exactos excedentes |',
             '|---|---:|---:|---:|---:|']
    for t in r['tablas']:
        lines.append(f'| {t["archivo"]} | {t["filas"]} | {t["numero_columnas"]} | {t["bytes"]} | {t["duplicados_exactos_de_registro"]["filas_excedentes"]} |')
    lines += ['', '## Reconciliación y densidad', '',
              f'- Usuarios del catálogo por ID: {rel["usuarios_catalogo_ids_unicos"]}. Destinos por ID: {rel["destinos_catalogo_ids_unicos"]}.',
              f'- Filas de reseñas más historial: {rel["filas_resenas_mas_historial_sin_afirmar_eventos_independientes"]}; no se afirman eventos independientes.',
              f'- Pares válidos únicos de la unión: {dens["numerador"]}; compartidos entre fuentes: {rel["pares_compartidos_resenas_historial"]}.',
              f'- Densidad: {dens["numerador"]}/{dens["denominador"]} = {dens["valor"]:.6f} = {dens["porcentaje"]:.4f} %.',
              '- Denominador: producto de IDs únicos no vacíos de ambos catálogos, incluidos los que no aparecen en interacciones. Numerador: unión de pares con correspondencia en ambos catálogos. No contar filas repetidas como nuevas celdas.',
              '- Unidad de destino: DestinationID original; no se fusionan nombres. Esta unión es descriptiva, no una selección de objetivo de entrenamiento.',
              f'- Usuarios sin interacción en la unión: {rel["usuarios_catalogo_sin_interaccion"]}; destinos sin interacción: {rel["destinos_catalogo_sin_interaccion"]}.', '',
              '| Fuente | Filas | Usuarios | Destinos | Pares únicos | Pares repetidos | Filas con alguna clave huérfana |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for rol, f in rel['fuentes'].items():
        lines.append(f'| {rol} | {f["filas"]} | {f["usuarios_distintos"]} | {f["destinos_distintos"]} | {f["pares_unicos_con_claves_completas"]} | {f["pares_repetidos"]} | {f["filas_con_alguna_clave_huerfana"]} |')
    lines += ['', '## Perfiles por archivo', '']
    for t in r['tablas']:
        lines += [f'### {t["archivo"]}', '', f'SHA-256: `{t["sha256"]}`.', '',
                  f'Clave: `{t["clave"]["columna"]}`; IDs no vacíos distintos: {t["clave"]["distintos_no_vacios"]}; excedentes de clave: {t["clave"]["duplicados"]["filas_excedentes"]}.', '',
                  '| Columna | Tipos léxicos y conteos | Vacíos | Distintos | Marcadores textuales a revisar |',
                  '|---|---|---:|---:|---|']
        for col, p in t['perfil_columnas'].items():
            lines.append(f'| {col} | {json.dumps(p["tipos_lexicos"], ensure_ascii=False)} | {p["vacios_o_solo_espacios"]} | {p["valores_distintos_incluido_vacio"]} | {json.dumps(p["marcadores_textuales_a_revisar"], ensure_ascii=False)} |')
        if 'calificacion' in t:
            c = t['calificacion']
            lines += ['', f'`{c["columna"]}`: rango observado {c["minimo_observado"]}–{c["maximo_observado"]}; frecuencias {json.dumps(c["valores_observados"])}. Escala teórica/anclajes no documentados; no se fija relevancia.']
        if t['fechas_observadas']:
            lines += ['', f'Fechas: `{json.dumps(t["fechas_observadas"], ensure_ascii=False)}`. No acredita fecha de reseña ni disponibilidad al decidir.']
        if 'identidad_descriptiva' in t:
            d = t['identidad_descriptiva']
            lines += ['', f'Hay {d["combinaciones"]} combinaciones de {", ".join(d["columnas"])}; frecuencias por nombre: `{json.dumps(d["nombres_y_frecuencias"], ensure_ascii=False)}`. No son duplicados exactos de registro ni se eliminan.']
        lines += ['']
    lines += ['## Límites de interpretación', '',
              '- Todas las cantidades anteriores proceden de los CSV archivados; no de las vistas previas de Kaggle.',
              '- Los conteos por ID no acreditan personas o lugares físicos distintos. La identidad de destino requiere decisión.',
              '- Rating y ExperienceRating son columnas diferentes: no se presupone misma escala semántica ni se concatenan como eventos.',
              '- VisitDate existe solo en historial. Revisar temporalidad y disponibilidad antes de definir splits.',
              '- El JSON asociado conserva frecuencias, histogramas, huellas y conteos de claves; no contiene entrenamiento ni particiones.',
              '- Véanse [diccionario](../docs/diccionario.md), [procedencia](../docs/procedencia.md) y [decisiones](../docs/decisiones.md).', '']
    return '\n'.join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='configs/inventario.json', help='Ruta relativa a modulo3.')
    args = parser.parse_args()
    try:
        config_bytes = ruta_local(args.config).read_bytes()
        resultado = auditar(json.loads(config_bytes.decode('utf-8')))
        resultado['sha256_config'] = sha256(config_bytes)
        resultado['sha256_herramienta'] = sha256(Path(__file__).read_bytes())
        salida = ruta_local('resultados')
        salida.mkdir(parents=True, exist_ok=True)
        for nombre in ['inventario.json', 'inventario.md']:
            ruta_local('resultados/' + nombre)
        (salida / 'inventario.json').write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (salida / 'inventario.md').write_text(markdown(resultado), encoding='utf-8')
        r = resultado['relaciones']
        print(json.dumps({'estado': resultado['estado'], 'usuarios': r['usuarios_catalogo_ids_unicos'],
                          'destinos_por_id': r['destinos_catalogo_ids_unicos'], 'pares_validos_union': r['pares_unicos_union_validos'],
                          'densidad': r['densidad']['valor']}, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, UnicodeError) as exc:
        print(f'Inventario no completado: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
