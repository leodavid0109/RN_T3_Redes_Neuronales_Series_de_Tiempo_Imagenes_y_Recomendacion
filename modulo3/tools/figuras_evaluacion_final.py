"""Tablas y dos figuras desde resultados guardados; no carga modelos ni evalúa rankings."""
import csv
import io
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

MODULO=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(MODULO/'src'))
from m3.datos import inventario, json_bytes
from m3.particiones import huella

BASE='resultados/evaluacion_final_v2'
DEST='figuras/evaluacion_final_v2'
TABLAS='resultados/verificacion_final_v2'


def leer(rel):return json.loads(inventario.ruta_local(rel).read_bytes())


def escribir_csv(nombre,filas):
    out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=list(filas[0]),lineterminator='\n');w.writeheader();w.writerows(filas)
    inventario.ruta_local(TABLAS+'/'+nombre).write_bytes(out.getvalue().encode('utf-8'))


def generar():
    cmp=leer(BASE+'/comparacion.json');res=cmp['red_30'];fuentes=[BASE+'/comparacion.json']
    claves=['ndcg','recall','ndcg','cobertura_catalogo'];ks=['1','2','2','2']
    labels=['NDCG@1','Recall@2','NDCG@2','Cobertura@2']
    warm={'Popularidad':cmp['warm']['popularidad'],'kNN':cmp['warm']['item_knn'],
          'Red: media 30':{k:{m:v['media'] for m,v in res['metricas'][k].items()} for k in ['1','2']},
          'Red: representante 0':res['representante_metricas']}
    colores=['#516b55','#85898f','#2866a8','#d77624']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(2,1,figsize=(12,8.2));x=np.arange(4)
    for j,(nombre,valores) in enumerate(warm.items()):
        yy=[valores[k][m] for k,m in zip(ks,claves)]
        err=[res['metricas'][k][m]['desviacion_muestral'] for k,m in zip(ks,claves)] if nombre=='Red: media 30' else None
        axes[0].bar(x+(j-1.5)*.18,yy,width=.17,label=nombre,color=colores[j],yerr=err,capsize=3)
    axes[0].set_title('Warm-test: mismos 86 usuarios · barras de error solo red = DE entre semillas, no IC')
    for j,n in enumerate(['popularidad','uniforme']):
        axes[1].bar(x+(j-.5)*.28,[cmp['cold'][n][k][m] for k,m in zip(ks,claves)],width=.26,
                    label='Popularidad (principal fijada en dev)' if n=='popularidad' else 'Uniforme (semilla fija 20261130)',color=colores[j])
    axes[1].set_title('Cold-test: mismos 64 usuarios · estrategias globales sin preferencias declaradas')
    for ax in axes:
        ax.set_xticks(x,labels);ax.set_ylim(0,1.08);ax.set_ylabel('Métrica [0,1]');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
        ax.legend(loc='upper left',bbox_to_anchor=(0,1.02),ncol=2,fontsize=8,framealpha=.92)
    fig.suptitle('M3 · evaluación final con plan v2 congelado',fontsize=15,y=.99)
    fig.text(.02,.015,'Fuente: comparacion.json guardado. Warm y cold son poblaciones distintas. Cobertura completa no demuestra calidad.',fontsize=9)
    fig.tight_layout(rect=[0,.045,1,.96]);dest=inventario.ruta_local(DEST);dest.mkdir(parents=True,exist_ok=True)
    p1=dest/'figM3-FIN-01_comparacion.png';fig.savefig(p1,dpi=170);plt.close(fig)
    redes=[]
    for s in range(30):
        rel=BASE+f'/warm_red_s{s:02d}.json';fuentes.append(rel);redes.append(leer(rel)['evaluacion']['metricas_por_K'])
    fig,axes=plt.subplots(1,2,figsize=(12,4.8))
    for ax,k in zip(axes,['1','2']):
        vals=[r[k]['ndcg'] for r in redes];media=res['metricas'][k]['ndcg']['media'];sd=res['metricas'][k]['ndcg']['desviacion_muestral']
        ax.axhspan(media-sd,media+sd,color='#2866a8',alpha=.12,label='Media ± DE muestral (no IC)')
        ax.axhline(media,color='#2866a8',lw=1)
        ax.axhline(cmp['warm']['popularidad'][k]['ndcg'],color='#516b55',ls='--',lw=1.5,label='Popularidad y kNN (idéntico valor)')
        ax.scatter(range(30),vals,color='#2866a8',s=25,label='30 checkpoints ya entrenados')
        ax.scatter([0],[vals[0]],color='#d77624',s=65,edgecolor='black',lw=.5,zorder=4,label='Representante 0 prefijada')
        ax.set_title('NDCG@'+k);ax.set_xlabel('Semilla de entrenamiento');ax.set_ylabel('NDCG');ax.set_ylim(0,.65)
        ax.set_xticks([0,5,10,15,20,25,29]);ax.grid(alpha=.2);ax.legend(loc='upper left',fontsize=8)
    fig.suptitle('Variabilidad neuronal en warm-test · 86 usuarios compartidos',fontsize=14)
    fig.text(.02,.02,'Fuente: warm_red_s00…s29.json y resumen guardados. No son 30 muestras de usuarios; media de métricas ≠ ensemble.',fontsize=9)
    fig.tight_layout(rect=[0,.06,1,.94]);p2=dest/'figM3-FIN-02_variabilidad.png';fig.savefig(p2,dpi=170);plt.close(fig)
    filas=[]
    for cohorte,modelos in [('warm_test',warm),('cold_test',cmp['cold'])]:
        for modelo,metricas in modelos.items():
            for k in ['1','2']:
                m=metricas[k];n=86 if cohorte=='warm_test' else 64
                filas.append({'cohorte':cohorte,'modelo':modelo,'K':int(k),'usuarios_reales':n,'catalogo':5,
                    'posiciones_recomendadas_por_modelo':n*int(k),**{a:m[a] for a in ['precision','recall','ndcg','cobertura_catalogo']}})
    escribir_csv('tablas_finales.csv',filas)
    variabilidad=[{'K':k,'metrica':m,**val} for k,ms in res['metricas'].items() for m,val in ms.items()]
    escribir_csv('variabilidad_neuronal.csv',variabilidad)
    devrefs={n:leer('resultados/referencias_v1/dev_'+n+'.json')['evaluacion']['metricas_por_K'] for n in ['popularidad','item_knn']}
    devred=leer('resultados/neuronal_v1/resumen.json')
    devs={'Popularidad':devrefs['popularidad'],'kNN':devrefs['item_knn'],
          'Red: media 30':{k:{m:v['media'] for m,v in devred['metricas'][k].items()} for k in ['1','2']},
          'Red: representante 0':devred['representante']['metricas']}
    cambios=[]
    for familia,modelos,devs_actual in [('warm',warm,devs),('cold',cmp['cold'],
          {n:leer('resultados/cold_v1/dev_'+n+'.json')['evaluacion']['metricas_por_K'] for n in ['popularidad','uniforme']})]:
        for modelo,test in modelos.items():
            for k in ['1','2']:
                for m in ['precision','recall','ndcg','cobertura_catalogo']:
                    d=devs_actual[modelo][k][m];t=test[k][m]
                    cambios.append({'poblacion':familia,'modelo':modelo,'K':k,'metrica':m,'dev':d,'test':t,'diferencia_test_menos_dev_pp':100*(t-d)})
    escribir_csv('comparacion_dev_test.csv',cambios)
    info={'origen':'resultados_guardados_sin_modelos_entrenamiento_o_evaluacion_adicional',
          'plan_sha256':cmp['plan_sha256'],'matplotlib':matplotlib.__version__,
          'fuentes_sha256':{p:huella(inventario.ruta_local(p).read_bytes()) for p in fuentes},
          'figuras_sha256':{p.relative_to(MODULO).as_posix():huella(p.read_bytes()) for p in [p1,p2]}}
    inventario.ruta_local(TABLAS+'/figuras.json').write_bytes(json_bytes(info))
    return info


if __name__=='__main__':
    r=generar();print(json.dumps({k:v for k,v in r.items() if k!='fuentes_sha256'},ensure_ascii=True,indent=2))
