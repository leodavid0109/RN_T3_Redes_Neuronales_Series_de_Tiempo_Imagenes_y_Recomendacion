"""Etapa 4 — Modelos de referencia (baseline) con validación de origen rodante a 30 días.

Aislamiento del test: los datos se cortan en el día anterior al periodo de prueba (2023-12-01, origen del
pronóstico de prueba). Ningún valor del 2 al 31 de diciembre de 2023 se carga; el script lo verifica.

Notación: o = origen (último día con información), h = 1..30 horizonte, fecha objetivo t = o + h.
Regla anti-fuga: un valor y(s) solo puede usarse para pronosticar t con horizonte h si s <= t - h (= o).
Como el último mismo día de la semana conocido en el origen es t - 7k con k = ceil(h / 7), los rezagos
semanales "seguros" son t - 7(k + m), m = 0, 1, 2, ...

Modelos:
  A naive estacional: y(t - 7k); si falta, el mismo día de la semana anterior (hasta `naive_semanas_respaldo`).
  B promedio estacional: media de los valores disponibles en t - 7(k + m), m = 0..3 (cuatro semanas).
  C regresión directa multi-horizonte: una regresión ridge por ruta, por horizonte h y por origen, sobre
    log1p(pasajeros), con rezagos seguros, niveles recientes medidos en el origen y calendario de la fecha objetivo.
Faltantes: nunca se imputan como cero. Una fecha faltante no se entrena (C) ni se evalúa; un predictor faltante
deja sin pronóstico esa fecha, y todas las comparaciones usan las mismas fechas evaluables para todos los modelos.
"""
from __future__ import annotations

import math
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .auditoria import md  # noqa: E402
from .utils import entorno, guardar_json, resolve  # noqa: E402


def desplazar(Y: np.ndarray, d: int) -> np.ndarray:
    """Z[j] = Y[j - d] (NaN si j - d < 0)."""
    Z = np.full_like(Y, np.nan)
    if d < len(Y):
        Z[d:] = Y[:len(Y) - d]
    return Z


def media_movil_hacia_atras(Y: np.ndarray, ventana: int, min_obs: int) -> np.ndarray:
    """M[j] = media de Y[j - ventana + 1 .. j] ignorando faltantes; NaN si hay menos de min_obs observaciones."""
    obs = ~np.isnan(Y)
    cero = np.zeros((1,) + Y.shape[1:])
    cs = np.concatenate([cero, np.cumsum(np.where(obs, Y, 0.0), axis=0)])   # cs[j] = suma de Y[0..j-1]
    cn = np.concatenate([cero, np.cumsum(obs, axis=0)])
    fin = np.arange(1, len(Y) + 1)
    ini = np.maximum(fin - ventana, 0)
    s, n = cs[fin] - cs[ini], cn[fin] - cn[ini]
    return np.where(n >= min_obs, s / np.maximum(n, 1), np.nan)


def ridge(X: np.ndarray, y: np.ndarray, alpha: float):
    """Ridge con intercepto no penalizado y variables estandarizadas. Devuelve (media, escala, beta, intercepto)."""
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    ym = y.mean()
    beta = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (y - ym))
    return mu, sd, beta, ym


def cargar(cfg: dict):
    """Series (fecha × ruta) hasta el día anterior a la prueba, calendario alineado y rutas."""
    cb, cs = cfg["baselines"], cfg["series"]
    corte = pd.Timestamp(cs["prueba_temporada_alta"][0]) - pd.Timedelta(days=1)      # 2023-12-01
    sel = pd.read_csv(resolve(cb["rutas"]), dtype={"origen": str, "destino": str})
    sel["ruta"] = sel.origen + "-" + sel.destino
    pan = pd.read_csv(resolve(cs["processed_dir"]) / "series_origen_panel_cobertura.csv.gz",
                      dtype={"origen": str, "destino": str}, parse_dates=["fecha"])
    pan["ruta"] = pan.origen + "-" + pan.destino
    pan = pan[pan.ruta.isin(sel.ruta) & (pan.fecha >= cb["inicio_datos"]) & (pan.fecha <= corte)]
    assert pan.fecha.max() <= corte, "Fuga: datos del periodo de prueba"
    fechas = pd.date_range(cb["inicio_datos"], corte, freq="D")
    Y = {v: pan.pivot(index="fecha", columns="ruta", values=col).reindex(index=fechas, columns=sel.ruta).astype(float).values
         for v, col in cb["variantes"].items()}
    cal = pd.read_csv(resolve(cfg["calendario"]["archivo"]), parse_dates=["fecha"]).set_index("fecha").reindex(fechas)
    if cal.festivo.isna().any():
        raise ValueError("El calendario no cubre todas las fechas: ejecute python run.py calendario")
    return Y, fechas, cal, sel, corte


