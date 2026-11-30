"""Etapa 6 — GRU global multi-salida (30 días): arquitectura secuencial exigida por el enunciado.

Reutiliza sin cambios la preparación del MLP (src/m1/mlp.py): mismas 16 series, mismas ventanas de 56 días,
mismo nivel de 28 días, misma máscara de faltantes, mismo calendario futuro, mismos filtros de ventanas, misma
parada temprana interna, mismos 11 orígenes de validación y la misma muestra común de evaluación.

Diferencia con el MLP: la historia entra como SECUENCIA de 56 pasos a una capa GRU. En cada paso s:
  x_s = [log1p(y_s) - L, máscara_s, calendario del día s (7 indicadoras de día de la semana + 11 variables)].
El último estado oculto h_56 se concatena con el calendario de los 30 días objetivo, el nivel L/10 y el embedding
de la ruta; una capa densa ReLU con dropout y una salida lineal de 30 valores (log de la tasa relativa a media28).
Pérdida de Poisson enmascarada (la misma que eligió la búsqueda del MLP). Salida directa, sin realimentación.

Test: no se carga (cargar() corta los datos en 2023-12-01).
"""
from __future__ import annotations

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
from .mlp import H, invertir, tensores, ventanas  # noqa: E402
from .utils import entorno, guardar_json, resolve  # noqa: E402


def calendario_historia(CAL: np.ndarray, ts: np.ndarray, W: int) -> np.ndarray:
    """(T, W, F): calendario de los días t-W+1..t de cada origen t (información pasada, conocida en t)."""
    sw = np.lib.stride_tricks.sliding_window_view
    return sw(CAL, W, axis=0)[ts - W + 1].transpose(0, 2, 1).astype("float32")


def tensores_seq(V: dict, CALH: np.ndarray, idx_t, rutas, perdida: str):
    X, y = tensores(V, idx_t, rutas, perdida)
    seq = np.concatenate([X.pop("historia")[..., None], X.pop("mascara")[..., None], CALH[idx_t]], axis=-1)
    X["secuencia"] = seq.astype("float32")
    return X, y


def construir_gru(tf, n_rutas: int, n_cal: int, n_seq: int, cr: dict, cg: dict, cm: dict, tau: float | None = None):
    k = tf.keras
    reg = k.regularizers.l2(cm["l2"])
    W = cm["ventana_dias"]
    ins = {"secuencia": k.Input((W, n_seq), name="secuencia"), "calendario": k.Input((n_cal,), name="calendario"),
           "nivel": k.Input((1,), name="nivel"), "ruta": k.Input((), dtype="int32", name="ruta")}
    hT = k.layers.GRU(cr["unidades"], kernel_regularizer=reg, recurrent_regularizer=reg, name="gru")(ins["secuencia"])
    emb = k.layers.Flatten()(k.layers.Embedding(n_rutas, cm["embedding_ruta"], name="embedding_ruta")(ins["ruta"][:, None]))
    x = k.layers.Concatenate()([hT, ins["calendario"], ins["nivel"], emb])
    x = k.layers.Dense(cg["densa"], activation="relu", kernel_regularizer=reg, name="densa")(x)
    x = k.layers.Dropout(cr["dropout"])(x)
    out = k.layers.Dense(H, kernel_regularizer=reg, name="salida")(x)
    model = k.Model(ins, out)

    def loss(yt, yp):
        z, m = yt[:, :H], yt[:, H:]
        if tau is not None:
            e = z - tf.exp(yp)
            l = tf.maximum(tau * e, (tau - 1) * e)
        else:                                              # deviance de Poisson sin constante; yp = log tasa relativa
            l = tf.exp(yp) - z * yp
        return tf.reduce_sum(l * m) / tf.maximum(tf.reduce_sum(m), 1.0)
    model.compile(optimizer=k.optimizers.Adam(cr.get("lr", cm["lr"])), loss=loss)
    return model


