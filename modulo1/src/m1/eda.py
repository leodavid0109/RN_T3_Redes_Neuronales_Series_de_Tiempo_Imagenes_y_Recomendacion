"""Etapa 3 — Análisis descriptivo (EDA) de las 16 series seleccionadas.

Regla anti-fuga (D7): todos los análisis de DEMANDA (pasajeros, despachos) usan solo días anteriores al inicio
del periodo de prueba (2023-12-02). Los datos se recortan al cargarlos y el script lo verifica con un assert.
No se imputa nada: los días faltantes quedan como huecos en gráficas y estadísticas.

Entradas: data/processed/series_origen_panel_cobertura.csv.gz, data/processed/series_origen_registros.csv.gz,
data/processed/rutas_seleccionadas_propuesta.csv. Salidas: resultados/eda/ (tablas) y resultados/eda/figuras/.
"""
from __future__ import annotations

import time

import matplotlib

matplotlib.use("Agg")                      # sin ventana: solo archivos
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .auditoria import md  # noqa: E402
from .utils import entorno, guardar_json, resolve  # noqa: E402

DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def corto(nombre: str) -> str:
    return {"BOGOTÁ, D.C.": "Bogotá", "CARTAGENA DE INDIAS": "Cartagena"}.get(nombre, nombre.title())


