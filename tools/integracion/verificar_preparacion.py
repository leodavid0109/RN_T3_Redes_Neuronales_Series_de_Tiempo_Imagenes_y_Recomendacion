"""Preflight local de servicio: integridad/importaciones, sin ajustar o evaluar modelos."""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
import tomllib

ROOT=Path(__file__).resolve().parents[2]


def main():
    import torch, torchvision
    assert sys.version_info[:2]==(3,14),'Se requiere comprobar la versión Python3.14 acordada.'
    assert torch.__version__=='2.11.0+cpu' and torchvision.__version__=='0.26.0+cpu'
    assert torch.version.cuda is None
    versions={p:importlib.metadata.version(p) for p in ['streamlit','numpy','pandas','pillow','torch','torchvision']}
    assert versions['streamlit']=='1.67.0'
    local=tomllib.loads((ROOT/'.streamlit/config.toml').read_text(encoding='utf-8'))
    future=tomllib.loads((ROOT/'deploy/streamlit/config.toml').read_text(encoding='utf-8'))
    assert local['server']['address']=='127.0.0.1'
    assert future['server']['address']=='0.0.0.0'
    m=json.loads((ROOT/'modulo3/serving/manifiesto.json').read_bytes())
    resources=[]
    for rel,expected in m['archivos_sha256'].items():
        p=ROOT/'modulo3'/rel
        status='ausente' if not p.is_file() else ('verificado' if hashlib.sha256(p.read_bytes()).hexdigest()==expected else 'huella_distinta')
        resources.append({'archivo':'modulo3/'+rel,'estado':status})
    assert len(resources)==8 and not any(r['estado']=='huella_distinta' for r in resources)
    tracked=subprocess.check_output(['git','ls-files','-z','--','.streamlit/secrets.toml'],cwd=ROOT)
    assert not tracked,'No versionar valores reales de secretos.'
    wheel_urls=[line.strip() for line in (ROOT/'requirements.txt').read_text(encoding='utf-8').splitlines() if ' @ ' in line]
    assert len(wheel_urls)==2 and all('https://download-r2.pytorch.org/whl/cpu/' in u and '#sha256=' in u and 'cp314-cp314-manylinux_2_28_x86_64' in u for u in wheel_urls)
    from modulo3 import api
    assert callable(api.recommend)
    from modulo2.api import predict
    assert callable(predict)
    out={'fecha':'2026-12-01','python':platform.python_version(),'sistema':platform.system(),'arquitectura':platform.machine(),
         'versiones':versions,'CPU':True,'M1_API':(ROOT/'modulo1/api.py').is_file(),
         'M2_recursos':[{'archivo':'modulo2/'+r,'presente':(ROOT/'modulo2'/r).is_file()} for r in ['models/transfer_final.pt','resultados/evaluacion.json']],
         'M3_recursos':resources,'M3_recursos_completos':all(r['estado']=='verificado' for r in resources),
         'loopback_local':True,'config_alojamiento_activada':False,'Linux_instalacion_validada':False,
         'Cloud_validado':False,'entrenamiento':False,'evaluacion_final':False,'predicciones_calculadas':False,
         'secreto_versionado':False,'despliegue':False}
    dest=ROOT/'outputs/integracion/preparacion_local_20261201.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
