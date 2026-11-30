"""Figuras complementarias del cierre: descomposición de una ruta y diagramas de arquitectura (MLP y GRU).

Solo usa datos hasta 2023-12-01 (cargar() corta antes de la prueba).
Descomposición aditiva en log1p(pasajeros), método clásico por medias móviles (sin dependencias nuevas):
  tendencia  T_t = media móvil centrada de 365 días (mín. 180 observados);
  anual      A_t = media móvil centrada de 29 días − T_t  (variación lenta dentro del año);
  semanal    S_t = media por día de la semana de [log1p(y) − media móvil de 29 días];
  residuo    e_t = log1p(y) − T_t − A_t − S_t.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .baselines import cargar  # noqa: E402
from .utils import resolve  # noqa: E402


def descomposicion(cfg, ruta: str, out):
    Y, fechas, cal, sel, corte = cargar(cfg)
    i = sel.ruta.tolist().index(ruta)
    nombre = f"{sel.municipio_origen[i].title()} → {sel.municipio_destino[i].title()}".replace("Bogotá, D.C.", "Bogotá")
    s = pd.Series(np.log1p(Y["principal"][:, i]), index=fechas)
    T = s.rolling(365, center=True, min_periods=180).mean()
    M29 = s.rolling(29, center=True, min_periods=15).mean()
    A = M29 - T
    S = (s - M29).groupby(s.index.dayofweek).transform("mean")
    e = s - T - A - S
    fig, ax = plt.subplots(5, 1, figsize=(13, 11), sharex=True)
    for a, (x, t) in zip(ax, ((s, "log1p(pasajeros) observado"), (T, "Tendencia (media móvil 365 d)"), (A, "Componente anual (MM 29 d − tendencia)"),
                              (S, "Componente semanal (media por día de la semana)"), (e, "Residuo"))):
        a.plot(x.index, x.values, lw=0.7)
        a.set_title(t, fontsize=9)
    fig.suptitle(f"Fig. D1 — Descomposición de {nombre} (2021-01-01 a {corte.date()}, escala log)")
    fig.tight_layout()
    fig.savefig(out / "figD1_descomposicion_ruta.png", dpi=110)
    plt.close(fig)
    fac = np.expm1(S.groupby(S.index.dayofweek).first())
    pd.DataFrame({"dia_semana": ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"], "efecto_log": S.groupby(S.index.dayofweek).first().values,
                  "factor_multiplicativo": np.exp(S.groupby(S.index.dayofweek).first().values)}).round(3).to_csv(
        out / "D1_efecto_semanal.csv", index=False, encoding="utf-8")
    return fac


def diagrama(out):
    def cajas(ax, bloques, titulo):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, len(bloques) + 0.5)
        ax.axis("off")
        for j, (txt, color) in enumerate(bloques):
            y = len(bloques) - j - 0.5
            ax.add_patch(plt.Rectangle((0.5, y - 0.35), 9, 0.7, fc=color, ec="k", lw=0.8))
            ax.text(5, y, txt, ha="center", va="center", fontsize=8)
            if j < len(bloques) - 1:
                ax.annotate("", (5, y - 0.65), (5, y - 0.35), arrowprops=dict(arrowstyle="->"))
        ax.set_title(titulo, fontsize=10)
    fig, ax = plt.subplots(1, 2, figsize=(15, 7.5))
    cajas(ax[0], [("Entradas: historia 56 (log1p(y)−L) + máscara 56 + calendario 30×18 = 540 + nivel 1 + embedding ruta 4  →  657", "#dbe9f6"),
                  ("Dense 128, ReLU, L2 1e-4  (84.224 parámetros)", "#f6e3db"), ("Dropout 0,1", "#eeeeee"),
                  ("Dense 64, ReLU, L2 1e-4  (8.256)", "#f6e3db"), ("Dropout 0,1", "#eeeeee"),
                  ("Dense 30, lineal = log tasa relativa  (1.950)", "#e3f6db"),
                  ("ŷ_h = exp(salida_h) × media28,  h = 1..30   |   Embedding 16×4 (64)   |   Total 94.494", "#ffffff")],
          "MLP global cfg5 (pérdida Poisson)")
    cajas(ax[1], [("Secuencia 56 pasos × 20 (log1p(y)−L, máscara, 7 día semana, 11 calendario)", "#dbe9f6"),
                  ("GRU (u unidades): z, r, h̃; devuelve h_56", "#f6e3db"),
                  ("Concatenar h_56 + calendario futuro 540 + nivel 1 + embedding ruta 4", "#dbe9f6"),
                  ("Dense 64, ReLU, L2 1e-4", "#f6e3db"), ("Dropout", "#eeeeee"),
                  ("Dense 30, lineal = log tasa relativa", "#e3f6db"),
                  ("ŷ_h = exp(salida_h) × media28,  h = 1..30   (parámetros: ver resumen_gru.json)", "#ffffff")],
          "GRU global (pérdida Poisson)")
    fig.suptitle("Fig. A1 — Arquitecturas finales (salida directa de 30 días, una red para las 16 rutas)")
    fig.tight_layout()
    fig.savefig(out / "figA1_arquitecturas.png", dpi=110)
    plt.close(fig)


def ejecutar(cfg: dict) -> None:
    out = resolve("figuras")
    out.mkdir(parents=True, exist_ok=True)
    fac = descomposicion(cfg, cfg.get("figuras", {}).get("ruta_descomposicion", "11001-73001"), out)
    diagrama(out)
    print(f"Figuras en {out}. Efecto semanal (factor − 1): {fac.round(3).to_dict()}")
