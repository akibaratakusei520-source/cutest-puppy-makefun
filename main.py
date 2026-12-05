#!/usr/bin/env python3
"""Draw the Cutest Puppy - make.fun entry.

Pure-stdlib program: draws one cute puppy with code (shapes, pixels,
procedural drawing) and writes exactly one file: /output/entry.png.
No network, no extra files, no external assets.
"""
import math
import os
import struct
import zlib

W = H = 900
OUT = "/output/entry.png"

buf = bytearray(W * H * 3)


def set_px(x, y, r, g, b, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b
        elif a > 0.0:
            buf[i] = int(buf[i] * (1 - a) + r * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + g * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + b * a)


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def fill_ellipse(cx, cy, rx, ry, color, angle_deg=0.0, alpha=1.0):
    """Filled ellipse with a 1px soft edge; angle rotates it (degrees)."""
    th = math.radians(angle_deg)
    co, si = math.cos(th), math.sin(th)
    x0 = max(0, int(cx - rx - ry - 2))
    x1 = min(W - 1, int(cx + rx + ry + 2))
    y0 = max(0, int(cy - rx - ry - 2))
    y1 = min(H - 1, int(cy + rx + ry + 2))
    r, g, b = color
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            u = dx * co + dy * si
            v = -dx * si + dy * co
            d = (u / rx) ** 2 + (v / ry) ** 2
            if d <= 1.0:
                a = alpha
            elif d <= 1.21:  # ~1px feather
                a = alpha * max(0.0, (1.21 - d) / 0.21)
            else:
                continue
            set_px(x, y, r, g, b, a)


def fill_circle(cx, cy, rad, color, alpha=1.0):
    fill_ellipse(cx, cy, rad, rad, color, alpha=alpha)


def fill_poly(points, color, alpha=1.0):
    """Scanline polygon fill (even-odd)."""
    r, g, b = color
    ys = [p[1] for p in points]
    y0, y1 = max(0, int(min(ys))), min(H - 1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[k])), min(W - 1, int(xs[k + 1])) + 1):
                set_px(x, y, r, g, b, alpha)


def draw_line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1)) * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2.0, color, alpha)


def draw_arc(cx, cy, rad, a0, a1, width, color, alpha=1.0):
    steps = int(abs(a1 - a0) * rad) + 1
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        fill_circle(cx + rad * math.cos(t), cy + rad * math.sin(t),
                    width / 2.0, color, alpha)


def draw_heart(cx, cy, s, color, alpha=1.0):
    fill_circle(cx - s * 0.45, cy - s * 0.25, s * 0.5, color, alpha)
    fill_circle(cx + s * 0.45, cy - s * 0.25, s * 0.5, color, alpha)
    fill_poly([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
               (cx, cy + s * 0.95)], color, alpha)


def draw_paw(cx, cy, s, color, alpha=1.0):
    fill_ellipse(cx, cy + s * 0.25, s * 0.55, s * 0.42, color, alpha=alpha)
    for dx, dy in ((-0.55, -0.45), (0.0, -0.62), (0.55, -0.45)):
        fill_ellipse(cx + dx * s, cy + dy * s, s * 0.2, s * 0.26, color, alpha=alpha)


# ---- palette ----
CREAM = (255, 243, 224)
PINK_BG = (255, 224, 236)
GOLD = (247, 200, 115)
GOLD_DARK = (232, 170, 80)
BROWN = (156, 107, 48)
BROWN_DARK = (122, 80, 32)
CREAM_FUR = (253, 232, 196)
WHITE = (255, 255, 255)
DARK = (58, 42, 30)
NOSE = (198, 93, 110)
TONGUE = (247, 143, 167)
BLUSH = (244, 150, 160)
RED = (214, 69, 65)
GOLD_BELL = (240, 190, 60)

# ---- background: soft vertical gradient + polka dots ----
top, bottom = (255, 247, 232), (255, 222, 235)
for y in range(H):
    c = lerp(top, bottom, y / (H - 1))
    i = y * W * 3
    buf[i:i + W * 3] = bytes(c) * W

import random
random.seed(7)
for _ in range(46):
    x = random.randint(20, W - 20)
    y = random.randint(20, H - 20)
    fill_circle(x, y, random.randint(5, 11), (255, 205, 220), alpha=0.5)

