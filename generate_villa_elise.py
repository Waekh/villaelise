#!/usr/bin/env python3
"""
Générateur complet du modèle architectural ouvert de « Villa Elise » (HomeByMe ID 16243071).
Produit :
  - villa-elise.json       (modèle BIM/architectural structuré complet, unités en mètres)
  - villa-elise.glb        (modèle 3D glTF 2.0 binaire avec découpes réelles portes/fenêtres & matériaux PBR)
  - villa-elise.obj / .mtl (modèle 3D Wavefront universel groupé par niveau et catégorie)
  - villa-elise-plans.dxf  (plans CAO 2D AutoCAD/DraftSight/FreeCAD/LibreCAD multi-calques)
  - villa-elise-rdc.svg    (plan d'architecte 2D vectoriel coté — Rez-de-chaussée, prêt Home Assistant)
  - villa-elise-etage.svg  (plan d'architecte 2D vectoriel coté — 1er étage, prêt Home Assistant)
  - import_blender.py      (script Python d'import automatique dans Blender)
  - villa-elise-pack.zip   (archive complète prête à télécharger)
"""

from __future__ import annotations
import json
import math
import os
import struct
import zipfile
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# 1. DONNÉES ARCHITECTURALES CALIBRÉES (Échelle 57.0 px = 1.000 m, erreur < 1%)
# ==============================================================================
# Système de coordonnées plan :
#   Origine (0, 0) = Coin extérieur Nord-Ouest de l'emprise globale (8.96 m × 9.16 m)
#   +X = Est (droite du plan, de 0.00 à 8.96 m)
#   +Y = Sud (bas du plan, de 0.00 à 9.16 m)
#   +Z = Hauteur verticale (RDC: z=0.00..2.50 m, dalle: 2.50..2.70 m, R+1: 2.70..5.20 m)