def ejecutar(cfg: dict) -> None:
    t0 = time.time()
    ce, cs = cfg["eda"], cfg["series"]
    out = resolve(ce["salida_dir"])
    fig_dir = out / "figuras"
    fig_dir.mkdir(parents=True, exist_ok=True)
    corte = pd.Timestamp(cs["prueba_temporada_alta"][0])          # primer día de prueba (excluido)
    R = {"entorno": entorno() | {"matplotlib": matplotlib.__version__}, "ultimo_dia_usado": str((corte - pd.Timedelta(days=1)).date())}

    def guardar(df, nombre):
        df.to_csv(out / nombre, index=False, encoding="utf-8")

    def figura(fig, nombre):
        fig.savefig(fig_dir / nombre, dpi=120, bbox_inches="tight")
        plt.close(fig)

    # ------------------------------------------------------------------ Carga (recortada antes del test)
    print("Carga de las 16 series (sin el periodo de prueba)", flush=True)
    sel = pd.read_csv(resolve(ce["rutas"]), dtype={"origen": str, "destino": str})
    sel["etiqueta"] = [f"{corto(a)} → {corto(b)}" for a, b in zip(sel.municipio_origen, sel.municipio_destino)]
    claves = set(zip(sel.origen, sel.destino))
    pan = pd.read_csv(resolve(cs["processed_dir"]) / "series_origen_panel_cobertura.csv.gz", dtype={"origen": str, "destino": str},
                      parse_dates=["fecha"])
    pan = pan[[k in claves for k in zip(pan.origen, pan.destino)]]
    n_test = int((pan.fecha >= corte).sum())
    pan = pan[pan.fecha < corte].copy()
    reg = pd.read_csv(resolve(cs["processed_dir"]) / "series_origen_registros.csv.gz", dtype={"origen": str, "destino": str},
                      parse_dates=["fecha"])
    reg = reg[reg.fecha < corte]
    assert pan.fecha.max() < corte and reg.fecha.max() < corte, "Fuga: hay días del periodo de prueba"
    if len({(o, d) for o, d in zip(pan.origen, pan.destino)}) != len(sel):
        raise ValueError("No todas las rutas seleccionadas están en el panel de cobertura")
    pan = pan.merge(sel[["origen", "destino", "par", "etiqueta"]], on=["origen", "destino"])
    pan["pas_por_desp"] = pan.pasajeros / pan.despachos
    R["filas_panel_usadas"] = len(pan)
    R["filas_panel_excluidas_periodo_prueba"] = n_test
    orden = sel.etiqueta.tolist()                                 # orden: par 1 ida, par 1 vuelta, ...

    # Series anchas (fecha × ruta); NaN = faltante
    W = pan.pivot(index="fecha", columns="etiqueta", values="pasajeros")[orden].astype(float)
    Wu = pan.pivot(index="fecha", columns="etiqueta", values="pasajeros_sin_dup")[orden].astype(float)
    Wd = pan.pivot(index="fecha", columns="etiqueta", values="despachos")[orden].astype(float)

    # ------------------------------------------------------------------ 1. Estadísticas por ruta
    print("1. Estadísticas descriptivas", flush=True)
    est = []
    for e in orden:
        s, d = W[e].dropna(), Wd[e].dropna()
        g = pan[pan.etiqueta == e]
        est.append({"ruta": e, "dias_observados": len(s), "dias_faltantes": int(W[e].isna().sum()), "dias_cero": int((s == 0).sum()),
                    "media": s.mean(), "desv": s.std(), "cv": s.std() / s.mean(), "min": s.min(), "p05": s.quantile(.05),
                    "mediana": s.median(), "p95": s.quantile(.95), "max": s.max(),
                    "despachos_dia_media": d.mean(), "pas_por_desp_mediana": g.pas_por_desp.median(),
                    "varianza_sobre_media": s.var() / s.mean()})
    t_est = pd.DataFrame(est)
    guardar(t_est.round(3), "01_estadisticas_por_ruta.csv")

    # ------------------------------------------------------------------ 2. Tendencia
    print("2. Tendencia", flush=True)
    anio = W.groupby(W.index.year).mean().T
    m_ene_nov = W.index.month <= 11                              # comparación con meses equivalentes
    ene_nov = W[m_ene_nov].groupby(W.index[m_ene_nov].year).mean().T
    t_tend = pd.DataFrame({"ruta": orden, "media_2021": anio[2021].values, "media_2022": anio[2022].values,
                           "media_2023_ene_nov": ene_nov[2023].values,
                           "crec_2022_vs_2021_pct": (anio[2022] / anio[2021] - 1).values * 100,
                           "crec_2023_vs_2022_ene_nov_pct": (ene_nov[2023] / ene_nov[2022] - 1).values * 100})
    guardar(t_tend.round(2), "02_tendencia_anual.csv")
    mens = W.resample("MS").mean()
    mens = mens[mens.index < pd.Timestamp("2023-12-01")]          # diciembre de 2023 solo tiene el día 1: se omite
    idx_mens = mens / mens.loc["2022"].mean() * 100

    # ------------------------------------------------------------------ 3. Patrones semanal y anual
    print("3. Patrones semanal y anual", flush=True)
    # Índice = media del grupo / media global de la ruta (1,00 = promedio). Mayo de 2021 se excluye del índice
    # mensual por ser una anomalía no estacional (paro); se reporta aparte.
    sem = W.groupby(W.index.dayofweek).mean() / W.mean()
    sem.index = DIAS
    sin_may21 = W[~((W.index.year == 2021) & (W.index.month == 5))]
    mes_idx = sin_may21.groupby(sin_may21.index.month).mean() / sin_may21.mean()
    mes_idx.index = MESES
    guardar(sem.T.round(3).reset_index(names="ruta"), "03_indice_dia_semana.csv")
    guardar(mes_idx.T.round(3).reset_index(names="ruta"), "03_indice_mes.csv")
    # Estabilidad del patrón semanal entre años (correlación del perfil de cada año con el global)
    estab = {e: float(np.mean([np.corrcoef(W[e][W.index.year == y].groupby(W.index[W.index.year == y].dayofweek).mean(), sem[e])[0, 1]
                               for y in (2021, 2022, 2023)])) for e in orden}
    # Autocorrelación (pares de días ambos observados)
    acf = pd.DataFrame({e: [W[e].autocorr(l) for l in ce["lags_acf"]] for e in orden}, index=ce["lags_acf"]).T
    acf.columns = [f"acf_{l}" for l in ce["lags_acf"]]
    acf.insert(0, "ruta", orden)
    acf["estabilidad_perfil_semanal"] = [estab[e] for e in orden]
    guardar(acf.round(3), "04_autocorrelacion.csv")
    # Días atípicos de calendario (Etapa 1) y días de fin de año
    rm = W.rolling(ce["media_movil_dias"], center=True, min_periods=14).median()
    ratio = W / rm
    atip = pan[pan.dia_atipico_calendario].fecha.drop_duplicates().sort_values()
    t_atip = ratio.loc[ratio.index.isin(atip)].round(2)
    t_atip.insert(0, "fecha", t_atip.index.date)
    guardar(t_atip, "05_ratio_dias_atipicos_calendario.csv")
    # Anomalías simples (solo revisión): demanda < 0,4 o > 2 veces la mediana móvil de 28 días
    an = []
    for e in orden:
        r = ratio[e]
        for f, v in r[(r < ce["anomalia_bajo"]) | (r > ce["anomalia_alto"])].items():
            an.append({"ruta": e, "fecha": f.date(), "dia": DIAS[f.dayofweek], "pasajeros": W.at[f, e], "mediana_movil": rm.at[f, e], "ratio": v})
    t_an = pd.DataFrame(an)
    guardar(t_an.round(2), "06_dias_anomalos_revision.csv")

    # ------------------------------------------------------------------ 4. Faltantes y ceros
    t_falt = pan[pan.estado_dia != "demanda_observada"].groupby(["etiqueta", "estado_dia"]).size().unstack(fill_value=0)
    t_falt = t_falt.reindex(orden, fill_value=0).reset_index(names="ruta")
    guardar(t_falt, "07_faltantes_y_ceros.csv")

    # ------------------------------------------------------------------ 5. Revisiones específicas
    print("5. Revisiones específicas", flush=True)
    rv = ce["revision_villavicencio"]
    gv = reg[(reg.origen == rv["origen"]) & (reg.destino == rv["destino"]) & (reg.fecha >= rv["desde"]) & (reg.fecha <= rv["hasta"])].set_index("fecha")
    term = reg[(reg.origen == rv["origen"]) & (reg.fecha >= "2023-01-01")]
    term_m = term.groupby(term.fecha.dt.to_period("M")).agg(filas=("filas", "sum"), pasajeros=("pasajeros", "sum"), dias=("fecha", "nunique"))
    vil_m = gv.groupby(gv.index.to_period("M")).agg(filas_dia=("filas", "mean"), despachos_dia=("despachos", "mean"),
                                                    pasajeros_dia=("pasajeros", "mean"))
    vil_m["pas_por_desp"] = vil_m.pasajeros_dia / vil_m.despachos_dia
    otras = reg[(reg.origen == rv["origen"]) & (reg.destino != rv["destino"]) & (reg.fecha >= rv["desde"]) & (reg.fecha <= rv["hasta"])]
    otras_m = otras.groupby(otras.fecha.dt.to_period("M")).agg(filas_dia_otras_rutas=("filas", lambda x: x.sum()),
                                                               pasajeros_otras_rutas=("pasajeros", "sum"))
    otras_m["filas_dia_otras_rutas"] = otras_m.filas_dia_otras_rutas / otras.groupby(otras.fecha.dt.to_period("M")).fecha.nunique()
    t_vil = vil_m.join(otras_m).reset_index(names="mes")
    t_vil["mes"] = t_vil.mes.astype(str)
    guardar(t_vil.round(2), "08_revision_villavicencio_bogota.csv")
    # Bucaramanga -> Bogotá: días faltantes
    rb = ce["revision_bucaramanga"]
    eb = sel[(sel.origen == rb["origen"]) & (sel.destino == rb["destino"])].etiqueta.iloc[0]
    fb = pan[(pan.etiqueta == eb) & pan.pasajeros.isna()][["fecha", "estado_dia"]].copy()
    otras_b = reg[(reg.origen == rb["origen"]) & (reg.destino != rb["destino"])].groupby("fecha").filas.sum()
    fb["dia"] = [DIAS[d] for d in fb.fecha.dt.dayofweek]
    fb["filas_otras_rutas_mismo_origen"] = fb.fecha.map(otras_b).fillna(0).astype(int)
    fb["filas_otras_rutas_mediana"] = int(otras_b.median())
    guardar(fb.assign(fecha=fb.fecha.dt.date), "09_revision_bucaramanga_bogota_faltantes.csv")
    # Duitama -> Sogamoso: duplicados
    rd = ce["revision_duitama"]
    ed = sel[(sel.origen == rd["origen"]) & (sel.destino == rd["destino"])].etiqueta.iloc[0]
    dm = pd.DataFrame({"con_dup": W[ed], "sin_dup": Wu[ed]}).resample("MS").sum(min_count=1)
    dm["reduccion_pct"] = (1 - dm.sin_dup / dm.con_dup) * 100
    sem_d = pd.DataFrame({"con_dup": W[ed].groupby(W.index.dayofweek).mean() / W[ed].mean(),
                          "sin_dup": Wu[ed].groupby(W.index.dayofweek).mean() / Wu[ed].mean()}, )
    sem_d.index = DIAS
    guardar(dm.round(2).reset_index(names="mes").assign(mes=lambda x: x.mes.dt.strftime("%Y-%m")), "10_revision_duitama_sogamoso_duplicados.csv")

    # ------------------------------------------------------------------ 6. Sensibilidad a duplicados (16 rutas)
    print("6. Original frente a sin duplicados", flush=True)
    t_dup = pd.DataFrame({"ruta": orden, "reduccion_total_pct": [(1 - Wu[e].sum() / W[e].sum()) * 100 for e in orden],
                          "corr_diaria": [W[e].corr(Wu[e]) for e in orden],
                          "cv_ratio_diario": [(Wu[e] / W[e]).std() / (Wu[e] / W[e]).mean() for e in orden],
                          "corr_perfil_semanal": [np.corrcoef(sem[e], Wu[e].groupby(W.index.dayofweek).mean())[0, 1] for e in orden],
                          "reduccion_min_mensual_pct": [((1 - Wu[e].resample("MS").sum() / W[e].resample("MS").sum()) * 100).min() for e in orden],
                          "reduccion_max_mensual_pct": [((1 - Wu[e].resample("MS").sum() / W[e].resample("MS").sum()) * 100).max() for e in orden]})
    guardar(t_dup.round(3), "11_sensibilidad_duplicados.csv")

    # ------------------------------------------------------------------ Figuras
    print("7. Figuras", flush=True)
    fig, ax = plt.subplots(8, 2, figsize=(16, 22), sharex=True)
    for i, e in enumerate(orden):
        a = ax[i // 2, i % 2]
        a.plot(W.index, W[e], lw=0.4, color="0.6", label="diario")
        a.plot(W.index, W[e].rolling(ce["media_movil_dias"], min_periods=14).mean(), lw=1.4, color="C0", label=f"media móvil {ce['media_movil_dias']} d")
        falt = W.index[W[e].isna()]
        a.plot(falt, np.zeros(len(falt)), "|", color="C3", ms=8, label="faltante")
        a.axvspan(corte, pd.Timestamp(cs["prueba_temporada_alta"][1]), color="0.9", label="prueba (reservado)")
        a.set_title(e, fontsize=10)
        a.set_ylim(bottom=0)
    ax[0, 0].legend(fontsize=7, loc="upper left")
    fig.suptitle("Fig. 1 — Pasajeros diarios ORIGEN por ruta (2021-01-01 a 2023-12-01; prueba sombreada, sin datos)", y=1.0)
    fig.tight_layout()
    figura(fig, "fig01_series_diarias_16_rutas.png")

    fig, ax = plt.subplots(1, 2, figsize=(16, 6))
    for k, (a, sentido) in enumerate(zip(ax, ("ida (orden de la lista)", "vuelta"))):
        for e in orden[k::2]:
            a.plot(idx_mens.index, idx_mens[e], label=e)
        a.axhline(100, color="k", lw=0.6)
        a.axvspan(pd.Timestamp("2021-05-01"), pd.Timestamp("2021-05-31"), color="C3", alpha=0.15)
        a.set_title(f"Sentido {sentido}")
        a.set_ylabel("Media mensual (media de 2022 = 100)")
        a.legend(fontsize=7)
    fig.suptitle("Fig. 2 — Tendencia: media mensual de pasajeros diarios, índice 2022 = 100 (mayo de 2021 sombreado)")
    fig.tight_layout()
    figura(fig, "fig02_tendencia_mensual_indice.png")

    fig, ax = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={"width_ratios": [7, 12]})
    for a, M, titulo in ((ax[0], sem.T, "Día de la semana"), (ax[1], mes_idx.T, "Mes del año (sin mayo de 2021)")):
        im = a.imshow(M.values, cmap="RdBu_r", vmin=0.6, vmax=1.4, aspect="auto")
        a.set_xticks(range(M.shape[1]), M.columns)
        # Las rutas son las mismas filas en ambos paneles: solo el primero lleva etiquetas
        a.set_yticks(range(M.shape[0]), M.index if a is ax[0] else [""] * M.shape[0], fontsize=8)
        for (y, x), v in np.ndenumerate(M.values):
            a.text(x, y, f"{v:.2f}", ha="center", va="center", fontsize=6.5)
        a.set_title(titulo)
    fig.colorbar(im, ax=ax, shrink=0.6, label="Índice (1,00 = media de la ruta)")
    fig.suptitle("Fig. 3 — Estacionalidad: índice de demanda por día de la semana y por mes")
    figura(fig, "fig03_estacionalidad_semanal_mensual.png")

    fig, ax = plt.subplots(figsize=(14, 5))
    lags = range(1, ce["lags_acf_figura"] + 1)
    for e in orden:
        ax.plot(lags, [W[e].autocorr(l) for l in lags], lw=0.8, alpha=0.7)
    ax.set_xticks(range(0, ce["lags_acf_figura"] + 1, 7))
    ax.grid(axis="x", alpha=0.4)
    ax.set_xlabel("Rezago (días)")
    ax.set_ylabel("Autocorrelación")
    ax.set_title("Fig. 4 — Autocorrelación de las 16 series (picos cada 7 días = estacionalidad semanal)")
    figura(fig, "fig04_autocorrelacion.png")

    fig, ax = plt.subplots(1, 2, figsize=(16, 7))
    ax[0].boxplot([W[e].dropna() for e in orden], orientation="horizontal", tick_labels=orden, flierprops={"ms": 2})
    ax[0].set_xlabel("Pasajeros por día")
    ax[0].set_title("Pasajeros diarios")
    ax[1].boxplot([pan[pan.etiqueta == e].pas_por_desp.dropna() for e in orden], orientation="horizontal", tick_labels=orden, flierprops={"ms": 2})
    ax[0].invert_yaxis()
    ax[1].invert_yaxis()
    ax[1].set_xlabel("Pasajeros por despacho (diario)")
    ax[1].set_title("Ocupación media por despacho")
    fig.suptitle("Fig. 5 — Distribución de pasajeros diarios y de pasajeros por despacho")
    fig.tight_layout()
    figura(fig, "fig05_distribuciones.png")

    fig, ax = plt.subplots(1, 3, figsize=(18, 5))
    ev = sel[(sel.origen == rv["origen"]) & (sel.destino == rv["destino"])].etiqueta.iloc[0]
    a = ax[0]
    a.plot(gv.index, gv.filas, label="filas/día", color="C1")
    a.plot(gv.index, gv.despachos, label="despachos/día", color="C2")
    a2 = a.twinx()
    a2.plot(gv.index, gv.pasajeros, color="C0", lw=0.8, label="pasajeros/día")
    a.axvspan(pd.Period(rv["mes"]).start_time, pd.Period(rv["mes"]).end_time, color="C3", alpha=0.12)
    a.set_title(f"{ev}: {rv['desde']} a {rv['hasta']}")
    a.legend(loc="upper left", fontsize=7)
    a2.legend(loc="upper right", fontsize=7)
    a = ax[1]
    sb = W[eb]
    a.plot(sb.index, sb.rolling(7, min_periods=3).mean(), lw=0.8)
    for f in fb.fecha:
        a.axvline(f, color="C3", lw=0.6, alpha=0.6)
    a.set_title(f"{eb}: media 7 d y {len(fb)} días faltantes (rojo)")
    a = ax[2]
    a.plot(dm.index, dm.con_dup, label="con duplicados (principal)")
    a.plot(dm.index, dm.sin_dup, label="sin duplicados (sensibilidad)")
    a.set_title(f"{ed}: pasajeros mensuales")
    a.legend(fontsize=7)
    fig.suptitle("Fig. 6 — Revisiones específicas")
    fig.tight_layout()
    figura(fig, "fig06_revisiones_especificas.png")

    fig, ax = plt.subplots(figsize=(10, 6))
    y = np.arange(len(orden))
    ax.barh(y, t_dup.reduccion_total_pct, color="C1")
    ax.errorbar(t_dup.reduccion_total_pct, y, xerr=[t_dup.reduccion_total_pct - t_dup.reduccion_min_mensual_pct,
                                                     t_dup.reduccion_max_mensual_pct - t_dup.reduccion_total_pct], fmt="none", color="k", lw=0.8)
    ax.set_yticks(y, orden, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Reducción de pasajeros al quitar duplicados exactos (%), barra = rango mensual")
    ax.set_title("Fig. 7 — Sensibilidad a duplicados por ruta (hasta 2023-12-01)")
    figura(fig, "fig07_sensibilidad_duplicados.png")

    # ------------------------------------------------------------------ Resumen y validaciones
    checks = [("último día usado < inicio de prueba", pan.fecha.max() < corte and reg.fecha.max() < corte),
              ("16 rutas presentes", W.shape[1] == len(sel) == 16),
              ("sin imputación: faltantes del panel = NaN en las series", int(W.isna().sum().sum()) == int(pan.pasajeros.isna().sum())),
              ("7 figuras generadas", len(list(fig_dir.glob("fig0*.png"))) == 7)]
    t_chk = pd.DataFrame([{"validacion": n, "resultado": "OK" if ok else "FALLA"} for n, ok in checks])
    guardar(t_chk, "00_validaciones.csv")
    if (t_chk.resultado == "FALLA").any():
        raise AssertionError(t_chk.to_string())
    R.update({"validaciones": t_chk.set_index("validacion").resultado.to_dict(),
              "estadisticas": t_est.set_index("ruta")[["media", "cv", "varianza_sobre_media", "dias_faltantes", "dias_cero"]].round(2).to_dict("index"),
              "acf_7_mediana": float(acf.acf_7.median()), "acf_1_mediana": float(acf.acf_1.median()), "acf_364_mediana": float(acf.acf_364.median()),
              "rango_indice_semanal": {e: [round(float(sem[e].min()), 2), round(float(sem[e].max()), 2)] for e in orden},
              "anomalias_revision": int(len(t_an)), "segundos": round(time.time() - t0, 1)})
    guardar_json(R, out / "resumen_eda.json")
    rep = ["# EDA — reporte generado automáticamente (Etapa 3)", "", f"Datos hasta {R['ultimo_dia_usado']}; prueba excluida.", "",
           "## Validaciones", "", md(t_chk), "", "## Estadísticas por ruta", "", md(t_est.round(2)), "", "## Tendencia", "", md(t_tend.round(1)), "",
           "## Índice por día de la semana", "", md(sem.T.round(2).reset_index(names="ruta")), "",
           "## Índice por mes", "", md(mes_idx.T.round(2).reset_index(names="ruta")), "", "## Autocorrelación", "", md(acf.round(2)), "",
           "## Días atípicos de calendario (ratio frente a mediana móvil 28 d)", "", md(t_atip), "",
           "## Días anómalos para revisión", "", md(t_an.round(2), 80), "", "## Faltantes y ceros", "", md(t_falt), "",
           "## Villavicencio → Bogotá", "", md(t_vil.round(1)), "", "## Bucaramanga → Bogotá: faltantes", "", md(fb.assign(fecha=fb.fecha.dt.date)), "",
           "## Duitama → Sogamoso: duplicados", "", md(dm.round(1).reset_index(names="mes").assign(mes=lambda x: x.mes.dt.strftime("%Y-%m"))), "",
           "Perfil semanal con y sin duplicados:", "", md(sem_d.round(3).reset_index(names="dia")), "",
           "## Sensibilidad a duplicados (16 rutas)", "", md(t_dup.round(3)), ""]
    (out / "reporte_eda.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"EDA terminado en {time.time() - t0:.0f} s; validaciones: {R['validaciones']}")
