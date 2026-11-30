"""Deriva solo un registro de IDs y manifiesto de servicio; no ajusta o evalúa."""
import csv
import hashlib
import io
import json
from pathlib import Path

M=Path(__file__).resolve().parents[1]
SHA_PLAN='b21518a7cdd8c5d520aa5131d804ab7a8ad7751a618cafe0216e97be54eea441'


def serializar(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')


def crear(rel,x):
    p=M/rel;data=serializar(x)
    if p.exists():
        if p.read_bytes()!=data:raise FileExistsError('No reemplazar servicio distinto: '+rel)
    else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)


def preparar():
    data=(M/'configs/evaluacion_final_v2.json').read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA_PLAN
    plan=json.loads(data)
    # Verificación de insumos congelados sin llamar evaluación o funciones de ajuste.
    for rel,h in plan['archivos_sha256'].items():assert hashlib.sha256((M/rel).read_bytes()).hexdigest()==h,rel
    src='data/processed/protocolo_v1/usuarios.csv'
    reader=csv.reader(io.StringIO((M/src).read_text(encoding='utf-8')))
    idx=next(reader).index('UserID');ids=sorted({row[idx] for row in reader})
    assert all(ids) and len(ids)==999
    registro='serving/usuarios.json';crear(registro,{'version':'ids_perfiles_v1','usuarios':ids})
    catalogo='data/processed/protocolo_v1/catalogo.csv';train='data/processed/protocolo_v1/train.csv'
    neural=next(s for s in plan['semillas_neuronales'] if s['semilla']==0)
    modelos={'popularidad':{'archivo':plan['modelos_json']['popularidad'],'familia':'popularidad'},
             'knn':{'archivo':plan['modelos_json']['item_knn'],'familia':'item_knn'},
             'red':{'archivo':neural['checkpoint'],'identidad':neural['identidad'],
                    'semilla':0,'epoca':neural['epoca'],
                    'entradas':'models/neuronal_v1/entradas.json',
                    'seleccion':'models/neuronal_v1/seleccion_final.json'}}
    usados={catalogo,train,modelos['popularidad']['archivo'],modelos['knn']['archivo'],
            modelos['red']['archivo'],modelos['red']['entradas'],modelos['red']['seleccion']}
    hashes={p:plan['archivos_sha256'][p] for p in sorted(usados)}
    hashes[registro]=hashlib.sha256((M/registro).read_bytes()).hexdigest()
    manifest={'version':'m3-servicio-v1','plan_origen_sha256':SHA_PLAN,'protocolo_sha256':plan['protocolo_sha256'],
        'datos':{'catalogo':catalogo,'train':train,'registro_ids':registro},'modelos':modelos,
        'archivos_sha256':hashes,'registro_ids_origen':{'archivo':src,'sha256':plan['archivos_sha256'][src],
            'columnas_utilizadas':['UserID'],'roles_o_tamanos_verdad_utilizados':False},
        'representante_neuronal':0,'preferencias':'Type_OR_popularidad_train_sin_relleno',
        'modelo_academico_inicial':'red','usuarios_registrados':len(ids)}
    crear('serving/manifiesto.json',manifest)
    return {'usuarios':len(ids),'artefactos_para_servir':len(hashes),'checkpoints_neuronales':1,
            'entrenamiento':False,'evaluacion':False,'plan_origen_sha256':SHA_PLAN}


if __name__=='__main__':print(json.dumps(preparar(),ensure_ascii=False,indent=2))