VILLA_DATA = {
    "project": {
        "name": "Villa Elise",
        "slug": "villa-elise-2",
        "author": "tino.geek",
        "homebyme_id": 16243071,
        "homebyme_uuid": "AA7995ED-D944-4F14-9AF3-A51A2390B40B",
        "source_url": "https://home.by.me/en/project/1034d951facbc3adb2670ec/villa-elise-2",
        "units": "meters",
        "calibration_px_per_meter": 57.0,
        "envelope": {"width_x": 8.96, "depth_y": 9.16, "total_height_z": 8.28},
        "reported_total_surface_m2": 134.0,
    },
    "levels": [
        {
            "id": "rdc",
            "index": 0,
            "name": "Rez-de-chaussée",
            "elevation_z": 0.00,
            "wall_height": 2.50,
            "slab_thickness": 0.20,
            # Emprise de la dalle RDC (encoche porche d'entrée Nord-Ouest 2.00 m × 1.60 m)
            "slab_polygon": [
                [2.00, 0.00], [8.96, 0.00], [8.96, 9.16],
                [0.00, 9.16], [0.00, 1.60], [2.00, 1.60]
            ],
            "slab_holes": [],
        },
        {
            "id": "etage",
            "index": 1,
            "name": "1er étage",
            "elevation_z": 2.70,
            "wall_height": 2.50,
            "slab_thickness": 0.20,
            # Emprise complète 8.96 × 9.16 m (porte-à-faux au-dessus du porche d'entrée Nord-Ouest)
            "slab_polygon": [
                [0.00, 0.00], [8.96, 0.00], [8.96, 9.16], [0.00, 9.16]
            ],
            # Trémie d'escalier
            "slab_holes": [
                [[3.34, 0.26], [4.50, 0.26], [4.50, 1.95], [3.34, 1.95]]
            ],
        },
    ],
    "walls": [
        # ---------------- REZ-DE-CHAUSSÉE (level: rdc) ----------------
        # Murs extérieurs (épaisseur 0.26 m, centrés sur l'axe du mur)
        {
            "id": "rdc_ext_north_main", "level": "rdc", "kind": "exterior",
            "p1": [2.00, 0.13], "p2": [8.96, 0.13], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_garage_door", "type": "garage_door", "offset": 3.49, "width": 2.32, "sill": 0.00, "height": 2.10, "label": "Porte garage sectionnelle"}
            ]
        },
        {
            "id": "rdc_ext_porch_east", "level": "rdc", "kind": "exterior",
            "p1": [2.13, 0.26], "p2": [2.13, 1.60], "thickness": 0.26, "height": 2.50,
            "openings": []
        },
        {
            "id": "rdc_ext_porch_south", "level": "rdc", "kind": "exterior",
            "p1": [0.00, 1.73], "p2": [2.26, 1.73], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_front_door", "type": "door", "offset": 0.90, "width": 0.84, "sill": 0.00, "height": 2.15, "swing": "in-right", "label": "Porte d'entrée"}
            ]
        },
        {
            "id": "rdc_ext_west", "level": "rdc", "kind": "exterior",
            "p1": [0.13, 1.86], "p2": [0.13, 9.16], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_rdc_w1", "type": "window", "offset": 0.37, "width": 1.16, "sill": 1.00, "height": 1.15, "label": "Fenêtre Entrée"},
                {"id": "op_rdc_w2", "type": "window", "offset": 2.37, "width": 0.61, "sill": 1.15, "height": 1.00, "label": "Fenêtre Buanderie"}
            ]
        },
        {
            "id": "rdc_ext_east", "level": "rdc", "kind": "exterior",
            "p1": [8.83, 0.26], "p2": [8.83, 9.16], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_rdc_e1", "type": "french_window", "offset": 3.57, "width": 1.49, "sill": 0.00, "height": 2.15, "label": "Baie vitrée Est"}
            ]
        },
        {
            "id": "rdc_ext_south", "level": "rdc", "kind": "exterior",
            "p1": [0.26, 9.03], "p2": [8.70, 9.03], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_rdc_s1", "type": "window", "offset": 0.14, "width": 0.60, "sill": 1.40, "height": 0.75, "label": "Châssis douche"},
                {"id": "op_rdc_s2", "type": "french_window", "offset": 2.34, "width": 1.30, "sill": 0.00, "height": 2.15, "label": "Porte-fenêtre Suite"},
                {"id": "op_rdc_s3", "type": "door_glass", "offset": 5.21, "width": 0.99, "sill": 0.00, "height": 2.15, "label": "Porte vitrée Cuisine RDC"},
                {"id": "op_rdc_s4", "type": "window", "offset": 6.37, "width": 1.51, "sill": 0.95, "height": 1.20, "label": "Fenêtre Cuisine RDC"}
            ]
        },
        # Refend & cloisons intérieures RDC
        {
            "id": "rdc_int_spine", "level": "rdc", "kind": "interior",
            "p1": [4.55, 0.26], "p2": [4.55, 8.90], "thickness": 0.10, "height": 2.50,
            "openings": [
                {"id": "op_rdc_garage_access", "type": "door", "offset": 2.69, "width": 0.80, "sill": 0.00, "height": 2.04, "swing": "in-right", "label": "Porte Entrée-Studio"}
            ]
        },
        {
            "id": "rdc_int_stair_west", "level": "rdc", "kind": "interior",
            "p1": [3.32, 1.80], "p2": [3.32, 3.88], "thickness": 0.08, "height": 2.50,
            "openings": [
                {"id": "op_rdc_hall_pass", "type": "open_pass", "offset": 1.15, "width": 0.80, "sill": 0.00, "height": 2.20, "label": "Passage dégagement"}
            ]
        },
        {
            "id": "rdc_int_placard_north", "level": "rdc", "kind": "interior",
            "p1": [0.26, 3.42], "p2": [2.65, 3.42], "thickness": 0.08, "height": 2.50,
            "openings": [
                {"id": "op_rdc_placard", "type": "sliding_door", "offset": 0.20, "width": 1.95, "sill": 0.00, "height": 2.04, "label": "Façade placard entrée"}
            ]
        },
        {
            "id": "rdc_int_placard_east", "level": "rdc", "kind": "interior",
            "p1": [2.65, 3.42], "p2": [2.65, 3.92], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "rdc_int_buanderie_north", "level": "rdc", "kind": "interior",
            "p1": [0.26, 3.92], "p2": [3.36, 3.92], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "rdc_int_buanderie_east", "level": "rdc", "kind": "interior",
            "p1": [3.32, 3.92], "p2": [3.32, 6.32], "thickness": 0.08, "height": 2.50,
            "openings": [
                {"id": "op_rdc_buanderie", "type": "sliding_door", "offset": 0.70, "width": 1.03, "sill": 0.00, "height": 2.04, "label": "Galandage Eclisse 103x204"}
            ]
        },
        {
            "id": "rdc_int_suite_north", "level": "rdc", "kind": "interior",
            "p1": [0.26, 6.32], "p2": [4.50, 6.32], "thickness": 0.08, "height": 2.50,
            "openings": [
                {"id": "op_rdc_suite", "type": "door", "offset": 3.18, "width": 0.89, "sill": 0.00, "height": 2.04, "swing": "in-left", "label": "Porte Suite RDC"}
            ]
        },
        {
            "id": "rdc_int_wc_south", "level": "rdc", "kind": "interior",
            "p1": [0.26, 7.42], "p2": [1.16, 7.42], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "rdc_int_wc_east", "level": "rdc", "kind": "interior",
            "p1": [1.16, 6.36], "p2": [1.16, 7.42], "thickness": 0.08, "height": 2.50,
            "openings": [
                {"id": "op_rdc_wc", "type": "door", "offset": 0.15, "width": 0.73, "sill": 0.00, "height": 2.04, "swing": "out-right", "label": "Porte WC RDC"}
            ]
        },
        {
            "id": "rdc_int_room9_south", "level": "rdc", "kind": "interior",
            "p1": [4.60, 2.81], "p2": [5.35, 2.81], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "rdc_int_room9_east", "level": "rdc", "kind": "interior",
            "p1": [5.35, 0.26], "p2": [5.35, 2.81], "thickness": 0.06, "height": 2.50,
            "openings": [
                {"id": "op_rdc_agem1", "type": "sliding_door", "offset": 0.20, "width": 2.15, "sill": 0.00, "height": 2.20, "label": "Portes dressing Agem 1"}
            ]
        },
        {
            "id": "rdc_int_room10_north", "level": "rdc", "kind": "interior",
            "p1": [4.60, 4.30], "p2": [5.28, 4.30], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "rdc_int_room10_east", "level": "rdc", "kind": "interior",
            "p1": [5.28, 4.30], "p2": [5.28, 7.22], "thickness": 0.06, "height": 2.50,
            "openings": [
                {"id": "op_rdc_agem2", "type": "sliding_door", "offset": 0.25, "width": 2.40, "sill": 0.00, "height": 2.20, "label": "Portes dressing Agem 2"}
            ]
        },
        {
            "id": "rdc_int_kitchen_north", "level": "rdc", "kind": "interior",
            "p1": [4.60, 7.22], "p2": [8.70, 7.22], "thickness": 0.08, "height": 2.50,
            "openings": [
                {"id": "op_rdc_kitchen_open", "type": "open_pass", "offset": 1.00, "width": 1.79, "sill": 0.00, "height": 2.15, "label": "Ouverture Cuisine RDC"}
            ]
        },

        # ---------------- 1ER ÉTAGE (level: etage) ----------------
        # Murs extérieurs (épaisseur 0.26 m)
        {
            "id": "r1_ext_north", "level": "etage", "kind": "exterior",
            "p1": [0.00, 0.13], "p2": [8.96, 0.13], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_r1_n1", "type": "window", "offset": 0.95, "width": 1.00, "sill": 1.05, "height": 1.10, "label": "Fenêtre Cuisine R+1"},
                {"id": "op_r1_n2", "type": "window", "offset": 3.49, "width": 0.88, "sill": 1.05, "height": 1.10, "label": "Fenêtre Escalier"},
                {"id": "op_r1_n3", "type": "french_window", "offset": 5.74, "width": 1.80, "sill": 0.10, "height": 2.05, "label": "Baie Salle à manger"}
            ]
        },
        {
            "id": "r1_ext_west", "level": "etage", "kind": "exterior",
            "p1": [0.13, 0.26], "p2": [0.13, 9.16], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_r1_w1", "type": "window", "offset": 3.14, "width": 0.60, "sill": 1.25, "height": 0.90, "label": "Fenêtre Salle de bain"}
            ]
        },
        {
            "id": "r1_ext_east", "level": "etage", "kind": "exterior",
            "p1": [8.83, 0.26], "p2": [8.83, 9.16], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_r1_e1", "type": "window", "offset": 0.53, "width": 0.72, "sill": 0.95, "height": 1.20, "label": "Fenêtre Est Séjour"}
            ]
        },
        {
            "id": "r1_ext_south", "level": "etage", "kind": "exterior",
            "p1": [0.26, 9.03], "p2": [8.70, 9.03], "thickness": 0.26, "height": 2.50,
            "openings": [
                {"id": "op_r1_s1", "type": "window", "offset": 0.64, "width": 1.80, "sill": 0.90, "height": 1.25, "label": "Fenêtre Bureau / Ch. 2"},
                {"id": "op_r1_s2", "type": "french_window", "offset": 3.86, "width": 1.40, "sill": 0.00, "height": 2.15, "label": "Porte-fenêtre Chambre 1"},
                {"id": "op_r1_s3", "type": "french_window", "offset": 6.48, "width": 1.40, "sill": 0.00, "height": 2.15, "label": "Porte-fenêtre Chambre 2"}
            ]
        },
        # Cloisons intérieures 1er étage
        {
            "id": "r1_int_left_spine", "level": "etage", "kind": "interior",
            "p1": [3.29, 0.26], "p2": [3.29, 8.90], "thickness": 0.10, "height": 2.50,
            "openings": [
                {"id": "op_r1_kitchen_pass", "type": "open_pass", "offset": 1.67, "width": 0.90, "sill": 0.00, "height": 2.20, "label": "Ouverture Cuisine"},
                {"id": "op_r1_bath_door", "type": "sliding_door", "offset": 2.92, "width": 0.83, "sill": 0.00, "height": 2.04, "label": "Galandage verre Eclisse 83x204"},
                {"id": "op_r1_wc_door", "type": "door", "offset": 3.92, "width": 0.76, "sill": 0.00, "height": 2.04, "swing": "out-right", "label": "Porte WC R+1"},
                {"id": "op_r1_office_door", "type": "door", "offset": 4.92, "width": 0.83, "sill": 0.00, "height": 2.04, "swing": "in-left", "label": "Porte Bureau / Ch. 2"}
            ]
        },
        {
            "id": "r1_int_right_spine", "level": "etage", "kind": "interior",
            "p1": [4.55, 0.26], "p2": [4.55, 6.04], "thickness": 0.10, "height": 2.50,
            "openings": [
                {"id": "op_r1_living_open", "type": "open_pass", "offset": 1.69, "width": 1.58, "sill": 0.00, "height": 2.30, "label": "Ouverture Palier-Séjour"}
            ]
        },
        {
            "id": "r1_int_bath_north", "level": "etage", "kind": "interior",
            "p1": [0.26, 2.98], "p2": [3.24, 2.98], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "r1_int_wc_north", "level": "etage", "kind": "interior",
            "p1": [1.84, 4.14], "p2": [3.24, 4.14], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "r1_int_wc_west", "level": "etage", "kind": "interior",
            "p1": [1.84, 4.14], "p2": [1.84, 4.98], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "r1_int_bath_south", "level": "etage", "kind": "interior",
            "p1": [0.26, 4.98], "p2": [3.24, 4.98], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "r1_int_bedroom_north", "level": "etage", "kind": "interior",
            "p1": [3.34, 6.04], "p2": [8.70, 6.04], "thickness": 0.08, "height": 2.50,
            "openings": [
                {"id": "op_r1_bedroom_door", "type": "door", "offset": 0.18, "width": 0.88, "sill": 0.00, "height": 2.04, "swing": "in-left", "label": "Porte Chambre principale"}
            ]
        },
        {
            "id": "r1_int_room8_north", "level": "etage", "kind": "interior",
            "p1": [7.77, 5.05], "p2": [8.70, 5.05], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "r1_int_room8_west", "level": "etage", "kind": "interior",
            "p1": [7.77, 5.05], "p2": [7.77, 6.00], "thickness": 0.08, "height": 2.50,
            "openings": []
        },
        {
            "id": "r1_int_dressing_west", "level": "etage", "kind": "interior",
            "p1": [8.22, 6.08], "p2": [8.22, 8.90], "thickness": 0.06, "height": 2.50,
            "openings": [
                {"id": "op_r1_dressing_open", "type": "open_pass", "offset": 0.40, "width": 2.00, "sill": 0.00, "height": 2.20, "label": "Accès dressing chambre"}
            ]
        },
    ],
    "rooms": [
        # RDC
        {"id": "room-rdc-entree", "level": "rdc", "name": "Entrée", "usage": "Entrée & Dégagement", "area_m2": 12.99, "wall_area_m2": 39.73, "color": "#e8e6e1",
         "label_pos": [3.90, 3.60], "polygon": [[0.26, 1.86], [2.26, 1.86], [2.26, 0.26], [4.50, 0.26], [4.50, 6.28], [3.36, 6.28], [3.36, 3.88], [2.69, 3.88], [2.69, 3.38], [0.26, 3.38]]},
        {"id": "room-rdc-placard", "level": "rdc", "name": "Placard entrée", "usage": "Rangement", "area_m2": 0.90, "wall_area_m2": 6.20, "color": "#dcd8d0",
         "label_pos": [1.45, 3.65], "polygon": [[0.26, 3.46], [2.61, 3.46], [2.61, 3.88], [0.26, 3.88]]},
        {"id": "room-rdc-buanderie", "level": "rdc", "name": "Buanderie", "usage": "Buanderie / Cellier", "area_m2": 6.87, "wall_area_m2": 21.40, "color": "#e3e5e8",
         "label_pos": [1.80, 5.15], "polygon": [[0.26, 3.96], [3.28, 3.96], [3.28, 6.28], [0.26, 6.28]]},
        {"id": "room-rdc-wc", "level": "rdc", "name": "WC RDC", "usage": "Sanitaires", "area_m2": 0.80, "wall_area_m2": 8.50, "color": "#dde6ed",
         "label_pos": [0.71, 6.90], "polygon": [[0.26, 6.36], [1.12, 6.36], [1.12, 7.38], [0.26, 7.38]]},
        {"id": "room-rdc-suite", "level": "rdc", "name": "Suite", "usage": "Suite parentale / Bureau RDC", "area_m2": 9.41, "wall_area_m2": 29.13, "color": "#ede8df",
         "label_pos": [2.85, 7.80], "polygon": [[1.20, 6.36], [4.50, 6.36], [4.50, 8.90], [0.26, 8.90], [0.26, 7.46], [1.20, 7.46]]},
        {"id": "room-rdc-garage", "level": "rdc", "name": "Garage", "usage": "Garage aménagé / Atelier", "area_m2": 19.17, "wall_area_m2": 21.50, "color": "#eceae4",
         "label_pos": [6.90, 3.60], "polygon": [[5.38, 0.26], [8.70, 0.26], [8.70, 5.05], [6.50, 5.05], [6.50, 7.18], [5.31, 7.18], [5.31, 4.26], [4.60, 4.26], [4.60, 2.85], [5.38, 2.85]]},
        {"id": "room-rdc-living", "level": "rdc", "name": "Living room RDC", "usage": "Coin salon RDC", "area_m2": 4.70, "wall_area_m2": 9.46, "color": "#eadcc9",
         "label_pos": [7.60, 6.10], "polygon": [[6.50, 5.05], [8.70, 5.05], [8.70, 7.18], [6.50, 7.18]]},
        {"id": "room-rdc-room9", "level": "rdc", "name": "Dressing Nord (room 9)", "usage": "Dressing Agem", "area_m2": 1.90, "wall_area_m2": 11.20, "color": "#dfd9ce",
         "label_pos": [4.97, 1.55], "polygon": [[4.60, 0.26], [5.32, 0.26], [5.32, 2.77], [4.60, 2.77]]},
        {"id": "room-rdc-room10", "level": "rdc", "name": "Dressing Sud (room 10)", "usage": "Dressing Agem", "area_m2": 1.60, "wall_area_m2": 11.00, "color": "#dfd9ce",
         "label_pos": [4.94, 5.75], "polygon": [[4.60, 4.34], [5.25, 4.34], [5.25, 7.18], [4.60, 7.18]]},
        {"id": "room-rdc-kitchen", "level": "rdc", "name": "Kitchen RDC", "usage": "Cuisine d'été / Studio", "area_m2": 6.55, "wall_area_m2": 21.06, "color": "#e2e4e6",
         "label_pos": [6.65, 8.10], "polygon": [[4.60, 7.26], [8.70, 7.26], [8.70, 8.90], [4.60, 8.90]]},

        # 1ER ÉTAGE
        {"id": "room-r1-kitchen", "level": "etage", "name": "Kitchen", "usage": "Cuisine principale & Dégagement", "area_m2": 14.36, "wall_area_m2": 45.91, "color": "#dedbd6",
         "label_pos": [2.05, 1.85], "polygon": [[0.26, 0.26], [3.24, 0.26], [3.24, 1.95], [4.50, 1.95], [4.50, 6.00], [3.34, 6.00], [3.34, 2.94], [0.26, 2.94]]},
        {"id": "room-r1-bathroom", "level": "etage", "name": "Bathroom", "usage": "Salle de bain (baignoire)", "area_m2": 4.40, "wall_area_m2": 21.80, "color": "#d7e3ea",
         "label_pos": [1.55, 3.65], "polygon": [[0.26, 3.02], [3.24, 3.02], [3.24, 4.10], [1.80, 4.10], [1.80, 4.94], [0.26, 4.94]]},
        {"id": "room-r1-wc", "level": "etage", "name": "Bathroom 2 (WC)", "usage": "WC indépendant étage", "area_m2": 1.00, "wall_area_m2": 10.20, "color": "#cde0eb",
         "label_pos": [2.54, 4.56], "polygon": [[1.88, 4.18], [3.24, 4.18], [3.24, 4.94], [1.88, 4.94]]},
        {"id": "room-r1-office", "level": "etage", "name": "Kitchen 2 (Bureau / Ch. 2)", "usage": "Bureau / Chambre d'amis", "area_m2": 11.34, "wall_area_m2": 29.92, "color": "#e8CFA8",
         "label_pos": [1.75, 6.95], "polygon": [[0.26, 5.02], [3.24, 5.02], [3.24, 8.90], [0.26, 8.90]]},
        {"id": "room-r1-living", "level": "etage", "name": "Living room", "usage": "Séjour & Salle à manger", "area_m2": 20.51, "wall_area_m2": 32.15, "color": "#ebd2a9",
         "label_pos": [6.55, 3.15], "polygon": [[4.60, 0.26], [8.70, 0.26], [8.70, 5.01], [7.73, 5.01], [7.73, 6.00], [4.60, 6.00]]},
        {"id": "room-r1-room8", "level": "etage", "name": "Gaine / Rangement (room 8)", "usage": "Volume technique / Cheminée", "area_m2": 0.90, "wall_area_m2": 9.40, "color": "#c8c3ba",
         "label_pos": [8.23, 5.52], "polygon": [[7.81, 5.09], [8.70, 5.09], [8.70, 6.00], [7.81, 6.00]]},
        {"id": "room-r1-bedroom", "level": "etage", "name": "Bedroom", "usage": "Chambre parentale", "area_m2": 13.62, "wall_area_m2": 26.97, "color": "#dcc7b8",
         "label_pos": [5.75, 7.50], "polygon": [[3.34, 6.08], [8.19, 6.08], [8.19, 8.90], [3.34, 8.90]]},
        {"id": "room-r1-dressing", "level": "etage", "name": "Dressing (Kitchen 3)", "usage": "Dressing chambre", "area_m2": 1.20, "wall_area_m2": 13.00, "color": "#e5d5b5",
         "label_pos": [8.45, 7.50], "polygon": [[8.25, 6.08], [8.70, 6.08], [8.70, 8.90], [8.25, 8.90]]},
    ],
    "stairs": {
        "id": "stair_main",
        "type": "half_turn_winder",
        "bounds": {"x1": 2.26, "y1": 0.26, "x2": 4.50, "y2": 1.95},
        "z_bottom": 0.00,
        "z_top": 2.70,
        "num_steps": 15,
    },
    "fixtures": [
        # RDC mobilier & équipements principaux
        {"id": "fx_rdc_shower", "level": "rdc", "category": "sanitary", "label": "Douche Suite", "x": 0.28, "y": 8.05, "w": 1.40, "d": 0.82, "h": 0.12, "color": "#f4f7f9"},
        {"id": "fx_rdc_wc", "level": "rdc", "category": "sanitary", "label": "WC Optimo", "x": 0.30, "y": 6.80, "w": 0.55, "d": 0.38, "h": 0.42, "color": "#ffffff"},
        {"id": "fx_rdc_daybed", "level": "rdc", "category": "furniture", "label": "Banquette / Lit Suite", "x": 3.72, "y": 7.40, "w": 0.75, "d": 1.30, "h": 0.65, "color": "#d6e4ea"},
        {"id": "fx_rdc_desk", "level": "rdc", "category": "furniture", "label": "Bureau Studio RDC", "x": 8.00, "y": 2.65, "w": 0.68, "d": 1.50, "h": 0.75, "color": "#7b583b"},
        {"id": "fx_rdc_tv_unit", "level": "rdc", "category": "furniture", "label": "Meuble TV RDC", "x": 6.75, "y": 6.72, "w": 1.60, "d": 0.42, "h": 0.50, "color": "#d5b488"},
        {"id": "fx_rdc_kitchen_L1", "level": "rdc", "category": "kitchen", "label": "Linéaire Cuisine RDC Sud", "x": 6.50, "y": 8.28, "w": 2.18, "d": 0.60, "h": 0.90, "color": "#333333"},
        {"id": "fx_rdc_kitchen_L2", "level": "rdc", "category": "kitchen", "label": "Retour Cuisine RDC Est", "x": 8.08, "y": 7.28, "w": 0.60, "d": 1.00, "h": 0.90, "color": "#333333"},
        {"id": "fx_rdc_buanderie_bench", "level": "rdc", "category": "storage", "label": "Plan Buanderie", "x": 1.50, "y": 3.98, "w": 1.75, "d": 0.62, "h": 0.90, "color": "#454545"},

        # R+1 mobilier & équipements principaux
        {"id": "fx_r1_kitchen_north", "level": "etage", "category": "kitchen", "label": "Plan Cuisine Nord (Évier)", "x": 0.86, "y": 0.28, "w": 2.35, "d": 0.62, "h": 0.90, "color": "#2f2f2f"},
        {"id": "fx_r1_kitchen_west", "level": "etage", "category": "kitchen", "label": "Plan Cuisine Ouest (Cuisson)", "x": 0.28, "y": 0.28, "w": 0.60, "d": 2.62, "h": 0.90, "color": "#2f2f2f"},
        {"id": "fx_r1_bathtub", "level": "etage", "category": "sanitary", "label": "Baignoire", "x": 0.28, "y": 4.22, "w": 1.50, "d": 0.70, "h": 0.58, "color": "#ffffff"},
        {"id": "fx_r1_vanity", "level": "etage", "category": "sanitary", "label": "Meuble vasque", "x": 0.60, "y": 3.04, "w": 0.90, "d": 0.48, "h": 0.85, "color": "#ffffff"},
        {"id": "fx_r1_wc", "level": "etage", "category": "sanitary", "label": "WC suspendu R+1", "x": 1.92, "y": 4.36, "w": 0.54, "d": 0.38, "h": 0.42, "color": "#ffffff"},
        {"id": "fx_r1_dining_table", "level": "etage", "category": "furniture", "label": "Table Salle à manger Edie", "x": 5.65, "y": 0.95, "w": 1.80, "d": 0.92, "h": 0.75, "color": "#4a433d"},
        {"id": "fx_r1_piano", "level": "etage", "category": "furniture", "label": "Piano droit", "x": 8.20, "y": 1.85, "w": 0.48, "d": 1.45, "h": 1.18, "color": "#262626"},
        {"id": "fx_r1_sofa_main", "level": "etage", "category": "furniture", "label": "Canapé d'angle Séjour", "x": 5.35, "y": 2.95, "w": 2.55, "d": 1.05, "h": 0.82, "color": "#eae6e1"},
        {"id": "fx_r1_sofa_chaise", "level": "etage", "category": "furniture", "label": "Méridienne Canapé", "x": 6.95, "y": 4.00, "w": 0.95, "d": 1.15, "h": 0.82, "color": "#eae6e1"},
        {"id": "fx_r1_tv_unit", "level": "etage", "category": "furniture", "label": "Meuble TV Gautier Natura + Sony 55\"", "x": 5.35, "y": 5.56, "w": 2.25, "d": 0.42, "h": 0.52, "color": "#d9c29c"},
        {"id": "fx_r1_bed", "level": "etage", "category": "furniture", "label": "Lit Sunberry 160×200", "x": 5.30, "y": 6.72, "w": 2.05, "d": 1.70, "h": 0.58, "color": "#cfd3dc"},
        {"id": "fx_r1_bed_desk", "level": "etage", "category": "furniture", "label": "Coiffeuse / Bureau Chambre", "x": 3.38, "y": 6.90, "w": 0.62, "d": 1.10, "h": 0.75, "color": "#6e4e3a"},
        {"id": "fx_r1_office_sofa", "level": "etage", "category": "furniture", "label": "Canapé-lit Bureau (Ch. 2)", "x": 0.52, "y": 7.42, "w": 1.45, "d": 1.35, "h": 0.78, "color": "#9b9d9e"},
        {"id": "fx_r1_office_desk", "level": "etage", "category": "furniture", "label": "Grand Bureau double écran", "x": 2.58, "y": 6.25, "w": 0.64, "d": 2.40, "h": 0.75, "color": "#d7ad79"},
    ],
    "products_catalog": [
        {"brand": "Eclisse", "name": "Porte coulissante bois à galandage Syntesis® Line (LP 103 × HP 204 cm)", "qty": 1, "category": "Menuiserie"},
        {"brand": "Eclisse", "name": "Porte coulissante verre translucide Syntesis® Line (LP 83 × HP 204 cm)", "qty": 1, "category": "Menuiserie"},
        {"brand": "Agem", "name": "Portes de dressing coulissantes sur-mesure (modèle 1)", "qty": 1, "price_eur": 700, "category": "Menuiserie"},
        {"brand": "Agem", "name": "Portes de dressing coulissantes sur-mesure (modèle 2)", "qty": 1, "price_eur": 1030, "category": "Menuiserie"},
        {"brand": "Woodupp", "name": "Panneaux acoustiques muraux tasseaux bois (panel 01 à panel 15)", "qty": 15, "category": "Revêtement mural"},
        {"brand": "Castorama", "name": "Pack WC Optimo", "qty": 1, "price_eur": 175, "category": "Sanitaire"},
        {"brand": "Legrand", "name": "Thermostat connecté Smarther", "qty": 1, "category": "Domotique"},
        {"brand": "Maisons du Monde", "name": "Lit 160 × 200 cm Sunberry", "qty": 1, "category": "Mobilier"},
        {"brand": "Maisons du Monde", "name": "Banquette 1 place gris anthracite NIO", "qty": 1, "price_eur": 199, "category": "Mobilier"},
        {"brand": "Maisons du Monde", "name": "Portant 1 tiroir acacia massif noir et métal doré Jagger", "qty": 1, "price_eur": 350, "category": "Mobilier"},
        {"brand": "Maisons du Monde", "name": "Lampadaire 3 spots métal noir JOHNSON", "qty": 1, "price_eur": 140, "category": "Luminaire"},
        {"brand": "Maisons du Monde", "name": "Lampe de bureau hévéa DREAM", "qty": 1, "price_eur": 50, "category": "Luminaire"},
        {"brand": "Gautier", "name": "Meuble TV 2 portes 1 niche NATURA", "qty": 1, "category": "Mobilier"},
        {"brand": "Opendesk", "name": "Table de repas Edie", "qty": 1, "price_eur": 424, "category": "Mobilier"},
        {"brand": "Opendesk", "name": "Bureau Slim", "qty": 1, "price_eur": 245, "category": "Mobilier"},
        {"brand": "Duehome", "name": "Chaise de bureau Freshchair", "qty": 1, "price_eur": 114, "category": "Mobilier"},
        {"brand": "Sony", "name": "TV LED 55\" 4K UHD Bravia Google TV KD55X89J", "qty": 1, "category": "Multimédia"},
        {"brand": "Samsung", "name": "Smart TV 55\" Series 6 H6240 Full HD LED", "qty": 1, "category": "Multimédia"},
        {"brand": "Alinea", "name": "Suspension / Déco KINNA", "qty": 1, "category": "Décoration"},
        {"brand": "Sklum", "name": "Rideau en bambou Cirkel", "qty": 1, "category": "Décoration"},
        {"brand": "Crate&Barrel", "name": "Plante Oiseau de Paradis artificielle", "qty": 1, "category": "Décoration"},
        {"brand": "CB2", "name": "Plante Monstera en pot 29\"", "qty": 1, "category": "Décoration"},
        {"brand": "Neon Yard", "name": "Enseigne lumineuse Néon", "qty": 1, "category": "Luminaire"},
        {"brand": "Etsy / Urban Outfitters", "name": "Cadres & affiches murales (lot de 4 références)", "qty": 4, "category": "Décoration"},
    ],
    "roof": {
        "type": "hipped_4_slopes",
        "label": "Toiture 4 pans en pavillon (tuiles mécaniques brun-ardoise)",
        "overhang": 0.38,
        "fascia_bottom_z": 5.20,
        "eaves_z": 5.34,
        "ridge_z": 8.15,
        "pitch_deg": 30.0,
        "eaves_bounds": {"x1": -0.38, "y1": -0.38, "x2": 9.34, "y2": 9.54},
        "ridge_segment": {"x": 4.48, "y1": 4.48, "y2": 4.68},
        "chimney_west": {
            "x1": 2.35, "y1": 4.85, "x2": 2.88, "y2": 5.55,
            "z_base": 6.20, "z_top": 7.92, "pots_z_top": 8.26, "num_pots": 2,
        },
        "flue_east": {
            "x": 6.75, "y": 3.55, "half_size": 0.08, "z_base": 6.20, "z_top": 7.82,
        },
    },
    "exterior_features": {
        "porch_column": {"x": 0.20, "y": 0.20, "half_size": 0.11, "z_bottom": 0.00, "z_top": 2.50},
        "north_balcony": {"x1": 5.45, "y1": -0.78, "x2": 7.85, "y2": 0.00, "slab_z1": 2.54, "slab_z2": 2.70, "railing_z_top": 3.62},
    },
}


