#!/usr/bin/env python3
"""artlib v2 — مكتبة رسومات أصولية بخطوط سميكة وتلوين مسطّح (بلا سقف صور).
كل الأشكال برمجية بـPIL: شخصيات بنِسَب أطفال، تعبيرات، أوضاع، خلفيات متعددة الطبقات، عناصر.
الاستخدام:
  python3 .gen/artlib.py <slug> [<slug> ...]     # ٥ صور لكل حدوتة في /downloads/mk-<slug>-<n>.png
  python3 .gen/artlib.py --test                  # ٣ نماذج اختبار في /downloads/lib-test-*.png
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1440
INK = (29, 19, 16)
INK_SOFT = (83, 60, 45)

SKIN = {"light": (226, 178, 138), "mid": (198, 146, 104), "tan": (172, 118, 80)}
SKIN_SH = {"light": (198, 150, 112), "mid": (170, 120, 82), "tan": (144, 94, 62)}
HAIR = {"black": (36, 26, 22), "brown": (86, 52, 34), "gray": (198, 190, 178)}

# لوحة مستخرجة من صور الموقع القديمة (img/quiet-test/1.webp): رملي/طيني/كحلي
PAL = {
    "cream": (238, 204, 148), "wall": (234, 197, 136), "wall2": (216, 176, 118),
    "floor": (196, 148, 100), "floor2": (172, 124, 82), "wood": (148, 77, 25),
    "wood2": (83, 60, 45), "terra": (191, 106, 45), "teal": (86, 110, 100),
    "blue": (41, 58, 86), "yellow": (232, 161, 92), "green": (110, 122, 74),
    "purple": (122, 90, 110), "pink": (200, 122, 100), "sky": (150, 172, 176),
    "sky2": (178, 196, 192), "grass": (128, 138, 82), "grass2": (104, 116, 68),
    "gray": (166, 152, 134), "white": (246, 226, 190), "sun": (232, 161, 92),
}


def shade(c, f=0.86):
    return tuple(max(0, min(255, int(v * f))) for v in c)


# ---------- geometry helpers ----------
def capsule(d, p0, p1, w0, w1, fill, outline=INK, ow=7):
    """شكل سميك بين نقطتين (ذراع/رجل) مع تحديد."""
    x0, y0 = p0; x1, y1 = p1
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)
    pts = [(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
           (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)]
    d.polygon(pts, fill=fill, outline=outline, width=ow)
    d.ellipse([x0 - w0 / 2, y0 - w0 / 2, x0 + w0 / 2, y0 + w0 / 2], fill=fill, outline=outline, width=ow)
    d.ellipse([x1 - w1 / 2, y1 - w1 / 2, x1 + w1 / 2, y1 + w1 / 2], fill=fill, outline=outline, width=ow)


def wobble(pts, amp=1.6, seed=None):
    r = random.Random(seed if seed is not None else 7)
    out = []
    for x, y in pts:
        out.append((x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)))
    return out


def blob(d, pts, fill, outline=INK, ow=8, smooth=True):
    if smooth:
        pts = catmull(pts)
    if outline is not None:
        d.polygon(wobble(pts, 1.8, int(pts[0][0]) + int(pts[0][1])), fill=fill, outline=outline, width=ow)
    else:
        d.polygon(pts, fill=fill)


def catmull(pts, steps=8):
    if len(pts) < 4:
        return pts
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        for s in range(steps):
            t = s / steps
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t ** 3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def ellipse_sh(d, box, fill, outline=INK, ow=8, shade_side="left"):
    d.ellipse(box, fill=fill, outline=outline, width=ow)
    x0, y0, x1, y1 = box
    if shade_side:
        w = (x1 - x0)
        d.arc([x0 + w * 0.10, y0 + w * 0.18, x1 - w * 0.34, y1 - (y1 - y0) * 0.24], 120, 250,
              fill=shade(fill, 0.9), width=max(3, int(ow * 0.8)))


# ---------- character ----------
def person(d, cx, ground, h=520, kind="boy", shirt=PAL["blue"], pants=(74, 86, 122),
           skin="mid", hair="black", pose="stand", expr="smile", look=0):
    """طفل/شخصية بنسب واقعية: h = طول الجسم الكلي."""
    sk = SKIN[skin]; sks = SKIN_SH[skin]; hr = HAIR[hair]
    head_h = h * 0.21
    head_w = head_h * 0.86
    head_cy = ground - h + head_h * 0.5
    neck_y = head_cy + head_h * 0.44
    shoulder_y = neck_y + h * 0.045
    hip_y = ground - h * 0.40
    body_w = h * 0.215
    lw = h * 0.075          # leg width
    aw = h * 0.058          # arm width

    # ground shadow
    d.ellipse([cx - h * 0.20, ground - h * 0.035, cx + h * 0.20, ground + h * 0.030],
              fill=(146, 126, 106))

    # legs
    if pose == "walk":
        l1 = ((cx - body_w * 0.22, hip_y), (cx - body_w * 0.42, ground - h * 0.03))
        l2 = ((cx + body_w * 0.22, hip_y), (cx + body_w * 0.50, ground - h * 0.02))
    elif pose == "sit":
        l1 = ((cx - body_w * 0.20, hip_y), (cx - body_w * 0.62, hip_y + h * 0.16))
        l2 = ((cx + body_w * 0.20, hip_y), (cx + body_w * 0.62, hip_y + h * 0.16))
    else:
        l1 = ((cx - body_w * 0.20, hip_y), (cx - body_w * 0.24, ground - h * 0.03))
        l2 = ((cx + body_w * 0.20, hip_y), (cx + body_w * 0.24, ground - h * 0.03))
    for a, b in (l1, l2):
        capsule(d, a, b, lw, lw * 0.9, pants)
    # shoes
    for a, b in (l1, l2):
        ex, ey = b
        d.rounded_rectangle([ex - lw * 0.85, ey - lw * 0.35, ex + lw * 0.95, ey + lw * 0.55],
                            radius=int(lw * 0.35), fill=(92, 66, 52), outline=INK, width=6)

    # arms (drawn behind the torso so the shoulder cap is hidden)
    sh_x, sh_y = body_w * 0.40, shoulder_y + h * 0.035
    if pose == "point":
        a1 = ((cx - sh_x, sh_y), (cx - body_w * 1.02, hip_y + h * 0.04))
        a2 = ((cx + sh_x, sh_y), (cx + body_w * 1.32, shoulder_y - h * 0.04))
    elif pose == "up":
        a1 = ((cx - sh_x, sh_y), (cx - body_w * 1.00, hip_y + h * 0.04))
        a2 = ((cx + sh_x, sh_y), (cx + body_w * 0.80, shoulder_y - h * 0.24))
    elif pose == "hold":
        a1 = ((cx - sh_x, sh_y), (cx - body_w * 0.42, hip_y - h * 0.04))
        a2 = ((cx + sh_x, sh_y), (cx + body_w * 0.42, hip_y - h * 0.04))
    else:
        a1 = ((cx - sh_x, sh_y), (cx - body_w * 0.88, hip_y + h * 0.05))
        a2 = ((cx + sh_x, sh_y), (cx + body_w * 0.88, hip_y + h * 0.05))
    for a, b in (a1, a2):
        capsule(d, a, b, aw * 1.05, aw * 0.80, shirt, outline=INK, ow=6)
        # cuff
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = max(1.0, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / L, dy / L
        px, py = -uy, ux
        cxp, cyp = b[0] - ux * aw * 0.55, b[1] - uy * aw * 0.55
        d.line([(cxp + px * aw * 0.55, cyp + py * aw * 0.55), (cxp - px * aw * 0.55, cyp - py * aw * 0.55)],
               fill=INK, width=5)
        # hand (small mitten)
        d.ellipse([b[0] - aw * 0.46, b[1] - aw * 0.42, b[0] + aw * 0.46, b[1] + aw * 0.50],
                  fill=sk, outline=INK, width=5)

    # torso (tunic/dress)
    if kind in ("girl", "woman"):
        top = [(cx - body_w * 0.52, shoulder_y), (cx + body_w * 0.52, shoulder_y),
               (cx + body_w * 0.62, hip_y + h * 0.06), (cx - body_w * 0.62, hip_y + h * 0.06)]
    else:
        top = [(cx - body_w * 0.55, shoulder_y), (cx + body_w * 0.55, shoulder_y),
               (cx + body_w * 0.50, hip_y + h * 0.02), (cx - body_w * 0.50, hip_y + h * 0.02)]
    blob(d, top, shirt)
    # hem line + buttons
    d.line([(cx - body_w * 0.56, hip_y + h * 0.035), (cx + body_w * 0.56, hip_y + h * 0.035)],
           fill=shade(shirt, 0.78), width=5)
    if kind in ("man", "boy"):
        for k in range(3):
            d.ellipse([cx - h * 0.006, shoulder_y + h * 0.045 + k * h * 0.035,
                       cx + h * 0.006, shoulder_y + h * 0.057 + k * h * 0.035],
                      fill=shade(shirt, 0.7))
    # shading on torso
    d.line([(cx + body_w * 0.22, shoulder_y + h * 0.02), (cx + body_w * 0.30, hip_y)],
           fill=shade(shirt, 0.9), width=6)
    # collar
    d.arc([cx - body_w * 0.26, shoulder_y - h * 0.012, cx + body_w * 0.26, shoulder_y + h * 0.075],
          200, 340, fill=INK, width=6)

    # neck
    d.rounded_rectangle([cx - head_w * 0.17, neck_y - h * 0.02, cx + head_w * 0.17, shoulder_y + h * 0.01],
                        radius=int(h * 0.012), fill=sks, outline=INK, width=6)

    # hair mass behind head
    if kind in ("girl", "woman"):
        blob(d, [(cx - head_w * 0.60, head_cy - head_h * 0.34), (cx, head_cy - head_h * 0.66),
                 (cx + head_w * 0.60, head_cy - head_h * 0.34), (cx + head_w * 0.66, head_cy + head_h * 0.30),
                 (cx + head_w * 0.30, head_cy + head_h * 0.52), (cx - head_w * 0.30, head_cy + head_h * 0.52),
                 (cx - head_w * 0.66, head_cy + head_h * 0.30)], hr)
    # head
    hb = [cx - head_w / 2, head_cy - head_h / 2, cx + head_w / 2, head_cy + head_h / 2]
    ellipse_sh(d, hb, sk, INK, 8)
    # ears
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * head_w * 0.50 - head_w * 0.055, head_cy - head_h * 0.02,
                   cx + sgn * head_w * 0.50 + head_w * 0.055, head_cy + head_h * 0.12],
                  fill=sk, outline=INK, width=5)

    # fringe / top hair
    if kind in ("girl", "woman"):
        blob(d, [(cx - head_w * 0.50, head_cy - head_h * 0.16), (cx - head_w * 0.30, head_cy - head_h * 0.50),
                 (cx + head_w * 0.18, head_cy - head_h * 0.54), (cx + head_w * 0.50, head_cy - head_h * 0.22),
                 (cx + head_w * 0.36, head_cy - head_h * 0.06), (cx - head_w * 0.36, head_cy - head_h * 0.08)], hr)
        blob(d, [(cx + head_w * 0.34, head_cy - head_h * 0.16), (cx + head_w * 0.74, head_cy + head_h * 0.16),
                 (cx + head_w * 0.62, head_cy + head_h * 0.56), (cx + head_w * 0.34, head_cy + head_h * 0.34)], hr)
    elif kind == "grandma":
        blob(d, [(cx - head_w * 0.52, head_cy - head_h * 0.20), (cx - head_w * 0.24, head_cy - head_h * 0.52),
                 (cx + head_w * 0.24, head_cy - head_h * 0.52), (cx + head_w * 0.52, head_cy - head_h * 0.20),
                 (cx + head_w * 0.46, head_cy - head_h * 0.04), (cx - head_w * 0.46, head_cy - head_h * 0.04)],
             HAIR["gray"])
    else:
        blob(d, [(cx - head_w * 0.50, head_cy - head_h * 0.18), (cx - head_w * 0.26, head_cy - head_h * 0.52),
                 (cx + head_w * 0.26, head_cy - head_h * 0.52), (cx + head_w * 0.50, head_cy - head_h * 0.18),
                 (cx + head_w * 0.40, head_cy - head_h * 0.04), (cx - head_w * 0.40, head_cy - head_h * 0.04)], hr)

    # face
    eye_dx = head_w * 0.19
    eye_y = head_cy - head_h * 0.02
    ew, eh = head_w * 0.105, head_h * 0.115
    for sgn in (-1, 1):
        ex = cx + sgn * eye_dx + look * head_w * 0.03
        if expr == "happy":
            d.arc([ex - ew, eye_y - eh * 0.9, ex + ew, eye_y + eh * 0.7], 200, 340, fill=INK, width=8)
        else:
            d.ellipse([ex - ew, eye_y - eh, ex + ew, eye_y + eh], fill=PAL["white"], outline=INK, width=5)
            pr = ew * 0.55
            d.ellipse([ex - pr + look * 3, eye_y - pr, ex + pr + look * 3, eye_y + pr], fill=INK)
            d.ellipse([ex - pr * 0.2 + look * 3, eye_y - pr * 0.7, ex + pr * 0.5 + look * 3, eye_y], fill=PAL["white"])
        # brow
        by = eye_y - eh * 1.7
        d.arc([ex - ew * 1.15, by - eh * 0.5, ex + ew * 1.15, by + eh * 0.8], 200, 340, fill=hr, width=7)
        # cheek
        d.ellipse([ex - ew * 0.9, eye_y + eh * 1.15, ex + ew * 0.9, eye_y + eh * 1.9],
                  fill=(226, 150, 132))
    # nose
    d.arc([cx - head_w * 0.05, eye_y + eh * 0.9, cx + head_w * 0.09, eye_y + eh * 1.7], 300, 60,
          fill=sks, width=5)
    # mouth
    my = eye_y + eh * 2.5
    if expr == "sad":
        d.arc([cx - head_w * 0.13, my, cx + head_w * 0.13, my + head_h * 0.10], 200, 340, fill=INK, width=7)
    elif expr == "surprise":
        d.ellipse([cx - head_w * 0.06, my, cx + head_w * 0.06, my + head_h * 0.11], fill=(120, 60, 56),
                  outline=INK, width=5)
    else:
        d.arc([cx - head_w * 0.14, my - head_h * 0.02, cx + head_w * 0.14, my + head_h * 0.12], 20, 160,
              fill=INK, width=7)
    return {"head": (cx, head_cy), "head_w": head_w, "shoulder_y": shoulder_y, "hip_y": hip_y}


# ---------- backgrounds ----------

def paper_texture(im, rng, strength=0.10):
    """Canvas/paper feel: weave + brush mottle, multiplied over flat colour."""
    from PIL import ImageFilter
    w, h = im.size
    mottle = Image.effect_noise((w // 4, h // 4), 40).resize((w, h), Image.BICUBIC)
    mottle = mottle.filter(ImageFilter.GaussianBlur(1.2))
    weave = Image.new("L", (w, h), 128)
    wd = ImageDraw.Draw(weave)
    for y in range(0, h, 4):
        wd.line([(0, y), (w, y)], fill=140, width=1)
    for x in range(0, w, 4):
        wd.line([(x, 0), (x, h)], fill=122, width=1)
    tex = Image.blend(mottle, weave, 0.45)
    base = im.convert("RGB")
    tex_rgb = Image.merge("RGB", (tex, tex, tex))
    from PIL import ImageChops
    out = Image.blend(base, ImageChops.multiply(base, tex_rgb), strength * 2.2)
    return out


def brush_dabs(d, rng, n=90, box=None, alpha_cols=None):
    """Loose translucent strokes so flat areas are not dead flat."""
    w, h = box if box else (W, H)
    cols = alpha_cols or [(255, 250, 236, 26), (120, 96, 70, 18), (255, 236, 200, 20)]
    for _ in range(n):
        x, y = rng.randrange(0, w), rng.randrange(0, h)
        ln = rng.randrange(120, 300)
        ang = rng.uniform(-0.5, 0.5)
        c = cols[rng.randrange(len(cols))]
        d.line([(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))], fill=c, width=rng.choice([14, 18, 24]))


def finish(im, rng):
    from PIL import ImageFilter
    # vignette
    vig = Image.new("L", im.size, 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-im.size[0] * 0.18, -im.size[1] * 0.14, im.size[0] * 1.18, im.size[1] * 1.14], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(im.size[0] * 0.09))
    warm = Image.new("RGB", im.size, (250, 232, 202))
    im = Image.composite(im, Image.blend(im, warm, 0.28), vig)
    im = paper_texture(im, rng, 0.09)
    noise = Image.effect_noise(im.size, 14).convert("L")
    im = Image.blend(im, Image.merge("RGB", (noise, noise, noise)), 0.035)
    return im



def _vgrab(im, top=1.06, mid=1.0, bot=0.76):
    """Multiply a vertical light gradient into an RGBA layer (keeps alpha)."""
    from PIL import ImageChops
    w, h = im.size
    grad = Image.new("L", (1, h))
    gd = ImageDraw.Draw(grad)
    for y in range(h):
        t = y / max(1, h - 1)
        f = top + (mid - top) * (t / 0.45) if t < 0.45 else mid + (bot - mid) * ((t - 0.45) / 0.55)
        gd.point((0, y), fill=int(max(0, min(255, 255 * f))))
    grad = grad.resize((w, h))
    rgb = Image.merge("RGB", (grad, grad, grad))
    base = im.convert("RGB")
    shaded = ImageChops.multiply(base, rgb)
    out = shaded.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def draw_person_shaded(im, args, kw):
    # soft cast shadow on wall/floor behind the figure
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    cx, gy = args[0], args[1]
    ph = kw.get("h", 500)
    sd.ellipse([cx - ph * 0.30, gy - ph * 1.05, cx + ph * 0.30, gy], fill=(60, 40, 28, 46))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.paste(Image.alpha_composite(im.convert("RGBA"), sh).convert("RGB"), (0, 0))
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    person(dl, *args, **kw)
    layer = _vgrab(layer)
    im.paste(layer, (0, 0), layer)
    return im


def bg_room(d, rng):
    d.rectangle([0, 0, W, H], fill=PAL["wall"])
    d.rectangle([0, int(H * 0.58), W, H], fill=PAL["floor"])
    d.rectangle([0, int(H * 0.575), W, int(H * 0.60)], fill=PAL["wood2"], outline=INK, width=5)
    # wainscot
    d.rectangle([0, int(H * 0.44), W, int(H * 0.575)], fill=PAL["wall2"])
    # window with sky
    x0, y0, x1, y1 = 90, 180, 430, 540
    d.rectangle([x0, y0, x1, y1], fill=PAL["sky"], outline=INK, width=9)
    d.ellipse([x1 - 130, y0 + 30, x1 - 40, y0 + 120], fill=PAL["sun"], outline=INK, width=6)
    d.rectangle([(x0 + x1) // 2 - 5, y0, (x0 + x1) // 2 + 5, y1], fill=INK)
    d.rectangle([x0, (y0 + y1) // 2 - 5, x1, (y0 + y1) // 2 + 5], fill=INK)
    # curtain
    blob(d, [(x0 - 40, y0 - 40), (x0 + 20, y0 - 20), (x0 + 10, y1 + 20), (x0 - 50, y1)], PAL["terra"])
    # shelf + books
    d.rectangle([700, 300, 1010, 322], fill=PAL["wood"], outline=INK, width=6)
    for i, c in enumerate([PAL["terra"], PAL["teal"], PAL["yellow"], PAL["green"]]):
        d.rectangle([720 + i * 70, 232, 772 + i * 70, 300], fill=c, outline=INK, width=5)
    # picture frame
    d.rectangle([500, 200, 660, 330], fill=PAL["cream"], outline=INK, width=7)
    d.ellipse([540, 225, 590, 275], fill=PAL["sun"], outline=INK, width=5)
    d.polygon([(505, 325), (580, 250), (655, 325)], fill=PAL["green"], outline=INK, width=5)
    # plant
    d.rounded_rectangle([80, 640, 170, 730], radius=10, fill=PAL["terra"], outline=INK, width=6)
    for k in range(3):
        d.ellipse([60 + k * 26, 560, 120 + k * 26, 650], fill=PAL["green"], outline=INK, width=6)
    # rug
    d.ellipse([120, int(H * 0.80), 960, int(H * 0.99)], fill=(206, 148, 132), outline=INK, width=7)


def bg_kitchen(d, rng):
    d.rectangle([0, 0, W, H], fill=(246, 234, 214))
    d.rectangle([0, int(H * 0.60), W, H], fill=(206, 168, 138))
    d.rectangle([0, int(H * 0.595), W, int(H * 0.615)], fill=PAL["wood2"], outline=INK, width=5)
    # tiles
    for i in range(6):
        for j in range(3):
            d.rectangle([40 + i * 170, 140 + j * 120, 190 + i * 170, 240 + j * 120],
                        fill=(236, 226, 208), outline=(214, 200, 182), width=4)
    # counter
    d.rectangle([60, int(H * 0.50), 620, int(H * 0.60)], fill=PAL["wood"], outline=INK, width=8)
    # sink
    d.rounded_rectangle([120, 430, 380, 510], radius=18, fill=(214, 222, 220), outline=INK, width=7)
    d.rectangle([240, 350, 258, 440], fill=INK)
    d.arc([200, 330, 300, 380], 180, 360, fill=INK, width=9)
    # fridge
    d.rounded_rectangle([740, 300, 1020, 800], radius=20, fill=(220, 226, 220), outline=INK, width=9)
    d.line([740, 470, 1020, 470], fill=INK, width=7)
    d.rounded_rectangle([760, 380, 780, 450], radius=8, fill=(180, 190, 188), outline=INK, width=4)


def bg_school(d, rng):
    d.rectangle([0, 0, W, H], fill=(238, 226, 204))
    d.rectangle([0, int(H * 0.58), W, H], fill=PAL["floor"])
    d.rectangle([0, int(H * 0.575), W, int(H * 0.60)], fill=PAL["wood2"], outline=INK, width=5)
    d.rectangle([60, 110, W - 60, 500], fill=(112, 142, 116), outline=INK, width=10)
    # chalk marks
    for i in range(3):
        d.line([110, 190 + i * 90, 380 + i * 120, 190 + i * 90], fill=(226, 232, 222), width=6)
    # wall clock + plant
    d.ellipse([W - 190, 130, W - 90, 230], fill=PAL["white"], outline=INK, width=8)
    d.line([W - 140, 180, W - 140, 152], fill=INK, width=6)
    d.line([W - 140, 180, W - 116, 196], fill=INK, width=6)
    d.rounded_rectangle([W - 130, 700, W - 40, 800], radius=10, fill=PAL["terra"], outline=INK, width=6)
    for k in range(3):
        d.ellipse([W - 148 + k * 30, 600, W - 88 + k * 30, 710], fill=PAL["green"], outline=INK, width=6)
    # desks
    for i in range(2):
        x = 120 + i * 460
        d.rectangle([x, 760, x + 360, 800], fill=PAL["wood"], outline=INK, width=7)
        d.rectangle([x + 20, 800, x + 50, 900], fill=PAL["wood2"], outline=INK, width=6)
        d.rectangle([x + 310, 800, x + 340, 900], fill=PAL["wood2"], outline=INK, width=6)


def bg_garden(d, rng):
    d.rectangle([0, 0, W, int(H * 0.62)], fill=PAL["sky"])
    d.ellipse([W - 260, 90, W - 60, 290], fill=PAL["sun"], outline=shade(PAL["sun"], 0.9), width=7)
    for cx, cy, s in [(180, 200, 60), (300, 160, 44), (820, 190, 52)]:
        for k in range(3):
            d.ellipse([cx - s + k * s * 0.9, cy - s * 0.5, cx + s * 0.4 + k * s * 0.9, cy + s * 0.6],
                      fill=PAL["white"], outline=shade(PAL["white"], 0.86), width=5)
    d.rectangle([0, int(H * 0.60), W, H], fill=PAL["grass"])
    d.rectangle([0, int(H * 0.60), W, int(H * 0.625)], fill=PAL["grass2"])
    # tree
    d.rectangle([120, int(H * 0.36), 190, int(H * 0.64)], fill=PAL["wood2"], outline=INK, width=7)
    for box, c in [([30, int(H * 0.14), 300, int(H * 0.40)], PAL["green"]),
                   ([80, int(H * 0.06), 250, int(H * 0.30)], shade(PAL["green"], 1.08))]:
        d.ellipse(box, fill=c, outline=INK, width=8)
    # flowers
    for i in range(7):
        x = 700 + i * 55
        d.line([x, int(H * 0.72), x, int(H * 0.66)], fill=(96, 140, 84), width=8)
        d.ellipse([x - 18, int(H * 0.64), x + 18, int(H * 0.69)], fill=PAL["pink"], outline=INK, width=5)


def bg_street(d, rng):
    d.rectangle([0, 0, W, int(H * 0.55)], fill=PAL["sky2"])
    d.rectangle([0, int(H * 0.50), W, int(H * 0.60)], fill=(226, 216, 198))
    d.rectangle([0, int(H * 0.60), W, H], fill=(158, 154, 148))
    d.rectangle([0, int(H * 0.60), W, int(H * 0.625)], fill=(120, 116, 110))
    for i in range(4):
        x = 40 + i * 260
        d.rectangle([x, int(H * 0.24), x + 200, int(H * 0.58)], fill=(232, 214, 186), outline=INK, width=8)
        for j in range(2):
            d.rectangle([x + 30 + j * 90, int(H * 0.30), x + 100 + j * 90, int(H * 0.40)],
                        fill=(198, 224, 232), outline=INK, width=6)
        d.rectangle([x + 70, int(H * 0.46), x + 130, int(H * 0.58)], fill=PAL["wood"], outline=INK, width=6)
    # zebra
    for i in range(6):
        d.rectangle([60 + i * 170, int(H * 0.70), 160 + i * 170, int(H * 0.78)], fill=PAL["white"],
                    outline=(140, 136, 130), width=4)


BACKGROUNDS = {"room": bg_room, "kitchen": bg_kitchen, "school": bg_school,
               "garden": bg_garden, "street": bg_street}

KEY_BG = [
    ("kitchen", ["kitchen", "sink", "stove", "cup", "glass", "plate", "tea", "cook", "fridge", "food", "water",
                 "كوباية", "مطبخ", "أكل", "مياه", "مية"]),
    ("school", ["school", "class", "teacher", "desk", "notebook", "pencil", "board", "lesson", "homework",
                "مدرسة", "فصل", "مدرس", "كشكول", "قلم"]),
    ("street", ["street", "road", "bus", "car", "cross", "market", "shop", "traffic", "شارع", "أتوبيس", "سوق"]),
    ("garden", ["garden", "yard", "tree", "grass", "flower", "outdoor", "playground", "حديقة", "شجرة", "زرع"]),
    ("room", ["bedroom", "room", "bed", "sofa", "home", "house", "shelf", "window", "toy", "أوضة", "سرير", "بيت"]),
]

EXPR_MAP = [("sad", ["sad", "cry", "upset", "زعل", "عيّط"]),
            ("surprise", ["surprise", "wonder", "wondering", "؟", "سأل", "استغرب"]),
            ("happy", ["smile", "smiling", "laugh", "happy", "ضحك", "فرح", "ابتسم"])]

POSE_MAP = [("up", ["raising", "hand up", "رفع إيده", "raise"]),
            ("point", ["pointing", "point", "بيشاور", "أشار"]),
            ("hold", ["holding", "carrying", "شايل", "ماسك", "holding a"]),
            ("walk", ["walking", "running", "ماشي", "جري"])]


def pick(text, table, default):
    t = text.lower()
    for name, keys in table:
        if any(k in t for k in keys):
            return name
    return default


def scene_image(story, page, idx):
    rng = random.Random(hash(story["id"] + str(idx)) & 0xFFFF)
    im = Image.new("RGB", (W, H), PAL["cream"])
    d = ImageDraw.Draw(im)
    text = page.get("p", "") + " " + story.get("chars", "")
    bg = pick(text, KEY_BG, "room")
    BACKGROUNDS[bg](d, rng)

    chars = story.get("chars", "").lower()
    kid_kind = "girl" if "girl" in chars else "boy"
    expr = pick(text, EXPR_MAP, "smile")
    pose = pick(text, POSE_MAP, "stand")

    # adult if the page mentions mother/father/teacher
    adult = None
    for key, kind in [("mother", "woman"), ("mom", "woman"), ("mama", "woman"), ("أم", "woman"),
                      ("father", "man"), ("dad", "man"), ("baba", "man"), ("أب", "man"),
                      ("teacher", "woman"), ("grandmother", "grandma"), ("grandma", "grandma")]:
        if key in text.lower():
            adult = kind
            break

    shirt = PAL[["blue", "terra", "teal", "yellow", "green", "purple"][rng.randrange(6)]]
    left = rng.random() < 0.5
    ax = W * (0.30 if left else 0.70)
    kx = W * (0.66 if left else 0.34)
    if adult:
        draw_person_shaded(im, (ax, H * 0.93), dict(h=H * 0.60, kind=adult, shirt=PAL["white"],
                           pants=(120, 108, 96), skin="mid", hair="black", pose="stand",
                           expr="smile", look=1 if left else -1))
        draw_person_shaded(im, (kx, H * 0.95), dict(h=H * 0.44, kind=kid_kind, shirt=shirt,
                           pants=(74, 86, 122), skin="light", hair="black",
                           pose=pose if pose in ("up", "point", "hold") else "stand",
                           expr=expr, look=-1 if left else 1))
    else:
        draw_person_shaded(im, (W * 0.50, H * 0.95), dict(h=H * 0.56, kind=kid_kind, shirt=shirt,
                           pants=(74, 86, 122), skin="light", hair="black", pose=pose, expr=expr))
    d = ImageDraw.Draw(im)

    # foreground framing for depth
    blob(d, [(-40, H), (-40, H * 0.72), (90, H * 0.78), (70, H)], shade(PAL["green"], 0.9))
    # warm light + paper texture + vignette
    veil = Image.new("RGBA", (W, H), (255, 244, 222, 20))
    im = Image.alpha_composite(im.convert("RGBA"), veil).convert("RGB")
    return finish(im, rng)


def find_story(slug):
    for f in sorted(os.listdir("/downloads/mamlakat/.gen")):
        if not (f.startswith("b") and f.endswith(".json")):
            continue
        try:
            b = json.load(open(f"/downloads/mamlakat/.gen/{f}"))
        except Exception:
            continue
        if not isinstance(b, list):
            continue
        for s in b:
            if isinstance(s, dict) and s.get("id") == slug:
                return s
    return None


def gen(slug):
    s = find_story(slug)
    if not s:
        print("not found", slug)
        return
    for i, pg in enumerate(s["pages"], 1):
        scene_image(s, pg, i).save(f"/downloads/mk-{slug}-{i}.png")
    print("ok", slug)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--test"]:
        s = {"id": "libtest", "chars": "a six-year-old Egyptian girl named Salma in a green dress, in a classroom",
             "pages": [{"t": "", "p": "a girl wondering about a question"},
                       {"t": "", "p": "a mother explaining at home"},
                       {"t": "", "p": "a boy holding a glass of water in a kitchen"}]}
        for i, pg in enumerate(s["pages"], 1):
            scene_image(s, pg, i).save(f"/downloads/lib-test-{i}.png")
        print("test ok")
    else:
        for slug in sys.argv[1:]:
            gen(slug)
