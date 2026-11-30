"""Pruebas técnicas sintéticas y estructurales; no desempeño de prueba."""
import copy
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import torch

MODULO=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(MODULO/'src'))
from m3.red import (preparar_entradas,codificar_type,tensores_train,perdida_bce,
                    fijar_semilla,construir_red,puntuar_red,numero_parametros)
from m3.experimento_neuronal import preparar,ejecutar_corrida,evaluar_red
from m3.paquete import cargar_paquete


def ejemplo():
    train=[{'UserID':u,'GrupoDescriptivoID':g,'positivo':'1'} for u,g in [('u1','A'),('u2','B')]]
    cat=[{'GrupoDescriptivoID':g,'Type':'tipo'+g} for g in ['A','B','C']]
    e=preparar_entradas(train,cat)
    c={'protocolo_sha256':'sintetico','K':[1,2],'catalogo':e['grupos'],'cohortes':{'warm_dev':{
       'usuarios':['u1','u2'],'contexto':{'u1':['A'],'u2':['B']},
       'candidatos':{'u1':['B','C'],'u2':['A','C']},'relevantes':{'u1':['B'],'u2':['C']}}}}
    q={u:{'contexto':c['cohortes']['warm_dev']['contexto'][u],
          'candidatos':c['cohortes']['warm_dev']['candidatos'][u]} for u in ['u1','u2']}
    return e,{'contrato_dev':c,'consultas_dev':q}


C={'id':'tecnico','embedding':2,'oculta':4,'dropout':.1,'lr':.01,'weight_decay':.001}


