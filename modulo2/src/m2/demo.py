"""Modo demostración del Módulo 2 (< 2 minutos, sin reentrenar).

  py run.py demo

1. Carga los modelos guardados y evalúa en PRUEBA las redes finales (semilla 0) y la referencia.
   Con GPU usa toda la prueba (1.133 imágenes); sin GPU, una muestra estratificada de
   `demo.max_imagenes_cpu` imágenes (semilla 42) para no pasar de 2 minutos.
2. Prueba la API pública (`modulo2.api.predict`) con 3 imágenes de prueba y guarda la
   superposición de Grad-CAM en resultados/demo/.
3. Muestra la tabla de comparación de las 30 semillas (resultados/comparacion_modelos.csv).

Para un entrenamiento corto en vivo (modificación de parámetros), usar en cambio:
  py run.py entrenar --set red.epocas_max=1 [--set red.lr=0.003 ...]
"""
from __future__ import annotations

import json
import time

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from PIL import Image

from . import metricas
from .baseline import extractor
from .clases import CLASES, NOMBRES
from .datos_torch import cargador, cargar_splits, transformacion_evaluacion
from .entrenamiento import predecir
from .evaluacion import cargar_modelo
from .utils import get_device, resolve


def ejecutar(cfg: dict) -> dict:
    t0 = time.time()
    dev = get_device(cfg.get("dispositivo", "auto"))
    res_dir = resolve(cfg["salidas"]["resultados"])
    df = cargar_splits(cfg)
    dpr = df[df["particion"] == "prueba"]
    if dev.type != "cuda":
        n = cfg["demo"]["max_imagenes_cpu"]
        # groupby().sample conserva todas las columnas (en pandas 3, groupby().apply excluye la de agrupación)
        dpr = dpr.groupby("clase").sample(frac=min(1.0, n / len(dpr)), random_state=cfg["seed"])
    dpr = dpr.reset_index(drop=True)
    y = dpr["etiqueta"].to_numpy()
    tf = transformacion_evaluacion(cfg["preproceso"]["tamano"])
    print(f"Dispositivo: {dev} | imágenes de prueba evaluadas: {len(dpr)}")

    filas = []
    # Referencia: extractor congelado + logística guardada
    ruta_b = resolve(cfg["salidas"]["modelos"]) / "baseline_logreg.joblib"
    if ruta_b.exists():
        b = joblib.load(ruta_b)
        ext, _, _ = extractor(b["backbone"], cfg["baseline"].get("preentrenado", True))
        ext = ext.to(dev)
        with torch.no_grad():
            X = np.concatenate([ext(x.to(dev)).float().cpu().numpy() for x, _ in cargador(cfg, dpr, tf, 64)])
        p = b["modelo"].predict_proba(b["escalador"].transform(X))
        filas.append(("Referencia (logística)", p))
    for fam, nombre in [("cnn", "CNN desde cero (semilla 0)"), ("transfer", "Transfer learning (semilla 0)")]:
        if (resolve(cfg["salidas"]["modelos"]) / f"{fam}_final.pt").exists():
            m, _ = cargar_modelo(cfg, fam, dev)
            p, _ = predecir(m, cargador(cfg, dpr, tf, 64), dev)
            filas.append((nombre, p))
    tabla = []
    for nombre, p in filas:
        r = metricas.calcular(y, p)
        pg = metricas.por_grupo(dpr, p, "procedencia")
        tabla.append(dict(modelo=nombre, exactitud=r["exactitud"], f1_macro=r["f1_macro"],
                          f1_state_farm=pg.get("state_farm", {}).get("f1_macro"), f1_fotos_2024=pg.get("otra", {}).get("f1_macro")))
    print("\n1) Evaluación en prueba de los modelos guardados")
    print(pd.DataFrame(tabla).to_string(index=False))

    # 2. API pública
    print("\n2) API pública: modulo2.api.predict(bytes, umbral)")
    import importlib
    import sys

    raiz_repo = str(resolve(".").parent)  # carpeta que contiene modulo2/
    if raiz_repo not in sys.path:
        sys.path.insert(0, raiz_repo)
    api = importlib.import_module("modulo2.api")
    raiz = resolve(cfg["datos"]["processed_dir"]) / cfg["preproceso"]["carpeta"]
    ejemplos = dpr.groupby("procedencia").sample(n=2, replace=False, random_state=cfg["seed"]).head(3) \
        if dpr.groupby("procedencia").size().min() >= 2 else dpr.sample(n=min(3, len(dpr)), random_state=cfg["seed"])
    out = res_dir / "demo"
    out.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, len(ejemplos), figsize=(5 * len(ejemplos), 4.5))
    for ax, (_, fila) in zip(np.atleast_1d(axes), ejemplos.iterrows()):
        datos = (raiz / fila["ruta_proc"]).read_bytes()
        r = api.predict(datos)
        print(f"  real {fila['clase']:<18} -> {r['clase']:<18} P={r['probabilidades'][r['clase']]:.3f} "
              f"puntaje={r['puntaje_alerta']:.3f} umbral={r['umbral']:.2f} alerta={r['alerta']}")
        ax.imshow(Image.open(raiz / fila["ruta_proc"]).convert("RGB"))
        ax.imshow(r["gradcam"], cmap="jet", alpha=0.45, vmin=0, vmax=1)
        ax.set_title(f"real: {NOMBRES[fila['clase']]}\npred: {NOMBRES[r['clase']]} | alerta: {'sí' if r['alerta'] else 'no'}", fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "demo_api_gradcam.png", dpi=110)
    plt.close(fig)
    print(f"  Superposición guardada en {out / 'demo_api_gradcam.png'}")

    # 3. Comparación de las 30 semillas (resultados guardados)
    comp = res_dir / "comparacion_modelos.csv"
    if comp.exists():
        c = pd.read_csv(comp)
        print("\n3) Comparación justa (30 semillas; referencia con bootstrap), F1 macro en prueba")
        print(c[["modelo", "variabilidad", "f1_prueba_media", "f1_prueba_desv", "f1_prueba_min", "f1_prueba_max",
                 "parametros_entrenables"]].to_string(index=False))
    total = time.time() - t0
    print(f"\nDemo completa en {total:.1f} s")
    with open(out / "demo.json", "w", encoding="utf-8") as f:
        json.dump({"dispositivo": str(dev), "imagenes": len(dpr), "tabla": tabla, "segundos": round(total, 1)}, f, indent=2,
                  ensure_ascii=False)
    return {"tabla": tabla, "segundos": total}
