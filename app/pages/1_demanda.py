"""Adaptador de presentación: ejecuta la página entregada por A sin duplicarla."""
import runpy

import streamlit as st
from app.comun import estado_api, mostrar_entrega, preparar_pagina

if estado_api(1) != 'localizada':
    preparar_pagina('Demanda y operación', '🚌')
    mostrar_entrega(1, 'A')
    st.stop()

try:
    runpy.run_module('modulo1.pagina_demanda', run_name='__main__')
except (ImportError, OSError, ValueError, RuntimeError) as exc:
    st.error(f'No se pudo abrir demanda con sus recursos locales: {exc}')
    st.caption('Conservar la entrega y comunicar el error a A; no se generan resultados de sustitución.')
