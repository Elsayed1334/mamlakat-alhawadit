#!/usr/bin/env python3
"""مولّد رسومات برمجي (PIL) — بديل لمولّد الصور المحدود بـ١٠/يوم.
أسلوب موحّد: أشكال مسطّحة، خطوط سميكة، ألوان دافية، بلا أي نص.
الاستخدام:
  python3 .gen/artgen.py <slug>            # ٥ صور للحدوتة
  python3 .gen/artgen.py --batch b118      # كل حدوتة في الدفعة
الصور تتحفظ في /downloads/mk-<slug>-<n>.png بنفس أسماء خط الإنتاج.
"""
import json, os, re, sys, math, random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1440
OUT = "/downloads"

# ---------- palette ----------
INK = (58, 42, 34)
CREAM = (247, 236, 214)
WALL = (238, 222, 196)
WALL2 = (226, 205, 176)
FLOOR = (198, 138, 96)
FLOOR2 = (176, 118, 80)
SKY = (186, 220, 232)
SKY2 = (214, 236, 242)
GRASS = (146, 178, 110)
GRASS2 = (128, 160, 96)
WOOD = (176, 126, 84)
WOOD2 = (150, 102, 66)
TERRA = (198, 96, 72)
TEAL = (78, 148, 146)
SUN = (250, 206, 120)
SKIN = [(226, 176, 138), (206, 152, 112), (176, 124, 88)]
HAIR = [(52, 38, 32), (74, 50, 38), (38, 30, 28)]
SHIRTS = [(214, 96, 84), (86, 138, 176), (232, 176, 92), (120, 156, 108), (168, 122, 168), (236, 236, 230)]


def new_canvas():
    im = Image.new("RGB", (W, H), CREAM)
    return im


def rr(d, box, r, fill, outline=INK, w=6):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)


def ellipse(d, box, fill, outline=INK, w=6):
    d.ellipse(box, fill=fill, outline=outline, width=w)


def poly(d, pts, fill, outline=INK, w=6):
    d.polygon(pts, fill=fill, outline=outline, width=w)


# ---------- backgrounds ----------
def bg_indoor(d, warm=True):
    d.rectangle([0, 0, W, H], fill=WALL)
    d.rectangle([0, int(H * 0.62), W, H], fill=FLOOR)
    d.rectangle([0, int(H * 0.62) - 14, W, int(H * 0.62) + 6], fill=WOOD2, outline=INK, width=5)
    # wall stripe
    d.rectangle([0, int(H * 0.30), W, int(H * 0.315)], fill=WALL2)


def bg_outdoor(d):
    d.rectangle([0, 0, W, int(H * 0.60)], fill=SKY)
    d.rectangle([0, int(H * 0.55), W, int(H * 0.63)], fill=SKY2)
    d.ellipse([W - 250, 90, W - 60, 280], fill=SUN, outline=(232, 186, 104), width=6)
    d.rectangle([0, int(H * 0.62), W, H], fill=GRASS)
    for i in range(6):
        x = 60 + i * 190
        d.arc([x, int(H * 0.63) - 26, x + 120, int(H * 0.63) + 60], 200, 340, fill=GRASS2, width=6)


def bg_room(d):
    bg_indoor(d)
    # window
    rr(d, [70, 190, 380, 520], 18, (206, 230, 238), INK, 8)
    d.line([225, 190, 225, 520], fill=INK, width=8)
    d.line([70, 355, 380, 355], fill=INK, width=8)
    # shelf
    rr(d, [700, 300, 1010, 330], 10, WOOD, INK, 6)
    for i, c in enumerate([TERRA, TEAL, (232, 176, 92)]):
        rr(d, [730 + i * 90, 230, 790 + i * 90, 300], 6, c, INK, 5)


def bg_kitchen(d):
    bg_indoor(d)
    rr(d, [60, 420, 520, 520], 12, (222, 208, 190), INK, 6)   # counter
    rr(d, [80, 330, 300, 430], 10, (208, 214, 208), INK, 6)   # sink
    rr(d, [700, 300, 1020, 620], 14, (214, 220, 216), INK, 7)  # fridge
    d.line([700, 470, 1020, 470], fill=INK, width=6)


