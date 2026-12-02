""" Del pronóstico a la operación: despachos, flota y conductores (configs/operacion.json).

Notación (par p con sentidos a y b, día d):
  demanda atendida    Q_{s,d} = cuota × y_{s,d}
  despachos           n_{s,d} = ceil(Q_{s,d} / (C_p × φ))           C_p: sillas de la clase del par; φ: ocupación objetivo
  tramos del par      T_{p,d} = 2 × max(n_{a,d}, n_{b,d})  (balance "max")   o   n_{a,d} + n_{b,d}  (balance "suma")
  tramos por vehículo k_p    = max(1, floor(H_op / (t_p + t_al)))     t_p: horas de recorrido; t_al: alistamiento por tramo
  vehículos           V_{p,d} = ceil(T_{p,d} / k_p)
  horas-conductor     W_{p,d} = T_{p,d} × (t_p + t_al) × c_p          c_p = 2 si t_p > 8 h (Res. 315/2013, art. 6), si no 1
  conductores en turno  K_{p,d} = ceil(W_{p,d} / j),  j = jornada semanal / días laborables (47 / 6 h)
  plantilla semanal   P_p = ceil(max(Σ_semana K / 6, max_día K) / (1 − ausentismo))
Todo valor está en el archivo de configuración y se marca como VERIFICABLE, NORMATIVO, SUPUESTO o HIPOTETICO.
"""
from __future__ import annotations

import copy
import time

try:                                   # matplotlib solo se usa para generar figuras en ejecutar();
    import matplotlib                  # la app (que solo llama a dimensionar/parametros/...) puede no tenerlo.
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ModuleNotFoundError:            # sin matplotlib, las funciones de cálculo siguen disponibles
    plt = None
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .auditoria import md  # noqa: E402
from .utils import guardar_json, resolve  # noqa: E402


def parametros(co: dict) -> dict:
    """Valores numéricos planos (los que cambia la sensibilidad)."""
    c = co["conductores"]
    return {"cuota": co["cuota_mercado"]["valor"], "ocupacion_objetivo": co["ocupacion_objetivo"]["valor"],
            "horas_operacion_dia": co["horas_operacion_dia"]["valor"], "horas_alistamiento_por_tramo": co["horas_alistamiento_por_tramo"]["valor"],
            "balance": co["balance_flota"]["valor"], "jornada_dia": c["jornada_semanal_horas"]["valor"] / c["dias_laborables_semana"]["valor"],
            "dias_lab": c["dias_laborables_semana"]["valor"], "umbral_2c": c["umbral_segundo_conductor_horas"]["valor"],
            "ausentismo": c["ausentismo"]["valor"], "f_capacidad": 1.0, "f_recorrido": 1.0, "f_demanda": 1.0,
            "capacidad": {k: v["capacidad"] for k, v in co["clases_vehiculo"].items() if not k.startswith("_")},
            "pares": {k: v for k, v in co["pares"].items() if not k.startswith("_")}}


def dimensionar(Dm: pd.DataFrame, sel: pd.DataFrame, p: dict) -> pd.DataFrame:
    """Dm: demanda (fecha × ruta). Devuelve una fila por par y día."""
    filas = []
    for par, g in sel.groupby("par"):
        pp = p["pares"][str(par)]
        cap = p["capacidad"][pp["clase"]] * p["f_capacidad"]
        t = pp["horas_recorrido"] * p["f_recorrido"]
        tt = t + p["horas_alistamiento_por_tramo"]
        a, b = g.ruta.tolist()
        Qa, Qb = (p["cuota"] * p["f_demanda"] * Dm[a]), (p["cuota"] * p["f_demanda"] * Dm[b])
        na, nb = np.ceil(Qa / (cap * p["ocupacion_objetivo"])), np.ceil(Qb / (cap * p["ocupacion_objetivo"]))
        T = 2 * np.maximum(na, nb) if p["balance"] == "max" else na + nb
        k = max(1, int(np.floor(p["horas_operacion_dia"] / tt)))
        V = np.ceil(T / k)
        c2 = 2 if t > p["umbral_2c"] else 1
        W = T * tt * c2
        K = np.ceil(W / p["jornada_dia"])
        filas.append(pd.DataFrame({"fecha": Dm.index, "par": par, "par_nombre": pp["nombre"], "ruta_a": a, "ruta_b": b,
                                   "demanda_a": Qa.values, "demanda_b": Qb.values, "despachos_a": na.values, "despachos_b": nb.values,
                                   "sillas_a": na.values * cap, "sillas_b": nb.values * cap, "tramos": T.values, "tramos_por_vehiculo": k,
                                   "vehiculos": V.values, "conductores_por_tramo": c2, "horas_conductor": W.values, "conductores_turno": K.values}))
    return pd.concat(filas, ignore_index=True)