def pronosticar(Yv: np.ndarray, fechas: pd.DatetimeIndex, cal: pd.DataFrame, cb: dict, origenes: list[int]):
    """Pronósticos A, B y C para una variante. Devuelve lista de dicts (una fila por modelo, origen, ruta, h)."""
    H, R = cb["horizonte"], Yv.shape[1]
    cr = cb["regresion"]
    # Calendario de la fecha objetivo: día de la semana (6 indicadoras) + variables configuradas
    dow = np.eye(7)[fechas.dayofweek.values][:, 1:]
    CAL = np.hstack([dow, cal[cr["variables_calendario"]].values.astype(float)])
    N28 = media_movil_hacia_atras(Yv, 28, cr["min_obs_nivel_28"])        # nivel de las 4 semanas previas al origen
    N7 = media_movil_hacia_atras(Yv, 7, cr["min_obs_nivel_7"])
    inicios = {s: int(fechas.get_loc(pd.Timestamp(s))) for s in cr["inicios_entrenamiento"]}
    idx = np.arange(len(fechas))
    filas = []
    for h in range(1, H + 1):
        k = math.ceil(h / 7)
        L = np.stack([desplazar(Yv, 7 * (k + m)) for m in range(max(cb["promedio_semanas"], cb["naive_semanas_respaldo"]))])
        # A: primer valor disponible en t-7k, t-7(k+1), ...
        A = np.full_like(Yv, np.nan)
        for m in range(cb["naive_semanas_respaldo"] - 1, -1, -1):
            A = np.where(np.isnan(L[m]), A, L[m])
        # B: media de las semanas disponibles
        Lb = L[:cb["promedio_semanas"]]
        cnt = (~np.isnan(Lb)).sum(0)
        B = np.where(cnt > 0, np.nansum(Lb, 0) / np.maximum(cnt, 1), np.nan)
        # C: predictores para el objetivo j con horizonte h (todos medidos en j - h o antes)
        n28, n7 = desplazar(N28, h), desplazar(N7, h)
        for oi in origenes:
            j = oi + h
            for r in range(R):
                filas.append({"modelo": "A_naive_estacional", "o": oi, "h": h, "r": r, "pred": A[j, r]})
                filas.append({"modelo": "B_promedio_4_semanas", "o": oi, "h": h, "r": r, "pred": B[j, r]})
            for nombre, si in inicios.items():
                for r in range(R):
                    X = np.column_stack([np.log1p(A[:, r]), np.log1p(B[:, r]), np.log1p(n28[:, r]), np.log1p(n7[:, r]), CAL])
                    y = np.log1p(Yv[:, r])
                    ok = np.isfinite(X).all(1) & np.isfinite(y) & (idx >= si) & (idx <= oi)   # objetivos conocidos en el origen
                    pred = pred_sin_tope = np.nan
                    if ok.sum() > X.shape[1] * 5 and np.isfinite(X[j]).all():
                        mu, sd, beta, ym = ridge(X[ok], y[ok], cr["alpha_ridge"])
                        pred_sin_tope = max(float(np.expm1(((X[j] - mu) / sd) @ beta + ym)), 0.0)
                        # Salvaguarda (decidida con validación, no con la prueba): en escala log los efectos de
                        # calendario se multiplican; con 1-2 Semanas Santas de entrenamiento el modelo puede
                        # explotar. Tope = máximo observado en el entrenamiento de la ruta (conocido en el origen).
                        tope = float(np.expm1(y[ok].max())) * cr["factor_tope_maximo_entrenamiento"]
                        pred = min(pred_sin_tope, tope) if cr["aplicar_tope"] else pred_sin_tope
                    filas.append({"modelo": f"C_regresion_desde_{nombre[:7]}", "o": oi, "h": h, "r": r, "pred": pred,
                                  "pred_sin_tope": pred_sin_tope})
    return filas


