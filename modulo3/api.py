"""API pública M3. Ver docs/api.md; DataFrames nuevos con metadatos en attrs['m3']."""
import math
from urllib.parse import quote

import pandas as pd

from . import servicio
from .servicio import ErrorM3

__all__=['ErrorM3','list_preferences','list_users','get_history','recommend']


def list_preferences():
    """Catálogo Type real: id estable, etiqueta original, categoría y valor."""
    tipos=sorted({r['Type'] for r in servicio.base()['catalogo']})
    return [{'id':'type:'+quote(t,safe=''),'nombre':t,'categoria':'Type','valor':t} for t in tipos]


def list_users(*,con_contexto=None):
    """IDs de perfiles registrados; filtro opcional calculado solo con train."""
    if con_contexto is not None and type(con_contexto) is not bool:
        raise ErrorM3('PERFIL_INVALIDO','con_contexto debe ser bool o None.')
    b=servicio.base()
    return [u for u in b['usuarios'] if con_contexto is None or bool(b['contexto'][u])==con_contexto]


def _validar_id(user_id):
    if not isinstance(user_id,str) or user_id not in servicio.base()['contexto']:
        raise ErrorM3('USUARIO_DESCONOCIDO','El ID no está registrado. Para un perfil nuevo use user_id=None explícitamente.')


def get_history(user_id):
    """Contexto train únicamente; None es perfil nuevo. Sin fechas/calificaciones supuestas."""
    b=servicio.base()
    if user_id is not None:_validar_id(user_id)
    h=[] if user_id is None else b['contexto'][user_id]
    rows=[{'destino_id':g,'destino':b['por_grupo'][g]['Name'],'calificacion':pd.NA,'fecha':pd.NA} for g in h]
    df=pd.DataFrame(rows,columns=['destino_id','destino','calificacion','fecha'])
    df=df.astype({'destino_id':'string','destino':'string','calificacion':'Float64','fecha':'string'})
    df.attrs['m3']={'user_id':user_id,'perfil_nuevo':user_id is None,'fuente':'train.csv: presencia binaria',
                    'grupos_contexto':len(h),'catalogo_total':len(b['grupos']),
                    'candidatos_disponibles':len(b['grupos'])-len(h),
                    'fechas_y_calificaciones_disponibles':False}
    return df


def _perfil(valor):
    if isinstance(valor,str):_validar_id(valor);return valor,[],False
    if not isinstance(valor,dict) or 'user_id' not in valor or set(valor)-{'user_id','preferencias'}:
        raise ErrorM3('PERFIL_INVALIDO','Use un ID o un dict con user_id y preferencias; None identifica un perfil nuevo.')
    u=valor['user_id'];preferencias=valor.get('preferencias',[])
    if u is not None:_validar_id(u)
    if not isinstance(preferencias,list) or not all(isinstance(p,str) for p in preferencias) or len(set(preferencias))!=len(preferencias):
        raise ErrorM3('PERFIL_INVALIDO','preferencias debe ser una lista de identificadores únicos.')
    permitidas={p['id']:p['valor'] for p in list_preferences()}
    if any(p not in permitidas for p in preferencias):
        raise ErrorM3('PREFERENCIA_DESCONOCIDA','Seleccione únicamente preferencias devueltas por list_preferences().')
    return u,[permitidas[p] for p in preferencias],True