# ==============================================================================
# 2. MOTEUR GÉOMÉTRIQUE 3D (Maillage boîtes + découpes booléennes ouvertures)
# ==============================================================================
class MeshPart:
    def __init__(self, name: str, material: str):
        self.name = name
        self.material = material
        self.positions: list[tuple[float, float, float]] = []
        self.normals: list[tuple[float, float, float]] = []
        self.indices: list[int] = []

    def add_tri(self, p0, p1, p2, normal):
        """Ajoute un triangle orienté dans le sens anti-horaire vu de l'extérieur."""
        base = len(self.positions)
        self.positions.extend([p0, p1, p2])
        self.normals.extend([normal, normal, normal])
        self.indices.extend([base, base + 1, base + 2])

    def add_quad(self, p0, p1, p2, p3, normal):
        """Ajoute un quad orienté dans le sens anti-horaire vu de l'extérieur (normale sortante)."""
        base = len(self.positions)
        self.positions.extend([p0, p1, p2, p3])
        self.normals.extend([normal, normal, normal, normal])
        self.indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def add_box_local(self, origin, u_axis, v_axis, w_axis, u0, u1, v0, v1, w0, w1):
        def pt(u, v, w):
            return (
                round(origin[0] + u * u_axis[0] + v * v_axis[0] + w * w_axis[0], 4),
                round(origin[1] + u * u_axis[1] + v * v_axis[1] + w * w_axis[1], 4),
                round(origin[2] + u * u_axis[2] + v * v_axis[2] + w * w_axis[2], 4),
            )

        cx = u_axis[1]*v_axis[2] - u_axis[2]*v_axis[1]
        cy = u_axis[2]*v_axis[0] - u_axis[0]*v_axis[2]
        cz = u_axis[0]*v_axis[1] - u_axis[1]*v_axis[0]
        det = cx*w_axis[0] + cy*w_axis[1] + cz*w_axis[2]
        if det < 0:
            v_axis = (-v_axis[0], -v_axis[1], -v_axis[2])
            v0, v1 = -v1, -v0

        def neg(a): return (-a[0], -a[1], -a[2])

        p000 = pt(u0, v0, w0); p100 = pt(u1, v0, w0)
        p110 = pt(u1, v1, w0); p010 = pt(u0, v1, w0)
        p001 = pt(u0, v0, w1); p101 = pt(u1, v0, w1)
        p111 = pt(u1, v1, w1); p011 = pt(u0, v1, w1)

        self.add_quad(p000, p100, p101, p001, neg(v_axis))
        self.add_quad(p110, p010, p011, p111, v_axis)
        self.add_quad(p010, p000, p001, p011, neg(u_axis))
        self.add_quad(p100, p110, p111, p101, u_axis)
        self.add_quad(p001, p101, p111, p011, w_axis)
        self.add_quad(p010, p110, p100, p000, neg(w_axis))

    def add_aabb_plan(self, x1, y1, x2, y2, z1, z2):
        """Boîte alignée sur les axes du plan (x1..x2, y1..y2, élévation z1..z2)."""
        self.add_box_local(
            (0.0, 0.0, 0.0),
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
            min(x1, x2), max(x1, x2),
            min(z1, z2), max(z1, z2),
            min(y1, y2), max(y1, y2),
        )

    def add_beam_3d(self, p_start, p_end, half_w: float = 0.055, half_h: float = 0.055):
        """Poutre / arêtier 3D orienté le long du segment 3D p_start -> p_end (repère glTF X, Y_up, Z)."""
        dx = p_end[0] - p_start[0]
        dy = p_end[1] - p_start[1]
        dz = p_end[2] - p_start[2]
        L = math.sqrt(dx*dx + dy*dy + dz*dz)
        if L < 1e-4:
            return
        u = (dx / L, dy / L, dz / L)
        # v horizontal perpendiculaire à u : u × (0,1,0) = (-u_z, 0, u_x)
        vx, vz = -u[2], u[0]
        vl = math.hypot(vx, vz)
        if vl < 1e-4:
            v = (1.0, 0.0, 0.0)
        else:
            v = (vx / vl, 0.0, vz / vl)
        # w = u × v
        w = (
            u[1]*v[2] - u[2]*v[1],
            u[2]*v[0] - u[0]*v[2],
            u[0]*v[1] - u[1]*v[0],
        )
        self.add_box_local(p_start, u, v, w, 0.0, L, -half_w, half_w, -half_h, half_h)