# ---- ground shadow ----
fill_ellipse(450, 815, 300, 42, (233, 190, 170), alpha=0.55)

# ---- floppy ears (behind the head) ----
fill_ellipse(218, 330, 92, 185, BROWN, angle_deg=24)
fill_ellipse(682, 330, 92, 185, BROWN, angle_deg=-24)
fill_ellipse(232, 345, 58, 135, BROWN_DARK, angle_deg=24, alpha=0.55)
fill_ellipse(668, 345, 58, 135, BROWN_DARK, angle_deg=-24, alpha=0.55)

# ---- head ----
fill_circle(450, 450, 262, GOLD)
fill_ellipse(450, 470, 250, 238, GOLD)
# forehead tuft
fill_poly([(410, 205), (445, 150), (465, 205)], GOLD_DARK)
fill_poly([(445, 200), (480, 148), (505, 200)], GOLD_DARK)
fill_poly([(480, 198), (515, 155), (530, 205)], GOLD_DARK)

# ---- muzzle (cream patches) ----
fill_ellipse(378, 545, 100, 72, CREAM_FUR)
fill_ellipse(522, 545, 100, 72, CREAM_FUR)
fill_ellipse(450, 560, 95, 62, CREAM_FUR)

# ---- big round eyes ----
for ex in (352, 548):
    fill_circle(ex, 415, 46, WHITE)
    fill_circle(ex, 418, 38, DARK)
    fill_circle(ex - 13, 402, 15, WHITE)
    fill_circle(ex + 12, 428, 6, WHITE)
    # eyelashes
    draw_line(ex - 28, 372, ex - 40, 352, 6, DARK)
    draw_line(ex - 6, 366, ex - 8, 344, 6, DARK)
    draw_line(ex + 18, 370, ex + 30, 350, 6, DARK)

# ---- blush cheeks ----
fill_ellipse(292, 520, 46, 26, BLUSH, alpha=0.6)
fill_ellipse(608, 520, 46, 26, BLUSH, alpha=0.6)

# ---- nose ----
fill_poly([(408, 492), (492, 492), (450, 548)], NOSE)
fill_circle(408, 492, 14, NOSE)
fill_circle(492, 492, 14, NOSE)
fill_circle(450, 548, 14, NOSE)
fill_ellipse(432, 505, 16, 9, (255, 255, 255), angle_deg=-20, alpha=0.85)

# ---- mouth + tongue ----
draw_line(450, 548, 450, 570, 7, DARK)
draw_arc(415, 568, 36, 0.15, 1.65, 7, DARK)
draw_arc(485, 568, 36, 1.49, 2.99, 7, DARK)
fill_ellipse(450, 612, 44, 52, TONGUE)
fill_ellipse(450, 600, 30, 34, (250, 165, 185))
draw_line(450, 585, 450, 648, 5, (214, 110, 130))

# ---- front paws at the bottom ----
for px in (330, 570):
    fill_ellipse(px, 812, 82, 48, CREAM_FUR)
    fill_ellipse(px, 800, 70, 38, (255, 248, 238))
    for dx in (-28, 0, 28):
        draw_line(px + dx, 782, px + dx, 812, 5, (220, 180, 130))

# ---- red collar with a gold bell ----
draw_arc(450, 450, 252, 0.55, 2.59, 36, RED)
fill_circle(450, 700, 30, GOLD_BELL)
fill_circle(441, 691, 9, (255, 240, 180))
draw_line(450, 706, 450, 724, 5, BROWN_DARK)
fill_circle(450, 727, 6, BROWN_DARK)

# ---- floating hearts and paw prints ----
draw_heart(150, 180, 26, (244, 120, 140), alpha=0.9)
draw_heart(760, 150, 20, (244, 120, 140), alpha=0.85)
draw_heart(795, 640, 16, (244, 120, 140), alpha=0.8)
draw_heart(105, 620, 14, (244, 120, 140), alpha=0.8)
draw_paw(140, 760, 34, (233, 170, 150), alpha=0.7)
draw_paw(770, 770, 30, (233, 170, 150), alpha=0.7)
draw_paw(680, 90, 26, (233, 170, 150), alpha=0.6)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 6))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    write_png(OUT)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
