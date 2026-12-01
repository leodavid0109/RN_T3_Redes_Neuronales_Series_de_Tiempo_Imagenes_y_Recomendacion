"""Controles de recepción con bytes de fixture, nunca datos del estudio."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('receptor',Path(__file__).with_name('recibir_recursos_m3.py'))
receptor=importlib.util.module_from_spec(spec);spec.loader.exec_module(receptor)


class RecepcionTest(unittest.TestCase):
    def preparar(self,root):
        src=root/'origen';dst=root/'proyecto/modulo3'
        src.mkdir();(dst/'serving').mkdir(parents=True)
        files={'a.json':b'fixture A','b.json':b'fixture B'}
        mf={'archivos_sha256':{p:hashlib.sha256(data).hexdigest() for p,data in files.items()}}
        for p,data in files.items():(src/p).write_bytes(data)
        (dst/'serving/manifiesto.json').write_text(json.dumps(mf),encoding='utf-8')
        return src,dst

    def test_recepcion_idempotente(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src,dst=self.preparar(root)
            with patch.object(receptor,'ROOT',root/'proyecto'):
                for _ in range(2):self.assertEqual(receptor.recibir(src,dst)['artefactos_verificados'],2)
            self.assertEqual((dst/'a.json').read_bytes(),b'fixture A')

    def test_huella_incorrecta_no_deja_copia_parcial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src,dst=self.preparar(root);(src/'b.json').write_bytes(b'alterado')
            with patch.object(receptor,'ROOT',root/'proyecto'):
                with self.assertRaisesRegex(ValueError,'Huella distinta'):receptor.recibir(src,dst)
            self.assertFalse((dst/'a.json').exists())

    def test_destino_distinto_se_conserva(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src,dst=self.preparar(root);(dst/'b.json').write_bytes(b'ajeno')
            with patch.object(receptor,'ROOT',root/'proyecto'):
                with self.assertRaisesRegex(ValueError,'no sobrescribir'):receptor.recibir(src,dst)
            self.assertEqual((dst/'b.json').read_bytes(),b'ajeno')
            self.assertFalse((dst/'a.json').exists())


if __name__=='__main__':unittest.main(verbosity=2)
