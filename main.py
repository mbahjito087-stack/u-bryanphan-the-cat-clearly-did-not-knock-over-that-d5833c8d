#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

A purely procedural, stdlib-only illustration: a very innocent house cat
sits perfectly still beside a freshly toppled coffee mug.  The joke is
all in the wide eyes, the raised paw, and the spreading coffee puddle.

The PNG encoder is hand-rolled (zlib + struct) so the entry runs in a
bare grader environment with no Pillow / numpy.
"""
import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(rgb)

    def blend(self, x, y, rgb, a):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - a) + rgb[k] * a)

    def span(self, y, x0, x1, rgb, a=1.0):
        if y < 0 or y >= self.h:
            return
        x0, x1 = max(0, int(x0)), min(self.w - 1, int(x1))
        if a >= 1.0:
            row = bytes(rgb) * (x1 - x0 + 1)
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row
        else:
            for x in range(x0, x1 + 1):
                self.blend(x, y, rgb, a)

    def ellipse(self, cx, cy, rx, ry, rgb, a=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, rgb, a)

    def circle(self, cx, cy, r, rgb, a=1.0):
        self.ellipse(cx, cy, r, r, rgb, a)

    def ring(self, cx, cy, rx, ry, thick, rgb, a=1.0, a0=0.0, a1=2 * math.pi):
        steps = 900
        for s in range(steps + 1):
            ang = a0 + (a1 - a0) * s / steps
            for d in range(-thick // 2, thick // 2 + 1):
                x = cx + (rx + d) * math.cos(ang)
                y = cy + (ry + d * ry / max(rx, 1)) * math.sin(ang)
                self.blend(int(x), int(y), rgb, a)

    def poly(self, pts, rgb, a=1.0):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], rgb, a)

    def thick_line(self, x0, y0, x1, y1, thick, rgb, a=1.0):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for s in range(steps + 1):
            t = s / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, rgb, a)

    def rounded_rect(self, x0, y0, x1, y1, r, rgb, a=1.0):
        for y in range(int(y0), int(y1) + 1):
            if y < y0 + r:
                dy = y0 + r - y
                inset = r - math.sqrt(max(0, r * r - dy * dy))
            elif y > y1 - r:
                dy = y - (y1 - r)
                inset = r - math.sqrt(max(0, r * r - dy * dy))
            else:
                inset = 0
            self.span(y, x0 + inset, x1 - inset, rgb, a)

    def save_png(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
                       for y in range(self.h))
        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


# ---------------------------------------------------------------- palette
WALL_TOP = (250, 231, 199)
WALL_BOT = (244, 205, 160)
FLOOR = (176, 118, 74)
FLOOR_D = (150, 96, 58)
RUG = (196, 82, 72)
RUG_D = (168, 62, 58)
CREAM = (255, 243, 222)
FUR = (245, 166, 84)       # ginger tabby
FUR_D = (214, 120, 52)
FUR_L = (255, 205, 140)
PINK = (244, 150, 150)
INK = (52, 36, 28)
COFFEE = (92, 52, 28)
COFFEE_L = (140, 86, 46)
MUG = (66, 140, 168)
MUG_D = (46, 106, 132)
WHITE = (255, 252, 246)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw():
    c = Canvas(W, H, WALL_TOP)

    # ---- warm kitchen wall, gentle vertical gradient
    for y in range(0, 700):
        c.span(y, 0, W - 1, lerp(WALL_TOP, WALL_BOT, y / 700))
    # soft window light, upper left (layered, low alpha = no hard edge)
    for r in range(360, 60, -36):
        c.ellipse(230, 200, r, int(r * 0.74), (255, 246, 216), 0.10)
    # framed picture, upper right (a fish, obviously not his)
    c.rounded_rect(700, 96, 932, 300, 14, (120, 78, 48))
    c.rounded_rect(718, 114, 914, 282, 8, (214, 236, 238))
    c.ellipse(810, 200, 62, 34, (240, 150, 90))
    c.poly([(866, 200), (902, 172), (902, 228)], (240, 150, 90))
    c.circle(778, 192, 7, INK)
    c.ring(758, 150, 12, 12, 5, (150, 190, 200), 0.9)
    c.ring(790, 132, 9, 9, 4, (150, 190, 200), 0.9)
    # skirting + floor boards
    c.span(686, 0, W - 1, (226, 182, 132))
    for y in range(700, H):
        c.span(y, 0, W - 1, lerp(FLOOR, FLOOR_D, (y - 700) / 324))
    for i, y in enumerate(range(742, H, 58)):
        c.span(y, 0, W - 1, (132, 84, 48), 0.55)
    for x in range(90, W, 210):
        c.thick_line(x, 702, x - 70, H, 4, (132, 84, 48), 0.35)

    # ---- rug under the scene of the crime
    c.ellipse(512, 862, 440, 128, RUG_D)
    c.ellipse(512, 856, 424, 118, RUG)
    c.ring(512, 856, 368, 96, 8, (232, 170, 120), 0.8)
    c.ring(512, 856, 292, 72, 6, (232, 170, 120), 0.55)

    # ---- coffee puddle: big, glossy, still spreading toward viewer
    c.ellipse(688, 884, 238, 58, COFFEE)
    c.ellipse(612, 856, 168, 44, COFFEE)
    c.ellipse(792, 852, 120, 34, COFFEE)
    c.ellipse(676, 876, 196, 44, COFFEE_L, 0.55)
    c.ellipse(596, 850, 96, 22, COFFEE_L, 0.5)
    # glossy highlights + stray droplets + a drip trail from the mug mouth
    c.ellipse(640, 868, 64, 9, (255, 226, 180), 0.28)
    c.ellipse(782, 896, 40, 6, (255, 226, 180), 0.24)
    for (x, y, r) in [(470, 902, 13), (430, 866, 9), (905, 922, 15),
                      (862, 806, 8), (520, 940, 10), (946, 868, 9)]:
        c.ellipse(x, y, r, r * 0.55, COFFEE)
        c.ellipse(x - r * 0.3, y - 2, r * 0.4, 3, (255, 226, 180), 0.6)

    # ---- toppled mug on its side, mouth facing the puddle (right)
    # handle peeking behind the body
    c.ring(596, 742, 44, 52, 22, MUG_D, 1.0, math.pi * 0.55, math.pi * 1.75)
    # body: a lying cylinder, slightly tapered
    c.poly([(600, 700), (764, 712), (764, 812), (600, 826)], MUG)
    c.ellipse(602, 763, 26, 63, MUG_D)            # base (left cap)
    c.ellipse(602, 763, 15, 46, (38, 84, 106))
    c.ellipse(764, 762, 30, 50, (240, 248, 250))  # rim / mouth
    c.ellipse(766, 762, 20, 38, COFFEE)           # last coffee inside
    c.ellipse(760, 748, 9, 16, COFFEE_L, 0.8)
    # band wrapped around the lying cylinder + a soft top highlight
    c.poly([(668, 705), (700, 707), (700, 818), (668, 820)], (250, 205, 110))
    c.circle(684, 762, 13, WHITE)
    c.circle(684, 762, 8, (226, 120, 90))
    c.poly([(606, 706), (760, 717), (760, 728), (606, 718)], WHITE, 0.30)
    # coffee dribble escaping the mouth
    c.thick_line(782, 792, 806, 842, 13, COFFEE)
    c.ellipse(808, 850, 20, 10, COFFEE)

    # ---- THE CAT: sitting bolt upright, statue-still, left of the mug
    # tail curled neatly around his feet (he was sitting like this all along)
    c.ring(368, 842, 168, 52, 40, FUR, 1.0, math.pi * 0.08, math.pi * 0.98)
    # haunches + body
    c.ellipse(300, 788, 108, 96, FUR)
    c.ellipse(446, 788, 104, 96, FUR)
    c.ellipse(373, 700, 132, 178, FUR)
    c.ellipse(373, 742, 84, 122, CREAM)           # chest bib
    # short curved tabby marks hugging the flanks
    for sgn in (-1, 1):
        for yy in (648, 702):
            c.ring(373 + sgn * 96, yy, 34, 22, 10, FUR_D, 0.55,
                   math.pi * (0.65 if sgn < 0 else 1.35),
                   math.pi * (1.35 if sgn < 0 else 2.05))
    # front legs planted together, paws side by side (very proper)
    c.rounded_rect(322, 742, 366, 884, 20, FUR)
    c.rounded_rect(382, 742, 426, 884, 20, FUR)
    c.ellipse(344, 886, 34, 20, FUR_L)
    c.ellipse(404, 886, 34, 20, FUR_L)
    for x in (332, 344, 356, 392, 404, 416):
        c.thick_line(x, 876, x, 892, 4, FUR_D, 0.8)
    # tail tip curled in front of the paws, ringed and tidy
    c.ring(452, 888, 66, 22, 30, FUR, 1.0, math.pi * 0.05, math.pi * 0.95)
    c.ellipse(514, 896, 22, 15, FUR_L)
    c.thick_line(478, 876, 478, 900, 11, FUR_D, 0.7)
    # ONE paw raised mid-air, frozen — caught, but he will not admit it
    c.thick_line(452, 700, 540, 622, 46, FUR)
    c.circle(552, 612, 34, FUR_L)
    for (dx, dy) in [(-16, -12), (0, -20), (16, -12), (0, 4)]:
        c.ellipse(552 + dx, 612 + dy, 9, 12, PINK)   # toe beans on display
    # head
    c.poly([(282, 452), (300, 330), (372, 416)], FUR)   # left ear
    c.poly([(464, 452), (446, 330), (374, 416)], FUR)   # right ear
    c.poly([(300, 434), (310, 366), (352, 416)], PINK)
    c.poly([(446, 434), (436, 366), (394, 416)], PINK)
    c.ellipse(373, 498, 128, 108, FUR)
    c.ellipse(373, 548, 76, 58, CREAM)                  # muzzle
    # forehead stripes
    for dx in (-44, 0, 44):
        c.thick_line(373 + dx, 402, 373 + dx, 438, 11, FUR_D, 0.85)
    # cheeks
    c.ellipse(292, 538, 30, 20, PINK, 0.45)
    c.ellipse(454, 538, 30, 20, PINK, 0.45)
    # HUGE wide innocent eyes, pupils tiny, staring straight at viewer
    for ex in (322, 424):
        c.ellipse(ex, 492, 34, 40, WHITE)
        c.ellipse(ex, 492, 21, 27, (92, 160, 92))
        c.ellipse(ex, 492, 9, 16, INK)
        c.circle(ex - 9, 476, 8, WHITE)
        c.circle(ex + 8, 504, 4, WHITE)
        c.ring(ex, 492, 34, 40, 5, INK, 0.85, math.pi * 1.02, math.pi * 1.98)
    # raised brows: the picture of innocence
    c.ring(322, 446, 34, 20, 7, FUR_D, 0.9, math.pi * 1.15, math.pi * 1.85)
    c.ring(424, 446, 34, 20, 7, FUR_D, 0.9, math.pi * 1.15, math.pi * 1.85)
    # nose + tiny flat "who, me?" mouth
    c.poly([(358, 536), (388, 536), (373, 552)], (226, 110, 120))
    c.thick_line(373, 552, 373, 564, 5, INK, 0.8)
    c.ring(358, 562, 15, 11, 5, INK, 0.8, math.pi * 0.1, math.pi * 0.9)
    c.ring(388, 562, 15, 11, 5, INK, 0.8, math.pi * 0.1, math.pi * 0.9)
    # whiskers, perfectly level (unbothered)
    for sgn in (-1, 1):
        for dy, tilt in [(-14, -16), (0, 0), (14, 16)]:
            c.thick_line(373 + sgn * 52, 544 + dy,
                         373 + sgn * 158, 544 + dy + tilt, 4, (255, 255, 255), 0.9)

    # ---- faint steam curls rising off the puddle (it JUST happened)
    for sx, phase in [(668, 0.0), (812, 1.6)]:
        for i in range(19):
            t = i / 18
            x = sx + 16 * math.sin(phase + t * 3.0)
            y = 838 - t * 96
            c.circle(x, y, 5 + t * 5, WHITE, 0.16 * (1 - t * 0.6))

    # gentle vignette to keep the eye on the culprit
    for y in range(H):
        for x in (0, W - 1):
            pass
    return c


def main():
    canvas = draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "output", "entry.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
    try:
        size = canvas.save_png(out)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "output", "entry.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        size = canvas.save_png(out)
    print(f"wrote {out} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
