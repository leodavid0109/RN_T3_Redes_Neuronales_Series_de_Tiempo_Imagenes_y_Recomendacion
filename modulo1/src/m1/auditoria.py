"""Auditoría de calidad de datos del Módulo 1 (Etapa 1, paso 2).

Trabaja sobre los arreglos codificados que produce lectura.py (una posición por fila del CSV),
así que NO vuelve a leer los 5 GB ni modifica el CSV original. Tampoco elimina, corrige ni
imputa nada: solo cuenta, clasifica y documenta.

Secciones (mismo orden que el informe):
  1 inspección   2 numéricas   3 duplicados   4 fechas y horas   5 geografía/DIVIPOLA
  6 tipo de despacho   7 rutas   8 cobertura temporal

Salidas: tablas CSV pequeñas y resumen JSON en resultados/auditoria/, más un informe
generado automáticamente (reporte_auditoria.md) con todas las cifras.
"""
from __future__ import annotations

import re
import time
import unicodedata
from datetime import date, timedelta

import numpy as np
import pandas as pd

from .base import clave_fila_completa, clave_mixta, haversine_km, interpretar_fechas
from .lectura import CATEGORICAS, COLUMNAS, SIN_VALOR, cargar
from .utils import entorno, guardar_json, resolve

RE_HORA = re.compile(r"^([01]\d|2[0-3])$")
RE_CODIGO = re.compile(r"^\d{5}$")
TIPOS_VALIDOS = {"ORIGEN", "TRANSITO"}
PERCENTILES = [1, 5, 10, 25, 50, 75, 90, 95, 99, 99.9, 99.99]
DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


# ----------------------------------------------------------------------------- utilidades
def md(df: pd.DataFrame, max_filas: int | None = None) -> str:
    """Tabla Markdown sin dependencias externas (pandas.to_markdown requiere 'tabulate')."""
    if max_filas is not None:
        df = df.head(max_filas)
    cols = [str(c) for c in df.columns]

    def fmt(v):
        if isinstance(v, (bool, np.bool_)):          # antes que int: bool es subclase de int
            return "sí" if v else "no"
        if isinstance(v, float):
            return "" if np.isnan(v) else (f"{v:,.0f}" if abs(v) >= 10000 else f"{v:.4g}")
        if isinstance(v, (int, np.integer)):
            return f"{v:,}" if abs(v) >= 10000 else str(v)   # sin separador en años (2023)
        if isinstance(v, pd.Timestamp):
            return v.strftime("%Y-%m-%d")
        return str(v)
    filas = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    filas += ["| " + " | ".join(fmt(v) for v in fila) + " |" for fila in df.itertuples(index=False)]
    return "\n".join(filas)


def normalizar(txt: str) -> str:
    """Mayúsculas sin tildes, para comparar nombres de terminales con nombres DIVIPOLA."""
    t = unicodedata.normalize("NFKD", txt)
    return "".join(ch for ch in t if not unicodedata.combining(ch)).upper().strip()


def stats_desde_frecuencias(valores: np.ndarray, conteos: np.ndarray) -> dict:
    """Estadísticas EXACTAS a partir de la tabla de frecuencias de una variable entera."""
    n = conteos.sum()
    media = (valores * conteos).sum() / n
    var = (conteos * (valores - media) ** 2).sum() / n
    acum = np.cumsum(conteos) / n
    # Percentil p = menor valor cuya frecuencia acumulada alcanza p (definición "inferior")
    pct = {f"p{p:g}": int(valores[np.searchsorted(acum, p / 100)]) for p in PERCENTILES}
    q1, q3 = pct["p25"], pct["p75"]
    return {"n": int(n), "min": int(valores.min()), "max": int(valores.max()), "media": float(media),
            "desv_estandar": float(np.sqrt(var)), "mediana": pct["p50"], **pct,
            "ceros": int(conteos[valores == 0].sum()), "negativos": int(conteos[valores < 0].sum()),
            "valla_iqr_1.5": q3 + 1.5 * (q3 - q1), "valla_iqr_3": q3 + 3 * (q3 - q1),
            "sobre_valla_1.5": int(conteos[valores > q3 + 1.5 * (q3 - q1)].sum()),
            "sobre_valla_3": int(conteos[valores > q3 + 3 * (q3 - q1)].sum())}


def tramos(dias: np.ndarray, hueco: int) -> tuple[int, int]:
    """Número de tramos continuos y hueco máximo (días) en una lista ordenada de días con registro."""
    if len(dias) < 2:
        return len(dias), 0
    d = np.diff(dias)
    return int((d > hueco).sum() + 1), int(d.max() - 1)


