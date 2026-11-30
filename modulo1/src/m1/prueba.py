"""Etapa 7 — Evaluación ÚNICA del periodo de prueba reservado (origen 2023-12-01, días 2023-12-02..2023-12-31).

Modelos congelados en validación (no se cambia ningún hiperparámetro aquí):
  A naive estacional y B promedio de 4 semanas (baselines.json);
  C Ridge directo desde 2021-07 con tope (baselines.json) y su versión sin tope (solo como referencia);
  MLP global cfg5 (128-64, dropout 0,1, Poisson), ensamble de las semillas 0..4 (mlp.json);
  GRU global con la configuración elegida en resultados/gru/resumen_gru.json, ensamble de semillas 0..4;
  P90: MLP con pérdida pinball τ = 0,9, semilla 0 (mlp.json).
Aislamiento: la serie completa se carga hasta 2023-12-31, pero se ENMASCARA (NaN) después del origen antes de
construir cualquier entrada o de entrenar; los valores reales de diciembre solo se usan para calcular métricas.
Cada red se reentrena con datos hasta el origen (mismo protocolo que en cada origen de validación).
"""
from __future__ import annotations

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
from .baselines import desplazar, pronosticar  # noqa: E402
from .gru import calendario_historia, entrenar_y_predecir_gru  # noqa: E402
from .mlp import H, entrenar_y_predecir, ventanas  # noqa: E402
from .utils import entorno, guardar_json, resolve  # noqa: E402

NOMBRES = {"A_naive_estacional": "Naive estacional", "B_promedio_4_semanas": "Promedio 4 semanas",
           "C_ridge_2021-07_con_tope": "Ridge con tope", "C_ridge_2021-07_sin_tope": "Ridge sin tope",
           "MLP_ensamble_5": "MLP (ensamble 5 semillas)", "GRU_ensamble_5": "GRU (ensamble 5 semillas)"}


def cargar_completo(cfg):
    """Series hasta 2023-12-31 (completo) y copia enmascarada después del origen (la que ven los modelos)."""
    cb, cs, cp = cfg["baselines"], cfg["series"], cfg["prueba"]
    origen = pd.Timestamp(cp["origen"])
    fin = pd.Timestamp(cs["prueba_temporada_alta"][1])
    sel = pd.read_csv(resolve(cb["rutas"]), dtype={"origen": str, "destino": str})
    sel["ruta"] = sel.origen + "-" + sel.destino
    pan = pd.read_csv(resolve(cs["processed_dir"]) / "series_origen_panel_cobertura.csv.gz",
                      dtype={"origen": str, "destino": str}, parse_dates=["fecha"])
    pan["ruta"] = pan.origen + "-" + pan.destino
    pan = pan[pan.ruta.isin(sel.ruta) & (pan.fecha >= cb["inicio_datos"]) & (pan.fecha <= fin)]
    fechas = pd.date_range(cb["inicio_datos"], fin, freq="D")
    piv = lambda col: pan.pivot(index="fecha", columns="ruta", values=col).reindex(index=fechas, columns=sel.ruta).astype(float).values
    Y = piv(cb["variantes"][cfg["mlp"]["variante"]])
    D = piv("despachos")
    o = int(fechas.get_loc(origen))
    Yin = Y.copy()
    Yin[o + 1:] = np.nan                                           # nada posterior al origen entra a los modelos
    cal = pd.read_csv(resolve(cfg["calendario"]["archivo"]), parse_dates=["fecha"]).set_index("fecha").reindex(fechas)
    assert not cal.festivo.isna().any(), "El calendario no cubre la prueba"
    assert o + H == len(fechas) - 1, "El horizonte de prueba debe terminar el 2023-12-31"
    return Y, Yin, D, fechas, cal, sel, o