MATERIALS = {
    "wall_ext":   {"rgba": (0.93, 0.91, 0.87, 1.0), "roughness": 0.85, "metallic": 0.0},
    "wall_int":   {"rgba": (0.97, 0.96, 0.94, 1.0), "roughness": 0.80, "metallic": 0.0},
    "slab_rdc":   {"rgba": (0.86, 0.84, 0.80, 1.0), "roughness": 0.75, "metallic": 0.0},
    "slab_etage": {"rgba": (0.83, 0.72, 0.56, 1.0), "roughness": 0.65, "metallic": 0.0},
    "driveway":   {"rgba": (0.45, 0.46, 0.47, 1.0), "roughness": 0.95, "metallic": 0.0},
    "frame_dark": {"rgba": (0.18, 0.19, 0.21, 1.0), "roughness": 0.45, "metallic": 0.2},
    "door_panel": {"rgba": (0.88, 0.86, 0.83, 1.0), "roughness": 0.55, "metallic": 0.0},
    "garage_door":{"rgba": (0.88, 0.89, 0.90, 1.0), "roughness": 0.50, "metallic": 0.15},
    "glass":      {"rgba": (0.58, 0.78, 0.92, 0.35), "roughness": 0.10, "metallic": 0.05},
    "stair_wood": {"rgba": (0.84, 0.74, 0.58, 1.0), "roughness": 0.55, "metallic": 0.0},
    "furn_wood":  {"rgba": (0.55, 0.39, 0.25, 1.0), "roughness": 0.60, "metallic": 0.0},
    "furn_dark":  {"rgba": (0.20, 0.20, 0.22, 1.0), "roughness": 0.50, "metallic": 0.05},
    "furn_soft":  {"rgba": (0.86, 0.84, 0.81, 1.0), "roughness": 0.85, "metallic": 0.0},
    "sanitary":   {"rgba": (0.97, 0.98, 0.99, 1.0), "roughness": 0.25, "metallic": 0.0},
    "roof_tile":  {"rgba": (0.33, 0.26, 0.24, 1.0), "roughness": 0.78, "metallic": 0.02},
    "roof_ridge": {"rgba": (0.42, 0.33, 0.30, 1.0), "roughness": 0.72, "metallic": 0.04},
    "zinc_metal": {"rgba": (0.62, 0.65, 0.68, 1.0), "roughness": 0.38, "metallic": 0.65},
}


