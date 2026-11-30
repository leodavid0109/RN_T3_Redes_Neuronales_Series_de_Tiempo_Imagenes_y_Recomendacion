"""Calendario de Colombia para forecasting (Etapa 4).

Fuente primaria: Código Sustantivo del Trabajo, artículo 177, modificado por el artículo 1 de la Ley 51 de 1983
("por la cual se traslada el descanso remunerado de algunos días festivos"), texto vigente publicado por la
Secretaría General del Senado:
  http://www.secretariasenado.gov.co/senado/basedoc/codigo_sustantivo_trabajo_pr006.html

Verificación cruzada de 2023 (lista de control en ejecutar()): https://www.calendariodecolombia.com/calendario-2023.html
(18 festivos en 2023). Válido hasta 2025: desde 2026 existe un festivo adicional no implementado.

Reglas aplicadas (18 festivos por año):
  - Fijos (no se trasladan): 1 ene, 1 may, 20 jul, 7 ago, 8 dic, 25 dic, Jueves Santo y Viernes Santo.
  - Trasladables al lunes siguiente si no caen en lunes (también si caen en domingo): 6 ene, 19 mar, 29 jun,
    15 ago, 12 oct, 1 nov, 11 nov, Ascensión del Señor, Corpus Christi y Sagrado Corazón de Jesús.
  - Fiestas móviles a partir del Domingo de Pascua (calendario litúrgico): Jueves Santo = Pascua − 3,
    Viernes Santo = Pascua − 2, Ascensión = Pascua + 39 (jueves), Corpus Christi = Pascua + 60 (jueves),
    Sagrado Corazón = Pascua + 68 (viernes). Las tres últimas se trasladan al lunes siguiente.
  - Domingo de Pascua: algoritmo gregoriano anónimo (Meeus/Jones/Butcher).

Variables derivadas (definiciones propias, explícitas y reproducibles; no provienen de la norma):
  - no_laborable: sábado, domingo o festivo.
  - en_puente: día dentro de un bloque de 3 o más días no laborables consecutivos.
  - dia_previo_puente: día laborable inmediatamente anterior a un bloque de puente.
  - ultimo_dia_puente: último día de un bloque de puente (día típico de regreso).
  - dia_antes_festivo / dia_despues_festivo: día anterior / posterior a un festivo.
  - semana_santa: de Domingo de Ramos (Pascua − 7) a Domingo de Pascua.
  - temporada_fin_anio: del 15 de diciembre al 10 de enero (definición heurística de este proyecto).
  - navidad (24 y 25 dic) y anio_nuevo (31 dic y 1 ene).
Todas se conocen con años de anticipación, así que pueden usarse como predictores sin fuga de información.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd

from .utils import resolve

FIJOS = [(1, 1, "Año Nuevo"), (5, 1, "Día del Trabajo"), (7, 20, "Independencia"), (8, 7, "Batalla de Boyacá"),
         (12, 8, "Inmaculada Concepción"), (12, 25, "Navidad")]
TRASLADABLES = [(1, 6, "Reyes Magos"), (3, 19, "San José"), (6, 29, "San Pedro y San Pablo"), (8, 15, "Asunción"),
                (10, 12, "Día de la Raza"), (11, 1, "Todos los Santos"), (11, 11, "Independencia de Cartagena")]


def pascua(anio: int) -> date:
    """Domingo de Pascua (calendario gregoriano), algoritmo de Meeus/Jones/Butcher."""
    a, b, c = anio % 19, anio // 100, anio % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = (h + l - 7 * m + 114) % 31 + 1
    return date(anio, mes, dia)


def lunes_siguiente(d: date) -> date:
    """La misma fecha si es lunes; si no, el lunes siguiente (Ley 51 de 1983)."""
    return d + timedelta(days=(7 - d.weekday()) % 7)


def festivos(anio: int) -> list[tuple[date, str]]:
    p = pascua(anio)
    out = [(date(anio, m, d), n) for m, d, n in FIJOS]
    out += [(p - timedelta(days=3), "Jueves Santo"), (p - timedelta(days=2), "Viernes Santo")]
    out += [(lunes_siguiente(date(anio, m, d)), n) for m, d, n in TRASLADABLES]
    out += [(lunes_siguiente(p + timedelta(days=39)), "Ascensión del Señor"),
            (lunes_siguiente(p + timedelta(days=60)), "Corpus Christi"),
            (lunes_siguiente(p + timedelta(days=68)), "Sagrado Corazón de Jesús")]
    return sorted(out)


def construir(desde: str, hasta: str) -> pd.DataFrame:
    f = pd.date_range(desde, hasta, freq="D")
    # Desde 2026 el calendario oficial incluye un festivo adicional (Nuestra Señora del Rosario de Chiquinquirá,
    # según el calendario de días inhábiles del Ministerio de Hacienda). Estas reglas solo cubren los 18 festivos
    # de la Ley 51 de 1983: se rechaza cualquier rango que lo necesite en lugar de producir un calendario incompleto.
    if f.year.max() + 1 >= 2026:
        raise ValueError("El rango requiere años ≥ 2026, que tienen un festivo adicional no implementado")
    anios = range(f.year.min() - 1, f.year.max() + 2)          # márgenes para días antes y después
    # Dos festivos trasladados pueden caer en el mismo lunes (p. ej. 2019-07-01: Sagrado Corazón y San Pedro):
    # se conserva una fecha con ambos nombres. Control: cada año produce exactamente 18 festivos por regla.
    fest = {}
    for a in anios:
        lista = festivos(a)
        if len(lista) != 18:
            raise ValueError(f"El año {a} no produce 18 festivos: revisar reglas")
        for d, n in lista:
            fest[d] = f"{fest[d]} + {n}" if d in fest else n
    todos = pd.date_range(f"{anios[0]}-01-01", f"{anios[-1]}-12-31", freq="D")
    c = pd.DataFrame({"fecha": todos})
    c["dia_semana"] = c.fecha.dt.dayofweek                     # 0 = lunes
    c["festivo"] = c.fecha.dt.date.isin(fest).astype(int)
    c["nombre_festivo"] = c.fecha.dt.date.map(fest).fillna("")
    c["no_laborable"] = ((c.dia_semana >= 5) | (c.festivo == 1)).astype(int)
    # Bloques consecutivos de días no laborables
    nl = c.no_laborable.values.astype(bool)
    bloque = np.cumsum(np.r_[True, nl[1:] != nl[:-1]])
    largo = pd.Series(nl).groupby(bloque).transform("size").values
    c["en_puente"] = (nl & (largo >= 3)).astype(int)
    c["ultimo_dia_puente"] = ((c.en_puente == 1) & (np.r_[c.en_puente.values[1:], 0] == 0)).astype(int)
    c["dia_previo_puente"] = ((c.en_puente == 0) & (np.r_[c.en_puente.values[1:], 0] == 1)).astype(int)
    c["dia_antes_festivo"] = np.r_[c.festivo.values[1:], 0].astype(int)
    c["dia_despues_festivo"] = np.r_[0, c.festivo.values[:-1]].astype(int)
    pas = {a: pascua(a) for a in anios}
    c["semana_santa"] = [int(pas[d.year] - timedelta(days=7) <= d <= pas[d.year]) for d in c.fecha.dt.date]
    c["jueves_viernes_santo"] = c.nombre_festivo.isin(["Jueves Santo", "Viernes Santo"]).astype(int)
    md = c.fecha.dt.month * 100 + c.fecha.dt.day
    c["temporada_fin_anio"] = ((md >= 1215) | (md <= 110)).astype(int)
    c["navidad"] = md.isin([1224, 1225]).astype(int)
    c["anio_nuevo"] = md.isin([1231, 101]).astype(int)
    return c[(c.fecha >= f[0]) & (c.fecha <= f[-1])].reset_index(drop=True)


def ejecutar(cfg: dict) -> None:
    cc = cfg["calendario"]
    c = construir(cc["desde"], cc["hasta"])
    out = resolve(cc["archivo"])
    out.parent.mkdir(parents=True, exist_ok=True)
    c.assign(fecha=c.fecha.dt.strftime("%Y-%m-%d")).to_csv(out, index=False, encoding="utf-8")
    # Control: festivos 2023 publicados en el calendario oficial (conocidos), para detectar errores de reglas
    esperado_2023 = ["2023-01-01", "2023-01-09", "2023-03-20", "2023-04-06", "2023-04-07", "2023-05-01", "2023-05-22",
                     "2023-06-12", "2023-06-19", "2023-07-03", "2023-07-20", "2023-08-07", "2023-08-21", "2023-10-16",
                     "2023-11-06", "2023-11-13", "2023-12-08", "2023-12-25"]
    obt = c[(c.festivo == 1) & (c.fecha.dt.year == 2023)].fecha.dt.strftime("%Y-%m-%d").tolist()
    if obt != esperado_2023:
        raise AssertionError(f"Festivos 2023 calculados no coinciden con la lista de control:\n{obt}")
    print(f"Calendario {cc['desde']}..{cc['hasta']}: {len(c)} días, {int(c.festivo.sum())} festivos; control 2023 OK -> {out}")