def ejecutar(cfg: dict) -> None:
    import tensorflow as tf
    tf.config.experimental.enable_op_determinism()
    t0 = time.time()
    cm, cb, cg, cp = cfg["mlp"], cfg["baselines"], cfg["gru"], cfg["prueba"]
    out = resolve(cp["salida_dir"])
    (out / "figuras").mkdir(parents=True, exist_ok=True)
    marca = out / "PRUEBA_EJECUTADA.json"
    if marca.exists() and not cp.get("permitir_reejecucion", False):
        raise RuntimeError(f"La prueba ya se evaluó ({marca}). Reejecutar solo reproduce los mismos números; "
                           "use --set prueba.permitir_reejecucion=true conscientemente.")
    Y, Yin, D, fechas, cal, sel, o = cargar_completo(cfg)
    R = Y.shape[1]
    rutas = sel.ruta.tolist()
    etiqueta = dict(zip(sel.ruta, [f"{a.title()} → {b.title()}".replace("Bogotá, D.C.", "Bogotá").replace("Cartagena De Indias", "Cartagena")
                                   for a, b in zip(sel.municipio_origen, sel.municipio_destino)]))
    f_obj = fechas[o + 1: o + H + 1]
    real = Y[o + 1: o + H + 1]                                     # (30, R)
    esc = np.nanmean(np.abs(Yin - desplazar(Yin, 7))[:o + 1], axis=0)   # escala MASE conocida en el origen

    def tabla(pred_hr, modelo, semilla=-1):                         # pred (H, R) -> filas
        return pd.DataFrame({"modelo": modelo, "semilla": semilla, "fecha": np.repeat(f_obj.strftime("%Y-%m-%d").values, R),
                             "h": np.repeat(np.arange(1, H + 1), R), "ruta": np.tile(rutas, H), "pred": pred_hr.ravel(),
                             "real": real.ravel(), "escala": np.tile(esc, H)})

    # ------------------------------------------------------------------ Baselines (congelados)
    print("Baselines y Ridge con datos hasta el origen", flush=True)
    P = pd.DataFrame(pronosticar(Yin, fechas, cal, cb, [o]))
    filas = []
    for m_src, m_dst, col in (("A_naive_estacional", "A_naive_estacional", "pred"), ("B_promedio_4_semanas", "B_promedio_4_semanas", "pred"),
                              ("C_regresion_desde_2021-07", "C_ridge_2021-07_con_tope", "pred"),
                              ("C_regresion_desde_2021-07", "C_ridge_2021-07_sin_tope", "pred_sin_tope")):
        x = P[P.modelo == m_src]
        M = np.full((H, R), np.nan)
        M[x.h.values - 1, x.r.values] = x[col].values
        filas.append(tabla(M, m_dst))

    # ------------------------------------------------------------------ Redes (reentrenadas en el origen, config congelada)
    dow = np.eye(7)[fechas.dayofweek.values]
    CAL = np.hstack([dow, cal[cb["regresion"]["variables_calendario"]].values.astype(float)])
    V = ventanas(Yin, CAL, cm)
    n_cal = V["calf"].shape[1]
    CALH = calendario_historia(CAL, V["ts"], cm["ventana_dias"])
    cfg_mlp = cp["mlp_config_congelada"]
    if cp.get("gru_config_congelada"):                     # fijada al terminar la búsqueda GRU (log de resultados/gru)
        rg = cp["gru_config_congelada"]
    else:
        rg = json.loads((resolve(cg["salida_dir"]) / "resumen_gru.json").read_text(encoding="utf-8"))["configuracion_elegida"]
    cfg_gru = {"unidades": int(rg["unidades"]), "dropout": float(rg["dropout"])}
    log, curvas = [], {}
    mdir = resolve(cp.get("modelos_dir", "models/prueba"))
    mdir.mkdir(parents=True, exist_ok=True)

    def correr(tipo, s, tau=None):
        t1 = time.time()
        if tipo == "MLP":
            pred, hh, ep, npar, model, ntr, nva = entrenar_y_predecir(tf, V, fechas, o, cfg_mlp, cm, s, R, n_cal, tau=tau)
        else:
            pred, hh, ep, npar, model, ntr, nva = entrenar_y_predecir_gru(tf, V, CALH, fechas, o, cfg_gru, cg, cm, s, R, n_cal)
        log.append({"modelo": tipo + ("_P90" if tau else ""), "semilla": s, "epocas": ep, "parametros": npar, "ventanas_entreno": ntr,
                    "ventanas_val_interna": nva, "segundos": round(time.time() - t1, 1)})
        print(f"  {tipo}{'_P90' if tau else ''} semilla {s}: {ep} épocas, {time.time() - t1:.0f} s", flush=True)
        if s == 0:
            curvas[tipo + ("_P90" if tau else "")] = hh
            model.save(mdir / f"{tipo.lower()}{'_p90' if tau else ''}_semilla0_origen{cp['origen']}.keras")
        return pred.T                                              # (H, R)

    preds = {"MLP": [], "GRU": []}
    for tipo, sem in (("MLP", cp["mlp_semillas_ensamble"]), ("GRU", cp["gru_semillas_ensamble"])):
        for s in sem:
            preds[tipo].append(correr(tipo, s))
            filas.append(tabla(preds[tipo][-1], f"{tipo}_semilla", s))
        filas.append(tabla(np.mean(preds[tipo], 0), f"{tipo}_ensamble_5"))
    p90 = correr("MLP", cp["p90_semilla"], tau=cp["tau"])
    T = pd.concat(filas, ignore_index=True)

    # ------------------------------------------------------------------ Muestra común y métricas
    piv = T.assign(k=T.modelo + T.semilla.astype(str)).pivot_table(index=["fecha", "ruta"], columns="k", values="pred", aggfunc="first")
    comunes = piv.notna().all(1).rename("evaluable")
    T = T.join(comunes, on=["fecha", "ruta"])
    T["evaluable"] = T.evaluable.fillna(False) & T.real.notna()
    E = T[T.evaluable].copy()
    E["grupo_h"] = pd.cut(E.h, [0, 7, 14, 30], labels=["1-7", "8-14", "15-30"])
    E["ae"] = (E.pred - E.real).abs()
    E["se"] = (E.pred - E.real) ** 2
    E["sae"] = E.ae / E.escala
    calp = cal.loc[f_obj].rename_axis("fecha").reset_index()
    calp["fecha"] = calp.fecha.dt.strftime("%Y-%m-%d")
    calp["tipo_dia"] = np.select([calp.navidad.astype(bool) | calp.anio_nuevo.astype(bool), calp.en_puente.astype(bool) | calp.festivo.astype(bool),
                                  calp.temporada_fin_anio.astype(bool)],
                                 ["navidad_y_31dic", "festivo_o_puente", "temporada_fin_anio_otros"], "diciembre_normal")
    E = E.merge(calp[["fecha", "tipo_dia"]], on="fecha")

    def met(df, claves):
        g = df.groupby(claves + ["modelo"], observed=True).agg(n=("ae", "size"), MAE=("ae", "mean"), MSE=("se", "mean"), MASE=("sae", "mean"),
                                                               pm=("pred", "mean"), rm=("real", "mean"))
        g["RMSE"] = np.sqrt(g.MSE)
        g["sesgo"] = g.pm - g.rm
        g["sesgo_pct"] = 100 * g.sesgo / g.rm
        return g.drop(columns=["MSE", "pm", "rm"]).reset_index()
    principales = list(NOMBRES)
    Ep = E[E.modelo.isin(principales)]
    m_glob, m_h, m_r = met(Ep, []), met(Ep, ["grupo_h"]), met(Ep, ["ruta"])
    m_hd, m_tipo = met(Ep, ["h"]), met(Ep, ["tipo_dia"])
    m_r["ruta_nombre"] = m_r.ruta.map(etiqueta)
    sem = met(E[E.modelo.str.endswith("_semilla")], ["semilla"])

    # P90 sobre la misma muestra
    Q = tabla(p90, "MLP_P90").merge(E[E.modelo == "MLP_ensamble_5"][["fecha", "ruta", "pred", "grupo_h", "tipo_dia"]]
                                    .rename(columns={"pred": "pred_puntual"}), on=["fecha", "ruta"])
    tau = cp["tau"]
    e = Q.real - Q.pred
    Q["pinball"] = np.maximum(tau * e, (tau - 1) * e)
    Q["cubre"] = Q.real <= Q.pred

    def res_q(df, clave):
        g = df.groupby(clave, observed=True) if clave else [("total", df)]
        return pd.DataFrame([{"grupo": k, "n": len(x), "cobertura": x.cubre.mean(), "perdida_cuantilica": x.pinball.mean(),
                              "p90_sobre_puntual": x.pred.mean() / x.pred_puntual.mean()} for k, x in g])
    q_tot = pd.concat([res_q(Q, "grupo_h"), res_q(Q, None)])
    q_r = res_q(Q, "ruta").assign(ruta_nombre=lambda x: x.grupo.map(etiqueta))
    q_tipo = res_q(Q, "tipo_dia")

    # Validación frente a prueba (global)
    vm = pd.read_csv(resolve(cm["salida_dir"]) / "03_metricas_globales.csv").set_index("modelo")
    fg = resolve(cg["salida_dir"]) / "03_metricas_globales.csv"
    vg = (pd.read_csv(fg).set_index("modelo") if fg.exists() else
          pd.DataFrame({"MAE": [np.nan], "RMSE": [np.nan], "MASE": [np.nan]}, index=["GRU_promedio_semillas"]))
    val = {"A_naive_estacional": vm.loc["A_naive_estacional"], "B_promedio_4_semanas": vm.loc["B_promedio_4_semanas"],
           "C_ridge_2021-07_con_tope": vm.loc["C_ridge_2021-07_con_tope"], "C_ridge_2021-07_sin_tope": vm.loc["C_ridge_2021-07_sin_tope"],
           "MLP_ensamble_5": vm.loc["MLP_promedio_5_semillas"], "GRU_ensamble_5": vg.loc["GRU_promedio_semillas"]}
    comp = pd.DataFrame([{"modelo": m, "MAE_val": v.MAE, "RMSE_val": v.RMSE, "MASE_val": v.MASE,
                          **m_glob.set_index("modelo").loc[m, ["MAE", "RMSE", "MASE", "sesgo_pct"]].rename(lambda c: c + "_prueba").to_dict()}
                         for m, v in val.items()])
    vp = pd.read_csv(resolve(cm["salida_dir"]) / "08_p90_cobertura_y_perdida.csv").set_index("grupo_h").loc["total"]

    # ------------------------------------------------------------------ Guardado
    T.round(3).to_csv(out / "predicciones_prueba.csv.gz", index=False, encoding="utf-8", compression="gzip")
    Q.round(3).to_csv(out / "predicciones_p90_prueba.csv.gz", index=False, encoding="utf-8", compression="gzip")
    for df, n in ((m_glob, "01_metricas_globales"), (m_h, "02_metricas_por_horizonte"), (m_r, "03_metricas_por_ruta"),
                  (m_hd, "04_metricas_por_dia_horizonte"), (m_tipo, "05_metricas_por_tipo_de_dia"), (sem, "06_metricas_por_semilla"),
                  (q_tot, "07_p90_cobertura_y_perdida"), (q_r, "08_p90_por_ruta"), (q_tipo, "09_p90_por_tipo_de_dia"),
                  (comp, "10_validacion_vs_prueba"), (pd.DataFrame(log), "00_log_entrenamientos"),
                  (calp, "11_calendario_prueba")):
        df.round(4).to_csv(out / f"{n}.csv", index=False, encoding="utf-8")
    # Despachos observados (solo hasta el origen) para la etapa operativa: pasajeros por despacho en los 56 días previos
    ini = o - 55
    ppd = pd.DataFrame({"ruta": rutas, "ruta_nombre": [etiqueta[r] for r in rutas],
                        "pasajeros_56d": np.nansum(Yin[ini:o + 1], 0), "despachos_56d": np.nansum(D[ini:o + 1], 0)})
    ppd["pasajeros_por_despacho"] = ppd.pasajeros_56d / ppd.despachos_56d
    ppd.round(3).to_csv(out / "12_pasajeros_por_despacho_previo_origen.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ Figuras
    fig, ax = plt.subplots(4, 4, figsize=(20, 13), sharex=True)
    fd = pd.to_datetime(f_obj)
    for i, r in enumerate(rutas):
        a = ax[i // 4, i % 4]
        x = T[(T.ruta == r)]
        a.plot(fd, real[:, i], "k", lw=1.2, label="real")
        for m, c in (("C_ridge_2021-07_con_tope", "C2"), ("MLP_ensamble_5", "C0"), ("GRU_ensamble_5", "C4")):
            a.plot(fd, x[x.modelo == m].sort_values("h").pred.values, color=c, lw=0.9, label=NOMBRES[m])
        mp = x[x.modelo == "MLP_ensamble_5"].sort_values("h").pred.values
        a.fill_between(fd, np.minimum(mp, p90[:, i]), p90[:, i], color="C0", alpha=0.15, label="banda MLP puntual–P90")
        for d in calp[calp.tipo_dia.isin(["festivo_o_puente", "navidad_y_31dic"])].fecha:
            a.axvspan(pd.Timestamp(d) - pd.Timedelta(hours=12), pd.Timestamp(d) + pd.Timedelta(hours=12), color="0.9", zorder=0)
        a.set_title(etiqueta[r], fontsize=9)
        a.set_ylim(bottom=0)
        a.tick_params(axis="x", labelsize=7, rotation=45)
    ax[0, 0].legend(fontsize=6)
    fig.suptitle("Fig. T1 — Prueba: real frente a pronóstico, 2023-12-02 a 2023-12-31 (origen 2023-12-01). Gris: festivos, puentes, 24-25 y 31 dic")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figT1_real_vs_pronostico_prueba.png", dpi=100)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(15, 5))
    for m in principales:
        x = m_hd[m_hd.modelo == m].sort_values("h")
        ax[0].plot(x.h, x.MAE, marker="o", ms=3, label=NOMBRES[m])
        ax[1].plot(x.h, x.MASE, marker="o", ms=3, label=NOMBRES[m])
    for a, t in zip(ax, ("MAE (pasajeros)", "MASE")):
        for gg in (7.5, 14.5):
            a.axvline(gg, color="0.7", lw=0.8)
        a.set_xlabel("Horizonte (días); día h = 2023-12-(1+h)")
        a.set_ylabel(t)
    ax[0].legend(fontsize=8)
    fig.suptitle("Fig. T2 — Error según el horizonte en la prueba (16 rutas por día)")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figT2_error_por_horizonte_prueba.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(15, 5))
    xx = np.arange(len(comp))
    ax[0].bar(xx - 0.2, comp.MASE_val, 0.4, label="validación (11 orígenes)")
    ax[0].bar(xx + 0.2, comp.MASE_prueba, 0.4, label="prueba (dic. 2023)")
    ax[0].set_xticks(xx, [NOMBRES[m] for m in comp.modelo], rotation=25, ha="right", fontsize=8)
    ax[0].set_ylabel("MASE")
    ax[0].axhline(1, color="k", lw=0.6)
    ax[0].legend(fontsize=8)
    ax[0].set_title("Validación frente a prueba")
    datos = [sem[sem.modelo == "MLP_semilla"].MASE, sem[sem.modelo == "GRU_semilla"].MASE]
    ax[1].boxplot(datos, tick_labels=[f"MLP (n={len(datos[0])})", f"GRU (n={len(datos[1])})"])
    for m, c in (("C_ridge_2021-07_con_tope", "C2"), ("MLP_ensamble_5", "C0"), ("GRU_ensamble_5", "C4")):
        ax[1].axhline(m_glob.set_index("modelo").MASE[m], color=c, ls="--", lw=1, label=NOMBRES[m])
    ax[1].set_ylabel("MASE en la prueba")
    ax[1].legend(fontsize=8)
    ax[1].set_title("Variabilidad entre semillas en la prueba (semillas 0–4)")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figT3_comparacion_modelos.png", dpi=120)
    plt.close(fig)

    # ------------------------------------------------------------------ Marca, resumen y reporte (antes de las semillas extra)
    checks = [("modelos sin datos posteriores al origen", bool(np.isnan(Yin[o + 1:]).all())),
              ("horizonte 2023-12-02..2023-12-31", f_obj[0] == pd.Timestamp("2023-12-02") and f_obj[-1] == pd.Timestamp("2023-12-31")),
              ("misma muestra para todos los modelos", Ep.groupby("modelo").size().nunique() == 1),
              ("faltantes reales no evaluados", not E.real.isna().any())]
    t_chk = pd.DataFrame([{"validacion": n, "resultado": "OK" if ok else "FALLA"} for n, ok in checks])
    t_chk.to_csv(out / "00_validaciones.csv", index=False, encoding="utf-8")
    R_ = {"entorno": entorno() | {"tensorflow": tf.__version__}, "origen": cp["origen"], "n_evaluables": int(len(Ep) / Ep.modelo.nunique()),
          "mlp_config": cfg_mlp, "gru_config": cfg_gru, "p90_total": q_tot.iloc[-1].to_dict(), "p90_validacion": vp.to_dict(),
          "metricas_globales": m_glob.set_index("modelo")[["MAE", "RMSE", "MASE", "sesgo_pct"]].round(4).to_dict("index"),
          "validaciones": t_chk.set_index("validacion").resultado.to_dict(), "segundos_principal": round(time.time() - t0, 1)}
    guardar_json(R_, out / "resumen_prueba.json")
    guardar_json({"fecha_ejecucion": pd.Timestamp.now().isoformat(), "nota": "Evaluación única del test con modelos congelados."}, marca)
    rep = ["# Prueba final — reporte generado automáticamente (Etapa 7)", "", f"Origen {cp['origen']}; días 2023-12-02 a 2023-12-31.", "",
           "## Validaciones", "", md(t_chk), "", "## Global", "", md(m_glob.round(3)), "", "## Validación frente a prueba", "", md(comp.round(3)), "",
           "## Por grupo de horizonte", "", md(m_h.round(3)), "", "## Por tipo de día", "", md(m_tipo.round(3)), "",
           "## Por ruta", "", md(m_r.round(3)), "", "## P90", "", md(q_tot.round(3)), "", md(q_tipo.round(3)), "", md(q_r.round(3)), "",
           "## Semillas", "", md(sem.round(3)), ""]
    (out / "reporte_prueba.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"Prueba principal terminada en {time.time() - t0:.0f} s\n{m_glob.round(3).to_string()}\n{q_tot.round(3).to_string()}", flush=True)

    # ------------------------------------------------------------------ Semillas extra (solo dispersión, 30 en total)
    extra = int(cp.get("semillas_extra_dispersion", 0)) if cp.get("semillas_extra_en_principal", False) else 0
    if extra:
        print(f"Semillas extra para dispersión: {extra} por red", flush=True)
        filas_x = []
        for tipo, sem0 in (("MLP", cp["mlp_semillas_ensamble"]), ("GRU", cp["gru_semillas_ensamble"])):
            for s in range(max(sem0) + 1, max(sem0) + 1 + extra):
                filas_x.append(tabla(correr(tipo, s), f"{tipo}_semilla", s))
            pd.DataFrame(log).to_csv(out / "00_log_entrenamientos.csv", index=False, encoding="utf-8")
        X = pd.concat([T[T.modelo.str.endswith("_semilla")]] + filas_x, ignore_index=True).drop(columns="evaluable").merge(
            comunes.reset_index(), on=["fecha", "ruta"])
        X = X[X.evaluable & X.real.notna()].copy()
        X["ae"] = (X.pred - X.real).abs()
        X["se"] = (X.pred - X.real) ** 2
        X["sae"] = X.ae / X.escala
        g = X.groupby(["modelo", "semilla"]).agg(MAE=("ae", "mean"), RMSE=("se", lambda v: np.sqrt(v.mean())), MASE=("sae", "mean")).reset_index()
        g.round(4).to_csv(out / "13_metricas_30_semillas.csv", index=False, encoding="utf-8")
        resumen = g.groupby("modelo")[["MAE", "RMSE", "MASE"]].agg(["count", "mean", "std", "min", "max"])
        resumen.columns = ["_".join(c) for c in resumen.columns]
        resumen.round(4).reset_index().to_csv(out / "14_resumen_30_semillas.csv", index=False, encoding="utf-8")
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.boxplot([g[g.modelo == "MLP_semilla"].MASE, g[g.modelo == "GRU_semilla"].MASE],
                   tick_labels=[f"MLP (n={int((g.modelo == 'MLP_semilla').sum())})", f"GRU (n={int((g.modelo == 'GRU_semilla').sum())})"])
        for m, c in (("A_naive_estacional", "C3"), ("C_ridge_2021-07_con_tope", "C2"), ("MLP_ensamble_5", "C0"), ("GRU_ensamble_5", "C4")):
            ax.axhline(m_glob.set_index("modelo").MASE[m], color=c, ls="--", lw=1, label=NOMBRES[m])
        ax.set_ylabel("MASE en la prueba")
        ax.legend(fontsize=8)
        ax.set_title("Fig. T4 — MASE de cada semilla en la prueba (30 semillas por red)")
        fig.tight_layout()
        fig.savefig(out / "figuras" / "figT4_30_semillas_prueba.png", dpi=120)
        plt.close(fig)
        print(resumen.round(3).to_string(), flush=True)
    print(f"Prueba terminada en {time.time() - t0:.0f} s")


def ejecutar_semillas(cfg: dict) -> None:
    """Semillas 5..29 de MLP y GRU en el origen de prueba, SOLO para reportar dispersión (30 semillas por red).

    No modifica el modelo congelado (ensamble 0..4) ni ninguna decisión. Reanudable: cada semilla se guarda en
    resultados/prueba/13_metricas_30_semillas.csv al terminar; las ya guardadas se omiten.
    """
    import tensorflow as tf
    tf.config.experimental.enable_op_determinism()
    cm, cb, cg, cp = cfg["mlp"], cfg["baselines"], cfg["gru"], cfg["prueba"]
    out = resolve(cp["salida_dir"])
    assert (out / "PRUEBA_EJECUTADA.json").exists(), "Primero: python run.py prueba"
    Y, Yin, D, fechas, cal, sel, o = cargar_completo(cfg)
    R = Y.shape[1]
    real = Y[o + 1: o + H + 1]
    esc = np.nanmean(np.abs(Yin - desplazar(Yin, 7))[:o + 1], axis=0)
    T = pd.read_csv(out / "predicciones_prueba.csv.gz")
    rutas = sel.ruta.tolist()

    def matriz(df, col):                                     # (H, R) en el MISMO orden de rutas que `real` y `esc`
        return df.pivot_table(index="h", columns="ruta", values=col, aggfunc="first").reindex(columns=rutas).values
    ev = matriz(T[T.modelo == "C_ridge_2021-07_con_tope"], "evaluable").astype(bool)
    dow = np.eye(7)[fechas.dayofweek.values]
    CAL = np.hstack([dow, cal[cb["regresion"]["variables_calendario"]].values.astype(float)])
    V = ventanas(Yin, CAL, cm)
    n_cal = V["calf"].shape[1]
    CALH = calendario_historia(CAL, V["ts"], cm["ventana_dias"])
    cfg_gru = cp["gru_config_congelada"]
    f13 = out / "13_metricas_30_semillas.csv"

    def met(pred, modelo, s):
        p, r_ = pred[ev], real[ev]
        return {"modelo": modelo, "semilla": s, "MAE": np.abs(p - r_).mean(), "RMSE": np.sqrt(((p - r_) ** 2).mean()),
                "MASE": (np.abs(p - r_) / np.broadcast_to(esc, pred.shape)[ev]).mean()}
    # Semillas 0..4: siempre se recalculan desde las predicciones guardadas (mismo orden de rutas)
    filas = [met(matriz(T[(T.modelo == f"{tipo}_semilla") & (T.semilla == s)], "pred"), f"{tipo}_semilla", s)
             for tipo in ("MLP", "GRU") for s in range(5)]
    hechas = pd.DataFrame(filas)
    if f13.exists():
        previas = pd.read_csv(f13)
        hechas = pd.concat([hechas, previas[previas.semilla >= 5]], ignore_index=True)
    hechas.round(4).to_csv(f13, index=False, encoding="utf-8")
    n_total = 5 + int(cp["semillas_extra_dispersion"])
    for tipo in ("MLP", "GRU"):
        for s in range(5, n_total):
            if ((hechas.modelo == f"{tipo}_semilla") & (hechas.semilla == s)).any():
                continue
            t1 = time.time()
            if tipo == "MLP":
                pred = entrenar_y_predecir(tf, V, fechas, o, cp["mlp_config_congelada"], cm, s, R, n_cal)[0]
            else:
                pred = entrenar_y_predecir_gru(tf, V, CALH, fechas, o, cfg_gru, cg, cm, s, R, n_cal)[0]
            hechas = pd.concat([hechas, pd.DataFrame([met(pred.T, f"{tipo}_semilla", s)])], ignore_index=True)
            hechas.round(4).to_csv(f13, index=False, encoding="utf-8")
            print(f"  {tipo} semilla {s}: {time.time() - t1:.0f} s", flush=True)
    resumen = hechas.groupby("modelo")[["MAE", "RMSE", "MASE"]].agg(["count", "mean", "std", "min", "max"])
    resumen.columns = ["_".join(c) for c in resumen.columns]
    resumen.round(4).reset_index().to_csv(out / "14_resumen_30_semillas.csv", index=False, encoding="utf-8")
    mg = pd.read_csv(out / "01_metricas_globales.csv").set_index("modelo").MASE
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.boxplot([hechas[hechas.modelo == "MLP_semilla"].MASE, hechas[hechas.modelo == "GRU_semilla"].MASE],
               tick_labels=[f"MLP (n={int((hechas.modelo == 'MLP_semilla').sum())})", f"GRU (n={int((hechas.modelo == 'GRU_semilla').sum())})"])
    for m, c in (("A_naive_estacional", "C3"), ("C_ridge_2021-07_con_tope", "C2"), ("MLP_ensamble_5", "C0"), ("GRU_ensamble_5", "C4")):
        ax.axhline(mg[m], color=c, ls="--", lw=1, label=NOMBRES[m])
    ax.set_ylabel("MASE en la prueba")
    ax.legend(fontsize=8)
    ax.set_title("Fig. T4 — MASE de cada semilla en la prueba")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figT4_30_semillas_prueba.png", dpi=120)
    plt.close(fig)
    print(resumen.round(3).to_string())