def build_3d_meshes(data: dict) -> list[MeshPart]:
    levels_by_id = {lv["id"]: lv for lv in data["levels"]}
    parts: dict[str, MeshPart] = {}

    def get_part(name: str, mat: str) -> MeshPart:
        if name not in parts:
            parts[name] = MeshPart(name, mat)
        return parts[name]

    # 1. Dalles & Allée extérieure
    driveway = get_part("Ext_Allée_Parking", "driveway")
    driveway.add_aabb_plan(0.00, -3.40, 8.96, 0.00, -0.06, 0.00)

    # Dalle RDC (encoche Nord-Ouest 2.00 x 1.60 découpée en 2 rectangles propres)
    rdc_slab = get_part("RDC_Dalle", "slab_rdc")
    rdc_slab.add_aabb_plan(2.00, 0.00, 8.96, 1.60, -0.20, 0.00)
    rdc_slab.add_aabb_plan(0.00, 1.60, 8.96, 9.16, -0.20, 0.00)

    # Dalle 1er étage (avec trémie d'escalier découpée [3.34..4.50, 0.26..1.95])
    r1_slab = get_part("Etage_Dalle", "slab_etage")
    r1_slab.add_aabb_plan(0.00, 0.00, 3.34, 9.16, 2.50, 2.70)        # Bande Ouest
    r1_slab.add_aabb_plan(4.50, 0.00, 8.96, 9.16, 2.50, 2.70)        # Bande Est
    r1_slab.add_aabb_plan(3.34, 0.00, 4.50, 0.26, 2.50, 2.70)        # Linteau Nord trémie
    r1_slab.add_aabb_plan(3.34, 1.95, 4.50, 9.16, 2.50, 2.70)        # Palier & Couloir Sud trémie

    # 2. Murs avec découpes réelles des portes et fenêtres + menuiseries/vitrages
    for wall in data["walls"]:
        lv = levels_by_id[wall["level"]]
        z0 = lv["elevation_z"]
        wh = wall["height"]
        th = wall["thickness"]
        x1, y1 = wall["p1"]
        x2, y2 = wall["p2"]
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length < 1e-4:
            continue

        ux, uy = dx / length, dy / length
        # Repère 3D glTF: u = (ux, 0, uy), w = (0, 1, 0) [haut], v = w × u ? Non: u × v = w => v = (-uy, 0, ux) ?
        # Vérifions: u=(ux,0,uy), v=(uy, 0, -ux) => u × v = (0, ux*ux + uy*uy, 0) = (0, +1, 0) = w !
        u_axis = (ux, 0.0, uy)
        v_axis = (uy, 0.0, -ux)
        w_axis = (0.0, 1.0, 0.0)
        origin = (x1, z0, y1)

        prefix = "RDC" if wall["level"] == "rdc" else "Etage"
        wmat = "wall_ext" if wall["kind"] == "exterior" else "wall_int"
        wpart = get_part(f"{prefix}_{'Murs_Ext' if wall['kind']=='exterior' else 'Cloisons'}", wmat)
        fpart = get_part(f"{prefix}_Menuiseries_Cadres", "frame_dark")
        dpart = get_part(f"{prefix}_Portes", "door_panel")
        gpart = get_part(f"{prefix}_Vitrages", "glass")

        ops = sorted(wall.get("openings", []), key=lambda o: o["offset"])
        cursor = 0.0
        for op in ops:
            o_start = max(cursor, min(length, op["offset"]))
            o_end = max(o_start, min(length, op["offset"] + op["width"]))
            # Tronçon plein avant l'ouverture
            if o_start - cursor > 0.005:
                wpart.add_box_local(origin, u_axis, v_axis, w_axis, cursor, o_start, -th/2, th/2, 0.0, wh)

            sill = op.get("sill", 0.0)
            oh = op.get("height", 2.04)
            top = min(wh, sill + oh)

            # Allège sous fenêtre
            if sill > 0.01:
                wpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_end, -th/2, th/2, 0.0, sill)
            # Linteau au-dessus de l'ouverture
            if wh - top > 0.01:
                wpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_end, -th/2, th/2, top, wh)

            # Menuiserie selon le type d'ouverture
            otype = op["type"]
            ow = o_end - o_start
            if otype in ("window", "french_window", "door_glass") and ow > 0.1:
                ft = 0.045
                fd = min(0.08, th * 0.55)
                # Dormant (4 côtés)
                fpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_end, -fd/2, fd/2, sill, sill + ft)
                fpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_end, -fd/2, fd/2, top - ft, top)
                fpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_start + ft, -fd/2, fd/2, sill + ft, top - ft)
                fpart.add_box_local(origin, u_axis, v_axis, w_axis, o_end - ft, o_end, -fd/2, fd/2, sill + ft, top - ft)
                if ow >= 1.15:  # Meneau central double vantail
                    mid = (o_start + o_end) / 2
                    fpart.add_box_local(origin, u_axis, v_axis, w_axis, mid - ft/2, mid + ft/2, -fd/2, fd/2, sill + ft, top - ft)
                # Vitrage translucide
                gpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start + ft, o_end - ft, -0.01, 0.01, sill + ft, top - ft)
            elif otype == "door" and ow > 0.1:
                ft = 0.04
                fpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_start + ft, -th/2 - 0.01, th/2 + 0.01, 0.0, top)
                fpart.add_box_local(origin, u_axis, v_axis, w_axis, o_end - ft, o_end, -th/2 - 0.01, th/2 + 0.01, 0.0, top)
                fpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_end, -th/2 - 0.01, th/2 + 0.01, top - ft, top)
                # Ouvrant semi-entrouvert ou fermé fin
                dpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start + ft, o_end - ft, -0.02, 0.02, 0.01, top - ft)
            elif otype == "sliding_door" and ow > 0.1:
                dpart.add_box_local(origin, u_axis, v_axis, w_axis, o_start, o_start + ow * 0.55, -0.02, 0.02, 0.01, top)
            elif otype == "garage_door" and ow > 0.1:
                gd = get_part("RDC_Porte_Garage", "garage_door")
                # 4 panneaux sectionnels
                n_panels = 4
                ph = (top - 0.02) / n_panels
                for i in range(n_panels):
                    gd.add_box_local(origin, u_axis, v_axis, w_axis, o_start + 0.02, o_end - 0.02, -0.03, 0.03, 0.02 + i * ph, 0.02 + (i + 0.94) * ph)

            cursor = o_end

        # Tronçon plein après la dernière ouverture
        if length - cursor > 0.005:
            wpart.add_box_local(origin, u_axis, v_axis, w_axis, cursor, length, -th/2, th/2, 0.0, wh)

    # 3. Escalier tournant RDC -> 1er étage (15 marches dans [2.26..4.50, 0.26..1.95])
    spart = get_part("RDC_Escalier", "stair_wood")
    n_steps = 15
    dz = 2.70 / n_steps
    # Volée 1 (montée Nord le long du mur Ouest de la cage, 5 marches)
    for i in range(5):
        y_s = 1.85 - (i + 1) * 0.24
        spart.add_aabb_plan(2.28, y_s, 3.22, y_s + 0.26, (i + 0.2) * dz, (i + 1) * dz)
    # Quartier tournant Nord (5 marches en paliers rayonnants simplifiés propres)
    spart.add_aabb_plan(2.28, 0.28, 3.38, 0.88, 5 * dz, 7 * dz)
    spart.add_aabb_plan(3.38, 0.28, 4.48, 0.88, 7 * dz, 10 * dz)
    # Volée 2 (arrivée vers le Sud sur le palier R+1, x=3.38..4.48, y=0.88..1.95, 5 marches)
    for j in range(5):
        i = 10 + j
        y_s = 0.88 + j * 0.214
        spart.add_aabb_plan(3.38, y_s, 4.48, y_s + 0.23, i * dz, (i + 1) * dz)

    # 4. Mobilier & équipements sanitaires
    for fx in data["fixtures"]:
        lv = levels_by_id[fx["level"]]
        z0 = lv["elevation_z"]
        prefix = "RDC" if fx["level"] == "rdc" else "Etage"
        cat = fx["category"]
        mat = "sanitary" if cat == "sanitary" else ("furn_dark" if cat == "kitchen" else ("furn_soft" if "sofa" in fx["id"] or "bed" in fx["id"] else "furn_wood"))
        mp = get_part(f"{prefix}_Mobilier_{cat.capitalize()}", mat)
        mp.add_aabb_plan(fx["x"], fx["y"], fx["x"] + fx["w"], fx["y"] + fx["d"], z0, z0 + fx["h"])

    # 5. Éléments architecturaux de façade (vus sur Street View : poteau du porche NO + balcon fer forgé Nord)
    ext_f = data.get("exterior_features", {})
    if "porch_column" in ext_f:
        pc = ext_f["porch_column"]
        hs = pc["half_size"]
        col_part = get_part("RDC_Poteau_Porche", "wall_ext")
        col_part.add_aabb_plan(pc["x"] - hs, pc["y"] - hs, pc["x"] + hs, pc["y"] + hs, pc["z_bottom"], pc["z_top"])

    if "north_balcony" in ext_f:
        nb = ext_f["north_balcony"]
        bslab = get_part("Etage_Balcon_Dalle", "wall_ext")
        bslab.add_aabb_plan(nb["x1"], nb["y1"], nb["x2"], nb["y2"], nb["slab_z1"], nb["slab_z2"])
        brail = get_part("Etage_Balcon_GardeCorps", "frame_dark")
        rt = nb["railing_z_top"]
        sb = nb["slab_z2"]
        # Lisses haute et basse (façade Nord + 2 retours latéraux)
        for z_bar in (sb + 0.08, rt - 0.04):
            brail.add_aabb_plan(nb["x1"], nb["y1"], nb["x2"], nb["y1"] + 0.04, z_bar, z_bar + 0.04)
            brail.add_aabb_plan(nb["x1"], nb["y1"], nb["x1"] + 0.04, nb["y2"], z_bar, z_bar + 0.04)
            brail.add_aabb_plan(nb["x2"] - 0.04, nb["y1"], nb["x2"], nb["y2"], z_bar, z_bar + 0.04)
        # Barreaux verticaux en fer forgé
        n_bars = 15
        for i in range(n_bars + 1):
            bx = nb["x1"] + i * (nb["x2"] - nb["x1"] - 0.03) / n_bars
            brail.add_aabb_plan(bx, nb["y1"], bx + 0.03, nb["y1"] + 0.03, sb, rt)
        for i in range(1, 4):
            by = nb["y1"] + i * (nb["y2"] - nb["y1"]) / 4.0
            brail.add_aabb_plan(nb["x1"], by, nb["x1"] + 0.03, by + 0.03, sb, rt)
            brail.add_aabb_plan(nb["x2"] - 0.03, by, nb["x2"], by + 0.03, sb, rt)

    # 6. Toiture 4 pans en pavillon (débords, bandeaux, gouttières zinc, 4 versants tuiles, arêtiers, cheminée double & conduit)
    if "roof" in data:
        rf = data["roof"]
        eb = rf["eaves_bounds"]
        rs = rf["ridge_segment"]
        zf = rf["fascia_bottom_z"]
        ye = rf["eaves_z"]
        yr = rf["ridge_z"]

        # Sous-face & bandeau périphérique blanc cassé
        soffit = get_part("Toiture_SousFace_Bandeau", "wall_ext")
        soffit.add_aabb_plan(eb["x1"], eb["y1"], eb["x2"], eb["y2"], zf, ye)

        # Gouttières périphériques en zinc
        gut = get_part("Toiture_Gouttieres", "zinc_metal")
        g_out = 0.045
        gut.add_aabb_plan(eb["x1"] - g_out, eb["y1"] - g_out, eb["x2"] + g_out, eb["y1"], ye - 0.06, ye + 0.02)
        gut.add_aabb_plan(eb["x1"] - g_out, eb["y2"], eb["x2"] + g_out, eb["y2"] + g_out, ye - 0.06, ye + 0.02)
        gut.add_aabb_plan(eb["x1"] - g_out, eb["y1"], eb["x1"], eb["y2"], ye - 0.06, ye + 0.02)
        gut.add_aabb_plan(eb["x2"], eb["y1"], eb["x2"] + g_out, eb["y2"], ye - 0.06, ye + 0.02)

        # 4 versants inclinés en tuiles brun-ardoise (repère glTF : X, Y_up=z_elev, Z=y_plan)
        slopes = get_part("Toiture_Versants_Tuiles", "roof_tile")
        c_nw = (eb["x1"], ye, eb["y1"])
        c_ne = (eb["x2"], ye, eb["y1"])
        c_se = (eb["x2"], ye, eb["y2"])
        c_sw = (eb["x1"], ye, eb["y2"])
        c_mn = ((eb["x1"] + eb["x2"]) / 2.0, ye, eb["y1"])
        c_ms = ((eb["x1"] + eb["x2"]) / 2.0, ye, eb["y2"])
        r_n = (rs["x"], yr, rs["y1"])
        r_s = (rs["x"], yr, rs["y2"])

        run = rs["x"] - eb["x1"]
        rise = yr - ye
        hyp = math.hypot(run, rise)
        ny_up = round(run / hyp, 4)
        nh_out = round(rise / hyp, 4)

        # Versant Nord (2 triangles symétriques)
        n_north = (0.0, ny_up, -nh_out)
        slopes.add_tri(c_ne, c_mn, r_n, n_north)
        slopes.add_tri(c_mn, c_nw, r_n, n_north)
        # Versant Sud (2 triangles symétriques)
        n_south = (0.0, ny_up, nh_out)
        slopes.add_tri(c_sw, c_ms, r_s, n_south)
        slopes.add_tri(c_ms, c_se, r_s, n_south)
        # Versant Ouest (trapèze)
        slopes.add_quad(c_nw, c_sw, r_s, r_n, (-nh_out, ny_up, 0.0))
        # Versant Est (trapèze)
        slopes.add_quad(c_se, c_ne, r_n, r_s, (nh_out, ny_up, 0.0))

        # 4 arêtiers + faîtage central en tuiles faîtières
        ridges = get_part("Toiture_Aretiers_Faitage", "roof_ridge")
        ridges.add_beam_3d(c_nw, r_n, 0.055, 0.055)
        ridges.add_beam_3d(c_ne, r_n, 0.055, 0.055)
        ridges.add_beam_3d(c_se, r_s, 0.055, 0.055)
        ridges.add_beam_3d(c_sw, r_s, 0.055, 0.055)
        ridges.add_beam_3d(r_n, r_s, 0.06, 0.06)

        # Souche de cheminée maçonnée Ouest + couronnement + 2 mitrons
        if "chimney_west" in rf:
            ch = rf["chimney_west"]
            ch_body = get_part("Toiture_Cheminee_Souche", "wall_ext")
            ch_body.add_aabb_plan(ch["x1"], ch["y1"], ch["x2"], ch["y2"], ch["z_base"], ch["z_top"])
            ch_cap = get_part("Toiture_Cheminee_Mitrons", "roof_ridge")
            ch_cap.add_aabb_plan(ch["x1"] - 0.04, ch["y1"] - 0.04, ch["x2"] + 0.04, ch["y2"] + 0.04, ch["z_top"], ch["z_top"] + 0.06)
            cx_m = (ch["x1"] + ch["x2"]) / 2.0
            for py_off in (-0.16, 0.16):
                cy_m = (ch["y1"] + ch["y2"]) / 2.0 + py_off
                ch_cap.add_aabb_plan(cx_m - 0.08, cy_m - 0.08, cx_m + 0.08, cy_m + 0.08, ch["z_top"] + 0.06, ch["pots_z_top"])

        # Sortie de toit métallique Est (conduit de fumée + chapeau)
        if "flue_east" in rf:
            fl = rf["flue_east"]
            hs = fl["half_size"]
            fl_part = get_part("Toiture_Conduit_Est", "zinc_metal")
            fl_part.add_aabb_plan(fl["x"] - hs, fl["y"] - hs, fl["x"] + hs, fl["y"] + hs, fl["z_base"], fl["z_top"])
            fl_part.add_aabb_plan(fl["x"] - hs * 1.45, fl["y"] - hs * 1.45, fl["x"] + hs * 1.45, fl["y"] + hs * 1.45, fl["z_top"], fl["z_top"] + 0.05)

    return [p for p in parts.values() if p.indices]


