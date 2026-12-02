"""Prueba pequeña de navegación real del motor Streamlit, sin carga de modelos durante la navegación. Reconciliado con M3 y la entrega remota de B."""
from pathlib import Path
import importlib.util
import argparse
import json
import os
import sys
import subprocess
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
os.environ['MPLCONFIGDIR'] = str(ROOT / '.runtime-integracion/matplotlib')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

from streamlit.testing.v1 import AppTest
from app.comun import estado_api, url_admitida

CON_RECURSOS=False
(ROOT / '.runtime-integracion').mkdir(exist_ok=True)


class CascaronTest(unittest.TestCase):
    def test_importaciones_fuera_de_la_raiz(self):
        codigo = ('from importlib.util import find_spec; import app.comun; '
                  'from modulo1.api import rutas; assert len(rutas()) == 16; '
                  'assert find_spec("modulo2.src.m2.modelos") is not None; '
                  'assert find_spec("modulo3") is not None')
        proceso = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', codigo],
                                 cwd=ROOT / '.runtime-integracion', capture_output=True, text=True)
        self.assertEqual(proceso.returncode, 0, proceso.stderr)

    def test_navegacion_tres_paginas_y_entregas_ausentes(self):
        app = AppTest.from_file(ROOT / 'app/Inicio.py', default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.title[0].value, 'Redes neuronales para decisiones')
        for numero, page, titulo in [(1, '1_demanda.py', 'Demanda y operación'), (2, '2_conduccion.py', 'Conducción'),
                                     (3, '3_recomendacion.py', 'Recomendación de destinos')]:
            app.switch_page('pages/' + page).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.title[0].value, titulo)
            if numero == 1:
                self.assertFalse(app.error)
                self.assertTrue(any(m.label == 'Flota pico (vehículos)' for m in app.metric))
            elif numero == 2:
                self.assertFalse(app.error)
                self.assertTrue(any('Esperando una imagen' in m.value for m in app.info))
            elif CON_RECURSOS:
                self.assertFalse(app.error)
                self.assertEqual(app.selectbox(key='m3_modelo').value,'red')
            else:
                self.assertTrue(any('ARTEFACTO_AUSENTE' in m.value for m in app.error))
        # La API de B importa torch; importar la biblioteca no equivale a cargar pesos.
        # La ausencia de carga al navegar se comprueba con torch.load en el test
        # de recepción; no exigir artificialmente que desaparezca la importación.
        from modulo2 import api as api_m2
        self.assertEqual(api_m2._modelo.cache_info().currsize,0,'Navegar no debe cargar pesos M2.')

    def test_api_ausente_o_dependencia_rota_no_rompe_la_pagina(self):
        self.assertEqual([estado_api(n) for n in (1, 2, 3)], ['localizada'] * 3)
        with patch('app.comun.importlib.util.find_spec', side_effect=ModuleNotFoundError(name='dependencia_interna')):
            self.assertEqual(estado_api(2), 'incompatible')
        with patch('app.comun.estado_api', return_value='incompatible'):
            app = AppTest.from_file(ROOT / 'app/Inicio.py', default_timeout=30).run()
            app.switch_page('pages/2_conduccion.py').run()
            self.assertFalse(app.exception)
            self.assertTrue(any('requiere revisión' in w.value for w in app.warning))

    def test_enlaces_pendientes_y_url_invalida(self):
        self.assertFalse(url_admitida('javascript:alert(1)'))
        self.assertFalse(url_admitida(''))
        self.assertFalse(url_admitida(123))
        self.assertTrue(url_admitida('https://example.org/reporte'))
        with patch('app.comun.cargar_enlaces', side_effect=OSError('archivo ausente')):
            app = AppTest.from_file(ROOT / 'app/Inicio.py', default_timeout=30).run()
            self.assertFalse(app.exception)
            self.assertTrue(any('Enlaces pendientes' in c.value for c in app.sidebar.caption))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--con-recursos',action='store_true')
    CON_RECURSOS=parser.parse_args().con_recursos
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CascaronTest)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    out = {'metodo': 'Streamlit AppTest; ejecución del motor, sin navegador manual',
           'con_recursos_locales': CON_RECURSOS, 'pruebas': result.testsRun, 'errores': len(result.errors), 'fallos': len(result.failures),
           'paginas': {'Inicio': 'Navegación a tres módulos', 'M1': 'Pronóstico y controles operativos conectados', 'M2': 'API y página conectadas; imagen de entrada requerida', 'M3': 'API y página; recursos privados o locales'},
           'carga_modelos_durante_navegacion': False, 'exito': result.wasSuccessful()}
    (ROOT / '.runtime-integracion' / ('app_revision_con_recursos.json' if CON_RECURSOS else 'app_revision_sin_recursos.json')).write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    sys.exit(not result.wasSuccessful())
