# Villa Elise — Modèle Architectural 3D (avec Toiture 4 pans), CAO 2D & BIM-lite

Reconstruction géométrique ouverte à l'échelle métrique exacte (`1 unité = 1,00 m`, emprise bâtie `8,96 m × 9,16 m`, toiture 4 pans en pavillon `9,72 m × 9,92 m` culminant à `8,15 m` au faîtage, 2 niveaux, ~`134 m²`) à partir du projet HomeByMe **Villa Elise** (`#16243071`) et des vues extérieures réelles.

👉 **[Ouvrir le studio 3D isométrique / 2D en ligne (GitHub Pages)](https://waekh.github.io/villaelise/)**

## Modélisation 3D isométrique (Toiture 4 pans & Coupes par niveau)

| Façade Nord-Ouest (Garage, Balcon, Porche & Toiture 4 pans) | Façade Sud-Est (Jardin & Toiture 4 pans) |
| :---: | :---: |
| ![Vue isométrique Nord-Ouest](./iso/iso-maison-nord-ouest.png) | ![Vue isométrique Sud-Est](./iso/iso-maison-sud-est.png) |

### Vue éclatée (RDC · 1er étage · Toiture 4 pans)
![Vue isométrique éclatée](./iso/iso-eclate.png)

### Coupes isométriques intérieures (RDC & 1er étage)
![Planche coupes isométriques RDC et 1er étage](./iso/iso-planche.png)

## Aperçu des plans 2D vectoriels

| Rez-de-chaussée (`0`) | 1er étage (`1`) |
| :---: | :---: |
| ![Plan Rez-de-chaussée](./villa-elise-rdc.svg) | ![Plan 1er étage](./villa-elise-etage.svg) |

---

## Contenu du dépôt

| Fichier | Format | Logiciels compatibles & Usage |
|---|---|---|
| [`index.html`](./index.html) | **Application Web 3D/2D autonome** | Studio WebGL interactif (projection isométrique orthographique / perspective, affichage/masquage de la toiture 4 pans, vue éclatée, transparence des murs, plans 2D cotés, métrés et export 1 clic). |
| [`villa-elise.glb`](./villa-elise.glb) | **glTF 2.0 Binaire** (PBR) | **Blender**, **SketchUp**, **Three.js**, **Home Assistant (`floor3d-card`)**, Godot/Unity/Unreal, Visionneuse 3D Windows/macOS. Inclut la toiture 4 pans, souche de cheminée double, conduit Est, balcon et poteau du porche. |
| [`villa-elise.obj`](./villa-elise.obj) + [`villa-elise.mtl`](./villa-elise.mtl) | **Wavefront OBJ + MTL** | **Sweet Home 3D**, **SketchUp**, **FreeCAD**, Cinema4D, 3ds Max, Archicad. |
| [`villa-elise-plans.dxf`](./villa-elise-plans.dxf) | **AutoCAD DXF (R12, mètres)** | **AutoCAD**, **DraftSight**, **FreeCAD**, **LibreCAD**, **QCAD**, Revit (plans RDC, 1er étage et plan de toiture 4 pans sur 16 calques séparés). |
| [`villa-elise-rdc.svg`](./villa-elise-rdc.svg) | **SVG Vectoriel coté** | **Home Assistant (`ha-floorplan`)**, Inkscape, Illustrator (`id="room-rdc-..."`). |
| [`villa-elise-etage.svg`](./villa-elise-etage.svg) | **SVG Vectoriel coté** | **Home Assistant (`ha-floorplan`)**, Inkscape, Illustrator (`id="room-r1-..."`). |
| [`villa-elise.json`](./villa-elise.json) | **JSON BIM-lite structuré** | Coordonnées métriques des murs, des 25 ouvertures, de la toiture 4 pans (pente 30°, débords 38 cm, cheminée double, conduit), du balcon, des 18 zones et des 42 équipements. |
| [`import_blender.py`](./import_blender.py) | **Script Python Blender** | Importe `villa-elise.glb` dans Blender et classe les objets en collections `0_Rez_de_chaussee`, `1_Premier_etage`, `2_Toiture`, `3_Exterieur`. |
| [`generate_villa_elise.py`](./generate_villa_elise.py) | **Générateur Python 3** | Régénère tous les formats (`python3 generate_villa_elise.py`). |
| [`render_isometric.py`](./render_isometric.py) | **Moteur de rendu isométrique** | Régénère toutes les vues PNG haute définition du dossier [`iso/`](./iso/). |
| [`villa-elise-pack.zip`](./villa-elise-pack.zip) | **Archive ZIP** | Pack regroupant tous les fichiers exportés. |
