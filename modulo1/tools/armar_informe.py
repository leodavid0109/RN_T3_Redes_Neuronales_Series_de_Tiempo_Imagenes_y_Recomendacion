"""Arma informe_cierre_modulo1.md a partir de los borradores de docs1/_borrador_*.md y rellena las cifras pendientes."""
from pathlib import Path

import pandas as pd

M = Path(__file__).resolve().parents[1]
partes = ["inicio", "modelos", "resultados", "discusion", "teoria", "ia", "final", "cumplimiento"]
txt = "\n\n".join((M / "docs1" / f"_borrador_{p}.md").read_text(encoding="utf-8") for p in partes)
f30 = M / "resultados" / "prueba" / "14_resumen_30_semillas.csv"
if f30.exists():
    r = pd.read_csv(f30).set_index("modelo")
    s30 = "; ".join(f"{m.split('_')[0]}: n = {int(x.MASE_count)}, MASE {x.MASE_mean:.3f} ± {x.MASE_std:.3f} (mejor {x.MASE_min:.3f}, peor {x.MASE_max:.3f})"
                    for m, x in r.iterrows())
    s30 = f"Con las semillas adicionales (solo para medir dispersión, `14_resumen_30_semillas.csv`, Fig. 19 `figT4_30_semillas_prueba.png`): {s30}."
    est30 = "Parcial"
else:
    s30 = "Las semillas adicionales hasta 30 por red quedan pendientes: `python run.py semillas` (reanudable)."
    est30 = "Parcial"
rep = {
    "⟨GRU_PAR⟩": "57.566", "⟨GRU_MAE⟩": "287,6 ± 5,5", "⟨GRU_RMSE⟩": "460,9 ± 5,7", "⟨GRU_MASE⟩": "1,000 ± 0,024 (0,979–1,034)",
    "⟨GRUE_MAE⟩": "278,5", "⟨GRUE_RMSE⟩": "**447,6**", "⟨GRUE_MASE⟩": "0,966",
    "| 271,0 | **451,6** | 0,920 |": "| 271,0 | 451,6 | 0,920 |",
    "⟨GRU_TEXTO⟩": ("- **Resultado de la GRU en validación:** el ensamble GRU tiene el **menor RMSE** de todos los modelos (447,6), pero su MASE (0,966) es peor que el del MLP (0,920) y que el del Ridge con tope (0,907). Ninguna semilla de la GRU supera al Ridge en MASE.\n"
                    "- **Por ruta:** gana al Ridge en 5 de 16 rutas (Bogotá → Villavicencio, Villavicencio → Bogotá, Bogotá → Girardot, Cartagena → Barranquilla e Ibagué → Bogotá) y al MLP en 6 (`resultados/gru/05_metricas_por_ruta.csv`).\n"
                    "- **Lectura:** la arquitectura secuencial funciona y es competitiva en errores grandes, pero no mejora la métrica principal."),
    "⟨SEMILLAS30⟩": s30,
    "⟨RED_VAL⟩": "el MLP, con ensamble MASE 0,920 frente a 0,966 de la GRU (`operacion.pronostico_red = auto`)",
    "⟨GRU_BUSQ⟩": "2 = unidades {32, 64}, dropout 0,1, Dense 64 (MASE de búsqueda 1,107 y 0,992)",
    "⟨GRU_ENT⟩": "12 de búsqueda + 49 finales = 61 (+5 en la prueba)", "⟨GRU_SEG⟩": "4.459 s (CPU compartida)",
    "⟨EST_GRU⟩": "Cumplido",
    "⟨ACC_GRU⟩": "La búsqueda fue mínima (2 configuraciones; no se varió la ventana ni el dropout) y no hay P90 con la GRU",
}
for k, v in rep.items():
    txt = txt.replace(k, v)
assert "⟨" not in txt, [l for l in txt.splitlines() if "⟨" in l]
(M / "informe_cierre_modulo1.md").write_text(txt, encoding="utf-8")
print("informe_cierre_modulo1.md:", len(txt.splitlines()), "líneas")
