"""Ensayo en seco de src/m1/prueba.py y src/m1/operacion.py SIN tocar el periodo de prueba.

Sustituye el origen 2023-12-01 por 2023-10-31 y el fin por 2023-11-30 (un origen de validación ya evaluado), con
1 semilla por red y sin semillas extra. Sirve solo para detectar errores de código antes de la evaluación única.
Salidas en resultados/_ensayo_seco/ (se pueden borrar).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.stdout.reconfigure(encoding="utf-8")
from m1 import operacion, prueba  # noqa: E402
from m1.utils import load_config  # noqa: E402

cfg = {}
for c in ["auditoria", "series", "seleccion", "eda", "baselines", "mlp", "gru", "prueba", "operacion"]:
    cfg.update(load_config(f"configs/{c}.json"))
cfg["series"]["prueba_temporada_alta"] = ["2023-11-01", "2023-11-30"]
cfg["prueba"].update({"origen": "2023-10-31", "salida_dir": "resultados/_ensayo_seco/prueba", "mlp_semillas_ensamble": [0],
                      "gru_semillas_ensamble": [0], "semillas_extra_dispersion": 1, "permitir_reejecucion": True})
cfg["gru"]["parada_temprana"] = {"paciencia": 2, "epocas_max": 3}
cfg["mlp"]["parada_temprana"] = {"origenes_val_interna": 28, "paciencia": 2, "epocas_max": 3}
cfg["prueba"]["modelos_dir"] = "resultados/_ensayo_seco/models"
cfg["operacion"].update({"salida_dir": "resultados/_ensayo_seco/operacion"})
# Resultados de validación de la GRU simulados (la corrida real puede no haber terminado): solo para probar el código
import json, shutil  # noqa: E401,E402
import pandas as pd  # noqa: E402
from m1.utils import resolve  # noqa: E402
g = resolve("resultados/_ensayo_seco/gru")
g.mkdir(parents=True, exist_ok=True)
(g / "resumen_gru.json").write_text(json.dumps({"configuracion_elegida": {"unidades": 64, "dropout": 0.1}}), encoding="utf-8")
m = pd.read_csv(resolve("resultados/mlp/03_metricas_globales.csv"))
pd.concat([m, m[m.modelo == "MLP_promedio_5_semillas"].assign(modelo="GRU_promedio_semillas")]).to_csv(g / "03_metricas_globales.csv", index=False)
cfg["gru"]["salida_dir"] = "resultados/_ensayo_seco/gru"
cfg["operacion"]["semana_normal"] = {"desde": "2023-10-16", "hasta": "2023-10-22"}
prueba.ejecutar(cfg)
operacion.ejecutar(cfg)
