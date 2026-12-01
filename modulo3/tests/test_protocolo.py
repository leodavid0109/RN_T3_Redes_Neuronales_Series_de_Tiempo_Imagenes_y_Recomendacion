"""Controles del principal sobre originales y perturbaciones pequeñas."""
import copy
import json
import sys
import unittest
from pathlib import Path

MODULO = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(MODULO / 'src'))
from m3.datos import cargar_originales, json_bytes
from m3.particiones import construir, verificar_plan


class ParticionesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((MODULO / 'configs/particiones.json').read_bytes())
        cls.tablas, cls.mapa, cls.catalogo, _, _ = cargar_originales()
        cls.plan = construir(cls.tablas, cls.mapa, cls.catalogo, cls.cfg)

    def test_reconciliacion_integridad_y_repeticion(self):
        p = self.plan
        self.assertTrue(all(p['controles'].values()))
        self.assertEqual(p['resumen']['train']['usuarios'], len({x['UserID'] for x in p['train']}))
        self.assertEqual(sum(p['resumen']['segmentos_train_por_contexto'].values()), p['resumen']['train']['usuarios'])
        self.assertEqual(len(p['trazas']), len(self.tablas['historial']))
        self.assertEqual(sum(len(e['relevantes'][u]) for e in p['evaluacion']['cohortes'].values() for u in e['usuarios']) + len(p['train']), len(p['pares']))
        otra = construir(self.tablas, self.mapa, self.catalogo, self.cfg)
        self.assertEqual(json_bytes(p), json_bytes(otra))

    def test_no_usa_resenas_perfiles_rating_o_fechas_para_asignar(self):
        tablas = copy.deepcopy(self.tablas)
        tablas['resenas'] = []
        tablas['usuarios'] = [{'UserID': u['UserID']} for u in tablas['usuarios']]
        for h in tablas['historial']:
            h['ExperienceRating'] = 'valor_no_utilizado'; h['VisitDate'] = 'fecha_no_utilizada'
        otro = construir(tablas, self.mapa, self.catalogo, self.cfg)
        self.assertEqual(otro['pares'], self.plan['pares'])
        self.assertEqual(otro['evaluacion'], self.plan['evaluacion'])

    def test_detecta_contexto_cold_y_objetivos_fuera_candidatos(self):
        p = copy.deepcopy(self.plan); e = p['evaluacion']['cohortes']['cold_test']; u = e['usuarios'][0]
        e['contexto'][u] = [e['relevantes'][u][0]]
        with self.assertRaises(ValueError):
            verificar_plan(p, self.tablas, self.mapa, self.cfg)
        p = copy.deepcopy(self.plan); e = p['evaluacion']['cohortes']['warm_test']; u = e['usuarios'][0]
        e['candidatos'][u].remove(e['relevantes'][u][0])
        with self.assertRaises(ValueError):
            verificar_plan(p, self.tablas, self.mapa, self.cfg)

    def test_detecta_variante_de_par_repartida_y_duplicados_train(self):
        p = copy.deepcopy(self.plan); p['trazas'][0]['particion'] = 'otra'
        with self.assertRaises(ValueError):
            verificar_plan(p, self.tablas, self.mapa, self.cfg)
        p = copy.deepcopy(self.plan); p['train'].append(p['train'][0].copy())
        with self.assertRaises(ValueError):
            verificar_plan(p, self.tablas, self.mapa, self.cfg)

    def test_detecta_mapa_incompleto(self):
        p = copy.deepcopy(self.plan); p['mapa_destinos'].pop()
        with self.assertRaises(ValueError):
            verificar_plan(p, self.tablas, self.mapa, self.cfg)

    def test_no_busca_semillas_ni_ejecuta_sensibilidad(self):
        cfg = copy.deepcopy(self.cfg); cfg['sensibilidad']['habilitada'] = True
        with self.assertRaises(ValueError):
            construir(self.tablas, self.mapa, self.catalogo, cfg)


if __name__ == '__main__':
    unittest.main()
