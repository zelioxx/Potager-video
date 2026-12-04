"""Storyboard « Les outils qui rouillent l'hiver » (voix : assets/audio/outils/voix.wav — la voix envoyée, montée
linéairement à -12,6 LUFS / crête -1 dB pour TikTok et Facebook, sans autre traitement).

Style « références » : plans larges presque fixes, coups de zoom floutés, gros plans sur fond beige, un mot-clé
fort à la fois, repère ① ② ③ ④ pour les gestes, ambiance continue, bruitages d'actions.
Décor : le vieux mur en pierre, outils posés au sol (photo fournie). Images fournies (agrandies ×2, détourées) :
pelle propre / pleine de terre / rouillée, sécateur propre / rouillé / terreux, seau de sable, seau avec outils,
patère vide / avec outils, huile de lin, chiffon, brosse métallique.
0–3.15    le mur : la pelle neuve rouille… tu les ranges mal !
3.15–9.85 (beige) la terre collée garde l'humidité contre le métal : la rouille s'installe en quelques semaines.
9.85–12.8 ① nettoie (brosse) et sèche (chiffon).
12.8–15.4 ② un chiffon avec un peu d'huile sur les lames.
15.4–22.0 ③ l'astuce des anciens : un seau de sable + un peu d'huile ; on y plante les outils.
22.0–25.3 ④ suspendus, jamais posés par terre (patère sur le mur).
25.3–fin  bouton S'abonner et logo.
"""
import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from gfx import (W, H, YEL, RED, GREEN, CREAM, DARK, WHITE, BLUE, IMG, put, paste, title, life, fade, ease_out,
                 ease_io, ease_in, ease_out_back, clamp, lerp, icon, tag, button_img, text_img, F_TITLE, particles)
from scenes import sparkles
from scenes_ananas import logo_img
from scenes_citron import shade, swap
from scenes_fumier import Cam, decor, snowfall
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
MUR = "decor_mur_outils_jardin.jpg"
P_OK, P_TERRE, P_ROUILLE = B + "pelle_propre", B + "pelle_terreuse", B + "pelle_rouillee"
S_OK, S_ROUILLE, S_TERRE = B + "secateur_propre", B + "secateur_rouille", B + "secateur_terreux"
SEAU, SEAU_OUTILS, PATERE, PATERE_OUTILS = B + "seau_sable", B + "seau_outils", B + "patere_vide", B + "patere_outils"
HUILE, CHIFFON, BROSSE = B + "huile_lin", B + "chiffon", B + "brosse_metal"

SPADE = (500, 1665)             # pied de la pelle posée contre le mur (décor plein écran)
PATERE_AT = (640, 700)          # centre de la patère sur la partie en pierre
GROUND_TOOLS = (230, 1450)      # les outils de la photo posés par terre


def obj(c, name, x, y, h, ax=0.5, ay=1.0, rot=0.0, s=1.0, alpha=1.0):
    """Objet de hauteur h (bbox), ancré en (ax, ay) de sa boîte."""
    if s <= 0.01:
        return
    sp(c, name, x, y, h * s, ax, ay, rot=rot, alpha=alpha)


def obj_swap(c, a, b, q, x, y, h, ax=0.5, ay=1.0, rot=0.0):
    k, s = swap(clamp(q))
    obj(c, a if k == 0 else b, x, y, h * s, ax, ay, rot)


