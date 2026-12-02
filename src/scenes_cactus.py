"""Storyboard « Le cactus qui devient mou en hiver » (voix : assets/audio/cactus/voix.wav, volume d'origine).

Style « références » : plans larges presque fixes, coups de zoom floutés, gros plans sur fond beige, un mot-clé
fort à la fois, frise des mois en haut, repère ① ② ③ pour les gestes, ambiance de pièce continue.
Décor : le rebord de fenêtre au-dessus du radiateur (jamais utilisé). Images fournies (agrandies ×2, détourées) :
cactus sain / pourri à la base / bouture coupée / replanté ; pots en coupe (sain, pourri dans l'eau qui stagne) ;
terreau spécial cactus ; couteau. Petit arrosoir inox (planche précédente).
0–3.95    sur le rebord : le cactus devient mou… parce que tu l'arroses comme en été (l'arrosoir verse).
3.95–9.9  en hiver il se met en pause (frise : décembre) : il ne pousse plus, il ne boit plus.
9.9–14.95 (beige) en coupe : l'eau reste dans la terre… il pourrit par la base (loupe).
14.95–20.3 de novembre à mars (frise) : arrosoir barré ; une petite gorgée par mois.
20.3–27.1 ① coupe la partie saine ② laisse-la sécher ③ replante dans un terreau spécial cactus.
27.1–fin  il repart, sur le rebord ; bouton S'abonner et logo.
"""
import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from gfx import (W, H, YEL, RED, GREEN, CREAM, DARK, WHITE, BLUE, IMG, put, paste, title, life, fade, ease_out,
                 ease_io, ease_in, ease_out_back, clamp, lerp, icon, tag, button_img, text_img, aa, F_TITLE,
                 F_BLACK, light_rays)
from scenes import sparkles
from scenes_ananas import logo_img
from scenes_citron import shade, swap
from scenes_fumier import Cam, decor
from scenes_rotation import beige
from scenes_pothos_lumiere import soft_shadow, sp, _src
from scenes_pigeons_choux import day_card
from scenes_sapin import whip, step_chip

CUES = []
NO_CAPTION_UNTIL = 0.0
CAP_STYLE = dict(max_words=4, max_chars=24, size=80)
SFX_GAIN = 0.27
DUCK = 0.45
TRANS_GAIN = 0.16
SHIFT = 0.25


def cue(t, name, gain=0.5):
    CUES.append((t - SHIFT, name, gain))


B = "banque/"
SILL = "decor_fenetre_double_radiateur.jpg"
SAIN, POURRI, BOUTURE, REPLANTE = (B + "cactus_sain", B + "cactus_pourri", B + "cactus_bouture",
                                   B + "cactus_replante")
COUPE, COUPE_P, TERREAU, COUTEAU, CAN = (B + "cactus_coupe_sain", B + "cactus_coupe_pourri", B + "terreau_cactus",
                                         B + "couteau_office", B + "arrosoir_inox")
POT = (560, 1520)               # bas du pot sur le rebord (décor plein écran)
CAC_H = 600                     # hauteur du cactus en pot (zoom 1)
MONTHS = ["SEPT", "OCT", "NOV", "DÉC", "JANV", "FÉV", "MARS", "AVR", "MAI"]


# ------------------------------------------------------------ le cactus (même échelle pour les 4 images)
@lru_cache(None)
def _img(name):
    return Image.open(os.path.join(IMG, name + ".png")).convert("RGBA")


@lru_cache(None)
def _ref_h():
    bb = _img(SAIN).getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox()
    return bb[3] - bb[1]


@lru_cache(None)
def _foot(name):
    a = np.asarray(_img(name))[..., 3] > 100
    ys, xs = np.nonzero(a)
    yb = ys.max()
    rows = xs[ys > yb - 0.03 * a.shape[0]]
    return float((rows.min() + rows.max()) / 2), float(yb)


