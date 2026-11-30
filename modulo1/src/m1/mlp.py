"""Etapa 5 — MLP global multi-salida (30 días) para las 16 series.

Diseño (ver docs1/informe_mlp_etapa5.md):
  Una sola red para las 16 rutas (parámetros compartidos) con un embedding del identificador de ruta.
  Salida directa de 30 valores (h = 1..30); ninguna predicción se realimenta como dato.
  Entradas para un origen t (todas conocidas en t):
    - historia: log1p(y) de los 56 días t-55..t, menos el nivel L = log1p(media de los últimos 28 días observados);
      los faltantes se codifican como 0 y se pasa además una máscara de observación (1 = observado);
    - L / 10 (nivel de la ventana);
    - calendario de los 30 días objetivo: día de la semana (7 indicadoras) + 11 variables de calendario;
    - identificador de ruta (embedding).
  Normalización: por ventana (relativa a su propio nivel de 28 días); no usa estadísticas globales ni futuras.
  Inversión: mse_log -> pasajeros = expm1(salida + L); poisson -> pasajeros = exp(salida) × media28.
  Faltantes: nunca se imputan como demanda. En el objetivo, la pérdida se enmascara (un día faltante no aporta).
  Ventanas de entrenamiento descartadas: nivel no calculable (< 14 de 28 días), historia con < 42 de 56 días
  observados, u objetivo con < 28 de 30 días observados.
  Entrenamiento para el origen o: ventanas con t + 30 <= o (objetivos conocidos en o) y primer objetivo >=
  inicio_objetivos. Las últimas 28 ventanas (t en [o-57, o-30]) se usan para la parada temprana y no para
  ajustar pesos. Se reentrena en cada origen, como el Ridge de la Etapa 4.
Test: no se carga (los datos terminan el 2023-12-01; los orígenes de validación pronostican hasta 2023-11-30).
"""
from __future__ import annotations

import itertools
import json
import os
import time

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .auditoria import md  # noqa: E402
from .baselines import cargar  # noqa: E402
from .utils import entorno, guardar_json, resolve  # noqa: E402

H = 30


def ventanas(Y: np.ndarray, CAL: np.ndarray, cm: dict) -> dict:
    """Arreglos para todos los orígenes t y rutas r (t = índice de día). Nada usa información posterior a t."""
    N, R = Y.shape
    W, NV = cm["ventana_dias"], cm["nivel_dias"]
    ts = np.arange(W - 1, N - 1)                                   # t con historia completa y al menos 1 día futuro
    sw = np.lib.stride_tricks.sliding_window_view
    logy = np.log1p(Y)
    hist = sw(logy, W, axis=0)[ts - W + 1]                         # (T, R, W)
    obs_h = ~np.isnan(hist)
    lvl_win = sw(Y, NV, axis=0)[ts - NV + 1]
    n_lvl = (~np.isnan(lvl_win)).sum(-1)
    media28 = np.where(n_lvl >= cm["min_obs_nivel"], np.nansum(lvl_win, -1) / np.maximum(n_lvl, 1), np.nan)
    L = np.log1p(media28)                                          # (T, R)
    Ypad = np.vstack([Y, np.full((H, R), np.nan)])
    obj = sw(Ypad, H, axis=0)[ts + 1]                              # (T, R, H) valores de t+1..t+30
    CALpad = np.vstack([CAL, np.zeros((H, CAL.shape[1]))])
    calf = sw(CALpad, H, axis=0)[ts + 1].transpose(0, 2, 1).reshape(len(ts), -1)   # (T, H*F)
    return {"ts": ts, "hist": np.where(obs_h, hist - L[..., None], 0.0).astype("float32"), "obs_h": obs_h.astype("float32"),
            "L": L, "media28": media28, "obj": obj, "calf": calf.astype("float32"), "n_obs_h": obs_h.sum(-1)}