def cold(im, k=0.5):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    lum = a.mean(2, keepdims=True)
    a = (a * (1 - 0.35 * k) + lum * 0.35 * k) * (1 + k * (np.array([0.93, 0.97, 1.06], np.float32) - 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def keyword(u, txt, t, t0, t1, color=YEL, size=130, y=330):
    title(u, txt, t, t0, t1, y=y, color=color, size=size)


def steps(u, t, cur, t0=9.95):
    a = life(t, t0, None)
    if a <= 0.01:
        return
    for i in range(4):
        put(u, step_chip(i + 1, i + 1 == cur, i + 1 < cur), 66 + i * 80, 640, a * (1.1 if i + 1 == cur else 0.86))


def wall(cam, t, draw=None, k_cold=0.45):
    w = decor(cam, MUR)
    if draw:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw(lay)
        w.alpha_composite(lay)
    return cold(w, k_cold)


# ============================================================ A. TES OUTILS ROUILLENT : TU LES RANGES MAL (0 → 3.15)
def s_open(t):
    cam = Cam(lerp(1.08, 1.25, ease_io(clamp(t / 3.1))), 470, 1300)
    q = (t - 0.75) / 0.9

    def draw(lay):
        x, y = cam.p(*SPADE)
        soft_shadow(lay, x, y, 160 * cam.z, 90)
        obj_swap(lay, P_OK, P_ROUILLE, q, x, y, 1020 * cam.z, rot=-5)
    w = wall(cam, t, draw)
    snowfall(w, t, 0.5, 70)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w.alpha_composite(shade())
    keyword(u, "ILS ROUILLENT ?", t, 0.3, 1.9, color=YEL, size=150)
    keyword(u, "TU LES RANGES MAL !", t, 1.95, None, color=RED, size=120)
    return w, u


cue(0.0, "room", 0.1)
cue(0.8, "crunch", 0.12)
cue(1.97, "alert1", 0.14)


# ============================================================ B. LA TERRE GARDE L'HUMIDITÉ : LA ROUILLE (3.15 → 9.85)
BIG = (540, 1440)


def loupe_img(name, h, frac, zoom, r):
    im = _src(name)
    k = h / im.height * zoom
    big = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    fx, fy = frac[0] * big.width, frac[1] * big.height
    crop = big.crop((int(fx - r), int(fy - r), int(fx + r), int(fy + r)))
    disc = Image.new("RGBA", crop.size, (238, 228, 208, 255))
    disc.alpha_composite(crop)
    m = Image.new("L", (r * 6, r * 6), 0)
    ImageDraw.Draw(m).ellipse([0, 0, r * 6 - 1, r * 6 - 1], fill=255)
    disc.putalpha(m.resize(disc.size, Image.LANCZOS))
    ring = Image.new("RGBA", (2 * r + 24, 2 * r + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse([0, 4, 2 * r + 23, 2 * r + 27], fill=(0, 0, 0, 80))
    d.ellipse([2, 2, 2 * r + 21, 2 * r + 21], fill=WHITE)
    ring.alpha_composite(disc, (12, 12))
    return ring


def s_damp(t):
    w = beige().copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = ease_out_back(clamp((t - 3.25) / 0.4), 1.3)
    soft_shadow(lay, BIG[0], BIG[1], 220, 70)
    obj_swap(lay, P_TERRE, P_ROUILLE, (t - 8.1) / 0.8, BIG[0], BIG[1], 1050 * s)
    w.alpha_composite(lay)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # l'humidité : des gouttes qui perlent sur la lame et y restent
    if 6.3 < t < 8.3:
        a = fade(t, 6.35, 8.25, 0.3, 0.3)
        r = np.random.default_rng(3)
        for i in range(9):
            ph = ((t - 6.35) * 0.6 + i / 9) % 1
            put(u, icon("drop", 52), BIG[0] + r.uniform(-120, 120), BIG[1] - 380 + r.uniform(-60, 120) + ph * 30, a)
    if t > 4.75:
        nm = P_TERRE if t < 8.5 else P_ROUILLE
        a = clamp((t - 4.75) / 0.35)
        put(u, loupe_img(nm, 1050, (0.5, 0.78), 2.4, 170), 820, 760, ease_out_back(a, 1.3))
    if t > 9.0:
        tag(u, "QUELQUES SEMAINES", 300, 1560, t, 9.05, None, rot=-4, size=54)
    w = whip(w, (t - 3.15) / 0.3)
    keyword(u, "DE LA TERRE COLLÉE…", t, 4.75, 6.35, color=WHITE, size=110)
    keyword(u, "ELLE GARDE L'HUMIDITÉ", t, 6.4, 8.0, color=BLUE, size=105)
    keyword(u, "ET LA ROUILLE S'INSTALLE", t, 8.05, None, color=RED, size=100)
    return w, u


cue(3.18, "whoosh", 0.08)
cue(3.3, "thud", 0.12)
cue(4.8, "whoosh_up", 0.1)
cue(6.45, "plop", 0.12)
cue(8.15, "crunch", 0.14)
cue(8.3, "fail", 0.12)


# ============================================================ C. ① NETTOIE ET SÈCHE (9.85 → 12.8)
def s_clean(t):
    w = beige().copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    soft_shadow(lay, BIG[0], BIG[1], 220, 70)
    obj_swap(lay, P_TERRE, P_OK, (t - 11.35) / 0.6, BIG[0], BIG[1], 1050)
    w.alpha_composite(lay)
    blade_y = BIG[1] - 260
    if 10.3 < t < 11.6:      # la brosse frotte la lame, la terre tombe
        bx = BIG[0] + 60 + math.sin((t - 10.3) * 2 * math.pi * 2.4) * 110
        sp(w, BROSSE, bx, blade_y, 150, 0.3, 0.5, rot=-25)
        particles(w, t, t - 0.05, BIG[0], blade_y + 40, 6, int(t * 20), col=(80, 58, 40), spread=200, up=60, size=9,
                  dur=0.5)
    if 11.85 < t < 12.75:     # le chiffon sèche
        cx = BIG[0] + math.sin((t - 11.85) * 2 * math.pi * 1.6) * 120
        sp(w, CHIFFON, cx + 40, blade_y - 20, 180, 0.5, 0.5, rot=10)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    steps(u, t, 1)
    if t > 12.4:
        sparkles(u, t, 12.4, BIG[0], blade_y, 240, 8, 3, 0.8)
    w = whip(w, (t - 9.85) / 0.3)
    keyword(u, "NETTOIE-LES…", t, 9.95, 11.8, color=WHITE, size=140)
    keyword(u, "ET SÈCHE-LES BIEN !", t, 11.85, None, color=YEL, size=120)
    return w, u


cue(9.88, "whoosh", 0.08)
cue(10.32, "stir", 0.2)
cue(11.0, "stir", 0.16)
cue(11.85, "rustle", 0.14)
cue(12.42, "sparkle", 0.12)


# ============================================================ D. ② UN CHIFFON HUILÉ SUR LES LAMES (12.8 → 15.4)
SEC = (560, 1420)


def s_oil(t):
    w = beige().copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = ease_out_back(clamp((t - 12.9) / 0.35), 1.4)
    soft_shadow(lay, SEC[0], SEC[1], 300, 70)
    obj(lay, S_OK, SEC[0], SEC[1], 820, s=s)
    w.alpha_composite(lay)
    # la bouteille verse quelques gouttes sur le chiffon, puis le chiffon passe sur les lames
    if 13.1 < t < 14.1:
        tilt = 70 * ease_io(clamp((t - 13.2) / 0.25))
        sp(w, HUILE, 880, 980, 300, 0.5, 0.1, rot=tilt)
        sp(w, CHIFFON, 820, 1140, 170, 0.5, 0.5)
        if t > 13.45:
            for i in range(3):
                ph = ((t - 13.45) * 2.5 + i / 3) % 1
                put(w, icon("drop", 40), 780, lerp(990, 1110, ph), 1 - ph * 0.4)
    if t > 14.05:
        q = clamp((t - 14.05) / 1.1)
        cx = SEC[0] + math.sin(q * 2 * math.pi * 1.5) * 50
        cy = lerp(SEC[1] - 760, SEC[1] - 520, q)
        sp(w, CHIFFON, cx, cy, 160, 0.5, 0.5, rot=-15, alpha=fade(t, 14.05, 15.3, 0.15, 0.15))
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    steps(u, t, 2)
    if t > 14.8:
        sparkles(u, t, 14.8, SEC[0], SEC[1] - 640, 220, 9, 5, 0.6)
    w = whip(w, (t - 12.8) / 0.3)
    keyword(u, "UN PEU D'HUILE", t, 12.9, None, color=YEL, size=140)
    tag(u, "SUR LES LAMES", 300, 900, t, 14.85, None, rot=-4, size=56)
    return w, u


cue(12.83, "whoosh", 0.08)
cue(13.25, "pour", 0.12)
cue(14.1, "rustle", 0.16)
cue(14.85, "sparkle", 0.14)


# ============================================================ E. ③ L'ASTUCE DES ANCIENS : LE SEAU DE SABLE (15.4 → 22.0)
BUCKET = (540, 1450)


def s_bucket(t):
    w = beige().copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    soft_shadow(lay, BUCKET[0], BUCKET[1], 460, 80)
    if t < 19.15:
        s = ease_out_back(clamp((t - 16.75) / 0.4), 1.3)
        obj(lay, SEAU, BUCKET[0], BUCKET[1], 560, s=s)
    else:
        obj_swap(lay, SEAU, SEAU_OUTILS, (t - 19.15) / 0.6, BUCKET[0], BUCKET[1], 620)
    w.alpha_composite(lay)
    if 17.6 < t < 18.9:       # un filet d'huile sur le sable
        tilt = 85 * ease_io(clamp((t - 17.6) / 0.25))
        sp(w, HUILE, 830, 900, 300, 0.5, 0.1, rot=tilt)
        if t > 17.85:
            d = ImageDraw.Draw(w)
            d.line([(800, 925), (760, 1010), (700, 1120)], fill=(212, 165, 40, 220), width=7, joint="curve")
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    steps(u, t, 3)
    if t > 20.45:             # propres tout l'hiver : les mois défilent, il neige
        for i, (m, t0) in enumerate((("DÉC", 20.5), ("JANV", 20.8), ("FÉV", 21.1))):
            s2 = life(t, t0, None if i == 2 else t0 + 0.3, dur=0.1, out=0.08)
            if s2 > 0.01:
                put(u, month_card(m), 860, 820, s2, rot=-4 + i * 4)
        snowfall(w, t, 0.6, 60)
        sparkles(u, t, 20.5, BUCKET[0], BUCKET[1] - 500, 300, 10, 7, 1.0)
    w = whip(w, (t - 15.4) / 0.3)
    keyword(u, "L'ASTUCE DES ANCIENS", t, 15.5, 17.55, color=WHITE, size=105)
    keyword(u, "SABLE + UN PEU D'HUILE", t, 17.6, 19.1, color=YEL, size=105)
    keyword(u, "PLANTE TES OUTILS !", t, 19.15, 20.45, color=GREEN, size=120)
    keyword(u, "PROPRES TOUT L'HIVER", t, 20.5, None, color=YEL, size=110)
    return w, u


@lru_cache(None)
def month_card(m, size=230):
    from gfx import aa, F_BLACK
    w_, h_ = size, int(size * 1.0)

    def f(d, kk, _):
        d.rounded_rectangle([8 * kk, 14 * kk, (w_ - 2) * kk, (h_ - 2) * kk], radius=22 * kk, fill=(0, 0, 0, 90))
        d.rounded_rectangle([0, 0, (w_ - 10) * kk, (h_ - 12) * kk], radius=22 * kk, fill=CREAM, outline=DARK,
                            width=6 * kk)
    im = aa(w_, h_, f, 3)
    ic = icon("snow", int(size * 0.36))
    im.alpha_composite(ic, ((w_ - 10 - ic.width) // 2, int(h_ * 0.12)))
    t_ = text_img(m, F_TITLE, int(size * 0.3), BLUE, 5, DARK)
    im.alpha_composite(t_, ((w_ - 10 - t_.width) // 2, int(h_ * 0.55)))
    return im


cue(15.43, "whoosh", 0.08)
cue(16.8, "thud", 0.14)
cue(17.65, "pour", 0.16)
cue(19.2, "crunch", 0.16)
cue(19.45, "toc", 0.12)
for _t in (20.5, 20.8, 21.1):
    cue(_t, "tick", 0.12)


# ============================================================ F. ④ SUSPENDUS, JAMAIS PAR TERRE (22.0 → 25.3)
def s_hang(t):
    cam = Cam(lerp(1.05, 1.1, clamp((t - 22.0) / 3.3)), 560, 1050)

    def draw(lay):
        s = ease_out_back(clamp((t - 22.5) / 0.4), 1.3)
        x, y = cam.p(*PATERE_AT)
        soft_shadow(lay, x, y + 470 * cam.z, 600 * cam.z, 40)
        obj(lay, PATERE_OUTILS, x, y, 760 * cam.z, 0.5, 0.0, s=s)
    w = wall(cam, t, draw, 0.25)
    w = whip(w, (t - 22.0) / 0.3)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w.alpha_composite(shade())
    steps(u, t, 4)
    if t > 23.0:
        x, y = cam.p(*PATERE_AT)
        put(u, icon("check", 140), x + 360 * cam.z, y - 40, ease_out_back(clamp((t - 23.05) / 0.3), 1.6))
    if t > 24.1:
        x, y = cam.p(*GROUND_TOOLS)
        put(u, icon("cross", 190), x, y, ease_out_back(clamp((t - 24.15) / 0.3), 1.7))
    keyword(u, "RANGE-LES SUSPENDUS", t, 22.1, 24.05, color=GREEN, size=110)
    keyword(u, "JAMAIS PAR TERRE !", t, 24.1, None, color=RED, size=125)
    return w, u


cue(22.03, "whoosh", 0.08)
cue(22.55, "toc", 0.14)
cue(23.08, "ding", 0.14)
cue(24.15, "alert2", 0.14)


# ============================================================ G. ABONNE-TOI (25.3 → fin)
def s_end(t):
    cam = Cam(1.1, 560, 1050)

    def draw(lay):
        x, y = cam.p(*PATERE_AT)
        obj(lay, PATERE_OUTILS, x, y, 760 * cam.z, 0.5, 0.0)
    w = wall(cam, t, draw, 0.2)
    u = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w.alpha_composite(shade())
    clicked = t > 26.9
    btn = button_img("ABONNÉ" if clicked else "S'ABONNER", (120, 120, 120) if clicked else RED, 70)
    press = 1 - 0.08 * math.sin(math.pi * clamp((t - 26.85) / 0.15))
    put(u, btn, 540, 1400, life(t, 25.45) * press)
    if t > 26.35:
        kk = ease_out((t - 26.35) / 0.45)
        put(u, icon("cursor", 110), lerp(900, 640, kk), lerp(1650, 1440, kk), 1)
    put(u, logo_img(260), 540, 330, life(t, 27.6, dur=0.45))
    sparkles(u, t, 27.7, 540, 330, 200, 10, 12)
    title(u, "PLUS D'ASTUCES ?", t, 25.4, 27.55, y=330, color=YEL, size=135)
    return w, u


cue(25.45, "pop_lo", 0.14)
cue(26.88, "click", 0.28)
cue(27.7, "sparkle", 0.14)


def _sh(fn):
    return lambda t: fn(t + SHIFT)


SCENES = [
    (0.0, 3.15 - SHIFT, _sh(s_open)),
    (3.15 - SHIFT, 9.85 - SHIFT, _sh(s_damp)),
    (9.85 - SHIFT, 12.8 - SHIFT, _sh(s_clean)),
    (12.8 - SHIFT, 15.4 - SHIFT, _sh(s_oil)),
    (15.4 - SHIFT, 22.0 - SHIFT, _sh(s_bucket)),
    (22.0 - SHIFT, 25.3 - SHIFT, _sh(s_hang)),
    (25.3 - SHIFT, 99.0, _sh(s_end)),
]

TRAPS = []
