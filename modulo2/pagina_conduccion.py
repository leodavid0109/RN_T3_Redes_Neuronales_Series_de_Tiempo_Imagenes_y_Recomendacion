"""Página del Módulo 2 para la app: copiar a app/pages/2_conduccion.py (reemplaza el marcador de C).

La página solo recoge entradas, llama a la API y presenta resultados.
Toda la lógica (preprocesamiento, modelo, alerta y Grad-CAM) está en modulo2/api.py.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from app.comun import preparar_pagina  # PENDIENTE (C): confirmar la firma de preparar_pagina
from modulo2.api import CLASES, NOMBRES, predict, umbral_por_defecto

preparar_pagina("Conducción distractiva")


def mapa_calor(cam: np.ndarray) -> np.ndarray:
    """Paleta tipo «jet» sin dependencias: [0, 1] -> RGB uint8."""
    r = np.clip(1.5 - np.abs(4 * cam - 3), 0, 1)
    g = np.clip(1.5 - np.abs(4 * cam - 2), 0, 1)
    b = np.clip(1.5 - np.abs(4 * cam - 1), 0, 1)
    return (np.stack([r, g, b], -1) * 255).astype(np.uint8)


@st.cache_data(show_spinner=False, max_entries=8)
def _predecir(datos: bytes, umbral: float) -> dict:
    return predict(datos, umbral)


st.title("Detección de conducción distractiva")
st.markdown(
    "Suba una foto del conductor tomada desde el interior del vehículo. El modelo (EfficientNet-B0 ajustada) "
    "asigna una de cinco conductas, decide si se debe generar una **alerta** y muestra en qué zonas de la "
    "imagen se apoyó (**Grad-CAM**). La imagen se procesa en memoria y no se guarda."
)

u0 = umbral_por_defecto()
with st.sidebar:
    st.subheader("Política de alerta")
    umbral = st.slider(
        "Umbral sobre el puntaje de alerta", min_value=0.0, max_value=1.0, value=float(u0), step=0.01,
        help=(
            "Puntaje de alerta = 1 − P(conducción segura). Se alerta si puntaje ≥ umbral. "
            f"El valor por defecto ({u0:.2f}) se eligió en validación suponiendo un 10 % de imágenes con "
            "distracción y que no detectar una distracción cuesta 20 veces más que una falsa alarma. "
            "Un umbral más bajo detecta más distracciones a costa de más falsas alarmas."
        ),
    )
    alfa = st.slider("Opacidad del mapa Grad-CAM", 0.0, 1.0, 0.45, 0.05)

archivo = st.file_uploader("Imagen del conductor (JPG o PNG)", type=["jpg", "jpeg", "png"])
if archivo is None:
    st.info("Esperando una imagen. Por la licencia del conjunto de entrenamiento, la aplicación no incluye imágenes de ejemplo.")
    st.stop()

with st.spinner("Clasificando..."):
    try:
        r = _predecir(archivo.getvalue(), float(umbral))
    except Exception as e:  # imagen dañada o formato no soportado
        st.error(f"No se pudo procesar la imagen: {e}")
        st.stop()

if r["alerta"]:
    st.error(f"🚨 ALERTA: posible distracción. Puntaje {r['puntaje_alerta']:.2f} ≥ umbral {r['umbral']:.2f}.")
else:
    st.success(f"Sin alerta. Puntaje {r['puntaje_alerta']:.2f} < umbral {r['umbral']:.2f}.")

c1, c2 = st.columns(2)
from PIL import Image, ImageOps  # noqa: E402  (solo para mostrar la imagen orientada igual que la API)

with Image.open(archivo) as im:
    orientada = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))
mezcla = ((1 - alfa) * orientada + alfa * mapa_calor(r["gradcam"])).astype(np.uint8)
c1.image(orientada, caption="Imagen (orientación EXIF aplicada)", width="stretch")
c2.image(mezcla, caption=f"Grad-CAM de la clase «{NOMBRES[r['clase_explicada']]}» (rojo = mayor peso)",
         width="stretch")

st.subheader(f"Clase asignada: {NOMBRES[r['clase']]}")
probs = pd.DataFrame({"Clase": [NOMBRES[c] for c in CLASES], "Probabilidad": [r["probabilidades"][c] for c in CLASES]})
st.bar_chart(probs, x="Clase", y="Probabilidad", horizontal=True)

with st.expander("Cómo interpretar este resultado y sus limitaciones"):
    st.markdown(
        "- **Clases:** conducción segura, giro, escribir en el teléfono, hablar por teléfono y otros riesgosos "
        "(radio, beber, arreglarse, hablar con el pasajero). Todas, salvo conducción segura, cuentan como distracción. "
        "La clase «giro» proviene en su mayoría de imágenes en que el conductor se estira hacia el asiento trasero.\n"
        "- **Desempeño:** F1 macro de 0,855 ± 0,021 en prueba (30 semillas). El 91 % de los datos de entrenamiento "
        "proviene de escenas montadas en EE. UU. con una cámara fija del lado del pasajero; en fotos de celular de "
        "otros vehículos el F1 cae a 0,39. **No debe usarse para decisiones sobre conductores sin una validación "
        "con imágenes de la propia flota.**\n"
        "- **Grad-CAM** indica zonas asociadas a la decisión, no una explicación causal; su resolución es de 7 × 7.\n"
        f"- Preprocesamiento: {r['transformaciones']}"
    )