# ==============================================================================
# 3. EXPORT WAVEFRONT OBJ + MTL
# ==============================================================================
def write_obj_mtl(meshes: list[MeshPart], obj_path: Path, mtl_path: Path):
    with open(mtl_path, "w", encoding="utf-8") as mf:
        mf.write("# Matériaux Villa Elise — généré automatiquement\n\n")
        for mname, props in MATERIALS.items():
            r, g, b, a = props["rgba"]
            mf.write(f"newmtl {mname}\n")
            mf.write(f"Kd {r:.3f} {g:.3f} {b:.3f}\n")
            mf.write(f"Ka {r*0.2:.3f} {g*0.2:.3f} {b*0.2:.3f}\n")
            mf.write("Ks 0.150 0.150 0.150\n")
            mf.write(f"Ns {(1.0 - props['roughness']) * 200.0:.1f}\n")
            mf.write(f"d {a:.3f}\n")
            mf.write("illum 2\n\n")

    with open(obj_path, "w", encoding="utf-8") as of:
        of.write("# Modèle 3D Villa Elise (1 unité = 1 mètre, +Y = Haut)\n")
        of.write(f"mtllib {mtl_path.name}\n\n")
        v_offset = 1
        for part in meshes:
            of.write(f"o {part.name}\n")
            of.write(f"g {part.name}\n")
            of.write(f"usemtl {part.material}\n")
            for vx, vy, vz in part.positions:
                of.write(f"v {vx:.4f} {vy:.4f} {vz:.4f}\n")
            for nx, ny, nz in part.normals:
                of.write(f"vn {nx:.4f} {ny:.4f} {nz:.4f}\n")
            for i in range(0, len(part.indices), 3):
                i0 = v_offset + part.indices[i]
                i1 = v_offset + part.indices[i + 1]
                i2 = v_offset + part.indices[i + 2]
                of.write(f"f {i0}//{i0} {i1}//{i1} {i2}//{i2}\n")
            of.write("\n")
            v_offset += len(part.positions)


# ==============================================================================
# 4. EXPORT GLTF 2.0 BINAIRE (.GLB) AUTONOME
# ==============================================================================
def write_glb(meshes: list[MeshPart], glb_path: Path):
    mat_names = list(MATERIALS.keys())
    mat_index = {k: i for i, k in enumerate(mat_names)}
    gltf_materials = []
    for k in mat_names:
        p = MATERIALS[k]
        r, g, b, a = p["rgba"]
        m = {
            "name": k,
            "pbrMetallicRoughness": {
                "baseColorFactor": [r, g, b, a],
                "metallicFactor": p["metallic"],
                "roughnessFactor": p["roughness"],
            },
            "doubleSided": True,
        }
        if a < 0.99:
            m["alphaMode"] = "BLEND"
        gltf_materials.append(m)

    bin_blob = bytearray()
    buffer_views = []
    accessors = []
    gltf_meshes = []
    nodes = []

    def pad4(buf: bytearray):
        while len(buf) % 4 != 0:
            buf.append(0)

    for part in meshes:
        # Positions (VEC3 FLOAT)
        pad4(bin_blob)
        pos_offset = len(bin_blob)
        xs = [p[0] for p in part.positions]
        ys = [p[1] for p in part.positions]
        zs = [p[2] for p in part.positions]
        for vx, vy, vz in part.positions:
            bin_blob.extend(struct.pack("<3f", vx, vy, vz))
        pos_len = len(bin_blob) - pos_offset
        bv_pos = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": pos_offset, "byteLength": pos_len, "target": 34962})
        acc_pos = len(accessors)
        accessors.append({
            "bufferView": bv_pos, "componentType": 5126, "count": len(part.positions), "type": "VEC3",
            "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)],
        })

        # Normals (VEC3 FLOAT)
        pad4(bin_blob)
        nrm_offset = len(bin_blob)
        for nx, ny, nz in part.normals:
            bin_blob.extend(struct.pack("<3f", nx, ny, nz))
        nrm_len = len(bin_blob) - nrm_offset
        bv_nrm = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": nrm_offset, "byteLength": nrm_len, "target": 34962})
        acc_nrm = len(accessors)
        accessors.append({
            "bufferView": bv_nrm, "componentType": 5126, "count": len(part.normals), "type": "VEC3",
        })

        # Indices (SCALAR UNSIGNED_INT)
        pad4(bin_blob)
        idx_offset = len(bin_blob)
        for idx in part.indices:
            bin_blob.extend(struct.pack("<I", idx))
        idx_len = len(bin_blob) - idx_offset
        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": idx_offset, "byteLength": idx_len, "target": 34963})
        acc_idx = len(accessors)
        accessors.append({
            "bufferView": bv_idx, "componentType": 5125, "count": len(part.indices), "type": "SCALAR",
        })

        mesh_idx = len(gltf_meshes)
        gltf_meshes.append({
            "name": part.name,
            "primitives": [{
                "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm},
                "indices": acc_idx,
                "material": mat_index[part.material],
            }]
        })
        nodes.append({"name": part.name, "mesh": mesh_idx})

    pad4(bin_blob)
    child_indices = list(range(len(nodes)))
    root_idx = len(nodes)
    # Centrer la maison autour de (0, 0, 0) via le noeud racine pour un pivot agréable dans tous les viewers
    nodes.append({
        "name": "Villa_Elise",
        "children": child_indices,
        "translation": [-4.48, 0.0, -4.58],
    })

    gltf_dict = {
        "asset": {"version": "2.0", "generator": "Villa Elise Architectural Exporter"},
        "scene": 0,
        "scenes": [{"name": "Villa Elise", "nodes": [root_idx]}],
        "nodes": nodes,
        "meshes": gltf_meshes,
        "materials": gltf_materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_blob)}],
    }

    json_bytes = json.dumps(gltf_dict, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    with open(glb_path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total_len))      # 'glTF', v2, length
        f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))    # JSON chunk
        f.write(json_bytes)
        f.write(struct.pack("<II", len(bin_blob), 0x004E4942))      # BIN chunk
        f.write(bin_blob)


