import streamlit as st

from app.comun import preparar_pagina

preparar_pagina('Recomendación de destinos', '🧭')
st.write('Explora cinco grupos descriptivos de destinos con modelos guardados o preferencias declaradas.')
st.caption('Los IDs identifican perfiles del dataset, no personas físicas distintas confirmadas. '
           'Recuperar antecedentes no demuestra satisfacción ni probabilidad de compra.')

try:
    from modulo3 import api
except ImportError:
    st.error('No se pudo importar M3. Instala el paquete local en el entorno CPU documentado.')
    st.stop()

try:
    from app.recursos import preparar_recomendacion
    preparar_recomendacion()
    preferencias=api.list_preferences();usuarios=api.list_users()
except api.ErrorM3 as exc:
    st.error(str(exc));st.stop()

ETIQUETAS={'red':'Red neuronal · representante 0','popularidad':'Popularidad de entrenamiento',
           'knn':'kNN colaborativo seleccionado','preferencias':'Preferencias declaradas + popularidad'}
NOMBRES_PREF={p['id']:p['nombre'] for p in preferencias}


def mostrar_historial(h,key):
    if h.empty:st.info('Historial permitido vacío: este perfil no tiene contexto de entrenamiento.')
    else:
        st.dataframe(h[['destino']].rename(columns={'destino':'Destino observado en entrenamiento'}),
                     hide_index=True,width='stretch',key=key)
    st.caption('Contexto servido exclusivamente desde entrenamiento; no se muestran etiquetas reservadas, fechas o calificaciones supuestas.')


def mostrar_recomendaciones(df):
    # Capturar metadatos antes de crear una vista de columnas para presentación.
    m=dict(df.attrs['m3'])
    st.subheader('Recomendaciones')
    if m['modo']=='preferencias':
        st.info('Preferencias declaradas + popularidad: coincidencias Type con OR, ordenadas por frecuencias de entrenamiento. '
                'Esta política de producto no fue evaluada por el protocolo offline.')
    st.caption(f"Solicitado: {ETIQUETAS[m['modelo_solicitado']]}. Usado: {ETIQUETAS[m['modelo_efectivo']]}. "
               f"K solicitado: {m['k_solicitado']} · K efectivo: {m['k_efectivo']} · Candidatos elegibles: {m['cantidad_candidatos']}.")
    if m['respaldo']:
        razones={'sin_contexto':'el perfil no tiene contexto de entrenamiento',
                 'usuario_sin_embedding':'el perfil no tiene un embedding aprendido',
                 'sin_senal_colaborativa':'ningún candidato recibió señal colaborativa'}
        st.info('Respaldo de popularidad: '+razones[m['motivo_respaldo']]+'.')
    if df.empty:
        st.warning('No quedan coincidencias fuera del contexto conocido. Ajusta las preferencias; no se añadirán destinos de otro tipo.')
    else:
        if m['lista_reducida']:
            st.warning(f"Coincidencias disponibles: {m['k_efectivo']} para K={m['k_solicitado']}. La lista se conserva más corta, sin rellenos.")
        st.dataframe(df[['posicion','destino','tipo','score']].rename(columns={
            'posicion':'Posición','destino':'Destino','tipo':'Type del catálogo','score':'Score'}),hide_index=True,width='stretch')
    st.caption('Escala del score: '+m['escala_score']+'. No representa probabilidad de compra.')


existente,nuevo=st.tabs(['Usuario existente','Perfil nuevo y preferencias'])
with existente:
    user=st.selectbox('ID del perfil',usuarios,key='m3_usuario')
    historial=api.get_history(user);info=dict(historial.attrs['m3'])
    st.subheader('Historial permitido');mostrar_historial(historial,'m3_historial_existente')
    modelo=st.selectbox('Forma de recomendar',['red','popularidad','knn','preferencias'],format_func=ETIQUETAS.get,key='m3_modelo')
    if modelo=='red':st.caption('La semilla 0 fue fijada antes de evaluar; no se presenta como ganadora de prueba.')
    prefs=[]
    if modelo=='preferencias':
        prefs=st.multiselect('Type que te interesan',list(NOMBRES_PREF),format_func=NOMBRES_PREF.get,key='m3_prefs_existente')
        st.caption('Varias selecciones se combinan con OR. Sin selección se ofrece popularidad, excluyendo el contexto conocido.')
    disponibles=info['candidatos_disponibles']
    k=st.selectbox('Cantidad de destinos (K)',list(range(1,max(1,disponibles)+1)),
                   index=1 if disponibles>=2 else 0,key='m3_k_existente')
    st.caption('La comparación académica utilizó K=1 y K=2; el control admite solo cantidades disponibles para este perfil.')
    if st.button('Recomendar para este perfil',key='m3_recomendar_existente',type='primary',disabled=not disponibles and modelo!='preferencias'):
        try:
            valor={'user_id':user,'preferencias':prefs} if modelo=='preferencias' else user
            mostrar_recomendaciones(api.recommend(valor,k,modelo='popularidad' if modelo=='preferencias' else modelo,
                modo='preferencias' if modelo=='preferencias' else 'academico'))
        except api.ErrorM3 as exc:st.error(str(exc))

with nuevo:
    st.subheader('Preferencias declaradas + popularidad')
    st.write('Declara tus preferencias antes de recomendar. Se filtra por Type con OR y se ordenan las coincidencias por popularidad guardada.')
    vacio=api.get_history(None);mostrar_historial(vacio,'m3_historial_nuevo')
    prefs=st.multiselect('Type que prefieres',list(NOMBRES_PREF),format_func=NOMBRES_PREF.get,key='m3_prefs_nuevo')
    st.caption('Etiquetas originales del catálogo. Sin preferencias: popularidad global. No se aprende una personalización neuronal de este perfil.')
    k=st.selectbox('Cantidad solicitada (K)',list(range(1,vacio.attrs['m3']['catalogo_total']+1)),index=1,key='m3_k_nuevo')
    if st.button('Recomendar con mis preferencias',key='m3_recomendar_nuevo',type='primary'):
        try:mostrar_recomendaciones(api.recommend({'user_id':None,'preferencias':prefs},k))
        except api.ErrorM3 as exc:st.error(str(exc))
