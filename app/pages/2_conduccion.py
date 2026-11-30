"""Adaptador de presentación: ejecuta la página entregada por B sin duplicarla."""
import runpy

import streamlit as st
from app.comun import estado_api, mostrar_entrega, preparar_pagina

if estado_api(2) != 'localizada':
    preparar_pagina('Conducción', '🚦')
    mostrar_entrega(2, 'B')
    st.stop()

try:
    runpy.run_module('modulo2.pagina_conduccion', run_name='__main__')
except (ImportError, OSError, ValueError, RuntimeError) as exc:
    st.error(f'No se pudo abrir conducción con sus recursos locales: {exc}')
    st.caption('Conservar la entrega y comunicar el error a B; no se generan resultados de sustitución.')
