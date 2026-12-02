"""Prepara un bloque TOML privado para Streamlit, con los ocho recursos exactos.

No publica, descarga ni entrena. El destino predeterminado está ignorado por Git.
Pegar el contenido del archivo en Settings > Secrets de la aplicación existente.
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def preparar(destino):
    raiz = ROOT / 'modulo3'
    mf = json.loads((raiz / 'serving/manifiesto.json').read_bytes())
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, esperado in mf['archivos_sha256'].items():
            data = (raiz / rel).read_bytes()
            if hashlib.sha256(data).hexdigest() != esperado:
                raise ValueError('Recurso ausente o distinto del manifiesto: ' + rel)
            info = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    paquete = base64.b64encode(buffer.getvalue()).decode('ascii')
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text('[m3]\nrecursos_zip_base64 = "' + paquete + '"\n', encoding='utf-8')
    return {'archivo_privado': str(destino.resolve()), 'recursos_verificados': len(mf['archivos_sha256']),
            'bytes_zip': len(buffer.getvalue()), 'caracteres_base64': len(paquete)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--destino', default=str(ROOT / '.runtime-integracion/m3_cloud_secrets.toml'))
    args = p.parse_args()
    print(json.dumps(preparar(args.destino), ensure_ascii=False, indent=2))