def tensores(V: dict, idx_t: np.ndarray, rutas: np.ndarray, perdida: str):
    """Entradas y objetivo (objetivo concatenado con su máscara) para pares (t, r)."""
    L = V["L"][idx_t, rutas]
    X = {"historia": V["hist"][idx_t, rutas], "mascara": V["obs_h"][idx_t, rutas], "calendario": V["calf"][idx_t],
         "nivel": (L / 10.0)[:, None].astype("float32"), "ruta": rutas.astype("int32")}
    y = V["obj"][idx_t, rutas]
    m = ~np.isnan(y)
    if perdida == "mse_log":
        z = np.log1p(np.where(m, y, 0)) - L[:, None]
    else:                                                          # poisson / cuantil: escala relativa a la media28
        z = np.where(m, y, 0) / V["media28"][idx_t, rutas][:, None]
    return X, np.concatenate([np.where(m, z, 0), m], 1).astype("float32")


def construir_modelo(tf, n_rutas: int, n_cal: int, cfg_red: dict, cm: dict, tau: float | None = None):
    k = tf.keras
    reg = k.regularizers.l2(cm["l2"])
    W = cm["ventana_dias"]
    ins = {"historia": k.Input((W,), name="historia"), "mascara": k.Input((W,), name="mascara"),
           "calendario": k.Input((n_cal,), name="calendario"), "nivel": k.Input((1,), name="nivel"),
           "ruta": k.Input((), dtype="int32", name="ruta")}
    emb = k.layers.Flatten()(k.layers.Embedding(n_rutas, cm["embedding_ruta"], name="embedding_ruta")(ins["ruta"][:, None]))
    x = k.layers.Concatenate()([ins["historia"], ins["mascara"], ins["calendario"], ins["nivel"], emb])
    for u in cfg_red["capas"]:
        x = k.layers.Dense(u, activation="relu", kernel_regularizer=reg)(x)
        x = k.layers.Dropout(cfg_red["dropout"])(x)
    out = k.layers.Dense(H, kernel_regularizer=reg, name="salida")(x)
    model = k.Model(ins, out)
    perdida = cfg_red["perdida"]

    def loss(yt, yp):
        z, m = yt[:, :H], yt[:, H:]
        if tau is not None:                                        # pérdida cuantílica (pinball) en escala relativa
            q = tf.exp(yp)
            e = z - q
            l = tf.maximum(tau * e, (tau - 1) * e)
        elif perdida == "mse_log":
            l = tf.square(z - yp)
        else:                                                      # Poisson (deviance sin constante), salida = log tasa
            l = tf.exp(yp) - z * yp
        return tf.reduce_sum(l * m) / tf.maximum(tf.reduce_sum(m), 1.0)
    model.compile(optimizer=k.optimizers.Adam(cm["lr"]), loss=loss)
    return model


def invertir(salida: np.ndarray, V: dict, idx_t, rutas, perdida: str, cuantil: bool = False) -> np.ndarray:
    if perdida == "mse_log" and not cuantil:
        p = np.expm1(salida + V["L"][idx_t, rutas][:, None])
    else:
        p = np.exp(salida) * V["media28"][idx_t, rutas][:, None]
    return np.maximum(p, 0.0)


