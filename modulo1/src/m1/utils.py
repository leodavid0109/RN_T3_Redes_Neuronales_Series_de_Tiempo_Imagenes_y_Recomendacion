"""Utilidades comunes del Módulo 1: rutas, configuración y constancia del entorno."""
from __future__ import annotations

import json
import platform
from datetime import date
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Carpeta raíz del módulo (modulo1/)
ROOT = Path(__file__).resolve().parents[2]


def resolve(path: str | Path) -> Path:
    """Las rutas relativas se interpretan desde modulo1/; las absolutas se respetan."""
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def load_config(path: str | Path, overrides: list[str] | None = None) -> dict:
    """Carga un JSON de configuración y aplica cambios clave.subclave=valor desde la CLI.

    El valor se interpreta como JSON si es posible (números, listas, true/false, null);
    si no, se toma como texto. Ejemplo: --set datos.chunksize=500000
    """
    with open(resolve(path), encoding="utf-8") as f:
        cfg = json.load(f)
    return aplicar_overrides(cfg, overrides)


def aplicar_overrides(cfg: dict, overrides: list[str] | None) -> dict:
    """Aplica cambios clave.subclave=valor sobre un diccionario de configuración ya cargado."""
    for ov in overrides or []:
        if "=" not in ov:
            raise ValueError(f"Override inválido '{ov}'. Usa clave.subclave=valor")
        key, val = ov.split("=", 1)
        try:
            val = json.loads(val)
        except json.JSONDecodeError:
            pass
        d = cfg
        parts = key.split(".")
        for p in parts[:-1]:
            d = d.setdefault(p, {})
        d[parts[-1]] = val
    return cfg


def entorno() -> dict:
    """Versiones del intérprete y librerías, para dejar constancia junto a los resultados."""
    return {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__,
            "sistema": platform.platform()}


def guardar_json(obj, path: Path) -> None:
    """Guarda JSON legible; convierte tipos de numpy/pandas a tipos nativos de Python."""
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if np.isnan(o) else float(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (pd.Timestamp, date)):
            return o.strftime("%Y-%m-%d")
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(f"Tipo no serializable: {type(o)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=conv)
