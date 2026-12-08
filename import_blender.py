"""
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