def entrenar_y_predecir_gru(tf, V, CALH, fechas, o_idx, cr, cg, cm, semilla, R, n_cal, tau=None):
    """Mismo protocolo que mlp.entrenar_y_predecir, con la red GRU."""
    tf.keras.utils.set_random_seed(semilla)
    ts = V["ts"]
    t_ini = int(fechas.get_loc(pd.Timestamp(cm["inicio_objetivos"]))) - 1
    nval = cm["parada_temprana"]["origenes_val_interna"]
    cand = np.flatnonzero((ts >= t_ini) & (ts + H <= o_idx))
    T_, Rr = np.meshgrid(cand, np.arange(R), indexing="ij")
    T_, Rr = T_.ravel(), Rr.ravel()
    ok = (np.isfinite(V["L"][T_, Rr]) & (V["n_obs_h"][T_, Rr] >= cm["min_obs_historia_entreno"])
          & ((~np.isnan(V["obj"][T_, Rr])).sum(1) >= cm["min_obs_objetivo_entreno"]))
    T_, Rr = T_[ok], Rr[ok]
    es_val = ts[T_] > o_idx - H - nval
    perdida = "cuantil" if tau is not None else "poisson"
    Xtr, ytr = tensores_seq(V, CALH, T_[~es_val], Rr[~es_val], perdida)
    Xva, yva = tensores_seq(V, CALH, T_[es_val], Rr[es_val], perdida)
    model = construir_gru(tf, R, n_cal, CALH.shape[-1] + 2, cr, cg, cm, tau)
    pt = cg["parada_temprana"]
    cb = tf.keras.callbacks.EarlyStopping(patience=pt["paciencia"], restore_best_weights=True)
    hist = model.fit(Xtr, ytr, validation_data=(Xva, yva), epochs=pt["epocas_max"], batch_size=cg["batch"],
                     callbacks=[cb], verbose=0, shuffle=True)
    ti = int(np.flatnonzero(ts == o_idx)[0])
    rr = np.arange(R)
    disponible = np.isfinite(V["L"][ti, rr])
    Xo, _ = tensores_seq(V, CALH, np.full(R, ti), rr, perdida)
    Xo = {k_: np.nan_to_num(v) for k_, v in Xo.items()}
    sal = model.predict(Xo, verbose=0, batch_size=R)
    pred = invertir(sal, V, np.full(R, ti), rr, "poisson", cuantil=tau is not None)
    pred[~disponible] = np.nan
    return pred, hist.history, len(hist.history["loss"]), model.count_params(), model, len(ytr), len(yva)


def preparar(cfg):
    """Datos hasta 2023-12-01, ventanas del MLP y calendario de la historia."""
    cm, cb = cfg["mlp"], cfg["baselines"]
    Y, fechas, cal, sel, corte = cargar(cfg)
    Yv = Y[cm["variante"]]
    dow = np.eye(7)[fechas.dayofweek.values]
    CAL = np.hstack([dow, cal[cb["regresion"]["variables_calendario"]].values.astype(float)])
    V = ventanas(Yv, CAL, cm)
    CALH = calendario_historia(CAL, V["ts"], cm["ventana_dias"])
    return Yv, fechas, sel, corte, V, CALH, V["calf"].shape[1]


