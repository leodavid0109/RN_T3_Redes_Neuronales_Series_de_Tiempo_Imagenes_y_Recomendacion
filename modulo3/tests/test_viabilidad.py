"""Casos artificiales pequeños; no generan datos ni splits del proyecto."""
import importlib.util
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).absolute().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
try:
    SPEC = importlib.util.spec_from_file_location('auditoria_viabilidad_m3', TOOLS / 'auditar_viabilidad.py')
    audit = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(audit)
finally:
    sys.path.pop(0)


class ViabilidadTest(unittest.TestCase):
    def test_clave_sin_ambiguedad_de_separador_y_sensible_a_atributos(self):
        a = ['A|B', 'C', 'D', 'E']
        b = ['A', 'B|C', 'D', 'E']
        self.assertEqual(audit.clave_grupo(a), audit.clave_grupo(list(a)))
        self.assertNotEqual(audit.clave_grupo(a), audit.clave_grupo(b))
        self.assertNotEqual(audit.clave_grupo(a), audit.clave_grupo(['A|B', 'C', 'D', 'F']))

    def test_agrupacion_no_promedia_rating_y_reserva_a_nivel_par(self):
        destinos = [dict(DestinationID=str(i), Name=name, State=name, Type=name,
                         BestTimeToVisit=name, Popularity='8')
                    for i, name in [(1, 'A'), (2, 'A'), (3, 'B'), (4, 'C'), (5, 'D'), (6, 'E')]]
        tablas = {
            'usuarios': [{'UserID': 'u1'}, {'UserID': 'u2'}], 'destinos': destinos,
            'resenas': [{'ReviewID': 'r1', 'UserID': 'u1', 'DestinationID': '2', 'Rating': '5'}],
            'historial': [
                {'HistoryID': 'h1', 'UserID': 'u1', 'DestinationID': '1', 'ExperienceRating': '5', 'VisitDate': ''},
                {'HistoryID': 'h2', 'UserID': 'u1', 'DestinationID': '2', 'ExperienceRating': '1', 'VisitDate': ''},
                {'HistoryID': 'h3', 'UserID': 'u1', 'DestinationID': '3', 'ExperienceRating': '4', 'VisitDate': ''},
            ],
        }
        config = {'umbrales_exploratorios': [3, 4, 5], 'K_por_unidad': {u: [1, 2, 5] for u in audit.UNIDADES},
                  'propuesta_principal_no_aprobada': {'unidad': 'grupo_descriptivo', 'fuente': 'historial',
                      'relevancia': 'presencia', 'minimo_candidatos_para_comparacion_comun': 3, 'K': [1, 2]}}
        r, mapa, eventos, perfiles = audit.analizar(tablas, config)
        self.assertEqual(len(mapa), 6)
        self.assertEqual(len({m['GrupoDescriptivoID'] for m in mapa}), 5)
        self.assertEqual(r['solapamiento_pares_resenas_historial'], {'id_original': 1, 'grupo_descriptivo': 1})
        base = next(b for b in r['escenarios_base'] if b['unidad'] == 'grupo_descriptivo' and b['fuente'] == 'historial')
        self.assertEqual(base['pares_unicos'], 2)
        self.assertEqual(base['numerador_densidad'], 2)
        self.assertEqual(base['denominador_densidad'], 10)
        self.assertEqual(base['pares_con_multiples_registros'], 1)
        self.assertEqual(base['diferencias_umbrales_dentro_misma_columna']['4']['ExperienceRating'], 1)
        escenarios = {e['relevancia']: e for e in r['escenarios_relevancia']
                      if e['unidad'] == 'grupo_descriptivo' and e['fuente'] == 'historial'}
        self.assertEqual(escenarios['alguna_ge_4']['pares_relevantes'], 2)
        self.assertEqual(escenarios['todas_ge_4']['pares_relevantes'], 1)
        self.assertEqual(escenarios['presencia']['candidatos_si_se_reserva_un_destino_completo_histograma'], {'4': 1})
        self.assertEqual(escenarios['todas_ge_4']['warm_con_contexto_relevante_y_tres_candidatos'], 0)
        self.assertEqual(escenarios['presencia']['K']['5']['warm_sin_candidatos_suficientes'], 1)
        self.assertEqual(len(eventos), 4)
        self.assertTrue(all(not e['Rating'] for e in eventos if e['fuente'] == 'historial'))
        self.assertTrue(all(not e['ExperienceRating'] for e in eventos if e['fuente'] == 'resenas'))


if __name__ == '__main__':
    unittest.main()