def metricas(g: pd.DataFrame) -> pd.Series:
    e = g.pred - g.real
    return pd.Series({"n": len(g), "MAE": e.abs().mean(), "RMSE": np.sqrt((e ** 2).mean()), "MASE": (e.abs() / g.escala).mean(),
                      "sesgo_medio": e.mean()})


def ejecutar(cfg: dict) -> None:
    t0 = time.time()
    cb = cfg["baselines"]
    out = resolve(cb["salida_dir"])
    (out / "figuras").mkdir(parents=True, exist_ok=True)
    Y, fechas, cal, sel, corte = cargar(cfg)
    H = cb["horizonte"]
    origenes = [int(fechas.get_loc(pd.Timestamp(o))) for o in cb["origenes_validacion"]]
    # Aislamiento: el último día pronosticado en validación debe ser anterior o igual al origen de la prueba
    assert fechas[max(origenes) + H] <= corte, "Un origen de validación pronostica días posteriores al 2023-12-01"
    rutas = sel.ruta.tolist()
    etiqueta = dict(zip(sel.ruta, [f"{a.title()} → {b.title()}".replace("Bogotá, D.C.", "Bogotá").replace("Cartagena De Indias", "Cartagena")
                                   for a, b in zip(sel.municipio_origen, sel.municipio_destino)]))
    choque = np.zeros((len(fechas), len(rutas)), dtype=bool)
    for c in cb["choques"]:
        cols = range(len(rutas)) if c["rutas"] == ["todas"] else [rutas.index(x) for x in c["rutas"]]
        filas_c = (fechas >= c["desde"]) & (fechas <= c["hasta"])
        for col in cols:
            choque[filas_c, col] = True

    print("Pronósticos (variantes × modelos × orígenes × horizontes)", flush=True)
    todas = []
    for v, Yv in Y.items():
        t1 = time.time()
        p = pd.DataFrame(pronosticar(Yv, fechas, cal, cb, origenes))
        p["variante"] = v
        p["real"] = Yv[p.o + p.h, p.r]
        # Escala MASE: error medio del naive estacional de 7 días dentro de la muestra disponible en el origen
        d7 = np.abs(Yv - desplazar(Yv, 7))
        esc = {(oi, r): np.nanmean(d7[:oi + 1, r]) for oi in origenes for r in range(len(rutas))}
        p["escala"] = [esc[(o, r)] for o, r in zip(p.o, p.r)]
        p["choque"] = choque[p.o + p.h, p.r]
        todas.append(p)
        print(f"  {v}: {len(p):,} pronósticos en {time.time() - t1:.0f} s", flush=True)
    P = pd.concat(todas, ignore_index=True)
    P["origen"] = fechas[P.o].strftime("%Y-%m-%d")
    P["fecha"] = fechas[P.o + P.h].strftime("%Y-%m-%d")
    P["ruta"] = [rutas[r] for r in P.r]
    P["grupo_h"] = pd.cut(P.h, [g[0] - 1 for g in cb["grupos_horizonte"]] + [cb["grupos_horizonte"][-1][1]],
                          labels=[f"{a}-{b}" for a, b in cb["grupos_horizonte"]])
    # Fechas evaluables: real observado y pronóstico disponible en TODOS los modelos (misma muestra para comparar)
    piv = P.pivot_table(index=["variante", "o", "h", "r"], columns="modelo", values="pred", aggfunc="first")
    comunes = piv.notna().all(1)
    P = P.join(comunes.rename("todos_modelos"), on=["variante", "o", "h", "r"])
    P["evaluable"] = P.real.notna() & P.todos_modelos
    cols_p = ["variante", "modelo", "origen", "fecha", "h", "grupo_h", "ruta", "real", "pred", "pred_sin_tope", "escala", "choque", "evaluable"]
    P[cols_p].round(3).to_csv(out / "predicciones_validacion.csv.gz", index=False, encoding="utf-8", compression="gzip")

    E = P[P.evaluable]
    cob = P.groupby(["variante", "modelo"]).agg(pronosticos=("pred", "size"), con_real=("real", lambda x: int(x.notna().sum())),
                                                sin_prediccion=("pred", lambda x: int(x.isna().sum())),
                                                evaluables=("evaluable", "sum")).reset_index()
    cob.to_csv(out / "00_cobertura_evaluacion.csv", index=False, encoding="utf-8")
    m_glob = E.groupby(["variante", "modelo"]).apply(metricas, include_groups=False).reset_index()
    m_h = E.groupby(["variante", "modelo", "grupo_h"], observed=True).apply(metricas, include_groups=False).reset_index()
    m_r = E.groupby(["variante", "modelo", "ruta"]).apply(metricas, include_groups=False).reset_index()
    m_r["ruta_nombre"] = m_r.ruta.map(etiqueta)
    m_hd = E.groupby(["variante", "modelo", "h"]).apply(metricas, include_groups=False).reset_index()
    m_o = E.groupby(["variante", "modelo", "origen"]).apply(metricas, include_groups=False).reset_index()
    sens = E[~E.choque].groupby(["variante", "modelo"]).apply(metricas, include_groups=False).reset_index()
    # Efecto del tope en la regresión: mismas fechas, predicción sin tope
    Ec = E[E.modelo.str.startswith("C_")].copy()
    Ec["tope_activo"] = Ec.pred_sin_tope > Ec.pred + 1e-9
    sin_tope = Ec.assign(pred=Ec.pred_sin_tope).groupby(["variante", "modelo"]).apply(metricas, include_groups=False).reset_index()
    sin_tope["predicciones_con_tope_activo"] = Ec.groupby(["variante", "modelo"]).tope_activo.sum().values
    sin_tope.round(4).to_csv(out / "07_regresion_sin_tope.csv", index=False, encoding="utf-8")
    for df, n in ((m_glob, "01_metricas_globales"), (m_h, "02_metricas_por_horizonte"), (m_r, "03_metricas_por_ruta"),
                  (m_hd, "04_metricas_por_dia_horizonte"), (m_o, "05_metricas_por_origen"), (sens, "06_metricas_sin_dias_de_choque")):
        df.round(4).to_csv(out / f"{n}.csv", index=False, encoding="utf-8")
    # Mejor modelo por ruta (principal, MASE)
    mr = m_r[m_r.variante == "principal"].pivot(index="ruta", columns="modelo", values="MASE")
    mejor = mr.idxmin(1).value_counts().to_dict()
    # Selección de la configuración de la regresión SOLO con validación (principal, MASE global)
    mg = m_glob[m_glob.variante == "principal"].set_index("modelo").MASE
    c_mods = [m for m in mg.index if m.startswith("C_")]
    c_elegido = mg[c_mods].idxmin()
    R = {"entorno": entorno(), "corte_datos": str(corte.date()), "origenes": cb["origenes_validacion"], "horizonte": H,
         "evaluables_por_variante": E.groupby("variante").size().div(E.modelo.nunique()).astype(int).to_dict(),
         "regresion_elegida_en_validacion": c_elegido, "mase_global_principal": mg.round(4).to_dict(),
         "mejor_modelo_por_ruta_principal": mejor}

    # ------------------------------------------------------------------ Figuras
    mods = ["A_naive_estacional", "B_promedio_4_semanas", c_elegido]
    fig, ax = plt.subplots(1, 2, figsize=(15, 5))
    for a, v in zip(ax, Y):
        d = m_hd[(m_hd.variante == v)]
        for m in sorted(d.modelo.unique()):
            x = d[d.modelo == m]
            a.plot(x.h, x.MASE, marker="o", ms=3, label=m, lw=2 if m in mods else 1, ls="-" if m in mods else "--")
        for g in cb["grupos_horizonte"][1:]:
            a.axvline(g[0] - 0.5, color="0.7", lw=0.8)
        a.set_xlabel("Horizonte (días)")
        a.set_ylabel("MASE (escala: naive estacional 7 d)")
        a.set_title(f"Variante {v}")
        a.legend(fontsize=7)
    fig.suptitle("Fig. B1 — Error por horizonte, validación con 11 orígenes mensuales (2022-12-31 a 2023-10-31)")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figB1_mase_por_horizonte.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 7))
    mrp = mr[mods].rename(index=etiqueta).loc[[etiqueta[r] for r in rutas]]
    yy = np.arange(len(mrp))
    for i, m in enumerate(mods):
        ax.barh(yy + (i - 1) * 0.27, mrp[m], height=0.27, label=m)
    ax.set_yticks(yy, mrp.index, fontsize=8)
    ax.invert_yaxis()
    ax.axvline(1, color="k", lw=0.6)
    ax.set_xlabel("MASE (validación, variante principal)")
    ax.legend(fontsize=8)
    ax.set_title("Fig. B2 — MASE por ruta y modelo")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figB2_mase_por_ruta.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(8, 2, figsize=(16, 22), sharex=True)
    Pp = P[(P.variante == "principal") & P.modelo.isin(mods)].copy()
    Pp["fecha"] = pd.to_datetime(Pp.fecha)
    for i, r in enumerate(rutas):
        a = ax[i // 2, i % 2]
        x = Pp[Pp.ruta == r]
        real = x.drop_duplicates("fecha").sort_values("fecha")
        a.plot(real.fecha, real.real, color="k", lw=0.8, label="real")
        for m in mods:
            xm = x[x.modelo == m].sort_values("fecha")
            a.plot(xm.fecha, xm.pred, lw=0.8, label=m)
        a.set_title(etiqueta[r], fontsize=10)
        a.set_ylim(bottom=0)
    ax[0, 0].legend(fontsize=7)
    fig.suptitle("Fig. B3 — Real frente a pronóstico, 2023-01-01 a 2023-11-30 (cada mes pronosticado desde el último día del mes anterior)", y=1.0)
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figB3_real_vs_pronostico.png", dpi=110, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------ Validaciones y reporte
    checks = [("datos cortados en el origen de la prueba", P.fecha.max() <= str(corte.date()) and len(fechas) and fechas[-1] == corte),
              ("último día pronosticado en validación <= 2023-12-01", P.fecha.max() <= str(corte.date())),
              ("faltantes reales nunca se evalúan", not E.real.isna().any()),
              ("misma muestra para todos los modelos", E.groupby(["variante", "modelo"]).size().groupby("variante").nunique().eq(1).all()),
              ("predicciones no negativas", (E.pred >= 0).all()),
              ("16 rutas evaluadas", E.ruta.nunique() == 16)]
    t_chk = pd.DataFrame([{"validacion": n, "resultado": "OK" if bool(ok) else "FALLA"} for n, ok in checks])
    t_chk.to_csv(out / "00_validaciones.csv", index=False, encoding="utf-8")
    R["validaciones"] = t_chk.set_index("validacion").resultado.to_dict()
    R["segundos"] = round(time.time() - t0, 1)
    guardar_json(R, out / "resumen_baselines.json")
    tabla_h = m_h.pivot_table(index=["variante", "modelo"], columns="grupo_h", values="MASE", observed=True).round(3).reset_index()
    rep = ["# Baselines — reporte generado automáticamente (Etapa 4)", "", f"Datos hasta {corte.date()}; prueba no cargada.", "",
           "## Validaciones", "", md(t_chk), "", "## Cobertura de la evaluación", "", md(cob), "",
           "## Métricas globales", "", md(m_glob.round(3)), "", "## MASE por grupo de horizonte", "", md(tabla_h), "",
           "## Métricas por grupo de horizonte (completas)", "", md(m_h.round(3)), "",
           "## Sin días de choque (sensibilidad)", "", md(sens.round(3)), "",
           "## Regresión sin el tope (mismas fechas)", "", md(sin_tope.round(3)), "",
           "## Por ruta (principal)", "", md(m_r[m_r.variante == "principal"].round(3)), "",
           "## Por origen (principal)", "", md(m_o[m_o.variante == "principal"].round(3)), "", f"## Resumen", "", f"{R}", ""]
    (out / "reporte_baselines.md").write_text("\n".join(rep), encoding="utf-8")
    if (t_chk.resultado == "FALLA").any():
        raise AssertionError(t_chk.to_string())
    print(f"Baselines terminados en {time.time() - t0:.0f} s. Regresión elegida en validación: {c_elegido}. MASE: {R['mase_global_principal']}")