# ==============================================================================
# 5. EXPORT CAO 2D DXF (AutoCAD / DraftSight / FreeCAD / LibreCAD — R12 universel)
# ==============================================================================
def write_dxf(data: dict, dxf_path: Path):
    # En CAO 2D, +X = Est, +Y_cad = Nord (= 9.16 - y_plan) !
    # On place le RDC à X_offset = 0.0 m et le 1er Étage à X_offset = 12.50 m.
    H = data["project"]["envelope"]["depth_y"]
    lines: list[str] = []

    def add(code: int, val):
        lines.append(str(code))
        lines.append(str(val))

    layers = [
        ("RDC_MURS_EXT", 7), ("RDC_CLOISONS", 8), ("RDC_MENUISERIES", 4),
        ("RDC_PIECES", 3), ("RDC_MOBILIER", 30), ("RDC_TEXTES", 2), ("RDC_COTES", 1),
        ("ETAGE_MURS_EXT", 7), ("ETAGE_CLOISONS", 8), ("ETAGE_MENUISERIES", 4),
        ("ETAGE_PIECES", 3), ("ETAGE_MOBILIER", 30), ("ETAGE_TEXTES", 2), ("ETAGE_COTES", 1),
        ("ESCALIER", 6), ("TOITURE", 32),
    ]

    # HEADER + TABLES (AC1009 / DXF R12 — compatibilité 100% tous logiciels CAO)
    add(0, "SECTION"); add(2, "HEADER")
    add(9, "$ACADVER"); add(1, "AC1009")
    add(9, "$INSUNITS"); add(70, 6)  # 6 = Meters
    add(0, "ENDSEC")

    add(0, "SECTION"); add(2, "TABLES")
    add(0, "TABLE"); add(2, "LAYER"); add(70, len(layers))
    for lname, col in layers:
        add(0, "LAYER"); add(2, lname); add(70, 0); add(62, col); add(6, "CONTINUOUS")
    add(0, "ENDTAB")
    add(0, "ENDSEC")

    add(0, "SECTION"); add(2, "ENTITIES")

    def dxf_line(layer, x1, y1, x2, y2):
        add(0, "LINE"); add(8, layer)
        add(10, f"{x1:.4f}"); add(20, f"{y1:.4f}"); add(30, "0.0")
        add(11, f"{x2:.4f}"); add(21, f"{y2:.4f}"); add(31, "0.0")

    def dxf_rect_poly(layer, pts_xy, closed=True):
        n = len(pts_xy)
        for i in range(n if closed else n - 1):
            p1 = pts_xy[i]
            p2 = pts_xy[(i + 1) % n]
            dxf_line(layer, p1[0], p1[1], p2[0], p2[1])

    def dxf_text(layer, x, y, height, text):
        # ASCII-safe fallback for R12 if needed, or UTF-8 clean
        clean = (text.replace("²", "2").replace("é", "e").replace("è", "e")
                 .replace("ê", "e").replace("à", "a").replace("×", "x"))
        add(0, "TEXT"); add(8, layer)
        add(10, f"{x:.4f}"); add(20, f"{y:.4f}"); add(30, "0.0")
        add(40, f"{height:.3f}")
        add(1, clean)

    floor_offsets = {"rdc": 0.0, "etage": 12.50}

    # Titres des plans
    dxf_text("RDC_TEXTES", 0.0, H + 0.90, 0.30, "VILLA ELISE - REZ-DE-CHAUSSEE (0)")
    dxf_text("ETAGE_TEXTES", 12.50, H + 0.90, 0.30, "VILLA ELISE - 1ER ETAGE (1)")

    # Murs + ouvertures
    for wall in data["walls"]:
        ox = floor_offsets[wall["level"]]
        pref = "RDC" if wall["level"] == "rdc" else "ETAGE"
        wlayer = f"{pref}_{'MURS_EXT' if wall['kind']=='exterior' else 'CLOISONS'}"
        mlayer = f"{pref}_MENUISERIES"

        x1, y1 = wall["p1"]; x2, y2 = wall["p2"]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-4:
            continue
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        th2 = wall["thickness"] / 2.0

        def to_cad(u, v):
            px = x1 + u * ux + v * nx
            py = y1 + u * uy + v * ny
            return (ox + px, H - py)

        ops = sorted(wall.get("openings", []), key=lambda o: o["offset"])
        cur = 0.0
        for op in ops:
            s = max(cur, min(L, op["offset"]))
            e = max(s, min(L, op["offset"] + op["width"]))
            if s - cur > 0.005:
                dxf_rect_poly(wlayer, [to_cad(cur, -th2), to_cad(s, -th2), to_cad(s, th2), to_cad(cur, th2)])
            # Dessin menuiserie en 2D
            if op["type"] in ("window", "french_window", "door_glass"):
                dxf_rect_poly(mlayer, [to_cad(s, -th2), to_cad(e, -th2), to_cad(e, th2), to_cad(s, th2)])
                dxf_line(mlayer, *to_cad(s, 0.0), *to_cad(e, 0.0))
            elif op["type"] in ("door", "sliding_door", "garage_door"):
                dxf_line(mlayer, *to_cad(s, -th2), *to_cad(s, th2))
                dxf_line(mlayer, *to_cad(e, -th2), *to_cad(e, th2))
                dxf_line(mlayer, *to_cad(s, 0.0), *to_cad(e, 0.0))
            cur = e
        if L - cur > 0.005:
            dxf_rect_poly(wlayer, [to_cad(cur, -th2), to_cad(L, -th2), to_cad(L, th2), to_cad(cur, th2)])

    # Pièces & étiquettes surfaces
    for rm in data["rooms"]:
        ox = floor_offsets[rm["level"]]
        pref = "RDC" if rm["level"] == "rdc" else "ETAGE"
        pts = [(ox + p[0], H - p[1]) for p in rm["polygon"]]
        dxf_rect_poly(f"{pref}_PIECES", pts, closed=True)
        lx, ly = rm["label_pos"]
        dxf_text(f"{pref}_TEXTES", ox + lx - 0.45, H - ly + 0.08, 0.16, rm["name"])
        dxf_text(f"{pref}_TEXTES", ox + lx - 0.35, H - ly - 0.16, 0.14, f"{rm['area_m2']:.2f} m2")

    # Escalier sur les deux niveaux
    st = data["stairs"]["bounds"]
    for lv_id, ox in floor_offsets.items():
        dxf_rect_poly("ESCALIER", [
            (ox + st["x1"], H - st["y1"]), (ox + st["x2"], H - st["y1"]),
            (ox + st["x2"], H - st["y2"]), (ox + st["x1"], H - st["y2"]),
        ])
        for k in range(1, 7):
            yk = st["y1"] + k * (st["y2"] - st["y1"]) / 7.0
            dxf_line("ESCALIER", ox + st["x1"], H - yk, ox + st["x2"], H - yk)

    # Mobilier
    for fx in data["fixtures"]:
        ox = floor_offsets[fx["level"]]
        pref = "RDC" if fx["level"] == "rdc" else "ETAGE"
        x1, y1, w, d = fx["x"], fx["y"], fx["w"], fx["d"]
        dxf_rect_poly(f"{pref}_MOBILIER", [
            (ox + x1, H - y1), (ox + x1 + w, H - y1),
            (ox + x1 + w, H - (y1 + d)), (ox + x1, H - (y1 + d)),
        ])

    # Cotes extérieures principales
    for lv_id, ox in floor_offsets.items():
        pref = "RDC" if lv_id == "rdc" else "ETAGE"
        cl = f"{pref}_COTES"
        # Cote largeur Sud (8.96 m)
        dxf_line(cl, ox + 0.0, -0.45, ox + 8.96, -0.45)
        dxf_line(cl, ox + 0.0, -0.30, ox + 0.0, -0.60)
        dxf_line(cl, ox + 8.96, -0.30, ox + 8.96, -0.60)
        dxf_text(cl, ox + 4.10, -0.72, 0.18, "8.96 m")
        # Cote profondeur Est (9.16 m)
        dxf_line(cl, ox + 9.40, 0.0, ox + 9.40, H)
        dxf_line(cl, ox + 9.25, 0.0, ox + 9.55, 0.0)
        dxf_line(cl, ox + 9.25, H, ox + 9.55, H)
        dxf_text(cl, ox + 9.58, H / 2.0, 0.18, "9.16 m")

    # Plan de toiture 4 pans à ox = 25.00 m
    if "roof" in data:
        rox = 25.00
        rf = data["roof"]
        eb = rf["eaves_bounds"]
        rs = rf["ridge_segment"]
        dxf_text("TOITURE", rox, H + 0.90, 0.30, "VILLA ELISE - PLAN DE TOITURE 4 PANS")
        # Emprise façades R+1 sous toiture
        dxf_rect_poly("ETAGE_MURS_EXT", [(rox, 0.0), (rox + 8.96, 0.0), (rox + 8.96, H), (rox, H)])
        # Contour égout de toiture (débord 38 cm)
        c_nw = (rox + eb["x1"], H - eb["y1"])
        c_ne = (rox + eb["x2"], H - eb["y1"])
        c_se = (rox + eb["x2"], H - eb["y2"])
        c_sw = (rox + eb["x1"], H - eb["y2"])
        r_n = (rox + rs["x"], H - rs["y1"])
        r_s = (rox + rs["x"], H - rs["y2"])
        dxf_rect_poly("TOITURE", [c_nw, c_ne, c_se, c_sw])
        # 4 arêtiers + faîtage
        dxf_line("TOITURE", *c_nw, *r_n)
        dxf_line("TOITURE", *c_ne, *r_n)
        dxf_line("TOITURE", *c_se, *r_s)
        dxf_line("TOITURE", *c_sw, *r_s)
        dxf_line("TOITURE", *r_n, *r_s)
        if "chimney_west" in rf:
            ch = rf["chimney_west"]
            dxf_rect_poly("TOITURE", [
                (rox + ch["x1"], H - ch["y1"]), (rox + ch["x2"], H - ch["y1"]),
                (rox + ch["x2"], H - ch["y2"]), (rox + ch["x1"], H - ch["y2"]),
            ])

    add(0, "ENDSEC")
    add(0, "EOF")
    dxf_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ==============================================================================
