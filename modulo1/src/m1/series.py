"""Construcción y validación de series diarias por ruta (Etapa 2).

Reutiliza lo producido en la Etapa 1, sin releer el CSV de 5 GB:
  - data/interim/auditoria_codigos.npz           filas codificadas (lectura.py)
  - resultados/auditoria/08_cobertura_diaria.csv estado de captura de cada día (auditoria.py)
  - resultados/auditoria/07_rutas_*.csv,
    05_terminal_municipio.csv                    marcas geográficas por ruta (auditoria.py)

Definiciones (ver docs1/informe_series_etapa2.md):
  Ruta     = par (MUNICIPIO_ORIGEN_RUTA, MUNICIPIO_DESTINO_RUTA), códigos DIVIPOLA de 5 caracteres como texto.
  Serie    = suma diaria de PASAJEROS de los despachos TIPO_DESPACHO = ORIGEN de esa ruta (definición principal).
             TRANSITO se agrega por separado (análisis complementario); nunca se suma a ORIGEN.
  Estado de cada ruta-día (no se imputa nada):
    demanda_observada            hay filas y suman > 0 pasajeros
    cero_observado               hay filas y suman 0 pasajeros
    sin_registro_terminal_activa no hay filas de la ruta, pero alguna terminal que la despacha reportó ese día -> faltante
    sin_cobertura_terminal       ninguna terminal que la despacha reportó ese día -> faltante
    periodo_incompleto           el día está marcado en la Etapa 1 como sin registros / captura muy baja /
                                 incompleto -> faltante, aunque haya filas
Decisiones aplicadas: D1 (variante sin duplicados solo para sensibilidad), D2 (fechas imposibles excluidas),
D3 (rutas sospechosas marcadas, no excluidas), D4 (días atípicos de calendario = demanda real),
D5 (sin registro = faltante), D6 (Bogotá -> Sibaté en investigación), D7 (prueba 2023-12-02..31), D8 (umbrales = alertas).
"""
from __future__ import annotations

import time
from datetime import date

import numpy as np
import pandas as pd

from .auditoria import md, tramos
from .base import clave_fila_completa, interpretar_fechas
from .lectura import CATEGORICAS, cargar
from .utils import entorno, guardar_json, resolve

ESTADOS = np.array(["demanda_observada", "cero_observado", "sin_registro_terminal_activa", "sin_cobertura_terminal", "periodo_incompleto"])
ESTADOS_DIA_INCOMPLETO = {"sin_registros", "captura_muy_baja", "incompleto_captura"}   # estados de la Etapa 1
ENTRADAS_ETAPA1 = ["08_cobertura_diaria.csv", "07_rutas_od_origen.csv", "07_rutas_largas_y_homonimos.csv", "05_terminal_municipio.csv"]


def rn(df: pd.DataFrame, n: int) -> pd.DataFrame:
    """Redondea solo las columnas numéricas (evita avisos con columnas de fecha)."""
    return df.round({c: n for c in df.select_dtypes("number").columns})


def rachas(b: np.ndarray) -> list[tuple[int, int]]:
    """Rachas de True como pares (inicio, fin_exclusivo)."""
    x = np.diff(np.concatenate(([0], b.astype(np.int8), [0])))
    return list(zip(np.flatnonzero(x == 1), np.flatnonzero(x == -1)))


def racha_max(b: np.ndarray) -> int:
    r = rachas(b)
    return int(max(f - i for i, f in r)) if r else 0