# ----------------------------------------------------------------------------- principal
def ejecutar(cfg: dict) -> None:
    t0 = time.time()
    ca = cfg["auditoria"]
    out = resolve(ca["salida_dir"])
    out.mkdir(parents=True, exist_ok=True)
    A, meta = cargar(cfg)
    cat = {c: np.array(meta["catalogos"][c], dtype=object) for c in CATEGORICAS}
    N = len(A["PASAJEROS"])
    R = {"entorno": entorno(), "filas": N}          # resumen JSON
    rep = ["# Reporte de auditoría generado automáticamente (Etapa 1)", "",
           f"Generado por `python run.py auditoria`. Fuente: `{meta['fuente']}`. "
           "Todas las cifras de este archivo se recalculan en cada ejecución.", ""]

    def guardar(df: pd.DataFrame, nombre: str):
        df.to_csv(out / nombre, index=False, encoding="utf-8")

    # Atajos a las columnas codificadas
    TER, CLA, NIV = A["TERMINAL"], A["CLASE_VEHICULO"], A["NIVEL_SERVICIO"]
    ORI, DES, FEC = A["MUNICIPIO_ORIGEN_RUTA"], A["MUNICIPIO_DESTINO_RUTA"], A["FECHA_DESPACHO"]
    HOR, TIP = A["HORA_DESPACHO"], A["TIPO_DESPACHO"]
    D, P = A["DESPACHOS"].astype(np.int32), A["PASAJEROS"].astype(np.int32)
    # Las sumas y razones de abajo asumen que todo DESPACHOS/PASAJEROS es un entero válido y no negativo.
    # Si no fuera así, se detiene con un mensaje explícito en lugar de calcular cifras contaminadas.
    invalidos = {c: int((A[c] == SIN_VALOR).sum()) for c in ("DESPACHOS", "PASAJEROS")}
    negativos = {"DESPACHOS": int((D < 0).sum() - invalidos["DESPACHOS"]), "PASAJEROS": int((P < 0).sum() - invalidos["PASAJEROS"])}
    if any(invalidos.values()) or any(negativos.values()):
        raise ValueError(f"Hay valores no interpretables {invalidos} o negativos {negativos}: ver no_enteros en "
                         "auditoria_catalogos.json y decidir su tratamiento antes de continuar.")
    nT, nO, nD = len(cat["TERMINAL"]), len(cat["MUNICIPIO_ORIGEN_RUTA"]), len(cat["MUNICIPIO_DESTINO_RUTA"])

    # ================================================================== 1. Inspección
    print("1. Inspección", flush=True)
    recomendados = {
        "TERMINAL": "category (52 valores de texto)", "CLASE_VEHICULO": "category",
        "NIVEL_SERVICIO": "category", "MUNICIPIO_ORIGEN_RUTA": "str de 5 caracteres o category (conserva ceros iniciales)",
        "MUNICIPIO_DESTINO_RUTA": "str de 5 caracteres o category (conserva ceros iniciales)",
        "FECHA_DESPACHO": "datetime64 (fecha) tras validar el formato", "HORA_DESPACHO": "int8 (0–23) tras validar",
        "TIPO_DESPACHO": "category", "DESPACHOS": "int16", "PASAJEROS": "int16"}
    filas_col = []
    for c in COLUMNAS:
        unicos = len(cat[c]) if c in cat else int(len(np.unique(A[c])))
        filas_col.append({"columna": c, "tipo_inferido_por_pandas": meta["tipos_inferidos_por_pandas"][c],
                          "tipo_recomendado": recomendados[c], "faltantes": meta["faltantes"][c],
                          "espacios_extremos": meta["espacios_extremos"][c], "valores_unicos": unicos,
                          "ejemplo": meta["ejemplos"][0][c]})
    t_col = pd.DataFrame(filas_col)
    guardar(t_col, "01_columnas.csv")
    mem = meta["memoria_bytes_por_fila"]
    R["inspeccion"] = {"columnas": len(COLUMNAS), "saltos_de_linea": meta["saltos_de_linea"],
                       "filas_leidas": meta["filas_leidas"], "lineas_malformadas": len(meta["lineas_malformadas"]),
                       "no_enteros": meta["no_enteros"],
                       "memoria_gb_texto": mem["texto"] * N / 1e9, "memoria_gb_tipos_recomendados": mem["tipos_recomendados"] * N / 1e9,
                       "memoria_gb_arreglos_codificados": sum(a.nbytes for a in A.values()) / 1e9}
    rep += ["## 1. Inspección", "",
            f"- Filas leídas: **{N:,}**; columnas: **{len(COLUMNAS)}**; saltos de línea en el archivo: {meta['saltos_de_linea']:,} "
            f"(filas + encabezado = {N + 1:,}).",
            f"- Líneas malformadas (número de campos incorrecto): {len(meta['lineas_malformadas'])}.",
            f"- Valores numéricos no interpretables como entero: DESPACHOS {sum(meta['no_enteros']['DESPACHOS'].values())}, "
            f"PASAJEROS {sum(meta['no_enteros']['PASAJEROS'].values())}.",
            f"- Memoria estimada del dataset completo en pandas: como texto ≈ {R['inspeccion']['memoria_gb_texto']:.1f} GB; "
            f"con tipos recomendados ≈ {R['inspeccion']['memoria_gb_tipos_recomendados']:.2f} GB; "
            f"arreglos codificados de esta auditoría = {R['inspeccion']['memoria_gb_arreglos_codificados']:.2f} GB.", "",
            md(t_col), "", "Ejemplos (primeras 5 filas del CSV):", "", md(pd.DataFrame(meta["ejemplos"])), ""]

    # ================================================================== 2. Numéricas
    print("2. Variables numéricas", flush=True)
    est, extremos = {}, []
    for nombre, x in (("DESPACHOS", D), ("PASAJEROS", P)):
        validos = x[x != SIN_VALOR]
        v, c = np.unique(validos, return_counts=True)
        est[nombre] = stats_desde_frecuencias(v.astype(np.int64), c)
        guardar(pd.DataFrame({"valor": v, "filas": c}), f"02_frecuencias_{nombre.lower()}.csv")
    t_est = pd.DataFrame(est).T.infer_objects().reset_index(names="variable")
    guardar(t_est, "02_estadisticas_numericas.csv")
    # Pasajeros por despacho según clase de vehículo: un valor extremo se juzga dentro de su clase
    ratio = P / np.maximum(D, 1)
    por_clase = []
    for k, nombre in enumerate(cat["CLASE_VEHICULO"]):
        m = CLA == k
        r = ratio[m]
        p999 = float(np.quantile(r, 0.999))
        por_clase.append({"clase": nombre, "filas": int(m.sum()), "pasajeros": int(P[m].sum()), "despachos": int(D[m].sum()),
                          "pas_por_despacho": P[m].sum() / D[m].sum(), "pct_filas_cero": (P[m] == 0).mean() * 100,
                          "p50_pas_desp": float(np.median(r)), "p99_pas_desp": float(np.quantile(r, 0.99)),
                          "p99.9_pas_desp": p999, "max_pas_desp": float(r.max()),
                          "filas_sobre_p99.9_clase": int((r > p999).sum())})
    t_clase = pd.DataFrame(por_clase).sort_values("filas", ascending=False)
    guardar(t_clase, "02_pasajeros_por_clase.csv")
    # 30 filas con más pasajeros por despacho, decodificadas para inspección manual
    idx = np.argsort(-ratio, kind="stable")[:30]
    t_ext = pd.DataFrame({c: (cat[c][A[c][idx]] if c in cat else A[c][idx]) for c in COLUMNAS})
    t_ext["pas_por_despacho"] = ratio[idx]
    guardar(t_ext, "02_extremos_pasajeros_por_despacho.csv")
    t_nivel = pd.DataFrame([{"nivel": n, "filas": int((NIV == k).sum()), "pas_por_despacho": P[NIV == k].sum() / D[NIV == k].sum()}
                            for k, n in enumerate(cat["NIVEL_SERVICIO"])])
    R["numericas"] = est
    rep += ["## 2. Estadísticas descriptivas", "", "Estadísticas exactas (calculadas desde la tabla de frecuencias completa):", "",
            md(t_est.round(3)), "", "Por clase de vehículo (pasajeros por despacho = PASAJEROS / DESPACHOS de cada fila):", "",
            md(t_clase.round(2)), "", "Por nivel de servicio:", "", md(t_nivel.round(2)), "",
            "Filas con más pasajeros por despacho (top 10; las 30 están en `02_extremos_pasajeros_por_despacho.csv`):", "",
            md(t_ext.head(10)), ""]

    # ================================================================== 4a. Fechas (se necesitan antes que duplicados)
    print("4. Fechas y horas", flush=True)
    f_min, f_desc = date.fromisoformat(ca["fecha_min_plausible"]), date.fromisoformat(ca["fecha_descarga"])
    filas_fecha = np.bincount(FEC, minlength=len(cat["FECHA_DESPACHO"]))
    t_f, base, ndias, dia_de_codigo = interpretar_fechas(cat["FECHA_DESPACHO"], filas_fecha, f_min, f_desc)
    validas = t_f[t_f.estado == "valida"]
    DIA = dia_de_codigo[FEC]                      # día (0..ndias-1) de cada fila; -1 si la fecha no es válida
    fechas = pd.date_range(base, periods=ndias, freq="D")
    ok_fecha = DIA >= 0

    # ================================================================== 3. Duplicados
    print("3. Duplicados", flush=True)
    clave, cards = clave_fila_completa(A, cat)
    cols_todas = [TER, CLA, NIV, ORI, DES, FEC, HOR, TIP]     # las 8 primeras columnas de la clave (se usan en K1)
    # Sin return_inverse: el arreglo inverso ocuparía 8 bytes × 49 M filas y no es necesario.
    # u = claves únicas ordenadas, primero = índice de la primera fila de cada grupo, cnt = filas por grupo.
    u, primero, cnt = np.unique(clave, return_index=True, return_counts=True)
    del clave
    exced = cnt - 1                                # filas "extra" de cada grupo de filas idénticas
    n_exc = int(exced.sum())
    R["duplicados"] = {"filas_unicas": int(len(u)), "filas_excedentes": n_exc, "pct_excedentes": n_exc / N * 100,
                       "grupos_con_repeticion": int((cnt > 1).sum()), "filas_en_grupos_repetidos": int(cnt[cnt > 1].sum()),
                       "max_repeticiones": int(cnt.max()),
                       "pasajeros_en_filas_excedentes": int((P[primero] * exced).sum()), "pasajeros_totales": int(P.sum()),
                       "despachos_en_filas_excedentes": int((D[primero] * exced).sum()), "despachos_totales": int(D.sum())}
    t_tam = pd.DataFrame({"tamano_grupo": np.arange(1, cnt.max() + 1)})
    t_tam["grupos"] = np.bincount(cnt)[1:]
    t_tam = t_tam[t_tam.grupos > 0]
    guardar(t_tam, "03_tamano_grupos_duplicados.csv")

    def tasa_por(attr_fila: np.ndarray, etiquetas, nombre: str, minimo_filas: int = 0) -> pd.DataFrame:
        """Filas y filas excedentes por categoría. Todas las filas de un grupo idéntico comparten categoría."""
        k = int(attr_fila.max()) + 1
        filas = np.bincount(attr_fila, minlength=k)
        exc = np.bincount(attr_fila[primero], weights=exced, minlength=k)
        df = pd.DataFrame({nombre: etiquetas[:k] if etiquetas is not None else np.arange(k), "filas": filas, "excedentes": exc.astype(np.int64)})
        df["pct_excedentes"] = df.excedentes / df.filas.clip(lower=1) * 100
        return df[df.filas > minimo_filas]
    mes_fila = np.where(ok_fecha, (fechas.year.values[np.clip(DIA, 0, None)] - 2000) * 12 + fechas.month.values[np.clip(DIA, 0, None)] - 1, 0)
    t_dup = {
        "terminal": tasa_por(TER, cat["TERMINAL"], "terminal").sort_values("pct_excedentes"),
        "clase": tasa_por(CLA, cat["CLASE_VEHICULO"], "clase"),
        "tipo": tasa_por(TIP, cat["TIPO_DESPACHO"], "tipo"),
        "hora": tasa_por(HOR, cat["HORA_DESPACHO"], "hora").sort_values("hora"),
        # PASAJEROS agrupado 0, 1, ..., 40 y "41 o más" (no hay negativos: se verificó arriba)
        "pasajeros": tasa_por(np.clip(P, 0, 41), None, "pasajeros_41=41omas"),
    }
    tm = tasa_por(mes_fila, None, "mes", minimo_filas=1000)
    tm["mes"] = [f"{2000 + m // 12}-{m % 12 + 1:02d}" for m in tm.mes]
    t_dup["mes"] = tm
    for k, df in t_dup.items():
        guardar(df, f"03_duplicados_por_{k}.csv")
    R["duplicados"]["pct_excedentes_si_pasajeros_0"] = float(t_dup["pasajeros"].iloc[0].pct_excedentes)
    R["duplicados"]["pct_excedentes_si_pasajeros_mayor_0"] = float(t_dup["pasajeros"].iloc[1:].excedentes.sum() / t_dup["pasajeros"].iloc[1:].filas.sum() * 100)
    # Grupos más repetidos, decodificados
    top = np.argsort(-cnt, kind="stable")[:15]
    t_top = pd.DataFrame({c: (cat[c][A[c][primero[top]]] if c in cat else A[c][primero[top]]) for c in COLUMNAS})
    t_top.insert(0, "repeticiones", cnt[top])
    guardar(t_top, "03_grupos_mas_repetidos.csv")

    # Subconjuntos de columnas: ¿qué pasa si se ignoran algunas columnas?
    sub = {}
    # K1: misma terminal, clase, nivel, ruta, fecha, hora y tipo (sin DESPACHOS ni PASAJEROS).
    # Como DESPACHOS y PASAJEROS son los dos últimos "dígitos" de la clave en base mixta, la clave K1 de cada
    # grupo idéntico es u // (cardD × cardP). Así se trabaja con ~40 M claves únicas y no con 49 M filas.
    k1_de_grupo = u // np.uint64(cards[8] * cards[9])            # ordenado, porque u está ordenado
    uk1, ini_k1, distintas = np.unique(k1_de_grupo, return_index=True, return_counts=True)  # distintas = filas distintas por K1
    ck1 = np.add.reduceat(cnt, ini_k1)                           # filas totales por grupo K1
    multi = ck1 > 1
    sub["sin_despachos_ni_pasajeros"] = {
        "grupos": int(len(uk1)), "grupos_con_2_o_mas_filas": int(multi.sum()), "filas_en_esos_grupos": int(ck1[multi].sum()),
        "grupos_multi_todas_identicas": int((multi & (distintas == 1)).sum()),
        "grupos_multi_con_pasajeros_distintos": int((multi & (distintas > 1)).sum())}
    # ¿Los duplicados exactos aparecen junto a otras filas distintas en la misma terminal-ruta-fecha-hora-clase?
    rep_mask = cnt > 1
    distintas_de_grupo = np.repeat(distintas, distintas)         # cada grupo idéntico recibe el valor de su K1
    sub["sin_despachos_ni_pasajeros"]["grupos_duplicados_que_conviven_con_filas_distintas"] = int((distintas_de_grupo[rep_mask] > 1).sum())
    sub["sin_despachos_ni_pasajeros"]["grupos_duplicados_totales"] = int(rep_mask.sum())
    del k1_de_grupo, uk1, ini_k1, distintas, ck1, distintas_de_grupo, u
    # K2: terminal, ruta, fecha y hora (ignora clase, nivel, tipo, despachos, pasajeros)
    ck2 = np.unique(clave_mixta([TER, ORI, DES, FEC, HOR], [nT, nO, nD, len(cat["FECHA_DESPACHO"]), len(cat["HORA_DESPACHO"])]),
                    return_counts=True)[1]
    sub["terminal_ruta_fecha_hora"] = {"grupos": int(len(ck2)), "filas_excedentes": int((ck2 - 1).sum()),
                                       "max_filas_en_un_grupo": int(ck2.max())}
    R["duplicados"]["subconjuntos"] = sub
    # Prueba de "carga repetida": si un día de una terminal se hubiera cargado dos veces, TODAS sus filas
    # tendrían un gemelo exacto (todos los grupos con tamaño par). Se cuentan las terminal-días así.
    g_ok = ok_fecha[primero]
    td = TER[primero[g_ok]].astype(np.int64) * ndias + DIA[primero[g_ok]]
    filas_td = np.bincount(td, weights=cnt[g_ok], minlength=nT * ndias)
    exc_td = np.bincount(td, weights=exced[g_ok], minlength=nT * ndias)
    impares_td = np.bincount(td, weights=(cnt[g_ok] % 2 == 1), minlength=nT * ndias)
    activos = filas_td >= 20
    frac = exc_td[activos] / filas_td[activos]
    R["duplicados"]["prueba_carga_repetida"] = {
        "terminal_dias_con_20_o_mas_filas": int(activos.sum()),
        "terminal_dias_con_todas_las_filas_duplicadas_en_pares": int((activos & (impares_td == 0)).sum()),
        "terminal_dias_con_50pct_o_mas_excedentes": int((frac >= 0.5).sum()),
        "percentiles_pct_excedentes_por_terminal_dia": {f"p{q}": float(np.percentile(frac, q) * 100) for q in (5, 25, 50, 75, 95, 99)}}
    rd = R["duplicados"]
    rep += ["## 3. Duplicados", "",
            f"- Filas excedentes (idénticas a otra en las 10 columnas): **{rd['filas_excedentes']:,} ({rd['pct_excedentes']:.2f} %)**, "
            f"en {rd['grupos_con_repeticion']:,} grupos; máximo {rd['max_repeticiones']} filas idénticas.",
            f"- Pasajeros en filas excedentes: {rd['pasajeros_en_filas_excedentes']:,} de {rd['pasajeros_totales']:,} "
            f"({rd['pasajeros_en_filas_excedentes'] / rd['pasajeros_totales'] * 100:.2f} %). Despachos: {rd['despachos_en_filas_excedentes']:,} de {rd['despachos_totales']:,}.",
            f"- % excedentes cuando PASAJEROS = 0: {rd['pct_excedentes_si_pasajeros_0']:.2f} %; cuando PASAJEROS > 0: {rd['pct_excedentes_si_pasajeros_mayor_0']:.2f} %.",
            f"- Subconjunto sin DESPACHOS ni PASAJEROS: {sub['sin_despachos_ni_pasajeros']}",
            f"- Subconjunto terminal-ruta-fecha-hora: {sub['terminal_ruta_fecha_hora']}",
            f"- Prueba de carga repetida: {rd['prueba_carga_repetida']}", "",
            "Tamaño de los grupos de filas idénticas:", "", md(t_tam.head(15)), "",
            "Por terminal (menor a mayor):", "", md(t_dup["terminal"].round(2)), "",
            "Por mes (meses con más de 1.000 filas):", "", md(t_dup["mes"].round(2)), "",
            "Por pasajeros de la fila:", "", md(t_dup["pasajeros"].round(2)), "",
            "Por clase:", "", md(t_dup["clase"].round(2)), "", "Por hora:", "", md(t_dup["hora"].round(2)), "",
            "Grupos más repetidos:", "", md(t_top), ""]

    # ================================================================== 4b. Fechas y horas: análisis
    res_f = t_f.groupby("estado")[["filas"]].agg(["count", "sum"])
    res_f.columns = ["textos_distintos", "filas"]
    res_f = res_f.reset_index()
    anom = t_f[t_f.estado != "valida"]
    filas_anom = []
    for txt in anom.texto:
        k = int(np.where(cat["FECHA_DESPACHO"] == txt)[0][0])
        for i in np.where(FEC == k)[0][:20]:
            filas_anom.append({c: (cat[c][A[c][i]] if c in cat else int(A[c][i])) for c in COLUMNAS})
    t_anom = pd.DataFrame(filas_anom)
    guardar(t_anom, "04_filas_fecha_no_valida.csv")
    # Serie diaria de captura: filas, pasajeros, despachos y terminales que reportan
    filas_d = np.bincount(DIA[ok_fecha], minlength=ndias)
    pas_d = np.bincount(DIA[ok_fecha], weights=P[ok_fecha], minlength=ndias)
    des_d = np.bincount(DIA[ok_fecha], weights=D[ok_fecha], minlength=ndias)
    td_all = TER[ok_fecha].astype(np.int64) * ndias + DIA[ok_fecha]
    pres_td = (np.bincount(td_all, minlength=nT * ndias) > 0).reshape(nT, ndias)   # terminal reportó ese día
    term_d = pres_td.sum(axis=0)
    # Perfil horario del día: fracción de filas desde las 18 h. Un día cortado en la carga pierde
    # sobre todo las horas finales; un festivo con poca demanda conserva su perfil horario.
    hora_num = np.array([int(h) for h in cat["HORA_DESPACHO"]])[HOR]
    tarde_d = np.bincount(DIA[ok_fecha], weights=(hora_num[ok_fecha] >= 18), minlength=ndias)
    w = ca["mediana_movil_dias"]
    s_filas = pd.Series(filas_d.astype(float), index=fechas)
    con_reg = s_filas > 0

    def mediana_movil(serie):
        """Mediana móvil centrada calculada solo con los días que tienen registros."""
        return pd.Series(serie, index=fechas, dtype=float).where(con_reg).rolling(w, center=True, min_periods=w // 3).median().values
    cob = pd.DataFrame({"fecha": fechas, "dia_semana": [DIAS_SEMANA[d] for d in fechas.dayofweek], "filas": filas_d,
                        "pasajeros": pas_d.astype(np.int64), "despachos": des_d.astype(np.int64), "terminales_activas": term_d,
                        "pct_filas_desde_18h": np.where(filas_d > 0, tarde_d / np.maximum(filas_d, 1) * 100, np.nan)})
    cob["mediana_movil_filas"] = mediana_movil(filas_d)
    cob["mediana_movil_terminales"] = mediana_movil(term_d)
    cob["mediana_movil_pct_18h"] = mediana_movil(cob.pct_filas_desde_18h.values)
    cob["ratio_filas"] = cob.filas / cob.mediana_movil_filas
    bajo = cob.ratio_filas < ca["umbral_dia_incompleto"]
    faltan_term = cob.terminales_activas < ca["umbral_terminales_activas"] * cob.mediana_movil_terminales
    sin_tarde = cob.pct_filas_desde_18h < 0.5 * cob.mediana_movil_pct_18h
    # Un periodo de captura muy baja (p. ej. 2024) tiene mediana móvil baja y parecería "normal":
    # se marca comparando con la mediana global de los días con registros.
    global_med = float(np.median(filas_d[filas_d > 0]))
    cob["estado"] = np.select(
        [cob.filas == 0, cob.filas < 0.1 * global_med,
         bajo & (faltan_term | sin_tarde),     # volumen bajo + evidencia de captura parcial
         bajo,                                 # volumen bajo sin evidencia de captura parcial (¿festivo? ¿evento?)
         faltan_term],                         # volumen normal pero faltan terminales
        ["sin_registros", "captura_muy_baja", "incompleto_captura", "atipico_bajo", "terminales_faltantes"], "normal")
    guardar(cob, "08_cobertura_diaria.csv")
    # Rachas consecutivas de días no normales
    est_arr = cob.estado.values
    rachas, i = [], 0
    while i < ndias:
        if est_arr[i] != "normal":
            j = i
            while j + 1 < ndias and est_arr[j + 1] != "normal":
                j += 1
            rachas.append({"inicio": fechas[i].date(), "fin": fechas[j].date(), "dias": j - i + 1,
                           "estados": ", ".join(f"{k}:{v}" for k, v in pd.Series(est_arr[i:j + 1]).value_counts().items()),
                           "filas": int(filas_d[i:j + 1].sum())})
            i = j + 1
        else:
            i += 1
    t_rachas = pd.DataFrame(rachas)
    guardar(t_rachas, "08_periodos_no_normales.csv")
    por_anio = cob.groupby(cob.fecha.dt.year).agg(dias_calendario=("fecha", "size"), dias_con_registros=("filas", lambda x: int((x > 0).sum())),
                                                  dias_normales=("estado", lambda x: int((x == "normal").sum())),
                                                  filas=("filas", "sum"), pasajeros=("pasajeros", "sum")).reset_index(names="anio")
    por_mes = cob.groupby(cob.fecha.dt.to_period("M")).agg(dias_calendario=("fecha", "size"), dias_con_registros=("filas", lambda x: int((x > 0).sum())),
                                                          dias_normales=("estado", lambda x: int((x == "normal").sum())),
                                                          filas=("filas", "sum"), pasajeros=("pasajeros", "sum"),
                                                          pasajeros_dia_mediana=("pasajeros", "median"),
                                                          terminales_max=("terminales_activas", "max")).reset_index(names="mes")
    por_mes["mes"] = por_mes.mes.astype(str)
    guardar(por_anio, "04_registros_por_anio.csv")
    guardar(por_mes, "04_registros_por_mes.csv")
    normales = cob[cob.estado == "normal"]
    por_dsem = normales.groupby(normales.fecha.dt.dayofweek).agg(dias=("fecha", "size"), filas_media=("filas", "mean"),
                                                                pasajeros_media=("pasajeros", "mean")).reset_index(names="dia")
    por_dsem["dia"] = [DIAS_SEMANA[d] for d in por_dsem.dia]
    cob_dm = cob[cob.filas > 0]
    por_dmes = cob_dm.groupby(cob_dm.fecha.dt.day).agg(dias=("fecha", "size"), ratio_filas_mediana=("ratio_filas", "median"),
                                                       dias_incompleto_captura=("estado", lambda x: int((x == "incompleto_captura").sum())),
                                                       dias_atipico_bajo=("estado", lambda x: int((x == "atipico_bajo").sum()))).reset_index(names="dia_del_mes")
    # Días de baja actividad, con su evidencia, para revisión manual (festivos frente a cortes de carga)
    dias_bajos = cob[cob.estado.isin(["incompleto_captura", "atipico_bajo", "terminales_faltantes"])][
        ["fecha", "dia_semana", "estado", "filas", "ratio_filas", "terminales_activas", "mediana_movil_terminales",
         "pct_filas_desde_18h", "mediana_movil_pct_18h", "pasajeros"]]
    guardar(dias_bajos, "08_dias_baja_actividad.csv")
    guardar(por_dsem, "04_por_dia_semana_dias_normales.csv")
    guardar(por_dmes, "04_por_dia_del_mes.csv")
    # Horas
    t_h = pd.DataFrame({"hora": cat["HORA_DESPACHO"], "filas": np.bincount(HOR, minlength=len(cat["HORA_DESPACHO"])),
                        "pasajeros": np.bincount(HOR, weights=P, minlength=len(cat["HORA_DESPACHO"])).astype(np.int64)})
    t_h["formato_valido"] = [bool(RE_HORA.match(h)) for h in t_h.hora]
    t_h = t_h.sort_values("hora")
    guardar(t_h, "04_horas.csv")
    validas_ord = cob[cob.filas > 0]
    R["fechas"] = {"estados": res_f.to_dict("records"), "primera_fecha_valida": str(base), "ultima_fecha_valida": str(validas.fecha.max()),
                   "dias_calendario": ndias, "dias_con_registros": int((filas_d > 0).sum()),
                   "dias_por_estado": cob.estado.value_counts().to_dict(),
                   "horas_invalidas": int((~t_h.formato_valido).sum()), "faltantes_fecha": meta["faltantes"]["FECHA_DESPACHO"],
                   "faltantes_hora": meta["faltantes"]["HORA_DESPACHO"],
                   "formato_fecha_unico": bool((t_f.estado != "formato_desconocido").all())}
    rep += ["## 4. Fechas y horas", "",
            f"- Formato observado: `AAAA Mmm DD 12:00:00 AM` (la hora real está en HORA_DESPACHO). "
            f"¿Todos los textos de fecha siguen ese formato? {R['fechas']['formato_fecha_unico']}.",
            f"- Rango plausible usado: {f_min} a {f_desc} (fecha de descarga). Primera fecha válida: {base}; última: {validas.fecha.max()}.",
            f"- Días calendario en el rango válido: {ndias:,}; días con al menos un registro: {int((filas_d > 0).sum()):,}.",
            f"- Faltantes: FECHA {meta['faltantes']['FECHA_DESPACHO']}, HORA {meta['faltantes']['HORA_DESPACHO']}; horas con formato inválido: {R['fechas']['horas_invalidas']}.", "",
            "Estado de los textos de fecha:", "", md(res_f), "", "Filas con fecha no válida:", "", md(t_anom), "",
            "Por año:", "", md(por_anio), "", "Por mes:", "", md(por_mes.round(0)), "",
            "Clasificación de días. `sin_registros` = 0 filas. `captura_muy_baja` = filas < 10 % de la mediana global "
            f"de días con registros. Volumen bajo = filas < {ca['umbral_dia_incompleto']} × mediana móvil de {w} días; si además "
            f"faltan terminales (< {ca['umbral_terminales_activas']} × su mediana móvil) o falta la tarde (% de filas desde las 18 h "
            "< 0,5 × su mediana móvil) → `incompleto_captura`; si no hay esa evidencia → `atipico_bajo` (posible caída real, "
            "p. ej. festivo; pendiente de confirmar). `terminales_faltantes` = volumen normal pero faltan terminales.", "",
            md(cob.estado.value_counts().rename_axis("estado").reset_index(name="dias")), "",
            "Periodos no normales (rachas):", "", md(t_rachas), "",
            "Días de baja actividad dentro de periodos con captura (evidencia por día):", "", md(dias_bajos.round({c: 2 for c in dias_bajos.select_dtypes("number").columns})), "",
            "Día de la semana (solo días normales):", "", md(por_dsem.round(0)), "",
            "Día del mes (días con registros):", "", md(por_dmes.round(3)), "", "Horas:", "", md(t_h), ""]

    # ================================================================== 5. Geografía y DIVIPOLA
    print("5. Geografía y DIVIPOLA", flush=True)
    dv = pd.read_csv(resolve(cfg["datos"]["csv_divipola"]), dtype=str, encoding="utf-8", keep_default_na=False)
    dv.columns = ["cod_dep", "dep", "cod_mun", "mun", "tipo", "lon", "lat"]
    dv["lon"] = pd.to_numeric(dv.lon.str.replace(",", "."), errors="coerce")
    dv["lat"] = pd.to_numeric(dv.lat.str.replace(",", "."), errors="coerce")
    R["divipola"] = {"filas": len(dv), "departamentos": int(dv.cod_dep.nunique()), "codigos_mun_unicos": int(dv.cod_mun.nunique()),
                     "longitudes_cod_mun": dv.cod_mun.str.len().value_counts().to_dict(), "tipos": dv.tipo.value_counts().to_dict(),
                     "prefijo_igual_a_departamento": bool((dv.cod_mun.str[:2] == dv.cod_dep).all()),
                     "nombres_repetidos_en_varios_departamentos": int(dv[dv.duplicated("mun", keep=False)].mun.nunique()),
                     "coordenadas_faltantes": int(dv.lat.isna().sum() + dv.lon.isna().sum())}
    mun = dv.set_index("cod_mun")
    deps = set(dv.cod_dep)

    def tabla_codigos(col):
        codes = cat[col]
        a = A[col]
        t = pd.DataFrame({"codigo": codes, "filas": np.bincount(a, minlength=len(codes)),
                          "pasajeros": np.bincount(a, weights=P, minlength=len(codes)).astype(np.int64)})
        t["formato_5_digitos"] = [bool(RE_CODIGO.match(c)) for c in codes]
        t["en_divipola"] = t.codigo.isin(mun.index)
        t["prefijo_departamento_existe"] = t.codigo.str[:2].isin(deps)
        t["parece_codigo_departamento"] = t.codigo.str.len().eq(2) & t.codigo.isin(deps)
        t["municipio"] = t.codigo.map(mun.mun).fillna("PENDIENTE DE INVESTIGACIÓN")
        t["departamento"] = t.codigo.map(mun.dep).fillna("")
        t["clasificacion"] = np.select([t.en_divipola, t.parece_codigo_departamento, ~t.formato_5_digitos],
                                       ["municipio_valido", "codigo_departamento", "formato_incorrecto"], "no_encontrado_pendiente")
        return t.sort_values("filas", ascending=False)
    t_ori, t_des = tabla_codigos("MUNICIPIO_ORIGEN_RUTA"), tabla_codigos("MUNICIPIO_DESTINO_RUTA")
    guardar(t_ori, "05_codigos_origen.csv")
    guardar(t_des, "05_codigos_destino.csv")
    resumen_geo = pd.concat([t.groupby("clasificacion").agg(codigos=("codigo", "size"), filas=("filas", "sum")).reset_index().assign(variable=n)
                             for n, t in (("origen", t_ori), ("destino", t_des))])[["variable", "clasificacion", "codigos", "filas"]]
    # Distancia O-D en línea recta con las coordenadas del archivo DIVIPOLA (solo si ambos códigos existen)
    lat = mun.lat.to_dict()
    lon = mun.lon.to_dict()
    # Terminal -> municipio, por coincidencia de nombre (normalizado) restringida a los orígenes que reporta la terminal
    terminal_mun = []
    pares_to = np.unique(TER.astype(np.int64) * nO + ORI)
    for k, nombre in enumerate(cat["TERMINAL"]):
        ciudad = re.sub(r"\s+(NORTE|SUR|SALITRE)$", "", normalizar(nombre).replace("T.T. DE ", ""))
        origenes = cat["MUNICIPIO_ORIGEN_RUTA"][pares_to[pares_to // nO == k] % nO]
        cands = [c for c in origenes if c in mun.index and re.search(rf"\b{re.escape(ciudad)}\b", normalizar(mun.mun[c]))]
        terminal_mun.append({"terminal": nombre, "ciudad_en_nombre": ciudad,
                             "municipio_inferido": cands[0] if len(cands) == 1 else "",
                             "nombre_divipola": mun.mun[cands[0]] if len(cands) == 1 else "",
                             "metodo": "nombre de la terminal = nombre DIVIPOLA de uno de sus orígenes" if len(cands) == 1
                             else f"NO CONFIRMADO ({len(cands)} candidatos)"})
    t_tm = pd.DataFrame(terminal_mun)
    guardar(t_tm, "05_terminal_municipio.csv")
    mun_term = np.array([cat["MUNICIPIO_ORIGEN_RUTA"].tolist().index(m) if m else -1 for m in t_tm.municipio_inferido])
    origen_es_terminal = ORI == mun_term[TER]

    # ================================================================== 6. Tipo de despacho
    print("6. Tipo de despacho", flush=True)
    t_tipo = pd.DataFrame([{"tipo": n, "valido": n in TIPOS_VALIDOS, "filas": int((TIP == k).sum()), "despachos": int(D[TIP == k].sum()),
                            "pasajeros": int(P[TIP == k].sum()), "pct_filas_cero": (P[TIP == k] == 0).mean() * 100,
                            "pas_por_despacho": P[TIP == k].sum() / D[TIP == k].sum(),
                            "pct_origen_igual_municipio_terminal": origen_es_terminal[TIP == k].mean() * 100}
                           for k, n in enumerate(cat["TIPO_DESPACHO"])])
    guardar(t_tipo, "06_tipo_despacho.csv")
    k_or = int(np.where(cat["TIPO_DESPACHO"] == "ORIGEN")[0][0])
    k_tr = int(np.where(cat["TIPO_DESPACHO"] == "TRANSITO")[0][0])
    es_or, es_tr = TIP == k_or, TIP == k_tr
    t_tipo_term = pd.DataFrame({"terminal": cat["TERMINAL"],
                                "filas_origen": np.bincount(TER[es_or], minlength=nT), "filas_transito": np.bincount(TER[es_tr], minlength=nT),
                                "pasajeros_origen": np.bincount(TER[es_or], weights=P[es_or], minlength=nT).astype(np.int64),
                                "pasajeros_transito": np.bincount(TER[es_tr], weights=P[es_tr], minlength=nT).astype(np.int64),
                                "origen_con_origen_distinto_a_terminal": np.bincount(TER[es_or & ~origen_es_terminal], minlength=nT),
                                "transito_con_origen_igual_a_terminal": np.bincount(TER[es_tr & origen_es_terminal], minlength=nT)})
    t_tipo_term["pct_filas_transito"] = t_tipo_term.filas_transito / (t_tipo_term.filas_origen + t_tipo_term.filas_transito) * 100
    t_tipo_term = t_tipo_term.merge(t_tm[["terminal", "municipio_inferido", "nombre_divipola"]], on="terminal")
    guardar(t_tipo_term.sort_values("pct_filas_transito", ascending=False), "06_tipo_despacho_por_terminal.csv")
    # Despachos ORIGEN cuyo origen no es el municipio de la terminal
    m_anom = es_or & ~origen_es_terminal
    claves_ao = TER[m_anom].astype(np.int64) * nO + ORI[m_anom]
    ua, ca_ = np.unique(claves_ao, return_counts=True)
    pa = np.bincount(np.searchsorted(ua, claves_ao), weights=P[m_anom], minlength=len(ua))
    t_ao = pd.DataFrame({"terminal": cat["TERMINAL"][ua // nO], "origen": cat["MUNICIPIO_ORIGEN_RUTA"][ua % nO], "filas": ca_, "pasajeros": pa.astype(np.int64)})
    t_ao["municipio_origen"] = t_ao.origen.map(mun.mun)
    t_ao["departamento_origen"] = t_ao.origen.map(mun.dep)
    t_ao = t_ao.merge(t_tm[["terminal", "nombre_divipola"]].rename(columns={"nombre_divipola": "municipio_terminal"}), on="terminal")
    t_ao["distancia_km_terminal_origen"] = [haversine_km(lat.get(o, np.nan), lon.get(o, np.nan), lat.get(mi, np.nan), lon.get(mi, np.nan))
                                            for o, mi in zip(t_ao.origen, t_ao.terminal.map(t_tm.set_index("terminal").municipio_inferido))]
    t_ao = t_ao.sort_values("filas", ascending=False)
    guardar(t_ao, "06_origen_distinto_a_terminal.csv")

    # ================================================================== 7. Rutas
    print("7. Rutas", flush=True)
    OD = ORI.astype(np.int64) * nD + DES
    # Todas las filas, por par O-D
    uod, iod, cod_ = np.unique(OD, return_inverse=True, return_counts=True)
    t_od = pd.DataFrame({"origen": cat["MUNICIPIO_ORIGEN_RUTA"][uod // nD], "destino": cat["MUNICIPIO_DESTINO_RUTA"][uod % nD],
                         "filas": cod_, "filas_origen": np.bincount(iod, weights=es_or, minlength=len(uod)).astype(np.int64),
                         "filas_transito": np.bincount(iod, weights=es_tr, minlength=len(uod)).astype(np.int64),
                         "pasajeros": np.bincount(iod, weights=P, minlength=len(uod)).astype(np.int64),
                         "pasajeros_origen": np.bincount(iod, weights=P * es_or, minlength=len(uod)).astype(np.int64),
                         "pasajeros_transito": np.bincount(iod, weights=P * es_tr, minlength=len(uod)).astype(np.int64),
                         "despachos": np.bincount(iod, weights=D, minlength=len(uod)).astype(np.int64),
                         "despachos_origen": np.bincount(iod, weights=D * es_or, minlength=len(uod)).astype(np.int64),
                         "terminales": np.bincount(np.unique(iod.astype(np.int64) * nT + TER) // nT, minlength=len(uod))})
    t_od["municipio_origen"] = t_od.origen.map(mun.mun).fillna("PENDIENTE")
    t_od["municipio_destino"] = t_od.destino.map(mun.mun).fillna("PENDIENTE")
    t_od["distancia_km"] = haversine_km(t_od.origen.map(lat), t_od.origen.map(lon), t_od.destino.map(lat), t_od.destino.map(lon)).round(1)
    t_od["codigo_desconocido"] = ~(t_od.origen.isin(mun.index) & t_od.destino.isin(mun.index))
    pares = set(zip(t_od.origen, t_od.destino))
    t_od["sentido_inverso_existe"] = [(d, o) in pares for o, d in zip(t_od.origen, t_od.destino)]
    t_od["con_origen_y_transito"] = (t_od.filas_origen > 0) & (t_od.filas_transito > 0)

    # Solo despachos ORIGEN y fechas válidas: base de la variable objetivo aprobada (sin construirla aún)
    m = es_or & ok_fecha
    od_or, dia_or = OD[m], DIA[m]
    urd, ird = np.unique(od_or * ndias + dia_or, return_inverse=True)      # ruta-día con registros
    p_rd = np.bincount(ird, weights=P[m])
    rd_od, rd_dia = urd // ndias, (urd % ndias).astype(np.int32)
    v1 = (date.fromisoformat(ca["ventana_principal"][0]) - base).days, (date.fromisoformat(ca["ventana_principal"][1]) - base).days
    v2 = (date.fromisoformat(ca["ventana_secundaria"][0]) - base).days, min((date.fromisoformat(ca["ventana_secundaria"][1]) - base).days, ndias - 1)
    # "Periodo incompleto" a nivel de dataset: sin registros, captura baja sostenida o corte de captura.
    # Los días `atipico_bajo` NO se incluyen: pueden ser demanda real baja (festivos).
    incompleto = cob.estado.isin(["incompleto_captura", "sin_registros", "captura_muy_baja"]).values
    # Terminales que reportan cada ruta en ORIGEN
    pr = np.unique(OD[es_or] * nT + TER[es_or])
    term_de_ruta = pd.Series(pr % nT).groupby(pr // nT).apply(list).to_dict()
    filas_ruta = []
    cortes = np.flatnonzero(np.diff(rd_od)) + 1
    for bloque_od, bloque_idx in zip(np.split(rd_od, cortes), np.split(np.arange(len(urd)), cortes)):
        od = int(bloque_od[0])
        dias = rd_dia[bloque_idx]
        p = p_rd[bloque_idx]
        fila = {"od": od, "dias_con_registro": len(dias), "primera_fecha": fechas[dias[0]].date(), "ultima_fecha": fechas[dias[-1]].date()}
        n_tr, hueco = tramos(dias, ca["hueco_tramo_dias"])
        fila.update(tramos_total=n_tr, hueco_max_total=hueco)
        presencia_term = pres_td[term_de_ruta[od]].any(axis=0)
        for nombre, (a, b) in (("v1", v1), ("v2", v2)):
            sel = (dias >= a) & (dias <= b)
            dv_, pv = dias[sel], p[sel]
            en_v = np.zeros(b - a + 1, dtype=bool)
            en_v[dv_ - a] = True
            cobertura = presencia_term[a:b + 1]
            inc = incompleto[a:b + 1]
            n_tr, hueco = tramos(dv_, ca["hueco_tramo_dias"])
            fila.update({f"{nombre}_dias_con_demanda": int((pv > 0).sum()), f"{nombre}_dias_cero_observado": int((pv == 0).sum()),
                         f"{nombre}_dias_ausencia_registros": int((~en_v & cobertura).sum()),
                         f"{nombre}_dias_sin_cobertura_terminal": int((~en_v & ~cobertura).sum()),
                         f"{nombre}_dias_en_periodo_incompleto": int(inc.sum()),
                         f"{nombre}_pasajeros": int(pv.sum()), f"{nombre}_tramos": n_tr, f"{nombre}_hueco_max": hueco})
        filas_ruta.append(fila)
    t_r = pd.DataFrame(filas_ruta)
    t_r["origen"] = cat["MUNICIPIO_ORIGEN_RUTA"][t_r.od // nD]
    t_r["destino"] = cat["MUNICIPIO_DESTINO_RUTA"][t_r.od % nD]
    t_r = t_od.merge(t_r.drop(columns="od"), on=["origen", "destino"], how="inner")
    # Marca rutas cuyo origen no coincide con el municipio de NINGUNA de las terminales que las despachan en ORIGEN
    idx_o = {c: i for i, c in enumerate(cat["MUNICIPIO_ORIGEN_RUTA"])}
    idx_d = {c: i for i, c in enumerate(cat["MUNICIPIO_DESTINO_RUTA"])}
    t_r["origen_distinto_a_terminal"] = [
        all(mun_term[t] != idx_o[o] for t in term_de_ruta[idx_o[o] * nD + idx_d[d]])
        for o, d in zip(t_r.origen, t_r.destino)]
    dias_v1 = v1[1] - v1[0] + 1
    t_r["v1_pct_dias_con_registro"] = (t_r.v1_dias_con_demanda + t_r.v1_dias_cero_observado) / dias_v1 * 100
    t_r = t_r.sort_values("pasajeros_origen", ascending=False)
    t_r["pct_acum_pasajeros_origen"] = t_r.pasajeros_origen.cumsum() / t_r.pasajeros_origen.sum() * 100
    guardar(t_od.sort_values("filas", ascending=False), "07_rutas_od_todas.csv")
    bins = [0, 30, 180, 365, 730, 1000, 1050, 1095]
    hist_v1 = pd.cut(t_r.v1_dias_con_demanda + t_r.v1_dias_cero_observado, bins=[-1] + bins[1:], right=True,
                     labels=["0–30", "31–180", "181–365", "366–730", "731–1000", "1001–1050", "1051–1095"]).value_counts().sort_index()
    t_hist = hist_v1.rename_axis(f"dias_con_registro_{ca['ventana_principal'][0]}_a_{ca['ventana_principal'][1]}").reset_index(name="rutas")
    R["rutas"] = {"od_todas": len(t_od), "od_solo_origen": len(t_r), "terminal_od": int(len(np.unique(OD * nT + TER))),
                  "od_tipo": int(len(np.unique(OD * 2 + es_tr))), "od_con_origen_y_transito": int(t_od.con_origen_y_transito.sum()),
                  "od_con_codigo_desconocido": int(t_od.codigo_desconocido.sum()),
                  "rutas_50_80_90_pct_pasajeros_origen": [int((t_r.pct_acum_pasajeros_origen < q).sum()) + 1 for q in (50, 80, 90)],
                  "rutas_origen_con_sentido_inverso": int(t_r.sentido_inverso_existe.sum()),
                  "rutas_v1_95pct_dias": int((t_r.v1_pct_dias_con_registro >= 95).sum()),
                  "rutas_v1_365_o_mas_y_mas_de_un_tramo": int(((t_r.v1_dias_con_demanda + t_r.v1_dias_cero_observado >= 365) & (t_r.v1_tramos > 1)).sum())}
    cols_top = ["municipio_origen", "municipio_destino", "origen", "destino", "filas", "despachos", "pasajeros", "pasajeros_origen",
                "distancia_km", "v1_pct_dias_con_registro", "v1_tramos", "sentido_inverso_existe"]
    top_n = ca["top_n"]

    # --- Casos específicos
    # (a) Destinos 771xx
    k771 = [i for i, c in enumerate(cat["MUNICIPIO_DESTINO_RUTA"]) if c.startswith("77")]
    m771 = np.isin(DES, k771)
    t771 = pd.DataFrame({"destino": cat["MUNICIPIO_DESTINO_RUTA"][DES[m771]], "terminal": cat["TERMINAL"][TER[m771]],
                         "origen": cat["MUNICIPIO_ORIGEN_RUTA"][ORI[m771]], "tipo": cat["TIPO_DESPACHO"][TIP[m771]],
                         "clase": cat["CLASE_VEHICULO"][CLA[m771]], "nivel": cat["NIVEL_SERVICIO"][NIV[m771]],
                         "fecha": fechas[np.clip(DIA[m771], 0, None)], "hora": cat["HORA_DESPACHO"][HOR[m771]], "P": P[m771], "D": D[m771]})
    caso771 = t771.groupby(["destino", "terminal", "origen", "tipo"]).agg(filas=("P", "size"), despachos=("D", "sum"), pasajeros=("P", "sum"),
                                                                       primera=("fecha", "min"), ultima=("fecha", "max"),
                                                                       dias=("fecha", "nunique")).reset_index()
    caso771["pas_por_despacho"] = caso771.pasajeros / caso771.despachos
    clases771 = pd.crosstab(t771.destino, t771.clase)
    meses771 = pd.crosstab(t771.fecha.dt.to_period("M").astype(str), t771.destino)
    guardar(caso771, "05_caso_destinos_771xx.csv")
    guardar(meses771.reset_index(names="mes"), "05_caso_destinos_771xx_por_mes.csv")
    # (b) Cali -> 47570
    k_cali = int(np.where(cat["MUNICIPIO_ORIGEN_RUTA"] == "76001")[0][0])
    t_cali = t_r[t_r.origen == "76001"].copy()
    t_cali["despachos_origen_por_dia_registrado"] = t_cali.despachos_origen / t_cali.dias_con_registro
    t_cali["pas_por_despacho_origen"] = t_cali.pasajeros_origen / t_cali.despachos_origen
    cols_cali = ["destino", "municipio_destino", "distancia_km", "pasajeros_origen", "despachos_origen", "dias_con_registro",
                 "despachos_origen_por_dia_registrado", "pas_por_despacho_origen", "filas_transito", "terminales", "primera_fecha", "ultima_fecha"]
    guardar(t_cali[cols_cali], "07_caso_rutas_desde_cali.csv")
    k47570 = int(np.where(cat["MUNICIPIO_DESTINO_RUTA"] == "47570")[0][0])
    m_c = (ORI == k_cali) & (DES == k47570)
    caso_cali_term = pd.DataFrame({"terminal": cat["TERMINAL"][TER[m_c]], "tipo": cat["TIPO_DESPACHO"][TIP[m_c]],
                                   "clase": cat["CLASE_VEHICULO"][CLA[m_c]], "nivel": cat["NIVEL_SERVICIO"][NIV[m_c]], "P": P[m_c]}
                                  ).groupby(["terminal", "tipo", "clase", "nivel"]).agg(filas=("P", "size"), pasajeros=("P", "sum")).reset_index()
    horas_c = pd.Series(cat["HORA_DESPACHO"][HOR[m_c]]).value_counts().sort_index()
    otros_47570 = t_od[t_od.destino == "47570"][["origen", "municipio_origen", "filas", "pasajeros", "distancia_km"]]
    guardar(caso_cali_term, "07_caso_cali_47570_por_terminal.csv")
    # Rutas largas con muchos despachos diarios (posibles códigos mal asignados)
    largas = t_r[t_r.distancia_km > ca["distancia_larga_km"]].copy()
    largas["despachos_origen_por_dia_registrado"] = largas.despachos_origen / largas.dias_con_registro
    largas = largas.sort_values("despachos_origen_por_dia_registrado", ascending=False)
    # Homónimos: DIVIPOLA tiene nombres de municipio repetidos en varios departamentos. Si el destino de una
    # ruta larga tiene un homónimo cerca del origen, es una PISTA de posible codificación por nombre.
    # No se reasigna ningún código: solo se informa el homónimo más cercano como candidato pendiente.
    dv["nom_norm"] = dv.mun.map(normalizar)
    nom_de = dv.set_index("cod_mun").nom_norm.to_dict()

    def homonimo_cercano(o, d):
        h = dv[(dv.nom_norm == nom_de.get(d)) & (dv.cod_mun != d)]
        if h.empty or o not in lat:
            return "", "", np.nan
        km = haversine_km(lat[o], lon[o], h.lat.values, h.lon.values)
        i = int(np.argmin(km))
        return h.cod_mun.iloc[i], f"{h.mun.iloc[i]} ({h.dep.iloc[i]})", float(km[i])
    hom = [homonimo_cercano(o, d) for o, d in zip(largas.origen, largas.destino)]
    largas["homonimo_mas_cercano"] = [h[0] for h in hom]
    largas["homonimo_nombre"] = [h[1] for h in hom]
    largas["homonimo_km_al_origen"] = [round(h[2], 1) for h in hom]
    largas["pas_por_despacho_origen"] = largas.pasajeros_origen / largas.despachos_origen
    # Una ruta larga real suele dejar registros de TRANSITO en terminales intermedias (p. ej. Cali -> Medellín
    # aparece en Tulúa, Buga y Pereira). "Sin rastro intermedio" = una sola terminal reporta la ruta, en
    # cualquier tipo de despacho (p. ej. Cali -> 47570 tiene filas TRANSITO, pero solo en la propia terminal de Cali).
    # Es una señal para investigar, no una prueba de error.
    largas["sin_rastro_intermedio"] = largas.terminales == 1
    cols_largas = ["origen", "municipio_origen", "destino", "municipio_destino", "distancia_km", "despachos_origen_por_dia_registrado",
                   "pas_por_despacho_origen", "pasajeros_origen", "dias_con_registro", "filas_transito", "terminales",
                   "sin_rastro_intermedio", "homonimo_mas_cercano", "homonimo_nombre", "homonimo_km_al_origen"]
    sr = largas[largas.sin_rastro_intermedio]
    t_sr = sr.groupby(["origen", "municipio_origen"]).agg(rutas=("destino", "size"), pasajeros_origen=("pasajeros_origen", "sum")).reset_index()
    tot_or = t_r.groupby("origen").pasajeros_origen.sum()
    t_sr["pct_de_pasajeros_origen_del_municipio"] = t_sr.origen.map(tot_or).rdiv(t_sr.pasajeros_origen) * 100
    t_sr = t_sr.sort_values("pasajeros_origen", ascending=False)
    guardar(t_sr, "07_rutas_largas_sin_rastro_por_origen.csv")
    R["rutas"]["rutas_largas_sin_rastro_intermedio"] = int(len(sr))
    R["rutas"]["pasajeros_origen_rutas_largas_sin_rastro"] = int(sr.pasajeros_origen.sum())
    guardar(largas[cols_largas], "07_rutas_largas_y_homonimos.csv")
    cerca = largas.homonimo_km_al_origen < 100
    R["rutas"]["largas_mas_de_km"] = ca["distancia_larga_km"]
    R["rutas"]["rutas_largas"] = int(len(largas))
    R["rutas"]["rutas_largas_con_homonimo_a_menos_de_100km"] = int(cerca.sum())
    R["rutas"]["pasajeros_origen_rutas_largas_con_homonimo_cercano"] = int(largas.pasajeros_origen[cerca].sum())
    # Rutas que solo aparecen en TRANSITO (nunca despachadas en ORIGEN por ninguna terminal)
    solo_tr = t_od[(t_od.filas_origen == 0)].sort_values("pasajeros_transito", ascending=False).head(15).copy()
    pares_od_t = np.unique(OD[es_tr] * nT + TER[es_tr])
    term_tr = pd.Series(cat["TERMINAL"][pares_od_t % nT]).groupby(pares_od_t // nT).apply(lambda x: ", ".join(x)).to_dict()
    solo_tr["terminales_que_reportan"] = [term_tr.get(idx_o[o] * nD + idx_d[d], "") for o, d in zip(solo_tr.origen, solo_tr.destino)]
    guardar(solo_tr, "07_rutas_solo_transito_top.csv")
    # Ida y vuelta: rutas ORIGEN cuyo sentido inverso también tiene despachos ORIGEN
    inv_or = t_r.set_index(["origen", "destino"]).pasajeros_origen
    t_r["pasajeros_origen_sentido_inverso"] = [inv_or.get((d, o), np.nan) for o, d in zip(t_r.origen, t_r.destino)]
    t_r["inverso_con_despachos_origen"] = t_r.pasajeros_origen_sentido_inverso.notna()
    guardar(t_r, "07_rutas_od_origen.csv")
    R["rutas"]["rutas_origen_con_inverso_origen"] = int(t_r.inverso_con_despachos_origen.sum())

    # ================================================================== 8. Cobertura por terminal
    print("8. Cobertura", flush=True)
    meses_idx = fechas.to_period("M")
    t_tmes = pd.DataFrame(pres_td.T, index=meses_idx, columns=cat["TERMINAL"]).groupby(level=0).sum().T
    t_tmes.columns = t_tmes.columns.astype(str)
    guardar(t_tmes.reset_index(names="terminal"), "08_dias_con_registro_terminal_mes.csv")
    t_term = pd.DataFrame({"terminal": cat["TERMINAL"], "dias_con_registro": pres_td.sum(axis=1),
                           "primera_fecha": [fechas[np.argmax(r)].date() if r.any() else None for r in pres_td],
                           "ultima_fecha": [fechas[len(r) - 1 - np.argmax(r[::-1])].date() if r.any() else None for r in pres_td],
                           "dias_v1": pres_td[:, v1[0]:v1[1] + 1].sum(axis=1), "dias_v2": pres_td[:, v2[0]:v2[1] + 1].sum(axis=1)})
    guardar(t_term.sort_values("dias_v1"), "08_cobertura_por_terminal.csv")

    # ------------------------------------------------------------------ informe secciones 5–8
    rep += ["## 5. Geografía y DIVIPOLA", "", f"DIVIPOLA: {R['divipola']}", "", "Clasificación de códigos:", "", md(resumen_geo), "",
            "Orígenes más frecuentes:", "", md(t_ori.head(15)), "", "Destinos más frecuentes:", "", md(t_des.head(15)), "",
            "Códigos no encontrados en DIVIPOLA:", "", md(pd.concat([t_ori, t_des])[lambda t: t.clasificacion != "municipio_valido"]), "",
            "Rutas con código desconocido:", "", md(t_od[t_od.codigo_desconocido][["origen", "municipio_origen", "destino", "filas", "pasajeros", "terminales"]]), "",
            "### Caso: destinos 771xx", "", md(caso771), "", "Clases de vehículo:", "", md(clases771.reset_index()), "",
            "Filas por mes:", "", md(meses771.reset_index(names="mes")), "",
            "### Terminal → municipio (inferido por nombre)", "", md(t_tm), "",
            "### Despachos ORIGEN cuyo origen no es el municipio de la terminal (top 25)", "", md(t_ao.round(1), 25), "",
            "## 6. Tipo de despacho", "", md(t_tipo.round(2)), "", "Por terminal (mayor % de tránsito primero):", "",
            md(t_tipo_term.sort_values("pct_filas_transito", ascending=False).round(1)), "",
            "Rutas O-D con más pasajeros en tránsito:", "",
            md(t_od.sort_values("pasajeros_transito", ascending=False)[["municipio_origen", "municipio_destino", "pasajeros_origen", "pasajeros_transito",
                                                                       "despachos_origen", "despachos", "terminales"]], 15), "",
            "## 7. Rutas", "", f"Resumen: {R['rutas']}", "",
            f"Top {top_n} por pasajeros (solo ORIGEN):", "", md(t_r[cols_top].round(1), top_n), "",
            f"Top {top_n} por filas (todas):", "", md(t_od.sort_values("filas", ascending=False)[cols_top[:8]], top_n), "",
            f"Top {top_n} por despachos (todas):", "", md(t_od.sort_values("despachos", ascending=False)[cols_top[:8]], top_n), "",
            "Distribución del historial (rutas ORIGEN, días con registro en la ventana principal):", "", md(t_hist), "",
            "Rutas largas (> " + str(ca["distancia_larga_km"]) + " km en línea recta entre las coordenadas DIVIPOLA) con más despachos "
            "por día, y homónimo DIVIPOLA más cercano al origen (pista, no reasignación):", "",
            md(largas[cols_largas].round(1), 25), "",
            "Rutas largas sin rastro intermedio (una sola terminal las reporta), por municipio de origen:", "",
            md(t_sr.round(1), 15), "",
            "Rutas que solo aparecen como TRANSITO (top 15 por pasajeros):", "",
            md(solo_tr[["origen", "municipio_origen", "destino", "municipio_destino", "pasajeros_transito", "despachos", "distancia_km",
                        "terminales_que_reportan"]]), "",
            "### Caso: Cali → 47570", "", "Por terminal, tipo, clase y nivel:", "", md(caso_cali_term), "",
            "Horas de despacho (filas):", "", md(horas_c.rename_axis("hora").reset_index(name="filas")), "",
            "Otras rutas con destino 47570:", "", md(otros_47570), "",
            "Rutas ORIGEN desde Cali (top 20 por pasajeros):", "", md(t_cali[cols_cali].round(1), 20), "",
            "## 8. Cobertura temporal", "",
            "Definiciones usadas por ruta (despachos ORIGEN): `dias_con_demanda` = hay filas y la suma de pasajeros > 0; "
            "`dias_cero_observado` = hay filas pero suman 0 pasajeros; `dias_ausencia_registros` = no hay filas de la ruta, pero al menos "
            "una de sus terminales reportó ese día; `dias_sin_cobertura_terminal` = ninguna de sus terminales reportó; "
            "`dias_en_periodo_incompleto` = días marcados como incompletos a nivel de todo el dataset.", "",
            f"Cobertura de las {top_n} rutas con más pasajeros:", "",
            md(t_r[["municipio_origen", "municipio_destino"] + [c for c in t_r.columns if c.startswith(("v1_", "v2_")) and "pasajeros" not in c]].round(1), top_n), "",
            "Terminales con menos días en la ventana principal:", "", md(t_term.sort_values("dias_v1"), 15), ""]
    R["segundos"] = round(time.time() - t0, 1)
    guardar_json(R, out / "resumen_auditoria.json")
    (out / "reporte_auditoria.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"Auditoría terminada en {time.time() - t0:.0f} s. Salidas en {out}")
