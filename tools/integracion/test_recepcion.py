"""Recepción técnica con imagen geométrica propia; no mide desempeño predictivo."""
from contextlib import ExitStack
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw, ImageOps, UnidentifiedImageError
import torch
from streamlit.testing.v1 import AppTest
from modulo2 import api as m2
from modulo3 import api as m3, servicio

ROOT=Path(__file__).resolve().parents[2]


def imagen_tecnica():
    """JPEG asimétrico, EXIF6: 80x48 se orienta a 48x80; sin personas/dataset."""
    im=Image.new('RGB',(80,48),'navy');d=ImageDraw.Draw(im)
    d.rectangle((0,0,26,24),fill='yellow');d.rectangle((40,15,79,47),fill='cyan')
    exif=Image.Exif();exif[274]=6
    out=io.BytesIO();im.save(out,format='JPEG',quality=95,exif=exif)
    return out.getvalue()


class M2RecepcionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.contexto=ExitStack();cls.addClassCleanup(cls.contexto.close)
        for name in ['torch.optim.AdamW','torch.optim.SGD','torch.hub.download_url_to_file',
                     'torch.hub.load_state_dict_from_url']:
            cls.contexto.enter_context(patch(name,side_effect=AssertionError('No entrenar ni descargar: '+name)))
        m2._modelo.cache_clear()
        cls.carga=cls.contexto.enter_context(patch('torch.load',wraps=torch.load))
        cls.bytes=imagen_tecnica();cls.resultado=m2.predict(cls.bytes)
        cls.estado={k:v.detach().clone() for k,v in m2._modelo().state_dict().items()}

    @classmethod
    def tearDownClass(cls):
        # Incluye los forwards/Grad-CAM y las interacciones de página posteriores.
        for k,v in cls.estado.items():
            if not torch.equal(v,m2._modelo().state_dict()[k]):
                raise AssertionError('La interacción modificó parámetros/buffers: '+k)

    def test_01_preprocesamiento_exif_rgb_jpeg_y_normalizacion(self):
        orientada,x=m2.preprocesar(self.bytes)
        self.assertEqual(orientada.size,(48,80));self.assertEqual(orientada.mode,'RGB')
        self.assertEqual(tuple(x.shape),(1,3,224,224));self.assertEqual(x.dtype,torch.float32)
        self.assertTrue(torch.isfinite(x).all())
        with Image.open(io.BytesIO(self.bytes)) as src:
            esperada=src.transpose(Image.Transpose.ROTATE_270).convert('RGB')
        np.testing.assert_array_equal(np.asarray(orientada),np.asarray(esperada))
        buf=io.BytesIO();esperada.resize((224,224),Image.Resampling.BICUBIC).save(buf,format='JPEG',quality=90,optimize=True)
        buf.seek(0)
        with Image.open(buf) as dec:
            arr=np.asarray(dec.convert('RGB'),dtype=np.float32)/255.
        esperado=(torch.from_numpy(arr).permute(2,0,1)-torch.tensor([.485,.456,.406])[:,None,None])/torch.tensor([.229,.224,.225])[:,None,None]
        torch.testing.assert_close(x[0],esperado,rtol=0,atol=0)

    def test_02_contrato_cpu_probabilidades_y_gradcam(self):
        r=self.resultado;p=r['probabilidades'];cam=r['gradcam']
        self.assertEqual(set(p),set(m2.CLASES));self.assertIn(r['clase'],m2.CLASES)
        self.assertTrue(all(np.isfinite(v) and 0<=v<=1 for v in p.values()))
        self.assertAlmostEqual(sum(p.values()),1.,delta=1e-6)
        self.assertEqual(r['clase'],max(m2.CLASES,key=p.get))
        self.assertIs(type(r['alerta']),bool)
        self.assertEqual(r['clase_explicada'],r['clase'])
        self.assertEqual(r['tamano_orientado'],(48,80));self.assertEqual(cam.shape,(80,48))
        self.assertEqual(cam.dtype,np.float32);self.assertTrue(np.isfinite(cam).all())
        self.assertTrue((cam>=0).all() and (cam<=1).all())
        self.assertFalse(m2._modelo().training)
        self.assertTrue(all(p.device.type=='cpu' for p in [*m2._modelo().parameters(),*m2._modelo().buffers()]))
        # Control geométrico independiente: orientar el JPEG primero elimina EXIF,
        # con los mismos píxeles y mapa (PNG sin pérdida para no añadir recompresión).
        im,_=m2.preprocesar(self.bytes);buf=io.BytesIO();im.save(buf,format='PNG')
        otra=m2.predict(buf.getvalue())
        np.testing.assert_allclose(cam,otra['gradcam'],atol=1e-6,rtol=0)

    def test_03_politica_guardada_limite_inclusivo_y_sin_actualizacion(self):
        r=self.resultado
        doc=json.loads(m2.EVALUACION.read_bytes())
        esperado=doc['alertas']['elegidos']['supuesta_costo20']['umbral_elegido_en_validacion']
        self.assertEqual(r['umbral'],esperado)
        self.assertAlmostEqual(r['puntaje_alerta'],1-r['probabilidades']['conduccion_segura'])
        self.assertEqual(r['alerta'],r['puntaje_alerta']>=r['umbral'])
        limite=m2.predict(self.bytes,umbral=r['puntaje_alerta'])
        self.assertTrue(limite['alerta'],'La política documentada usa >=, sin seleccionar un umbral nuevo.')
        self.assertEqual(self.carga.call_count,1)
        self.assertEqual(self.carga.call_args.kwargs['map_location'],'cpu')
        self.assertTrue(self.carga.call_args.kwargs['weights_only'])
        for k,v in self.estado.items():self.assertTrue(torch.equal(v,m2._modelo().state_dict()[k]),k)

    def test_04_entradas_invalidas_y_mensaje_de_pagina(self):
        for umbral in [-1,2,float('nan')]:
            with self.assertRaises(ValueError):m2.predict(self.bytes,umbral)
        with self.assertRaises(UnidentifiedImageError):m2.predict(b'fixture que no es imagen')
        with patch('streamlit.file_uploader',return_value=io.BytesIO(b'fixture que no es imagen')):
            at=AppTest.from_file(ROOT/'app/Inicio.py',default_timeout=45).run()
            at.switch_page('pages/2_conduccion.py').run()
        self.assertFalse(at.exception)
        self.assertTrue(any('No se pudo procesar la imagen' in e.value for e in at.error))

    def test_05_pagina_con_api_real_y_bytes_en_memoria(self):
        with patch('streamlit.file_uploader',return_value=io.BytesIO(self.bytes)):
            at=AppTest.from_file(ROOT/'app/Inicio.py',default_timeout=45).run()
            at.switch_page('pages/2_conduccion.py').run()
        self.assertFalse(at.exception)
        self.assertTrue(any('Clase asignada:' in e.value for e in at.subheader))
        self.assertFalse(any('No se pudo' in e.value for e in at.error))
        self.assertTrue(any('ALERTA' in e.value for e in at.error) or any('Sin alerta' in e.value for e in at.success))


class NavegacionTest(unittest.TestCase):
    def test_navegacion_con_caches_frias_no_carga_pesos(self):
        m2._modelo.cache_clear();servicio._red.cache_clear()
        with patch('torch.load',side_effect=AssertionError('No cargar pesos al navegar')):
            at=AppTest.from_file(ROOT/'app/Inicio.py',default_timeout=45).run()
            for p in ['pages/1_demanda.py','pages/2_conduccion.py','pages/3_recomendacion.py']:
                at.switch_page(p).run();self.assertFalse(at.exception)
        self.assertEqual(m2._modelo.cache_info().currsize,0)
        self.assertEqual(servicio._red.cache_info().currsize,0)


if __name__=='__main__':unittest.main(verbosity=2)