def ejecutar(cfg: dict) -> None:
    t0 = time.time()
    cs, ca = cfg["series"], cfg["auditoria"]
    out, proc, aud = resolve(cs["salida_dir"]), resolve(cs["processed_dir"]), resolve(ca["salida_dir"])
    out.mkdir(parents=True, exist_ok=True)
    proc.mkdir(parents=True, exist_ok=True)
    faltan = [f for f in ENTRADAS_ETAPA1 if not (aud / f).exists()]
    if faltan:
        raise FileNotFoundError(f"Faltan salidas de la Etapa 1 {faltan}. Ejecute primero: python run.py auditoria")

    A, meta = cargar(cfg)
    cat = {c: np.array(meta["catalogos"][c], dtype=object) for c in CATEGORICAS}
    N = len(A["PASAJEROS"])
    TER, ORI, DES, FEC = A["TERMINAL"], A["MUNICIPIO_ORIGEN_RUTA"], A["MUNICIPIO_DESTINO_RUTA"], A["FECHA_DESPACHO"]
    HOR, TIP, NIV, CLA = A["HORA_DESPACHO"], A["TIPO_DESPACHO"], A["NIVEL_SERVICIO"], A["CLASE_VEHICULO"]
    P, D = A["PASAJEROS"].astype(np.int64), A["DESPACHOS"].astype(np.int64)
    nT, nO, nD = len(cat["TERMINAL"]), len(cat["MUNICIPIO_ORIGEN_RUTA"]), len(cat["MUNICIPIO_DESTINO_RUTA"])
    nOD = nO * nD
    k_or = int(np.flatnonzero(cat["TIPO_DESPACHO"] == "ORIGEN")[0])
    R = {"entorno": entorno(), "filas_dataset": N, "decisiones": "D1–D8 aprobadas (ver informe)"}
    rep = ["# Reporte de series diarias generado automáticamente (Etapa 2)", "",
           "Generado por `python run.py series`. Todas las cifras se recalculan en cada ejecución.", ""]

    def guardar(df, nombre, carpeta=out, **kw):
        df.to_csv(carpeta / nombre, index=False, encoding="utf-8", **kw)

    # ------------------------------------------------------------------ 0. Fechas y ventana
    print("0. Fechas, ventana y cobertura de la Etapa 1", flush=True)
    filas_txt = np.bincount(FEC, minlength=len(cat["FECHA_DESPACHO"]))
    t_f, base, ndias, dia_cod = interpretar_fechas(cat["FECHA_DESPACHO"], filas_txt, date.fromisoformat(ca["fecha_min_plausible"]),
                                                   date.fromisoformat(ca["fecha_descarga"]))
    DIA = dia_cod[FEC]
    excl = t_f[t_f.estado != "valida"]
    R["D2_fechas_excluidas"] = {"textos": excl.texto.tolist(), "filas": int(excl.filas.sum()), "pasajeros": int(P[DIA < 0].sum())}
    guardar(excl[["texto", "estado", "filas"]], "00_fechas_excluidas_D2.csv")
    cob = pd.read_csv(aud / "08_cobertura_diaria.csv", parse_dates=["fecha"])
    # Control de consistencia: la cobertura de la Etapa 1 debe corresponder exactamente a estos datos
    if len(cob) != ndias or cob.fecha.iloc[0].date() != base:
        raise ValueError("08_cobertura_diaria.csv no corresponde a data/interim. Ejecute: python run.py auditoria")
    v0 = (date.fromisoformat(cs["ventana"][0]) - base).days
    v1 = (date.fromisoformat(cs["ventana"][1]) - base).days
    if v0 < 0 or v1 >= ndias:
        raise ValueError(f"La ventana {cs['ventana']} sale del rango válido de fechas ({base} + {ndias} días)")
    nW = v1 - v0 + 1
    fechas = pd.date_range(cs["ventana"][0], periods=nW, freq="D")
    cobw = cob.iloc[v0:v1 + 1].reset_index(drop=True)
    dia_incompleto = cobw.estado.isin(ESTADOS_DIA_INCOMPLETO).values
    dia_atipico = (cobw.estado == "atipico_bajo").values
    R["ventana"] = {"inicio": cs["ventana"][0], "fin": cs["ventana"][1], "dias": nW,
                    "estados_dia_etapa1": cobw.estado.value_counts().to_dict()}

    # ------------------------------------------------------------------ 1. Duplicados exactos (D1)
    print("1. Marca de duplicados exactos (variante de sensibilidad, D1)", flush=True)
    clave, _ = clave_fila_completa(A, cat)
    primero = np.unique(clave, return_index=True)[1]   # primera aparición de cada fila distinta (orden del archivo)
    del clave
    unico = np.zeros(N, dtype=bool)
    unico[primero] = True
    del primero

    # ------------------------------------------------------------------ 2. Agregación diaria por tipo y ruta
    print("2. Agregación diaria por ruta y tipo de despacho", flush=True)
    idx = np.flatnonzero((DIA >= v0) & (DIA <= v1))          # excluye fechas inválidas (DIA = -1) y fuera de ventana
    od = ORI[idx].astype(np.int64) * nD + DES[idx]
    tip = TIP[idx].astype(np.int64)
    dd = (DIA[idx] - v0).astype(np.int64)
    p, de, un = P[idx], D[idx], unico[idx]
    uk, inv = np.unique((tip * nOD + od) * nW + dd, return_inverse=True)
    agg = pd.DataFrame({"tipo_k": uk // (nOD * nW), "od": (uk // nW) % nOD, "dia": uk % nW,
                        "filas": np.bincount(inv), "despachos": np.bincount(inv, weights=de),
                        "pasajeros": np.bincount(inv, weights=p), "filas_pasajeros_cero": np.bincount(inv, weights=(p == 0)),
                        "filas_sin_dup": np.bincount(inv, weights=un), "despachos_sin_dup": np.bincount(inv, weights=de * un),
                        "pasajeros_sin_dup": np.bincount(inv, weights=p * un)})
    for c in agg.columns[3:]:
        agg[c] = agg[c].astype(np.int64)
    agg["origen"] = cat["MUNICIPIO_ORIGEN_RUTA"][agg.od // nD]
    agg["destino"] = cat["MUNICIPIO_DESTINO_RUTA"][agg.od % nD]
    agg["fecha"] = fechas[agg.dia].strftime("%Y-%m-%d")
    # Control: la agregación conserva exactamente filas y pasajeros de la ventana
    assert agg.filas.sum() == len(idx) and agg.pasajeros.sum() == p.sum()
    cols_reg = ["fecha", "origen", "destino", "filas", "despachos", "pasajeros", "filas_pasajeros_cero",
                "filas_sin_dup", "despachos_sin_dup", "pasajeros_sin_dup"]
    ao = agg[agg.tipo_k == k_or].sort_values(["origen", "destino", "dia"])
    at = agg[agg.tipo_k != k_or].sort_values(["origen", "destino", "dia"])
    guardar(ao[cols_reg], "series_origen_registros.csv.gz", proc, compression="gzip")
    guardar(at[["fecha", "origen", "destino", "filas", "despachos", "pasajeros", "pasajeros_sin_dup"]],
            "series_transito_registros.csv.gz", proc, compression="gzip")
    R["agregacion"] = {"filas_en_ventana": int(len(idx)), "ruta_dias_origen": int(len(ao)), "ruta_dias_transito": int(len(at)),
                       "pasajeros_origen": int(ao.pasajeros.sum()), "pasajeros_transito": int(at.pasajeros.sum()),
                       "despachos_origen": int(ao.despachos.sum()), "despachos_transito": int(at.despachos.sum())}

    # ------------------------------------------------------------------ 3. Matriz ruta × día (ORIGEN)
    print("3. Estados ruta-día y cobertura por ruta", flush=True)
    rutas_od = np.unique(ao.od.values)
    nR = len(rutas_od)
    r_of = np.searchsorted(rutas_od, ao.od.values)
    obs = np.zeros((nR, nW), dtype=bool)
    obs[r_of, ao.dia.values] = True

    def matriz(col):
        m = np.full((nR, nW), np.nan)
        m[r_of, ao.dia.values] = ao[col].values
        return m
    Pm, Pu, Dm, Fm = matriz("pasajeros"), matriz("pasajeros_sin_dup"), matriz("despachos"), matriz("filas")
    # Terminales activas por día (cualquier tipo) y terminales que despachan cada ruta en ORIGEN
    pres = np.zeros((nT, nW), dtype=bool)
    pres[TER[idx], dd] = True
    es_or = tip == k_or
    r_row = np.searchsorted(rutas_od, od[es_or])           # ruta de cada fila ORIGEN de la ventana
    pares = np.unique(r_row.astype(np.int64) * nT + TER[idx][es_or])
    term_ruta = pd.Series(pares % nT).groupby(pares // nT).apply(list).to_dict()
    pres_ruta = np.vstack([pres[term_ruta[r]].any(axis=0) for r in range(nR)])
    est = np.where(obs, np.where(Pm > 0, 0, 1), np.where(pres_ruta, 2, 3)).astype(np.int8)
    est[:, dia_incompleto] = 4

    # Características operativas por ruta (filas ORIGEN de la ventana)
    hora_num = np.array([int(h) for h in cat["HORA_DESPACHO"]])
    noct = np.isin(hora_num, cs["horas_nocturnas"])[HOR[idx][es_or]]
    k_bas = np.flatnonzero(cat["NIVEL_SERVICIO"] == "BASICO")
    basico = np.isin(NIV[idx][es_or], k_bas)
    filas_r = np.bincount(r_row, minlength=nR)
    pct_noct = np.bincount(r_row, weights=noct, minlength=nR) / filas_r * 100
    pct_bas = np.bincount(r_row, weights=basico, minlength=nR) / filas_r * 100
    # Clase de vehículo con más filas en cada ruta (las columnas del crosstab son códigos de clase)
    t_cl = pd.crosstab(r_row, CLA[idx][es_or])
    clase_dom = cat["CLASE_VEHICULO"][t_cl.columns.values[t_cl.values.argmax(axis=1)]]

    p0 = (date.fromisoformat(cs["prueba_temporada_alta"][0]) - date.fromisoformat(cs["ventana"][0])).days
    p1 = (date.fromisoformat(cs["prueba_temporada_alta"][1]) - date.fromisoformat(cs["ventana"][0])).days
    if p0 < 0 or p1 >= nW:
        raise ValueError("El periodo de prueba debe estar dentro de la ventana")
    filas = []
    for r in range(nR):
        e = est[r]
        ob = (e == 0) | (e == 1)
        falt = ~ob
        dias_ob = np.flatnonzero(ob)
        n_tr, _ = tramos(dias_ob, cs["criterios_cobertura"]["hueco_faltante_max_dias"])
        pv, pu = Pm[r, ob], Pu[r, ob]
        corr = np.corrcoef(pv, pu)[0, 1] if len(pv) > 2 and pv.std() > 0 and pu.std() > 0 else np.nan
        filas.append({
            "dias_demanda_observada": int((e == 0).sum()), "dias_cero_observado": int((e == 1).sum()),
            "dias_sin_registro_terminal_activa": int((e == 2).sum()), "dias_sin_cobertura_terminal": int((e == 3).sum()),
            "dias_periodo_incompleto": int((e == 4).sum()),
            "pct_dias_observados": ob.mean() * 100, "pct_dias_cero": (e == 1).sum() / max(ob.sum(), 1) * 100,
            "racha_max_faltante": racha_max(falt), "racha_max_ceros": racha_max(e == 1), "tramos_observados": n_tr,
            "primera_fecha_observada": fechas[dias_ob[0]].date() if len(dias_ob) else None,
            "ultima_fecha_observada": fechas[dias_ob[-1]].date() if len(dias_ob) else None,
            "pasajeros": int(np.nansum(Pm[r])), "despachos": int(np.nansum(Dm[r])), "filas": int(np.nansum(Fm[r])),
            "pasajeros_dia_media": float(pv.mean()) if len(pv) else np.nan,
            "pasajeros_dia_mediana": float(np.median(pv)) if len(pv) else np.nan,
            "pasajeros_dia_cv": float(pv.std() / pv.mean()) if len(pv) and pv.mean() > 0 else np.nan,
            "despachos_por_dia_observado": float(np.nansum(Dm[r]) / max(ob.sum(), 1)),
            "pas_por_despacho": float(np.nansum(Pm[r]) / max(np.nansum(Dm[r]), 1)),
            "pasajeros_sin_dup": int(np.nansum(Pu[r])),
            "corr_diaria_con_vs_sin_dup": corr,
            "prueba_dias_observados": int(ob[p0:p1 + 1].sum()), "prueba_dias_faltantes": int(falt[p0:p1 + 1].sum()),
            "terminales_origen": ", ".join(cat["TERMINAL"][term_ruta[r]]),
            "pct_filas_nocturnas": pct_noct[r], "pct_filas_basico": pct_bas[r], "clase_dominante": clase_dom[r]})
    t_r = pd.DataFrame(filas)
    t_r.insert(0, "origen", cat["MUNICIPIO_ORIGEN_RUTA"][rutas_od // nD])
    t_r.insert(1, "destino", cat["MUNICIPIO_DESTINO_RUTA"][rutas_od % nD])
    t_r["pct_reduccion_sin_dup"] = (1 - t_r.pasajeros_sin_dup / t_r.pasajeros.where(t_r.pasajeros > 0)) * 100
    # Pasajeros en TRANSITO de la misma ruta (complementario; no se suman)
    tr = at.groupby(["origen", "destino"]).agg(pasajeros_transito=("pasajeros", "sum"), dias_con_transito=("dia", "size")).reset_index()
    t_r = t_r.merge(tr, on=["origen", "destino"], how="left").fillna({"pasajeros_transito": 0, "dias_con_transito": 0})

    # Alerta de "régimen de ceros" (hallada al investigar Bogotá -> Sibaté): meses en que la mayoría de las filas
    # registran 0 pasajeros aunque el día sume algunos. Los criterios por día no la detectan. Solo es una alerta (D8).
    am = cs["alerta_mes_filas_cero"]
    mes_ao = fechas[ao.dia.values].to_period("M").astype(str)
    gm = ao.assign(mes=mes_ao).groupby(["origen", "destino", "mes"])[["filas", "filas_pasajeros_cero"]].sum().reset_index()
    gm["pct_filas_cero"] = gm.filas_pasajeros_cero / gm.filas * 100
    gm_al = gm[(gm.filas >= am["filas_min_mes"]) & (gm.pct_filas_cero >= am["pct_filas_cero_min"])]
    resumen_al = gm_al.groupby(["origen", "destino"]).agg(meses_alerta_filas_cero=("mes", "size"),
                                                          primer_mes_alerta=("mes", "min"), ultimo_mes_alerta=("mes", "max")).reset_index()
    t_r = t_r.merge(resumen_al, on=["origen", "destino"], how="left").fillna({"meses_alerta_filas_cero": 0})
    t_r["meses_alerta_filas_cero"] = t_r.meses_alerta_filas_cero.astype(int)
    guardar(gm.round(2), "rutas_pct_filas_cero_mensual.csv.gz", compression="gzip")

    # Marcas geográficas de la Etapa 1 (sin recalcular)
    ra = pd.read_csv(aud / "07_rutas_od_origen.csv", dtype={"origen": str, "destino": str})
    ra = ra[["origen", "destino", "municipio_origen", "municipio_destino", "distancia_km", "codigo_desconocido",
             "origen_distinto_a_terminal", "terminales"]].rename(columns={"terminales": "terminales_todas_etapa1"})
    lg = pd.read_csv(aud / "07_rutas_largas_y_homonimos.csv", dtype={"origen": str, "destino": str, "homonimo_mas_cercano": str})
    lg = lg[["origen", "destino", "sin_rastro_intermedio", "homonimo_mas_cercano", "homonimo_nombre", "homonimo_km_al_origen"]]
    t_r = t_r.merge(ra, on=["origen", "destino"], how="left").merge(lg, on=["origen", "destino"], how="left")
    t_r["ruta_larga"] = t_r.distancia_km > ca["distancia_larga_km"]
    t_r["sin_rastro_intermedio"] = t_r.sin_rastro_intermedio.eq(True)
    t_r["homonimo_cercano"] = t_r.homonimo_km_al_origen < cs["km_homonimo_cercano"]

    # Sentido inverso (ORIGEN) y su cobertura
    inv_t = t_r.set_index(["origen", "destino"])[["pct_dias_observados", "prueba_dias_observados"]]
    claves_inv = list(zip(t_r.destino, t_r.origen))
    t_r["inverso_existe"] = [k in inv_t.index for k in claves_inv]
    t_r["inverso_pct_dias_observados"] = [inv_t.loc[k, "pct_dias_observados"] if k in inv_t.index else np.nan for k in claves_inv]
    t_r["inverso_prueba_dias_observados"] = [inv_t.loc[k, "prueba_dias_observados"] if k in inv_t.index else np.nan for k in claves_inv]

    # ------------------------------------------------------------------ 4. Evidencia D3 (rutas largas con una sola terminal)
    print("4. Evidencia para rutas sospechosas (D3)", flush=True)
    ref = t_r[t_r.ruta_larga & (t_r.terminales_todas_etapa1 >= 2)]     # rutas largas registradas por varias terminales
    q = {"despachos_por_dia_max": ref.despachos_por_dia_observado.max(), "despachos_por_dia_p95": ref.despachos_por_dia_observado.quantile(.95),
         "pct_nocturnas_p5": ref.pct_filas_nocturnas.quantile(.05), "pct_nocturnas_mediana": ref.pct_filas_nocturnas.median(),
         "pas_por_despacho_mediana": ref.pas_por_despacho.median(), "rutas_referencia": len(ref)}
    R["D3_referencia_rutas_largas_varias_terminales"] = q
    t_r["alerta_frecuencia_sobre_max_referencia"] = t_r.ruta_larga & (t_r.despachos_por_dia_observado > q["despachos_por_dia_max"])
    t_r["alerta_nocturnas_bajo_p5_referencia"] = t_r.ruta_larga & (t_r.pct_filas_nocturnas < q["pct_nocturnas_p5"])
    # Propuesta (no aplicada): contradicción fuerte = ruta larga sin rastro intermedio + frecuencia diaria mayor que
    # la de CUALQUIER ruta larga verificable (registrada por 2+ terminales). El % de salidas nocturnas se reporta como
    # información, pero no entra al criterio: el p5 de la referencia es 0 % y no discrimina.
    t_r["contradiccion_fuerte_propuesta"] = t_r.sin_rastro_intermedio & t_r.alerta_frecuencia_sobre_max_referencia

    # ------------------------------------------------------------------ 5. Etiquetas (sin exclusión automática)
    cc = cs["criterios_cobertura"]
    # N4: solo cobertura es criterio. Ceros y rachas de ceros son indicadores de revisión (columna aparte).
    t_r["cumple_criterios_cobertura"] = ((t_r.pct_dias_observados >= cc["pct_dias_observados_min"])
                                         & (t_r.racha_max_faltante <= cc["hueco_faltante_max_dias"])
                                         & (t_r.prueba_dias_observados >= cc["dias_prueba_observados_min"]))
    t_r["revisar_ceros"] = (t_r.pct_dias_cero > cc["pct_dias_cero_revision"]) | (t_r.racha_max_ceros > cc["racha_ceros_revision_dias"])
    excl_dec = {(x["origen"], x["destino"]): x["motivo"] for x in cs["rutas_excluidas_por_decision"]}
    en_inv = {(x["origen"], x["destino"]): x["motivo"] for x in cs["rutas_en_investigacion"]}
    for c in ("origen_distinto_a_terminal", "codigo_desconocido"):
        t_r[c] = t_r[c].eq(True)                      # NaN (ruta sin marca en la Etapa 1) -> False
    marcas = ["sin_rastro_intermedio", "origen_distinto_a_terminal", "codigo_desconocido", "homonimo_cercano"]
    estado, motivo = [], []
    for _, row in t_r.iterrows():
        k = (row.origen, row.destino)
        m = [n for n in marcas if bool(row[n])]
        if k in excl_dec:
            estado.append("excluida_por_decision"); motivo.append(excl_dec[k])
        elif k in en_inv:
            estado.append("en_investigacion"); motivo.append(en_inv[k])
        elif m:
            estado.append("sospechosa_D3"); motivo.append(", ".join(m))
        elif row.cumple_criterios_cobertura:
            estado.append("candidata")
            motivo.append("cumple criterios de cobertura"
                          + (f"; ALERTA: {row.meses_alerta_filas_cero} meses con ≥ {am['pct_filas_cero_min']} % de filas en 0"
                             if row.meses_alerta_filas_cero else "")
                          + ("; REVISAR ceros" if row.revisar_ceros else ""))
        else:
            fallas = [n for n, f in (("pct_dias_observados", row.pct_dias_observados < cc["pct_dias_observados_min"]),
                                     ("racha_max_faltante", row.racha_max_faltante > cc["hueco_faltante_max_dias"]),
                                     ("prueba_dic2023", row.prueba_dias_observados < cc["dias_prueba_observados_min"])) if f]
            estado.append("cobertura_insuficiente"); motivo.append(", ".join(fallas))
    t_r["estado_candidata"], t_r["motivo"] = estado, motivo
    cand = t_r.estado_candidata == "candidata"
    set_cand = set(zip(t_r.origen[cand], t_r.destino[cand]))
    t_r["par_ida_vuelta_candidato"] = cand & np.array([(d, o) in set_cand for o, d in zip(t_r.origen, t_r.destino)])
    t_r = t_r.sort_values("pasajeros", ascending=False).reset_index(drop=True)
    cand = t_r.estado_candidata == "candidata"          # recalculada tras ordenar (mismo índice que t_r)
    guardar(t_r.round(3), "rutas_cobertura_y_candidatas.csv")
    R["rutas"] = {"rutas_origen_en_ventana": nR, "estado_candidata": t_r.estado_candidata.value_counts().to_dict(),
                  "candidatas_con_par_ida_vuelta_candidato": int(t_r.par_ida_vuelta_candidato.sum()),
                  "cumplen_cobertura_incluyendo_marcadas": int(t_r.cumple_criterios_cobertura.sum()),
                  "contradiccion_fuerte_propuesta": int(t_r.contradiccion_fuerte_propuesta.sum()),
                  "rutas_contradiccion_fuerte_propuesta": [f"{o}->{d}" for o, d in t_r[t_r.contradiccion_fuerte_propuesta][["origen", "destino"]].values],
                  "candidatas_con_alerta_filas_cero": int((cand & (t_r.meses_alerta_filas_cero > 0)).sum()),
                  "candidatas_sin_alerta_con_par_ida_vuelta": int((t_r.par_ida_vuelta_candidato & (t_r.meses_alerta_filas_cero == 0)).sum())}
    t_d3 = t_r[t_r.sin_rastro_intermedio | t_r.homonimo_cercano].copy()
    cols_d3 = ["origen", "municipio_origen", "destino", "municipio_destino", "distancia_km", "terminales_todas_etapa1",
               "despachos_por_dia_observado", "pas_por_despacho", "pct_filas_nocturnas", "pct_filas_basico", "clase_dominante",
               "pct_dias_observados", "primera_fecha_observada", "homonimo_nombre", "homonimo_km_al_origen",
               "alerta_frecuencia_sobre_max_referencia", "alerta_nocturnas_bajo_p5_referencia", "contradiccion_fuerte_propuesta", "pasajeros"]
    guardar(t_d3[cols_d3].round(2), "evidencia_D3_rutas_sospechosas.csv")

    # Panel denso (una fila por ruta-día) para las rutas que cumplen criterios de cobertura, marcadas o no
    claves_r = list(zip(cat["MUNICIPIO_ORIGEN_RUTA"][rutas_od // nD], cat["MUNICIPIO_DESTINO_RUTA"][rutas_od % nD]))
    sel_r = np.flatnonzero(t_r.set_index(["origen", "destino"]).cumple_criterios_cobertura.reindex(claves_r).values)
    obs_val = (est == 0) | (est == 1)
    panel = pd.DataFrame({
        "fecha": np.tile(fechas.strftime("%Y-%m-%d"), len(sel_r)),
        "origen": np.repeat(cat["MUNICIPIO_ORIGEN_RUTA"][rutas_od[sel_r] // nD], nW),
        "destino": np.repeat(cat["MUNICIPIO_DESTINO_RUTA"][rutas_od[sel_r] % nD], nW),
        "estado_dia": ESTADOS[est[sel_r].ravel()],
        # pasajeros solo cuando el día es observado; en los demás estados queda vacío (faltante, no cero)
        "pasajeros": np.where(obs_val[sel_r], Pm[sel_r], np.nan).ravel(),
        "pasajeros_sin_dup": np.where(obs_val[sel_r], Pu[sel_r], np.nan).ravel(),
        "despachos": np.where(obs_val[sel_r], Dm[sel_r], np.nan).ravel(),
        "dia_atipico_calendario": np.tile(dia_atipico, len(sel_r))})
    panel["pasajeros"] = panel.pasajeros.astype("Int64")
    panel["pasajeros_sin_dup"] = panel.pasajeros_sin_dup.astype("Int64")
    panel["despachos"] = panel.despachos.astype("Int64")
    guardar(panel, "series_origen_panel_cobertura.csv.gz", proc, compression="gzip")
    R["panel"] = {"rutas": int(len(sel_r)), "filas": int(len(panel)), "estados": panel.estado_dia.value_counts().to_dict()}

    # ------------------------------------------------------------------ 6. Comparación con y sin duplicados
    print("5. Comparación con y sin duplicados", flush=True)
    tot = pd.DataFrame({"fecha": fechas, "pasajeros": np.nansum(Pm, axis=0).astype(np.int64),
                        "pasajeros_sin_dup": np.nansum(Pu, axis=0).astype(np.int64)})
    tot["pct_reduccion"] = (1 - tot.pasajeros_sin_dup / tot.pasajeros) * 100
    guardar(rn(tot, 3), "duplicados_total_diario_origen.csv")
    c_ok = t_r[t_r.cumple_criterios_cobertura]
    R["D1_sensibilidad"] = {
        "pasajeros_origen": int(tot.pasajeros.sum()), "pasajeros_origen_sin_dup": int(tot.pasajeros_sin_dup.sum()),
        "pct_reduccion_total": float((1 - tot.pasajeros_sin_dup.sum() / tot.pasajeros.sum()) * 100),
        "pct_reduccion_diaria_total": tot.pct_reduccion.describe(percentiles=[.05, .5, .95]).round(3).to_dict(),
        "corr_serie_total_con_vs_sin_dup": float(np.corrcoef(tot.pasajeros, tot.pasajeros_sin_dup)[0, 1]),
        "rutas_cobertura_pct_reduccion": c_ok.pct_reduccion_sin_dup.describe(percentiles=[.05, .25, .5, .75, .95]).round(2).to_dict(),
        "rutas_cobertura_corr_diaria": c_ok.corr_diaria_con_vs_sin_dup.describe(percentiles=[.05, .25, .5]).round(4).to_dict()}

    # ------------------------------------------------------------------ 7. Bogotá -> Sibaté (D6)
    print("6. Investigación Bogotá -> Sibaté (D6)", flush=True)
    o6, d6 = cs["ruta_caso_registro"]["origen"], cs["ruta_caso_registro"]["destino"]
    k_o6, k_d6 = int(np.flatnonzero(cat["MUNICIPIO_ORIGEN_RUTA"] == o6)[0]), int(np.flatnonzero(cat["MUNICIPIO_DESTINO_RUTA"] == d6)[0])
    m6 = np.flatnonzero((ORI == k_o6) & (DES == k_d6) & (TIP == k_or) & (DIA >= 0))
    s6 = pd.DataFrame({"fecha": pd.Timestamp(base) + pd.to_timedelta(DIA[m6], "D"), "terminal": cat["TERMINAL"][TER[m6]],
                       "clase": cat["CLASE_VEHICULO"][CLA[m6]], "nivel": cat["NIVEL_SERVICIO"][NIV[m6]],
                       "hora": cat["HORA_DESPACHO"][HOR[m6]], "P": P[m6], "D": D[m6], "dup_excedente": ~unico[m6]})
    dia6 = s6.groupby("fecha").agg(filas=("P", "size"), pasajeros=("P", "sum"), filas_cero=("P", lambda x: int((x == 0).sum())),
                                   despachos=("D", "sum")).reset_index()
    dia6["dia_cero"] = dia6.pasajeros == 0
    s6 = s6.merge(dia6[["fecha", "dia_cero"]], on="fecha")
    mes6 = dia6.groupby(dia6.fecha.dt.to_period("M")).agg(dias_con_registro=("fecha", "size"), dias_suma_cero=("dia_cero", "sum"),
                                                          filas=("filas", "sum"), filas_cero=("filas_cero", "sum"),
                                                          pasajeros=("pasajeros", "sum")).reset_index(names="mes")
    mes6["mes"] = mes6.mes.astype(str)
    mes6["pct_filas_cero"] = mes6.filas_cero / mes6.filas * 100
    guardar(dia6, "sibate_diario.csv")
    guardar(mes6.round(2), "sibate_mensual.csv")
    # Rachas de días con suma cero (sobre el calendario de días con registro)
    full6 = pd.Series(False, index=pd.date_range(dia6.fecha.min(), dia6.fecha.max()))
    full6[dia6.fecha[dia6.dia_cero]] = True
    rr = [(full6.index[i].date(), full6.index[f - 1].date(), f - i) for i, f in rachas(full6.values)]
    t_rr6 = pd.DataFrame(rr, columns=["inicio", "fin", "dias"]).sort_values("dias", ascending=False)
    guardar(t_rr6, "sibate_rachas_dias_cero.csv")
    comp6 = []
    for etiqueta, g in s6.groupby("dia_cero"):
        comp6.append({"tipo_de_dia": "suma_cero" if etiqueta else "con_pasajeros", "dias": g.fecha.nunique(), "filas": len(g),
                      "filas_por_dia": len(g) / g.fecha.nunique(), "pct_filas_duplicadas_excedentes": g.dup_excedente.mean() * 100,
                      "terminales": ", ".join(sorted(g.terminal.unique())),
                      "clases": "; ".join(f"{k}:{v}" for k, v in g.clase.value_counts().items()),
                      "niveles": "; ".join(f"{k}:{v}" for k, v in g.nivel.value_counts().items()),
                      "horas_mas_frecuentes": "; ".join(f"{k}:{v}" for k, v in g.hora.value_counts().head(5).items())})
    t_comp6 = pd.DataFrame(comp6)
    guardar(t_comp6, "sibate_comparacion_dias.csv")
    # Estado del dataset (Etapa 1) en los días con suma cero: ¿la captura general era normal?
    cob_idx = cob.set_index("fecha")
    est_cero = cob_idx.loc[dia6.fecha[dia6.dia_cero], "estado"].value_counts().to_dict()
    # ¿Qué pasa con el resto de rutas de la misma terminal en esos días?
    term6 = s6.terminal.mode().iloc[0]
    k_t6 = int(np.flatnonzero(cat["TERMINAL"] == term6)[0])
    m_t6 = (TER == k_t6) & (TIP == k_or) & (DIA >= 0) & ~((ORI == k_o6) & (DES == k_d6))
    otros = pd.DataFrame({"dia": DIA[m_t6], "P": P[m_t6]}).groupby("dia").P.agg(["size", "sum"])
    otros.index = pd.Timestamp(base) + pd.to_timedelta(otros.index, "D")
    dz = dia6.fecha[dia6.dia_cero]
    dp = dia6.fecha[~dia6.dia_cero]
    R["D6_sibate"] = {
        "filas_origen": int(len(s6)), "dias_con_registro": int(len(dia6)), "dias_suma_cero": int(dia6.dia_cero.sum()),
        "primera_fecha": str(dia6.fecha.min().date()), "ultima_fecha": str(dia6.fecha.max().date()),
        "racha_cero_mas_larga": {k: str(v) for k, v in t_rr6.iloc[0].items()} if len(t_rr6) else None,
        "estado_dataset_en_dias_cero": est_cero, "terminal_principal": term6,
        "otras_rutas_misma_terminal_pas_medio_dias_cero": float(otros.loc[otros.index.isin(dz), "sum"].mean()),
        "otras_rutas_misma_terminal_pas_medio_dias_con_pasajeros": float(otros.loc[otros.index.isin(dp), "sum"].mean()),
        "pct_filas_cero_total": float((s6.P == 0).mean() * 100)}

    # ------------------------------------------------------------------ 8. Periodo de prueba (D7)
    print("7. Validación del periodo de prueba (D7)", flush=True)
    t_pr = cobw.iloc[p0:p1 + 1][["fecha", "dia_semana", "estado", "filas", "ratio_filas", "terminales_activas", "mediana_movil_terminales", "pasajeros"]]
    guardar(rn(t_pr, 3), "prueba_dic2023_cobertura_diaria.csv")
    dist_pr = t_r.groupby("estado_candidata").prueba_dias_observados.describe()[["count", "min", "50%", "max"]].reset_index()
    R["D7_prueba"] = {"inicio": cs["prueba_temporada_alta"][0], "fin": cs["prueba_temporada_alta"][1], "dias": p1 - p0 + 1,
                      "estados_dia": t_pr.estado.value_counts().to_dict(), "terminales_activas_min": int(t_pr.terminales_activas.min()),
                      "dias_incompletos": int(t_pr.estado.isin(ESTADOS_DIA_INCOMPLETO).sum()),
                      "rutas_con_30_de_30_dias_observados": int((t_r.prueba_dias_observados == p1 - p0 + 1).sum()),
                      "origen_del_pronostico": str((pd.Timestamp(cs["prueba_temporada_alta"][0]) - pd.Timedelta(days=1)).date())}

    # ------------------------------------------------------------------ Reporte
    vis = ["origen", "municipio_origen", "destino", "municipio_destino", "distancia_km", "pasajeros_dia_media", "pct_dias_observados",
           "dias_cero_observado", "racha_max_faltante", "prueba_dias_observados", "inverso_existe", "par_ida_vuelta_candidato",
           "pct_reduccion_sin_dup", "estado_candidata", "motivo"]
    rep += ["## 0. Ventana, fechas excluidas (D2) y agregación", "", f"- Ventana: {R['ventana']}", f"- D2: {R['D2_fechas_excluidas']}",
            f"- Agregación: {R['agregacion']}", "",
            "## 1. Rutas por estado de candidatura (no es una selección)", "", f"- {R['rutas']}", "",
            md(t_r.estado_candidata.value_counts().rename_axis("estado").reset_index(name="rutas")), "",
            "Candidatas (ordenadas por pasajeros):", "", md(t_r[cand][vis].round(2), 60), "",
            "Rutas que cumplen cobertura pero están marcadas (sospechosas, en investigación o excluidas):", "",
            md(t_r[t_r.cumple_criterios_cobertura & ~cand][vis].round(2), 40), "",
            "## 2. Evidencia D3", "", f"Referencia (rutas largas con 2+ terminales): {q}", "",
            md(t_d3[cols_d3].round(1), 40), "",
            "## 3. Sensibilidad a duplicados (D1)", "", f"{R['D1_sensibilidad']}", "",
            "## 4. Bogotá → Sibaté (D6)", "", f"{R['D6_sibate']}", "", "Mensual:", "", md(mes6.round(1)), "",
            "Rachas de días con suma cero (top 15):", "", md(t_rr6.head(15)), "", "Comparación de días:", "", md(t_comp6.round(2)), "",
            "## 5. Periodo de prueba (D7)", "", f"{R['D7_prueba']}", "", md(rn(t_pr, 2)), "",
            "Días de prueba observados por estado de candidatura:", "", md(dist_pr.round(1)), ""]
    R["segundos"] = round(time.time() - t0, 1)
    guardar_json(R, out / "resumen_series.json")
    (out / "reporte_series.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"Series terminadas en {time.time() - t0:.0f} s. Salidas en {out} y {proc}")
