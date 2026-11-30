"""Lectura por bloques del CSV de operación y codificación compacta (Etapa 1, paso 1).

Por qué existe este paso
------------------------
El CSV pesa ~5 GB y tiene ~49 millones de filas. Leerlo completo como texto en pandas
ocuparía decenas de GB de RAM. En su lugar se lee por bloques (chunksize) y cada columna
se reemplaza por un código entero que apunta a un catálogo de valores únicos:

    "T.T. DE CALI" -> 7      catálogo TERMINAL = [..., "T.T. DE CALI", ...]

La transformación es SIN PÉRDIDA: con el catálogo se recupera el texto original exacto
(incluidos los ceros a la izquierda de los códigos DIVIPOLA, porque todo se lee como texto).
DESPACHOS y PASAJEROS se guardan como enteros; si un valor no es un entero válido se marca
con SIN_VALOR (-32768) y se registra el texto original para auditarlo (no se corrige ni se imputa).

Salidas (en data/interim/, ignorado por Git y regenerable):
  auditoria_codigos.npz      un arreglo por columna, una posición por fila del CSV
  auditoria_catalogos.json   catálogos de valores únicos, conteo de líneas, problemas de lectura

El CSV original solo se abre en modo lectura.
"""
from __future__ import annotations

import json
import time
import warnings

import numpy as np
import pandas as pd

from .utils import entorno, guardar_json, resolve

COLUMNAS = ["TERMINAL", "CLASE_VEHICULO", "NIVEL_SERVICIO", "MUNICIPIO_ORIGEN_RUTA", "MUNICIPIO_DESTINO_RUTA",
            "FECHA_DESPACHO", "HORA_DESPACHO", "TIPO_DESPACHO", "DESPACHOS", "PASAJEROS"]
CATEGORICAS = [c for c in COLUMNAS if c not in ("DESPACHOS", "PASAJEROS")]
NUMERICAS = ["DESPACHOS", "PASAJEROS"]
# Textos que suelen representar un faltante. Se leen con keep_default_na=False para que pandas
# NO los convierta en NaN silenciosamente; se cuentan explícitamente en la auditoría.
TOKENS_FALTANTE = {"", "NA", "N/A", "NAN", "NULL", "NONE", "-", "SIN DATO"}
# Código reservado para "valor numérico no interpretable" (mínimo de int16). No es un dato.
SIN_VALOR = -32768


def contar_lineas(path, bloque=64 * 1024 * 1024) -> int:
    """Cuenta saltos de línea en modo binario. Sirve para verificar que pandas leyó todas las filas."""
    n = 0
    with open(path, "rb") as f:
        while b := f.read(bloque):
            n += b.count(b"\n")
    return n


def _codificar(serie: pd.Series, catalogo: dict) -> np.ndarray:
    """Asigna a cada valor su código en el catálogo global, ampliándolo con los valores nuevos."""
    codigos_locales, unicos = pd.factorize(serie, sort=False)
    mapa = np.empty(len(unicos), dtype=np.int32)
    for i, valor in enumerate(unicos):
        if valor not in catalogo:
            catalogo[valor] = len(catalogo)
        mapa[i] = catalogo[valor]
    return mapa[codigos_locales]


