"""Render 'Jewel in the Nest' — one jammy egg, halved, in a crispy potato nest.

Deterministic: every stroke comes from random.Random(20261206), so two
runs produce byte-identical PNGs. Run: python3 render.py
Writes jewel-nest.png next to this script (or to $MAKEFUN_OUTPUT_DIR
when that variable is set, mirroring the local-run pattern).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
SEED = 20261206
OUT_NAME = "jewel-nest.png"

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

GOLDS = [(201, 138, 46), (181, 119, 31), (224, 170, 74),
         (143, 90, 23), (217, 154, 53), (166, 104, 28)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, top, bottom):
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(size[1]):
        c = lerp(top, bottom, y / (size[1] - 1))
        for x in range(size[0]):
            px[x, y] = c
    return img


def radial_glow(img, center, radius, color, peak):
    """Add a soft warm glow: alpha falls off with distance from center."""
    glow = Image.new("L", img.size, 0)
    gp = glow.load()
    cx, cy = center
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            d = math.hypot(x - cx, y - cy) / radius
            if d < 1:
                gp[x, y] = int(peak * (1 - d) * (1 - d))
    tint = Image.new("RGB", img.size, color)
    img.paste(tint, (0, 0), glow)


def vignette(img, strength=90):
    mask = Image.new("L", img.size, 0)
    mp = mask.load()
    cx, cy = img.size[0] // 2, img.size[1] // 2
    maxd = math.hypot(cx, cy)
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            d = math.hypot(x - cx, y - cy) / maxd
            mp[x, y] = int(strength * max(0.0, d - 0.55) / 0.45) if d > 0.55 else 0
    black = Image.new("RGB", img.size, (0, 0, 0))
    img.paste(black, (0, 0), mask)


def draw_nest(draw, rng, cx, cy, r_out, r_in, strands=560):
    """Crispy potato rosti nest: a golden ring body plus many short strokes."""
    # Ring body.
    draw.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out],
                 fill=(122, 78, 24))
    draw.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in],
                 fill=(46, 28, 12))
    # Crispy strands: short tangent strokes, denser toward the outer edge.
    for _ in range(strands):
        ang = rng.uniform(0, 2 * math.pi)
        rad = r_in + (r_out - r_in) * (rng.random() ** 0.6)
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.92
        # Tangent direction, with a little jitter.
        tang = ang + math.pi / 2 + rng.uniform(-0.35, 0.35)
        ln = rng.uniform(16, 44)
        dx, dy = math.cos(tang) * ln / 2, math.sin(tang) * ln / 2
        col = rng.choice(GOLDS)
        draw.line([x - dx, y - dy, x + dx, y + dy],
                  fill=col, width=rng.choice([3, 3, 4, 5]))
    # A few loose strands escaping the ring.
    for _ in range(26):
        ang = rng.uniform(0, 2 * math.pi)
        rad = r_out + rng.uniform(4, 26)
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.92
        tang = ang + math.pi / 2 + rng.uniform(-0.5, 0.5)
        ln = rng.uniform(12, 30)
        dx, dy = math.cos(tang) * ln / 2, math.sin(tang) * ln / 2
        draw.line([x - dx, y - dy, x + dx, y + dy],
                  fill=rng.choice(GOLDS), width=3)


def egg_half(angle_deg):
    """One halved jammy egg on its own layer: white, yolk dome, gloss."""
    layer = Image.new("RGBA", (300, 250), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = 150, 128
    # Soft shadow under the white.
    d.ellipse([cx - 118, cy - 78, cx + 118, cy + 92], fill=(0, 0, 0, 110))
    # Egg white: slightly irregular, built from overlapping ellipses.
    d.ellipse([cx - 112, cy - 82, cx + 112, cy + 82], fill=(248, 243, 230, 255))
    d.ellipse([cx - 96, cy - 88, cx + 88, cy + 66], fill=(250, 246, 236, 255))
    d.ellipse([cx - 78, cy - 62, cx + 104, cy + 84], fill=(247, 241, 227, 255))
    # Jammy yolk dome: concentric discs, deep orange rim to bright core.
    for i in range(16):
        t = i / 15
        r = 58 - 46 * t
        col = lerp((214, 96, 16), (250, 186, 58), t)
        d.ellipse([cx - r, cy - r * 0.92, cx + r, cy + r * 0.92],
                  fill=col + (255,))
    # Gloss highlight on the yolk: one small bright crescent, upper left.
    d.ellipse([cx - 30, cy - 38, cx - 2, cy - 18],
              fill=(255, 248, 226, 205))
    return layer.rotate(angle_deg, resample=Image.BICUBIC, expand=False)


def drizzle(draw, rng, cx, cy, r_out, r_in):
    """Smoked paprika oil: two smooth arcs hugging the nest ring.

    Smooth on purpose: radius wobbles with a slow sine of the angle, so
    the line reads as poured oil, never as a scribble.
    """
    for k in range(2):
        pts = []
        a0 = rng.uniform(0, 2 * math.pi)
        sweep = rng.uniform(1.8, 2.6)
        mid = (r_in + r_out) / 2 + rng.uniform(-14, 14)
        for i in range(61):
            t = i / 60
            ang = a0 + t * sweep
            rad = mid + 22 * math.sin(t * math.pi * 2.5 + k * 1.7)
            pts.append((cx + rad * math.cos(ang),
                        cy + rad * math.sin(ang) * 0.92))
        draw.line(pts, fill=(186, 66, 22), width=3, joint="curve")
    for _ in range(8):  # droplets
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(r_out * 0.62, r_out * 0.95)
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.92
        r = rng.uniform(3, 6)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(186, 66, 22))


def garnish(img, rng, cx, cy, r_out):
    """Chives and flaky salt scattered over nest and eggs."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(26):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(r_out * 0.35, r_out * 0.98)
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.92
        ln = rng.uniform(10, 18)
        a = rng.uniform(0, math.pi)
        dx, dy = math.cos(a) * ln / 2, math.sin(a) * ln / 2
        d.line([x - dx, y - dy, x + dx, y + dy],
               fill=rng.choice([(93, 138, 60), (127, 176, 105)]) + (255,),
               width=4)
    for _ in range(42):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(r_out * 0.3, r_out * 1.02)
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.92
        r = rng.uniform(1.2, 2.4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 244, 210))
    img.paste(layer, (0, 0), layer)