def plantilla(op: pd.DataFrame, p: dict) -> float:
    """Conductores contratados para el periodo: semanas de 7 días, por par, con descanso y ausentismo."""
    x = op.dropna(subset=["conductores_turno"]).copy()
    x["semana"] = (pd.to_datetime(x.fecha) - pd.to_datetime(x.fecha).min()).dt.days // 7
    g = x.groupby(["par", "semana"]).conductores_turno.agg(["sum", "max"])
    req = np.ceil(np.maximum(g["sum"] / p["dias_lab"], g["max"]) / (1 - p["ausentismo"]))
    return float(req.groupby("par").max().sum())


def resumen(op: pd.DataFrame, p: dict) -> dict:
    d = op.groupby("fecha")[["vehiculos", "conductores_turno", "despachos_a", "despachos_b"]].sum(min_count=1)
    return {"flota_pico": float(d.vehiculos.max()), "vehiculos_dia": float(d.vehiculos.sum()), "despachos": float((d.despachos_a + d.despachos_b).sum()),
            "conductores_turno_pico": float(d.conductores_turno.max()), "plantilla_conductores": plantilla(op, p)}


def ejecutar(cfg: dict) -> None:
    if plt is None:
        raise ModuleNotFoundError("Se requiere matplotlib para generar las figuras de 'operacion'. "
                                  "Instálelo o use solo las funciones de cálculo (dimensionar, resumen, ...).")
    t0 = time.time()
    co, cp, cb, cs = cfg["operacion"], cfg["prueba"], cfg["baselines"], cfg["series"]
    out = resolve(co["salida_dir"])
    (out / "figuras").mkdir(parents=True, exist_ok=True)
    P = pd.read_csv(resolve(cp["salida_dir"]) / "predicciones_prueba.csv.gz")
    Q = pd.read_csv(resolve(cp["salida_dir"]) / "predicciones_p90_prueba.csv.gz")
    sel = pd.read_csv(resolve(cb["rutas"]), dtype={"origen": str, "destino": str})
    sel["ruta"] = sel.origen + "-" + sel.destino
    rutas = sel.ruta.tolist()
    p0 = parametros(co)

    def matriz(df, col="pred"):
        return df.pivot_table(index="fecha", columns="ruta", values=col, aggfunc="first").reindex(columns=rutas)
    if co["pronostico_red"] == "auto":                       # mejor red por MASE de VALIDACIÓN (nunca por la prueba)
        vm = pd.read_csv(resolve(cfg["mlp"]["salida_dir"]) / "03_metricas_globales.csv").set_index("modelo").MASE
        vg = pd.read_csv(resolve(cfg["gru"]["salida_dir"]) / "03_metricas_globales.csv").set_index("modelo").MASE
        co["pronostico_red"] = "GRU_ensamble_5" if vg["GRU_promedio_semillas"] < vm["MLP_promedio_5_semillas"] else "MLP_ensamble_5"
        print(f"Mejor red en validación: {co['pronostico_red']} (MLP {vm['MLP_promedio_5_semillas']:.4f}, GRU {vg['GRU_promedio_semillas']:.4f})")
    real = matriz(P[P.modelo == co["pronostico_principal"]], "real")
    fc = {"principal": matriz(P[P.modelo == co["pronostico_principal"]]), "red": matriz(P[P.modelo == co["pronostico_red"]]),
          "p90": matriz(Q)}
    # Ridge con colchón: razón P90/puntual medida en VALIDACIÓN (no en la prueba)
    r_val = pd.read_csv(resolve(cfg["mlp"]["salida_dir"]) / "08_p90_cobertura_y_perdida.csv").set_index("grupo_h").p90_sobre_puntual["total"]
    fc["principal_colchon"] = fc["principal"] * r_val
    for k_ in fc:
        fc[k_] = fc[k_].fillna(fc["principal"])            # si una red no pronostica una ruta-día, se usa el principal

    # ------------------------------------------------------------------ A. Plan de 30 días con el pronóstico principal
    plan = dimensionar(fc["principal"], sel, p0)
    plan.round(2).to_csv(out / "01_plan_diario_por_par.csv", index=False, encoding="utf-8")
    diario = plan.groupby("fecha")[["despachos_a", "despachos_b", "vehiculos", "conductores_turno"]].sum().reset_index()
    plan_p90 = dimensionar(fc["p90"], sel, p0)
    diario["vehiculos_p90"] = plan_p90.groupby("fecha").vehiculos.sum().values
    diario["conductores_turno_p90"] = plan_p90.groupby("fecha").conductores_turno.sum().values
    diario.to_csv(out / "02_plan_diario_total.csv", index=False, encoding="utf-8")
    por_par = plan.groupby(["par", "par_nombre"]).agg(despachos_dia_medio=("despachos_a", "mean"), vehiculos_pico=("vehiculos", "max"),
                                                      vehiculos_medio=("vehiculos", "mean"), conductores_turno_pico=("conductores_turno", "max"),
                                                      tramos_por_vehiculo=("tramos_por_vehiculo", "first"),
                                                      conductores_por_tramo=("conductores_por_tramo", "first")).reset_index()
    por_par["plantilla_conductores"] = [plantilla(plan[plan.par == x], p0) for x in por_par.par]
    por_par.round(2).to_csv(out / "03_resumen_por_par.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ B. Escenarios
    esc = {"pronostico_principal": (fc["principal"], {}), "demanda_+10%": (fc["principal"], {"f_demanda": 1.1}),
           "demanda_-10%": (fc["principal"], {"f_demanda": 0.9}), "p90_mlp": (fc["p90"], {}), "red_puntual": (fc["red"], {}),
           "real_ex_post": (real, {})}
    t_esc = pd.DataFrame([{"escenario": n, **resumen(dimensionar(D, sel, p0 | ch), p0 | ch)} for n, (D, ch) in esc.items()])
    t_esc.to_csv(out / "04_escenarios.csv", index=False, encoding="utf-8")

    # Sensibilidad ±10 % de cada parámetro (sobre el pronóstico principal)
    v = co["sensibilidad"]["variacion"]
    mapa = {"demanda": "f_demanda", "capacidad": "f_capacidad", "ocupacion_objetivo": "ocupacion_objetivo", "horas_recorrido": "f_recorrido",
            "horas_operacion_dia": "horas_operacion_dia", "horas_alistamiento_por_tramo": "horas_alistamiento_por_tramo"}
    base = resumen(plan, p0)
    sens = []
    for nom in co["sensibilidad"]["parametros"]:
        k_ = mapa[nom]
        for sgn in (-1, 1):
            pp = copy.deepcopy(p0)
            pp[k_] = p0[k_] * (1 + sgn * v)
            r = resumen(dimensionar(fc["principal"], sel, pp), pp)
            sens.append({"parametro": nom, "cambio": f"{sgn * v:+.0%}", **r,
                         "delta_vehiculos_dia_pct": 100 * (r["vehiculos_dia"] / base["vehiculos_dia"] - 1),
                         "delta_flota_pico": r["flota_pico"] - base["flota_pico"]})
    t_sens = pd.DataFrame(sens)
    t_sens.round(3).to_csv(out / "05_sensibilidad_parametros.csv", index=False, encoding="utf-8")
    rango = t_sens.groupby("parametro").delta_vehiculos_dia_pct.agg(lambda x: x.max() - x.min()).sort_values(ascending=False)
    mas_influyente = rango.index[0]
    barrido = []
    for f in np.round(np.arange(0.7, 1.31, 0.05), 2):
        for nom in ("demanda", mas_influyente if mas_influyente != "demanda" else rango.index[1]):
            pp = copy.deepcopy(p0)
            pp[mapa[nom]] = p0[mapa[nom]] * f
            barrido.append({"parametro": nom, "factor": f, **resumen(dimensionar(fc["principal"], sel, pp), pp)})
    t_barr = pd.DataFrame(barrido)
    t_barr.to_csv(out / "06_barrido_parametro_influyente.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ C. Valor del pronóstico (puntual frente a cuantil alto)
    nec = dimensionar(real, sel, p0)                         # vehículos que habrían bastado con la demanda real (misma φ)
    opciones = {"Ridge puntual": fc["principal"], f"Ridge × {r_val:.2f} (colchón de validación)": fc["principal_colchon"],
                "MLP puntual (ensamble)": fc["red"], "MLP P90": fc["p90"]}
    if "GRU_ensamble_5" in P.modelo.unique():
        opciones["GRU puntual (ensamble)"] = matriz(P[P.modelo == "GRU_ensamble_5"]).fillna(fc["principal"])
    filas_v = []
    for n, D in opciones.items():
        op = dimensionar(D, sel, p0)
        m = op.merge(nec[["fecha", "par", "demanda_a", "demanda_b", "vehiculos"]], on=["fecha", "par"], suffixes=("", "_real"))
        m = m[m.demanda_a_real.notna() & m.demanda_b_real.notna()]
        sin = np.maximum(m.demanda_a_real - m.sillas_a, 0) + np.maximum(m.demanda_b_real - m.sillas_b, 0)
        sob = np.maximum(m.vehiculos - m.vehiculos_real, 0)
        fal = np.maximum(m.vehiculos_real - m.vehiculos, 0)
        filas_v.append({"opcion": n, "pares_dia_evaluados": len(m), "pasajeros_sin_atender": float(sin.sum()),
                        "pct_demanda_sin_atender": 100 * float(sin.sum() / (m.demanda_a_real + m.demanda_b_real).sum()),
                        "vehiculos_dia_sobrantes": float(sob.sum()), "vehiculos_dia_faltantes": float(fal.sum()),
                        "vehiculos_dia_planeados": float(m.vehiculos.sum()),
                        "costo_total_cop": float(sin.sum() * co["costos"]["pasajero_no_atendido"] + sob.sum() * co["costos"]["vehiculo_dia_sobrante"])})
    t_val = pd.DataFrame(filas_v)
    t_val.round(2).to_csv(out / "07_valor_del_pronostico.csv", index=False, encoding="utf-8")
    ks = np.array([0.5, 1, 2, 3, 5, 7.5, 10, 15, 20, 30, 50, 75, 100])     # costo vehículo-día / costo pasajero no atendido
    t_k = pd.DataFrame([{"razon_costo_vehiculo_sobre_pasajero": k, **{r.opcion: r.pasajeros_sin_atender + k * r.vehiculos_dia_sobrantes
                                                                       for r in t_val.itertuples()}} for k in ks])
    t_k["mejor_opcion"] = t_k[t_val.opcion.tolist()].idxmin(1)
    t_k.round(1).to_csv(out / "08_decision_segun_costos.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ D. Temporada alta frente a semana normal
    pan = pd.read_csv(resolve(cs["processed_dir"]) / "series_origen_panel_cobertura.csv.gz", dtype={"origen": str, "destino": str},
                      parse_dates=["fecha"])
    pan["ruta"] = pan.origen + "-" + pan.destino
    sn = co["semana_normal"]
    assert pd.Timestamp(sn["hasta"]) <= pd.Timestamp(cp["origen"]), "La semana normal debe ser conocida en el origen"
    Dn = pan[pan.ruta.isin(rutas) & pan.fecha.between(sn["desde"], sn["hasta"])].pivot(index="fecha", columns="ruta",
                                                                                         values=cb["variantes"][cfg["mlp"]["variante"]]).reindex(columns=rutas)
    Dn.index = Dn.index.strftime("%Y-%m-%d")
    Dn = Dn.fillna(Dn.mean())                                   # pocos faltantes: se usa la media de la semana de esa ruta
    op_n = dimensionar(Dn, sel, p0)
    vd = plan.groupby("fecha").vehiculos.sum().rolling(7).sum()
    fin_alta = vd.idxmax()
    dias = plan.fecha.drop_duplicates().tolist()
    sem_alta = dias[dias.index(fin_alta) - 6: dias.index(fin_alta) + 1]
    filas_t = []
    for n, op in (("semana_normal_observada (" + sn["desde"] + " a " + sn["hasta"] + ")", op_n),
                  (f"semana_alta_pronostico ({sem_alta[0]} a {sem_alta[-1]})", plan[plan.fecha.isin(sem_alta)]),
                  ("semana_alta_P90", plan_p90[plan_p90.fecha.isin(sem_alta)]),
                  ("semana_alta_real_ex_post", nec[nec.fecha.isin(sem_alta)])):
        filas_t.append({"semana": n, **resumen(op, p0)})
    t_alta = pd.DataFrame(filas_t)
    t_alta["vehiculos_adicionales_vs_normal"] = t_alta.flota_pico - t_alta.flota_pico.iloc[0]
    t_alta["conductores_adicionales_vs_normal"] = t_alta.plantilla_conductores - t_alta.plantilla_conductores.iloc[0]
    t_alta.to_csv(out / "09_temporada_alta_vs_normal.csv", index=False, encoding="utf-8")
    # Uso de la flota adicional en diciembre: vehículos-día por encima de la flota de la semana normal
    exceso = np.maximum(plan.groupby("fecha").vehiculos.sum() - t_alta.flota_pico.iloc[0], 0)
    uso_extra = float(exceso.sum() / max(exceso.max() * len(exceso), 1))

    # ------------------------------------------------------------------ Figuras
    fd = pd.to_datetime(diario.fecha)
    fig, ax = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
    piv_v = plan.pivot(index="fecha", columns="par_nombre", values="vehiculos")
    piv_c = plan.pivot(index="fecha", columns="par_nombre", values="conductores_turno")
    ax[0].stackplot(fd, piv_v.T.values, labels=piv_v.columns, alpha=0.85)
    ax[0].plot(fd, diario.vehiculos_p90, "k--", lw=1.2, label="total con P90 (MLP)")
    ax[0].set_ylabel("Vehículos requeridos")
    ax[0].legend(fontsize=7, ncol=3, loc="upper left")
    ax[1].stackplot(fd, piv_c.T.values, labels=piv_c.columns, alpha=0.85)
    ax[1].plot(fd, diario.conductores_turno_p90, "k--", lw=1.2, label="total con P90 (MLP)")
    ax[1].set_ylabel("Conductores en turno")
    ax[1].tick_params(axis="x", rotation=45)
    fig.suptitle("Fig. O1 — Flota y conductores requeridos por día, 2023-12-02 a 2023-12-31 (pronóstico Ridge con tope; cuota hipotética "
                 f"{p0['cuota']:.0%})")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figO1_flota_conductores_por_dia.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(15, 5))
    tor = t_sens.pivot(index="parametro", columns="cambio", values="delta_vehiculos_dia_pct").reindex(rango.index[::-1])
    yy = np.arange(len(tor))
    ax[0].barh(yy, tor[f"{-v:+.0%}"], color="C0", label=f"{-v:+.0%}")
    ax[0].barh(yy, tor[f"{v:+.0%}"], color="C3", label=f"{v:+.0%}")
    ax[0].set_yticks(yy, tor.index)
    ax[0].axvline(0, color="k", lw=0.6)
    ax[0].set_xlabel("Cambio en vehículos-día del mes (%)")
    ax[0].legend()
    ax[0].set_title("Sensibilidad a ±10 % de cada parámetro")
    for nom, g in t_barr.groupby("parametro"):
        ax[1].plot(100 * (g.factor - 1), g.flota_pico, marker="o", label=nom)
    ax[1].axvline(0, color="0.6", lw=0.6)
    ax[1].set_xlabel("Variación del parámetro (%)")
    ax[1].set_ylabel("Flota pico (vehículos)")
    ax[1].legend()
    ax[1].set_title("Flota pico frente a la demanda y al parámetro más influyente")
    fig.suptitle("Fig. O2 — Sensibilidad de la flota requerida")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figO2_sensibilidad_flota.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    et = [s.split(" (")[0].replace("_", " ") for s in t_alta.semana]
    ax[0].bar(np.arange(len(t_alta)) - 0.2, t_alta.flota_pico, 0.4, label="flota pico")
    ax[0].bar(np.arange(len(t_alta)) + 0.2, t_alta.plantilla_conductores, 0.4, label="plantilla de conductores")
    ax[0].set_xticks(np.arange(len(t_alta)), et, rotation=20, ha="right", fontsize=8)
    ax[0].legend()
    ax[0].set_title("Semana normal frente a semana alta")
    for c in t_val.opcion:
        ax[1].plot(t_k.razon_costo_vehiculo_sobre_pasajero, t_k[c], marker="o", ms=3, label=c)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("Costo de un vehículo-día sobrante / costo de un pasajero no atendido")
    ax[1].set_ylabel("Costo total (en unidades de pasajero no atendido)")
    ax[1].legend(fontsize=7)
    ax[1].set_title("Decisión según el costo relativo (prueba)")
    fig.suptitle("Fig. O3 — Temporada alta y valor del pronóstico")
    fig.tight_layout()
    fig.savefig(out / "figuras" / "figO3_temporada_alta_y_costos.png", dpi=120)
    plt.close(fig)

    R_ = {"parametros_efectivos": {k_: v_ for k_, v_ in p0.items()}, "resumen_plan_principal": base, "parametro_mas_influyente": mas_influyente,
          "rango_sensibilidad_pct": rango.round(2).to_dict(), "semana_alta": [sem_alta[0], sem_alta[-1]],
          "uso_flota_adicional_diciembre": round(uso_extra, 3), "razon_p90_puntual_validacion": float(r_val),
          "segundos": round(time.time() - t0, 1)}
    guardar_json(R_, out / "resumen_operacion.json")
    rep = ["# Operación — reporte generado automáticamente (Etapa 8)", "", "## Resumen por par", "", md(por_par.round(2)), "",
           "## Escenarios", "", md(t_esc), "", "## Sensibilidad", "", md(t_sens.round(2)), "", f"Parámetro más influyente: {mas_influyente}", "",
           "## Valor del pronóstico", "", md(t_val.round(1)), "", md(t_k.round(0)), "", "## Temporada alta", "", md(t_alta), "",
           f"Uso medio de la flota adicional en diciembre: {uso_extra:.1%}", ""]
    (out / "reporte_operacion.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep[:12]))
    print(f"Operación terminada en {time.time() - t0:.1f} s")
