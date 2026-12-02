"""Miniatures « le cactus mou en hiver » : python3 outils/miniature_cactus.py
→ output/miniatures/miniature_cactus{,_b}_{3x4,9x16,16x9}.jpg
A : le rebord de fenêtre au-dessus du radiateur, le cactus mou : « TON CACTUS DEVIENT MOU ? ARRÊTE D'ARROSER ! ».
B : fond beige, pots en coupe : racines saines ✓ / base pourrie dans l'eau ✗ : « TROP D'EAU EN HIVER ? »."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from gfx import YEL, RED, WHITE, GREEN, title_img, icon, put, tag_img, W, H  # noqa: E402
from scenes_citron import photo_hd  # noqa: E402
import scenes_cactus as C  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "miniatures")
FORMATS = {"3x4": (1080, 1440), "9x16": (1080, 1920), "16x9": (1280, 720)}


def titles(c, lines, cx, y0, maxw, gap=0.9):
    y = y0
    for txt, col, size, rot in lines:
        im = title_img(txt, col, size, maxw)
        put(c, im, cx, y + im.height / 2, 1.0, rot)
        y += im.height * gap
    return y


def sill(cw, ch, ww, cx, cy):
    hd = photo_hd(C.SILL).convert("RGB")
    k = hd.width / 1080
    hh = ww * ch / cw
    x0 = min(max(cx - ww / 2, 0), 1080 - ww)
    y0 = min(max(cy - hh / 2, 0), 1920 - hh)
    im = hd.crop((int(x0 * k), int(y0 * k), int((x0 + ww) * k), int((y0 + hh) * k))).resize((cw, ch), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    yy = np.arange(ch)[:, None]
    a *= (1 - np.clip((ch * 0.42 - yy) / (ch * 0.42), 0, 1) ** 1.4 * 0.5)[..., None]
    s = cw / ww
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA"), (lambda x, y: ((x - x0) * s, (y - y0) * s)), s


def drop_can(c, x, y, s):
    """Le petit arrosoir barré, à côté du cactus."""
    C.sp(c, C.CAN, x, y, 170 * s, 0.0, 0.016, rot=-20)
    put(c, icon("nosign", int(240 * s)), x + 120 * s, y + 60 * s, 1.0)


def scene_a(cw, ch):
    land = cw > ch
    tall = ch / cw > 1.5
    if land:
        c, P, s = sill(cw, ch, 1080, 540, 1300)
        x, y = cw * 0.66, ch * 0.95
        C.soft_shadow(c, x, y, 200, 90)
        C.cactus(c, C.POURRI, x, y, ch * 0.95)
        drop_can(c, x + 140, ch * 0.42, ch / 900)
        titles(c, [("TON CACTUS", WHITE, 120, -3), ("DEVIENT MOU ?", YEL, 115, -3), ("ARRÊTE", RED, 130, -4),
                   ("D'ARROSER !", RED, 120, -4)], cw * 0.24, ch * 0.07, cw * 0.44, 0.86)
    else:
        c, P, s = sill(cw, ch, 700, C.POT[0] + 40, C.POT[1] - (390 if tall else 300))
        x, y = P(*C.POT)
        C.soft_shadow(c, x, y, 230 * s, 90)
        C.cactus(c, C.POURRI, x, y, C.CAC_H * s)
        titles(c, [("TON CACTUS", WHITE, 160, -3), ("DEVIENT MOU ?", YEL, 150, -3),
                   ("ARRÊTE D'ARROSER !", RED, 120, -4)], cw / 2, 290 if tall else ch * 0.035, cw * 0.94, 0.88)
    return c


def pair_img():
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    base = 1500
    for x, nm, lbl, good in ((260, C.COUPE, "PEU D'EAU", True), (820, C.COUPE_P, "TROP D'EAU", False)):
        im = C._sec(nm)
        w = 500
        C.soft_shadow(c, x, base, w * 0.8, 70)
        C.sp(c, nm, x, base, w * im.height / im.width, 0.5, 1.0)
        put(c, tag_img(lbl, 52), x, base + 90, 1.0, -4 if good else 4)
        put(c, icon("check" if good else "cross", 130), x + 190, base - 700, 1.0)
    return c.crop(c.getbbox())


def scene_b(cw, ch):
    land = cw > ch
    tall = ch / cw > 1.5
    c = C.beige().resize((cw, ch), Image.LANCZOS)
    p = pair_img()
    if land:
        k = min(ch * 0.86 / p.height, cw * 0.56 / p.width)
        put(c, p, cw * 0.7, ch / 2 + 10, k)
        titles(c, [("TROP D'EAU", WHITE, 120, -3), ("EN HIVER ?", WHITE, 120, -3), ("IL POURRIT", RED, 130, -4),
                   ("PAR LA BASE !", RED, 110, -4)], cw * 0.21, ch * 0.08, cw * 0.4, 0.86)
    else:
        yb = titles(c, [("TROP D'EAU EN HIVER ?", WHITE, 140, -3), ("IL POURRIT !", RED, 170, -4)],
                    cw / 2, 290 if tall else ch * 0.035, cw * 0.94, 0.9)
        bottom = 1640 if tall else ch - 30
        k = min((bottom - yb - 30) / p.height, cw * 0.96 / p.width)
        put(c, p, cw / 2, (yb + 15 + bottom) / 2, k)
    return c


def main():
    os.makedirs(OUT, exist_ok=True)
    for tg, fn in (("", scene_a), ("_b", scene_b)):
        for f, (cw, ch) in FORMATS.items():
            path = os.path.join(OUT, f"miniature_cactus{tg}_{f}.jpg")
            fn(cw, ch).convert("RGB").save(path, quality=93)
            print(path)


if __name__ == "__main__":
    main()
