# Expérience Luminance : Color Grading de DxO PhotoLab

Mini-projet du cours *Machine Intelligence of Images* (Master 2 MVA, ENS Paris-Saclay).

## Objectif

Identifier expérimentalement, en boîte noire, le comportement du curseur **Luminance** de l'outil Color Grading de DxO PhotoLab 10.3.2, dans ses quatre modes (Global, Shadows, Midtones, Highlights), puis proposer une implémentation mathématique plausible de ce comportement.

Le modèle décrit le comportement observé sur les exports de DxO ; il ne prétend pas reproduire l'algorithme interne du logiciel.

## Les trois expériences

| Notebook | Expérience | Résultat principal |
|---|---|---|
| `MII-Project_E1.ipynb` | **E1 : Identification tonale** sur un dégradé de gris synthétique (32 exports, L = ±25 à ±100) | Courbe bêta sur l'échelle sRGB encodée : $V_{out} = V + \frac{L}{100} A_k V^{p_k}(1-V)^{q_k}$, 3 paramètres par mode |
| `MII-Project_E2.ipynb` | **E2 : Identification colorimétrique** sur une mire de 144 aplats (L = ±50) | Courbe de E1 appliquée à chaque canal dans l'espace Rec.2020 (approximation de « DxO Wide Gamut ») ; ΔE00 moyen 0,13 |
| `MII-Project_E3.ipynb` | **E3 : Validation** sur trois photographies naturelles (L = ±40, ±75), sans réajustement | ΔE00 moyen 0,17 ; écarts principalement dans les ombres profondes |

## Le module `dxo_luminance.py`

Implémentation finale du modèle, issue de E1 et E2 :

```python
from dxo_luminance import apply_luminance
image_out = apply_luminance(image, mode="midtones", slider=40)
```

`image` est une image sRGB `(..., 3)` en flottant dans [0, 1], `uint8` ou `uint16` ; `mode` vaut `"global"`, `"shadows"`, `"midtones"` ou `"highlights"` ; `slider` est dans [−100, 100]. Les paramètres de E1 sont fixés dans `E1_PARAMS`. E2 et E3 importent ce module.

## Organisation

```
Experience_Luminance/             (dossier local : MII/)
├── README.md
├── dxo_luminance.py              modèle final
├── MII-Project_E1.ipynb          notebooks définitifs
├── MII-Project_E2.ipynb
├── MII-Project_E3.ipynb
├── data/                         données expérimentales (non modifiées)
│   ├── E1/                       E1 : dégradé de gris (input/), export neutre et 32 exports DxO (dxo_exports/)
│   ├── E2/                       E2 : mire, export neutre et 8 exports
│   └── E3/                       E3 : photographies d'entrée et exports (avec les fichiers .dop de DxO)
├── results/
│   ├── E1/                       tableaux et figure produits par E1
│   ├── E2/                       tableaux et figures produits par E2 (complete/ : résultats de E2_complete)
│   └── E3/                       tableaux et figures produits par E3
├── old/                          versions antérieures des notebooks, conservées pour la traçabilité
└── claude_generated/             synthèses Markdown et script générés par Claude
```

**Contenu publié sur GitHub.** Les images TIFF de `data/` (environ 650 Mo) ne sont pas publiées, de même que les dossiers locaux `old/` et `claude_generated/` (voir `.gitignore`). Le dépôt contient les notebooks exécutés (avec toutes leurs sorties), le module, l'ensemble des résultats, le fichier CSV décrivant la mire de E2 et les fichiers `.dop` de DxO disponibles. Pour réexécuter les notebooks, il faut replacer les images dans `data/` selon l'arborescence ci-dessus.

`old/MII-Project_E2_complete.ipynb` (dossier local, non publié) contient toutes les analyses approfondies de E2 (diagnostics, variantes, espaces de travail supplémentaires). Les notebooks archivés utilisent des chemins relatifs à la racine du projet : ils ne sont pas destinés à être réexécutés depuis le dossier `old/`.

## Environnement

Environnement Conda : `mva-mii-colorgrading` (Python 3.11 ; numpy, pandas, matplotlib, scipy, scikit-image, tifffile, Pillow, Jupyter).

```bash
conda activate mva-mii-colorgrading
jupyter lab
```

Les notebooks s'exécutent depuis la **racine du projet** (chemins relatifs `data/...` et `results/...`).

## Ordre d'exécution

1. `MII-Project_E1.ipynb` : identifie les paramètres du modèle tonal. Si `data/E1/input/grayscale_gradient.tif` est absent, le notebook le régénère (de façon déterministe) ; s'il est présent, il vérifie qu'il est identique au dégradé régénéré.
2. `MII-Project_E2.ipynb` : identifie la reconstruction colorimétrique et valide le module `dxo_luminance.py`.
3. `MII-Project_E3.ipynb` : valide le modèle sur les photographies naturelles.

Les paramètres de E1 sont recopiés dans `dxo_luminance.py` : E2 et E3 peuvent donc être exécutés indépendamment de E1.

## Remarques de traçabilité

- Le fichier `.dop` du dégradé de E1 (réglages DxO) n'est plus disponible. Les réglages qu'il contenait (DxO PhotoLab 10.3.2, preset « No correction », pipeline WideGamut, sortie sRGB, Balance = 0) restent visibles dans les sorties enregistrées du notebook E1.
- Les deux exports du portrait (E3) ont été refaits après la détection d'exports cumulatifs. L'export Midtones −40 a été produit dans DxO à partir de l'export neutre `reference.tif` (voir `data/E3/dxo_exports/portrait/reference.tif.dop`). Le `.dop` de `portrait.tif` n'est plus disponible.