@lru_cache(256)
def _sized(name, hpx):
    im = _img(name)
    k = hpx / _ref_h()
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS), k


def cactus(c, name, x, y, h, s=1.0, rot=0.0, alpha=1.0):
    if s <= 0.01 or alpha <= 0.01:
        return
    im, k = _sized(name, int(h * s))
    fx, fy = _foot(name)
    if abs(rot) > 0.05:
        im = im.rotate(rot, resample=Image.BICUBIC, center=(fx * k, fy * k))
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    paste(c, im, x - fx * k, y - fy * k)


def cactus_swap(c, a, b, q, x, y, h):
    k, s = swap(clamp(q))
    cactus(c, a if k == 0 else b, x, y, h, s=s)


# ------------------------------------------------------------ l'arrosoir inox qui verse
def pour(c, t, t0, t1, mouth, s=1.0, small=False):
    """Le petit arrosoir arrive de la droite, s'incline, verse un filet d'eau sur `mouth`, repart."""
    if not (t0 < t < t1 + 0.35):
        return
    cin = ease_out(clamp((t - t0) / 0.35))
    cout = ease_in(clamp((t - t1) / 0.3))
    tilt = (16 if small else 30) * ease_io(clamp((t - t0 - 0.3) / 0.25)) * (1 - cout)
    tip = (lerp(W + 120, mouth[0] + 40 * s, cin) + 600 * cout, mouth[1] - 230 * s)
    sp(c, CAN, tip[0], tip[1], 190 * s, 0.0, 0.016, rot=-tilt)      # le bec en (tip), on incline vers le bas
    if tilt > (8 if small else 20) and t < t1:
        d = ImageDraw.Draw(c)
        if small:      # quelques gouttes seulement
            for i in range(3):
                ph = ((t - t0) * 2.2 + i / 3) % 1
                put(c, icon("drop", int(40 * s)), tip[0] - 6, lerp(tip[1], mouth[1], ph), 1 - ph * 0.3)
        else:
            pts = [(lerp(tip[0], mouth[0], k / 10) - 18 * s * math.sin(math.pi * k / 10), lerp(tip[1], mouth[1], k / 10))
                   for k in range(11)]
            d.line(pts, fill=(170, 210, 240, 210), width=max(4, int(9 * s)), joint="curve")
            d.line([(p[0] - 2, p[1]) for p in pts], fill=(240, 250, 255, 220), width=max(2, int(3 * s)))


# ------------------------------------------------------------ frise des mois, en haut
@lru_cache(None)
def month_bar(active, span=None):
    """Frise des mois : mois actif en rouge ; span = (début, fin) surlignés en jaune."""
    w, h = 1000, 70
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    step = w / len(MONTHS)
    for i, m in enumerate(MONTHS):
        x = step * (i + 0.5)
        if span and span[0] <= i <= span[1]:
            d.rounded_rectangle([x - step / 2 + 3, 6, x + step / 2 - 3, h - 6], radius=16, fill=(255, 226, 120, 235))
        col = RED if i == active else (DARK if span and span[0] <= i <= span[1] else (90, 84, 74))
        t_ = text_img(m, F_BLACK, 30, col)
        im.alpha_composite(t_, (int(x - t_.width / 2), int((h - t_.height) / 2)))
    bg = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    ImageDraw.Draw(bg).rounded_rectangle([0, 0, w + 23, h + 23], radius=26, fill=(250, 245, 232, 225))
    bg.alpha_composite(im, (12, 12))
    return bg


def months(u, t, t0, active, span=None, t1=None):
    a = life(t, t0, t1)
    if a > 0.01:
        put(u, month_bar(active, span), 540, 540, a)


def steps(u, t, cur, t0=21.9):
    a = life(t, t0, None)
    if a <= 0.01:
        return
    for i in range(3):
        put(u, step_chip(i + 1, i + 1 == cur, i + 1 < cur), 70 + i * 84, 640, a * (1.12 if i + 1 == cur else 0.9))