def bg_school(d):
    bg_indoor(d)
    d.rectangle([0, 120, W, 520], fill=(120, 148, 120), outline=INK, width=8)  # board
    rr(d, [90, 560, 990, 640], 10, WOOD, INK, 6)


def bg_street(d):
    bg_outdoor(d)
    d.rectangle([0, int(H * 0.72), W, H], fill=(150, 148, 142))
    for i in range(5):
        x = 40 + i * 230
        d.rectangle([x, int(H * 0.42), x + 160, int(H * 0.70)], fill=(226, 210, 184), outline=INK, width=6)
        d.rectangle([x + 40, int(H * 0.50), x + 120, int(H * 0.58)], fill=(196, 224, 232), outline=INK, width=5)


def bg_park(d):
    bg_outdoor(d)
    # tree
    d.rectangle([120, int(H * 0.40), 180, int(H * 0.66)], fill=WOOD2, outline=INK, width=6)
    d.ellipse([20, int(H * 0.24), 290, int(H * 0.46)], fill=(120, 162, 96), outline=INK, width=7)
    d.ellipse([60, int(H * 0.16), 250, int(H * 0.34)], fill=(136, 176, 108), outline=INK, width=6)


def bg_bathroom(d):
    bg_indoor(d)
    rr(d, [80, 300, 420, 520], 16, (226, 236, 238), INK, 7)
    d.rectangle([80, 400, 420, 420], fill=INK)
    rr(d, [700, 340, 1000, 700], 12, (208, 224, 226), INK, 7)


def bg_market(d):
    bg_outdoor(d)
    for i in range(3):
        x = 60 + i * 330
        d.rectangle([x, int(H * 0.44), x + 280, int(H * 0.66)], fill=(228, 214, 188), outline=INK, width=7)
        for k in range(4):
            d.ellipse([x + 30 + k * 62, int(H * 0.56), x + 74 + k * 62, int(H * 0.60)],
                      fill=[TERRA, TEAL, (232, 176, 92), (150, 172, 120)][k], outline=INK, width=4)


BACKGROUNDS = {
    "room": bg_room, "kitchen": bg_kitchen, "school": bg_school, "street": bg_street,
    "park": bg_park, "bathroom": bg_bathroom, "market": bg_market, "home": bg_room,
}

