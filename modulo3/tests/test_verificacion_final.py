"""Ejemplos manuales del verificador nuevo; sin carga o ajuste de modelos."""
import math
from pathlib import Path
import sys
import tempfile
import unittest

MODULO=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(MODULO/'tools'))
from verificar_evaluacion_final import calcular_manual, conservar


def ejemplo(relevantes):
    return {'usuarios':['u'],'candidatos':{'u':['A','B','C']},'relevantes':{'u':relevantes}}


class VerificacionFinalTest(unittest.TestCase):
    def test_un_objetivo_primero_segundo_ausente(self):
        e=ejemplo(['B']);cat=['A','B','C']
        primero,_=calcular_manual(e,{'u':['B','A','C']},1,cat)
        segundo,_=calcular_manual(e,{'u':['A','B','C']},2,cat)
        ausente,_=calcular_manual(e,{'u':['A','C','B']},2,cat)
        self.assertEqual((primero['precision'],primero['recall'],primero['ndcg']),(1,1,1))
        self.assertEqual((segundo['precision'],segundo['recall']),(.5,1))
        self.assertAlmostEqual(segundo['ndcg'],1/math.log2(3))
        self.assertEqual((ausente['precision'],ausente['recall'],ausente['ndcg']),(0,0,0))

    def test_multirrelevantes_y_sin_relevantes(self):
        cat=['A','B','C'];m,filas=calcular_manual(ejemplo(['A','B']),{'u':['C','A','B']},2,cat)
        self.assertEqual((m['precision'],m['recall']),(.5,.5))
        self.assertAlmostEqual(m['ndcg'],(1/math.log2(3))/(1+1/math.log2(3)))
        self.assertEqual(filas[0]['numero_relevantes'],2)
        vacio,_=calcular_manual(ejemplo([]),{'u':['A','B','C']},1,cat)
        self.assertIsNone(vacio['recall']);self.assertIsNone(vacio['ndcg'])
        self.assertEqual((vacio['usuarios_precision'],vacio['usuarios_recall_ndcg'],vacio['usuarios_sin_relevantes']),(1,0,1))

    def test_no_descarta_poblacion_ni_acepta_rankings_invalidos(self):
        e=ejemplo(['A']);cat=['A','B','C']
        for rank in [{},{'u':['A','A','C']},{'u':['A','B']},{'u':['A','B','D']}]:
            with self.assertRaises(ValueError):calcular_manual(e,rank,2,cat)
        for k in [0,True,4]:
            with self.assertRaises(ValueError):calcular_manual(e,{'u':cat},k,cat)

    def test_conserva_evidencia_y_rechaza_sobrescritura(self):
        padre=MODULO/'.runtime_eda/final';padre.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=padre) as tmp:
            p=Path(tmp);self.assertTrue(p.resolve().is_relative_to(padre.resolve()))
            self.assertFalse(p.is_symlink() or p.is_junction())
            rel=(p/'prueba.json').relative_to(MODULO).as_posix()
            conservar(rel,{'tecnico':1});antes=(p/'prueba.json').read_bytes()
            conservar(rel,{'tecnico':1});self.assertEqual((p/'prueba.json').read_bytes(),antes)
            with self.assertRaises(ValueError):conservar(rel,{'tecnico':2})
            self.assertEqual((p/'prueba.json').read_bytes(),antes)


if __name__=='__main__':unittest.main()
