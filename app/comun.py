"""Presentación común; no carga modelos ni implementa decisiones científicas."""
from pathlib import Path
import importlib.util
import tomllib
from urllib.parse import urlparse

import streamlit as st

APP = Path(__file__).resolve().parent
PAGINAS = [('Inicio.py', 'Inicio', '🏠'), ('pages/1_demanda.py', 'Demanda y operación', '🚌'),
           ('pages/2_conduccion.py', 'Conducción', '🚦'), ('pages/3_recomendacion.py', 'Recomendación de destinos', '🧭')]
ENLACES = [('reporte', 'Reporte'), ('video_promocional', 'Video promocional'),
           ('video_a', 'Video de A'), ('video_b', 'Video de B'), ('video_c', 'Video de C')]


def estado_api(numero):
    """Solo localiza el módulo público: no ejecuta su API ni carga artefactos."""
    nombre = f'modulo{numero}.api'
    try:
        encontrado = importlib.util.find_spec(nombre) is not None
    except ModuleNotFoundError as exc:
        if exc.name not in {f'modulo{numero}', nombre}:
            return 'incompatible'
        encontrado = False
    except (ImportError, ValueError):
        return 'incompatible'
    return 'localizada' if encontrado else 'pendiente'


def cargar_enlaces():
    with (APP / 'enlaces.toml').open('rb') as f:
        return tomllib.load(f)


def url_admitida(url):
    if not isinstance(url, str):
        return False
    parsed = urlparse(url)
    return parsed.scheme in {'http', 'https'} and bool(parsed.netloc)


def preparar_pagina(titulo, icono):
    st.set_page_config(page_title=f'{titulo} · Redes neuronales UNAL', page_icon=icono, layout='wide')
    st.markdown('<style>.block-container{max-width:1120px;padding-top:2rem} '
                '[data-testid="stSidebar"]{border-right:1px solid #DFE9E5}</style>', unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('### Redes neuronales\nTrabajo 3 · UNAL')
        st.caption('Demanda, conducción y destinos')
        for ruta, etiqueta, emoji in PAGINAS:
            st.page_link(ruta, label=etiqueta, icon=emoji)
        st.divider()
        st.caption('Entregables')
        try:
            enlaces = cargar_enlaces()
            for clave, etiqueta in ENLACES:
                url = enlaces.get(clave, '')
                if url and url_admitida(url):
                    st.link_button(etiqueta, url)
                elif url:
                    st.caption(f'{etiqueta}: enlace pendiente de corregir')
                else:
                    st.caption(f'{etiqueta}: pendiente')
        except (OSError, tomllib.TOMLDecodeError):
            st.caption('Enlaces pendientes de configurar')
    st.title(titulo)
    st.caption('Proyecto académico · modelos guardados, sin reentrenamiento al consultar')


def mostrar_entrega(numero, responsable):
    estado = estado_api(numero)
    if estado == 'pendiente':
        st.info(f'Pendiente de entrega de API · Módulo {numero} · Responsable: {responsable}.')
    elif estado == 'localizada':
        st.warning('API localizada. Conexión funcional pendiente de verificar con su responsable.')
    else:
        st.warning('La API no puede localizarse correctamente. Se requiere revisión de su responsable.')
    st.caption('Esta página no genera resultados simulados. La recepción funcional se comprobará por separado.')
    return estado