def keyword(u, txt, t, t0, t1, color=YEL, size=130, y=330):
    title(u, txt, t, t0, t1, y=y, color=color, size=size)


def sill_cam(z=1.25):
    return Cam(z, POT[0], POT[1] - 300)


def sill(t, cam, draw):
    w = decor(cam, SILL)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x, y = cam.p(*POT)
    soft_shadow(lay, x, y, 230 * cam.z, 90)
    draw(lay, x, y, CAC_H * cam.z)
    w.alpha_composite(lay)
    return w, x, y


# ============================================================ A. IL DEVIENT MOU : TU L'ARROSES COMME EN ÉTÉ (0 → 3.95)
def s_open(t):
    cam = sill_cam(lerp(1.15, 1.32, ease_io(clamp(t / 3.9))))
    w, x, y = sill(t, cam, lambda c, x, y, h: cactus_swap(c, SAIN, POURRI, (t - 1.15) / 0.9, x, y, h))
    pour(w, t, 2.3, 3.7, (x + 55 * cam.z, y - CAC_H * cam.z * 0.27), 0.95 * cam.z)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w.alpha_composite(shade())
    keyword(u, "TON CACTUS DEVIENT MOU ?", t, 0.1, 2.3, color=WHITE, size=105)
    keyword(u, "COMME EN ÉTÉ ?", t, 2.35, None, color=RED, size=140)
    return w, u


cue(0.0, "room", 0.1)
cue(1.2, "squish", 0.14)
cue(2.35, "whoosh", 0.08)
cue(2.75, "pour", 0.2)


# ============================================================ B. EN HIVER IL SE MET EN PAUSE (3.95 → 9.9)
@lru_cache(None)
def pause_badge(r=90):
    S = 2 * r + 20

    def f(d, k, _):
        d.ellipse([0, 0, (S - 1) * k, (S - 1) * k], fill=DARK)
        d.ellipse([8 * k, 8 * k, (S - 9) * k, (S - 9) * k], fill=BLUE)
        for dx in (-0.22, 0.22):
            cx = S / 2 + dx * S
            d.rounded_rectangle([(cx - S * 0.07) * k, S * 0.3 * k, (cx + S * 0.07) * k, S * 0.7 * k],
                                radius=6 * k, fill=WHITE)
    return aa(S, S, f, 3)


def s_pause(t):
    cam = sill_cam(lerp(1.0, 1.1, clamp((t - 3.95) / 5.9)))
    w, x, y = sill(t, cam, lambda c, x, y, h: cactus(c, SAIN, x, y, h))
    w = whip(w, (t - 3.95) / 0.3)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w.alpha_composite(shade())
    months(u, t, 4.3, 3)
    if t > 5.85:
        put(u, pause_badge(), x + 230 * cam.z, y - CAC_H * cam.z * 0.85, ease_out_back(clamp((t - 5.9) / 0.35), 1.6))
    for t0, ic, lbl, yy in ((6.9, "arrow_down", "POUSSE", 1080), (8.9, "drop", "BOIT", 1200)):
        if t > t0:
            put(u, icon(ic, 100), 170, yy, life(t, t0, None))
            put(u, icon("nosign", 150), 170, yy, ease_out_back(clamp((t - t0 - 0.1) / 0.3), 1.6))
            tag(u, lbl, 340, yy, t, t0 + 0.05, None, rot=-4, size=54)
    keyword(u, "EN HIVER…", t, 4.0, 5.85, color=WHITE, size=150)
    keyword(u, "IL SE MET EN PAUSE", t, 5.9, None, color=BLUE, size=115)
    return w, u


cue(3.98, "whoosh", 0.08)
cue(4.35, "pop", 0.12)
cue(5.92, "thud", 0.14)
cue(6.95, "pop_hi", 0.12)
cue(8.95, "pop_hi", 0.12)


