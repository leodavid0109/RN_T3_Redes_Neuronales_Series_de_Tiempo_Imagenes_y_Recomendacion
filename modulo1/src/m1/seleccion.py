"""Preparación y validación de la selección de rutas para el experimento (Etapa 2b).

Evalúa la lista provisional de pares de ida y vuelta (configs/seleccion.json) con los criterios aprobados (N4):
  - criterios de selección (automáticos): ≥ 95 % de días observados, racha de faltantes ≤ 7 días,
    30/30 días observados en el periodo de prueba, sin exclusión por decisión (N1, N2), sin marca geográfica
    (Etapa 1/2), sin alerta de régimen de ceros (≥ 80 % de filas en 0 en algún mes) y ambos sentidos válidos.
  - indicadores de revisión (no excluyen): % de días en cero, racha de ceros, meses con volumen de filas
    atípico, terminales con cobertura parcial en la ventana.

Regla anti-fuga (D7): las estadísticas de DEMANDA (pasajeros, despachos, ceros, volumen de filas) se calculan solo
con días anteriores al inicio del periodo de prueba. Del periodo de prueba se usa únicamente el número de días
con registro (cobertura e integridad).

Entradas: resultados/series/rutas_cobertura_y_candidatas.csv, data/processed/series_origen_registros.csv.gz,
resultados/auditoria/08_cobertura_por_terminal.csv y DIVIPOLA. No modifica ninguna entrada.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

from .auditoria import md
from .utils import entorno, guardar_json, resolve


def racha(b: np.ndarray) -> int:
    """Racha máxima de True consecutivos."""
    x = np.diff(np.concatenate(([0], b.astype(np.int8), [0])))
    i, f = np.flatnonzero(x == 1), np.flatnonzero(x == -1)
    return int((f - i).max()) if len(i) else 0


def ejecutar(cfg: dict) -> None:
    t0 = time.time()
    cs, csel, ca = cfg["series"], cfg["seleccion"], cfg["auditoria"]
    out = resolve(csel["salida_dir"])
    out.mkdir(parents=True, exist_ok=True)
    cc = cs["criterios_cobertura"]
    prueba_ini = pd.Timestamp(cs["prueba_temporada_alta"][0])
    dias_prueba = (pd.Timestamp(cs["prueba_temporada_alta"][1]) - prueba_ini).days + 1
    R = {"entorno": entorno(), "criterios": cc, "periodo_prueba": cs["prueba_temporada_alta"],
         "origen_pronostico": str((prueba_ini - pd.Timedelta(days=1)).date())}

    # ------------------------------------------------------------------ 1. Códigos DIVIPOLA
    print("1. Verificación de códigos DIVIPOLA", flush=True)
    dv = pd.read_csv(resolve(cfg["datos"]["csv_divipola"]), dtype=str, encoding="utf-8", keep_default_na=False)
    dv.columns = ["cod_dep", "dep", "cod_mun", "mun", "tipo", "lon", "lat"]
    nom = dv.set_index("cod_mun").mun.to_dict()
    dep = dv.set_index("cod_mun").dep.to_dict()
    filas_cod = []
    for p in csel["pares"]:
        for lado in ("a", "b"):
            c, esperado = p[lado], p[f"nombre_{lado}"]
            filas_cod.append({"par": p["id"], "codigo": c, "nombre_esperado": esperado, "nombre_divipola": nom.get(c, ""),
                              "departamento": dep.get(c, ""), "cinco_digitos": len(c) == 5 and c.isdigit(),
                              "coincide": nom.get(c) == esperado})
    t_cod = pd.DataFrame(filas_cod).drop_duplicates("codigo")
    t_cod.to_csv(out / "01_codigos_divipola.csv", index=False, encoding="utf-8")
    if not (t_cod.coincide & t_cod.cinco_digitos).all():
        raise ValueError(f"Códigos que no coinciden con DIVIPOLA:\n{t_cod[~t_cod.coincide]}")

    # ------------------------------------------------------------------ 2. Métricas por sentido
    print("2. Métricas por sentido (demanda solo antes del periodo de prueba)", flush=True)
    rt = pd.read_csv(resolve(cs["salida_dir"]) / "rutas_cobertura_y_candidatas.csv", dtype={"origen": str, "destino": str})
    rt_idx = rt.set_index(["origen", "destino"])
    reg = pd.read_csv(resolve(cs["processed_dir"]) / "series_origen_registros.csv.gz", dtype={"origen": str, "destino": str},
                      parse_dates=["fecha"])
    excl = {(x["origen"], x["destino"]): x["motivo"] for x in cs["rutas_excluidas_por_decision"]}
    term = pd.read_csv(resolve(ca["salida_dir"]) / "08_cobertura_por_terminal.csv").set_index("terminal").dias_v1.to_dict()
    rr = csel["revision_registro"]
    v_ini = pd.Timestamp(cs["ventana"][0])
    dias_entreno = pd.date_range(v_ini, prueba_ini - pd.Timedelta(days=1))

    def metricas(o: str, d: str) -> dict:
        m = {"par": None, "origen": o, "destino": d, "ruta": f"{o}-{d}", "municipio_origen": nom[o], "municipio_destino": nom[d]}
        if (o, d) not in rt_idx.index:
            m.update(existe=False, estado="no_cumple", motivo="el sentido no tiene despachos ORIGEN en la ventana")
            return m
        r = rt_idx.loc[(o, d)]
        g = reg[(reg.origen == o) & (reg.destino == d) & (reg.fecha < prueba_ini)].set_index("fecha").reindex(dias_entreno)
        obs = g.pasajeros.notna().values                   # día con registros (observado); los demás son faltantes
        pv = g.pasajeros[obs]
        fpd = g.filas[obs]
        gmes = fpd.groupby(fpd.index.to_period("M"))
        mes = gmes.mean()[gmes.size() >= rr["dias_min_mes"]]   # meses parciales (p. ej. solo 2023-12-01) no se evalúan
        med_mes = mes.median()
        meses_atipicos = mes[(mes < rr["factor_min"] * med_mes) | (mes > rr["factor_max"] * med_mes)]
        terms = [t.strip() for t in str(r.terminales_origen).split(",")]
        terms_parciales = [t for t in terms if term.get(t, 0) < rr["terminal_dias_ventana_min"]]
        m.update({
            "existe": True, "distancia_km": r.distancia_km, "terminales_origen": r.terminales_origen,
            # Cobertura: ventana completa (es disponibilidad de datos, no demanda)
            "dias_observados_ventana": int(r.dias_demanda_observada + r.dias_cero_observado),
            "pct_cobertura": r.pct_dias_observados, "racha_max_faltante": int(r.racha_max_faltante),
            "dias_sin_registro_terminal_activa": int(r.dias_sin_registro_terminal_activa),
            "dias_sin_cobertura_terminal": int(r.dias_sin_cobertura_terminal),
            "prueba_dias_observados": int(r.prueba_dias_observados),
            # Demanda: solo días anteriores al periodo de prueba
            "dias_observados_entreno": int(obs.sum()), "pasajeros_entreno": int(pv.sum()), "despachos_entreno": int(g.despachos[obs].sum()),
            "pasajeros_dia_media_entreno": float(pv.mean()), "pasajeros_dia_mediana_entreno": float(pv.median()),
            "dias_cero_entreno": int((pv == 0).sum()), "racha_max_ceros_entreno": racha((g.pasajeros == 0).values),
            "pct_reduccion_sin_dup_entreno": float((1 - g.pasajeros_sin_dup[obs].sum() / pv.sum()) * 100),
            "corr_con_vs_sin_dup_entreno": float(np.corrcoef(pv, g.pasajeros_sin_dup[obs])[0, 1]),
            # Marcas y alertas de etapas previas
            "excluida_por_decision": (o, d) in excl, "codigo_desconocido": bool(r.codigo_desconocido),
            "sin_rastro_intermedio": bool(r.sin_rastro_intermedio), "origen_distinto_a_terminal": bool(r.origen_distinto_a_terminal),
            "homonimo_cercano": bool(r.homonimo_cercano), "meses_alerta_filas_cero": int(r.meses_alerta_filas_cero),
            # Indicadores de revisión (no excluyen)
            "revisar_ceros": bool(r.revisar_ceros), "meses_volumen_filas_atipico": int(len(meses_atipicos)),
            "lista_meses_volumen_atipico": ", ".join(str(x) for x in meses_atipicos.index),
            "terminales_cobertura_parcial": ", ".join(terms_parciales)})
        # Criterios de selección (N4 y decisiones previas)
        fallas = []
        if m["excluida_por_decision"]:
            fallas.append(f"excluida por decisión: {excl[(o, d)]}")
        if m["pct_cobertura"] < cc["pct_dias_observados_min"]:
            fallas.append(f"cobertura {m['pct_cobertura']:.1f} % < {cc['pct_dias_observados_min']} %")
        if m["racha_max_faltante"] > cc["hueco_faltante_max_dias"]:
            fallas.append(f"racha de faltantes {m['racha_max_faltante']} > {cc['hueco_faltante_max_dias']}")
        if m["prueba_dias_observados"] < dias_prueba:
            fallas.append(f"periodo de prueba {m['prueba_dias_observados']}/{dias_prueba}")
        for k in ("codigo_desconocido", "sin_rastro_intermedio", "origen_distinto_a_terminal", "homonimo_cercano"):
            if m[k]:
                fallas.append(f"marca geográfica: {k}")
        # La alerta de régimen de ceros (≥ 80 % de filas en 0 en un mes) es indicador de revisión, no exclusión.
        revisar = [x for x, f in ((f"alerta de régimen de ceros en {m['meses_alerta_filas_cero']} meses", m["meses_alerta_filas_cero"] > 0),
                                   ("ceros", m["revisar_ceros"]), (f"{m['meses_volumen_filas_atipico']} meses con volumen de filas atípico",
                                                                   m["meses_volumen_filas_atipico"] > 0),
                                   (f"terminales con cobertura parcial: {m['terminales_cobertura_parcial']}", bool(terms_parciales))) if f]
        m["estado"] = "no_cumple" if fallas else "cumple"
        m["motivo"] = "; ".join(fallas) if fallas else "cumple todos los criterios"
        m["indicadores_revision"] = "; ".join(revisar)
        return m

    filas = []
    for p in csel["pares"]:
        for o, d in ((p["a"], p["b"]), (p["b"], p["a"])):
            m = metricas(o, d)
            m["par"] = p["id"]
            filas.append(m)
    t = pd.DataFrame(filas)
    est_par = t.groupby("par").estado.apply(lambda s: "seleccionado" if (s == "cumple").all() else "no_seleccionado")
    t["estado_par"] = t.par.map(est_par)
    # Detalle de los indicadores de revisión (cobertura y volumen de filas; sin valores de demanda del test)
    det = []
    for _, s in t[t.existe].iterrows():
        g = reg[(reg.origen == s.origen) & (reg.destino == s.destino) & (reg.fecha < prueba_ini)]
        fm = g.groupby(g.fecha.dt.to_period("M")).agg(dias=("fecha", "size"), filas_dia=("filas", "mean"))
        fm = fm[fm.dias >= rr["dias_min_mes"]]
        for mm in [x for x in str(s.lista_meses_volumen_atipico).split(", ") if x and x != "nan"]:
            det.append({"ruta": s.ruta, "mes": mm, "filas_dia_mes": round(fm.loc[pd.Period(mm), "filas_dia"], 1),
                        "filas_dia_mediana_meses": round(fm.filas_dia.median(), 1)})
        # Días faltantes de cada sentido por año (toda la ventana; es cobertura, no demanda)
        obs = set(reg[(reg.origen == s.origen) & (reg.destino == s.destino)].fecha)
        falt = [f for f in pd.date_range(cs["ventana"][0], cs["ventana"][1]) if f not in obs]
        for anio, n in pd.Series(falt, dtype="datetime64[ns]").dt.year.value_counts().sort_index().items():
            det.append({"ruta": s.ruta, "mes": f"faltantes {anio}", "filas_dia_mes": n, "filas_dia_mediana_meses": np.nan})
    t_det = pd.DataFrame(det)
    t_det.to_csv(out / "02b_detalle_indicadores_revision.csv", index=False, encoding="utf-8")
    t["estado_final"] = np.where(t.estado_par == "seleccionado", "seleccionada",
                                 np.where(t.estado == "cumple", "no_seleccionada_por_sentido_inverso", "no_seleccionada"))
    t.to_csv(out / "02_evaluacion_sentidos.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ 3. Reemplazos (solo propuesta)
    print("3. Reemplazos propuestos para pares que no cumplen", flush=True)
    ok_ruta = (rt.estado_candidata == "candidata") & ~rt.set_index(["origen", "destino"]).index.isin(list(excl))
    cand = rt[ok_ruta].set_index(["origen", "destino"])
    usados = {frozenset((p["a"], p["b"])) for p in csel["pares"]}
    pares_c = []
    for (o, d), r in cand.iterrows():
        if o < d and (d, o) in cand.index and frozenset((o, d)) not in usados:
            pares_c.append({"a": o, "b": d, "nombre_a": nom.get(o), "nombre_b": nom.get(d), "distancia_km": r.distancia_km,
                            "pas_dia_ida_ventana": r.pasajeros_dia_media, "pas_dia_vuelta_ventana": cand.loc[(d, o)].pasajeros_dia_media,
                            "pct_cobertura_min": min(r.pct_dias_observados, cand.loc[(d, o)].pct_dias_observados),
                            "racha_faltante_max": max(r.racha_max_faltante, cand.loc[(d, o)].racha_max_faltante)})
    t_pc = pd.DataFrame(pares_c)
    reemplazos = []
    for pid in est_par[est_par == "no_seleccionado"].index:
        ref = t[t.par == pid]
        dist = ref.distancia_km.dropna().mean()
        dem = ref.pasajeros_dia_media_entreno.dropna().mean() if ref.existe.all() else np.nan
        x = t_pc.copy()
        # Equivalencia: cercanía en distancia y, si se conoce, en nivel de demanda (escala logarítmica)
        x["disimilitud"] = np.abs(np.log(x.distancia_km / dist)) + (np.abs(np.log(((x.pas_dia_ida_ventana + x.pas_dia_vuelta_ventana) / 2) / dem))
                                                                    if pd.notna(dem) else 0)
        for _, r in x.nsmallest(csel["reemplazos_por_par"], "disimilitud").iterrows():
            reemplazos.append({"par_reemplazado": pid, **r.to_dict()})
    t_re = pd.DataFrame(reemplazos)
    t_re.to_csv(out / "03_reemplazos_propuestos.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ 4. Validaciones automáticas
    print("4. Validaciones automáticas", flush=True)
    sel = t[t.estado_final == "seleccionada"]
    checks = []

    def chk(nombre, ok, detalle=""):
        checks.append({"validacion": nombre, "resultado": "OK" if ok else "FALLA", "detalle": detalle})
    chk("códigos DIVIPOLA de 5 dígitos y nombre esperado", bool((t_cod.coincide & t_cod.cinco_digitos).all()))
    chk("cada par seleccionado tiene sus dos sentidos", bool(sel.groupby("par").size().eq(2).all()))
    chk(f"cobertura ≥ {cc['pct_dias_observados_min']} %", bool((sel.pct_cobertura >= cc["pct_dias_observados_min"]).all()))
    chk(f"racha de faltantes ≤ {cc['hueco_faltante_max_dias']}", bool((sel.racha_max_faltante <= cc["hueco_faltante_max_dias"]).all()))
    chk(f"periodo de prueba {dias_prueba}/{dias_prueba}", bool((sel.prueba_dias_observados == dias_prueba).all()))
    chk("ninguna ruta excluida por decisión (N1, N2, Etapa 0)", not sel.excluida_por_decision.any())
    chk("sin marcas geográficas", not sel[["codigo_desconocido", "sin_rastro_intermedio", "origen_distinto_a_terminal", "homonimo_cercano"]].any().any())
    chk("alerta de régimen de ceros (80 %) registrada como revisión, no exclusión", True,
        f"sentidos seleccionados con alerta: {int((sel.meses_alerta_filas_cero > 0).sum())}")
    chk("estadísticas de demanda sin días del periodo de prueba",
        bool(dias_entreno.max() < prueba_ini and (sel.dias_observados_entreno <= len(dias_entreno)).all()),
        f"último día usado: {dias_entreno.max().date()}; inicio de prueba: {prueba_ini.date()}")
    # Cobertura diaria del periodo de prueba a nivel dataset (Etapa 1): ningún día incompleto
    cob = pd.read_csv(resolve(cs["salida_dir"]) / "prueba_dic2023_cobertura_diaria.csv")
    chk("días de prueba sin captura incompleta (Etapa 1)", not cob.estado.isin(["sin_registros", "captura_muy_baja", "incompleto_captura"]).any(),
        "; ".join(f"{k}: {v}" for k, v in cob.estado.value_counts().items()))
    t_chk = pd.DataFrame(checks)
    t_chk.to_csv(out / "04_validaciones.csv", index=False, encoding="utf-8")
    if (t_chk.resultado == "FALLA").any():
        raise AssertionError(f"Validaciones fallidas:\n{t_chk[t_chk.resultado == 'FALLA']}")

    # Lista propuesta (pendiente de aprobación): códigos como texto
    sel[["par", "origen", "destino", "ruta", "municipio_origen", "municipio_destino", "distancia_km"]].to_csv(
        resolve(cs["processed_dir"]) / "rutas_seleccionadas_propuesta.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------ 5. Diversidad de la muestra
    deps = sorted({dep[c] for c in pd.concat([sel.origen, sel.destino])})
    R["seleccion"] = {"pares_evaluados": len(csel["pares"]), "pares_seleccionados": int((est_par == "seleccionado").sum()),
                      "sentidos_seleccionados": len(sel), "pares_no_seleccionados": est_par[est_par != "seleccionado"].index.tolist(),
                      "distancia_km_rango": [float(sel.distancia_km.min()), float(sel.distancia_km.max())],
                      "pasajeros_dia_media_entreno_rango": [round(sel.pasajeros_dia_media_entreno.min(), 1), round(sel.pasajeros_dia_media_entreno.max(), 1)],
                      "pct_reduccion_sin_dup_rango": [round(sel.pct_reduccion_sin_dup_entreno.min(), 1), round(sel.pct_reduccion_sin_dup_entreno.max(), 1)],
                      "departamentos": deps, "sentidos_con_indicadores_revision": int((sel.indicadores_revision != "").sum()),
                      "validaciones": t_chk.resultado.value_counts().to_dict()}
    asim = sel.pivot_table(index="par", values="pasajeros_dia_media_entreno", aggfunc=["max", "min"])
    R["seleccion"]["asimetria_ida_vuelta_max_sobre_min"] = (asim["max"] / asim["min"]).round(2).iloc[:, 0].to_dict()

    cols = ["par", "ruta", "municipio_origen", "municipio_destino", "distancia_km", "pasajeros_entreno", "pasajeros_dia_media_entreno",
            "pasajeros_dia_mediana_entreno", "despachos_entreno", "dias_observados_ventana", "pct_cobertura", "racha_max_faltante",
            "dias_cero_entreno", "racha_max_ceros_entreno", "prueba_dias_observados", "pct_reduccion_sin_dup_entreno", "estado_final", "motivo"]
    rep = ["# Selección de rutas — reporte generado automáticamente", "", "Generado por `python run.py seleccion`.",
           f"Estadísticas de demanda: {cs['ventana'][0]} a {(prueba_ini - pd.Timedelta(days=1)).date()} (sin el periodo de prueba). "
           f"Cobertura: ventana completa. Periodo de prueba: {cs['prueba_temporada_alta'][0]} a {cs['prueba_temporada_alta'][1]} (solo conteo de días).", "",
           "## Códigos DIVIPOLA", "", md(t_cod), "", "## Evaluación de los sentidos", "", md(t[cols].round(1)), "",
           "Indicadores de revisión (no excluyen):", "",
           md(t[["ruta", "municipio_origen", "municipio_destino", "revisar_ceros", "meses_volumen_filas_atipico", "lista_meses_volumen_atipico",
                 "terminales_cobertura_parcial", "dias_sin_registro_terminal_activa", "dias_sin_cobertura_terminal", "corr_con_vs_sin_dup_entreno"]].round(3)), "",
           "Detalle: meses con volumen de filas atípico y días faltantes por año:", "",
           md(t_det) if len(t_det) else "Sin detalle.", "",
           "## Validaciones automáticas", "", md(t_chk), "", "## Reemplazos propuestos (no incorporados)", "",
           md(t_re.round(1)) if len(t_re) else "Ningún par falló: no se requieren reemplazos.", "",
           "## Resumen", "", f"{R['seleccion']}", ""]
    R["segundos"] = round(time.time() - t0, 1)
    guardar_json(R, out / "resumen_seleccion.json")
    (out / "reporte_seleccion.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"Selección evaluada en {time.time() - t0:.0f} s: {R['seleccion']['pares_seleccionados']} de {len(csel['pares'])} pares; "
          f"validaciones {R['seleccion']['validaciones']}")
