from pathlib import Path
import zipfile,json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/informes';OUT.mkdir(parents=True,exist_ok=True)
target=OUT/'Informe_APA_GitHub_Pages.zip'
files=[p for p in (ROOT/'docs/informe').rglob('*') if p.is_file()]
files+=[ROOT/'tools/reporte'/n for n in ['renderizar_editorial.py','revisar_editorial.py','empaquetar_editorial.py']]
files.append(ROOT/'.github/workflows/informe-pages.yml')
files.append(ROOT/'.gitattributes')
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(ROOT).as_posix())
    z.writestr('ABRIR_INFORME.txt','Abra docs/informe/sitio/index.html para leer el informe. Las fuentes editables y la guía de GitHub Pages están en docs/informe/. El paquete conserva las rutas del repositorio y se puede extraer en su raíz. El flujo de publicación se inicia manualmente; no se ha ejecutado desde esta revisión.\n')
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    assert 'docs/informe/sitio/index.html' in z.namelist()
    assert '.github/workflows/informe-pages.yml' in z.namelist()
print(json.dumps({'paquete':str(target.relative_to(ROOT)),'archivos':len(files),'tamano_mb':round(target.stat().st_size/1024**2,2)},ensure_ascii=False))
