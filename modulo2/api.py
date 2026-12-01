"""API pública del Módulo 2 (clasificación de conducción distractiva).

    from modulo2.api import predict
    resultado = predict(imagen_bytes, umbral=None)

Usa el modelo final guardado (transfer learning con EfficientNet-B0, semilla 0,
`modulo2/models/transfer_final.pt`) en CPU, sin reentrenar ni descargar pesos.
No depende de Streamlit.

Preprocesamiento (idéntico al de entrenamiento y evaluación; registro, sección 11):
  1. Decodificar los bytes y aplicar la orientación EXIF (ImageOps.exif_transpose).
  2. Convertir a RGB.
  3. Redimensionar a 224 x 224 SIN conservar la proporción (geometría «estirar», bicúbica).
  4. Codificar y decodificar como JPEG calidad 90 (las imágenes de entrenamiento se
     guardaron así en data/processed/imagenes/).
  5. Normalizar con la media y la desviación de ImageNet.

Política de alerta (registro, secciones 10 y 17.3):
  puntaje_alerta = 1 - P(conduccion_segura)    (giro, escribir, hablar y otros cuentan como distracción)
  alerta = puntaje_alerta >= umbral            (comparación inclusiva)
  umbral por defecto = umbral elegido en VALIDACIÓN para una prevalencia supuesta de
  distracción del 10 % y un costo de no detectar 20 veces el de una falsa alarma
  (resultados/evaluacion.json, clave "supuesta_costo20"; 0,82 en la versión actual).

Grad-CAM (Selvaraju et al., 2017) de la clase predicha sobre features[8] (mapa 7 x 7).
Se interpola a 224 x 224 y luego a la imagen ORIENTADA (paso 1). Como el paso 3 es un
redimensionamiento sin recorte ni relleno, la correspondencia de píxeles es exacta.
"""
from __future__ import annotations

import io
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps
from torch import nn

from .src.m2.clases import CLASES, NOMBRES
from .src.m2.modelos import construir

RAIZ = Path(__file__).resolve().parent
MODELO = RAIZ / "models" / "transfer_final.pt"
EVALUACION = RAIZ / "resultados" / "evaluacion.json"
TAMANO = 224
CALIDAD_JPEG = 90
MEDIA = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
DESV = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)
CLASE_SEGURA = "conduccion_segura"


@lru_cache(maxsize=1)
def _modelo():
    ck = torch.load(MODELO, map_location="cpu", weights_only=True)
    rcfg = dict(ck["rcfg"])
    rcfg["transfer"] = {**rcfg.get("transfer", {}), "preentrenado": False}  # pesos desde el archivo, sin descargar
    m = construir(rcfg)
    m.load_state_dict(ck["estado"], strict=True)
    return m.eval()


@lru_cache(maxsize=1)
def umbral_por_defecto() -> float:
    with open(EVALUACION, encoding="utf-8") as f:
        return float(json.load(f)["alertas"]["elegidos"]["supuesta_costo20"]["umbral_elegido_en_validacion"])


def preprocesar(imagen: bytes) -> tuple[Image.Image, torch.Tensor]:
    """Devuelve la imagen orientada (RGB, tamaño original) y el tensor 1 x 3 x 224 x 224."""
    with Image.open(io.BytesIO(imagen)) as im:
        orientada = ImageOps.exif_transpose(im).convert("RGB")
    redim = orientada.resize((TAMANO, TAMANO), Image.BICUBIC)
    buf = io.BytesIO()
    redim.save(buf, "JPEG", quality=CALIDAD_JPEG, optimize=True)
    buf.seek(0)
    with Image.open(buf) as im:
        x = torch.from_numpy(np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0).permute(2, 0, 1)
    return orientada, ((x - MEDIA) / DESV).unsqueeze(0)


def predict(imagen: bytes, umbral: float | None = None) -> dict:
    """Clasifica una imagen de un conductor y calcula la alerta y el mapa Grad-CAM.

    Parámetros
      imagen: bytes de un archivo de imagen (JPEG, PNG, ...), p. ej. archivo_subido.getvalue().
      umbral: umbral sobre el puntaje de alerta en [0, 1]; None = umbral por defecto (validación).

    Devuelve un diccionario con:
      clase              etiqueta canónica predicha (una de CLASES)
      probabilidades     {clase: probabilidad} para las 5 clases (suma ~ 1)
      alerta             bool: puntaje_alerta >= umbral
      gradcam            np.ndarray float32 H x W en [0, 1], alineado con la imagen orientada
      clase_explicada    clase cuyo Grad-CAM se devuelve (la predicha)
      puntaje_alerta     1 - P(conduccion_segura)
      umbral             umbral usado
      tamano_orientado   (ancho, alto) de la imagen tras aplicar EXIF, igual a gradcam.shape[::-1]
      transformaciones   descripción del preprocesamiento aplicado
    """
    if umbral is None:
        umbral = umbral_por_defecto()
    if not 0.0 <= float(umbral) <= 1.0:
        raise ValueError(f"umbral fuera de [0, 1]: {umbral}")
    orientada, x = preprocesar(imagen)
    m = _modelo()

    # Grad-CAM necesita gradientes: esta pasada se hace fuera de inference_mode/no_grad
    capa = m.features[-1]
    guardado = {}

    def hook(_mod, _ent, salida):
        guardado["A"] = salida
        salida.register_hook(lambda g: guardado.__setitem__("G", g))

    h = capa.register_forward_hook(hook)
    try:
        with torch.enable_grad():
            z = m(x)
            prob = torch.softmax(z, 1)[0]
            k = int(prob.argmax())
            m.zero_grad(set_to_none=True)
            z[0, k].backward()
    finally:
        h.remove()
    alfa = guardado["G"].mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((alfa * guardado["A"]).sum(1, keepdim=True)).detach()
    cam = nn.functional.interpolate(cam, size=(TAMANO, TAMANO), mode="bilinear", align_corners=False)
    cam = nn.functional.interpolate(cam, size=orientada.size[::-1], mode="bilinear", align_corners=False)[0, 0]
    cam = (cam / cam.max().clamp(min=1e-8)).numpy().astype(np.float32)

    p = prob.detach().numpy().astype(float)
    puntaje = float(1.0 - p[CLASES.index(CLASE_SEGURA)])
    return {
        "clase": CLASES[k],
        "probabilidades": {c: float(v) for c, v in zip(CLASES, p)},
        "alerta": bool(puntaje >= umbral),
        "gradcam": cam,
        "clase_explicada": CLASES[k],
        "puntaje_alerta": puntaje,
        "umbral": float(umbral),
        "tamano_orientado": orientada.size,
        "transformaciones": (
            "EXIF aplicado -> RGB -> redimensionado a 224x224 sin conservar proporción (bicúbica) -> JPEG q90 -> "
            "normalización ImageNet. Grad-CAM (features[8], 7x7) interpolado bilinealmente a 224x224 y luego "
            "al tamaño de la imagen orientada."
        ),
    }


__all__ = ["predict", "preprocesar", "umbral_por_defecto", "CLASES", "NOMBRES"]
