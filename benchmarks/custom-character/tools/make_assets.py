#!/usr/bin/env python3
"""Author the original PNG artwork and persistent character definitions for the
custom-artwork character proof of concept.  Run once; the PNGs and JSON files
are the source assets used by the Studio afterwards."""

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art"
OUTLINE = "#2b2233"


def canvas(w, h, s=3):
    image = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image), s


def finish(image, w, h, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.resize((w, h), Image.Resampling.LANCZOS).save(path)


class Pen:
    def __init__(self, draw, s):
        self.d = draw
        self.s = s

    def box(self, coords):
        return [v * self.s for v in coords]

    def poly(self, points, fill, outline=OUTLINE, width=3):
        pts = [(x * self.s, y * self.s) for x, y in points]
        self.d.polygon(pts, fill=fill)
        if outline and width:
            self.d.line(pts + [pts[0]], fill=outline, width=max(1, int(width * self.s)), joint="curve")

    def rect(self, box, radius, fill, outline=OUTLINE, width=3):
        b = self.box(box)
        self.d.rounded_rectangle(b, radius=radius * self.s, fill=fill, outline=outline, width=max(1, int(width * self.s)) if outline else 0)

    def ell(self, box, fill, outline=None, width=3):
        b = self.box(box)
        self.d.ellipse(b, fill=fill, outline=outline, width=max(1, int(width * self.s)) if outline else 0)

    def line(self, points, fill=OUTLINE, width=3):
        pts = [(x * self.s, y * self.s) for x, y in points]
        self.d.line(pts, fill=fill, width=max(1, int(width * self.s)), joint="curve")
        r = width * self.s / 2
        for x, y in pts:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def arc(self, box, start, end, fill=OUTLINE, width=3):
        self.d.arc(self.box(box), start=start, end=end, fill=fill, width=max(1, int(width * self.s)))


def save_part(w, h, fn, rel):
    image, draw, s = canvas(w, h)
    fn(Pen(draw, s))
    finish(image, w, h, ART / rel)


# ------------------------------------------------------------------- faces
MOUTHS = ["flat", "teeth", "small", "open", "oh", "tiny", "bit", "grin", "smile", "frown", "gasp"]
EYES = ["open", "blink", "happy", "wide"]
BROWS = ["neutral", "up", "down", "worried"]


def draw_eyes(pen, variant, w, h, eye_color, pupil_color, lash=OUTLINE):
    cy = h / 2
    left, right = (w * 0.28, cy), (w * 0.72, cy)
    if variant == "blink":
        for cx, _ in (left, right):
            pen.arc([cx - 10, cy - 6, cx + 10, cy + 8], 190, 350, lash, 3)
        return
    if variant == "happy":
        for cx, _ in (left, right):
            pen.arc([cx - 10, cy - 2, cx + 10, cy + 13], 195, 345, lash, 3.4)
        return
    rx, ry = (9, 11.5) if variant == "open" else (11.5, 13.5)
    for cx, sign in ((left[0], 1), (right[0], -1)):
        pen.ell([cx - rx, cy - ry, cx + rx, cy + ry], "#fffaf2", lash, 2.6)
        pen.ell([cx - 4.6, cy - 5.6, cx + 4.6, cy + 5.6], pupil_color)
        pen.ell([cx - 2.2, cy - 6.4, cx + 0.6, cy - 3.6], "#ffffff")
    if variant == "wide":
        for cx, _ in (left, right):
            pen.arc([cx - 13, cy - 15, cx + 13, cy + 13], 200, 340, lash, 2)


def draw_brows(pen, variant):
    col = OUTLINE
    if variant == "neutral":
        pen.line([(8, 9), (26, 8)], col, 3.2)
        pen.line([(38, 8), (56, 9)], col, 3.2)
    elif variant == "up":
        pen.line([(8, 10), (20, 4), (28, 6)], col, 3.2)
        pen.line([(36, 6), (44, 4), (56, 10)], col, 3.2)
    elif variant == "down":
        pen.line([(8, 6), (20, 10), (28, 11)], col, 3.4)
        pen.line([(36, 11), (44, 10), (56, 6)], col, 3.4)
    elif variant == "worried":
        pen.line([(8, 13), (19, 8), (28, 5)], col, 3.2)
        pen.line([(36, 5), (45, 8), (56, 13)], col, 3.2)


def draw_mouth(pen, variant, w, h, lip=OUTLINE, tongue="#e26b73"):
    cx, cy = w / 2, h / 2
    if variant == "flat":
        pen.line([(cx - 10, cy), (cx + 10, cy)], lip, 2.8)
    elif variant == "teeth":
        pen.rect([cx - 12, cy - 5, cx + 12, cy + 5], 4, "#fffaf2", lip, 2.4)
        pen.line([(cx - 10, cy), (cx + 10, cy)], "#d9c7b8", 1.2)
    elif variant == "small":
        pen.ell([cx - 6, cy - 5, cx + 6, cy + 5], "#7a2e42", lip, 2.2)
    elif variant == "open":
        pen.ell([cx - 11, cy - 9, cx + 11, cy + 9], "#7a2e42", lip, 2.4)
        pen.ell([cx - 6, cy + 1, cx + 6, cy + 7], tongue)
    elif variant == "oh":
        pen.ell([cx - 7, cy - 8, cx + 7, cy + 8], "#7a2e42", lip, 2.4)
    elif variant == "tiny":
        pen.ell([cx - 3.5, cy - 4, cx + 3.5, cy + 4], "#7a2e42", lip, 2)
    elif variant == "bit":
        pen.ell([cx - 8, cy - 5, cx + 8, cy + 5], "#fffaf2", lip, 2.2)
        pen.line([(cx - 2, cy - 3), (cx - 2, cy + 3)], "#d9c7b8", 1.2)
    elif variant == "grin":
        pen.poly([(cx - 14, cy - 4), (cx + 14, cy - 4), (cx + 8, cy + 8), (cx - 8, cy + 8)], "#fffaf2", lip, 2.4)
        pen.line([(cx - 8, cy + 2), (cx + 8, cy + 2)], "#d9c7b8", 1.2)
    elif variant == "smile":
        pen.arc([cx - 13, cy - 11, cx + 13, cy + 9], 20, 160, lip, 2.8)
    elif variant == "frown":
        pen.arc([cx - 12, cy - 2, cx + 12, cy + 16], 200, 340, lip, 2.8)
    elif variant == "gasp":
        pen.ell([cx - 10, cy - 10, cx + 10, cy + 10], "#7a2e42", lip, 2.4)
        pen.ell([cx - 6, cy - 8, cx + 6, cy - 2], "#fffaf2")


# ------------------------------------------------------------------- Pip
PIP = {
    "outline": OUTLINE, "skin": "#f0b389", "skin_shade": "#d98f66", "skin_line": "#9c5b4a",
    "coat": "#22717c", "coat_dark": "#18535f", "coat_light": "#2f909b", "scarf": "#e6a83d",
    "scarf_dark": "#bd7f24", "trousers": "#403b60", "trousers_dark": "#2f2c48",
    "boot": "#7d4b33", "boot_dark": "#593224", "hair": "#4b3049", "hair_light": "#6c4766",
    "cap": "#cb4d4d", "cap_dark": "#9a343c", "brass": "#ffd06f", "shirt": "#f8edd6",
}


def make_pip_art():
    c = PIP
    def shadow(p):
        p.ell([6, 4, 144, 20], "#221a2e55")
    save_part(150, 24, shadow, "pip/shadow.png")

    def torso(p):
        p.poly([(30, 22), (55, 8), (80, 22), (96, 88), (100, 146), (10, 146), (14, 88)], c["coat"], OUTLINE, 3.2)
        p.poly([(30, 22), (55, 8), (80, 22), (76, 48), (55, 56), (34, 48)], c["coat_light"], None, 0)
        p.poly([(47, 10), (55, 8), (63, 10), (59, 66), (55, 74), (51, 66)], c["shirt"], OUTLINE, 2.4)
        p.poly([(78, 24), (94, 90), (98, 144), (86, 144), (80, 92)], c["coat_dark"], None, 0)
        p.line([(30, 92), (72, 92)], c["coat_dark"], 2.6)
    save_part(110, 150, torso, "pip/torso.png")

    def clothing(p):
        p.poly([(34, 24), (50, 12), (55, 30), (39, 58), (28, 42)], c["coat_light"], OUTLINE, 2.4)
        p.poly([(76, 24), (60, 12), (55, 30), (71, 58), (82, 42)], c["coat_light"], OUTLINE, 2.4)
        p.poly([(55, 62), (64, 74), (55, 84), (46, 74)], c["scarf_dark"], OUTLINE, 2)
        for y in (96, 112, 128):
            p.ell([50, y - 4, 60, y + 6], c["brass"], OUTLINE, 1.8)
        p.rect([20, 118, 92, 128], 4, c["coat_dark"], OUTLINE, 2.4)
        p.rect([49, 115, 63, 131], 3, c["brass"], OUTLINE, 2)
        p.line([(72, 104), (88, 104), (88, 120), (72, 120)], c["coat_dark"], 2)
    save_part(110, 150, clothing, "pip/clothing.png")

    def hair_back(p):
        p.ell([10, 6, 110, 98], c["hair"], OUTLINE, 3.2)
        p.poly([(18, 62), (30, 86), (48, 98), (56, 82), (42, 66)], c["hair"], OUTLINE, 2.6)
        p.poly([(102, 62), (90, 86), (72, 98), (64, 82), (78, 66)], c["hair"], OUTLINE, 2.6)
        p.arc([22, 18, 96, 84], 220, 300, c["hair_light"], 3.4)
    save_part(120, 100, hair_back, "pip/hair_back.png")

    def head(p):
        p.ell([14, 56, 36, 84], c["skin_shade"], OUTLINE, 2.8)
        p.ell([76, 56, 98, 84], c["skin_shade"], OUTLINE, 2.8)
        p.ell([14, 10, 98, 106], c["skin"], OUTLINE, 3.2)
        p.ell([24, 70, 42, 84], "#e38f72")
        p.ell([70, 70, 88, 84], "#e38f72")
        p.arc([46, 58, 68, 86], 40, 150, c["skin_line"], 2.4)
        p.ell([48, 78, 64, 88], c["skin_shade"])
        p.arc([34, 16, 78, 46], 215, 315, c["skin_shade"], 2)
    save_part(112, 108, head, "pip/head.png")

    def hair_front(p):
        p.poly([(4, 28), (10, 12), (34, 2), (70, 2), (104, 10), (114, 26), (100, 28), (90, 20), (76, 28), (64, 18), (48, 28), (38, 18), (24, 30), (14, 42)], c["hair"], OUTLINE, 3)
        p.poly([(20, 12), (52, 4), (86, 10), (70, 14), (44, 16)], c["hair_light"], None, 0)
        p.poly([(4, 28), (14, 42), (20, 44), (22, 32)], c["hair"], OUTLINE, 2.4)
    save_part(118, 44, hair_front, "pip/hair_front.png")

    def cap(p):
        p.poly([(8, 32), (18, 11), (50, 2), (86, 5), (110, 18), (112, 33), (60, 39)], c["cap"], OUTLINE, 3.2)
        p.poly([(8, 32), (60, 36), (112, 33), (108, 40), (60, 43), (10, 38)], c["cap_dark"], OUTLINE, 2.4)
        p.ell([48, 14, 66, 32], c["brass"], OUTLINE, 2)
        p.ell([54, 20, 60, 26], "#fff2c2")
        p.arc([26, 8, 86, 30], 200, 320, "#f08b7d", 2.4)
    save_part(118, 44, cap, "pip/cap.png")

    def scarf(p):
        p.poly([(8, 8), (34, 2), (64, 8), (70, 20), (44, 28), (12, 22)], c["scarf"], OUTLINE, 2.8)
        p.poly([(46, 20), (64, 18), (68, 34), (56, 34), (50, 28)], c["scarf_dark"], OUTLINE, 2.4)
        p.line([(16, 12), (40, 16), (62, 12)], c["brass"], 2)
    save_part(76, 34, scarf, "pip/scarf.png")

    for variant in EYES:
        save_part(58, 28, lambda p, v=variant: draw_eyes(p, v, 58, 28, c["skin"], "#3a2b4a"), f"pip/eyes_{variant}.png")
    for variant in BROWS:
        save_part(62, 16, lambda p, v=variant: draw_brows(p, v), f"pip/brows_{variant}.png")
    for variant in MOUTHS:
        save_part(46, 26, lambda p, v=variant: draw_mouth(p, v, 46, 26), f"pip/mouth_{variant}.png")

    def upper_arm(p):
        p.rect([1, 3, 46, 23], 10, c["coat"], OUTLINE, 2.8)
        p.rect([36, 4, 45, 22], 4, c["coat_dark"], OUTLINE, 2.2)
        p.line([(10, 7), (32, 7)], c["coat_light"], 2)
    save_part(46, 26, upper_arm, "pip/upper_arm_near.png")

    def forearm(p):
        p.rect([1, 3, 40, 21], 8, c["coat"], OUTLINE, 2.8)
        p.rect([35, 2, 45, 22], 4, c["shirt"], OUTLINE, 2.2)
        p.line([(10, 7), (28, 7)], c["coat_light"], 2)
    save_part(46, 24, forearm, "pip/forearm_near.png")

    def hand(kind):
        def draw(p):
            if kind == "relax":
                p.rect([4, 6, 30, 23], 9, c["skin"], OUTLINE, 2.6)
                p.ell([2, 9, 14, 22], c["skin_shade"], OUTLINE, 2.2)
                p.arc([12, 11, 26, 20], 20, 110, c["skin_line"], 1.8)
            elif kind == "point":
                p.rect([4, 7, 24, 22], 8, c["skin"], OUTLINE, 2.6)
                p.rect([18, 11, 33, 17], 3, c["skin"], OUTLINE, 2.2)
                p.ell([3, 10, 13, 21], c["skin_shade"], OUTLINE, 2.2)
            else:
                for y in (6, 11, 16):
                    p.rect([12, y, 32, y + 6], 3, c["skin"], OUTLINE, 2)
                p.rect([4, 8, 20, 22], 7, c["skin"], OUTLINE, 2.4)
                p.ell([2, 10, 12, 20], c["skin_shade"], OUTLINE, 2)
        return draw
    for kind in ("relax", "point", "open"):
        save_part(34, 28, hand(kind), f"pip/hand_near_{kind}.png")

    def far_arm(p):
        p.rect([2, 2, 26, 54], 10, c["coat_dark"], OUTLINE, 2.8)
        p.line([(7, 10), (7, 42)], c["coat"], 2)
    save_part(28, 54, far_arm, "pip/far_upper_arm.png")

    def far_forearm(p):
        p.rect([2, 2, 24, 46], 9, c["coat_dark"], OUTLINE, 2.8)
        p.rect([3, 38, 23, 48], 4, c["shirt"], OUTLINE, 2)
    save_part(26, 52, far_forearm, "pip/far_forearm.png")

    def far_hand(p):
        p.rect([3, 4, 25, 22], 8, c["skin_shade"], OUTLINE, 2.4)
        p.arc([8, 9, 20, 18], 20, 120, c["skin_line"], 1.6)
    save_part(28, 26, far_hand, "pip/far_hand.png")

    def thigh(p, col, seam):
        p.rect([1, 3, 64, 27], 11, col, OUTLINE, 2.8)
        p.line([(8, 15), (56, 15)], seam, 2)
    save_part(68, 30, lambda p: thigh(p, c["trousers"], c["trousers_dark"]), "pip/upper_leg_near.png")
    save_part(68, 30, lambda p: thigh(p, c["trousers_dark"], c["trousers"]), "pip/upper_leg_far.png")

    def shin(p, col, cuff):
        p.rect([1, 3, 54, 25], 10, col, OUTLINE, 2.8)
        p.rect([6, 7, 46, 21], 6, None and col or col, None, 0)
        p.rect([42, 2, 54, 26], 4, cuff, OUTLINE, 2.2)
    save_part(62, 28, lambda p: shin(p, c["trousers"], c["boot"]), "pip/lower_leg_near.png")
    save_part(62, 28, lambda p: shin(p, c["trousers_dark"], c["boot_dark"]), "pip/lower_leg_far.png")

    def foot(p, boot, sole):
        p.poly([(2, 5), (28, 2), (35, 8), (54, 11), (56, 22), (48, 26), (5, 26), (0, 15)], boot, OUTLINE, 2.8)
        p.poly([(3, 21), (48, 21), (54, 23), (47, 27), (5, 27)], sole, OUTLINE, 2)
        p.line([(10, 9), (22, 11)], "#c08a6a", 2)
    save_part(58, 28, lambda p: foot(p, c["boot"], c["boot_dark"]), "pip/foot_near.png")
    save_part(58, 28, lambda p: foot(p, c["boot_dark"], c["boot"]), "pip/foot_far.png")


# ------------------------------------------------------------------- Bram
BRAM = {
    "outline": OUTLINE, "skin": "#e8a77e", "skin_shade": "#c98259", "skin_line": "#8f523f",
    "vest": "#d97736", "vest_dark": "#ad5a26", "vest_light": "#ea9152", "shirt": "#f6e6c8",
    "shirt_shade": "#d8bf96", "trousers": "#435f4d", "trousers_dark": "#2e4437",
    "boot": "#5b4133", "boot_dark": "#3f2b21", "hair": "#b9b2a8", "hair_light": "#ddd7ce",
    "cap": "#4b5f7d", "cap_dark": "#33435c", "brass": "#f2c14e", "lens": "#c7edf177",
}


def make_bram_art():
    c = BRAM
    def shadow(p):
        p.ell([8, 5, 162, 21], "#221a2e55")
    save_part(170, 26, shadow, "bram/shadow.png")

    def torso(p):
        p.poly([(22, 22), (70, 8), (118, 22), (132, 74), (126, 124), (14, 124), (8, 74)], c["vest"], OUTLINE, 3.4)
        p.poly([(48, 12), (70, 8), (92, 12), (98, 70), (42, 70)], c["shirt"], OUTLINE, 2.6)
        p.poly([(24, 24), (14, 74), (20, 120), (30, 120), (28, 72), (34, 32)], c["vest_dark"], None, 0)
        p.ell([26, 78, 114, 118], c["vest_light"], None, 0)
        p.arc([26, 78, 114, 122], 20, 160, c["vest_dark"], 2.6)
        p.line([(70, 70), (70, 120)], c["vest_dark"], 2.4)
    save_part(140, 130, torso, "bram/torso.png")

    def clothing(p):
        p.poly([(54, 12), (70, 20), (86, 12), (80, 34), (70, 28), (60, 34)], c["shirt_shade"], OUTLINE, 2.2)
        for y in (48, 66, 84):
            p.ell([64, y - 5, 76, y + 7], c["brass"], OUTLINE, 2)
        p.rect([22, 92, 62, 112], 5, c["vest_dark"], OUTLINE, 2.2)
        p.line([(28, 98), (56, 98)], c["brass"], 2)
        p.rect([96, 46, 126, 60], 4, c["vest_dark"], OUTLINE, 2.2)
        p.line([(100, 53), (122, 53)], c["brass"], 2)
    save_part(140, 130, clothing, "bram/clothing.png")

    def hair_back(p):
        p.ell([4, 8, 132, 76], c["hair"], OUTLINE, 3.2)
        p.ell([8, 36, 34, 72], c["hair"], OUTLINE, 2.8)
        p.ell([102, 36, 128, 72], c["hair"], OUTLINE, 2.8)
        p.arc([22, 16, 112, 66], 215, 325, c["hair_light"], 3)
    save_part(136, 80, hair_back, "bram/hair_back.png")

    def head(p):
        p.ell([4, 46, 30, 84], c["skin_shade"], OUTLINE, 3)
        p.ell([100, 46, 126, 84], c["skin_shade"], OUTLINE, 3)
        p.ell([8, 4, 122, 116], c["skin"], OUTLINE, 3.4)
        p.ell([16, 72, 44, 94], "#dc8a6b")
        p.ell([86, 72, 114, 94], "#dc8a6b")
        p.ell([50, 54, 80, 82], c["skin_shade"], OUTLINE, 2.4)
        p.ell([56, 60, 68, 72], c["skin"], None, 0)
        p.arc([38, 16, 92, 50], 215, 315, c["skin_shade"], 2.2)
    save_part(130, 120, head, "bram/head.png")

    def hair_front(p):
        p.poly([(6, 26), (18, 10), (48, 2), (86, 4), (118, 12), (126, 26), (104, 22), (80, 30), (58, 20), (34, 28), (16, 24)], c["hair"], OUTLINE, 2.8)
        p.arc([24, 8, 104, 28], 210, 330, c["hair_light"], 2.6)
        p.poly([(6, 26), (16, 38), (24, 42), (22, 28)], c["hair"], OUTLINE, 2.4)
        p.poly([(126, 26), (116, 38), (108, 42), (110, 28)], c["hair"], OUTLINE, 2.4)
    save_part(132, 44, hair_front, "bram/hair_front.png")

    def cap(p):
        p.poly([(4, 32), (16, 12), (50, 3), (96, 3), (130, 12), (142, 32), (104, 38), (42, 38)], c["cap"], OUTLINE, 3.2)
        p.poly([(4, 32), (66, 38), (142, 32), (138, 40), (68, 43), (8, 38)], c["cap_dark"], OUTLINE, 2.4)
        p.rect([58, 14, 78, 26], 4, c["brass"], OUTLINE, 2)
        p.arc([24, 10, 118, 32], 205, 320, "#7d95b8", 2.6)
    save_part(146, 44, cap, "bram/cap.png")

    def moustache(p):
        p.poly([(4, 12), (22, 4), (40, 10), (44, 18), (30, 22), (12, 20)], c["hair"], OUTLINE, 2.4)
        p.poly([(84, 12), (66, 4), (48, 10), (44, 18), (58, 22), (76, 20)], c["hair"], OUTLINE, 2.4)
    save_part(88, 26, moustache, "bram/moustache.png")

    def glasses(p):
        p.ell([4, 4, 46, 32], c["lens"], OUTLINE, 3)
        p.ell([68, 4, 110, 32], c["lens"], OUTLINE, 3)
        p.arc([10, 8, 28, 24], 200, 260, "#ffffff", 2.2)
        p.arc([74, 8, 92, 24], 200, 260, "#ffffff", 2.2)
        p.line([(46, 16), (68, 16)], OUTLINE, 2.8)
    save_part(114, 36, glasses, "bram/glasses.png")

    for variant in EYES:
        save_part(70, 28, lambda p, v=variant: draw_eyes(p, v, 70, 28, c["skin"], "#3d2c38"), f"bram/eyes_{variant}.png")
    for variant in BROWS:
        save_part(72, 16, lambda p, v=variant: draw_brows_scaled(p, v, 72), f"bram/brows_{variant}.png")
    for variant in MOUTHS:
        save_part(52, 26, lambda p, v=variant: draw_mouth(p, v, 52, 26), f"bram/mouth_{variant}.png")

    def upper_arm(p):
        p.rect([1, 3, 42, 25], 11, c["vest"], OUTLINE, 3)
        p.rect([32, 4, 41, 24], 4, c["shirt"], OUTLINE, 2.2)
        p.line([(10, 8), (28, 8)], c["vest_light"], 2)
    save_part(42, 28, upper_arm, "bram/upper_arm_near.png")

    def forearm(p):
        p.rect([1, 3, 36, 23], 9, c["shirt"], OUTLINE, 3)
        p.rect([28, 2, 40, 24], 4, c["vest_dark"], OUTLINE, 2.2)
    save_part(42, 26, forearm, "bram/forearm_near.png")

    for kind in ("relax", "point", "open"):
        def hand(p, k=kind):
            if k == "relax":
                p.rect([4, 6, 30, 23], 9, c["skin"], OUTLINE, 2.6)
                p.ell([2, 9, 14, 22], c["skin_shade"], OUTLINE, 2.2)
                p.arc([12, 11, 26, 20], 20, 110, c["skin_line"], 1.8)
            elif k == "point":
                p.rect([4, 7, 24, 22], 8, c["skin"], OUTLINE, 2.6)
                p.rect([18, 11, 33, 17], 3, c["skin"], OUTLINE, 2.2)
            else:
                for y in (6, 11, 16):
                    p.rect([12, y, 32, y + 6], 3, c["skin"], OUTLINE, 2)
                p.rect([4, 8, 20, 22], 7, c["skin"], OUTLINE, 2.4)
        save_part(34, 28, hand, f"bram/hand_near_{kind}.png")

    def far_upper(p):
        p.rect([2, 2, 28, 48], 10, c["vest_dark"], OUTLINE, 3)
        p.line([(8, 10), (8, 38)], c["vest"], 2)
    save_part(30, 48, far_upper, "bram/far_upper_arm.png")

    def far_fore(p):
        p.rect([2, 2, 26, 44], 9, c["shirt_shade"], OUTLINE, 3)
        p.rect([3, 34, 25, 44], 4, c["vest_dark"], OUTLINE, 2)
    save_part(28, 44, far_fore, "bram/far_forearm.png")

    def far_hand(p):
        p.rect([3, 4, 25, 22], 8, c["skin_shade"], OUTLINE, 2.4)
    save_part(28, 24, far_hand, "bram/far_hand.png")

    def thigh(p, col, seam):
        p.rect([1, 3, 50, 29], 12, col, OUTLINE, 3)
        p.line([(8, 16), (44, 16)], seam, 2)
    save_part(52, 32, lambda p: thigh(p, c["trousers"], c["trousers_dark"]), "bram/upper_leg_near.png")
    save_part(52, 32, lambda p: thigh(p, c["trousers_dark"], c["trousers"]), "bram/upper_leg_far.png")

    def shin(p, col, cuff):
        p.rect([1, 3, 44, 27], 11, col, OUTLINE, 3)
        p.rect([32, 2, 45, 28], 4, cuff, OUTLINE, 2.2)
    save_part(48, 30, lambda p: shin(p, c["trousers"], c["boot"]), "bram/lower_leg_near.png")
    save_part(48, 30, lambda p: shin(p, c["trousers_dark"], c["boot_dark"]), "bram/lower_leg_far.png")

    def foot(p, boot, sole):
        p.poly([(2, 5), (30, 2), (38, 8), (56, 11), (58, 22), (50, 27), (5, 27), (0, 15)], boot, OUTLINE, 3)
        p.poly([(3, 22), (50, 22), (56, 24), (49, 28), (5, 28)], sole, OUTLINE, 2)
        p.line([(10, 10), (24, 12)], "#b18a70", 2)
    save_part(60, 30, lambda p: foot(p, c["boot"], c["boot_dark"]), "bram/foot_near.png")
    save_part(60, 30, lambda p: foot(p, c["boot_dark"], c["boot"]), "bram/foot_far.png")


def draw_brows_scaled(pen, variant, w):
    col = OUTLINE
    if variant == "neutral":
        pen.line([(10, 9), (30, 8)], col, 3.2)
        pen.line([(42, 8), (62, 9)], col, 3.2)
    elif variant == "up":
        pen.line([(10, 11), (24, 4), (32, 6)], col, 3.2)
        pen.line([(40, 6), (48, 4), (62, 11)], col, 3.2)
    elif variant == "down":
        pen.line([(10, 6), (24, 10), (32, 11)], col, 3.4)
        pen.line([(40, 11), (48, 10), (62, 6)], col, 3.4)
    elif variant == "worried":
        pen.line([(10, 13), (22, 8), (32, 5)], col, 3.2)
        pen.line([(40, 5), (50, 8), (62, 13)], col, 3.2)


def parts_for(name, spec):
    """Build persistent part definitions for one character."""
    outline = spec["outline"]
    parts = {}

    def add(pid, role, art, w, h, pivot, at, layer, parent=None, variants=None, default=None, rig=None, attachments=None, extra=None):
        entry = {
            "role": role,
            "art": f"../art/{name}/{art}",
            "pivot": pivot,
            "at": at,
            "layer": layer,
        }
        if parent is not None:
            entry["parent"] = parent
        if rig is not None:
            entry["rig"] = rig
        if variants:
            entry["variants"] = {k: f"../art/{name}/{v}" for k, v in variants.items()}
            entry["default"] = default or next(iter(variants))
        if attachments:
            entry["attachments"] = attachments
        if extra:
            entry.update(extra)
        parts[pid] = entry

    if name == "pip":
        add("shadow", "effect", "shadow.png", 150, 24, [75, 12], [0, 114], 0)
        add("far_thigh", "upper_leg_far", "upper_leg_far.png", 68, 30, [8, 15], [10, 0], 12, attachments={"knee": [26, 15]})
        add("far_shin", "lower_leg_far", "lower_leg_far.png", 62, 28, [8, 14], [0, 0], 11)
        add("far_foot", "foot_far", "foot_far.png", 58, 28, [16, 8], [0, 0], 10)
        add("far_upper_arm", "upper_arm_far", "far_upper_arm.png", 28, 54, [14, 8], [-30, -78], 15)
        add("far_forearm", "forearm_far", "far_forearm.png", 26, 52, [13, 6], [-30, -32], 14)
        add("far_hand", "hand_far", "far_hand.png", 28, 26, [12, 6], [-30, 14], 13)
        add("upper_leg_near", "upper_leg_near", "upper_leg_near.png", 68, 30, [8, 15], [-10, 0], 16, attachments={"knee": [26, 15]})
        add("lower_leg_near", "lower_leg_near", "lower_leg_near.png", 62, 28, [8, 14], [0, 0], 17)
        add("foot_near", "foot_near", "foot_near.png", 58, 28, [16, 8], [0, 0], 18, attachments={"sole": [30, 24]})
        add("torso", "torso", "torso.png", 110, 150, [55, 95], [0, -5], 20, attachments={"chest": [55, 60], "back": [20, 70]})
        add("clothing", "clothing", "clothing.png", 110, 150, [55, 95], [0, -5], 22)
        add("scarf", "accessory", "scarf.png", 76, 34, [38, 8], [0, -92], 29)
        add("head", "head", "head.png", 112, 108, [56, 98], [0, -92], 30, attachments={"top": [56, 2], "chin": [56, 102]})
        add("hair_back", "hair_back", "hair_back.png", 120, 100, [60, 80], [0, -115], 5)
        add("eyes", "eyes", "eyes_open.png", 58, 28, [29, 14], [0, -150], 31, variants={v: f"eyes_{v}.png" for v in EYES}, default="open")
        add("brows", "brows", "brows_neutral.png", 62, 16, [31, 8], [0, -165], 32, variants={v: f"brows_{v}.png" for v in BROWS}, default="neutral")
        add("mouth", "mouth", "mouth_flat.png", 46, 26, [23, 13], [0, -126], 33, variants={v: f"mouth_{v}.png" for v in MOUTHS}, default="flat")
        add("hair_front", "hair_front", "hair_front.png", 118, 44, [59, 30], [0, -178], 35)
        add("cap", "accessory", "cap.png", 118, 44, [59, 34], [0, -170], 36, attachments={"brim": [18, 36]})
        add("upper_arm_near", "upper_arm_near", "upper_arm_near.png", 46, 26, [8, 13], [-26, -76], 42)
        add("forearm_near", "forearm_near", "forearm_near.png", 46, 24, [8, 12], [0, 0], 41)
        add("hand_near", "hand_near", "hand_near_relax.png", 34, 28, [7, 14], [0, 0], 40,
            variants={"relax": "hand_near_relax.png", "point": "hand_near_point.png", "open": "hand_near_open.png"}, default="relax",
            attachments={"grip": [22, 14], "tip": [31, 14]})
        skeleton = {
            "chains": [
                {"root": [-10, 0], "lengths": [50, 48], "target": "foot", "elbow": "kNear", "wrist": "aNear", "stretch": 1.06, "bend": 1, "space": [{"id": "pip"}]},
                {"root": [10, 0], "lengths": [50, 48], "target": "farFoot", "elbow": "kFar", "wrist": "aFar", "stretch": 1.06, "bend": 1, "space": [{"id": "pip"}]},
                {"root": [-26, -76], "lengths": [38, 38], "target": "reach", "elbow": "elbow", "wrist": "wrist", "stretch": 1.10, "bend": -1},
            ],
            "nodes": [
                {"id": "pip", "pivot": [0, 0], "children": [
                    {"id": "shadow"},
                    {"id": "far_thigh", "aim": "kFar", "length": 50},
                    {"id": "far_shin", "origin": "kFar", "aim": "aFar", "length": 48},
                    {"id": "far_foot", "origin": "aFar"},
                    {"id": "upper_leg_near", "aim": "kNear", "length": 50},
                    {"id": "lower_leg_near", "origin": "kNear", "aim": "aNear", "length": 48},
                    {"id": "foot_near", "origin": "aNear"},
                    {"id": "far_upper_arm", "children": [
                        {"id": "far_forearm", "children": [{"id": "far_hand"}]}
                    ]},
                    {"id": "torso", "children": [
                        {"id": "clothing"},
                        {"id": "scarf"},
                        {"id": "head", "children": [
                            {"id": "hair_back"},
                            {"id": "eyes"},
                            {"id": "brows"},
                            {"id": "mouth"},
                            {"id": "hair_front"},
                            {"id": "cap"},
                        ]},
                    ]},
                    {"id": "upper_arm_near", "aim": "elbow", "length": 38},
                    {"id": "forearm_near", "origin": "elbow", "aim": "wrist", "length": 38},
                    {"id": "hand_near", "origin": "wrist"},
                ]}
            ],
        }
        expressions = {
            "neutral": {"eyes": "open", "brows": "neutral", "mouth": "flat"},
            "happy": {"eyes": "happy", "brows": "up", "mouth": "smile"},
            "surprised": {"eyes": "wide", "brows": "up", "mouth": "oh"},
            "sad": {"eyes": "open", "brows": "worried", "mouth": "frown"},
            "thinking": {"eyes": "open", "brows": "down", "mouth": "small"},
            "talk": {"eyes": "open", "brows": "neutral", "mouth": "teeth"},
            "blink": {"eyes": "blink", "brows": "neutral", "mouth": "flat"},
        }
        constraints = {
            "rotation_limits": {"head": [-24, 24], "torso": [-10, 12], "far_upper_arm": [-70, 70], "far_forearm": [-65, 65]},
            "max_stretch": 1.10,
        }
        props = {
            "canvas": {"width": 220, "height": 420},
            "proportions": {"height": 305, "head_ratio": 0.35, "shoulder_width": 52, "leg_length": 98},
            "identity": {"palette": {"coat": "#22717c", "scarf": "#e6a83d", "cap": "#cb4d4d", "trousers": "#403b60"}, "features": ["red cap with brass lamp badge", "mustard scarf", "split teal coat", "auburn bob"]},
            "clothing": {"coat": "torso+clothing", "trousers": "upper_leg+lower_leg", "boots": "foot"},
            "accessories": {"cap": "cap", "scarf": "scarf"},
            "required_expressions": ["neutral", "happy", "surprised", "sad"],
            "visemes": ["flat", "teeth", "small", "open", "oh", "tiny", "bit", "grin"],
        }
        rig = skeleton
    else:
        add("shadow", "effect", "shadow.png", 170, 26, [85, 13], [0, 104], 0)
        add("far_thigh", "upper_leg_far", "upper_leg_far.png", 52, 32, [8, 16], [16, 0], 12)
        add("far_shin", "lower_leg_far", "lower_leg_far.png", 48, 30, [8, 15], [0, 0], 11)
        add("far_foot", "foot_far", "foot_far.png", 60, 30, [18, 9], [0, 0], 10)
        add("far_upper_arm", "upper_arm_far", "far_upper_arm.png", 30, 48, [15, 8], [-50, -58], 15)
        add("far_forearm", "forearm_far", "far_forearm.png", 28, 44, [14, 6], [-50, -18], 14)
        add("far_hand", "hand_far", "far_hand.png", 28, 24, [12, 6], [-50, 24], 13)
        add("upper_leg_near", "upper_leg_near", "upper_leg_near.png", 52, 32, [8, 16], [-16, 0], 16)
        add("lower_leg_near", "lower_leg_near", "lower_leg_near.png", 48, 30, [8, 15], [0, 0], 17)
        add("foot_near", "foot_near", "foot_near.png", 60, 30, [18, 9], [0, 0], 18, attachments={"sole": [32, 24]})
        add("torso", "torso", "torso.png", 140, 130, [70, 80], [0, 0], 20, attachments={"chest": [70, 56]})
        add("clothing", "clothing", "clothing.png", 140, 130, [70, 80], [0, 0], 22)
        add("head", "head", "head.png", 130, 120, [65, 108], [0, -72], 30, attachments={"top": [65, 2], "chin": [65, 112]})
        add("hair_back", "hair_back", "hair_back.png", 136, 80, [68, 60], [0, -120], 5)
        add("eyes", "eyes", "eyes_open.png", 70, 28, [35, 14], [0, -128], 31, variants={v: f"eyes_{v}.png" for v in EYES}, default="open")
        add("brows", "brows", "brows_neutral.png", 72, 16, [36, 8], [0, -145], 32, variants={v: f"brows_{v}.png" for v in BROWS}, default="neutral")
        add("mouth", "mouth", "mouth_flat.png", 52, 26, [26, 13], [0, -100], 33, variants={v: f"mouth_{v}.png" for v in MOUTHS}, default="flat")
        add("moustache", "accessory", "moustache.png", 88, 26, [44, 12], [0, -110], 34)
        add("glasses", "accessory", "glasses.png", 114, 36, [57, 18], [0, -128], 33.5)
        add("hair_front", "hair_front", "hair_front.png", 132, 44, [66, 30], [0, -165], 35)
        add("cap", "accessory", "cap.png", 146, 44, [73, 34], [0, -162], 36, attachments={"brim": [20, 36]})
        add("upper_arm_near", "upper_arm_near", "upper_arm_near.png", 42, 28, [8, 14], [-48, -58], 42)
        add("forearm_near", "forearm_near", "forearm_near.png", 42, 26, [8, 13], [0, 0], 41)
        add("hand_near", "hand_near", "hand_near_relax.png", 34, 28, [7, 14], [0, 0], 40,
            variants={"relax": "hand_near_relax.png", "point": "hand_near_point.png", "open": "hand_near_open.png"}, default="relax",
            attachments={"grip": [22, 14], "tip": [31, 14]})
        skeleton = {
            "chains": [
                {"root": [-16, 0], "lengths": [34, 34], "target": "foot", "elbow": "kNear", "wrist": "aNear", "stretch": 1.06, "bend": 1, "space": [{"id": "bram"}]},
                {"root": [16, 0], "lengths": [34, 34], "target": "farFoot", "elbow": "kFar", "wrist": "aFar", "stretch": 1.06, "bend": 1, "space": [{"id": "bram"}]},
                {"root": [-48, -58], "lengths": [32, 30], "target": "reach", "elbow": "elbow", "wrist": "wrist", "stretch": 1.08, "bend": -1},
            ],
            "nodes": [
                {"id": "bram", "pivot": [0, 0], "children": [
                    {"id": "shadow"},
                    {"id": "far_thigh", "aim": "kFar", "length": 34},
                    {"id": "far_shin", "origin": "kFar", "aim": "aFar", "length": 34},
                    {"id": "far_foot", "origin": "aFar"},
                    {"id": "upper_leg_near", "aim": "kNear", "length": 34},
                    {"id": "lower_leg_near", "origin": "kNear", "aim": "aNear", "length": 34},
                    {"id": "foot_near", "origin": "aNear"},
                    {"id": "far_upper_arm", "children": [
                        {"id": "far_forearm", "children": [{"id": "far_hand"}]}
                    ]},
                    {"id": "torso", "children": [
                        {"id": "clothing"},
                        {"id": "head", "children": [
                            {"id": "hair_back"},
                            {"id": "eyes"},
                            {"id": "brows"},
                            {"id": "mouth"},
                            {"id": "moustache"},
                            {"id": "glasses"},
                            {"id": "hair_front"},
                            {"id": "cap"},
                        ]},
                    ]},
                    {"id": "upper_arm_near", "aim": "elbow", "length": 32},
                    {"id": "forearm_near", "origin": "elbow", "aim": "wrist", "length": 30},
                    {"id": "hand_near", "origin": "wrist"},
                ]}
            ],
        }
        expressions = {
            "neutral": {"eyes": "open", "brows": "neutral", "mouth": "flat"},
            "happy": {"eyes": "happy", "brows": "up", "mouth": "grin"},
            "surprised": {"eyes": "wide", "brows": "up", "mouth": "gasp"},
            "sad": {"eyes": "open", "brows": "worried", "mouth": "frown"},
            "thinking": {"eyes": "open", "brows": "down", "mouth": "small"},
            "talk": {"eyes": "open", "brows": "neutral", "mouth": "teeth"},
            "blink": {"eyes": "blink", "brows": "neutral", "mouth": "flat"},
        }
        constraints = {
            "rotation_limits": {"head": [-22, 22], "torso": [-9, 11], "far_upper_arm": [-65, 65], "far_forearm": [-60, 60]},
            "max_stretch": 1.08,
        }
        props = {
            "canvas": {"width": 240, "height": 320},
            "proportions": {"height": 268, "head_ratio": 0.45, "shoulder_width": 78, "leg_length": 66},
            "identity": {"palette": {"vest": "#d97736", "cap": "#4b5f7d", "trousers": "#435f4d", "glasses": "#c7edf1"}, "features": ["round spectacles", "grey moustache", "orange vest", "flat blue cap"]},
            "clothing": {"vest": "torso+clothing", "shirt": "torso", "trousers": "upper_leg+lower_leg", "boots": "foot"},
            "accessories": {"glasses": "glasses", "moustache": "moustache", "cap": "cap"},
            "required_expressions": ["neutral", "happy", "surprised", "sad"],
            "visemes": ["flat", "teeth", "small", "open", "oh", "tiny", "bit", "grin"],
        }
        rig = skeleton
    return parts, rig, expressions, constraints, props


def write_character(name, display, tagline, parts, rig, expressions, constraints, props, version="1.0.0"):
    data = {
        "format": "video-studio/custom-character/1",
        "id": name,
        "name": display,
        "version": version,
        "description": tagline,
        "canvas": props["canvas"],
        "proportions": props["proportions"],
        "identity": props["identity"],
        "reuse": {"share_across_episodes": True, "scope": "project-and-episodes"},
        "rig": rig,
        "parts": parts,
        "expressions": expressions,
        "required_expressions": props["required_expressions"],
        "visemes": props["visemes"],
        "attachments": {
            "hand_near.grip": {"node": "hand_near", "point": [22, 14]},
            "head.top": {"node": "head", "point": [56, 2] if name == "pip" else [65, 2]},
            "torso.chest": {"node": "torso", "point": [55, 60] if name == "pip" else [70, 56]},
        },
        "clothing": props["clothing"],
        "accessories": props["accessories"],
        "constraints": constraints,
    }
    children = {pid: [] for pid in parts}
    roots = []
    for pid, part in parts.items():
        parent = part.get("parent")
        (children[parent] if parent in parts else roots).append(pid)
    order = []

    def visit(pid):
        order.append(pid)
        for child in sorted(children[pid], key=lambda key: (parts[key].get("layer", 50), key)):
            visit(child)

    for pid in sorted(roots, key=lambda key: (parts[key].get("layer", 50), key)):
        visit(pid)
    data["layer_order"] = order
    out = ROOT / "characters" / f"{name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1) + "\n")
    print("wrote", out)


def main():
    make_pip_art()
    make_bram_art()
    for name, display, tag in (
        ("pip", "Pip the Lamplighter", "Tall lamplighter in a teal coat and red cap."),
        ("bram", "Bram the Clockmaker", "Round clockmaker with spectacles and a flat cap."),
    ):
        parts, rig, expressions, constraints, props = parts_for(name, PIP if name == "pip" else BRAM)
        write_character(name, display, tag, parts, rig, expressions, constraints, props)


if __name__ == "__main__":
    main()
