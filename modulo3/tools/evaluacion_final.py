"""Por defecto verifica huellas, sin abrir prueba. La apertura futura exige dos opciones explícitas."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).absolute().parents[1]/'src'))
from m3.evaluacion_final import congelar, verificar_plan, ejecutar_final

if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paso',nargs='?',default='verificar',choices=['congelar','verificar','ejecutar'])
    parser.add_argument('--abrir-prueba',action='store_true')
    parser.add_argument('--plan-sha256')
    args=parser.parse_args()
    try:
        if args.paso=='congelar': resultado=congelar()
        elif args.paso=='verificar':
            p,sha=verificar_plan();resultado={'plan_sha256':sha,'archivos_verificados':len(p['archivos_sha256']),
                'apertura_prueba':False,'estrategia_cold_principal':p['estrategia_cold_principal']}
        else: resultado=ejecutar_final(args.abrir_prueba,args.plan_sha256)
        print(json.dumps(resultado,ensure_ascii=False,indent=2))
    except (ValueError,RuntimeError,PermissionError,FileExistsError,FileNotFoundError) as exc:
        parser.exit(2,f'{type(exc).__name__}: {exc}\n')