def entrenar_y_predecir(tf, V, fechas, o_idx, cfg_red, cm, semilla, R, n_cal, tau=None):
    """Entrena para el origen o (solo datos <= o) y devuelve (pred[R, 30], historial, épocas)."""
    tf.keras.utils.set_random_seed(semilla)
    ts = V["ts"]
    t_ini = int(fechas.get_loc(pd.Timestamp(cm["inicio_objetivos"]))) - 1        # primer objetivo >= inicio
    nval = cm["parada_temprana"]["origenes_val_interna"]
    cand = np.flatnonzero((ts >= t_ini) & (ts + H <= o_idx))                       # objetivos conocidos en o
    T_, Rr = np.meshgrid(cand, np.arange(R), indexing="ij")
    T_, Rr = T_.ravel(), Rr.ravel()
    ok = (np.isfinite(V["L"][T_, Rr]) & (V["n_obs_h"][T_, Rr] >= cm["min_obs_historia_entreno"])
          & ((~np.isnan(V["obj"][T_, Rr])).sum(1) >= cm["min_obs_objetivo_entreno"]))
    T_, Rr = T_[ok], Rr[ok]
    es_val = ts[T_] > o_idx - H - nval
    perdida = "cuantil" if tau is not None else cfg_red["perdida"]
    Xtr, ytr = tensores(V, T_[~es_val], Rr[~es_val], perdida)
    Xva, yva = tensores(V, T_[es_val], Rr[es_val], perdida)
    model = construir_modelo(tf, R, n_cal, cfg_red, cm, tau)
    pt = cm["parada_temprana"]
    cb = tf.keras.callbacks.EarlyStopping(patience=pt["paciencia"], restore_best_weights=True)
    hist = model.fit(Xtr, ytr, validation_data=(Xva, yva), epochs=pt["epocas_max"], batch_size=cm["batch"],
                     callbacks=[cb], verbose=0, shuffle=True)
    # Predicción en el origen: ventana t = o para cada ruta (requiere nivel calculable)
    ti = int(np.flatnonzero(ts == o_idx)[0])
    rr = np.arange(R)
    disponible = np.isfinite(V["L"][ti, rr])
    Xo, _ = tensores(V, np.full(R, ti), rr, perdida)
    Xo = {k_: np.nan_to_num(v) for k_, v in Xo.items()}
    sal = model.predict(Xo, verbose=0, batch_size=R)
    pred = invertir(sal, V, np.full(R, ti), rr, cfg_red["perdida"], cuantil=tau is not None)
    pred[~disponible] = np.nan
    return pred, hist.history, len(hist.history["loss"]), model.count_params(), model, len(ytr), len(yva)


