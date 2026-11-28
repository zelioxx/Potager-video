"""Miniatures « tulipes : c'est maintenant qu'il faut planter » : python3 outils/miniature_tulipes.py
→ output/miniatures/miniature_tulipes{,_b}_{3x4,9x16,16x9}.jpg
A : le parterre de tulipes rêvé, un bulbe : « TU VEUX LES MÊMES ? PLANTE-LES MAINTENANT ! ».
B : avant / après : sol nu + bulbe « EN AUTOMNE » → parterre fleuri « AU PRINTEMPS »."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from gfx import YEL, RED, WHITE, GREEN, CREAM, title_img, icon, put, tag_img, W, H, IMG  # noqa: E402

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "images", "source_utilisateur")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "miniatures")
FORMATS = {"3x4": (1080, 1440), "9x16": (1080, 1920), "16x9": (1280, 720)}


def titles(c, lines, cx, y0, maxw, gap=0.9):
    y = y0
    for txt, col, size, rot in lines:
        im = title_img(txt, col, size, maxw)
        put(c, im, cx, y + im.height / 2, 1.0, rot)
        y += im.height * gap
    return y


def cover(name, cw, ch, fy=0.5, top_dark=0.45):
    im = Image.open(os.path.join(SRC, name)).convert("RGB")
    k = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    y0 = int((im.height - ch) * fy)
    x0 = (im.width - cw) // 2
    im = im.crop((x0, y0, x0 + cw, y0 + ch))
    a = np.asarray(im).astype(np.float32)
    yy = np.arange(ch)[:, None]
    a *= (1 - np.clip((ch * 0.42 - yy) / (ch * 0.42), 0, 1) ** 1.4 * top_dark)[..., None]
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def bulb(h):
    im = Image.open(os.path.join(IMG, "tulipes", "bulbe.png")).convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def drop_shadow(c, im, x, y):
    sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: int(v * 0.5))
    blk = Image.new("RGBA", im.size, (20, 12, 6, 255))
    blk.putalpha(a)
    sh.alpha_composite(blk, (40, 52))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    put(c, sh, x, y + 12)
    put(c, im, x, y)


def scene_a(cw, ch):
    land = cw > ch
    tall = ch / cw > 1.5
    c = cover("tulipes_fond_reve.png", cw, ch, 0.55 if not land else 0.6)
    if land:
        drop_shadow(c, bulb(int(ch * 0.42)), cw * 0.84, ch * 0.68)
        titles(c, [("TU VEUX", WHITE, 120, -3), ("LES MÊMES ?", YEL, 130, -3), ("PLANTE-LES", RED, 120, -4),
                   ("MAINTENANT !", RED, 120, -4)], cw * 0.26, ch * 0.07, cw * 0.48, 0.86)
    else:
        yb = titles(c, [("TU VEUX LES MÊMES ?", WHITE, 150, -3), ("PLANTE-LES", YEL, 160, -3),
                        ("MAINTENANT !", RED, 170, -4)], cw / 2, 290 if tall else ch * 0.035, cw * 0.94, 0.88)
        drop_shadow(c, bulb(330 if tall else 300), cw * 0.8, (1450 if tall else ch * 0.78))
    return c


def scene_b(cw, ch):
    land = cw > ch
    tall = ch / cw > 1.5
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 255))
    if land:
        half = cw // 2
        L = cover("tulipes_fond_sol_nu.png", half, ch, 0.7, 0.25)
        R = cover("tulipes_fond_voisin.png", cw - half, ch, 0.6, 0.25)
        c.alpha_composite(L, (0, 0))
        c.alpha_composite(R, (half, 0))
        ImageDraw.Draw(c).rectangle([half - 4, 0, half + 4, ch], fill=CREAM)
        drop_shadow(c, bulb(int(ch * 0.36)), half * 0.5, ch * 0.62)
        put(c, tag_img("EN AUTOMNE", 46), half * 0.5, ch * 0.88, 1.0, -4)
        put(c, tag_img("AU PRINTEMPS", 46), half * 1.5, ch * 0.88, 1.0, 4)
        put(c, icon("arrow_down", 120), half, ch * 0.6, 1.0, rot=90)
        titles(c, [("PLANTE MAINTENANT…", WHITE, 100, -3)], cw / 2, ch * 0.05, cw * 0.9)
        titles(c, [("FLEURS AU PRINTEMPS !", YEL, 90, -3)], cw / 2, ch * 0.22, cw * 0.9)
    else:
        top_h = int(ch * 0.5)
        T = cover("tulipes_fond_sol_nu.png", cw, top_h, 0.7, 0.55)
        Bt = cover("tulipes_fond_voisin.png", cw, ch - top_h, 0.55, 0.0)
        c.alpha_composite(T, (0, 0))
        c.alpha_composite(Bt, (0, top_h))
        ImageDraw.Draw(c).rectangle([0, top_h - 5, cw, top_h + 5], fill=CREAM)
        yb = titles(c, [("PLANTE MAINTENANT…", WHITE, 140, -3)], cw / 2, 290 if tall else ch * 0.035, cw * 0.94)
        drop_shadow(c, bulb(260 if tall else 220), cw * 0.5, (yb + top_h) / 2 + 30)
        put(c, tag_img("EN AUTOMNE", 52), cw * 0.24, top_h - 70, 1.0, -4)
        put(c, icon("arrow_down", 130), cw * 0.5, top_h, 1.0)
        put(c, tag_img("AU PRINTEMPS", 52), cw * 0.76, top_h + 80, 1.0, 4)
        titles(c, [("DES TULIPES PARTOUT !", YEL, 120, -3)], cw / 2, ch - (520 if tall else 230), cw * 0.94)
    return c


def main():
    os.makedirs(OUT, exist_ok=True)
    for tg, fn in (("", scene_a), ("_b", scene_b)):
        for f, (cw, ch) in FORMATS.items():
            path = os.path.join(OUT, f"miniature_tulipes{tg}_{f}.jpg")
            fn(cw, ch).convert("RGB").save(path, quality=93)
            print(path)


if __name__ == "__main__":
    main()