class NeuralTecnicoTest(unittest.TestCase):
    def test_mapa_y_etiquetas_pesos_loss_manuales(self):
        e,_=ejemplo(); us,gs,cont,y=tensores_train(e)
        self.assertEqual(e['usuarios'],['u1','u2'])
        self.assertEqual(us.tolist(),[0,0,0,1,1,1]); self.assertEqual(gs.tolist(),[0,1,2,0,1,2])
        self.assertEqual(y.tolist(),[1,0,0,0,1,0]); self.assertEqual(e['loss']['peso_no_observado'],.5)
        self.assertEqual(e['loss']['denominador_train_teorico'],4)
        self.assertTrue(torch.equal(cont,torch.tensor(e['contenido'])[gs]))
        z=torch.tensor([math.log(3),0,0,0,math.log(2),0],dtype=torch.float64)
        esperado=(-math.log(.75)-math.log(2/3)+2*math.log(2))/4
        self.assertAlmostEqual(float(perdida_bce(z,y.double(),.5)),esperado,places=12)
        with self.assertRaises(ValueError): perdida_bce(z,torch.ones_like(z)*.5,.5)

    def test_contenido_conectado_con_control_de_pesos(self):
        e,_=ejemplo(); m=construir_red(e,C); m.eval()
        with torch.no_grad():
            for p in m.parameters(): p.zero_()
            m.oculta.weight[:,4]=1; m.oculta.weight[:,5]=2; m.salida.weight.fill_(1)
        u=torch.tensor([0,0]); g=torch.tensor([0,0]); f=torch.tensor([[1.,0,0],[0,1.,0]])
        self.assertEqual(m(u,g,f).tolist(),[4.,8.])
        m.usar_contenido=False
        self.assertEqual(m(u,g,f).tolist(),[0.,0.])

    def test_gradientes_actualizan_embeddings_cabeza_y_contenido(self):
        e,_=ejemplo(); fijar_semilla(900); m=construir_red(e,C); m.train()
        with torch.no_grad():
            for p in m.parameters(): p.fill_(.1)
        us,gs,cont,y=tensores_train(e); cont.requires_grad_(True)
        antes={k:v.detach().clone() for k,v in m.named_parameters()}
        opt=torch.optim.AdamW(m.parameters(),lr=.01,weight_decay=.001,foreach=False)
        loss=perdida_bce(m(us,gs,cont),y,.5); loss.backward()
        for name,p in m.named_parameters():
            self.assertIsNotNone(p.grad,name); self.assertTrue(torch.isfinite(p.grad).all(),name)
            self.assertGreater(float(p.grad.abs().sum()),0,name)
        self.assertGreater(float(cont.grad.abs().sum()),0)
        opt.step()
        self.assertTrue(all(not torch.equal(antes[k],v) for k,v in m.named_parameters()))

    def test_desconocidos_y_respaldo_no_llaman_embedding(self):
        e,_=ejemplo(); m=construir_red(e,C)
        self.assertEqual(codificar_type('fuera',e['categorias_type']),[0.,0.,0.])
        self.assertNotIn('__DESCONOCIDO__',e['usuarios'])
        with patch.object(m,'forward',side_effect=AssertionError('No embedding aleatorio')):
            r=puntuar_red(m,e,{'nuevo':{'contexto':[],'candidatos':e['grupos']},
                               'u1':{'contexto':[],'candidatos':e['grupos']}})
        self.assertEqual(r['scores']['nuevo'],{'A':1,'B':1,'C':0})
        self.assertEqual(r['respaldo']['usuarios_respaldo'],2)
        self.assertEqual(r['motivos_por_usuario']['nuevo'],'usuario_sin_embedding')
        with self.assertRaises(ValueError): puntuar_red(m,e,{'u1':{'contexto':['B'],'candidatos':['A','C']}})
        with self.assertRaises(ValueError): puntuar_red(m,e,{'nuevo':{'contexto':[],'candidatos':['X']}})

    def test_misma_semilla_misma_red_mismos_scores_y_parametros(self):
        e,p=ejemplo(); fijar_semilla(91); a=construir_red(e,C)
        fijar_semilla(91); b=construir_red(e,C)
        self.assertEqual(numero_parametros(e,C),sum(x.numel() for x in a.parameters()))
        self.assertTrue(all(torch.equal(a.state_dict()[k],b.state_dict()[k]) for k in a.state_dict()))
        self.assertEqual(evaluar_red(a,e,p),evaluar_red(b,e,p))

    def test_entrenamiento_reproducible_persistencia_y_parada_temprana(self):
        padre=MODULO/'.runtime_eda/neuronal'; padre.mkdir(parents=True,exist_ok=True)
        e,p=ejemplo()
        with tempfile.TemporaryDirectory(dir=padre) as d:
            self.assertTrue(Path(d).resolve().is_relative_to(padre.resolve()))
            self.assertFalse(Path(d).is_symlink() or Path(d).is_junction())
            base=str(Path(d).relative_to(MODULO)).replace('\\','/')
            cfg={'resultados':base+'/r','modelos':base+'/m',
                 'entrenamiento':{'threads_cpu':1,'embedding_init_std':.05,'epocas_max':4,'paciencia':2,'min_delta':0}}
            a=ejecutar_corrida(cfg,p,e,{'test':True},'tecnico','a',C,99)
            b=ejecutar_corrida(cfg,p,e,{'test':True},'tecnico','b',C,99)
            self.assertEqual(a['prediccion_dev'],b['prediccion_dev'])
            self.assertEqual(a['epoca_checkpoint'],b['epoca_checkpoint'])
            for k in ['a','b']:
                curvas=[json.loads(s) for s in (Path(d)/'r/tecnico'/k/'curvas.jsonl').read_text(encoding='utf-8').splitlines()]
                self.assertEqual(len(curvas),a['epocas'])
                best=max(row['metricas']['1']['ndcg'] for row in curvas)
                primero=next(row['epoca'] for row in curvas if row['metricas']['1']['ndcg']==best)
                self.assertEqual(a['epoca_checkpoint'],primero)
            with patch('torch.optim.AdamW',side_effect=AssertionError('No reajustar')):
                cargado=ejecutar_corrida(cfg,p,e,{'test':True},'tecnico','a',C,99)
            self.assertEqual(a,cargado)
            with self.assertRaises(ValueError): ejecutar_corrida(cfg,p,e,{'test':'otra'},'tecnico','a',C,99)


class NeuralDatosTest(unittest.TestCase):
    def test_train_unico_y_no_observados_no_filtrados_por_reservas(self):
        cfg,p,e,meta=preparar(); us,gs,cont,y=tensores_train(e)
        self.assertEqual((len(e['usuarios']),len(e['grupos']),len(y),int(y.sum())),(514,5,2570,552))
        self.assertEqual(e['loss']['no_observados'],2018)
        self.assertEqual(len(e['columnas_contenido']),5)
        positivos={(r['UserID'],r['GrupoDescriptivoID']) for r in p['train']}
        for u in p['contrato_dev']['cohortes']['warm_dev']['usuarios']:
            for g in p['contrato_dev']['cohortes']['warm_dev']['relevantes'][u]:
                self.assertNotIn((u,g),positivos)
                idx=e['usuarios'].index(u)*5+e['grupos'].index(g)
                self.assertEqual(y[idx].item(),0)  # No se usa la reserva para quitar el desconocido.
        self.assertEqual(set(p['contrato_dev']['cohortes']),{'warm_dev'})
        alterado=copy.deepcopy(p); alterado['contrato_dev']['cohortes']['warm_test']={}
        with self.assertRaises(ValueError): evaluar_red(construir_red(e,C),e,alterado)


if __name__=='__main__': unittest.main()
