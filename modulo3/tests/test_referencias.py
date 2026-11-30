"""Casos manuales y controles del experimento, sin métricas de prueba."""
import copy
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

MODULO = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(MODULO / 'src'))
from m3.referencias import ajustar_popularidad, ajustar_knn, matriz_binaria, puntuar, guardar_modelo, cargar_modelo
from m3.paquete import cargar_paquete
from m3.experimento_referencias import preparar, buscar, seleccionar, evaluar_dev, repetir_dev
from m3.evaluacion import ordenar_scores, evaluar_rankings
from m3.datos import json_bytes


def train_toy():
    return [{'UserID': u, 'GrupoDescriptivoID': g, 'positivo': 1}
            for u, g in [('u1', 'A'), ('u1', 'B'), ('u2', 'A'), ('u2', 'C'), ('u3', 'B')]]


class ReferenciasManualTest(unittest.TestCase):
    def test_popularidad_usuarios_distintos_incluso_si_se_repite_fila(self):
        rows = train_toy(); rows.append(rows[0].copy())
        model = ajustar_popularidad(rows, ['A', 'B', 'C'])
        self.assertEqual(model['frecuencias'], [2, 2, 1])
        self.assertEqual(model['pares_train'], 5)
        pred = puntuar(model, {'nuevo': {'contexto': [], 'candidatos': ['C', 'A', 'B']}})
        self.assertEqual(pred['scores']['nuevo'], {'C': 1, 'A': 2, 'B': 2})
        self.assertEqual(pred['respaldo']['usuarios_respaldo'], 0)

    def test_coseno_soporte_contraccion_y_suma_manual(self):
        model = ajustar_knn(train_toy(), ['A', 'B', 'C'], 2, 0)
        self.assertEqual(model['soporte_compartido'], [[2, 1, 1], [1, 2, 0], [1, 0, 1]])
        self.assertEqual(model['coseno'][0][1], .5)
        self.assertAlmostEqual(model['coseno'][0][2], 1 / math.sqrt(2))
        self.assertEqual([model['similitud'][i][i] for i in range(3)], [0, 0, 0])
        q = {'u': {'contexto': ['A'], 'candidatos': ['B', 'C']}}
        p = puntuar(model, q)['scores']['u']
        self.assertEqual(p['B'], .5); self.assertAlmostEqual(p['C'], 1 / math.sqrt(2))
        self.assertNotEqual(p['B'], 1); self.assertNotEqual(p['B'], p['C'])
        shrink = ajustar_knn(train_toy(), ['A', 'B', 'C'], 2, 5)
        p = puntuar(shrink, q)['scores']['u']
        self.assertAlmostEqual(p['B'], 1 / 12); self.assertAlmostEqual(p['C'], 1 / (6 * math.sqrt(2)))
        self.assertEqual(shrink['similitud'][1][2], 0)

    def test_respaldo_ambos_motivos_y_ceros_parciales(self):
        aislado = [{'UserID': 'u'+g, 'GrupoDescriptivoID': g, 'positivo': 1} for g in ['A', 'B', 'C']]
        model = ajustar_knn(aislado, ['A', 'B', 'C'], 1, 0)
        p = puntuar(model, {'frio': {'contexto': [], 'candidatos': ['A', 'B', 'C']},
                            'sin': {'contexto': ['A'], 'candidatos': ['B', 'C']}})
        self.assertEqual(p['respaldo']['usuarios_respaldo'], 2)
        self.assertEqual(p['respaldo']['motivos']['sin_contexto'], 1)
        self.assertEqual(p['respaldo']['motivos']['sin_senal_colaborativa'], 1)
        self.assertEqual(p['scores']['sin'], {'B': 1, 'C': 1})
        p = puntuar(ajustar_knn(train_toy(), ['A', 'B', 'C'], 2, 0),
                    {'u': {'contexto': ['B'], 'candidatos': ['A', 'C']}})
        self.assertEqual(p['scores']['u'], {'A': .5, 'C': 0})
        self.assertEqual(p['respaldo']['usuarios_respaldo'], 0)

    def test_vecinos_y_rankings_desempate_determinista_sin_etiquetas(self):
        rows = train_toy()[:-1]
        model = ajustar_knn(rows, ['A', 'B', 'C'], 1, 0)
        self.assertEqual(model['vecinos_por_candidato']['A'], ['B'])
        model = ajustar_popularidad(train_toy(), ['A', 'B', 'C'])
        q = {'u': {'contexto': [], 'candidatos': ['C', 'B', 'A']}}
        pred = puntuar(model, q)
        c = {'protocolo_sha256': 'manual', 'K': [1, 2], 'catalogo': ['A', 'B', 'C'], 'cohortes': {
            'warm_dev': {'usuarios': ['u'], 'contexto': {'u': []}, 'candidatos': {'u': ['A', 'B', 'C']}, 'relevantes': {'u': ['A']}}}}
        ranking = ordenar_scores(c, pred['scores'], 'warm_dev', 'manual')
        self.assertEqual(ranking['u'], ['A', 'B', 'C'])
        c2 = copy.deepcopy(c); c2['cohortes']['warm_dev']['relevantes']['u'] = ['C']
        self.assertEqual(ranking, ordenar_scores(c2, puntuar(model, q)['scores'], 'warm_dev', 'manual'))
        self.assertEqual(evaluar_rankings(c, ranking, 'warm_dev', 'manual')['metricas_por_K']['1']['ndcg'], 1)
        self.assertEqual(evaluar_rankings(c2, ranking, 'warm_dev', 'manual')['metricas_por_K']['1']['ndcg'], 0)
        with self.assertRaises(ValueError): puntuar(model, {'u': {**q['u'], 'relevantes': ['C']}})

    def test_persistencia_json_no_reajusta_y_rechaza_contextos_invalidos(self):
        padre = MODULO / '.runtime_eda/referencias'; padre.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=padre) as d:
            self.assertTrue(Path(d).resolve().is_relative_to(padre.resolve()))
            self.assertFalse(Path(d).is_symlink() or (hasattr(Path(d), 'is_junction') and Path(d).is_junction()))
            ruta = str((Path(d) / 'modelo.json').relative_to(MODULO))
            m = ajustar_knn(train_toy(), ['A', 'B', 'C'], 2, 0, {'test': True})
            guardar_modelo(ruta, m)
            with patch('m3.referencias.ajustar_knn', side_effect=AssertionError('No reajustar')):
                cargado = cargar_modelo(ruta, {'test': True})
            self.assertEqual(json_bytes(m), json_bytes(cargado))
            q = {'u': {'contexto': ['A'], 'candidatos': ['B', 'C']}}
            self.assertEqual(puntuar(m, q), puntuar(cargado, q))
            with self.assertRaises(ValueError): cargar_modelo(ruta, {'test': False})
        for q in [{'contexto': ['A'], 'candidatos': ['A', 'B']}, {'contexto': [], 'candidatos': ['A', 'A']},
                  {'contexto': [], 'candidatos': ['X']}]:
            with self.assertRaises(ValueError): puntuar(m, {'u': q})

    def test_desempate_seleccion_no_consulta_otra_metrica(self):
        def intento(k, l, ndcg2):
            return {'familia': 'item_knn', 'estado': 'completo', 'configuracion': {'vecinos': k, 'contraccion': l},
                    'metricas': {'1': {'ndcg': .5}, '2': {'ndcg': ndcg2}}}
        rows = [intento(2, 0, 1), intento(1, 10, 1), intento(1, 0, 0)]
        self.assertEqual(seleccionar(rows)['configuracion'], {'vecinos': 1, 'contraccion': 0})


class ReferenciasProtocoloTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg, cls.p, cls.meta = preparar()

    def test_consumo_no_abre_zip_ni_expone_test(self):
        with patch('zipfile.ZipFile', side_effect=AssertionError('No originales')):
            p = cargar_paquete()
        self.assertEqual(len(p['train']), 552)
        self.assertEqual(set(p['contrato_dev']['cohortes']), {'warm_dev'})
        train_set = {(r['UserID'], r['GrupoDescriptivoID']) for r in p['train']}
        e = p['contrato_dev']['cohortes']['warm_dev']
        self.assertFalse(train_set & {(u, g) for u in e['usuarios'] for g in e['relevantes'][u]})
        users, X = matriz_binaria(p['train'], p['grupos'])
        self.assertEqual(sum(map(sum, X)), 552)
        for u in e['usuarios']:
            for g in e['relevantes'][u]:
                self.assertEqual(X[users.index(u)][p['grupos'].index(g)], 0)

    def test_candidatos_completos_evaluador_y_reproducibilidad_presupuesto(self):
        a, ma, pa = buscar(self.cfg, self.p, self.meta)
        b, mb, pb = buscar(self.cfg, self.p, self.meta)
        self.assertEqual(len(a), 13); self.assertTrue(all(r['estado'] == 'completo' for r in a))
        self.assertEqual(ma, mb); self.assertEqual(pa, pb)
        for x, y in zip(a, b):
            self.assertEqual(x['metricas'], y['metricas']); self.assertEqual(x['respaldo'], y['respaldo'])
        e = self.p['contrato_dev']['cohortes']['warm_dev']
        for pred in pa.values():
            self.assertEqual(set(pred['rankings']), set(e['usuarios']))
            for u, rank in pred['rankings'].items():
                self.assertEqual(len(rank), len(set(rank)))
                self.assertEqual(set(rank), set(e['candidatos'][u]))
                self.assertFalse(set(rank) & set(e['contexto'][u]))
        otro = copy.deepcopy(self.p); otro['contrato_dev']['cohortes']['warm_test'] = {}
        with self.assertRaises(ValueError): evaluar_dev(ma['popularidad'], otro)

    def test_carga_de_artefactos_repite_dev_sin_reajustar(self):
        with patch('m3.experimento_referencias.ajustar_knn', side_effect=AssertionError('No reajustar')), \
             patch('m3.experimento_referencias.ajustar_popularidad', side_effect=AssertionError('No reajustar')):
            resultado = repetir_dev()
        self.assertEqual(resultado['cohorte'], 'warm_dev')
        self.assertFalse(resultado['reajuste'])
        self.assertTrue(all(r['coincide_con_ajuste'] for r in resultado['modelos'].values()))


if __name__ == '__main__':
    unittest.main()