def ejecutar(cfg: dict) -> None:
    src = resolve(cfg["datos"]["csv_operacion"])
    out = resolve(cfg["datos"]["interim_dir"])
    out.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        raise FileNotFoundError(f"No se encontró el CSV de operación: {src}. Ver README del módulo.")

    t0 = time.time()
    print(f"Contando líneas de {src.name} ({src.stat().st_size / 1e9:.2f} GB)...", flush=True)
    lineas = contar_lineas(src)
    print(f"  {lineas:,} saltos de línea ({time.time() - t0:.0f} s)", flush=True)

    # Encabezado: se valida antes de leer los 5 GB
    encabezado = pd.read_csv(src, nrows=0, encoding="utf-8").columns.tolist()
    if encabezado != COLUMNAS:
        raise ValueError(f"Encabezado inesperado: {encabezado}")

    # Muestra para documentar los tipos que pandas infiere por defecto (sin dtype=str)
    muestra_inferida = pd.read_csv(src, nrows=100_000, encoding="utf-8")
    tipos_inferidos = {c: str(t) for c, t in muestra_inferida.dtypes.items()}
    ejemplos = pd.read_csv(src, nrows=5, dtype=str, keep_default_na=False, encoding="utf-8").to_dict("records")

    catalogos = {c: {} for c in CATEGORICAS}
    partes = {c: [] for c in COLUMNAS}
    no_enteros = {c: {} for c in NUMERICAS}   # texto original -> frecuencia
    faltantes = {c: 0 for c in COLUMNAS}       # celdas vacías o con un token de faltante
    espacios = {c: 0 for c in COLUMNAS}        # celdas con espacios al inicio o al final
    memoria_texto = memoria_optima = None
    n = 0

    # on_bad_lines="warn": una línea con número de campos incorrecto no detiene la lectura,
    # pero pandas emite un ParserWarning que se captura y se registra (no se descarta en silencio).
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        lector = pd.read_csv(src, dtype=str, keep_default_na=False, chunksize=cfg["datos"]["chunksize"],
                             encoding="utf-8", on_bad_lines="warn")
        try:
            for i, ch in enumerate(lector):
                for c in COLUMNAS:
                    # Se revisan los valores únicos (pocos) en vez de las 2 M celdas: mismo resultado, más rápido
                    vc = ch[c].value_counts()
                    u = vc.index.to_series()
                    faltantes[c] += int(vc[u.str.strip().str.upper().isin(TOKENS_FALTANTE).values].sum())
                    espacios[c] += int(vc[(u.str.len() != u.str.strip().str.len()).values].sum())
                for c in CATEGORICAS:
                    partes[c].append(_codificar(ch[c], catalogos[c]))
                for c in NUMERICAS:
                    num = pd.to_numeric(ch[c], errors="coerce")
                    # Válido = entero representable en int16 sin usar el valor reservado SIN_VALOR.
                    # Los negativos válidos se conservan tal cual (no se corrigen); solo se cuentan.
                    malos = num.isna() | (num % 1 != 0) | (num <= SIN_VALOR) | (num > 32767)
                    if malos.any():
                        for k, v in ch.loc[malos, c].value_counts().items():
                            no_enteros[c][k] = no_enteros[c].get(k, 0) + int(v)
                    partes[c].append(num.where(~malos, SIN_VALOR).astype(np.int16).to_numpy())
                if i == 0:
                    # Memoria del bloque como texto vs. con tipos recomendados, para extrapolar
                    memoria_texto = ch.memory_usage(deep=True).sum() / len(ch)
                    opt = ch.astype({c: "category" for c in CATEGORICAS})
                    for c in NUMERICAS:
                        opt[c] = pd.to_numeric(opt[c], errors="coerce").astype("Int16")
                    memoria_optima = opt.memory_usage(deep=True).sum() / len(ch)
                n += len(ch)
                print(f"  bloque {i:>2}: {n:>12,} filas  ({time.time() - t0:.0f} s)", flush=True)
        except UnicodeDecodeError as e:
            raise RuntimeError(f"El CSV no es UTF-8 válido cerca de la fila {n:,}: {e}") from e
        except pd.errors.ParserError as e:
            raise RuntimeError(f"Error de formato CSV cerca de la fila {n:,}: {e}") from e
    lineas_malas = [str(a.message) for a in avisos if issubclass(a.category, pd.errors.ParserWarning)]

    arreglos = {}
    for c in COLUMNAS:
        a = np.concatenate(partes[c])
        if c in CATEGORICAS:
            a = a.astype(np.int16 if len(catalogos[c]) < 32767 else np.int32)
        arreglos[c] = a
    np.savez(out / "auditoria_codigos.npz", **arreglos)

    meta = {
        "fuente": str(src.relative_to(resolve("."))), "tamano_bytes": src.stat().st_size,
        "saltos_de_linea": lineas, "filas_leidas": n, "lineas_malformadas": lineas_malas,
        "columnas": COLUMNAS, "tipos_inferidos_por_pandas": tipos_inferidos, "ejemplos": ejemplos,
        "faltantes": faltantes, "espacios_extremos": espacios, "no_enteros": no_enteros,
        "memoria_bytes_por_fila": {"texto": memoria_texto, "tipos_recomendados": memoria_optima},
        # Orden de los catálogos = código asignado
        "catalogos": {c: list(catalogos[c].keys()) for c in CATEGORICAS},
        "chunksize": cfg["datos"]["chunksize"], "segundos": round(time.time() - t0, 1), "entorno": entorno(),
    }
    guardar_json(meta, out / "auditoria_catalogos.json")
    print(f"Lectura terminada: {n:,} filas, {len(lineas_malas)} líneas malformadas, {time.time() - t0:.0f} s")
    if n != lineas - 1:
        print(f"AVISO: filas leídas ({n:,}) != saltos de línea - 1 ({lineas - 1:,}). Revisar campos con saltos de línea.")


def cargar(cfg: dict) -> tuple[dict, dict]:
    """Carga los arreglos codificados y los metadatos producidos por ejecutar()."""
    d = resolve(cfg["datos"]["interim_dir"])
    with np.load(d / "auditoria_codigos.npz") as z:
        arreglos = {k: z[k] for k in z.files}
    with open(d / "auditoria_catalogos.json", encoding="utf-8") as f:
        meta = json.load(f)
    return arreglos, meta
