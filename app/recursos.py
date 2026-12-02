"""Carga opcional de recursos privados del alojamiento, sin secretos en Git."""
import streamlit as st

from modulo3.recursos import aprovisionar, recursos_disponibles


def preparar_recomendacion():
    if recursos_disponibles():
        return
    try:
        paquete = st.secrets.get('m3', {}).get('recursos_zip_base64', '')
    except FileNotFoundError:
        paquete = ''
    if paquete:
        aprovisionar(paquete)
