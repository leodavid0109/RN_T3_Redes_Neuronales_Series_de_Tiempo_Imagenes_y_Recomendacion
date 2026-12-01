"""API: inferencia guardada y casos dev/train/fixtures; nunca evalúa prueba."""
import copy
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from modulo3 import api, servicio

# Solo fixtures de comprobación dev; esta ruta no interviene en la API servida.
MODULO=Path(os.environ.get('M3_RECURSOS_PRUEBA',str(Path(__file__).absolute().parents[1])))


def limpiar():
    for f in [servicio._red,servicio._entradas,servicio._referencia,servicio._base]:f.cache_clear()


class APITest(unittest.TestCase):
    def test_01_importacion_instalada_fuera_raiz_sin_streamlit_o_torch(self):
        codigo="import sys,json; from modulo3 import api; assert 'streamlit' not in sys.modules; assert 'torch' not in sys.modules; assert len(api.list_preferences())==5; assert 'torch' not in sys.modules; print(json.dumps({'archivo':api.__file__,'ids':len(api.list_users())}))"
        r=subprocess.run([sys.executable,'-B','-X','utf8','-c',codigo],cwd=tempfile.gettempdir(),capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['ids'],999)

    def test_02_historial_y_registro_solo_desde_train(self):
        b=servicio.base();self.assertEqual(len(api.list_users()),999)
        self.assertEqual(len(api.list_users(con_contexto=True)),514)
        h=api.get_history('1');self.assertEqual(set(h['destino_id']),set(b['contexto']['1']))
        self.assertTrue(h['fecha'].isna().all() and h['calificacion'].isna().all())
        self.assertTrue(api.get_history(None).empty)
        self.assertNotIn('cohorte',b);self.assertNotIn('relevantes',b)
        h.loc[0,'destino']='modificado por cliente'
        self.assertNotEqual(api.get_history('1').iloc[0]['destino'],'modificado por cliente')

    @unittest.skipUnless((MODULO/'resultados/referencias_v1/dev_popularidad.json').is_file(),
                         'Requiere los resultados warm-dev locales; no incluidos en la rama pública.')
    def test_03_academico_coincide_con_tres_casos_warm_dev_guardados(self):
        fuentes={'popularidad':'resultados/referencias_v1/dev_popularidad.json',
                 'knn':'resultados/referencias_v1/dev_item_knn.json',
                 'red':'resultados/neuronal_v1/semillas/s00/estado.json'}
        import torch
        from modulo3.src.m3 import referencias, experimento_neuronal, evaluacion
        with patch.object(referencias,'ajustar_popularidad',side_effect=AssertionError('No ajustar')), \
             patch.object(referencias,'ajustar_knn',side_effect=AssertionError('No ajustar')), \
             patch.object(experimento_neuronal,'ejecutar_corrida',side_effect=AssertionError('No entrenar')), \
             patch.object(evaluacion,'evaluar_rankings',side_effect=AssertionError('No evaluar')), \
             patch('torch.optim.AdamW',side_effect=AssertionError('No optimizador')):
            for modelo,rel in fuentes.items():
                guardado=json.loads((MODULO/rel).read_bytes())
                if modelo=='red':guardado=guardado['prediccion_dev']
                for u in ['1','117','13']:
                    df=api.recommend(u,2,modelo=modelo)
                    self.assertEqual(df['destino_id'].tolist(),guardado['rankings'][u][:2])
                    for row in df.itertuples():self.assertAlmostEqual(row.score,guardado['scores'][u][row.destino_id],delta=1e-6)

    def test_04_cpu_cache_unico_checkpoint_y_scores_validos(self):
        import torch
        servicio._red.cache_clear()
        with patch('torch.load',wraps=torch.load) as carga:
            for u in ['1','117','1']:
                r=api.recommend(u,2)
                self.assertTrue(all(math.isfinite(v) for v in r['score']))
                self.assertEqual(len(set(r['destino_id'])),len(r))
                self.assertFalse(set(r['destino_id'])&set(api.get_history(u)['destino_id']))
            self.assertEqual(carga.call_count,1)
            self.assertTrue(str(carga.call_args.args[0]).endswith('s00.pt'))
            self.assertEqual(carga.call_args.kwargs['map_location'],'cpu');self.assertTrue(carga.call_args.kwargs['weights_only'])
        red=servicio.red();self.assertIs(red,servicio.red());self.assertFalse(red.training)
        self.assertTrue(all(p.device.type=='cpu' for p in [*red.parameters(),*red.buffers()]))

    def test_05_nuevo_desconocido_y_registrado_sin_contexto(self):
        with self.assertRaisesRegex(api.ErrorM3,'USUARIO_DESCONOCIDO'):api.recommend('no_registrado',1)
        with self.assertRaisesRegex(api.ErrorM3,'USUARIO_DESCONOCIDO'):api.get_history('no_registrado')
        nuevo=api.recommend({'user_id':None,'preferencias':[]},2)
        self.assertTrue(nuevo.attrs['m3']['perfil_nuevo']);self.assertEqual(nuevo.attrs['m3']['modelo_efectivo'],'popularidad')
        u=api.list_users(con_contexto=False)[0]
        for modelo,motivo in [('red','usuario_sin_embedding'),('knn','sin_contexto')]:
            r=api.recommend(u,2,modelo=modelo);m=r.attrs['m3']
            self.assertTrue(m['respaldo']);self.assertEqual(m['motivo_respaldo'],motivo)
            self.assertEqual(m['modelo_efectivo'],'popularidad');self.assertIsNone(m['semilla'])
            self.assertEqual(r['destino_id'].tolist(),nuevo['destino_id'].tolist())

    def test_06_preferencias_reales_or_y_lista_reducida(self):
        p=api.list_preferences();self.assertEqual({x['valor'] for x in p},{r['Type'] for r in servicio.base()['catalogo']})
        uno=api.recommend({'user_id':None,'preferencias':['type:Beach']},5)
        self.assertEqual(uno['tipo'].tolist(),['Beach']);self.assertEqual(uno.attrs['m3']['k_efectivo'],1)
        self.assertEqual(uno.attrs['m3']['motivo_lista'],'menos_coincidencias_que_K')
        varios=api.recommend({'user_id':None,'preferencias':['type:Beach','type:City']},5)
        self.assertEqual(set(varios['tipo']),{'Beach','City'});self.assertEqual(len(varios),2)
        global_=api.recommend({'user_id':None,'preferencias':[]},5)
        self.assertEqual(len(global_),5);self.assertNotEqual(global_['destino_id'].tolist(),uno['destino_id'].tolist())
        self.assertFalse(varios.attrs['m3']['evaluacion_offline_del_filtro'])

    def test_07_existente_preferencias_excluye_vistos_y_puede_quedar_vacio(self):
        b=servicio.base();g=b['contexto']['1'][0];tipo=b['por_grupo'][g]['Type']
        vacio=api.recommend({'user_id':'1','preferencias':['type:'+tipo]},2)
        self.assertTrue(vacio.empty);self.assertEqual(vacio.attrs['m3']['k_efectivo'],0)
        self.assertEqual(vacio.attrs['m3']['motivo_lista'],'sin_coincidencias_tras_excluir_contexto')
        r=api.recommend({'user_id':'1','preferencias':[]},5)
        self.assertFalse(set(r['destino_id'])&set(b['contexto']['1']))

    def test_08_K_modelos_perfiles_y_preferencias_invalidos(self):
        for k in [0,-1,True,1.5]:
            with self.assertRaisesRegex(api.ErrorM3,'K_INVALIDO'):api.recommend('1',k)
        with self.assertRaisesRegex(api.ErrorM3,'K_SUPERA_CANDIDATOS'):api.recommend('1',5)
        with self.assertRaisesRegex(api.ErrorM3,'PREFERENCIA_DESCONOCIDA'):api.recommend({'user_id':None,'preferencias':['falsa']},2)
        for p in [None,{}, {'user_id':None,'nombre':'dato_personal'},{'user_id':None,'preferencias':['type:Beach']*2}]:
            with self.assertRaises(api.ErrorM3):api.recommend(p,2)
        with self.assertRaisesRegex(api.ErrorM3,'PERFIL_INVALIDO'):api.recommend({'user_id':None,'preferencias':['type:Beach']},1,modo='academico')
        with self.assertRaisesRegex(api.ErrorM3,'MODELO_INVALIDO'):api.recommend({'user_id':None},1,modelo='red')
        with self.assertRaisesRegex(api.ErrorM3,'MODO_INVALIDO'):api.recommend('1',1,modo=[])

    def test_09_desempates_usando_regla_existente(self):
        b=servicio.base();original=servicio.puntuar
        def empates(nombre,consulta):
            u=next(iter(consulta));cs=consulta[u]['candidatos']
            return {'scores':{u:{g:1. for g in reversed(cs)}},'motivos_por_usuario':{u:'popularidad_base'}}
        with patch.object(servicio,'puntuar',side_effect=empates):
            r=api.recommend('1',4,modelo='popularidad')
        self.assertEqual(r['destino_id'].tolist(),sorted(set(b['grupos'])-set(b['contexto']['1'])))

    def test_10_errores_de_artefactos_no_generan_ficciones(self):
        limpiar()
        with patch.object(servicio,'ruta_local',side_effect=FileNotFoundError('fixture')):
            with self.assertRaisesRegex(api.ErrorM3,'ARTEFACTO_AUSENTE'):api.list_preferences()
        with patch.object(servicio,'_json',return_value={'version':'otra'}):
            with self.assertRaisesRegex(api.ErrorM3,'ARTEFACTO_INCOMPATIBLE'):api.list_preferences()
        self.assertEqual(len(api.list_preferences()),5)

    def test_11_runtime_no_lee_archivos_con_etiquetas_o_roles(self):
        limpiar();original=Path.read_bytes
        def lectura(p):
            if p.name in {'evaluacion.json','usuarios.csv','pares.csv','trazas_historial.csv'}:
                raise AssertionError('Archivo reservado o con roles no necesario al servir: '+str(p))
            return original(p)
        with patch.object(Path,'read_bytes',lectura):
            api.list_users();api.get_history('1');api.recommend('1',2)
            api.recommend({'user_id':None,'preferencias':['type:Beach']},2)


if __name__=='__main__':unittest.main()
