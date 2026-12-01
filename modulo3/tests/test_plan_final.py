"""Barreras y flujo sintético: nunca abre ni puntúa prueba del dataset."""
import copy
import json
from contextlib import redirect_stdout
import io
from pathlib import Path
import statistics
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

MODULO=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(MODULO/'src'))
import m3.evaluacion_final as final
from m3.referencias import FORMATO, POLITICA, puntuar


class PlanFinalTest(unittest.TestCase):
    def test_verificador_independiente_no_sobrescribe_evidencia_en_otro_checkout(self):
        padre=MODULO/'.runtime_eda/cold';padre.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=padre) as tmp:
            root=Path(tmp);self.assertTrue(root.resolve().is_relative_to(padre.resolve()))
            self.assertFalse(root.is_symlink() or root.is_junction())
            for rel in ['data/processed/protocolo_v1/evaluacion.json','data/processed/protocolo_v1/train.csv']:
                dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(MODULO/rel,dest)
            shutil.copytree(MODULO/'resultados/cold_v1',root/'resultados/cold_v1')
            destino=root/'resultados/cold_v1/verificacion.json';antes=destino.read_bytes()
            with patch.object(final.inventario,'MODULO',root),redirect_stdout(io.StringIO()):
                runpy.run_path(str(MODULO/'tools/verificar_cold.py'),run_name='__main__')
            self.assertEqual(antes,destino.read_bytes())

    def test_sin_apertura_rechaza_antes_de_leer_plan_o_etiquetas(self):
        with patch.object(final,'verificar_plan',side_effect=AssertionError('No leer')), \
             patch.object(final,'leer',side_effect=AssertionError('No abrir etiquetas')):
            for abrir,sha in [(False,None),(False,'0'*64),(True,None),(True,'corta')]:
                with self.assertRaises(PermissionError): final.ejecutar_final(abrir,sha)

    def test_huella_incorrecta_no_abre_etiquetas(self):
        with patch.object(final,'verificar_plan',return_value=({},'a'*64)), \
             patch.object(final,'leer',side_effect=AssertionError('No abrir etiquetas')):
            with self.assertRaises(PermissionError): final.ejecutar_final(True,'b'*64)

    def test_resumen_no_elige_semilla_ni_excluye_fallos(self):
        valores={i:{'evaluacion':{'metricas_por_K':{k:{m:i/29 for m in ['precision','recall','ndcg','cobertura_catalogo']} for k in ['1','2']}}} for i in range(30)}
        r=final.resumen_semillas(valores)
        self.assertEqual(r['representante'],0);self.assertFalse(r['seleccion_de_semilla_por_prueba'])
        self.assertEqual(r['representante_metricas']['1']['ndcg'],0)
        a=r['metricas']['1']['ndcg'];self.assertEqual((a['n'],a['media'],a['minimo'],a['maximo']),(30,.5,0,1))
        self.assertAlmostEqual(a['desviacion_muestral'],statistics.stdev([i/29 for i in range(30)]))
        incompleto=copy.deepcopy(valores);del incompleto[7]
        with self.assertRaises(ValueError): final.resumen_semillas(incompleto)

    def test_flujo_futuro_solo_fixture_sintetico_sin_ajuste(self):
        """Ensaya persistencia/control de flujo; las cohortes son inventadas de prueba técnica."""
        grupos=['A','B','C']
        contrato={'protocolo_sha256':'tecnico','K':[1,2],'catalogo':grupos,'cohortes':{
            'warm_test':{'usuarios':['u1','u2'],'contexto':{'u1':['A'],'u2':['A']},
                         'candidatos':{'u1':['B','C'],'u2':['B','C']},'relevantes':{'u1':['B'],'u2':['C']}},
            'cold_test':{'usuarios':['nuevo'],'contexto':{'nuevo':[]},'candidatos':{'nuevo':grupos},'relevantes':{'nuevo':['A','B']}}}}
        pop={'formato':FORMATO,'familia':'popularidad','grupos':grupos,'frecuencias':[2,1,0],
             'usuarios_train':2,'pares_train':3,'politica':dict(POLITICA)}
        knn={**pop,'familia':'item_knn','configuracion':{'vecinos':1,'contraccion':0},
             'soporte_compartido':[[0]*3 for _ in grupos],'coseno':[[0]*3 for _ in grupos],
             'similitud':[[0]*3 for _ in grupos],'vecinos_por_candidato':{g:[] for g in grupos}}
        semillas=[{'semilla':i,'registro':f'fixture/{i}','checkpoint':f'fixture/{i}.pt','identidad':'tecnica'} for i in range(30)]
        plan={'salida':'salida_tecnica','cohortes':['warm_test','cold_test'],'protocolo_sha256':'tecnico',
             'esperados_estructurales':{'warm_test':{'usuarios':2,'pares_objetivo':2,'candidatos':4},
                                      'cold_test':{'usuarios':1,'pares_objetivo':2,'candidatos':3}},
             'semilla_uniforme':20261130,'semillas_neuronales':semillas,
             'estrategia_cold_principal':'popularidad','estrategias_cold':['popularidad','uniforme']}
        padre=MODULO/'.runtime_eda/cold';padre.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=padre) as tmp:
            root=Path(tmp);self.assertTrue(root.resolve().is_relative_to(padre.resolve()))
            self.assertFalse(root.is_symlink() or root.is_junction())
            def leer_fixture(rel):
                if rel.endswith('/evaluacion.json'): return copy.deepcopy(contrato)
                if rel.startswith('fixture/'): return {'metadatos':{'test':True},'configuracion':{}}
                raise AssertionError('Lectura fuera del fixture: '+rel)
            with patch.object(final,'verificar_plan',return_value=(plan,'a'*64)), \
                 patch.object(final,'leer',side_effect=leer_fixture), \
                 patch.object(final.inventario,'ruta_local',side_effect=lambda rel:root/rel), \
                 patch.object(final,'preparar_cold',return_value=(None,None,None,{'popularidad':pop,'item_knn':knn},None,None,None)), \
                 patch.object(final,'preparar_neuronal',return_value=({'entrenamiento':{'embedding_init_std':.05}},None,{}, {'test':True})), \
                 patch.object(final,'cargar_checkpoint',return_value=(object(),{})), \
                 patch.object(final,'puntuar_red',side_effect=lambda red,e,q:puntuar(pop,q)), \
                 patch('torch.optim.AdamW',side_effect=AssertionError('No ajustar')):
                resultado=final.ejecutar_final(True,'a'*64)
            self.assertEqual(resultado['estado'],'completo')
            resumen=json.loads((root/'salida_tecnica/resumen_warm_semillas.json').read_bytes())
            self.assertEqual(resumen['metricas']['1']['ndcg']['n'],30)
            self.assertEqual(resumen['representante'],0)
            alias=json.loads((root/'salida_tecnica/cold_aliases_sin_metricas_duplicadas.json').read_bytes())
            self.assertEqual(len(alias),31)
            self.assertTrue(all(a['equivalente_a']=='popularidad' for a in alias.values()))


if __name__=='__main__': unittest.main()