# ============================================================ C. L'EAU RESTE, IL POURRIT PAR LA BASE (9.9 → 14.95)
SEC_X, SEC_Y, SEC_W = 540, 1420, 820


@lru_cache(None)
def _sec(name):
    im = _img(name)
    return im.crop(im.getbbox())


def section(c, name, s=1.0, alpha=1.0):
    im = _sec(name)
    h = SEC_W * s * im.height / im.width
    sp(c, name, SEC_X, SEC_Y, h, 0.5, 1.0, alpha=alpha)
    return h


def loupe(c, name, cx, cy, r, src_frac, zoom, a):
    """Loupe « rayon X » : un cercle qui s'ouvre et montre la base agrandie."""
    if a <= 0.01:
        return
    im = _sec(name)
    k = SEC_W / im.width
    big = im.resize((int(im.width * k * zoom), int(im.height * k * zoom)), Image.LANCZOS)
    fx, fy = src_frac[0] * big.width, src_frac[1] * big.height
    rr = int(r * ease_out_back(clamp(a), 1.3))
    if rr < 4:
        return
    crop = big.crop((int(fx - rr), int(fy - rr), int(fx + rr), int(fy + rr)))
    disc = Image.new("RGBA", crop.size, (238, 228, 208, 255))
    disc.alpha_composite(crop)
    m = Image.new("L", (rr * 6, rr * 6), 0)
    ImageDraw.Draw(m).ellipse([0, 0, rr * 6 - 1, rr * 6 - 1], fill=255)
    disc.putalpha(m.resize(disc.size, Image.LANCZOS))
    ring = Image.new("RGBA", (2 * rr + 24, 2 * rr + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse([0, 4, 2 * rr + 23, 2 * rr + 27], fill=(0, 0, 0, 80))
    d.ellipse([2, 2, 2 * rr + 21, 2 * rr + 21], fill=WHITE)
    ring.alpha_composite(disc, (12, 12))
    put(c, ring, cx, cy)


def s_rot(t):
    w = beige().copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = ease_out_back(clamp((t - 10.0) / 0.4), 1.3)
    k, sc = swap(clamp((t - 12.2) / 0.8))
    soft_shadow(lay, SEC_X, SEC_Y, SEC_W * 0.75, 70)
    section(lay, COUPE if k == 0 else COUPE_P, s * sc)
    w.alpha_composite(lay)
    pour(w, t, 10.4, 11.6, (SEC_X + 170, SEC_Y - 430), 1.0)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t > 12.6:     # l'eau qui stagne au fond : reflets qui bougent
        d = ImageDraw.Draw(w)
        for i in range(4):
            yy = SEC_Y - 75 + i * 7
            xx = SEC_X - 210 + ((t * 80 + i * 90) % 420)
            d.line([(xx - 26, yy), (xx + 26, yy)], fill=(200, 225, 240, 170), width=3)
        tag(u, "L'EAU STAGNE", 820, SEC_Y - 70, t, 12.65, None, rot=4, size=50)
    loupe(u, COUPE_P, 820, 820, 175, (0.5, 0.57), 2.2, clamp((t - 13.6) / 0.35))
    w = whip(w, (t - 9.9) / 0.3)
    keyword(u, "L'EAU RESTE DANS LA TERRE", t, 11.7, 13.5, color=BLUE, size=95)
    keyword(u, "IL POURRIT PAR LA BASE !", t, 13.55, None, color=RED, size=100)
    return w, u


cue(9.93, "whoosh", 0.08)
cue(10.05, "pop_lo", 0.12)
cue(10.8, "pour", 0.18)
cue(12.25, "squish", 0.16)
cue(12.7, "plop", 0.1)
cue(13.62, "whoosh_up", 0.1)
cue(13.75, "fail", 0.12)


# ============================================================ D. DE NOVEMBRE À MARS : PRESQUE PLUS D'EAU (14.95 → 20.3)
def s_stop(t):
    cam = sill_cam(lerp(1.2, 1.28, clamp((t - 14.95) / 5.3)))
    w, x, y = sill(t, cam, lambda c, x, y, h: cactus(c, SAIN, x, y, h))
    if 16.3 < t < 17.9:       # l'arrosoir arrive… et on l'arrête (barré)
        bx = lerp(W + 200, x + 60 * cam.z, ease_out(clamp((t - 16.3) / 0.35)))
        sp(w, CAN, bx, y - 380 * cam.z, 180 * cam.z, 0.0, 0.016)
    pour(w, t, 18.5, 19.9, (x + 55 * cam.z, y - CAC_H * cam.z * 0.27), 0.95 * cam.z, small=True)
    w = whip(w, (t - 14.95) / 0.3)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w.alpha_composite(shade())
    n = int(clamp((t - 15.4) / 0.6) * 4)
    months(u, t, 15.3, -1, (2, 2 + n))
    if 16.4 < t < 17.9:
        put(u, icon("nosign", 260), x + 260 * cam.z, y - 330 * cam.z, ease_out_back(clamp((t - 16.45) / 0.3), 1.6))
    if t > 18.5:
        tag(u, "1 GORGÉE PAR MOIS", 540, 760, t, 18.55, None, rot=-3, size=60)
    keyword(u, "DE NOVEMBRE À MARS", t, 15.0, 16.35, color=YEL, size=110)
    keyword(u, "ARRÊTE L'ARROSAGE !", t, 16.4, 18.5, color=RED, size=115)
    keyword(u, "ÇA SUFFIT !", t, 19.85, None, color=GREEN, size=150)
    return w, u


cue(14.98, "whoosh", 0.08)
for _i in range(5):
    cue(15.4 + _i * 0.15, "tick", 0.12)
cue(16.47, "alert1", 0.14)
cue(18.9, "plop", 0.14)
cue(19.9, "ding", 0.14)


# ============================================================ E. ① COUPE ② SÈCHE ③ REPLANTE (20.3 → 27.1)
CX, CY = 540, 1380              # bas du pot sur le fond beige
BIG_H = 880


def s_rescue(t):
    w = beige().copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cur = 1 if t < 23.0 else (2 if t < 24.55 else 3)
    if t < 22.15:                 # le cactus pourri à la base
        soft_shadow(lay, CX, CY, 330, 80)
        cactus(lay, POURRI, CX, CY, BIG_H, s=ease_out_back(clamp((t - 20.35) / 0.4), 1.3))
        if t > 21.85:             # le couteau tranche au-dessus de la partie molle
            q = ease_io(clamp((t - 21.85) / 0.3))
            sp(lay, COUTEAU, lerp(1200, CX - 60, q), CY - BIG_H * 0.48, 90, 0.08, 0.55, rot=-8)
    elif t < 24.55:               # la partie saine, couchée, qui sèche
        s = ease_out_back(clamp((t - 22.15) / 0.4), 1.4)
        soft_shadow(lay, CX, CY, 560, 70)
        sp(lay, BOUTURE, CX, CY, 520 * s, 0.5, 0.95)
        for i, t0 in enumerate((23.4, 23.75, 24.1)):
            s2 = life(t, t0, 24.5 if i == 2 else t0 + 0.35, dur=0.1, out=0.08)
            if s2 > 0.01:
                put(u, day_card(i + 1, 220), 860, 820, s2, rot=-4 + i * 4)
        if t > 23.4:
            put(u, icon("sun", 110), 230, 820, life(t, 23.45, 24.5))
    else:                         # replantée dans le terreau spécial cactus
        if t < 26.0:
            s = ease_out_back(clamp((t - 24.6) / 0.4), 1.4)
            soft_shadow(lay, CX, CY, 520, 70)
            sp(lay, TERREAU, CX, CY, 360 * s, 0.5, 0.9)
            tag(u, "SPÉCIAL CACTUS", 540, CY - 360, t, 25.0, 26.0, rot=-3, size=56)
        else:
            soft_shadow(lay, CX, CY, 330, 80)
            q = ease_out(clamp((t - 26.0) / 0.35))
            cactus(lay, REPLANTE, CX, lerp(CY - 300, CY, q), BIG_H * 0.85, alpha=clamp(q * 3))
    w.alpha_composite(lay)
    steps(u, t, cur)
    if 21.9 < t < 22.25:
        d = ImageDraw.Draw(u)
        yy = CY - BIG_H * 0.48
        d.line([(CX - 120, yy), (CX + 120, yy)], fill=(255, 255, 255, 220), width=6)
    w = whip(w, (t - 20.3) / 0.3)
    keyword(u, "BASE MOLLE ?", t, 20.4, 21.85, color=RED, size=150)
    keyword(u, "COUPE LA PARTIE SAINE", t, 21.9, 23.0, color=WHITE, size=105)
    keyword(u, "LAISSE-LA SÉCHER", t, 23.05, 24.55, color=YEL, size=115)
    keyword(u, "REPLANTE-LA !", t, 24.6, None, color=GREEN, size=140)
    return w, u


cue(20.33, "whoosh", 0.08)
cue(20.45, "pop_lo", 0.12)
cue(21.95, "chop", 0.2)
cue(22.2, "toc", 0.14)
for _t in (23.4, 23.75, 24.1):
    cue(_t, "tick", 0.14)
cue(24.65, "rustle", 0.14)
cue(26.05, "thud", 0.14)


# ============================================================ F. IL REPART ; ABONNE-TOI (27.1 → fin)
def s_end(t):
    cam = sill_cam(lerp(1.25, 1.2, clamp((t - 27.1) / 1.0)))
    w, x, y = sill(t, cam, lambda c, x, y, h: cactus(c, REPLANTE, x, y, h * 0.92))
    light_rays(w, 700, 200, t, 0.6)
    w = whip(w, (t - 27.1) / 0.3)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w.alpha_composite(shade())
    sparkles(u, t, 27.6, x, y - CAC_H * cam.z * 0.5, 300, 10, 6, 1.0)
    keyword(u, "ET IL REPART !", t, 27.15, 28.3, color=GREEN, size=150)
    clicked = t > 29.9
    btn = button_img("ABONNÉ" if clicked else "S'ABONNER", (120, 120, 120) if clicked else RED, 70)
    press = 1 - 0.08 * math.sin(math.pi * clamp((t - 29.85) / 0.15))
    put(u, btn, 540, 1400, life(t, 28.4) * press)
    if t > 29.35:
        kk = ease_out((t - 29.35) / 0.45)
        put(u, icon("cursor", 110), lerp(900, 640, kk), lerp(1650, 1440, kk), 1)
    put(u, logo_img(260), 540, 330, life(t, 30.6, dur=0.45))
    sparkles(u, t, 30.7, 540, 330, 200, 10, 12)
    title(u, "PLUS D'ASTUCES ?", t, 28.35, 30.55, y=330, color=YEL, size=135)
    return w, u


cue(27.13, "whoosh", 0.08)
cue(27.62, "success", 0.14)
cue(28.45, "pop_lo", 0.14)
cue(29.88, "click", 0.28)
cue(30.7, "sparkle", 0.14)


def _sh(fn):
    return lambda t: fn(t + SHIFT)


SCENES = [
    (0.0, 3.95 - SHIFT, _sh(s_open)),
    (3.95 - SHIFT, 9.9 - SHIFT, _sh(s_pause)),
    (9.9 - SHIFT, 14.95 - SHIFT, _sh(s_rot)),
    (14.95 - SHIFT, 20.3 - SHIFT, _sh(s_stop)),
    (20.3 - SHIFT, 27.1 - SHIFT, _sh(s_rescue)),
    (27.1 - SHIFT, 99.0, _sh(s_end)),
]

TRAPS = []