# 6. EXPORT PLANS D'ARCHITECTE 2D VECTORIELS COTÉS (.SVG, compatibles Home Assistant)
# ==============================================================================
def build_svg_for_level(data: dict, level_id: str) -> str:
    lv = next(l for l in data["levels"] if l["id"] == level_id)
    S = 80.0  # 80 px = 1.00 m
    pad_l, pad_t, pad_r, pad_b = 90.0, 95.0, 110.0, 95.0
    W_m, H_m = data["project"]["envelope"]["width_x"], data["project"]["envelope"]["depth_y"]
    vw = int(pad_l + W_m * S + pad_r)
    vh = int(pad_t + H_m * S + pad_b)

    def sx(xm: float) -> float: return pad_l + xm * S
    def sy(ym: float) -> float: return pad_t + ym * S

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif">',
        '  <defs>',
        '    <pattern id="grid1m" width="80" height="80" patternUnits="userSpaceOnUse">',
        '      <path d="M 16 0 L 16 80 M 32 0 L 32 80 M 48 0 L 48 80 M 64 0 L 64 80 M 0 16 L 80 16 M 0 32 L 80 32 M 0 48 L 80 48 M 0 64 L 80 64" stroke="#eceff3" stroke-width="0.7"/>',
        '      <path d="M 80 0 L 0 0 0 80" fill="none" stroke="#dce2ea" stroke-width="1.2"/>',
        '    </pattern>',
        '  </defs>',
        f'  <rect width="{vw}" height="{vh}" fill="#fafbfc"/>',
        f'  <rect x="{pad_l - 24}" y="{pad_t - 24}" width="{W_m*S + 48}" height="{H_m*S + 48}" fill="url(#grid1m)" rx="6"/>',
        f'  <text x="{pad_l}" y="40" font-size="20" font-weight="700" fill="#1e293b">Villa Elise — {lv["name"]}</text>',
        f'  <text x="{pad_l}" y="62" font-size="13" fill="#64748b">Échelle métrique exacte · Emprise {W_m:.2f} m × {H_m:.2f} m · Hauteur sous plafond {lv["wall_height"]:.2f} m</text>',
    ]

    # Pièces (avec IDs sémantiques prêts pour Home Assistant ha-floorplan !)
    out.append('  <g id="rooms">')
    for rm in data["rooms"]:
        if rm["level"] != level_id:
            continue
        pts = " ".join(f"{sx(p[0]):.1f},{sy(p[1]):.1f}" for p in rm["polygon"])
        out.append(f'    <polygon id="{rm["id"]}" points="{pts}" fill="{rm["color"]}" stroke="#cbd5e1" stroke-width="1"/>')
    out.append('  </g>')

    # Escalier
    st = data["stairs"]["bounds"]
    stx, sty = sx(st["x1"]), sy(st["y1"])
    stw, sth = (st["x2"] - st["x1"]) * S, (st["y2"] - st["y1"]) * S
    out.append('  <g id="stairs">')
    out.append(f'    <rect x="{stx:.1f}" y="{sty:.1f}" width="{stw:.1f}" height="{sth:.1f}" fill="#eadBC4" stroke="#94a3b8" stroke-width="1.2"/>')
    for i in range(1, 8):
        yy = sty + i * sth / 8.0
        out.append(f'    <line x1="{stx:.1f}" y1="{yy:.1f}" x2="{stx + stw:.1f}" y2="{yy:.1f}" stroke="#8b7355" stroke-width="1"/>')
    out.append(f'    <text x="{stx + stw/2:.1f}" y="{sty + sth/2:.1f}" text-anchor="middle" font-size="11" fill="#5c4b37" font-weight="600">Escalier</text>')
    out.append('  </g>')

    # Mobilier
    out.append('  <g id="fixtures" opacity="0.82">')
    for fx in data["fixtures"]:
        if fx["level"] != level_id:
            continue
        out.append(
            f'    <rect id="{fx["id"]}" x="{sx(fx["x"]):.1f}" y="{sy(fx["y"]):.1f}" '
            f'width="{fx["w"]*S:.1f}" height="{fx["d"]*S:.1f}" rx="2" '
            f'fill="{fx["color"]}" stroke="#64748b" stroke-width="1"/>'
        )
    out.append('  </g>')

    # Murs et ouvertures
    out.append('  <g id="walls">')
    for wall in data["walls"]:
        if wall["level"] != level_id:
            continue
        x1, y1 = wall["p1"]; x2, y2 = wall["p2"]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-4:
            continue
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        th2 = wall["thickness"] / 2.0

        def pt_s(u, v):
            return (sx(x1 + u * ux + v * nx), sy(y1 + u * uy + v * ny))

        def poly_str(pts_uv):
            return " ".join(f"{pt_s(u, v)[0]:.1f},{pt_s(u, v)[1]:.1f}" for u, v in pts_uv)

        wfill = "#1e293b" if wall["kind"] == "exterior" else "#334155"
        ops = sorted(wall.get("openings", []), key=lambda o: o["offset"])
        cur = 0.0
        for op in ops:
            s = max(cur, min(L, op["offset"]))
            e = max(s, min(L, op["offset"] + op["width"]))
            if s - cur > 0.005:
                out.append(f'    <polygon points="{poly_str([(cur,-th2),(s,-th2),(s,th2),(cur,th2)])}" fill="{wfill}"/>')
            otype = op["type"]
            if otype in ("window", "french_window", "door_glass"):
                out.append(f'    <polygon points="{poly_str([(s,-th2),(e,-th2),(e,th2),(s,th2)])}" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.3"/>')
                p_a, p_b = pt_s(s, 0.0), pt_s(e, 0.0)
                out.append(f'    <line x1="{p_a[0]:.1f}" y1="{p_a[1]:.1f}" x2="{p_b[0]:.1f}" y2="{p_b[1]:.1f}" stroke="#0284c7" stroke-width="1.6"/>')
            elif otype == "door":
                # Arc d'ouverture de porte
                p_hinge = pt_s(s, 0.0)
                p_latch = pt_s(e, 0.0)
                w_px = (e - s) * S
                p_open = pt_s(s, (e - s))
                out.append(f'    <line x1="{p_hinge[0]:.1f}" y1="{p_hinge[1]:.1f}" x2="{p_open[0]:.1f}" y2="{p_open[1]:.1f}" stroke="#475569" stroke-width="2.2"/>')
                out.append(f'    <path d="M {p_latch[0]:.1f} {p_latch[1]:.1f} A {w_px:.1f} {w_px:.1f} 0 0 1 {p_open[0]:.1f} {p_open[1]:.1f}" fill="none" stroke="#94a3b8" stroke-width="1.1" stroke-dasharray="3,3"/>')
            elif otype in ("sliding_door", "garage_door"):
                p_a, p_b = pt_s(s, 0.0), pt_s(e, 0.0)
                col = "#0f766e" if otype == "sliding_door" else "#475569"
                out.append(f'    <line x1="{p_a[0]:.1f}" y1="{p_a[1]:.1f}" x2="{p_b[0]:.1f}" y2="{p_b[1]:.1f}" stroke="{col}" stroke-width="3.2" stroke-dasharray="7,3"/>')
            cur = e
        if L - cur > 0.005:
            out.append(f'    <polygon points="{poly_str([(cur,-th2),(L,-th2),(L,th2),(cur,th2)])}" fill="{wfill}"/>')
    out.append('  </g>')

    # Étiquettes des pièces
    out.append('  <g id="labels">')
    for rm in data["rooms"]:
        if rm["level"] != level_id:
            continue
        lx, ly = sx(rm["label_pos"][0]), sy(rm["label_pos"][1])
        out.append(f'    <rect x="{lx - 46:.1f}" y="{ly - 17:.1f}" width="92" height="32" rx="4" fill="#ffffff" fill-opacity="0.82"/>')
        out.append(f'    <text x="{lx:.1f}" y="{ly - 2:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">{rm["name"]}</text>')
        out.append(f'    <text x="{lx:.1f}" y="{ly + 11:.1f}" text-anchor="middle" font-size="11" font-weight="600" fill="#334155">{rm["area_m2"]:.2f} m²</text>')
    out.append('  </g>')

    # Lignes de cotes extérieures
    out.append('  <g id="dimensions" stroke="#dc2626" fill="#dc2626" font-size="12" font-weight="600">')
    y_dim = sy(H_m) + 34
    out.append(f'    <line x1="{sx(0):.1f}" y1="{y_dim:.1f}" x2="{sx(W_m):.1f}" y2="{y_dim:.1f}" stroke-width="1.3"/>')
    out.append(f'    <line x1="{sx(0):.1f}" y1="{y_dim - 7:.1f}" x2="{sx(0):.1f}" y2="{y_dim + 7:.1f}" stroke-width="1.3"/>')
    out.append(f'    <line x1="{sx(W_m):.1f}" y1="{y_dim - 7:.1f}" x2="{sx(W_m):.1f}" y2="{y_dim + 7:.1f}" stroke-width="1.3"/>')
    out.append(f'    <text x="{sx(W_m/2):.1f}" y="{y_dim + 18:.1f}" text-anchor="middle" stroke="none">{W_m:.2f} m (896 cm)</text>')

    x_dim = sx(W_m) + 36
    out.append(f'    <line x1="{x_dim:.1f}" y1="{sy(0):.1f}" x2="{x_dim:.1f}" y2="{sy(H_m):.1f}" stroke-width="1.3"/>')
    out.append(f'    <line x1="{x_dim - 7:.1f}" y1="{sy(0):.1f}" x2="{x_dim + 7:.1f}" y2="{sy(0):.1f}" stroke-width="1.3"/>')
    out.append(f'    <line x1="{x_dim - 7:.1f}" y1="{sy(H_m):.1f}" x2="{x_dim + 7:.1f}" y2="{sy(H_m):.1f}" stroke-width="1.3"/>')
    out.append(f'    <text x="{x_dim + 14:.1f}" y="{sy(H_m/2):.1f}" transform="rotate(90 {x_dim + 14:.1f} {sy(H_m/2):.1f})" text-anchor="middle" stroke="none">{H_m:.2f} m (916 cm)</text>')

    if level_id == "rdc":
        # Cote encoche porche Nord-Ouest (2.00 m × 1.60 m)
        yp = sy(0) - 14
        out.append(f'    <line x1="{sx(0):.1f}" y1="{yp:.1f}" x2="{sx(2.0):.1f}" y2="{yp:.1f}" stroke-width="1.1"/>')
        out.append(f'    <text x="{sx(1.0):.1f}" y="{yp - 5:.1f}" text-anchor="middle" font-size="11" stroke="none">Porche 2.00 × 1.60 m</text>')
    out.append('  </g>')

    out.append('</svg>')
    return "\n".join(out)


# ==============================================================================
# 7. SCRIPT D'IMPORT BLENDER AUTOMATIQUE
# ==============================================================================
BLENDER_SCRIPT = '''"""
Script Blender — Import et organisation automatique de Villa Elise.
Utilisation dans Blender (3.x / 4.x) :
  Onglet Scripting -> Open -> import_blender.py -> Run Script
  (Placez villa-elise.glb dans le même dossier que ce script).
"""
import os
import bpy

here = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.dirname(os.path.abspath(__file__))
glb_path = os.path.join(here, "villa-elise.glb")

if not os.path.exists(glb_path):
    raise FileNotFoundError(f"Fichier introuvable : {glb_path}")

bpy.ops.import_scene.gltf(filepath=glb_path)

# Organisation en collections Blender propres (RDC / 1er Étage / Toiture / Extérieur)
cols = {}
for cname in ("0_Rez_de_chaussee", "1_Premier_etage", "2_Toiture", "3_Exterieur"):
    col = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    cols[cname] = col

for obj in list(bpy.context.scene.objects):
    target = None
    if obj.name.startswith("RDC_"):
        target = cols["0_Rez_de_chaussee"]
    elif obj.name.startswith("Etage_"):
        target = cols["1_Premier_etage"]
    elif obj.name.startswith("Toiture_"):
        target = cols["2_Toiture"]
    elif obj.name.startswith("Ext_"):
        target = cols["3_Exterieur"]
    if target:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        target.objects.link(obj)

print("Villa Elise importée et classée en collections RDC / 1er Étage / Toiture / Extérieur !")
'''

README_MD = """# Villa Elise — Modèle Architectural 3D (avec Toiture 4 pans), CAO 2D & BIM-lite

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
"""


def main():
    # 1. JSON structuré
    json_path = OUT_DIR / "villa-elise.json"
    json_path.write_text(json.dumps(VILLA_DATA, indent=2, ensure_ascii=False), encoding="utf-8")

    # 2. Maillage 3D -> GLB + OBJ/MTL
    meshes = build_3d_meshes(VILLA_DATA)
    glb_path = OUT_DIR / "villa-elise.glb"
    obj_path = OUT_DIR / "villa-elise.obj"
    mtl_path = OUT_DIR / "villa-elise.mtl"
    write_glb(meshes, glb_path)
    write_obj_mtl(meshes, obj_path, mtl_path)

    # 3. CAO 2D DXF
    dxf_path = OUT_DIR / "villa-elise-plans.dxf"
    write_dxf(VILLA_DATA, dxf_path)

    # 4. Plans 2D vectoriels SVG
    svg_rdc_path = OUT_DIR / "villa-elise-rdc.svg"
    svg_r1_path = OUT_DIR / "villa-elise-etage.svg"
    svg_rdc_path.write_text(build_svg_for_level(VILLA_DATA, "rdc"), encoding="utf-8")
    svg_r1_path.write_text(build_svg_for_level(VILLA_DATA, "etage"), encoding="utf-8")

    # 5. Script Blender + README
    blender_path = OUT_DIR / "import_blender.py"
    readme_path = OUT_DIR / "README.md"
    blender_path.write_text(BLENDER_SCRIPT, encoding="utf-8")
    readme_path.write_text(README_MD, encoding="utf-8")

    # 6. Archive ZIP complète
    zip_path = OUT_DIR / "villa-elise-pack.zip"
    bundled = [json_path, glb_path, obj_path, mtl_path, dxf_path, svg_rdc_path, svg_r1_path, blender_path, readme_path]
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in bundled:
            zf.write(p, arcname=p.name)

    tot_verts = sum(len(m.positions) for m in meshes)
    tot_tris = sum(len(m.indices) // 3 for m in meshes)
    print(f"Generated {len(meshes)} 3D mesh groups ({tot_verts} vertices, {tot_tris} triangles):")
    for p in bundled + [zip_path]:
        print(f"  - {p.name:26s} {p.stat().st_size:8,d} bytes")


if __name__ == "__main__":
    main()
