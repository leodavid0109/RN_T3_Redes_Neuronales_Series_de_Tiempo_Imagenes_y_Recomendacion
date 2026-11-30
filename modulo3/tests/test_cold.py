"""Sin ajustes: ejemplos manuales y controles del contrato cold-dev."""
import copy
import itertools
import json
import math
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

MODULO=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(MODULO/'src'))
from m3.cold import puntuar_uniforme, seleccionar, esperanza_uniforme
from m3.evaluacion import ordenar_scores, evaluar_rankings
from m3.experimento_cold import preparar
from m3.referencias import puntuar
from m3.red import puntuar_red
from m3.datos import json_bytes


def ejemplo():
    c={'protocolo_sha256':'tecnico','K':[1,2],'catalogo':['A','B','C'],
       'cohortes':{'cold_dev':{'usuarios':['u1','u2'],'contexto':{'u1':[],'u2':[]},
       'candidatos':{'u1':['A','B','C'],'u2':['A','B','C']},'relevantes':{'u1':['A','B'],'u2':['C']}}}}
    q={u:{'contexto':[],'candidatos':list(c['catalogo'])} for u in ['u1','u2']}
    return c,q


class ColdTest(unittest.TestCase):
    def test_uniforme_reproduce_y_no_depende_de_orden_ni_estado_global(self):
        c,q=ejemplo(); original=random.getstate()
        a=puntuar_uniforme(q,20261130)
        self.assertEqual(original,random.getstate())
        b=puntuar_uniforme(dict(reversed(list(q.items()))),20261130)
        self.assertEqual(a,b)
        invertido=copy.deepcopy(q)
        for consulta in invertido.values(): consulta['candidatos'].reverse()
        self.assertEqual(a,puntuar_uniforme(invertido,20261130))
        for u in q:
            self.assertEqual(a['scores'][u],puntuar_uniforme({u:q[u]},20261130)['scores'][u])
            self.assertEqual(set(a['scores'][u]),set(q[u]['candidatos']))
            self.assertEqual(sorted(a['scores'][u].values()),[1,2,3])
        orden=ordenar_scores(c,a['scores'],'cold_dev','tecnico')
        self.assertEqual(a,json.loads(json_bytes(a)))
        self.assertEqual(orden,ordenar_scores(c,json.loads(json_bytes(a))['scores'],'cold_dev','tecnico'))

    def test_etiquetas_posteriores_no_son_entradas_de_prediccion(self):
        c,q=ejemplo(); a=puntuar_uniforme(q,20261130)
        alterado=copy.deepcopy(c);alterado['cohortes']['cold_dev']['relevantes']={'u1':['C'],'u2':['A','B']}
        rank=ordenar_scores(c,a['scores'],'cold_dev','tecnico')
        evaluar_rankings(c,rank,'cold_dev','tecnico')
        evaluar_rankings(alterado,rank,'cold_dev','tecnico')
        self.assertEqual(a,puntuar_uniforme(q,20261130))
        extra=copy.deepcopy(q);extra['u1']['relevantes']=['A']
        with self.assertRaises(ValueError): puntuar_uniforme(extra,20261130)

    def test_errores_de_consulta_y_candidatos_no_se_silencian(self):
        c,q=ejemplo()
        for consulta in [{'contexto':['A'],'candidatos':['B','C']},
                         {'contexto':[],'candidatos':['A','A']},
                         {'contexto':[],'candidatos':[]}]:
            with self.assertRaises(ValueError): puntuar_uniforme({'u':consulta},20261130)
        a=puntuar_uniforme(q,20261130)['scores'];del a['u1']['A']
        with self.assertRaises(ValueError): ordenar_scores(c,a,'cold_dev','tecnico')
        with self.assertRaises(ValueError): puntuar_uniforme(q,True)

    def test_metricas_manuales_multirrelevantes_y_denominadores(self):
        c,q=ejemplo();rank={'u1':['C','A','B'],'u2':['C','B','A']}
        ev=evaluar_rankings(c,rank,'cold_dev','tecnico')
        rows={(r['UserID'],r['K']):r for r in ev['por_usuario']}
        a=rows['u1',2]
        self.assertEqual(a['precision'],.5);self.assertEqual(a['recall'],.5)
        self.assertAlmostEqual(a['ndcg'],(1/math.log2(3))/(1+1/math.log2(3)))
        self.assertEqual(rows['u1',1]['ndcg'],0);self.assertEqual(rows['u2',1]['ndcg'],1)
        self.assertEqual(ev['metricas_por_K']['2']['usuarios_recall_ndcg'],2)
        self.assertEqual(ev['metricas_por_K']['2']['denominador_catalogo'],3)

    def test_esperanza_m_sobre_C_por_enumeracion_independiente(self):
        c,_=ejemplo();e=c['cohortes']['cold_dev'];probs=[]
        for u in e['usuarios']:
            perm=list(itertools.permutations(e['candidatos'][u]))
            p=sum(orden[0] in e['relevantes'][u] for orden in perm)/len(perm)
            self.assertEqual(p,len(e['relevantes'][u])/3);probs.append(p)
        self.assertEqual(esperanza_uniforme(c)['esperanza_ndcg1'],sum(probs)/2)

    def test_seleccion_criterio_y_empate_prefieren_popularidad(self):
        def pred(v): return {'evaluacion':{'metricas_por_K':{'1':{'ndcg':v}}}}
        self.assertEqual(seleccionar({'popularidad':pred(.5),'uniforme':pred(.5)})['estrategia'],'popularidad')
        self.assertEqual(seleccionar({'popularidad':pred(.5),'uniforme':pred(.6)})['estrategia'],'uniforme')
        with self.assertRaises(ValueError): seleccionar({'popularidad':pred(None),'uniforme':pred(.5)})

    def test_datos_reales_sin_ajuste_y_respaldos_identicos(self):
        with patch('torch.optim.AdamW',side_effect=AssertionError('No ajustar red')), \
             patch('m3.referencias.ajustar_popularidad',side_effect=AssertionError('No reajustar')), \
             patch('m3.referencias.ajustar_knn',side_effect=AssertionError('No reajustar')):
            cfg,c,q,models,red,e,meta=preparar()
            self.assertEqual(len(q),64);self.assertEqual(len(e['usuarios']),514)
            self.assertEqual(sum(e['frecuencias']),552)
            self.assertFalse(set(q)&set(e['usuarios']))
            self.assertEqual(set(c['cohortes']),{'cold_dev'})
            a=puntuar(models['popularidad'],q);b=puntuar(models['item_knn'],q)
            with patch.object(red,'forward',side_effect=AssertionError('No embedding de cold')):
                d=puntuar_red(red,e,q)
            self.assertEqual(a['scores'],b['scores']);self.assertEqual(a['scores'],d['scores'])
            self.assertEqual(b['respaldo']['motivos']['sin_contexto'],64)
            self.assertEqual(d['respaldo']['motivos']['usuario_sin_embedding'],64)
            self.assertTrue(all(set(v['candidatos'])==set(e['grupos']) and not v['contexto'] for v in q.values()))


if __name__=='__main__': unittest.main()
