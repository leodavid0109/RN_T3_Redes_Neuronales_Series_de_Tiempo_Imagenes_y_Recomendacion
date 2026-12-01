"""Figuras desde JSON/curvas guardados; nunca entrena ni carga pesos."""
import json
import os

from .datos import inventario, json_bytes
from .particiones import huella


def generar(config='configs/neuronal.json'):
    cfg=json.loads(inventario.ruta_local(config).read_bytes())
    def leer(rel): return json.loads(inventario.ruta_local(rel).read_bytes())
    salida=inventario.ruta_local(cfg['figuras']); salida.mkdir(parents=True,exist_ok=True)
    s=leer(cfg['modelos']+'/seleccion_final.json'); e=leer(cfg['modelos']+'/entradas.json')
    resumen=leer(cfg['resultados']+'/resumen.json'); busqueda=leer(cfg['resultados']+'/busqueda.json')
    if resumen['estado']!='completo' or resumen['cohorte']!='warm_dev': raise ValueError('Resultados finales incompletos.')
    estados=[leer(cfg['resultados']+f'/semillas/s{n:02d}/estado.json') for n in range(30)]
    filas=[json.loads(l) for l in inventario.ruta_local(cfg['resultados']+'/semillas/s00/curvas.jsonl').read_text(encoding='utf-8').splitlines()]
    os.environ.setdefault('MPLCONFIGDIR',str(inventario.ruta_local('.runtime_eda/matplotlib')))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False})
    source='Fuente: elaboración propia, resultados/neuronal_v1. Warm-dev usado para selección/parada; no es prueba independiente.'
    paths=[]
    def guardar(fig,nombre):
        fig.text(.015,.025,source,fontsize=8,color='#444')
        path=salida/nombre; fig.savefig(path,dpi=140,facecolor='white'); plt.close(fig)
        paths.append(cfg['figuras']+'/'+nombre)

    fig,ax=plt.subplots(figsize=(12,5.4));ax.set_xlim(0,12);ax.set_ylim(0,5);ax.axis('off')
    d=s['configuracion']['embedding']; h=s['configuracion']['oculta']; F=len(e['columnas_contenido'])
    cajas=[(.1,3.4,2.4,1.,f'Usuario conocido\nEmbedding {len(e["usuarios"])} × {d}'),
           (.1,1.95,2.4,1.,f'Grupo\nEmbedding {len(e["grupos"])} × {d}'),
           (.1,.5,2.4,1.,f'Type del catálogo\nOne-hot: {F} columnas'),
           (3.4,1.9,2,1.2,f'Concatenar\n{2*d+F} entradas'),
           (6.1,1.9,2.4,1.2,f'Densa {h} · ReLU\nDropout {s["configuracion"]["dropout"]}'),
           (9.3,1.9,2.3,1.2,'Densa 1\nLogit (no compra)')]
    for x,y,w,alto,texto in cajas:
        ax.add_patch(FancyBboxPatch((x,y),w,alto,boxstyle='round,pad=.06',fc='#EAF2F0',ec='#16756A'))
        ax.text(x+w/2,y+alto/2,texto,ha='center',va='center')
    for inicio,fin in [((2.5,3.9),(3.4,2.8)),((2.5,2.45),(3.4,2.5)),((2.5,1.),(3.4,2.2)),((5.4,2.5),(6.1,2.5)),((8.5,2.5),(9.3,2.5))]:
        ax.add_patch(FancyArrowPatch(inicio,fin,arrowstyle='->',mutation_scale=13,color='#456'))
    ax.text(6,4.7,f'AdamW · BCE ponderada exhaustiva · {resumen["parametros"]:,} parámetros entrenables · CPU',ha='center')
    ax.text(7.3,.75,'Usuarios sin embedding: popularidad explícita\nSin fila aleatoria para un usuario nuevo',ha='center')
    fig.suptitle('M3-NN-01 · Arquitectura seleccionada con contenido');fig.subplots_adjust(bottom=.13,top=.87)
    guardar(fig,'figM3-NN-01_arquitectura.png')

    fig,axes=plt.subplots(1,2,figsize=(11.5,4.8));x=[r['epoca'] for r in filas]
    axes[0].plot(x,[r['loss_train'] for r in filas],label='Train, eval sin dropout')
    axes[0].plot(x,[r['loss_dev'] for r in filas],label='Dev, candidatos congelados')
    axes[0].set(xlabel='Época',ylabel='BCE / suma de pesos',title='Poblaciones diferentes; peso aprendido solo de train');axes[0].legend(fontsize=8)
    for k in ['1','2']: axes[1].plot(x,[r['metricas'][k]['ndcg'] for r in filas],label='NDCG@'+k)
    axes[1].set(xlabel='Época',ylabel='NDCG warm-dev',ylim=(0,1));axes[1].legend()
    for a in axes: a.axvline(estados[0]['epoca_checkpoint'],ls=':',color='#C77727')
    fig.suptitle('M3-NN-02 · Curvas reales de semilla 0; línea: checkpoint seleccionado')
    fig.tight_layout(rect=[0,.09,1,.90]);guardar(fig,'figM3-NN-02_curvas.png')

    fig,ax=plt.subplots(figsize=(10,4.8));rows=busqueda['configuraciones']
    cols=['#C77727' if r['id']==busqueda['elegida'] else '#4476A2' for r in rows]
    bars=ax.bar([r['id'] for r in rows],[r['metricas']['1']['ndcg'] for r in rows],color=cols)
    ax.bar_label(bars,fmt='%.3f');ax.set(ylabel='NDCG@1 warm-dev',xlabel='Configuración predeclarada; semilla 2026',ylim=(0,1))
    fig.suptitle('M3-NN-03 · Búsqueda de ocho configuraciones; naranja: seleccionada')
    fig.tight_layout(rect=[0,.09,1,.92]);guardar(fig,'figM3-NN-03_busqueda.png')

    fig,axes=plt.subplots(1,2,figsize=(11.5,4.8))
    for ax,k in zip(axes,['1','2']):
        vals=[r['prediccion_dev']['evaluacion']['metricas_por_K'][k]['ndcg'] for r in estados]
        ax.scatter(range(30),vals,color='#4476A2',s=22,label='30 entrenamientos')
        ax.scatter([0],[vals[0]],color='#C77727',marker='s',s=50,label='Representante fijado: 0',zorder=4)
        estad=resumen['metricas'][k]['ndcg'];mean=estad['media'];sd=estad['desviacion_muestral']
        ax.axhline(mean,color='#9D3C45',ls='--',label='Media red')
        ax.axhspan(max(0,mean-sd),min(1,mean+sd),alpha=.12,color='#9D3C45',label='±DE muestral; no IC')
        pop=resumen['referencias_deterministas']['popularidad'][k]['ndcg']
        knn=resumen['referencias_deterministas']['item_knn'][k]['ndcg']
        ax.axhline(pop,color='#16756A',ls=':',label='Popularidad = kNN' if pop==knn else 'Popularidad')
        if pop!=knn: ax.axhline(knn,color='#79549C',ls=':',label='kNN')
        ax.set(xlabel='Semilla final',ylabel='NDCG@'+k,ylim=(0,1),xticks=[0,5,10,15,20,25,29]);ax.legend(fontsize=7)
    fig.suptitle('M3-NN-04 · Variabilidad de validación; referencias deterministas sin réplicas inventadas')
    fig.tight_layout(rect=[0,.09,1,.91]);guardar(fig,'figM3-NN-04_semillas.png')
    huellas={p:huella(inventario.ruta_local(p).read_bytes()) for p in paths}
    registro={'matplotlib':matplotlib.__version__,'entrenamiento':False,'cohorte':'warm_dev','figuras_sha256':huellas,
              'fuentes':['resumen.json','busqueda.json','semillas/s00/curvas.jsonl','semillas/*/estado.json','seleccion_final.json','entradas.json']}
    inventario.ruta_local(cfg['resultados']+'/figuras.json').write_bytes(json_bytes(registro))
    return registro
