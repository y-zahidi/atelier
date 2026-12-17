"""Génère les icônes de lancement (mipmap PNG) pour StudentApp.

Legacy PNG pour API 23-25 + adaptive icons XML pour API 26+.
"""
import os
from PIL import Image, ImageDraw

RES = r"D:\assir\Ismagi\CI2\dev mobile\tp\jj\app\src\main\res"
DENSITIES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
S = 4  # facteur de sur-échantillonnage pour l'anticrénelage

BLUE = (37, 99, 235, 255)       # #2563EB
CAP_WHITE = (255, 255, 255, 255)
BASE_LIGHT = (219, 234, 254, 255)  # #DBEAFE
TRANSPARENT = (0, 0, 0, 0)


def bezier(p0, p1, p2, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def draw_cap(d, s):
    """Toque d'étudiant centrée sur un canevas de taille s (déjà multiplié)."""
    # Plateau (losange)
    d.polygon([(0.50 * s, 0.20 * s), (0.80 * s, 0.375 * s),
               (0.50 * s, 0.55 * s), (0.20 * s, 0.375 * s)], fill=CAP_WHITE)
    # Calotte
    arc = bezier((0.66 * s, 0.50 * s), (0.50 * s, 0.80 * s), (0.34 * s, 0.50 * s))
    d.polygon([(0.34 * s, 0.44 * s), (0.66 * s, 0.44 * s), (0.66 * s, 0.50 * s)]
              + arc + [(0.34 * s, 0.50 * s)], fill=BASE_LIGHT)
    # Gland
    d.line([(0.765 * s, 0.395 * s), (0.765 * s, 0.565 * s)],
           fill=CAP_WHITE, width=max(1, int(0.035 * s)))
    r = 0.032 * s
    d.ellipse([(0.765 * s - r, 0.60 * s - r), (0.765 * s + r, 0.60 * s + r)], fill=CAP_WHITE)


def make_icon(size, rounded: bool):
    s = size * S
    img = Image.new("RGBA", (s, s), TRANSPARENT)
    d = ImageDraw.Draw(img)
    if rounded:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(0.20 * s), fill=BLUE)
    else:
        d.ellipse([0, 0, s - 1, s - 1], fill=BLUE)
    draw_cap(d, s)
    return img.resize((size, size), Image.LANCZOS)


for density, size in DENSITIES.items():
    folder = os.path.join(RES, f"mipmap-{density}")
    os.makedirs(folder, exist_ok=True)
    make_icon(size, rounded=True).save(os.path.join(folder, "ic_launcher.png"))
    make_icon(size, rounded=False).save(os.path.join(folder, "ic_launcher_round.png"))
    print(f"mipmap-{density}: ic_launcher.png + ic_launcher_round.png ({size}px)")

print("Terminé.")
