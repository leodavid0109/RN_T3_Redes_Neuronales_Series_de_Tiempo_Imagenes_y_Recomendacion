"""Página del Módulo 1 para la app (demanda y operación).

La página solo recoge entradas, llama a modulo1/api.py y presenta resultados. No entrena ni regenera
nada: usa los pronósticos ya calculados del periodo de prueba (2023-12-02..31). Sigue el estilo común
(preparar_pagina) y la convención de B: la lógica vive en la API, la página solo pinta.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from app.comun import preparar_pagina
from modulo1 import api

preparar_pagina("Demanda y operación", "🚌")


@st.cache_data(show_spinner=False)
def _rutas():
    return api.rutas()


@st.cache_data(show_spinner=False)
def _modelos():
    return api.modelos()


@st.cache_data(show_spinner=False)
def _forecast(ruta: str, modelo: str) -> dict:
    return api.forecast(ruta, modelo)


@st.cache_data(show_spinner=False)
def _size_fleet(par: int, ocupacion: float, cuantil: str, modelo: str, cuota: float) -> dict:
    return api.size_fleet(par, ocupacion=ocupacion, cuantil=cuantil, modelo=modelo, cuota_mercado=cuota)


st.title("Pronóstico de demanda y planeación de la operación")
st.markdown(
    "Pronóstico de pasajeros a 30 días por ruta (diciembre de 2023, el periodo de prueba reservado) y "
    "dimensionamiento de **flota y conductores** por par de ida y vuelta. Los modelos están congelados: "
    "la página **no reentrena**, solo consulta resultados guardados."
)

rutas = _rutas()
modelos = _modelos()
etiqueta_ruta = {r["nombre"]: r for r in rutas}
etiqueta_modelo = {m["nombre"]: m["clave"] for m in modelos}

with st.sidebar:
    st.subheader("Consulta")
    nombre_ruta = st.selectbox("Ruta (sentido)", list(etiqueta_ruta), help="Cada sentido es una serie distinta.")
    nombre_modelo = st.selectbox("Modelo de pronóstico", list(etiqueta_modelo),
                                 help="El principal es el Ridge con tope, el mejor en validación por MASE.")
    st.divider()
    st.subheader("Controles operativos")
    ocupacion = st.slider("Ocupación objetivo", 0.50, 1.00, 0.85, 0.05,
                          help="Fracción de sillas que se planea llenar. Más baja → más vehículos.")
    cuantil = st.radio("Escenario de demanda para la flota", ["puntual", "p90"],
                       format_func=lambda x: "Puntual (esperada)" if x == "puntual" else "P90 (alta, ~30 % mayor)",
                       help="El P90 dimensiona para días de alta demanda, con menos riesgo de dejar pasajeros.")
    cuota = st.slider("Cuota de mercado de la empresa", 0.05, 1.00, 0.20, 0.05,
                      help="Fracción de la demanda total del corredor que atiende esta empresa (supuesto).")

ruta = etiqueta_ruta[nombre_ruta]
clave_modelo = etiqueta_modelo[nombre_modelo]
par = ruta["par"]

# ------------------------------------------------------------------ Pronóstico de la ruta
f = _forecast(ruta["ruta"], clave_modelo)
df = pd.DataFrame({"fecha": pd.to_datetime(f["fechas"]), "Pronóstico": f["puntual"], "P90": f["p90"], "Real": f["real"]})
st.subheader(f"Pronóstico a 30 días · {f['nombre']}")
st.caption(f"Modelo: {f['modelo_nombre']}. Origen {f['origen']}. La banda hasta el P90 marca la incertidumbre alta.")
st.line_chart(df.set_index("fecha")[["Real", "Pronóstico", "P90"]])

col = st.columns(3)
serie = pd.Series(f["puntual"])
col[0].metric("Demanda media/día (pron.)", f"{serie.mean():,.0f}")
col[1].metric("Día pico (pron.)", f"{serie.max():,.0f}")
reales = [v for v in f["real"] if v is not None]
col[2].metric("Demanda media/día (real)", f"{sum(reales)/len(reales):,.0f}" if reales else "—")

# ------------------------------------------------------------------ Flota y conductores del par
st.subheader(f"Flota y conductores · par {par} ({ruta['nombre'].split(' → ')[0]} ↔ {ruta['nombre'].split(' → ')[1]})")
st.caption("El dimensionamiento es por par (ida + vuelta comparten vehículos), con los controles de la izquierda.")
s = _size_fleet(par, ocupacion, cuantil, clave_modelo, cuota)

m = st.columns(4)
m[0].metric("Flota pico (vehículos)", s["flota_pico"])
m[1].metric("Plantilla de conductores", s["plantilla_conductores"])
m[2].metric("Despachos del mes", f"{s['despachos_mes']:,}")
m[3].metric("Vueltas por vehículo/día", s["tramos_por_vehiculo_dia"])
if s["conductores_por_tramo"] == 2:
    st.info("Esta ruta supera 8 h de recorrido: requiere **dos conductores por vehículo** (Resolución 315 de 2013).")

diario = pd.DataFrame(s["detalle_diario"])
diario["fecha"] = pd.to_datetime(diario["fecha"])
st.line_chart(diario.set_index("fecha")[["vehiculos", "conductores_turno"]])

with st.expander("Supuestos y límites de este dimensionamiento"):
    st.markdown(
        f"- **Escenario:** {'P90 (demanda alta)' if cuantil == 'p90' else 'pronóstico puntual'}; "
        f"ocupación objetivo {s['ocupacion_objetivo']:.0%}; cuota de mercado {s['cuota_mercado']:.0%}.\n"
        "- La **cuota de mercado**, la capacidad por clase de vehículo, los tiempos de recorrido y el "
        "ausentismo son **supuestos editables**, no datos de una empresa real.\n"
        "- La **jornada de 47 h semanales** (Ley 2101 de 2021) y el **segundo conductor para recorridos de "
        "más de 8 h** (Resolución 315 de 2013) son normativos.\n"
        "- El pronóstico corresponde a diciembre de 2023, el periodo de prueba; los modelos no se reentrenan."
    )
