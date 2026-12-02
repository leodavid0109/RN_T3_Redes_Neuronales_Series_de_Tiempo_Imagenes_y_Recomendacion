"""Regresiones de integración y recepción privada; no entrenan modelos."""
import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from modulo3 import recursos
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]


def paquete(archivos):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for nombre, data in archivos.items():
            z.writestr(nombre, data)
    return base64.b64encode(buf.getvalue()).decode('ascii')


class RecursosPrivadosTest(unittest.TestCase):
    def preparar(self, raiz):
        # Mismas rutas de servicio, bytes artificiales independientes del estudio.
        nombres = json.loads((ROOT/'modulo3/serving/manifiesto.json').read_bytes())['archivos_sha256']
        files = {rel:('fixture '+rel).encode() for rel in nombres}
        (raiz/'serving').mkdir()
        (raiz/'serving/manifiesto.json').write_text(json.dumps({
            'archivos_sha256':{p:hashlib.sha256(b).hexdigest() for p,b in files.items()}}), encoding='utf-8')
        return files

    def test_recepcion_completa_e_idempotente(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);files=self.preparar(root)
            self.assertFalse(recursos.recursos_disponibles(root))
            self.assertEqual(recursos.aprovisionar(paquete(files),root)['archivos_recibidos'],8)
            self.assertTrue(recursos.recursos_disponibles(root))
            self.assertEqual(recursos.aprovisionar(paquete(files),root)['archivos_recibidos'],0)
            for rel,data in files.items():self.assertEqual((root/rel).read_bytes(),data)

    def test_corrupcion_no_deja_recepcion_parcial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);files=self.preparar(root);files[next(iter(files))]=b'alterado'
            with self.assertRaisesRegex(recursos.ErrorM3,'APROVISIONAMIENTO_INVALIDO'):
                recursos.aprovisionar(paquete(files),root)
            self.assertFalse((root/'data').exists())
            self.assertFalse((root/'models').exists())

    def test_ruta_extra_o_escape_rechazado(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);files=self.preparar(root);files['../fuera.txt']=b'no escribir'
            with self.assertRaises(recursos.ErrorM3):recursos.aprovisionar(paquete(files),root)
            self.assertFalse((root/'data').exists())

    def test_no_sobrescribe_recurso_local_distinto(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);files=self.preparar(root);rel=next(iter(files))
            target=root/rel;target.parent.mkdir(parents=True);target.write_bytes(b'conservar')
            with self.assertRaises(recursos.ErrorM3):recursos.aprovisionar(paquete(files),root)
            self.assertEqual(target.read_bytes(),b'conservar')
            self.assertFalse((root/'models').exists())


class DemandaIntegradaTest(unittest.TestCase):
    def test_api_instalada_desde_fuera_del_repositorio(self):
        codigo=('from modulo1 import api; assert len(api.rutas())==16; '
                'assert len(api.forecast(api.rutas()[0]["ruta"])["fechas"])==30; '
                'assert len(api.size_fleet(1)["detalle_diario"])==30')
        result=subprocess.run([sys.executable,'-B','-c',codigo],cwd=ROOT/'.runtime-integracion',
                              capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_controles_operativos_modifican_la_flota(self):
        at=AppTest.from_file(ROOT/'app/Inicio.py',default_timeout=40).run()
        at.switch_page('pages/1_demanda.py').run()
        self.assertFalse(at.exception);self.assertFalse(at.error)
        def valor(nombre):return next(m.value for m in at.metric if m.label==nombre)
        base=int(valor('Flota pico (vehículos)'))
        next(s for s in at.slider if s.label=='Ocupación objetivo').set_value(.7).run()
        menor_ocupacion=int(valor('Flota pico (vehículos)'))
        self.assertGreater(menor_ocupacion,base)
        at.radio[0].set_value('p90').run()
        self.assertGreater(int(valor('Flota pico (vehículos)')),menor_ocupacion)
        self.assertFalse(at.exception);self.assertFalse(at.error)


if __name__=='__main__':unittest.main(verbosity=2)