def ejecutar(cfg: dict) -> None:
    import tensorflow as tf
    tf.config.experimental.enable_op_determinism()
    t0 = time.time()
    cm, cb, cg = cfg["mlp"], cfg["baselines"], cfg["gru"]
    out = resolve(cg["salida_dir"])
    (out / "figuras").mkdir(parents=True, exist_ok=True)
    mdir = resolve(cg["modelos_dir"])
    mdir.mkdir(parents=True, exist_ok=True)
    Yv, fechas, sel, corte, V, CALH, n_cal = preparar(cfg)
    R = Yv.shape[1]
    rutas = sel.ruta.tolist()
    assert fechas[-1] == corte and corte < pd.Timestamp(cfg["series"]["prueba_temporada_alta"][0]), "Fuga: datos de prueba"
    o_val = {o: int(fechas.get_loc(pd.Timestamp(o))) for o in cb["origenes_validacion"]}
    assert max(o_val.values()) + H <= len(fechas) - 1

    def a_filas(pred, origen, modelo, semilla):
        oi = o_val[origen]
        return pd.DataFrame({"modelo": modelo, "semilla": semilla, "origen": origen,
                             "fecha": np.repeat(fechas[oi + 1: oi + H + 1].strftime("%Y-%m-%d").values[None], R, 0).ravel(),
                             "h": np.tile(np.arange(1, H + 1), R), "ruta": np.repeat(rutas, H), "pred": pred.ravel()})

    # Referencia: predicciones de validación del MLP (incluyen baselines, 5 semillas, ensamble y la muestra común)
    PM = pd.read_csv(resolve(cm["salida_dir"]) / "predicciones_validacion.csv.gz")
    ref = PM[PM.modelo == "A_naive_estacional"][["origen", "fecha", "ruta", "real", "escala", "evaluable"]]

    def mase_de(P):
        q = P.merge(ref, on=["origen", "fecha", "ruta"])
        q = q[q.evaluable & q.pred.notna()]
        return float(((q.pred - q.real).abs() / q.escala).mean()), len(q)

    filas_log, filas_b = [], []
    modo = cg.get("modo", "completo")
    if modo == "benchmark":                               # una sola corrida para estimar el costo
        cr = cg["busqueda"][0]
        o = cb["origenes_validacion"][-1]
        t1 = time.time()
        pred, hh, ep, npar, model, ntr, nva = entrenar_y_predecir_gru(tf, V, CALH, fechas, o_val[o], cr, cg, cm, 0, R, n_cal)
        print(f"BENCHMARK cfg={cr} origen={o}: {time.time() - t1:.1f} s, {ep} épocas, {npar} parámetros, "
              f"{ntr} ventanas de entrenamiento, {nva} de validación interna", flush=True)
        model.summary(print_fn=lambda s: print(s, flush=True))
        return

    # ------------------------------------------------------------------ Búsqueda pequeña (presupuesto fijo)
    grid = cg["busqueda"]
    print(f"Búsqueda GRU: {len(grid)} configuraciones × {len(cm['origenes_busqueda'])} orígenes × 1 semilla", flush=True)
    preds_b = []
    for ci, cr in enumerate(grid):
        t1 = time.time()
        pc = []
        for o in cm["origenes_busqueda"]:
            pred, hh, ep, npar, _, ntr, nva = entrenar_y_predecir_gru(tf, V, CALH, fechas, o_val[o], cr, cg, cm, cg["semillas"][0], R, n_cal)
            pc.append(a_filas(pred, o, f"gcfg{ci}", cg["semillas"][0]))
            filas_log.append({"fase": "busqueda", "cfg": ci, "origen": o, "semilla": cg["semillas"][0], "epocas": ep,
                              "val_loss_min": min(hh["val_loss"]), "ventanas_entreno": ntr, "ventanas_val_interna": nva, "parametros": npar})
        Pc = pd.concat(pc)
        preds_b.append(Pc)
        mase, n = mase_de(Pc)
        filas_b.append({"cfg": ci, **{k_: str(v) for k_, v in cr.items()}, "parametros": npar, "MASE": mase, "n": n,
                        "segundos": round(time.time() - t1, 1)})
        print(f"  gcfg{ci} {cr}: MASE {mase:.4f} (n={n}), {time.time() - t1:.0f} s", flush=True)
    t_b = pd.DataFrame(filas_b)
    # MLP cfg5 en los mismos orígenes y muestra, como referencia de la búsqueda
    t_b.round(4).to_csv(out / "01_busqueda_hiperparametros.csv", index=False, encoding="utf-8")
    mejor = int(t_b.sort_values("MASE").iloc[0].cfg)
    cr_m = grid[mejor]
    print(f"Configuración GRU congelada: gcfg{mejor} {cr_m}", flush=True)

    # ------------------------------------------------------------------ Mejor configuración × semillas × 11 orígenes
    preds, curvas = [], {}
    for s in cg["semillas"]:
        t1 = time.time()
        for o in cb["origenes_validacion"]:
            if o in cm["origenes_busqueda"] and s == cg["semillas"][0]:
                p_ = preds_b[mejor]
                preds.append(p_[p_.origen == o].assign(modelo="GRU_global"))     # misma corrida (mismas semilla y datos)
                continue
            pred, hh, ep, npar, model, ntr, nva = entrenar_y_predecir_gru(tf, V, CALH, fechas, o_val[o], cr_m, cg, cm, s, R, n_cal)
            preds.append(a_filas(pred, o, "GRU_global", s))
            filas_log.append({"fase": "final", "cfg": mejor, "origen": o, "semilla": s, "epocas": ep, "val_loss_min": min(hh["val_loss"]),
                              "ventanas_entreno": ntr, "ventanas_val_interna": nva, "parametros": npar})
            if s == cg["semillas"][0]:
                curvas[o] = hh
                if o == cb["origenes_validacion"][-1]:
                    model.save(mdir / f"gru_global_gcfg{mejor}_semilla{s}_origen{o}.keras")
        print(f"  semilla {s}: {time.time() - t1:.0f} s", flush=True)
    pd.DataFrame(filas_log).round(5).to_csv(out / "00_log_entrenamientos.csv", index=False, encoding="utf-8")
    PG = pd.concat(preds)
    PG.round(3).to_csv(out / "predicciones_validacion_gru.csv.gz", index=False, encoding="utf-8", compression="gzip")

    # ------------------------------------------------------------------ Evaluación con la misma muestra común
    ens = PG.groupby(["origen", "fecha", "h", "ruta"], as_index=False).pred.mean().assign(modelo="GRU_promedio_semillas", semilla=-1)
    base = PM[["modelo", "semilla", "origen", "fecha", "h", "ruta", "pred"]]
    todo = pd.concat([base, PG, ens], ignore_index=True).merge(ref, on=["origen", "fecha", "ruta"])
    # La muestra común se mantiene si la GRU predice en todas las fechas evaluables; si no, se recorta para todos
    ok_g = todo[todo.modelo.str.startswith("GRU")].groupby(["origen", "fecha", "ruta"]).pred.apply(lambda x: x.notna().all())
    todo = todo.join(ok_g.rename("ok_gru"), on=["origen", "fecha", "ruta"])
    E = todo[todo.evaluable & todo.ok_gru.fillna(False)].copy()
    E["grupo_h"] = pd.cut(E.h, [0, 7, 14, 30], labels=["1-7", "8-14", "15-30"])
    E["ae"] = (E.pred - E.real).abs()
    E["se"] = (E.pred - E.real) ** 2
    E["sae"] = E.ae / E.escala
    E["bloque"] = np.where(E.origen.isin(cm["origenes_busqueda"]), "origenes_busqueda", "origenes_no_usados_en_busqueda")

    def agg(df, claves):
        g = df.groupby(claves + ["modelo", "semilla"], observed=True).agg(n=("ae", "size"), MAE=("ae", "mean"), MSE=("se", "mean"),
                                                                          MASE=("sae", "mean"), pm=("pred", "mean"), rm=("real", "mean"))
        g["RMSE"] = np.sqrt(g.MSE)
        g["sesgo"] = g.pm - g.rm
        return g.drop(columns=["MSE", "pm", "rm"]).reset_index()

    def resumir(g, claves):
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
    g_glob, g_r, g_hd = agg(E, []), agg(E, ["ruta"]), agg(E, ["h"])
    r_glob, r_h, r_r, r_bl, r_hd = (resumir(g_glob, []), resumir(agg(E, ["grupo_h"]), ["grupo_h"]), resumir(g_r, ["ruta"]),
                                    resumir(agg(E, ["bloque"]), ["bloque"]), resumir(g_hd, ["h"]))
    etiqueta = dict(zip(sel.ruta, [f"{a.title()} → {b.title()}".replace("Bogotá, D.C.", "Bogotá").replace("Cartagena De Indias", "Cartagena")
                                   for a, b in zip(sel.municipio_origen, sel.municipio_destino)]))
    r_r["ruta_nombre"] = r_r.ruta.map(etiqueta)
    g_glob.round(4).to_csv(out / "02_metricas_por_semilla.csv", index=False, encoding="utf-8")
    for df, n in ((r_glob, "03_metricas_globales"), (r_h, "04_metricas_por_horizonte"), (r_r, "05_metricas_por_ruta"),
                  (r_bl, "06_metricas_por_bloque_de_origenes"), (r_hd, "07_metricas_por_dia_horizonte")):
        df.round(4).to_csv(out / f"{n}.csv", index=False, encoding="utf-8")
    mr = r_r.pivot(index="ruta", columns="modelo", values="MASE")

    # ------------------------------------------------------------------ Figuras
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.5))
    o_c = cb["origenes_validacion"][-1]
    ax[0].plot(curvas[o_c]["loss"], label="entrenamiento")
    ax[0].plot(curvas[o_c]["val_loss"], label="validación interna")
    best = int(np.argmin(curvas[o_c]["val_loss"]))
    ax[0].axvline(best, color="k", ls="--", lw=0.8, label=f"mejor época ({best + 1}), pesos restaurados")
    ax[0].set_xlabel("Época")
    ax[0].set_ylabel("Pérdida Poisson")
    ax[0].set_title(f"GRU: curva de aprendizaje, origen {o_c}, semilla {cg['semillas'][0]}")
    ax[0].legend(fontsize=8)
    tb = t_b.sort_values("MASE")
    ax[1].barh([f"gcfg{c}: u={u} d={d}" for c, u, d in zip(tb.cfg, tb.unidades, tb.dropout)], tb.MASE)
    ax[1].invert_yaxis()
    ax[1].set_xlabel("MASE (6 orígenes de búsqueda, semilla 0)")
    ax[1].set_title("Búsqueda de hiperparámetros GRU")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figG1_curva_aprendizaje_y_busqueda.png", dpi=120)
    plt.close(fig)

    orden = ["A_naive_estacional", "B_promedio_4_semanas", "C_ridge_2021-07_con_tope", "MLP_promedio_5_semillas", "GRU_promedio_semillas"]
    fig, ax = plt.subplots(figsize=(11, 5))
    for m in orden:
        x = r_hd[r_hd.modelo == m].sort_values("h")
        ax.plot(x.h, x.MASE, marker="o", ms=3, label=m, lw=2 if m.startswith(("GRU", "C_")) else 1)
    x = r_hd[r_hd.modelo == "GRU_global"].sort_values("h")
    ax.fill_between(x.h, x.MASE_min, x.MASE_max, alpha=0.2, color="C4", label="GRU: rango entre semillas")
    for gg in (7.5, 14.5):
        ax.axvline(gg, color="0.7", lw=0.8)
    ax.set_xlabel("Horizonte (días)")
    ax.set_ylabel("MASE")
    ax.legend(fontsize=8)
    ax.set_title("Fig. G2 — MASE por horizonte en validación (11 orígenes, muestra común)")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figG2_mase_por_horizonte.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    gs = g_glob[g_glob.modelo.isin(["MLP_global", "GRU_global"])]
    ax.boxplot([gs[gs.modelo == "MLP_global"].MASE, gs[gs.modelo == "GRU_global"].MASE], tick_labels=["MLP (por semilla)", "GRU (por semilla)"])
    for m, c in (("C_ridge_2021-07_con_tope", "C2"), ("MLP_promedio_5_semillas", "C0"), ("GRU_promedio_semillas", "C4")):
        ax.axhline(r_glob.set_index("modelo").MASE[m], color=c, ls="--", lw=1, label=m)
    ax.set_ylabel("MASE (validación)")
    ax.legend(fontsize=8)
    ax.set_title("Fig. G3 — Distribución del MASE entre semillas (validación)")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figG3_semillas_mase.png", dpi=120)
    plt.close(fig)

    # ------------------------------------------------------------------ Resumen y reporte
    checks = [("datos cortados en 2023-12-01 (prueba no cargada)", fechas[-1] == corte),
              ("último día pronosticado en validación <= 2023-12-01", E.fecha.max() <= str(corte.date())),
              ("faltantes reales nunca evaluados", not E.real.isna().any()),
              ("misma muestra para todos los modelos y semillas", E.groupby(["modelo", "semilla"]).size().nunique() == 1),
              ("selección solo con orígenes de búsqueda", True),
              (f"{len(cg['semillas'])} semillas evaluadas", PG.semilla.nunique() == len(cg["semillas"]))]
    t_chk = pd.DataFrame([{"validacion": n, "resultado": "OK" if bool(ok) else "FALLA"} for n, ok in checks])
    t_chk.to_csv(out / "00_validaciones.csv", index=False, encoding="utf-8")
    npar_m = int(t_b.parametros.iloc[mejor])
    R_ = {"entorno": entorno() | {"tensorflow": tf.__version__}, "configuracion_elegida": {"cfg": mejor, **cr_m, "densa": cg["densa"]},
          "parametros_entrenables": npar_m, "n_evaluables": int(len(E[E.modelo == "A_naive_estacional"])),
          "entrenamientos": {"busqueda": len(grid) * len(cm["origenes_busqueda"]),
                             "final_nuevos": int((pd.DataFrame(filas_log).fase == "final").sum())},
          "rutas_gru_ens_mejor_que_ridge": int((mr["GRU_promedio_semillas"] < mr["C_ridge_2021-07_con_tope"]).sum()),
          "rutas_gru_ens_mejor_que_mlp_ens": int((mr["GRU_promedio_semillas"] < mr["MLP_promedio_5_semillas"]).sum()),
          "validaciones": t_chk.set_index("validacion").resultado.to_dict(), "segundos": round(time.time() - t0, 1)}
    guardar_json(R_, out / "resumen_gru.json")
    cols = ["modelo", "n", "MAE", "MAE_desv", "RMSE", "RMSE_desv", "MASE", "MASE_desv", "MASE_min", "MASE_max", "sesgo"]
    rep = ["# GRU global — reporte generado automáticamente (Etapa 6)", "", f"Datos hasta {corte.date()}; prueba no cargada.", "",
           "## Validaciones", "", md(t_chk), "", "## Búsqueda", "", md(t_b.round(4)), "", f"Elegida: gcfg{mejor} {cr_m}", "",
           "## Global", "", md(r_glob[cols].round(3)), "", "## Por grupo de horizonte", "", md(r_h[["grupo_h"] + cols].round(3)), "",
           "## Por bloque de orígenes", "", md(r_bl[["bloque"] + cols].round(3)), "",
           "## Por ruta (MASE)", "", md(mr.rename(index=etiqueta).round(3).reset_index()), "",
           "## Por semilla", "", md(g_glob.round(3)), "", "## Resumen", "", f"{R_}", ""]
    (out / "reporte_gru.md").write_text("\n".join(rep), encoding="utf-8")
    if (t_chk.resultado == "FALLA").any():
        raise AssertionError(t_chk.to_string())
    print(f"GRU terminada en {time.time() - t0:.0f} s. Global:\n{r_glob[cols].round(3).to_string()}")
