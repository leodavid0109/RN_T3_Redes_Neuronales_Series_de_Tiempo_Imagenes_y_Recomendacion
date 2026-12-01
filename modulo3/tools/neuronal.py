"""CLI neuronal M3; ninguna opción evalúa prueba o entrena desde Streamlit."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).absolute().parents[1]/'src'))
from m3.experimento_neuronal import buscar, ablacion, finales, repetir_dev, demostrar

if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paso',choices=['busqueda','ablacion','semillas','dev','figuras','demo'])
    parser.add_argument('--config',default='configs/neuronal.json')
    parser.add_argument('--semilla',type=int,default=0,help='Solo para cargar una corrida final en dev; no busca semillas.')
    args=parser.parse_args()
    if args.paso=='figuras':
        from m3.figuras_neuronal import generar
        resultado=generar(args.config)
    elif args.paso=='dev': resultado=repetir_dev(args.config,args.semilla)
    else: resultado={'busqueda':buscar,'ablacion':ablacion,'semillas':finales,'demo':demostrar}[args.paso](args.config)
    print(json.dumps(resultado,ensure_ascii=False,indent=2))