# ---------- people ----------
def person(d, cx, ground, scale=1.0, kind="boy", shirt=SHIRTS[0], skin=None, hair=None, arm="down", hold=None):
    skin = skin or SKIN[0]
    hair = hair or HAIR[0]
    s = scale
    head_r = int(80 * s)
    head_y = ground - int(370 * s)
    body_top = head_y + head_r + int(10 * s)
    body_h = int(210 * s)
    body_w = int(160 * s)
    # shadow
    d.ellipse([cx - int(120 * s), ground - int(26 * s), cx + int(120 * s), ground + int(26 * s)],
              fill=(120, 104, 88))
    # shoes
    for dx in (-int(42 * s), int(42 * s)):
        rr(d, [cx + dx - int(34 * s), ground - int(26 * s), cx + dx + int(34 * s), ground + int(6 * s)],
           int(14 * s), (86, 66, 54), INK, max(3, int(4 * s)))
    # legs
    lw = int(52 * s)
    for dx in (-int(42 * s), int(42 * s)):
        rr(d, [cx + dx - lw // 2, ground - int(160 * s), cx + dx + lw // 2, ground - int(14 * s)],
           int(18 * s), (74, 86, 122), INK, max(4, int(5 * s)))
    # neck
    rr(d, [cx - int(24 * s), body_top - int(26 * s), cx + int(24 * s), body_top + int(6 * s)],
       int(10 * s), skin, INK, max(3, int(4 * s)))
    # body (tunic shape)
    poly(d, [(cx - body_w // 2, body_top + int(18 * s)), (cx + body_w // 2, body_top + int(18 * s)),
             (cx + body_w // 2 + int(10 * s), body_top + body_h), (cx - body_w // 2 - int(10 * s), body_top + body_h)],
         shirt)
    d.line([cx, body_top + int(26 * s), cx, body_top + body_h - int(10 * s)], fill=(0, 0, 0), width=max(2, int(3 * s)))
    # collar
    d.arc([cx - int(40 * s), body_top + int(6 * s), cx + int(40 * s), body_top + int(56 * s)], 200, 340,
          fill=INK, width=max(3, int(5 * s)))
    # arms
    aw = int(36 * s)
    if arm == "up":
        rr(d, [cx + body_w // 2 - int(6 * s), body_top - int(70 * s),
               cx + body_w // 2 + aw - int(6 * s), body_top + int(80 * s)], int(18 * s), shirt, INK, max(4, int(5 * s)))
        ellipse(d, [cx + body_w // 2 - int(6 * s), body_top - int(96 * s),
                    cx + body_w // 2 + aw - int(6 * s), body_top - int(46 * s)], skin, INK, max(3, int(4 * s)))
        rr(d, [cx - body_w // 2 - aw + int(6 * s), body_top + int(20 * s),
               cx - body_w // 2 + int(6 * s), body_top + int(170 * s)], int(18 * s), shirt, INK, max(4, int(5 * s)))
    else:
        rr(d, [cx - body_w // 2 - aw + int(10 * s), body_top + int(24 * s),
               cx - body_w // 2 + int(10 * s), body_top + int(180 * s)], int(18 * s), shirt, INK, max(4, int(5 * s)))
        ellipse(d, [cx - body_w // 2 - aw + int(10 * s), body_top + int(160 * s),
                    cx - body_w // 2 + int(10 * s), body_top + int(206 * s)], skin, INK, max(3, int(4 * s)))
        rr(d, [cx + body_w // 2 - int(10 * s), body_top + int(24 * s),
               cx + body_w // 2 + aw - int(10 * s), body_top + int(180 * s)], int(18 * s), shirt, INK, max(4, int(5 * s)))
        ellipse(d, [cx + body_w // 2 - int(10 * s), body_top + int(160 * s),
                    cx + body_w // 2 + aw - int(10 * s), body_top + int(206 * s)], skin, INK, max(3, int(4 * s)))
    # head
    ellipse(d, [cx - head_r, head_y - head_r, cx + head_r, head_y + head_r], skin, INK, max(5, int(6 * s)))
    # ears
    for dx in (-head_r, head_r):
        d.ellipse([cx + dx - int(12 * s), head_y - int(10 * s), cx + dx + int(12 * s), head_y + int(24 * s)],
                  fill=skin, outline=INK, width=max(3, int(4 * s)))
    # hair styles
    if kind in ("girl", "woman"):
        ellipse(d, [cx - head_r - int(14 * s), head_y - head_r - int(16 * s),
                    cx + head_r + int(14 * s), head_y + int(40 * s)], hair, INK, max(4, int(5 * s)))
        ellipse(d, [cx - head_r + int(6 * s), head_y - head_r + int(6 * s),
                    cx + head_r - int(6 * s), head_y + int(30 * s)], skin, None)
        d.arc([cx - head_r - int(16 * s), head_y - head_r - int(22 * s),
               cx + head_r + int(16 * s), head_y + int(10 * s)], 178, 362, fill=hair, width=int(30 * s))
        # ponytail
        ellipse(d, [cx + head_r - int(6 * s), head_y + int(10 * s), cx + head_r + int(46 * s), head_y + int(96 * s)],
                hair, INK, max(3, int(4 * s)))
    elif kind == "grandma":
        ellipse(d, [cx - head_r - int(6 * s), head_y - head_r - int(12 * s),
                    cx + head_r + int(6 * s), head_y + int(20 * s)], (232, 232, 232), INK, max(4, int(5 * s)))
    else:
        d.arc([cx - head_r - int(4 * s), head_y - head_r - int(12 * s),
               cx + head_r + int(4 * s), head_y + int(20 * s)], 182, 358, fill=hair, width=int(34 * s))
    # face
    ey = head_y - int(4 * s)
    for dx in (-int(28 * s), int(28 * s)):
        d.ellipse([cx + dx - int(13 * s), ey - int(15 * s), cx + dx + int(13 * s), ey + int(15 * s)],
                  fill=(255, 255, 255), outline=INK, width=max(3, int(4 * s)))
        d.ellipse([cx + dx - int(7 * s), ey - int(7 * s), cx + dx + int(7 * s), ey + int(7 * s)], fill=INK)
    # brows
    for dx in (-int(28 * s), int(28 * s)):
        d.arc([cx + dx - int(22 * s), ey - int(44 * s), cx + dx + int(22 * s), ey - int(8 * s)], 200, 340,
              fill=hair, width=max(3, int(5 * s)))
    # cheeks
    for dx in (-int(48 * s), int(48 * s)):
        d.ellipse([cx + dx - int(16 * s), head_y + int(24 * s), cx + dx + int(16 * s), head_y + int(44 * s)],
                  fill=(230, 158, 140))
    # smile
    d.arc([cx - int(34 * s), head_y + int(16 * s), cx + int(34 * s), head_y + int(66 * s)], 20, 160,
          fill=INK, width=max(4, int(6 * s)))
    return head_y


def baby(d, cx, ground, s=0.6):
    rr(d, [cx - int(70 * s), ground - int(150 * s), cx + int(70 * s), ground], int(40 * s),
       (240, 226, 200), INK, 5)
    ellipse(d, [cx - int(60 * s), ground - int(240 * s), cx + int(60 * s), ground - int(130 * s)],
            SKIN[0], INK, 5)


# ---------- props ----------
def p_table(d, cx, ground, s=1.0):
    rr(d, [cx - int(220 * s), ground - int(150 * s), cx + int(220 * s), ground - int(120 * s)], 10, WOOD, INK, 6)
    for dx in (-int(180 * s), int(180 * s)):
        rr(d, [cx + dx - int(14 * s), ground - int(130 * s), cx + dx + int(14 * s), ground], 6, WOOD2, INK, 5)


def p_chair(d, cx, ground, s=1.0):
    rr(d, [cx - int(90 * s), ground - int(260 * s), cx + int(90 * s), ground - int(210 * s)], 10, WOOD, INK, 6)
    rr(d, [cx - int(90 * s), ground - int(430 * s), cx + int(90 * s), ground - int(380 * s)], 10, WOOD, INK, 6)
    for dx in (-int(76 * s), int(76 * s)):
        rr(d, [cx + dx - int(10 * s), ground - int(210 * s), cx + dx + int(10 * s), ground], 5, WOOD2, INK, 4)
    rr(d, [cx - int(90 * s), ground - int(390 * s), cx - int(70 * s), ground - int(250 * s)], 5, WOOD2, INK, 4)
    rr(d, [cx + int(70 * s), ground - int(390 * s), cx + int(90 * s), ground - int(250 * s)], 5, WOOD2, INK, 4)


def p_bed(d, cx, ground, s=1.0):
    rr(d, [cx - int(300 * s), ground - int(230 * s), cx + int(300 * s), ground - int(60 * s)], 16,
       (206, 176, 196), INK, 7)
    rr(d, [cx - int(300 * s), ground - int(400 * s), cx - int(230 * s), ground - int(60 * s)], 14, WOOD, INK, 6)
    rr(d, [cx - int(250 * s), ground - int(280 * s), cx - int(60 * s), ground - int(190 * s)], 20,
       (250, 246, 238), INK, 5)


def p_cup(d, cx, cy, s=1.0, col=(236, 240, 240)):
    rr(d, [cx - int(46 * s), cy - int(60 * s), cx + int(46 * s), cy + int(60 * s)], int(10 * s), col, INK, 5)
    d.arc([cx + int(36 * s), cy - int(30 * s), cx + int(90 * s), cy + int(30 * s)], 270, 90, fill=INK, width=6)


def p_glass_water(d, cx, cy, s=1.0):
    rr(d, [cx - int(44 * s), cy - int(70 * s), cx + int(44 * s), cy + int(70 * s)], int(8 * s), (214, 234, 240), INK, 5)
    rr(d, [cx - int(36 * s), cy - int(10 * s), cx + int(36 * s), cy + int(62 * s)], int(6 * s), (110, 180, 214), INK, 4)


def p_book(d, cx, cy, s=1.0, col=TERRA):
    rr(d, [cx - int(90 * s), cy - int(60 * s), cx + int(90 * s), cy + int(60 * s)], int(8 * s), col, INK, 5)
    d.line([cx, cy - int(56 * s), cx, cy + int(56 * s)], fill=INK, width=5)


def p_ball(d, cx, cy, s=1.0, col=TERRA):
    ellipse(d, [cx - int(60 * s), cy - int(60 * s), cx + int(60 * s), cy + int(60 * s)], col, INK, 6)
    d.arc([cx - int(40 * s), cy - int(60 * s), cx + int(40 * s), cy + int(20 * s)], 200, 340, fill=INK, width=4)


def p_plate(d, cx, cy, s=1.0):
    ellipse(d, [cx - int(120 * s), cy - int(40 * s), cx + int(120 * s), cy + int(40 * s)], (240, 236, 226), INK, 6)
    ellipse(d, [cx - int(84 * s), cy - int(26 * s), cx + int(84 * s), cy + int(26 * s)], (250, 246, 236), INK, 4)


def p_fridge(d, cx, ground, s=1.0):
    rr(d, [cx - int(140 * s), ground - int(460 * s), cx + int(140 * s), ground], 14, (214, 220, 216), INK, 7)
    d.line([cx - int(140 * s), ground - int(300 * s), cx + int(140 * s), ground - int(300 * s)], fill=INK, width=6)


def p_sink(d, cx, ground, s=1.0):
    rr(d, [cx - int(200 * s), ground - int(220 * s), cx + int(200 * s), ground - int(120 * s)], 12,
       (216, 222, 218), INK, 6)
    rr(d, [cx - int(120 * s), ground - int(170 * s), cx + int(120 * s), ground - int(126 * s)], 8,
       (170, 196, 200), INK, 4)
    rr(d, [cx - int(10 * s), ground - int(330 * s), cx + int(10 * s), ground - int(215 * s)], 6, INK, INK, 4)


def p_tree(d, cx, ground, s=1.0):
    rr(d, [cx - int(30 * s), ground - int(300 * s), cx + int(30 * s), ground], 8, WOOD2, INK, 6)
    ellipse(d, [cx - int(150 * s), ground - int(560 * s), cx + int(150 * s), ground - int(240 * s)],
            (120, 162, 96), INK, 7)


def p_door(d, cx, ground, s=1.0):
    rr(d, [cx - int(130 * s), ground - int(520 * s), cx + int(130 * s), ground], 10, WOOD, INK, 7)
    ellipse(d, [cx + int(90 * s), ground - int(280 * s), cx + int(118 * s), ground - int(252 * s)], (232, 196, 110), INK, 4)


def p_bus(d, cx, ground, s=1.0):
    rr(d, [cx - int(420 * s), ground - int(520 * s), cx + int(420 * s), ground - int(120 * s)], 24,
       (216, 176, 88), INK, 8)
    for i in range(4):
        rr(d, [cx - int(360 * s) + i * int(190 * s), ground - int(470 * s),
               cx - int(260 * s) + i * int(190 * s), ground - int(330 * s)], 8, (198, 226, 234), INK, 5)
    for dx in (-int(260 * s), int(260 * s)):
        ellipse(d, [cx + dx - int(70 * s), ground - int(170 * s), cx + dx + int(70 * s), ground - int(30 * s)],
                (70, 66, 62), INK, 6)


def p_stairs(d, ground, s=1.0):
    for i in range(5):
        y = ground - int(90 * s) * (i + 1)
        d.rectangle([W - 420 + i * int(80 * s), y, W, y + int(90 * s)], fill=(214, 200, 180), outline=INK, width=5)


def p_window(d):
    rr(d, [70, 190, 380, 520], 18, (206, 230, 238), INK, 8)
    d.line([225, 190, 225, 520], fill=INK, width=8)
    d.line([70, 355, 380, 355], fill=INK, width=8)


def p_flower(d, cx, ground, s=1.0):
    d.line([cx, ground, cx, ground - int(140 * s)], fill=(96, 140, 84), width=int(10 * s))
    for a in range(5):
        ang = a * 72
        dx = int(math.cos(math.radians(ang)) * 34 * s)
        dy = int(math.sin(math.radians(ang)) * 34 * s)
        ellipse(d, [cx + dx - int(26 * s), ground - int(150 * s) + dy - int(26 * s),
                    cx + dx + int(26 * s), ground - int(150 * s) + dy + int(26 * s)], (232, 140, 130), INK, 4)


def p_towel(d, cx, cy, s=1.0):
    rr(d, [cx - int(70 * s), cy - int(110 * s), cx + int(70 * s), cy + int(110 * s)], 10,
       (196, 214, 220), INK, 5)
    d.line([cx - int(70 * s), cy + int(30 * s), cx + int(70 * s), cy + int(30 * s)], fill=INK, width=4)


def p_soap(d, cx, cy, s=1.0):
    rr(d, [cx - int(80 * s), cy - int(50 * s), cx + int(80 * s), cy + int(50 * s)], 18, (232, 214, 232), INK, 5)


PROPS = {
    "table": p_table, "chair": p_chair, "bed": p_bed, "cup": p_cup, "glass": p_glass_water,
    "book": p_book, "ball": p_ball, "plate": p_plate, "fridge": p_fridge, "sink": p_sink,
    "tree": p_tree, "door": p_door, "bus": p_bus, "stairs": p_stairs, "window": p_window,
    "flower": p_flower, "towel": p_towel, "soap": p_soap,
}

# ---------- scene mapping ----------
BG_KEYS = [
    ("kitchen", ["kitchen", "sink", "stove", "cup", "glass", "plate", "tea", "cook", "fridge", "food", "water"]),
    ("bathroom", ["bathroom", "wash", "soap", "tooth", "tap", "towel", "mirror"]),
    ("school", ["school", "class", "teacher", "desk", "notebook", "pencil", "board", "lesson", "homework"]),
    ("street", ["street", "road", "bus", "car", "cross", "market", "shop", "sidewalk", "traffic"]),
    ("park", ["park", "garden", "yard", "tree", "grass", "flower", "outdoor", "playground"]),
    ("room", ["bedroom", "room", "bed", "sofa", "home", "house", "shelf", "window", "toy"]),
]

PROP_KEYS = [
    ("table", ["table", "desk"]), ("chair", ["chair", "sit", "seat"]), ("bed", ["bed", "sleep", "pillow"]),
    ("cup", ["cup", "tea", "mug"]), ("glass", ["glass", "water", "drink", "juice"]), ("book", ["book", "notebook", "read"]),
    ("ball", ["ball", "play", "toy"]), ("plate", ["plate", "food", "eat", "meal"]), ("fridge", ["fridge"]),
    ("sink", ["sink", "wash", "tap"]), ("tree", ["tree", "garden"]), ("door", ["door", "knock", "enter"]),
    ("bus", ["bus", "car", "street"]), ("stairs", ["stairs", "steps"]), ("window", ["window", "sky"]),
    ("flower", ["flower", "garden", "plant"]), ("towel", ["towel", "dry"]), ("soap", ["soap", "wash"]),
]


def pick_background(text):
    t = text.lower()
    for name, keys in BG_KEYS:
        if any(k in t for k in keys):
            return name
    return "room"


def pick_props(text, limit=2):
    t = text.lower()
    out = []
    for name, keys in PROP_KEYS:
        if any(k in t for k in keys) and name not in out:
            out.append(name)
        if len(out) >= limit:
            break
    return out


def people_for(story, page_text, page_no):
    """شخصيات الصفحة: من نص الحدوتة (الأدوار) + نص الصفحة."""
    chars = story.get("chars", "").lower()
    t = page_text.lower()
    kinds = []
    kid = "girl" if "girl" in chars else "boy"
    kinds.append(kid)
    if any(k in t for k in ["mother", "mum", "mom", "mama"]):
        kinds.append("woman")
    elif any(k in t for k in ["father", "dad", "baba", "man"]):
        kinds.append("man")
    elif any(k in t for k in ["teacher"]):
        kinds.append("woman")
    elif any(k in t for k in ["grandmother", "grandma"]):
        kinds.append("grandma")
    elif any(k in t for k in ["friend", "brother", "sister", "boy", "girl", "children"]):
        kinds.append("boy" if kid == "girl" else "girl")
    if page_no == 5:
        kinds = [kid]
    return kinds


def draw_scene(story, page, page_no):
    im = new_canvas()
    d = ImageDraw.Draw(im)
    scene = page.get("p", "") + " " + story.get("chars", "")
    bg = pick_background(scene)
    BACKGROUNDS.get(bg, bg_room)(d)
    ground = int(H * 0.86)

    # props behind people
    props = pick_props(scene, 2)
    for i, name in enumerate(props[:1]):
        fn = PROPS[name]
        try:
            if name in ("table", "chair", "bed", "fridge", "sink", "tree", "bus", "stairs"):
                fn(d, W - 300, ground, 0.9)
            elif name == "door":
                fn(d, 900, ground, 0.9)
            elif name == "window":
                fn(d)
            else:
                fn(d, 300, ground - 420, 0.9)
        except Exception:
            pass

    kinds = people_for(story, page.get("p", ""), page_no)
    shirt = story.get("color") or "#c66"
    def hex2rgb(h):
        h = h.lstrip("#")
        try:
            return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
        except Exception:
            return SHIRTS[0]
    col = hex2rgb(shirt)
    xs = [430] if len(kinds) == 1 else [360, 700]
    for k, x in zip(kinds, xs):
        sc = 1.0 if k in ("boy", "girl") else 1.12
        person(d, x, ground, sc, k, shirt=col if k in ("boy", "girl") else SHIRTS[5])

    # prop in front
    if len(props) > 1:
        name = props[1]
        try:
            if name in ("cup", "glass", "book", "ball", "plate", "soap", "towel", "flower"):
                PROPS[name](d, 250, ground - 330, 1.0)
        except Exception:
            pass

    # paper grain + warm veil
    veil = Image.new("RGBA", (W, H), (255, 246, 228, 24))
    im = Image.alpha_composite(im.convert("RGBA"), veil).convert("RGB")
    random.seed(hash(story['id'] + str(page_no)) & 0xffff)
    noise = Image.effect_noise((W, H), 18).convert("L").resize((W, H))
    grain = Image.merge("RGB", (noise, noise, noise)).convert("RGB")
    im = Image.blend(im, grain, 0.06)
    return im


def gen_story(story, outdir=OUT):
    paths = []
    for i, pg in enumerate(story["pages"], 1):
        im = draw_scene(story, pg, i)
        p = os.path.join(outdir, f"mk-{story['id']}-{i}.png")
        im.save(p)
        paths.append(p)
    return paths


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    if sys.argv[1] == "--batch":
        batch = json.load(open(f"/downloads/mamlakat/.gen/{sys.argv[2]}.json"))
        n = 0
        for s in batch:
            gen_story(s)
            n += 1
        print("stories", n)
        return
    slug = sys.argv[1]
    for f in os.listdir("/downloads/mamlakat/.gen"):
        if f.startswith("b") and f.endswith(".json"):
            try:
                b = json.load(open(f"/downloads/mamlakat/.gen/{f}"))
            except Exception:
                continue
            if not isinstance(b, list):
                continue
            for s in b:
                if isinstance(s, dict) and s.get("id") == slug:
                    print(gen_story(s))
                    return
    print("not found")


if __name__ == "__main__":
    main()
