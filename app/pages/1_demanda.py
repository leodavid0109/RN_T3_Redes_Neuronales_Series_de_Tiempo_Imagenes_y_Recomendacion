import streamlit as st

from app.comun import mostrar_entrega, preparar_pagina

preparar_pagina('Demanda y operación', '🚌')
st.write('Consulta prevista de demanda a 30 días y dimensionamiento de flota y conductores.')
mostrar_entrega(1, 'A')
st.write('Ya se recibieron pronósticos guardados, P90, catálogo de 16 rutas y configuración operativa. '
         'Faltan el adaptador público forecast/size_fleet, la página con controles y la recepción funcional con A.')
