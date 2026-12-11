"""Punto de entrada único del Módulo 1.

Uso, desde modulo1/ con el entorno activado:
  python run.py lectura      # lee el CSV de 5 GB por bloques y guarda arreglos codificados en data/interim (~2,5 min)
  python run.py auditoria    # Etapa 1: auditoría desde data/interim (~1,5-2 min); hace la lectura si falta
  python run.py etapa1       # lectura + auditoría, desde cero
  python run.py series       # Etapa 2: series diarias por ruta (requiere la auditoría; la ejecuta si falta)
  python run.py seleccion    # evaluación y validación de la lista provisional de pares de rutas (configs/seleccion.json)
  python run.py etapa2       # series + selección
  python run.py eda          # Etapa 3: análisis descriptivo de las 16 series (sin el periodo de prueba)
  python run.py calendario   # calendario de Colombia (Ley 51 de 1983) en data/external/
  python run.py baselines    # Etapa 4: calendario + baselines A, B, C con origen rodante (sin el periodo de prueba)
  python run.py mlp          # Etapa 5: MLP global (búsqueda + 5 semillas + P90); requiere baselines
  python run.py gru          # Etapa 6: GRU global (búsqueda pequeña + semillas); requiere mlp (usa sus predicciones)
  python run.py gru --set gru.modo=benchmark   # una sola corrida para medir el costo
  python run.py prueba       # Etapa 7: evaluación ÚNICA del test 2023-12-02..31 con los modelos congelados
  python run.py semillas     # semillas 5..29 de MLP y GRU en la prueba, solo dispersión (reanudable)
  python run.py operacion    # Etapa 8: despachos, flota y conductores (configs/operacion.json); requiere prueba
  python run.py figuras      # descomposición de una ruta y diagramas de arquitectura (~5 s)
  python run.py demo         # demostración < 2 min: figuras + análisis operativo con los pronósticos guardados
                             #   p. ej. --set operacion.ocupacion_objetivo.valor=0.7 --set operacion.cuota_mercado.valor=0.3
  python run.py todo         # lectura + auditoría + series + selección, desde cero

Opciones:
  --config A.json B.json     archivos de configuración (se combinan; por defecto auditoria.json y series.json)
  --set clave.subclave=valor cambia un parámetro sin editar archivos (repetible),
                             p. ej. --set series.criterios_cobertura.pct_dias_observados_min=90

Variaciones con --set para la modificación en vivo (comando: python run.py demo --set ...).
Archivo: configs/operacion.json. Cifras del escenario principal (Ridge, dic-2023): base = flota pico 88, 250 conductores.
  operacion.ocupacion_objetivo.valor=0.7                  flota 105, conductores 300 (buses más vacíos → más buses)
  operacion.ocupacion_objetivo.valor=0.95                 flota 79, conductores 224 (buses más llenos → menos buses)
  operacion.horas_operacion_dia.valor=16                  flota 115, conductores 250 (menos vueltas por bus; las horas de manejo no cambian)
  operacion.horas_alistamiento_por_tramo.valor=1.0        flota 117, conductores 283 (cada vuelta dura más)
  operacion.cuota_mercado.valor=0.3                       flota 132, conductores 368 (la empresa atiende más pasajeros)
  operacion.clases_vehiculo.bus.capacidad=50              flota 77, conductores 219 (más sillas por bus)
  operacion.pares.5.horas_recorrido=7.5                   flota 88, conductores 210 (Bucaramanga ya no exige segundo conductor)
  operacion.conductores.umbral_segundo_conductor_horas.valor=10   flota 88, conductores 214 (igual efecto: nadie supera 10 h)
  operacion.conductores.ausentismo.valor=0.15             flota 88, conductores 280 (más reserva por ausentismo)
  operacion.balance_flota.valor=suma                      flota 68, conductores 187 (los buses pueden pernoctar en el destino)
  operacion.pronostico_principal=GRU_ensamble_5           flota 111, conductores 296 (la GRU pronostica más demanda)
  Modelos válidos para pronostico_principal: A_naive_estacional, B_promedio_4_semanas,
  C_ridge_2021-07_con_tope (por defecto), C_ridge_2021-07_sin_tope, MLP_ensamble_5, GRU_ensamble_5.
  Al terminar, correr python run.py demo sin --set para dejar los resultados base.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
sys.stdout.reconfigure(encoding="utf-8")   # la consola de Windows (cp850) falla con tildes

from m1 import auditoria, lectura, seleccion, series  # noqa: E402
from m1.utils import aplicar_overrides, entorno, guardar_json, load_config, resolve  # noqa: E402

PASOS = {"lectura": ["lectura"], "auditoria": ["auditoria"], "etapa1": ["lectura", "auditoria"],
         "series": ["series"], "seleccion": ["seleccion"], "etapa2": ["series", "seleccion"], "eda": ["eda"],
         "calendario": ["calendario"], "baselines": ["calendario", "baselines"], "mlp": ["mlp"], "gru": ["gru"],
         "prueba": ["prueba"], "operacion": ["operacion"], "figuras": ["figuras"],
         "demo": ["figuras", "operacion"], "semillas": ["semillas"],
         "todo": ["lectura", "auditoria", "series", "seleccion", "eda", "calendario", "baselines", "mlp"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Módulo 1: pronóstico de demanda")
    ap.add_argument("paso", choices=list(PASOS))
    ap.add_argument("--config", nargs="+", default=["configs/auditoria.json", "configs/series.json", "configs/seleccion.json", "configs/eda.json",
                                                     "configs/baselines.json", "configs/mlp.json", "configs/gru.json",
                                                     "configs/prueba.json", "configs/operacion.json"])
    ap.add_argument("--set", action="append", default=[], metavar="CLAVE=VALOR")
    args = ap.parse_args(argv)
    cfg = {}
    for c in args.config:                          # cada archivo aporta sus secciones (datos, auditoria, series)
        cfg.update(load_config(c))
    cfg = aplicar_overrides(cfg, args.set)         # los --set se aplican sobre la combinación
    print(f"Entorno: {entorno()}")

    t0 = time.time()
    pasos = list(PASOS[args.paso])
    # Dependencias: si faltan salidas previas, se ejecutan los pasos necesarios
    # demo, figuras y operacion solo leen resultados guardados: no necesitan el CSV original ni data/interim
    solo_guardados = set(pasos) <= {"figuras", "operacion"}
    if not solo_guardados and "lectura" not in pasos and not (resolve(cfg["datos"]["interim_dir"]) / "auditoria_codigos.npz").exists():
        pasos.insert(0, "lectura")
    if "eda" in pasos and "seleccion" not in pasos and not resolve(cfg["eda"]["rutas"]).exists():
        pasos.insert(pasos.index("eda"), "seleccion")
    if "seleccion" in pasos and "series" not in pasos and not (resolve(cfg["series"]["salida_dir"]) / "rutas_cobertura_y_candidatas.csv").exists():
        pasos.insert(pasos.index("seleccion"), "series")
    if "series" in pasos and "auditoria" not in pasos and not (resolve(cfg["auditoria"]["salida_dir"]) / "08_cobertura_diaria.csv").exists():
        pasos.insert(pasos.index("series"), "auditoria")
    for paso in pasos:
        print(f"\n=== {paso} ===")
        if paso == "semillas":
            import importlib
            importlib.import_module("m1.prueba").ejecutar_semillas(cfg)
        elif paso in ("eda", "calendario", "baselines", "mlp", "gru", "prueba", "operacion", "figuras"):
            import importlib                        # import diferido: matplotlib solo se necesita en estos pasos
            importlib.import_module(f"m1.{paso}").ejecutar(cfg)
        else:
            {"lectura": lectura, "auditoria": auditoria, "series": series, "seleccion": seleccion}[paso].ejecutar(cfg)
    # Configuración efectiva junto a los resultados, para reproducibilidad
    destino = (cfg["operacion"]["salida_dir"] if "operacion" in pasos else
               cfg["prueba"]["salida_dir"] if ("prueba" in pasos or "semillas" in pasos) else
               cfg["gru"]["salida_dir"] if "gru" in pasos else
               "figuras" if "figuras" in pasos else
               cfg["mlp"]["salida_dir"] if "mlp" in pasos else
               cfg["baselines"]["salida_dir"] if "baselines" in pasos else
               cfg["eda"]["salida_dir"] if "eda" in pasos else
               cfg["seleccion"]["salida_dir"] if "seleccion" in pasos else
               cfg["series"]["salida_dir"] if "series" in pasos else cfg["auditoria"]["salida_dir"])
    guardar_json({"config": cfg, "overrides": args.set, "pasos": pasos, "entorno": entorno(), "segundos": round(time.time() - t0, 1)},
                 resolve(destino) / f"config_efectiva_{args.paso}.json")


if __name__ == "__main__":
    main()
