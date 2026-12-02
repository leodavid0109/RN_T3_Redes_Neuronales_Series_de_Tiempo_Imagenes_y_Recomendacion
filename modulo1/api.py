"""Interfaz pública del Módulo 1 para la aplicación (`from modulo1.api import ...`).

Diseño (acordado con la integración):
  - NO importa TensorFlow ni reentrena nada. Solo lee los pronósticos YA calculados en
    `resultados/prueba/` y reutiliza el dimensionamiento operativo de `src/m1/operacion.py`.
    Así funciona en el entorno CPU de la app (Python 3.14), donde TensorFlow no está disponible.
  - Pronóstico: periodo de prueba evaluado una sola vez (origen 2023-12-01, días 2023-12-02..31).
    Los modelos están congelados; la app NO genera pronósticos de sustitución.

Funciones públicas:
  rutas()                                  -> catálogo de las 16 rutas (8 pares, ambos sentidos)
  modelos()                                -> modelos de pronóstico disponibles
  forecast(ruta, modelo=...)               -> pronóstico 30 días de una ruta (puntual, P90, real)
  size_fleet(par, ocupacion=..., cuantil=..., ...) -> flota y conductores de un par (ida+vuelta)

Todas devuelven tipos nativos de Python/listas (serializables a JSON), sin objetos de pandas.
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

# La ciencia operativa vive en src/m1/operacion.py. Se importa sin arrastrar TensorFlow.
_RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(_RAIZ / "src"))
from m1.operacion import dimensionar, parametros, plantilla, resumen  # noqa: E402

_PRED = _RAIZ / "resultados" / "prueba" / "predicciones_prueba.csv.gz"
_P90 = _RAIZ / "resultados" / "prueba" / "predicciones_p90_prueba.csv.gz"
_RUTAS = _RAIZ / "data" / "processed" / "rutas_seleccionadas_propuesta.csv"
_CFG_OP = _RAIZ / "configs" / "operacion.json"

MODELO_PRINCIPAL = "C_ridge_2021-07_con_tope"          # modelo congelado por MASE en validación
MODELOS_PUNTUALES = ["C_ridge_2021-07_con_tope", "MLP_ensamble_5", "GRU_ensamble_5",
                     "A_naive_estacional", "B_promedio_4_semanas"]
_NOMBRE = {"C_ridge_2021-07_con_tope": "Ridge con tope (principal)", "MLP_ensamble_5": "MLP (ensamble 5 semillas)",
           "GRU_ensamble_5": "GRU (ensamble 5 semillas)", "A_naive_estacional": "Naïve estacional",
           "B_promedio_4_semanas": "Promedio 4 semanas"}


# --------------------------------------------------------------------------- carga perezosa y cacheada
@lru_cache(maxsize=1)
def _sel() -> pd.DataFrame:
    s = pd.read_csv(_RUTAS, dtype={"origen": str, "destino": str})
    s["ruta"] = s.origen + "-" + s.destino
    return s


@lru_cache(maxsize=1)
def _pred() -> pd.DataFrame:
    return pd.read_csv(_PRED, dtype={"ruta": str})


@lru_cache(maxsize=1)
def _p90() -> pd.DataFrame:
    return pd.read_csv(_P90, dtype={"ruta": str})


@lru_cache(maxsize=1)
def _cfg_op() -> dict:
    with open(_CFG_OP, encoding="utf-8") as f:
        return json.load(f)["operacion"]


# --------------------------------------------------------------------------- API pública
def rutas() -> list[dict]:
    """Catálogo de las 16 rutas. Cada una indica a qué par pertenece (para el dimensionamiento)."""
    s = _sel()
    return [{"ruta": r.ruta, "par": int(r.par), "origen": r.origen, "destino": r.destino,
             "nombre": f"{r.municipio_origen.title()} → {r.municipio_destino.title()}"
             .replace("Bogotá, D.C.", "Bogotá").replace("Cartagena De Indias", "Cartagena"),
             "distancia_km": float(r.distancia_km)} for r in s.itertuples()]


def pares() -> list[dict]:
    """Los 8 pares (ida+vuelta), unidad del dimensionamiento de flota."""
    co = _cfg_op()["pares"]
    s = _sel()
    out = []
    for par, g in s.groupby("par"):
        a, b = g.ruta.tolist()
        out.append({"par": int(par), "nombre": co[str(par)]["nombre"], "ruta_ida": a, "ruta_vuelta": b,
                    "clase_vehiculo": co[str(par)]["clase"], "horas_recorrido": co[str(par)]["horas_recorrido"]})
    return out


def modelos() -> list[dict]:
    """Modelos de pronóstico disponibles (clave y nombre legible). El primero es el principal."""
    disponibles = set(_pred().modelo.unique())
    return [{"clave": m, "nombre": _NOMBRE[m], "principal": m == MODELO_PRINCIPAL}
            for m in MODELOS_PUNTUALES if m in disponibles]


def forecast(ruta: str, modelo: str = MODELO_PRINCIPAL) -> dict:
    """Pronóstico de 30 días (2023-12-02..31) de una ruta-sentido.

    Devuelve listas alineadas por fecha: `puntual` del modelo pedido, banda `p90` (del MLP) y
    el valor `real` observado (para graficar la comparación). No reentrena: lee lo ya calculado.
    """
    if ruta not in set(_sel().ruta):
        raise ValueError(f"Ruta desconocida: {ruta!r}. Use api.rutas() para ver las válidas.")
    if modelo not in MODELOS_PUNTUALES:
        raise ValueError(f"Modelo desconocido: {modelo!r}. Use api.modelos().")
    P = _pred()
    x = P[(P.modelo == modelo) & (P.ruta == ruta)].sort_values("h")
    if x.empty:
        raise ValueError(f"Sin pronóstico guardado para {ruta!r} con {modelo!r}.")
    q = _p90()
    qb = q[q.ruta == ruta].sort_values("h")
    nombre = next(r["nombre"] for r in rutas() if r["ruta"] == ruta)
    return {"ruta": ruta, "nombre": nombre, "modelo": modelo, "modelo_nombre": _NOMBRE[modelo],
            "origen": "2023-12-01", "horizonte_dias": int(len(x)),
            "fechas": x.fecha.tolist(),
            "puntual": [round(v, 1) for v in x.pred.tolist()],
            "p90": [round(v, 1) for v in qb.pred.tolist()] if not qb.empty else None,
            "real": [None if pd.isna(v) else round(v, 1) for v in x.real.tolist()]}


def _matriz_demanda(modelo: str) -> pd.DataFrame:
    """Demanda (fecha × ruta) con el modelo pedido, en el orden de rutas que espera dimensionar()."""
    P = _pred()
    ruta_orden = _sel().ruta.tolist()
    base = P[P.modelo == MODELO_PRINCIPAL].pivot_table(index="fecha", columns="ruta", values="pred")
    m = P[P.modelo == modelo].pivot_table(index="fecha", columns="ruta", values="pred")
    return m.reindex(columns=ruta_orden).fillna(base.reindex(columns=ruta_orden))


def size_fleet(par: int, ocupacion: float | None = None, cuantil: str = "puntual",
               modelo: str = MODELO_PRINCIPAL, cuota_mercado: float | None = None) -> dict:
    """Flota y conductores de un par (ida+vuelta) para los 30 días.

    Parámetros que la app puede exponer como controles:
      par          1..8 (ver api.pares()).
      ocupacion    fracción de sillas objetivo (0-1). None = valor de configuración (0,85).
      cuantil      "puntual" (demanda esperada) o "p90" (demanda alta, ~30 % mayor).
      modelo       modelo de pronóstico puntual a usar (ver api.modelos()).
      cuota_mercado fracción de la demanda del corredor que atiende la empresa. None = config (0,20).

    Devuelve totales del par y el detalle diario. No reentrena: dimensiona sobre pronósticos guardados.
    """
    co = json.loads(json.dumps(_cfg_op()))                   # copia editable
    if ocupacion is not None:
        co["ocupacion_objetivo"]["valor"] = float(ocupacion)
    if cuota_mercado is not None:
        co["cuota_mercado"]["valor"] = float(cuota_mercado)
    p = parametros(co)
    if str(par) not in p["pares"]:
        raise ValueError(f"Par desconocido: {par!r}. Use api.pares() (1..8).")

    if cuantil == "p90":                                     # banda P90 por ruta; si falta, usa el puntual
        q = _p90()
        ruta_orden = _sel().ruta.tolist()
        dem = q.pivot_table(index="fecha", columns="ruta", values="pred").reindex(columns=ruta_orden)
        dem = dem.fillna(_matriz_demanda(modelo))
    elif cuantil == "puntual":
        dem = _matriz_demanda(modelo)
    else:
        raise ValueError(f"cuantil debe ser 'puntual' o 'p90', no {cuantil!r}.")

    op_todos = dimensionar(dem, _sel(), p)
    op = op_todos[op_todos.par == int(par)].copy()
    r = resumen(op, p)
    return {"par": int(par), "nombre": op.par_nombre.iloc[0], "cuantil": cuantil, "modelo": modelo,
            "ocupacion_objetivo": p["ocupacion_objetivo"], "cuota_mercado": p["cuota"],
            "flota_pico": int(r["flota_pico"]), "vehiculos_dia_mes": int(r["vehiculos_dia"]),
            "despachos_mes": int(r["despachos"]), "conductores_turno_pico": int(r["conductores_turno_pico"]),
            "plantilla_conductores": int(plantilla(op, p)), "tramos_por_vehiculo_dia": int(op.tramos_por_vehiculo.iloc[0]),
            "conductores_por_tramo": int(op.conductores_por_tramo.iloc[0]),
            "detalle_diario": [{"fecha": f, "vehiculos": int(v), "conductores_turno": int(k),
                                "despachos_ida": int(na), "despachos_vuelta": int(nb)}
                               for f, v, k, na, nb in zip(op.fecha, op.vehiculos, op.conductores_turno,
                                                          op.despachos_a, op.despachos_b)]}


# --------------------------------------------------------------------------- autocomprobación
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")                 # la consola de Windows (cp1252) no imprime "→"
    print("rutas:", len(rutas()), "| pares:", len(pares()), "| modelos:", [m["clave"] for m in modelos()])
    f = forecast("11001-50001")
    print("forecast 11001-50001:", f["nombre"], "| dias:", f["horizonte_dias"],
          "| puntual[0]:", f["puntual"][0], "| p90[0]:", f["p90"][0], "| real[0]:", f["real"][0])
    s1 = size_fleet(1)
    s2 = size_fleet(1, ocupacion=0.70, cuantil="p90")
    print("size_fleet par 1 (0.85, puntual): flota", s1["flota_pico"], "conductores", s1["plantilla_conductores"])
    print("size_fleet par 1 (0.70, p90):     flota", s2["flota_pico"], "conductores", s2["plantilla_conductores"])
    print("OK")
