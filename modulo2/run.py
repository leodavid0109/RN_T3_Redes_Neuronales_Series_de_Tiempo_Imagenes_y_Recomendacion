"""Punto de entrada único del Módulo 2.

Uso (en Windows, `py` en lugar de `python`):
  py run.py inventario
  py run.py duplicados
  py run.py particion [--set particion.umbral_coseno=0.80]
  py run.py preproceso
  py run.py datos            # inventario + duplicados + particion + preproceso
  py run.py baseline         # modelo de referencia (logística sobre red congelada)
  py run.py entrenar [--set red.familia=cnn --set red.lr=0.003]   # una corrida (modificación en vivo)
  py run.py busqueda --set red.familia=transfer                   # búsqueda con presupuesto fijo
  py run.py semillas --set red.familia=transfer                   # 30 semillas de la mejor configuración
  py run.py figuras                                               # figuras de comparación (sin reentrenar)
  py run.py evaluacion                                            # Grad-CAM, alertas, por grupo, arquitecturas
  py run.py demo                                                  # demostración < 2 min (sin reentrenar)

Opciones comunes:
  --config configs/m2.yaml       archivo de configuración
  --set clave.subclave=valor     cambia cualquier parámetro sin editar el YAML (repetible)

Variaciones con --set para la modificación en vivo (comando: py run.py entrenar --set ...).
Archivo: configs/m2.yaml, sección red. `entrenar` NO reemplaza los modelos finales: guarda
resultados/entrenar_<familia>_<fecha>.json e imprime el F1 macro. Usar pocas épocas en vivo y comparar
contra una corrida base corta (py run.py entrenar --set red.epocas_max=3), no contra 0,855 (30 épocas).
  red.epocas_max=3                       corrida corta de referencia
  red.lr=0.01                            lr 10 veces mayor → inestable, F1 menor (borra lo preentrenado)
  red.lr=0.0001                          lr muy baja → aprende lento, F1 menor con pocas épocas
  red.familia=cnn --set red.optimizador=sgd --set red.lr=0.03    red desde cero → F1 menor e inestable
  red.transfer.bloques_descongelados=0   solo la cabeza → F1 cerca de la referencia (~0,70 con épocas completas)
  red.transfer.bloques_descongelados=9   ajusta toda la red → más lento, riesgo de sobreajuste
  red.transfer.factor_lr_base=1.0        la base aprende al mismo ritmo que la cabeza → más inestable
  red.dropout=0.6                        más regularización → F1 de entrenamiento menor, puede bajar en prueba
  red.dropout=0.0                        sin dropout → más riesgo de sobreajuste
  red.weight_decay=0.1                   encoge más los pesos → modelo más simple
  red.optimizador=sgd --set red.lr=0.01  SGD con Nesterov en vez de AdamW
  red.batch_size=16                      lotes pequeños → gradiente más ruidoso y más lento
  red.paciencia=2                        parada temprana antes
  red.cnn.bloques=3                      CNN más pequeña (solo con red.familia=cnn)
  "red.aumento={rotacion: 15, brillo_contraste: 0.4, recorte_escala_min: 0.6, volteo_h: 0.5}"
                                         aumento fuerte → empeora (cámara fija; el volteo cambia de lado la mano)
  dispositivo=cpu                        forzar CPU (mucho más lento)
  Otros pasos: py run.py evaluacion --set alertas.prevalencia_supuesta=0.05 (recalcula umbrales);
  py run.py demo --set demo.max_imagenes_cpu=100. El umbral de alerta (0,82) se mueve en la app.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from m2.utils import entorno, load_config, resolve, set_seed  # noqa: E402

PASOS = ["inventario", "duplicados", "particion", "preproceso", "baseline", "entrenar", "busqueda", "semillas", "figuras", "evaluacion", "demo"]
COMPUESTOS = {"datos": ["inventario", "duplicados", "particion", "preproceso"]}
# Pasos que viven dentro de otro módulo: paso -> (módulo, función)
FUNCIONES = {"entrenar": ("redes", "entrenar"), "busqueda": ("redes", "busqueda"), "semillas": ("redes", "semillas"),
             "figuras": ("figuras_redes", "ejecutar")}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Módulo 2: conducción distractiva")
    ap.add_argument("paso", choices=PASOS + list(COMPUESTOS))
    ap.add_argument("--config", default="configs/m2.yaml")
    ap.add_argument("--set", action="append", default=[], metavar="CLAVE=VALOR")
    args = ap.parse_args(argv)

    cfg = load_config(args.config, args.set)
    set_seed(cfg["seed"])
    print(f"Entorno: {json.dumps(entorno())}")

    for paso in COMPUESTOS.get(args.paso, [args.paso]):
        t0 = time.time()
        print(f"\n=== {paso} ===")
        modulo, funcion = FUNCIONES.get(paso, (paso, "ejecutar"))
        getattr(importlib.import_module(f"m2.{modulo}"), funcion)(cfg)
        print(f"[{paso}] {time.time() - t0:.1f} s")

    # Deja la configuración efectiva junto a los resultados, para reproducibilidad
    proc = resolve(cfg["datos"]["processed_dir"])
    proc.mkdir(parents=True, exist_ok=True)
    with open(proc / f"config_efectiva_{args.paso}.json", "w", encoding="utf-8") as f:
        json.dump({"config": cfg, "entorno": entorno(), "overrides": args.set}, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":  # necesario en Windows para DataLoader con num_workers > 0
    main()
