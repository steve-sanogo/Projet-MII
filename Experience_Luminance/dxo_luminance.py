"""Modèle du curseur Luminance du Color Grading de DxO PhotoLab (mini-projet MII, expériences E1 et E2).

Modèle identifié expérimentalement (DxO PhotoLab 10.3.2, preset « No correction », sortie sRGB) :
la courbe tonale de E1 est appliquée indépendamment à chaque canal, dans un espace RGB linéaire
à gamut étendu, puis l'image est reconvertie en sRGB.

- L'espace Rec.2020 est une APPROXIMATION de l'espace de travail « DxO Wide Gamut », dont les
  primaires ne sont pas publiées. Ce n'est pas l'espace interne exact de DxO.
- Les sorties hors gamut sRGB sont simplement écrêtées sur [0, 1] ; DxO applique vraisemblablement
  une compression de gamut, non identifiée.
- Validé sur l'axe neutre pour L dans {±25, ±50, ±75, ±100} (E1) et sur des couleurs pour L = ±50 (E2).

Ce module décrit le comportement observé ; il ne prétend pas reproduire l'implémentation de DxO.
"""
import numpy as np

# Paramètres (A, p, q) de la bosse bêta identifiés dans E1, par mode tonal
E1_PARAMS = {
    "global": (0.702, 0.901, 0.974),
    "shadows": (2.388, 1.279, 4.867),
    "midtones": (9.038, 3.055, 3.119),
    "highlights": (1.923, 4.535, 1.273),
}

# Matrice sRGB linéaire -> Rec.2020 linéaire (blanc D65). Les lignes sont normalisées à 1 :
# un gris (R = G = B) reste un gris, ce qui garantit l'égalité avec le modèle de E1 sur l'axe neutre.
_M = np.array([[0.6273847255, 0.3292677299, 0.0433475445],
               [0.0690297083, 0.9196085249, 0.0113617668],
               [0.0163651127, 0.0880218831, 0.8956130042]])
SRGB_TO_REC2020 = _M / _M.sum(axis=1, keepdims=True)
REC2020_TO_SRGB = np.linalg.inv(SRGB_TO_REC2020)


def srgb_decode(c):
    """Valeurs sRGB encodées -> linéaires."""
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb_encode(x):
    """Valeurs linéaires -> sRGB encodées, étendu aux valeurs hors [0, 1] (signe conservé)."""
    m = np.abs(x)
    return np.sign(x) * np.where(m <= 0.0031308, 12.92 * m, 1.055 * m ** (1 / 2.4) - 0.055)


def tone_curve(t, mode, slider):
    """Courbe de E1 : t + (L/100) A t^p (1 - t)^q, sur l'échelle tonale encodée t dans [0, 1]."""
    A, p, q = E1_PARAMS[mode]
    t = np.clip(t, 0, 1)
    return np.clip(t + slider / 100 * A * t ** p * (1 - t) ** q, 0, 1)


def apply_luminance(image, mode, slider):
    """Applique le réglage Luminance (un seul mode tonal) à une image sRGB.

    image  : tableau (..., 3) sRGB encodé, flottant dans [0, 1] ou entier (uint8, uint16).
    mode   : "global", "shadows", "midtones" ou "highlights".
    slider : valeur du curseur Luminance, dans [-100, 100].
    Retourne une image de même forme et de même type.
    """
    if mode not in E1_PARAMS:
        raise ValueError(f"mode inconnu : {mode!r}")
    dtype = image.dtype
    scale = np.iinfo(dtype).max if np.issubdtype(dtype, np.integer) else 1.0
    rgb = image.astype(np.float64) / scale

    working = srgb_decode(rgb) @ SRGB_TO_REC2020.T                          # 1. sRGB -> Rec.2020 linéaire
    working = srgb_decode(tone_curve(srgb_encode(working), mode, slider))   # 2. courbe de E1 sur chaque canal encodé
    out = np.clip(srgb_encode(working @ REC2020_TO_SRGB.T), 0, 1)           # 3. retour en sRGB, écrêtage du gamut

    if np.issubdtype(dtype, np.integer):
        return np.round(out * scale).astype(dtype)
    return out.astype(dtype)
