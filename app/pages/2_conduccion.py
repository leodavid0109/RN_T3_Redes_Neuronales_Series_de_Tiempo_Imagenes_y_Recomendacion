import streamlit as st

from app.comun import mostrar_entrega, preparar_pagina

preparar_pagina('Conducción', '🚦')
st.write('Flujo previsto: imagen, clase, probabilidades, alerta y explicación visual.')
mostrar_entrega(2, 'B')
st.write('Carga de imágenes pendiente de habilitar con la API y la política de alertas de B.')
st.caption('No se muestran ejemplos del dataset. No hay carga ni almacenamiento de imágenes en este cascarón.')
