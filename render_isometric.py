#!/usr/bin/env python3
"""
Rendu 3D isométrique de « Villa Elise » (projection orthographique isométrique vraie :
azimut 45°, élévation 35,264°), à partir du même modèle que generate_villa_elise.py.

Produit dans le dossier iso/ :
  - iso-maison-nord-ouest.png  maison complète vue du Nord-Ouest (façade garage + porche d'entrée)
  - iso-maison-sud-est.png     maison complète vue du Sud-Est (façade jardin)
  - iso-rdc.png                rez-de-chaussée seul, murs coupés à 1,50 m, pièces nommées
  - iso-etage.png              1er étage seul, murs coupés à 1,50 m, pièces nommées
  - iso-planche.png            planche RDC + étage côte à côte

Usage : python3 render_isometric.py   (dépendances : numpy, Pillow)
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import generate_villa_elise as gen

HERE = Path(__file__).resolve().parent
OUT = HERE / "iso"
OUT.mkdir(exist_ok=True)

SS = 2                      # suréchantillonnage (anti-crénelage)
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG_TOP = np.array([0.965, 0.972, 0.982])
BG_BOTTOM = np.array([0.905, 0.918, 0.935])
TERRAIN_RGBA = (0.80, 0.85, 0.76, 1.0)


def font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_PATH, size)
    except OSError:
        return ImageFont.load_default(size=size)


# ------------------------------------------------------------------------------
# Préparation des triangles
# ------------------------------------------------------------------------------
def level_of(part_name: str) -> str:
    if part_name.startswith("RDC_"):
        return "rdc"
    if part_name.startswith("Etage_"):
        return "etage"
    if part_name.startswith("Toiture_"):
        return "toiture"
    return "ext"


def collect_triangles(levels: set[str], cut_height: float | None, lift_etage: float = 0.0,
                      lift_roof: float = 0.0, terrain: bool = True):
    """Retourne (V[N,3,3], N[N,3], base_rgb[N,3], quad_id[N])."""
    meshes = gen.build_3d_meshes(gen.VILLA_DATA)
    elev = {lv["id"]: lv["elevation_z"] for lv in gen.VILLA_DATA["levels"]}

    tris, norms, cols, qids = [], [], [], []
    quad_counter = 0

    def push_part(pos: np.ndarray, nrm: np.ndarray, idx: np.ndarray, rgba):
        nonlocal quad_counter
        t = pos[idx.reshape(-1, 3)]
        n = nrm[idx.reshape(-1, 3)[:, 0]]
        tris.append(t)
        norms.append(n)
        cols.append(np.tile(np.array(rgba[:3]), (len(t), 1)))
        qids.append(quad_counter + np.arange(len(t)) // 2)
        quad_counter += (len(t) + 1) // 2

    for part in meshes:
        lv = level_of(part.name)
        if lv == "ext":
            if not terrain:
                continue
        elif lv not in levels:
            continue
        pos = np.array(part.positions, dtype=np.float64)
        nrm = np.array(part.normals, dtype=np.float64)
        idx = np.array(part.indices, dtype=np.int64)
        if lv == "etage" and lift_etage:
            pos[:, 1] += lift_etage
        elif lv == "toiture" and lift_roof:
            pos[:, 1] += lift_roof
        if cut_height is not None and lv in ("rdc", "etage") and "Dalle" not in part.name and "Balcon_Dalle" not in part.name:
            top = elev[lv] + cut_height + (lift_etage if lv == "etage" else 0.0)
            pos[:, 1] = np.minimum(pos[:, 1], top)
        push_part(pos, nrm, idx, gen.MATERIALS[part.material]["rgba"])

    if terrain:
        # Terrain (plateau) sous la maison et l'allée
        tp = gen.MeshPart("Terrain", "slab_rdc")
        tp.add_aabb_plan(-2.2, -4.4, 11.2, 11.6, -0.34, -0.07)
        push_part(np.array(tp.positions), np.array(tp.normals), np.array(tp.indices), TERRAIN_RGBA)

    V = np.concatenate(tris)
    N = np.concatenate(norms)
    C = np.concatenate(cols)
    Q = np.concatenate(qids)
    # Supprimer les triangles dégénérés (boîtes écrasées par la coupe)
    area = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1)
    keep = area > 1e-7
    return V[keep], N[keep], C[keep], Q[keep]


# ------------------------------------------------------------------------------
# Caméra isométrique
# ------------------------------------------------------------------------------
def iso_basis(view: str):
    """view = 'NO' (caméra au Nord-Ouest) ou 'SE' (caméra au Sud-Est). Repère : +X Est, +Y haut, +Z Sud."""
    sx, sz = (-1.0, -1.0) if view == "NO" else (1.0, 1.0)
    cam = np.array([sx, 1.0, sz]) / math.sqrt(3.0)          # direction vers la caméra
    fwd = -cam
    up = np.array([0.0, 1.0, 0.0])
    right = np.cross(fwd, up); right /= np.linalg.norm(right)
    sup = np.cross(right, fwd); sup /= np.linalg.norm(sup)
    cam_h = np.array([sx, 0.0, sz]) / math.sqrt(2.0)
    light = 0.80 * up - 0.50 * right + 0.30 * cam_h
    light /= np.linalg.norm(light)
    return fwd, right, sup, light


# ------------------------------------------------------------------------------
# Rastériseur Z-buffer
# ------------------------------------------------------------------------------
def render(V, N, C, Q, view: str, width: int, margin: float = 0.06,
           labels: list[tuple[str, str, np.ndarray]] | None = None, title: str = "",
           subtitle: str = "") -> Image.Image:
    fwd, right, sup, light = iso_basis(view)

    # Culling des faces arrière
    front = (N @ fwd) < 0
    V, N, C, Q = V[front], N[front], C[front], Q[front]

    # Ombrage plat (ambiance + diffus)
    lam = np.clip(N @ light, 0.0, 1.0)
    shade = 0.50 + 0.52 * lam
    cols = np.clip(C * shade[:, None], 0, 1)

    # Projection
    px = V @ right
    py = V @ sup
    pz = V @ fwd                      # profondeur (plus grand = plus loin)

    x0, x1 = px.min(), px.max()
    y0, y1 = py.min(), py.max()
    W = width * SS
    head = 92 * SS if title else 0
    scale = (W * (1 - 2 * margin)) / (x1 - x0)
    H = int((y1 - y0) * scale + 2 * margin * W) + head
    ox = margin * W - x0 * scale
    oy = margin * W + head + y1 * scale     # l'axe écran y descend

    sxv = px * scale + ox
    syv = oy - py * scale

    zbuf = np.full((H, W), np.inf, dtype=np.float32)
    cbuf = np.zeros((H, W, 3), dtype=np.float32)
    qbuf = np.full((H, W), -1, dtype=np.int32)
    nbuf = np.zeros((H, W), dtype=np.int16)

    # identifiant d'orientation (pour la détection d'arêtes)
    nkey = np.round(N * 4).astype(np.int16)
    nid = (nkey[:, 0] + 5) * 100 + (nkey[:, 1] + 5) * 10 + (nkey[:, 2] + 5)

    for i in range(len(V)):
        xa, xb, xc = sxv[i]
        ya, yb, yc = syv[i]
        minx = max(int(math.floor(min(xa, xb, xc))), 0)
        maxx = min(int(math.ceil(max(xa, xb, xc))), W - 1)
        miny = max(int(math.floor(min(ya, yb, yc))), 0)
        maxy = min(int(math.ceil(max(ya, yb, yc))), H - 1)
        if minx > maxx or miny > maxy:
            continue
        den = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
        w0 = ((yb - yc) * (gx - xc) + (xc - xb) * (gy - yc)) / den
        w1 = ((yc - ya) * (gx - xc) + (xa - xc) * (gy - yc)) / den
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        za, zb, zc = pz[i]
        z = (w0 * za + w1 * zb + w2 * zc).astype(np.float32)
        sub = zbuf[miny:maxy + 1, minx:maxx + 1]
        upd = inside & (z < sub - 1e-5)
        if not upd.any():
            continue
        sub[upd] = z[upd]
        cbuf[miny:maxy + 1, minx:maxx + 1][upd] = cols[i]
        qbuf[miny:maxy + 1, minx:maxx + 1][upd] = Q[i]
        nbuf[miny:maxy + 1, minx:maxx + 1][upd] = nid[i]

    # Fond dégradé
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    bg = (BG_TOP * (1 - t) + BG_BOTTOM * t).astype(np.float32)
    empty = np.isinf(zbuf)
    img = np.where(empty[:, :, None], np.broadcast_to(bg, (H, W, 3)), cbuf)

    # Arêtes : changement de face ET (orientation différente OU saut de profondeur)
    zf = np.where(empty, 1e4, zbuf)
    edge = np.zeros((H, W), dtype=bool)
    for dy, dx in ((0, 1), (1, 0)):
        qa = qbuf[: H - dy, : W - dx]; qb = qbuf[dy:, dx:]
        na = nbuf[: H - dy, : W - dx]; nb = nbuf[dy:, dx:]
        za = zf[: H - dy, : W - dx]; zb2 = zf[dy:, dx:]
        e = (qa != qb) & ((na != nb) | (np.abs(za - zb2) > 0.06))
        edge[: H - dy, : W - dx] |= e
        edge[dy:, dx:] |= e
    edge_rgb = np.array([0.22, 0.24, 0.28], dtype=np.float32)
    img = np.where(edge[:, :, None], img * 0.35 + edge_rgb * 0.65, img)

    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")
    out = out.resize((W // SS, H // SS), Image.LANCZOS)

    # Étiquettes et titre (après réduction)
    d = ImageDraw.Draw(out)
    if labels:
        f1, f2 = font(15, True), font(13)
        for name, area, p in labels:
            lx = (p @ right * scale + ox) / SS
            ly = (oy - p @ sup * scale) / SS
            w1 = d.textlength(name, font=f1); w2 = d.textlength(area, font=f2)
            bw = max(w1, w2) + 14
            d.rounded_rectangle([lx - bw / 2, ly - 20, lx + bw / 2, ly + 19], radius=6,
                                fill=(255, 255, 255, 235), outline=(148, 163, 184), width=1)
            d.text((lx - w1 / 2, ly - 18), name, font=f1, fill=(15, 23, 42))
            d.text((lx - w2 / 2, ly + 1), area, font=f2, fill=(71, 85, 105))
    if title:
        d.text((28, 22), title, font=font(26, True), fill=(15, 23, 42))
        if subtitle:
            d.text((28, 58), subtitle, font=font(15), fill=(100, 116, 139))
    draw_compass(d, out.size, view)
    return out


def draw_compass(d: ImageDraw.ImageDraw, size, view: str):
    """Petite rose indiquant le Nord sur l'image (projection isométrique de l'axe -Z)."""
    _, right, sup, _ = iso_basis(view)
    north = np.array([0.0, 0.0, -1.0])
    vx, vy = north @ right, -(north @ sup)
    n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
    cx, cy, r = size[0] - 60, 62, 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(148, 163, 184), width=2)
    tip = (cx + vx * (r - 6), cy + vy * (r - 6))
    perp = (-vy, vx)
    base1 = (cx + perp[0] * 7 - vx * 4, cy + perp[1] * 7 - vy * 4)
    base2 = (cx - perp[0] * 7 - vx * 4, cy - perp[1] * 7 - vy * 4)
    d.polygon([tip, base1, base2], fill=(220, 38, 38))
    f = font(14, True)
    lx, ly = cx + vx * (r + 13), cy + vy * (r + 13)
    d.text((lx - 5, ly - 9), "N", font=f, fill=(220, 38, 38))


def room_labels(level: str, min_area: float = 2.0):
    lv = next(l for l in gen.VILLA_DATA["levels"] if l["id"] == level)
    out = []
    for rm in gen.VILLA_DATA["rooms"]:
        if rm["level"] != level or rm["area_m2"] < min_area:
            continue
        x, y = rm["label_pos"]
        name = rm["name"].split(" (")[0]
        area = f"{rm['area_m2']:.2f} m²".replace(".", ",")
        out.append((name, area, np.array([x, lv["elevation_z"] + 0.05, y])))
    return out


def main():
    print("Rendu iso-maison-nord-ouest.png (avec toiture 4 pans) ...")
    V, N, C, Q = collect_triangles({"rdc", "etage", "toiture"}, cut_height=None)
    render(V, N, C, Q, "NO", 1800,
           title="Villa Elise — vue isométrique Nord-Ouest",
           subtitle="Toiture 4 pans en pavillon (30°) · balcon, garage & porche d'entrée · 8,96 × 9,16 m").save(OUT / "iso-maison-nord-ouest.png", optimize=True)

    print("Rendu iso-maison-sud-est.png (avec toiture 4 pans) ...")
    render(V, N, C, Q, "SE", 1800,
           title="Villa Elise — vue isométrique Sud-Est",
           subtitle="Toiture 4 pans, souche de cheminée double & façade jardin").save(OUT / "iso-maison-sud-est.png", optimize=True)

    print("Rendu iso-eclate.png (RDC + 1er étage + Toiture) ...")
    Ve, Ne, Ce, Qe = collect_triangles({"rdc", "etage", "toiture"}, cut_height=1.60, lift_etage=3.20, lift_roof=6.40)
    render(Ve, Ne, Ce, Qe, "NO", 1700,
           title="Villa Elise — axonométrie éclatée (RDC · 1er étage · Toiture 4 pans)",
           subtitle="Niveaux séparés verticalement et murs coupés à 1,60 m pour lire la distribution sous toiture").save(OUT / "iso-eclate.png", optimize=True)

    print("Rendu iso-rdc.png ...")
    V, N, C, Q = collect_triangles({"rdc"}, cut_height=1.50)
    rdc = render(V, N, C, Q, "NO", 1500, labels=room_labels("rdc"),
                 title="Rez-de-chaussée — coupe isométrique",
                 subtitle="Murs coupés à 1,50 m · hauteur sous plafond 2,50 m")
    rdc.save(OUT / "iso-rdc.png", optimize=True)

    print("Rendu iso-etage.png ...")
    V, N, C, Q = collect_triangles({"etage"}, cut_height=1.50, terrain=False)
    V[:, :, 1] -= 2.70  # ramener le plancher de l'étage au même niveau visuel que le RDC
    lab = [(n, a, p - np.array([0, 2.70, 0])) for n, a, p in room_labels("etage")]
    eta = render(V, N, C, Q, "NO", 1500, labels=lab,
                 title="1er étage — coupe isométrique",
                 subtitle="Murs coupés à 1,50 m · trémie d'escalier & balcon visibles")
    eta.save(OUT / "iso-etage.png", optimize=True)

    print("Rendu iso-planche.png ...")
    h = max(rdc.height, eta.height)
    sheet = Image.new("RGB", (rdc.width + eta.width, h), (240, 243, 247))
    sheet.paste(rdc, (0, 0)); sheet.paste(eta, (rdc.width, 0))
    sheet.save(OUT / "iso-planche.png", optimize=True)

    for p in sorted(OUT.glob("*.png")):
        im = Image.open(p)
        print(f"  {p.name:28s} {im.size[0]}x{im.size[1]}  {p.stat().st_size // 1024} Ko")


if __name__ == "__main__":
    main()
