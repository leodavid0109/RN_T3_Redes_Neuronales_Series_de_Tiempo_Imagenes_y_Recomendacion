import streamlit as st

from app.comun import mostrar_entrega, preparar_pagina

preparar_pagina('Demanda y operación', '🚌')
st.write('Consulta prevista de demanda a 30 días y dimensionamiento de flota y conductores.')
mostrar_entrega(1, 'A')
st.write('Pendientes de recibir: pronóstico, incertidumbre, catálogo de rutas y controles operativos documentados.')
