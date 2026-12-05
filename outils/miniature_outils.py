"""Miniatures « les outils qui rouillent l'hiver » : python3 outils/miniature_outils.py
→ output/miniatures/miniature_outils{,_b}_{3x4,9x16,16x9}.jpg
A : le vieux mur, une bêche rouillée au premier plan : « TES OUTILS ROUILLENT ? TU LES RANGES MAL ! ».
B : fond beige, l'astuce des anciens : bêche rouillée ✗ → seau de sable avec outils ✓."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from gfx import YEL, RED, WHITE, GREEN, title_img, icon, put, tag_img, W, H  # noqa: E402
from scenes_citron import photo_hd  # noqa: E402
import scenes_outils as O  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "miniatures")
FORMATS = {"3x4": (1080, 1440), "9x16": (1080, 1920), "16x9": (1280, 720)}


def titles(c, lines, cx, y0, maxw, gap=0.9):
    y = y0
    for txt, col, size, rot in lines:
        im = title_img(txt, col, size, maxw)
        put(c, im, cx, y + im.height / 2, 1.0, rot)
        y += im.height * gap
    return y


def wall(cw, ch, ww, cx, cy):
    hd = photo_hd(O.MUR).convert("RGB")
    k = hd.width / 1080
    hh = ww * ch / cw
    x0 = min(max(cx - ww / 2, 0), 1080 - ww)
    y0 = min(max(cy - hh / 2, 0), 1920 - hh)
    im = hd.crop((int(x0 * k), int(y0 * k), int((x0 + ww) * k), int((y0 + hh) * k))).resize((cw, ch), Image.LANCZOS)
    im = O.cold(im.convert("RGBA"), 0.35)
    a = np.asarray(im).astype(np.float32)
    yy = np.arange(ch)[:, None]
    a[..., :3] *= (1 - np.clip((ch * 0.42 - yy) / (ch * 0.42), 0, 1) ** 1.4 * 0.5)[..., None]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def rusty(c, x, y, h):
    O.soft_shadow(c, x, y, h * 0.18, 100)
    O.obj(c, O.P_ROUILLE, x, y, h, rot=-6)
    O.obj(c, O.S_ROUILLE, x + h * 0.32, y, h * 0.5, rot=8)


def scene_a(cw, ch):
    land = cw > ch
    tall = ch / cw > 1.5
    if land:
        c = wall(cw, ch, 1080, 540, 1350)
        rusty(c, cw * 0.66, ch * 0.98, ch * 0.95)
        titles(c, [("TES OUTILS", WHITE, 120, -3), ("ROUILLENT ?", RED, 130, -4), ("TU LES", YEL, 110, -3),
                   ("RANGES MAL !", YEL, 110, -3)], cw * 0.24, ch * 0.07, cw * 0.44, 0.86)
    else:
        c = wall(cw, ch, 1080, 540, 1150 if tall else 1250)
        rusty(c, cw * 0.42, ch * (0.9 if tall else 0.97), 1000 if tall else 860)
        titles(c, [("TES OUTILS", WHITE, 160, -3), ("ROUILLENT ?", RED, 170, -4), ("TU LES RANGES MAL !", YEL, 120, -3)],
               cw / 2, 290 if tall else ch * 0.035, cw * 0.94, 0.88)
    return c


def pair_img():
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    base = 1500
    O.soft_shadow(c, 250, base, 180, 80)
    O.obj(c, O.P_ROUILLE, 250, base, 900)
    put(c, tag_img("PAR TERRE", 50), 250, base + 90, 1.0, -4)
    put(c, icon("cross", 130), 400, base - 820, 1.0)
    O.soft_shadow(c, 790, base, 420, 80)
    O.obj(c, O.SEAU_OUTILS, 790, base, 560)
    put(c, tag_img("SEAU DE SABLE", 50), 790, base + 90, 1.0, 4)
    put(c, icon("check", 130), 980, base - 600, 1.0)
    put(c, icon("arrow_down", 130), 520, base - 330, 1.0, rot=90)
    return c.crop(c.getbbox())


def scene_b(cw, ch):
    land = cw > ch
    tall = ch / cw > 1.5
    c = O.beige().resize((cw, ch), Image.LANCZOS)
    p = pair_img()
    if land:
        k = min(ch * 0.86 / p.height, cw * 0.56 / p.width)
        put(c, p, cw * 0.69, ch / 2 + 10, k)
        titles(c, [("L'ASTUCE", WHITE, 120, -3), ("DES ANCIENS", YEL, 120, -3), ("ZÉRO", RED, 130, -4),
                   ("ROUILLE !", RED, 130, -4)], cw * 0.21, ch * 0.08, cw * 0.4, 0.86)
    else:
        yb = titles(c, [("L'ASTUCE DES ANCIENS", WHITE, 140, -3), ("ZÉRO ROUILLE !", RED, 160, -4)],
                    cw / 2, 290 if tall else ch * 0.035, cw * 0.94, 0.9)
        bottom = 1640 if tall else ch - 30
        k = min((bottom - yb - 30) / p.height, cw * 0.96 / p.width)
        put(c, p, cw / 2, (yb + 15 + bottom) / 2, k)
    return c


def main():
    os.makedirs(OUT, exist_ok=True)
    for tg, fn in (("", scene_a), ("_b", scene_b)):
        for f, (cw, ch) in FORMATS.items():
            path = os.path.join(OUT, f"miniature_outils{tg}_{f}.jpg")
            fn(cw, ch).convert("RGB").save(path, quality=93)
            print(path)


if __name__ == "__main__":
    main()