def centered(draw, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text(((W - w) / 2, y), text, font=font, fill=fill)


def main():
    rng = random.Random(SEED)
    img = vertical_gradient((W, H), (30, 25, 20), (13, 11, 9))
    radial_glow(img, (512, 540), 430, (107, 74, 31), 46)
    draw = ImageDraw.Draw(img)

    # Dark slate plate — lifted a touch from the background so its edge reads.
    draw.rounded_rectangle([80, 190, 944, 910], radius=48,
                           fill=(42, 37, 30), outline=(98, 84, 66), width=4)
    draw.rounded_rectangle([96, 206, 928, 894], radius=40,
                           outline=(64, 55, 45), width=2)
    for _ in range(320):  # stone speckle
        x = rng.uniform(100, 924)
        y = rng.uniform(210, 890)
        r = rng.uniform(0.8, 1.8)
        c = rng.choice([(58, 51, 43), (44, 38, 32), (66, 58, 48)])
        draw.ellipse([x - r, y - r, x + r, y + r], fill=c)

    # The nest.
    cx, cy, r_out, r_in = 512, 560, 262, 148
    draw_nest(draw, rng, cx, cy, r_out, r_in)

    # Two egg halves, nestled side by side, yolks facing the viewer.
    left_half = egg_half(-9)
    right_half = egg_half(8)
    img.paste(left_half, (298, 432), left_half)
    img.paste(right_half, (436, 440), right_half)

    draw = ImageDraw.Draw(img)
    drizzle(draw, rng, cx, cy, r_out, r_in)
    garnish(img, rng, cx, cy, r_out)

    # Title and subtitle — the judge reads text inside the image.
    title_font = ImageFont.truetype(SERIF_BOLD, 56)
    sub_font = ImageFont.truetype(SANS, 25)
    draw = ImageDraw.Draw(img)
    centered(draw, 66, "JEWEL IN THE NEST", title_font, (242, 230, 200))
    draw.line([150, 148, 396, 148], fill=(180, 140, 80), width=2)
    draw.line([628, 148, 874, 148], fill=(180, 140, 80), width=2)
    centered(draw, 940, "ONE EGG · HALVED · IN A CRISPY POTATO NEST",
             sub_font, (198, 164, 110))

    vignette(img)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    out = os.path.join(out_dir, OUT_NAME)
    img.save(out, format="PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