def recommend(usuario_o_perfil,K,*,modelo=None,modo=None):
    """Académico: K estricto, red0 por defecto. Preferencias: OR+popularidad, lista reducida explicada."""
    if type(K) is not int or K<=0:raise ErrorM3('K_INVALIDO','K debe ser un entero positivo; no se aceptan booleanos.')
    user_id,tipos,es_dict=_perfil(usuario_o_perfil)
    modo=('preferencias' if es_dict else 'academico') if modo is None else modo
    if not isinstance(modo,str) or modo not in {'academico','preferencias'}:raise ErrorM3('MODO_INVALIDO','Use academico o preferencias.')
    modelo=('red' if modo=='academico' else 'popularidad') if modelo is None else modelo
    if not isinstance(modelo,str) or modelo not in {'red','popularidad','knn'}:raise ErrorM3('MODELO_INVALIDO','Use red, popularidad o knn.')
    if modo=='academico' and tipos:raise ErrorM3('PERFIL_INVALIDO','Las preferencias requieren el modo preferencias; no se ignorarán.')
    if modo=='preferencias' and modelo!='popularidad':raise ErrorM3('MODELO_INVALIDO','Preferencias declaradas se ordenan por popularidad, sin red o kNN.')
    b=servicio.base();h=[] if user_id is None else list(b['contexto'][user_id])
    candidatos=[g for g in b['grupos'] if g not in h]
    if modo=='academico':
        if not candidatos:raise ErrorM3('SIN_CANDIDATOS','No quedan destinos fuera del contexto conocido.')
        if K>len(candidatos):raise ErrorM3('K_SUPERA_CANDIDATOS',f'K supera los {len(candidatos)} candidatos disponibles.')
    key='__perfil_nuevo__' if user_id is None else user_id
    consulta={key:{'contexto':h,'candidatos':candidatos}}
    # Ordenar el universo sin vistos con el orden común y después filtrar por Type.
    # Con frecuencia por destino esto equivale a filtrar antes de ordenar, sin
    # alterar los scores ni forzar otro contrato académico de candidatos.
    motivo='popularidad_base';scores={};orden=[]
    if candidatos:
        pred=servicio.puntuar(modelo,consulta);scores=pred['scores'][key];motivo=pred['motivos_por_usuario'][key]
        from .src.m3.evaluacion import ordenar_scores
        contrato={'protocolo_sha256':b['manifest']['protocolo_sha256'],'catalogo':b['grupos'],'K':[1,2],
                  'cohortes':{'consulta':{'usuarios':[key],'contexto':{key:h},'candidatos':{key:candidatos},'relevantes':{key:[]}}}}
        orden=ordenar_scores(contrato,pred['scores'],'consulta',contrato['protocolo_sha256'])[key]
    coincidencias=[g for g in orden if not tipos or b['por_grupo'][g]['Type'] in tipos]
    elegido=coincidencias[:K];efectivo='popularidad' if motivo in {'sin_contexto','sin_senal_colaborativa','usuario_sin_embedding'} else modelo
    respaldo=efectivo!=modelo
    motivo_lista=('sin_coincidencias_tras_excluir_contexto' if not coincidencias else
                  'menos_coincidencias_que_K' if len(coincidencias)<K else 'completa')
    filas=[{'destino_id':g,'destino':b['por_grupo'][g]['Name'],'score':float(scores[g]),
            'posicion':i+1,'tipo':b['por_grupo'][g]['Type']} for i,g in enumerate(elegido)]
    if not all(math.isfinite(row['score']) for row in filas):raise ErrorM3('ARTEFACTO_INCOMPATIBLE','Scores no finitos.')
    df=pd.DataFrame(filas,columns=['destino_id','destino','score','posicion','tipo']).astype(
        {'destino_id':'string','destino':'string','score':'float64','posicion':'int64','tipo':'string'})
    escala={'red':'logit de señal implícita, sin calibración de compra','popularidad':'usuarios distintos de entrenamiento',
            'knn':'suma de similitudes coseno de vecinos del candidato'}[efectivo]
    df.attrs['m3']={'version':'m3-api-v1','modo':modo,'user_id':user_id,'perfil_nuevo':user_id is None,
        'modelo_solicitado':modelo,'modelo_efectivo':efectivo,'semilla':0 if efectivo=='red' else None,
        'semilla_solicitada':0 if modelo=='red' else None,'respaldo':respaldo,
        'motivo_respaldo':motivo if respaldo else None,'motivo_modelo':motivo,
        'k_solicitado':K,'k_efectivo':len(df),'catalogo_total':len(b['grupos']),
        'grupos_contexto':len(h),'candidatos_antes_preferencias':len(candidatos),
        'cantidad_candidatos':len(coincidencias),'preferencias_type':list(tipos),
        'motivo_lista':motivo_lista,'lista_reducida':len(df)<K,'escala_score':escala,
        'procedencia_orden':'Type_OR_y_popularidad_train' if modo=='preferencias' else 'modelo_guardado_y_score_desc_ID_asc',
        'etiqueta_modo':'Preferencias declaradas + popularidad' if modo=='preferencias' else 'Modelo académico guardado',
        'evaluacion_offline_del_filtro':False,'protocolo_origen_sha256':b['manifest']['protocolo_sha256'],
        'plan_origen_sha256':b['manifest']['plan_origen_sha256']}
    return df
