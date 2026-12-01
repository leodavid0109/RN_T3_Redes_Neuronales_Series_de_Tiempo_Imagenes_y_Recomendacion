"""Ejemplos manuales independientes del dataset y de cualquier modelo."""
import copy
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1] / 'src'))
from m3.evaluacion import evaluar_rankings, ordenar_scores


def contrato(relevantes=None):
    return {'protocolo_sha256': 'ejemplo_manual', 'catalogo': ['A', 'B', 'C'], 'K': [1, 2],
            'cohortes': {'manual': {'usuarios': ['u'], 'contexto': {'u': []},
                         'candidatos': {'u': ['A', 'B', 'C']}, 'relevantes': {'u': ['B'] if relevantes is None else relevantes}}}}


class EvaluacionTest(unittest.TestCase):
    def evaluar(self, lista, relevantes=None, K=None):
        return evaluar_rankings(contrato(relevantes), {'u': lista}, 'manual', 'ejemplo_manual', K)

    def test_primero_segundo_y_ausente(self):
        primero = self.evaluar(['B', 'A', 'C'])['metricas_por_K']
        segundo = self.evaluar(['A', 'B', 'C'])['metricas_por_K']
        ausente = self.evaluar(['A', 'C', 'B'])['metricas_por_K']
        self.assertEqual(primero['1']['precision'], 1)
        self.assertEqual(primero['2']['precision'], 0.5)
        self.assertEqual(primero['2']['recall'], 1)
        self.assertAlmostEqual(segundo['2']['ndcg'], 1 / math.log2(3))
        self.assertEqual(segundo['1']['ndcg'], 0)
        self.assertEqual(ausente['2']['recall'], 0)
        self.assertEqual(ausente['2']['ndcg'], 0)

    def test_ideal_multirrelevante_y_cobertura(self):
        r = self.evaluar(['C', 'B', 'A'], ['A', 'B'])['metricas_por_K']['2']
        self.assertAlmostEqual(r['ndcg'], (1 / math.log2(3)) / (1 + 1 / math.log2(3)))
        self.assertEqual(r['recall'], 0.5)
        self.assertEqual(r['denominador_catalogo'], 3)
        self.assertEqual(r['cobertura_catalogo'], 2 / 3)

    def test_sin_relevantes_no_se_oculta_en_cero(self):
        r = self.evaluar(['A', 'B', 'C'], [])['metricas_por_K']['1']
        self.assertIsNone(r['recall']); self.assertIsNone(r['ndcg'])
        self.assertEqual(r['usuarios_sin_relevantes'], 1)
        self.assertEqual(r['usuarios_recall_ndcg'], 0)
        self.assertEqual(r['precision'], 0)

    def test_desempate_fijo_y_scores_incompletos(self):
        c = contrato()
        self.assertEqual(ordenar_scores(c, {'u': {'C': 1.0, 'B': 1.0, 'A': 1.0}}, 'manual', 'ejemplo_manual')['u'], ['A', 'B', 'C'])
        for scores in [{'u': {'A': 1}}, {'u': {'A': 1, 'B': float('nan'), 'C': 1}}, {}]:
            with self.assertRaises(ValueError):
                ordenar_scores(c, scores, 'manual', 'ejemplo_manual')

    def test_rechaza_rankings_y_K_invalidos(self):
        for rank in [['A', 'A', 'B'], ['A', 'B'], ['A', 'B', 'D']]:
            with self.assertRaises(ValueError):
                self.evaluar(rank)
        for k in [[0], [True], [1, 1], [4], []]:
            with self.assertRaises(ValueError):
                self.evaluar(['A', 'B', 'C'], K=k)
        with self.assertRaises(ValueError):
            evaluar_rankings(contrato(), {}, 'manual', 'ejemplo_manual')
        with self.assertRaises(ValueError):
            evaluar_rankings(contrato(), {'u': ['A', 'B', 'C']}, 'manual', 'otro_protocolo')


if __name__ == '__main__':
    unittest.main()
