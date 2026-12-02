import streamlit as st

from app.comun import preparar_pagina

preparar_pagina('Redes neuronales para decisiones', '🏠')
st.write('Proyecto académico de pronóstico de demanda, clasificación de conducción y recomendación de destinos.')
st.info('Demanda permite consultar pronósticos guardados y ajustar la flota y los conductores. '
        'Conducción clasifica una imagen y muestra probabilidades, alerta y Grad-CAM. '
        'Destinos recomienda para un perfil existente o según preferencias declaradas. '
        'Los resultados son académicos y dependen de los datos y supuestos documentados.')
columnas = st.columns(3)
for columna, titulo, texto, ruta in [
    (columnas[0], 'Demanda y operación', 'Pronóstico y dimensionamiento de flota y conductores.', 'pages/1_demanda.py'),
    (columnas[1], 'Conducción', 'Clasificación de imágenes y apoyo a la revisión de alertas.', 'pages/2_conduccion.py'),
    (columnas[2], 'Destinos', 'Recomendaciones para usuarios existentes y perfiles nuevos.', 'pages/3_recomendacion.py'),
]:
    with columna:
        with st.container(border=True):
            st.subheader(titulo)
            st.write(texto)
            st.page_link(ruta, label='Abrir módulo', icon='➡️')
st.divider()
st.write('A desarrolla demanda; B desarrolla conducción y los textos comunes de matemática y ética; '
         'C desarrolla recomendación y mantiene la integración.')
st.caption('Las comprobaciones técnicas CPU no equivalen a desempeño predictivo ni a una aplicación completa.')
