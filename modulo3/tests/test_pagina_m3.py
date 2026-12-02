"""Streamlit AppTest: interacción real del motor, sin evaluación experimental."""
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from modulo3 import api, servicio

ROOT=Path(__file__).absolute().parents[2]


def pagina():
    at=AppTest.from_file(ROOT/'app/Inicio.py',default_timeout=40).run()
    return at.switch_page('pages/3_recomendacion.py').run()


class PaginaM3Test(unittest.TestCase):
    def test_01_inicial_y_consulta_neuronal(self):
        at=pagina();self.assertFalse(at.exception)
        self.assertEqual(at.selectbox(key='m3_modelo').value,'red')
        at.button(key='m3_recomendar_existente').click().run()
        self.assertFalse(at.exception);self.assertFalse(at.error)
        self.assertTrue(any('Usado: Red neuronal' in c.value for c in at.caption))
        self.assertTrue(any('Score' in d.value.columns and len(d.value)==2 for d in at.dataframe))

    def test_02_nuevo_prefiere_Beach_lista_reducida_sin_red(self):
        with patch.object(servicio,'red',side_effect=AssertionError('No red para preferencias')):
            at=pagina();at.multiselect(key='m3_prefs_nuevo').set_value(['type:Beach']).run()
            at.button(key='m3_recomendar_nuevo').click().run()
        self.assertFalse(at.exception);self.assertFalse(at.error)
        self.assertTrue(any('lista se conserva más corta' in w.value for w in at.warning))
        self.assertTrue(any('Usado: Popularidad' in c.value for c in at.caption))
        self.assertTrue(any('Type del catálogo' in d.value.columns and d.value['Type del catálogo'].tolist()==['Beach'] for d in at.dataframe))

    def test_03_preferencias_existente_pueden_devolver_vacio(self):
        b=servicio.base();tipo=b['por_grupo'][b['contexto']['1'][0]]['Type']
        at=pagina();at.selectbox(key='m3_modelo').set_value('preferencias').run()
        at.multiselect(key='m3_prefs_existente').set_value(['type:'+tipo]).run()
        at.button(key='m3_recomendar_existente').click().run()
        self.assertFalse(at.exception);self.assertTrue(any('No quedan coincidencias' in w.value for w in at.warning))

    def test_04_K_se_ajusta_al_contexto_y_respaldo_se_explica(self):
        b=servicio.base();u=next(u for u,h in b['contexto'].items() if len(h)==4)
        at=pagina();at.selectbox(key='m3_usuario').set_value(u).run()
        self.assertEqual(at.selectbox(key='m3_k_existente').value,1)
        vacio=api.list_users(con_contexto=False)[0]
        at.selectbox(key='m3_usuario').set_value(vacio).run();at.button(key='m3_recomendar_existente').click().run()
        self.assertFalse(at.exception);self.assertTrue(any('Respaldo de popularidad' in m.value for m in at.info))

    def test_05_artefactos_ausentes_se_explican(self):
        with patch.object(api,'list_preferences',side_effect=api.ErrorM3('ARTEFACTO_AUSENTE','Fixture controlado')):
            at=pagina()
        self.assertFalse(at.exception);self.assertTrue(any('ARTEFACTO_AUSENTE' in e.value for e in at.error))

    def test_06_estado_real_M1_M2_y_navegacion_sin_cargar_M3(self):
        with patch.object(servicio,'red',side_effect=AssertionError('No cargar desde navegación')):
            at=AppTest.from_file(ROOT/'app/Inicio.py',default_timeout=40).run()
            self.assertTrue(any('Destinos recomienda' in m.value for m in at.info))
            at.switch_page('pages/1_demanda.py').run()
            self.assertFalse(at.exception);self.assertFalse(at.error)
            self.assertTrue(any(m.label=='Flota pico (vehículos)' for m in at.metric))
            at.switch_page('pages/2_conduccion.py').run()
            self.assertFalse(at.exception)
            self.assertTrue(any('Esperando una imagen' in m.value for m in at.info))


if __name__=='__main__':unittest.main()
