"""Funciones comunes a la auditoría (Etapa 1) y a la construcción de series (Etapa 2).

Se mantienen en un solo lugar para que ambas etapas interpreten las fechas, identifiquen
filas idénticas y midan distancias exactamente de la misma forma.
"""
from __future__ import annotations

import re
from datetime import date

import numpy as np
import pandas as pd

MESES = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
RE_FECHA = re.compile(r"^(\d{4}) ([A-Z][a-z]{2}) (\d{2}) 12:00:00 AM$")   # formato observado en el diagnóstico


def clave_mixta(cols: list[np.ndarray], cards: list[int]) -> np.ndarray:
    """Combina varias columnas codificadas en un único entero exacto (base mixta, sin colisiones)."""
    if np.prod([float(c) for c in cards]) >= 2.0 ** 63:
        raise OverflowError("La combinación de columnas no cabe en 64 bits")
    k = np.zeros(len(cols[0]), dtype=np.uint64)
    for a, c in zip(cols, cards):
        k = k * np.uint64(c) + a.astype(np.uint64)
    return k


def clave_fila_completa(A: dict, cat: dict) -> tuple[np.ndarray, list[int]]:
    """Clave entera que es igual para dos filas solo si coinciden en las 10 columnas.

    Orden de las columnas: TERMINAL, CLASE, NIVEL, ORIGEN, DESTINO, FECHA, HORA, TIPO, DESPACHOS, PASAJEROS.
    DESPACHOS y PASAJEROS se recodifican a 0..k-1 (np.unique) para que la base mixta sea mínima.
    Devuelve la clave y las cardinalidades usadas (en ese orden).
    """
    vD, iD = np.unique(A["DESPACHOS"], return_inverse=True)
    vP, iP = np.unique(A["PASAJEROS"], return_inverse=True)
    cols = [A["TERMINAL"], A["CLASE_VEHICULO"], A["NIVEL_SERVICIO"], A["MUNICIPIO_ORIGEN_RUTA"], A["MUNICIPIO_DESTINO_RUTA"],
            A["FECHA_DESPACHO"], A["HORA_DESPACHO"], A["TIPO_DESPACHO"], iD, iP]
    cards = [len(cat["TERMINAL"]), len(cat["CLASE_VEHICULO"]), len(cat["NIVEL_SERVICIO"]), len(cat["MUNICIPIO_ORIGEN_RUTA"]),
             len(cat["MUNICIPIO_DESTINO_RUTA"]), len(cat["FECHA_DESPACHO"]), len(cat["HORA_DESPACHO"]),
             len(cat["TIPO_DESPACHO"]), len(vD), len(vP)]
    return clave_mixta(cols, cards), cards


def interpretar_fechas(catalogo, filas_por_texto: np.ndarray, f_min: date, f_desc: date):
    """Clasifica cada texto de FECHA_DESPACHO y asigna un índice de día.

    Estados: valida, posterior_a_descarga, anterior_a_minimo, fecha_imposible, formato_desconocido.
    Devuelve (tabla por texto, primera fecha válida, número de días, índice de día por código de texto;
    -1 si la fecha no es válida). Ninguna fecha se corrige.
    """
    info = []
    for k, txt in enumerate(catalogo):
        m = RE_FECHA.match(txt)
        estado, d = "formato_desconocido", None
        if m:
            try:
                d = date(int(m.group(1)), MESES[m.group(2)], int(m.group(3)))
                estado = "valida" if f_min <= d <= f_desc else ("posterior_a_descarga" if d > f_desc else "anterior_a_minimo")
            except (KeyError, ValueError):
                estado = "fecha_imposible"
        info.append({"texto": txt, "estado": estado, "fecha": d, "filas": int(filas_por_texto[k])})
    t_f = pd.DataFrame(info)
    validas = t_f[t_f.estado == "valida"]
    base = validas.fecha.min()
    ndias = (validas.fecha.max() - base).days + 1
    dia_de_codigo = np.array([(d - base).days if e == "valida" else -1 for d, e in zip(t_f.fecha, t_f.estado)], dtype=np.int32)
    return t_f, base, ndias, dia_de_codigo


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta (km) entre coordenadas geográficas."""
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))