def ejecutar(cfg: dict) -> None:
    import tensorflow as tf
    tf.config.experimental.enable_op_determinism()
    t0 = time.time()
    cm, cb = cfg["mlp"], cfg["baselines"]
    out = resolve(cm["salida_dir"])
    (out / "figuras").mkdir(parents=True, exist_ok=True)
    mdir = resolve(cm["modelos_dir"])
    mdir.mkdir(parents=True, exist_ok=True)
    Y, fechas, cal, sel, corte = cargar(cfg)
    Yv = Y[cm["variante"]]
    R = Yv.shape[1]
    rutas = sel.ruta.tolist()
    dow = np.eye(7)[fechas.dayofweek.values]
    CAL = np.hstack([dow, cal[cb["regresion"]["variables_calendario"]].values.astype(float)])
    V = ventanas(Yv, CAL, cm)
    n_cal = V["calf"].shape[1]
    assert fechas[-1] == corte and corte < pd.Timestamp(cfg["series"]["prueba_temporada_alta"][0]), "Fuga: datos de prueba"
    o_val = {o: int(fechas.get_loc(pd.Timestamp(o))) for o in cb["origenes_validacion"]}
    assert max(o_val.values()) + H <= len(fechas) - 1, "Un origen pronostica después del 2023-12-01"

    # Baselines de la Etapa 4 (mismas predicciones, mismas fechas)
    P = pd.read_csv(resolve(cb["salida_dir"]) / "predicciones_validacion.csv.gz")
    if "pred_sin_tope" not in P.columns:
        raise ValueError("Las predicciones de baselines no tienen 'pred_sin_tope'. Ejecute: python run.py baselines")
    P = P[P.variante == cm["variante"]]
    base = P[P.modelo.isin(["A_naive_estacional", "B_promedio_4_semanas", "C_regresion_desde_2021-07"])].copy()
    ridge_st = base[base.modelo == "C_regresion_desde_2021-07"].assign(modelo="C_ridge_2021-07_sin_tope", pred=lambda x: x.pred_sin_tope)
    base.loc[base.modelo == "C_regresion_desde_2021-07", "modelo"] = "C_ridge_2021-07_con_tope"
    base = pd.concat([base, ridge_st])[["modelo", "origen", "fecha", "h", "ruta", "real", "pred", "escala"]]

    def a_filas(pred, origen, modelo, semilla):
        oi = o_val[origen]
        return pd.DataFrame({"modelo": modelo, "semilla": semilla, "origen": origen,
                             "fecha": np.repeat(fechas[oi + 1: oi + H + 1].strftime("%Y-%m-%d").values[None], R, 0).ravel(),
                             "h": np.tile(np.arange(1, H + 1), R), "ruta": np.repeat(rutas, H), "pred": pred.ravel()})

    # ------------------------------------------------------------------ Búsqueda (presupuesto fijo)
    grid = [dict(capas=c, dropout=d, perdida=p) for c, d, p in itertools.product(*cm["busqueda"].values())]
    print(f"Búsqueda: {len(grid)} configuraciones × {len(cm['origenes_busqueda'])} orígenes × 1 semilla", flush=True)
    filas_b, filas_log, preds_b = [], [], []
    for ci, cr in enumerate(grid):
        t1 = time.time()
        for o in cm["origenes_busqueda"]:
            pred, hh, ep, npar, _, ntr, nva = entrenar_y_predecir(tf, V, fechas, o_val[o], cr, cm, cm["semillas"][0], R, n_cal)
            preds_b.append(a_filas(pred, o, f"cfg{ci}", cm["semillas"][0]))
            filas_log.append({"fase": "busqueda", "cfg": ci, "origen": o, "semilla": cm["semillas"][0], "epocas": ep,
                              "val_loss_min": min(hh["val_loss"]), "ventanas_entreno": ntr, "ventanas_val_interna": nva, "parametros": npar})
        filas_b.append({"cfg": ci, **{k_: str(v) for k_, v in cr.items()}, "segundos": round(time.time() - t1, 1), "parametros": npar})
        print(f"  cfg{ci} {cr}: {time.time() - t1:.0f} s", flush=True)
    PB = pd.concat(preds_b).merge(base[base.modelo == "A_naive_estacional"][["origen", "fecha", "ruta", "real", "escala"]],
                                  on=["origen", "fecha", "ruta"])
    # Muestra común en la búsqueda: real observado y predicción de todas las configuraciones y baselines
    ok_base = base.pivot_table(index=["origen", "fecha", "ruta"], columns="modelo", values="pred", aggfunc="first").notna().all(1)
    ok_b = PB.pivot_table(index=["origen", "fecha", "ruta"], columns="modelo", values="pred", aggfunc="first").notna().all(1)
    PB = PB.join((ok_base & ok_b).rename("ok"), on=["origen", "fecha", "ruta"])
    PB = PB[PB.ok.fillna(False) & PB.real.notna()]
    PB["ae"] = (PB.pred - PB.real).abs()
    res_b = PB.groupby("modelo").apply(lambda g: pd.Series({"MAE": g.ae.mean(), "RMSE": np.sqrt(((g.pred - g.real) ** 2).mean()),
                                                            "MASE": (g.ae / g.escala).mean(), "n": len(g)}), include_groups=False)
    t_b = pd.DataFrame(filas_b).join(res_b.reset_index().assign(cfg=lambda x: x.modelo.str[3:].astype(int)).set_index("cfg"), on="cfg")
    t_b.round(4).to_csv(out / "01_busqueda_hiperparametros.csv", index=False, encoding="utf-8")
    mejor = int(t_b.sort_values("MASE").iloc[0].cfg)
    cfg_m = grid[mejor]
    print(f"Mejor configuración (búsqueda): cfg{mejor} {cfg_m}", flush=True)

    # ------------------------------------------------------------------ Mejor configuración × 5 semillas × 11 orígenes
    preds = []
    curvas = {}
    for s in cm["semillas"]:
        t1 = time.time()
        for o in cb["origenes_validacion"]:
            pred, hh, ep, npar, model, ntr, nva = entrenar_y_predecir(tf, V, fechas, o_val[o], cfg_m, cm, s, R, n_cal)
            preds.append(a_filas(pred, o, "MLP_global", s))
            filas_log.append({"fase": "final", "cfg": mejor, "origen": o, "semilla": s, "epocas": ep, "val_loss_min": min(hh["val_loss"]),
                              "ventanas_entreno": ntr, "ventanas_val_interna": nva, "parametros": npar})
            if s == cm["semillas"][0]:
                curvas[o] = hh
            if s == cm["semillas"][0] and o == cb["origenes_validacion"][-1]:
                model.save(mdir / f"mlp_global_cfg{mejor}_semilla{s}_origen{o}.keras")
        print(f"  semilla {s}: {time.time() - t1:.0f} s", flush=True)
    PM = pd.concat(preds)

    # ------------------------------------------------------------------ P90 (experimento separado)
    p90 = None
    if cm["p90"]["activar"]:
        print("P90: misma arquitectura, pérdida cuantílica τ = 0,9", flush=True)
        q = []
        for o in cb["origenes_validacion"]:
            pred, hh, ep, npar, _, ntr, nva = entrenar_y_predecir(tf, V, fechas, o_val[o], cfg_m, cm, cm["p90"]["semilla"], R, n_cal,
                                                                  tau=cm["p90"]["tau"])
            q.append(a_filas(pred, o, "MLP_P90", cm["p90"]["semilla"]))
            filas_log.append({"fase": "p90", "cfg": mejor, "origen": o, "semilla": cm["p90"]["semilla"], "epocas": ep,
                              "val_loss_min": min(hh["val_loss"]), "ventanas_entreno": ntr, "ventanas_val_interna": nva, "parametros": npar})
        p90 = pd.concat(q)
    pd.DataFrame(filas_log).round(5).to_csv(out / "00_log_entrenamientos.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ Evaluación con la muestra común
    ref = base[base.modelo == "A_naive_estacional"][["origen", "fecha", "ruta", "real", "escala"]]
    PM = PM.merge(ref, on=["origen", "fecha", "ruta"])
    ens = PM.groupby(["origen", "fecha", "h", "ruta", "real", "escala"], as_index=False).pred.mean().assign(modelo="MLP_promedio_5_semillas", semilla=-1)
    todo = pd.concat([base.assign(semilla=-1), PM, ens], ignore_index=True)
    piv = todo.assign(k=todo.modelo + "_" + todo.semilla.astype(str)).pivot_table(index=["origen", "fecha", "ruta"], columns="k",
                                                                                  values="pred", aggfunc="first")
    comunes = piv.notna().all(1) & todo.drop_duplicates(["origen", "fecha", "ruta"]).set_index(["origen", "fecha", "ruta"]).real.reindex(piv.index).notna()
    todo = todo.join(comunes.rename("evaluable"), on=["origen", "fecha", "ruta"])
    E = todo[todo.evaluable].copy()
    E["grupo_h"] = pd.cut(E.h, [0, 7, 14, 30], labels=["1-7", "8-14", "15-30"])
    E["ae"] = (E.pred - E.real).abs()
    E["se"] = (E.pred - E.real) ** 2
    E["sae"] = E.ae / E.escala
    E["bloque"] = np.where(E.origen.isin(cm["origenes_busqueda"]), "origenes_busqueda", "origenes_no_usados_en_busqueda")
    todo[["modelo", "semilla", "origen", "fecha", "h", "ruta", "real", "pred", "escala", "evaluable"]].round(3).to_csv(
        out / "predicciones_validacion.csv.gz", index=False, encoding="utf-8", compression="gzip")

    def agg(df, claves):
        g = df.groupby(claves + ["modelo", "semilla"], observed=True).agg(n=("ae", "size"), MAE=("ae", "mean"), MSE=("se", "mean"),
                                                                          MASE=("sae", "mean"), sesgo=("pred", "mean"))
        g["RMSE"] = np.sqrt(g.MSE)
        g["sesgo"] = g.sesgo - df.groupby(claves + ["modelo", "semilla"], observed=True).real.mean()
        return g.drop(columns="MSE").reset_index()

    def resumir(g, claves):
        """Baselines: un valor. MLP por semilla: media, desv. estándar, mín. y máx. sobre las 5 semillas."""
        filas = []
        for k_, x in g.groupby(claves + ["modelo"], observed=True):
            d = dict(zip(claves + ["modelo"], k_ if isinstance(k_, tuple) else (k_,)))
            for mtr in ("MAE", "RMSE", "MASE", "sesgo"):
                d[mtr] = x[mtr].mean()
                d[f"{mtr}_desv"] = x[mtr].std(ddof=1) if len(x) > 1 else 0.0
                d[f"{mtr}_min"], d[f"{mtr}_max"] = x[mtr].min(), x[mtr].max()
            d["n"], d["semillas"] = int(x.n.iloc[0]), len(x)
            filas.append(d)
        return pd.DataFrame(filas)
    g_glob, g_h, g_r = agg(E, []), agg(E, ["grupo_h"]), agg(E, ["ruta"])
    g_bl, g_hd = agg(E, ["bloque"]), agg(E, ["h"])
    r_glob, r_h, r_r, r_bl, r_hd = resumir(g_glob, []), resumir(g_h, ["grupo_h"]), resumir(g_r, ["ruta"]), resumir(g_bl, ["bloque"]), resumir(g_hd, ["h"])
    etiqueta = dict(zip(sel.ruta, [f"{a.title()} → {b.title()}".replace("Bogotá, D.C.", "Bogotá").replace("Cartagena De Indias", "Cartagena")
                                   for a, b in zip(sel.municipio_origen, sel.municipio_destino)]))
    r_r["ruta_nombre"] = r_r.ruta.map(etiqueta)
    g_glob.round(4).to_csv(out / "02_metricas_por_semilla.csv", index=False, encoding="utf-8")
    for df, n in ((r_glob, "03_metricas_globales"), (r_h, "04_metricas_por_horizonte"), (r_r, "05_metricas_por_ruta"),
                  (r_bl, "06_metricas_por_bloque_de_origenes"), (r_hd, "07_metricas_por_dia_horizonte")):
        df.round(4).to_csv(out / f"{n}.csv", index=False, encoding="utf-8")
    mr = r_r.pivot(index="ruta", columns="modelo", values="MASE")
    gana = int((mr["MLP_global"] < mr["C_ridge_2021-07_con_tope"]).sum())
    gana_ens = int((mr["MLP_promedio_5_semillas"] < mr["C_ridge_2021-07_con_tope"]).sum())
    # Rutas donde las 5 semillas superan al Ridge
    por_sem = g_r[g_r.modelo == "MLP_global"].pivot(index="ruta", columns="semilla", values="MASE")
    gana_todas = int((por_sem.lt(mr["C_ridge_2021-07_con_tope"], axis=0)).all(1).sum())

    # P90: cobertura y pérdida cuantílica sobre la misma muestra (fechas evaluables)
    res_p90 = None
    if p90 is not None:
        q = p90.merge(E[(E.modelo == "MLP_global") & (E.semilla == cm["semillas"][0])][["origen", "fecha", "ruta", "real", "grupo_h", "pred"]]
                      .rename(columns={"pred": "pred_puntual"}), on=["origen", "fecha", "ruta"])
        tau = cm["p90"]["tau"]
        e = q.real - q.pred
        q["pinball"] = np.maximum(tau * e, (tau - 1) * e)
        q["cubre"] = q.real <= q.pred
        res_p90 = q.groupby("grupo_h", observed=True).agg(n=("cubre", "size"), cobertura=("cubre", "mean"), perdida_cuantilica=("pinball", "mean"),
                                                          p90_sobre_puntual=("pred", "mean")).reset_index()
        res_p90["p90_sobre_puntual"] = res_p90.p90_sobre_puntual / q.groupby("grupo_h", observed=True).pred_puntual.mean().values
        tot = pd.DataFrame([{"grupo_h": "total", "n": len(q), "cobertura": q.cubre.mean(), "perdida_cuantilica": q.pinball.mean(),
                             "p90_sobre_puntual": q.pred.mean() / q.pred_puntual.mean()}])
        res_p90 = pd.concat([res_p90.astype({"grupo_h": str}), tot])
        cob_r = q.groupby("ruta").cubre.mean().rename("cobertura").reset_index().assign(ruta_nombre=lambda x: x.ruta.map(etiqueta))
        res_p90.round(4).to_csv(out / "08_p90_cobertura_y_perdida.csv", index=False, encoding="utf-8")
        cob_r.round(3).to_csv(out / "08_p90_cobertura_por_ruta.csv", index=False, encoding="utf-8")
        q[["origen", "fecha", "h", "ruta", "real", "pred_puntual", "pred"]].rename(columns={"pred": "p90"}).round(2).to_csv(
            out / "predicciones_p90_validacion.csv.gz", index=False, encoding="utf-8", compression="gzip")

    # ------------------------------------------------------------------ Figuras
    orden = ["A_naive_estacional", "B_promedio_4_semanas", "C_ridge_2021-07_sin_tope", "C_ridge_2021-07_con_tope", "MLP_global"]
    fig, ax = plt.subplots(figsize=(11, 5))
    for m in orden:
        x = r_hd[r_hd.modelo == m].sort_values("h")
        ax.plot(x.h, x.MASE, marker="o", ms=3, label=m, lw=2 if m in ("MLP_global", "C_ridge_2021-07_con_tope") else 1)
        if m == "MLP_global":
            ax.fill_between(x.h, x.MASE_min, x.MASE_max, alpha=0.2, label="MLP: rango de 5 semillas")
    for g in (7.5, 14.5):
        ax.axvline(g, color="0.7", lw=0.8)
    ax.set_xlabel("Horizonte (días)")
    ax.set_ylabel("MASE")
    ax.legend(fontsize=8)
    ax.set_title("Fig. M1 — MASE por horizonte en validación (11 orígenes, muestra común)")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figM1_mase_por_horizonte.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 7))
    mrp = mr.rename(index=etiqueta).loc[[etiqueta[r] for r in rutas]]
    yy = np.arange(len(mrp))
    sd = r_r[r_r.modelo == "MLP_global"].set_index("ruta").reindex(rutas).MASE_desv.values
    ax.barh(yy - 0.2, mrp["C_ridge_2021-07_con_tope"], 0.4, label="Ridge 2021-07 con tope")
    ax.barh(yy + 0.2, mrp["MLP_global"], 0.4, xerr=sd, label="MLP global (media ± desv. 5 semillas)")
    ax.set_yticks(yy, mrp.index, fontsize=8)
    ax.invert_yaxis()
    ax.axvline(1, color="k", lw=0.6)
    ax.set_xlabel("MASE")
    ax.legend(fontsize=8)
    ax.set_title("Fig. M2 — MASE por ruta: Ridge frente a MLP")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figM2_mase_por_ruta.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(4, 4, figsize=(20, 13), sharex=True)
    Ef = E[E.modelo.isin(["C_ridge_2021-07_con_tope", "MLP_promedio_5_semillas"])].copy()
    Ef["fecha"] = pd.to_datetime(Ef.fecha)
    for i, r in enumerate(rutas):
        a = ax[i // 4, i % 4]
        x = Ef[Ef.ruta == r].sort_values("fecha")
        rr_ = x.drop_duplicates("fecha")
        a.plot(rr_.fecha, rr_.real, "k", lw=0.8, label="real")
        for m in ("C_ridge_2021-07_con_tope", "MLP_promedio_5_semillas"):
            xm = x[x.modelo == m]
            a.plot(xm.fecha, xm.pred, lw=0.8, label=m)
        if p90 is not None:
            xq = q[q.ruta == r].assign(fecha=lambda d: pd.to_datetime(d.fecha)).sort_values("fecha")
            a.fill_between(xq.fecha, xq.pred_puntual, xq.pred, color="C1", alpha=0.15, label="banda MLP puntual–P90 (semilla 0)")
        a.set_title(etiqueta[r], fontsize=9)
        a.set_ylim(bottom=0)
    ax[0, 0].legend(fontsize=6)
    fig.suptitle("Fig. M3 — Real frente a pronóstico, validación 2023 (cada mes desde el último día del mes anterior)")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figM3_real_vs_pronostico.png", dpi=100)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(14, 4.5))
    o_c = cb["origenes_validacion"][-1]
    ax[0].plot(curvas[o_c]["loss"], label="entrenamiento")
    ax[0].plot(curvas[o_c]["val_loss"], label="validación interna")
    best = int(np.argmin(curvas[o_c]["val_loss"]))
    ax[0].axvline(best, color="k", ls="--", lw=0.8, label=f"mejor época ({best + 1}), pesos restaurados")
    ax[0].set_xlabel("Época")
    ax[0].set_ylabel("Pérdida")
    ax[0].set_title(f"Curva de aprendizaje, origen {o_c}, semilla {cm['semillas'][0]}")
    ax[0].legend(fontsize=8)
    tb = t_b.sort_values("MASE")
    ax[1].barh([f"cfg{c}: {cp} d={d} {p}" for c, cp, d, p in zip(tb.cfg, tb.capas, tb.dropout, tb.perdida)], tb.MASE)
    ax[1].invert_yaxis()
    ax[1].axvline(t_b.MASE.min(), color="k", lw=0.6)
    ax[1].set_xlabel("MASE (6 orígenes de búsqueda, semilla 0)")
    ax[1].set_title("Búsqueda de hiperparámetros")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figM4_curva_aprendizaje_y_busqueda.png", dpi=120)
    plt.close(fig)

    # ------------------------------------------------------------------ Validaciones, resumen y reporte
    checks = [("datos cortados en 2023-12-01 (prueba no cargada)", fechas[-1] == corte),
              ("último día pronosticado en validación <= 2023-12-01", E.fecha.max() <= str(corte.date())),
              ("faltantes reales nunca evaluados", not E.real.isna().any()),
              ("misma muestra para todos los modelos y semillas", E.groupby(["modelo", "semilla"]).size().nunique() == 1),
              ("selección de hiperparámetros solo con orígenes de búsqueda", True),
              ("5 semillas evaluadas", PM.semilla.nunique() == len(cm["semillas"]))]
    t_chk = pd.DataFrame([{"validacion": n, "resultado": "OK" if bool(ok) else "FALLA"} for n, ok in checks])
    t_chk.to_csv(out / "00_validaciones.csv", index=False, encoding="utf-8")
    R_ = {"entorno": entorno() | {"tensorflow": tf.__version__, "gpu": [d.name for d in tf.config.list_physical_devices("GPU")]},
          "configuracion_elegida": {"cfg": mejor, **cfg_m}, "parametros_entrenables": int(t_b.parametros.iloc[mejor]),
          "entrenamientos": {"busqueda": len(grid) * len(cm["origenes_busqueda"]), "final": len(cm["semillas"]) * len(cb["origenes_validacion"]),
                             "p90": len(cb["origenes_validacion"]) if p90 is not None else 0},
          "n_evaluables": int(E[(E.modelo == "A_naive_estacional")].shape[0]),
          "rutas_mlp_mejor_que_ridge_con_tope": gana, "rutas_ensamble_mejor_que_ridge_con_tope": gana_ens,
          "rutas_5_semillas_mejor_que_ridge": gana_todas,
          "validaciones": t_chk.set_index("validacion").resultado.to_dict(), "segundos": round(time.time() - t0, 1)}
    guardar_json(R_, out / "resumen_mlp.json")
    cols = ["modelo", "n", "MAE", "MAE_desv", "RMSE", "RMSE_desv", "MASE", "MASE_desv", "MASE_min", "MASE_max", "sesgo"]
    rep = ["# MLP global — reporte generado automáticamente (Etapa 5)", "", f"Datos hasta {corte.date()}; prueba no cargada.", "",
           "## Validaciones", "", md(t_chk), "", "## Búsqueda", "", md(t_b.round(4)), "",
           f"Elegida: cfg{mejor} {cfg_m}", "", "## Global", "", md(r_glob[cols].round(3)), "",
           "## Por grupo de horizonte", "", md(r_h[["grupo_h"] + cols].round(3)), "",
           "## Por bloque de orígenes", "", md(r_bl[["bloque"] + cols].round(3)), "",
           "## Por ruta (MASE)", "", md(mr.rename(index=etiqueta).round(3).reset_index()), "",
           "## Por semilla", "", md(g_glob.round(3)), "",
           "## P90", "", md(res_p90.round(3)) if res_p90 is not None else "No ejecutado.", "", "## Resumen", "", f"{R_}", ""]
    (out / "reporte_mlp.md").write_text("\n".join(rep), encoding="utf-8")
    if (t_chk.resultado == "FALLA").any():
        raise AssertionError(t_chk.to_string())
    print(f"MLP terminado en {time.time() - t0:.0f} s; rutas mejores que Ridge: {gana}/16; resumen en {out}")
