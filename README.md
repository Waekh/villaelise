# Villa Elise — Modèle Architectural 3D, CAO 2D & BIM-lite

Reconstruction géométrique ouverte à l'échelle métrique exacte (`1 unité = 1,00 m`, emprise `8,96 m × 9,16 m`, 2 niveaux, ~`134 m²`) à partir du projet HomeByMe **Villa Elise** (`#16243071` / `AA7995ED-D944-4F14-9AF3-A51A2390B40B`).

👉 **[Ouvrir le studio 3D isométrique / 2D en ligne (GitHub Pages)](https://waekh.github.io/villaelise/)**

## Modélisation 3D isométrique

| Façade Nord-Ouest (Garage & Porche) | Façade Sud-Est (Jardin) |
| :---: | :---: |
| ![Vue isométrique Nord-Ouest](./iso/iso-maison-nord-ouest.png) | ![Vue isométrique Sud-Est](./iso/iso-maison-sud-est.png) |

![Planche coupes isométriques RDC et 1er étage](./iso/iso-planche.png)

*(Généré par [`render_isometric.py`](./render_isometric.py) en projection orthographique isométrique vraie 45° / 35,264° : [`iso-maison-nord-ouest.png`](./iso/iso-maison-nord-ouest.png), [`iso-maison-sud-est.png`](./iso/iso-maison-sud-est.png), [`iso-rdc.png`](./iso/iso-rdc.png), [`iso-etage.png`](./iso/iso-etage.png), [`iso-planche.png`](./iso/iso-planche.png)).*

## Aperçu des plans 2D vectoriels

| Rez-de-chaussée (`0`) | 1er étage (`1`) |
| :---: | :---: |
| ![Plan Rez-de-chaussée](./villa-elise-rdc.svg) | ![Plan 1er étage](./villa-elise-etage.svg) |

---

## Contenu du dépôt

| Fichier | Format | Logiciels compatibles & Usage |
|---|---|---|
| [`index.html`](./index.html) | **Application Web 3D/2D autonome** | Studio WebGL interactif (orbite 3D, isolation RDC/Étage, vue éclatée, transparence des murs, inspection des pièces, métrés et export en 1 clic). Ouvrable localement ou via GitHub Pages. |
| [`villa-elise.glb`](./villa-elise.glb) | **glTF 2.0 Binaire** (PBR) | **Blender**, **SketchUp**, **Three.js**, **Home Assistant (`floor3d-card`)**, Godot/Unity/Unreal, Visionneuse 3D Windows/macOS. |
| [`villa-elise.obj`](./villa-elise.obj) + [`villa-elise.mtl`](./villa-elise.mtl) | **Wavefront OBJ + MTL** | **Sweet Home 3D**, **SketchUp**, **FreeCAD**, Cinema4D, 3ds Max, Archicad. |
| [`villa-elise-plans.dxf`](./villa-elise-plans.dxf) | **AutoCAD DXF (R12, mètres)** | **AutoCAD**, **DraftSight**, **FreeCAD**, **LibreCAD**, **QCAD**, Revit (15 calques séparés : murs porteurs, cloisons, menuiseries, pièces, mobilier, escalier, cotes). |
| [`villa-elise-rdc.svg`](./villa-elise-rdc.svg) | **SVG Vectoriel coté** | **Home Assistant (`ha-floorplan`)**, Inkscape, Illustrator (`id="room-rdc-..."` sur chaque pièce). |
| [`villa-elise-etage.svg`](./villa-elise-etage.svg) | **SVG Vectoriel coté** | **Home Assistant (`ha-floorplan`)**, Inkscape, Illustrator (`id="room-r1-..."` sur chaque pièce). |
| [`villa-elise.json`](./villa-elise.json) | **JSON BIM-lite structuré** | Coordonnées métriques de tous les murs, des 25 ouvertures (largeur, allège, linteau), polygones des 18 zones, escalier, mobilier et catalogue des 42 équipements. |
| [`import_blender.py`](./import_blender.py) | **Script Python Blender** | Importe `villa-elise.glb` dans Blender 3.x / 4.x et classe automatiquement les objets dans les collections `0_Rez_de_chaussee`, `1_Premier_etage` et `2_Exterieur`. |
| [`generate_villa_elise.py`](./generate_villa_elise.py) | **Générateur Python 3** | Script source permettant de modifier n'importe quelle cote/hauteur et de régénérer tous les formats (`python3 generate_villa_elise.py`). |
| [`villa-elise-pack.zip`](./villa-elise-pack.zip) | **Archive ZIP** | Pack regroupant tous les fichiers ci-dessus. |

---

## Métrés par niveau

### Rez-de-chaussée (`z = 0,00 m`, HSP `2,50 m`)
* **Garage / Atelier aménagé** : `19,17 m²` au sol (`21,50 m²` de murs) + dressings Nord (`1,90 m²`) et Sud (`1,60 m²`)
* **Entrée & Dégagement** : `12,99 m²` au sol (`39,73 m²` de murs) + placard entrée (`0,90 m²`)
* **Suite RDC** : `9,41 m²` au sol (`29,13 m²` de murs) + WC indépendant (`0,80 m²`)
* **Buanderie** : `6,87 m²` au sol (`21,40 m²` de murs)
* **Cuisine RDC** : `6,55 m²` au sol (`21,06 m²` de murs)
* **Coin salon RDC** : `4,70 m²` au sol (`9,46 m²` de murs)

### 1er étage (`z = 2,70 m`, HSP `2,50 m`, dalle `0,20 m`)
* **Séjour & Salle à manger (`Living room`)** : `20,51 m²` au sol (`32,15 m²` de murs) + volume technique (`0,90 m²`)
* **Cuisine principale & Dégagement (`Kitchen`)** : `14,36 m²` au sol (`45,91 m²` de murs)
* **Chambre parentale (`Bedroom`)** : `13,62 m²` au sol (`26,97 m²` de murs) + dressing Est (`1,20 m²`)
* **Bureau / Chambre 2 (`Kitchen 2`)** : `11,34 m²` au sol (`29,92 m²` de murs)
* **Salle de bain (`Bathroom`)** : `4,40 m²` au sol (`21,80 m²` de murs) + WC indépendant (`1,00 m²`)
