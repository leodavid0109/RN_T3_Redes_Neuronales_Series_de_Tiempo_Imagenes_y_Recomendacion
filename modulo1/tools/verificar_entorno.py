"""Verificación del entorno del Módulo 1.

Comprueba que se usa Python 3.12 del entorno virtual del módulo, que las librerías
instaladas coinciden con requirements.txt y que pandas puede leer el CSV de operación
(solo las primeras filas; no procesa ni modifica datos).

Uso, desde la raíz del repositorio:
    modulo1\\.venv\\Scripts\\python.exe modulo1\\tools\\verificar_entorno.py
"""
import sys
from importlib.metadata import version
from pathlib import Path

MODULO = Path(__file__).resolve().parents[1]
# La consola de Windows usa cp850 por defecto; sin esto, los nombres con tilde (TULÚA, Operación) fallan al imprimirse.
sys.stdout.reconfigure(encoding="utf-8")

# 1. Versión de Python e intérprete en uso
print("Python:", sys.version.split()[0], "| ejecutable:", sys.executable)
assert sys.version_info[:2] == (3, 12), "Se esperaba Python 3.12"

# 2. Versiones instaladas frente a las fijadas en requirements.txt
for linea in (MODULO / "requirements.txt").read_text(encoding="utf-8").splitlines():
    linea = linea.strip()
    if linea and not linea.startswith("#"):
        paquete, esperada = linea.split("==")
        instalada = version(paquete)
        estado = "OK" if instalada == esperada else "DIFERENTE"
        print(f"{paquete}: instalada {instalada}, requerida {esperada} -> {estado}")

# 3. Lectura mínima del CSV de operación: 5 filas, todo como texto para no perder ceros a la izquierda
import pandas as pd

csv = next((MODULO / "data" / "raw").glob("Operación_de_pasajeros*.csv"), None)
if csv is None:
    print("AVISO: no se encontró el CSV de operación en data/raw (ver README para descargarlo)")
else:
    muestra = pd.read_csv(csv, dtype=str, nrows=5, encoding="utf-8")
    print(f"CSV legible: {csv.name} ({csv.stat().st_size / 1e9:.2f} GB), columnas: {len(muestra.columns)}")
    print(muestra.to_string(index=False))
