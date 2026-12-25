"""Draws transparent pixel-art scenes of the little Codex cloud for a Discord card.

48x48 pixel grid, scaled 10x to 480x480. Usage: python3 src/draw.py [scene ...]
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

G, SCALE, N, MS = 48, 10, 16, 90
OUT = Path(__file__).resolve().parent.parent / "gifs"

COLORS = {
    "none": (255, 0, 255), "n": (22, 24, 66), "u": (92, 132, 250), "ul": (158, 192, 255), "ud": (64, 88, 214),
    "up": (128, 104, 232), "s": (30, 34, 98), "cy": (160, 250, 240), "k": (24, 22, 30), "w": (250, 248, 242),
    "g1": (208, 212, 222), "g2": (142, 150, 168), "g3": (84, 92, 112), "g4": (50, 56, 74), "r": (232, 76, 80),
    "o": (248, 154, 56), "y": (254, 216, 88), "gr": (108, 204, 116), "grd": (56, 142, 84), "b": (96, 176, 240),
    "bd": (48, 104, 190), "p": (176, 120, 236), "pk": (250, 158, 196), "br": (152, 100, 62), "brd": (100, 64, 42),
    "cr": (246, 228, 186), "t": (76, 206, 196),
}
IDX = {name: i for i, name in enumerate(COLORS)}
PALETTE = [v for rgb in COLORS.values() for v in rgb]


class Canvas:
    def __init__(self):
        self.im = Image.new("P", (G, G), 0)
        self.im.putpalette(PALETTE)
        self.d = ImageDraw.Draw(self.im)

    def r(self, x, y, w, h, c):
        if round(w) > 0 and round(h) > 0:
            x, y = round(x), round(y)
            self.d.rectangle([x, y, x + round(w) - 1, y + round(h) - 1], fill=IDX[c])

    def p(self, x, y, c):
        self.r(x, y, 1, 1, c)

    def box(self, x, y, w, h, c, edge="n"):
        self.r(x, y, w, h, edge)
        self.r(x + 1, y + 1, w - 2, h - 2, c)

    def line(self, x1, y1, x2, y2, c, w=1):
        steps = int(max(abs(x2 - x1), abs(y2 - y1))) or 1
        for i in range(steps + 1):
            self.r(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps, w, w, c)

    def disc(self, cx, cy, rad, c):
        for y in range(max(0, int(cy - rad)), min(G, int(cy + rad) + 2)):
            for x in range(max(0, int(cx - rad)), min(G, int(cx + rad) + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad:
                    self.p(x, y, c)

    def art(self, x, y, rows, key):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in key:
                    self.p(x + i, y + j, key[ch])

    def spark(self, x, y, c, big=True):
        self.p(x, y, "w" if big else c)
        if big:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                self.p(x + dx, y + dy, c)


def wave(t, amp=1.0, cycles=1, phase=0.0):
    return amp * math.sin(2 * math.pi * (t / N * cycles + phase))


PUFFS = ((10.5, 4.2, 4), (17, 5, 3.8), (4.6, 7.6, 3.8), (3.6, 12.6, 3.4), (21, 10, 3.8), (7.5, 15.2, 3.2), (13.5, 15.4, 3.2), (19, 14.6, 3.4), (12, 10, 7))


def cloud(k, x, y, scale=1.0):
    for cx, cy, r in PUFFS:
        k.disc(x + cx * scale, y + cy * scale, r * scale + 1, "n")
    for cx, cy, r in PUFFS:
        k.disc(x + cx * scale, y + cy * scale, r * scale, "u")


def buddy(k, x, y, face="prompt", arm_l=0, arm_r=0, step=None, look=0, body=True):
    """Head box is 24 x 18 with its top-left at (x, y); whole figure is about 29 tall.
    arm_* is a vertical offset, negative raises it, None hides it."""
    x, y = round(x), round(y)
    if body:
        for i, fx in enumerate((x + 7, x + 13)):
            lift = 1 if step is not None and (i + step) % 2 == 0 else 0
            k.r(fx, y + 24 - lift, 4, 4, "n"), k.r(fx + 1, y + 24 - lift, 2, 3, "ud")
        k.r(x + 6, y + 17, 12, 8, "n"), k.r(x + 7, y + 17, 10, 7, "u"), k.r(x + 7, y + 22, 10, 2, "ud")
        k.p(x + 9, y + 19, "cy"), k.p(x + 10, y + 20, "cy"), k.p(x + 9, y + 21, "cy"), k.r(x + 12, y + 21, 3, 1, "cy")
    cloud(k, x, y)
    k.r(x + 9, y + 1, 3, 1, "ul"), k.r(x + 8, y + 2, 2, 1, "ul"), k.r(x + 2, y + 6, 2, 2, "ul"), k.r(x + 16, y + 2, 2, 1, "ul"), k.r(x + 21, y + 8, 2, 1, "ul")
    k.r(x + 2, y + 14, 3, 1, "up"), k.r(x + 6, y + 17, 4, 1, "up"), k.r(x + 12, y + 17, 4, 1, "ud"), k.r(x + 18, y + 16, 4, 1, "ud"), k.r(x + 22, y + 12, 2, 1, "ud")
    k.r(x + 5, y + 6, 14, 9, "n"), k.r(x + 4, y + 7, 16, 7, "n"), k.r(x + 5, y + 7, 14, 7, "s")
    f = x + look
    if face == "prompt":
        k.p(f + 7, y + 8, "cy"), k.p(f + 8, y + 9, "cy"), k.p(f + 9, y + 10, "cy"), k.p(f + 8, y + 11, "cy"), k.p(f + 7, y + 12, "cy")
        k.r(f + 12, y + 12, 4, 1, "cy")
    elif face == "blink":
        k.r(f + 6, y + 10, 4, 1, "cy"), k.r(f + 14, y + 10, 4, 1, "cy")
    elif face == "happy":
        for ex in (f + 7, f + 14):
            k.p(ex - 1, y + 11, "cy"), k.r(ex, y + 10, 2, 1, "cy"), k.p(ex + 2, y + 11, "cy")
    elif face == "sleep":
        for ex in (f + 7, f + 14):
            k.p(ex - 1, y + 10, "cy"), k.r(ex, y + 11, 2, 1, "cy"), k.p(ex + 2, y + 10, "cy")
    elif face == "wide":
        for ex in (f + 7, f + 14):
            k.r(ex, y + 8, 3, 5, "cy"), k.r(ex + 1, y + 10, 1, 2, "s")
    elif face == "down":
        k.r(f + 7, y + 11, 3, 2, "cy"), k.r(f + 14, y + 11, 3, 2, "cy")
    elif face == "up":
        k.r(f + 7, y + 8, 3, 2, "cy"), k.r(f + 14, y + 8, 3, 2, "cy")
    if body and arm_l is not None:
        k.r(x + 2, y + 18 + arm_l, 5, 5, "n"), k.r(x + 3, y + 19 + arm_l, 3, 3, "u")
    if body and arm_r is not None:
        k.r(x + 17, y + 18 + arm_r, 5, 5, "n"), k.r(x + 18, y + 19 + arm_r, 3, 3, "u")


def blink(t, base="prompt"):
    return "blink" if t in (10, 11) else base


def pondering(k, t):
    buddy(k, 1, 19, "up" if t > 8 else blink(t), arm_r=-3 if t % 8 < 4 else -2)
    k.disc(28, 19, 1.5, "w"), k.disc(32, 15, 2.2, "w")
    k.r(27, 2, 20, 10, "w"), k.r(29, 0, 16, 13, "w")
    if t < 9:
        for i in range(3):
            on = (t // 2) % 3 == i
            k.r(31 + i * 5, 6 - on, 3, 3, "ud" if on else "g2")
    else:
        k.disc(37, 5, 3.6, "y"), k.r(36, 9, 3, 2, "g2"), k.p(35, 4, "w")
        if t % 2:
            for x, y in ((31, 5), (43, 5), (32, 1), (42, 1)):
                k.p(x, y, "o")


def brainstorming(k, t):
    flash = t in (4, 5, 11, 12)
    buddy(k, 12, 18, "wide" if flash else "prompt", arm_l=-2 if flash else 0, arm_r=-2 if flash else 0)
    for cx, cy, r in ((10, 8, 5), (18, 6, 6), (27, 6, 6), (36, 8, 5), (23, 9, 5)):
        k.disc(cx, cy, r, "w" if flash else "g3")
    for cx, cy, r in ((12, 6, 3), (20, 4, 3.5), (30, 5, 3.5)):
        k.disc(cx, cy, r, "y" if flash else "g2")
    if flash:
        for x in (4, 40):
            k.art(x, 14, ["..yy", ".yy.", "yyyy", "..yy", ".yy.", ".y..", "y..."], {"y": "y"})
    for i in range(7):
        k.r((3, 7, 11, 36, 39, 43, 46)[i], 15 + (t * 3 + i * 9) % 28, 1, 3, "b")


def stargazing(k, t):
    k.disc(38, 9, 7, "y"), k.disc(41, 7, 6, "none")
    for i, (x, y) in enumerate(((5, 6), (14, 3), (25, 8), (44, 24), (4, 24), (33, 24), (20, 14))):
        k.spark(x, y, "y" if i % 2 else "ul", (t + i * 5) % 8 < 4)
    q = t - 3
    if 0 <= q < 7:
        k.line(28 - q * 3, 2 + q * 1.5, 32 - q * 3, q * 1.5, "w"), k.p(28 - q * 3, 2 + q * 1.5, "y")
    buddy(k, 8, 17, "up" if t % 16 > 2 else "blink", arm_r=-1)
    k.r(0, 45, 48, 3, "grd"), k.r(0, 45, 48, 1, "gr")


def typing(k, t):
    buddy(k, 12, 9, "down" if t != 11 else "blink", arm_l=None, arm_r=None)
    k.box(8, 28, 32, 14, "g3"), k.r(10, 30, 28, 10, "g4")
    k.p(20, 33, "cy"), k.p(21, 34, "cy"), k.p(20, 35, "cy"), k.r(24, 36, 4 if t % 8 < 4 else 0, 1, "cy")
    k.r(5, 42, 38, 3, "g2"), k.r(5, 42, 38, 1, "g1")
    a, b = (0, 2) if t % 2 else (2, 0)
    k.r(6, 36 + a, 5, 5, "n"), k.r(7, 37 + a, 3, 3, "u"), k.r(37, 36 + b, 5, 5, "n"), k.r(38, 37 + b, 3, 3, "u")
    for i, (g, c) in enumerate(((["{"], "y"), (["}"], "t"), (["/"], "pk"), (["#"], "gr"))):
        q = (t + i * 4) % N
        shapes = {"{": [".xx", ".x.", "x..", ".x.", ".xx"], "}": ["xx.", ".x.", "..x", ".x.", "xx."], "/": ["..x", ".x.", ".x.", "x..", "x.."], "#": ["x.x", "xxx", "x.x", "xxx", "x.x"]}
        if q < 13:
            k.art((3, 41, 7, 37)[i] + round(wave(q, 1)), 22 - q * 1.4, shapes[g[0]], {"x": c})


def building(k, t):
    stack = t // 4
    buddy(k, 0, 19, "happy" if t > 13 else "prompt", arm_r=-3)
    k.r(3, 21, 18, 3, "y"), k.r(5, 17, 14, 4, "y"), k.r(10, 16, 4, 5, "o"), k.r(1, 23, 22, 2, "o")
    colors = ("r", "gr", "p", "b")
    for i in range(4):
        rest = 39 - i * 7
        if i < stack or (i == stack and t % 4 == 3):
            y = rest
        elif i == stack:
            y = rest - (3 - t % 4) * 7
        else:
            continue
        x = 28 + (i % 2) * 2
        k.box(x, y, 15, 7, colors[i]), k.r(x + 3, y - 1, 3, 1, "n"), k.r(x + 9, y - 1, 3, 1, "n"), k.r(x + 2, y + 2, 9, 1, "w")
    k.r(24, 46, 24, 1, "g3")


def welding(k, t):
    on = t % 8 < 6
    buddy(k, 1, 17, "prompt", arm_r=-1)
    up = 0 if on else -5
    k.r(5, 23 + up, 17, 11, "g3"), k.r(6, 24 + up, 15, 9, "g2"), k.r(8, 26 + up, 11, 4, "k"), k.r(9, 27 + up, 3, 1, "y" if on else "g3")
    k.line(22, 38, 31, 35, "g4", 2), k.r(30, 34, 3, 2, "o")
    k.r(28, 39, 19, 4, "g2"), k.r(28, 39, 19, 1, "g1"), k.r(31, 43, 3, 4, "g3"), k.r(41, 43, 3, 4, "g3")
    if on:
        k.disc(34, 37, 2 + t % 2, "w")
        for i in range(9):
            a = math.pi * (i * 0.11 + 0.05)
            d = 3 + (t * 3 + i * 5) % 14
            k.r(34 + math.cos(a) * d, 37 - math.sin(a) * d, 2 if d < 8 else 1, 1, ("y", "o", "w")[i % 3])
    else:
        k.r(33, 38, 4, 2, "o")


def gardening(k, t):
    grow = min(12, t)
    buddy(k, 0, 17, "happy" if t > 11 else "down", arm_r=-3, look=1)
    k.box(21, 27, 9, 8, "t"), k.line(30, 30, 35, 26, "g2", 2), k.r(34, 24, 3, 4, "g2")
    for i in range(5):
        k.r(36 + i % 3 * 2, 27 + (t * 2 + i * 4) % 14, 1, 2, "b")
    k.box(32, 40, 13, 7, "o"), k.r(31, 39, 15, 2, "br")
    k.r(38, 39 - grow, 1, grow, "grd")
    if grow > 4:
        k.r(35, 36, 3, 2, "gr"), k.r(39, 34, 3, 2, "gr")
    if grow > 8:
        k.r(35, 31, 3, 2, "gr")
    if grow > 10:
        cy = 39 - grow
        for dx, dy in ((0, -2), (2, 0), (-2, 0), (0, 2)):
            k.disc(38 + dx, cy + dy, 1.5, "pk")
        k.disc(38, cy, 1, "y")


def reading(k, t):
    look = -1 if t < 8 else 1
    buddy(k, 12, 6, "blink" if t == 7 else "down", arm_l=None, arm_r=None, look=look)
    k.r(4, 29, 40, 14, "r"), k.r(6, 28, 17, 13, "w"), k.r(25, 28, 17, 13, "w"), k.r(23, 29, 2, 13, "g1")
    for j in range(4):
        k.r(8, 31 + j * 2 + j // 2, 13 - (j % 2) * 4, 1, "g2"), k.r(27, 31 + j * 2 + j // 2, 13 - ((j + 1) % 2) * 4, 1, "g2")
    if 11 <= t <= 14:
        q = t - 11
        x = (34, 26, 17, 9)[q]
        k.r(min(x, 24), (26, 23, 23, 26)[q], abs(24 - x) + 1, 14, "cr")
    for x in (2, 41):
        k.r(x, 34, 5, 5, "n"), k.r(x + 1, 35, 3, 3, "u")


def exploring(k, t):
    b = 1 if t % 8 < 4 else 0
    k.art(29, 5, ["....w.....", "...www....", "..wwwww...", ".ggggggg..", "ggggggggg.", "gggggggggg"], {"w": "w", "g": "g3"})
    k.r(26, 11, 20, 4, "g3")
    buddy(k, 2, 16 - b, blink(t), arm_r=-2, step=t // 2, look=1)
    k.r(6, 16 - b, 16, 3, "br"), k.r(9, 12 - b, 10, 4, "br"), k.r(9, 15 - b, 10, 1, "brd"), k.r(3, 18 - b, 22, 2, "br")
    k.r(22, 30 - b, 15, 10, "cr"), k.r(22, 30 - b, 15, 1, "br"), k.r(22, 39 - b, 15, 1, "br"), k.r(27, 31 - b, 1, 8, "br"), k.r(32, 31 - b, 1, 8, "br")
    for i, (x, y) in enumerate(((24, 36), (26, 34), (29, 35), (31, 33))):
        if t // 3 >= i:
            k.p(x, y - b, "r")
    if t > 11:
        k.art(33, 32 - b, ["x.x", ".x.", "x.x"], {"x": "r"})
    k.r(0, 44, 48, 3, "grd"), k.r(0, 44, 48, 1, "gr")
    for i in range(4):
        k.r((i * 13 - t * 13 // N) % 52 - 2, 42, 2, 2, "gr")


def sleuthing(k, t):
    mx = 33 + round(wave(t, 5))
    for i in range(4):
        x = 27 + i * 5
        near = abs(x + 1 - mx) < 5
        k.r(x, 41 - (i % 2) * 3, 3, 2, "o" if near else "g3"), k.r(x, 38 - (i % 2) * 3, 1, 2, "o" if near else "g3"), k.r(x + 2, 38 - (i % 2) * 3, 1, 2, "o" if near else "g3")
    buddy(k, 0, 17, blink(t), arm_r=-1, look=1 if mx > 33 else 0)
    k.r(3, 18, 19, 3, "br"), k.r(6, 14, 13, 4, "br"), k.r(10, 12, 5, 2, "brd"), k.r(1, 20, 6, 2, "brd"), k.r(18, 20, 7, 2, "brd")
    for i in range(3):
        k.r(7 + i * 4, 15, 2, 2, "cr")
    for a in range(0, 360, 8):
        k.r(mx + math.cos(math.radians(a)) * 6, 35 + math.sin(math.radians(a)) * 6, 2, 2, "g2")
    k.r(mx - 3, 31, 3, 1, "w"), k.line(mx - 4, 39, 22, 40, "brd", 2)


def treadmill(k, t):
    b = 1 if t % 4 < 2 else 0
    buddy(k, 8, 9 - b, "prompt" if t % 8 < 6 else "blink", arm_l=-2 if t % 4 < 2 else 1, arm_r=1 if t % 4 < 2 else -2, step=t // 2)
    k.r(10, 12 - b, 20, 3, "r"), k.r(10, 13 - b, 20, 1, "w")
    k.r(4, 39, 36, 5, "g4"), k.r(4, 39, 36, 1, "g2")
    for i in range(7):
        k.r(4 + (i * 6 - t * 3) % 36, 41, 2, 1, "g1")
    k.line(38, 39, 42, 20, "g3", 2), k.r(34, 18, 11, 6, "g4"), k.r(35, 19, 9, 4, "s")
    for i in range(7):
        k.p(36 + i, 21 + round(math.sin(i + t)), "gr")
    for i in range(3):
        q = (t * 2 + i * 5) % 16
        k.r(6 - q * 0.4, 18 + i * 6, 4, 1, "g1")
        if q < 8:
            k.r(7 - q * 0.6, 12 + i * 3 + q * 0.5, 1, 2, "b")


def controls(k, t):
    a = t % 8 < 4
    buddy(k, 12, 5, blink(t, "prompt"), arm_l=-1 if a else 2, arm_r=2 if a else -1)
    k.r(3, 31, 42, 14, "g4"), k.r(3, 31, 42, 2, "g2"), k.r(5, 45, 38, 2, "n")
    for i in range(5):
        k.r(16 + i * 4, 35, 2, 2, ("r", "y", "gr", "b", "pk")[(i + t // 2) % 5])
    k.r(16, 39, 18, 4, "s")
    for i in range(18):
        k.p(16 + i, 41 + round(1.3 * math.sin((i + t * 2) * 0.8)), "cy")
    for x, up in ((9, a), (38, not a)):
        y = 24 if up else 29
        k.line(x, 35, x, y + 2, "g1", 2), k.disc(x + 0.5, y, 2.3, "r"), k.r(x - 2, 35, 6, 2, "n")


def spinning(k, t):
    b = 1 if t % 4 < 2 else 0
    buddy(k, 12, 6 + b, "happy", arm_l=1, arm_r=-4 if b else -2)
    k.r(16, 4 + b, 16, 2, "g2"), k.r(13, 6 + b, 3, 2, "g2"), k.r(32, 6 + b, 3, 2, "g2"), k.r(11, 8 + b, 2, 5, "g2"), k.r(35, 8 + b, 2, 5, "g2"), k.box(9, 12 + b, 5, 9, "r"), k.box(34, 12 + b, 5, 9, "r")
    k.r(2, 32, 44, 13, "g3"), k.r(2, 32, 44, 1, "g1"), k.r(4, 45, 40, 2, "n")
    for cx, c in ((12, "r"), (35, "y")):
        k.disc(cx, 38.5, 5.4, "k"), k.disc(cx, 38.5, 2, c)
        ang = t / N * 2 * math.pi * 2
        k.p(cx + math.cos(ang) * 4, 38.5 + math.sin(ang) * 4, "g1"), k.p(cx - math.cos(ang) * 4, 38.5 - math.sin(ang) * 4, "g1")
    for i in range(3):
        h = 2 + (t * (i + 2) + i * 3) % 7
        k.r(20 + i * 3, 43 - h, 2, h, ("gr", "y", "pk")[i])
    for i, x in enumerate((4, 42)):
        q = (t + i * 8) % N
        if q < 13:
            k.art(x + round(wave(q, 1)), 24 - q, [".xx", ".x.", ".x.", "xx.", "xx."], {"x": ("t", "pk")[i]})


def testing(k, t):
    buddy(k, 0, 17, "happy" if t > 12 else blink(t), arm_r=-2, look=1)
    k.r(26, 9, 20, 34, "n"), k.r(27, 10, 18, 32, "br"), k.r(29, 13, 14, 27, "w"), k.r(32, 8, 8, 4, "g2")
    for i in range(4):
        y = 16 + i * 6
        k.r(30, y, 4, 4, "g1"), k.r(36, y + 1, 6, 1, "g2")
        if t >= 2 + i * 3:
            k.r(30, y, 4, 4, "gr"), k.p(31, y + 2, "w"), k.p(32, y + 1, "w"), k.p(30, y + 1, "w")
    y = 17 + min(3, max(0, (t - 1) // 3)) * 6
    k.line(24, y + 6, 32, y + 1, "y", 2), k.p(33, y, "k")


def surfing(k, t):
    b = round(wave(t, 2))
    buddy(k, 11, 5 + b, "none", arm_l=-2 - b, arm_r=-2 + b)
    k.r(15, 11 + b, 7, 5, "k"), k.r(24, 11 + b, 7, 5, "k"), k.r(15, 11 + b, 16, 1, "k"), k.r(16, 12 + b, 2, 1, "ul"), k.r(25, 12 + b, 2, 1, "ul")
    k.r(5, 33 + b, 34, 3, "o"), k.r(8, 36 + b, 27, 1, "r"), k.r(3, 32 + b, 4, 2, "o"), k.r(15, 33 + b, 3, 3, "w")
    for x in range(48):
        h = 37 + b * 0.5 + 1.6 * math.sin((x + t * 3) * 2 * math.pi / 24)
        k.r(x, h, 1, 47 - h, "t"), k.r(x, h, 1, 2, "w" if (x + t * 3) % 24 < 11 else "cy")
        if (x + t * 3) % 12 < 5:
            k.p(x, h + 5, "cy")


def sailing(k, t):
    b = round(wave(t, 1))
    k.disc(40, 7, 4.5, "y")
    k.r(33, 8 + b, 2, 27, "brd")
    for i in range(18):
        k.r(35, 10 + b + i, 1 + i * 0.6 + wave(t, 1), 1, "w" if i % 6 < 4 else "r")
    k.r(29, 6 + b, 5, 3, "gr")
    buddy(k, 4, 8 + b, blink(t), arm_r=-1, look=1)
    k.r(8, 8 + b, 16, 3, "w"), k.r(10, 5 + b, 12, 3, "w"), k.r(8, 11 + b, 16, 1, "bd")
    for i in range(8):
        k.r(3 + i, 33 + b + i, 43 - i * 2, 1, "br" if i else "brd")
    for x in range(48):
        h = 39 + 1.4 * math.sin((x + t * 1.5) * 2 * math.pi / 24)
        k.r(x, h, 1, 47 - h, "b"), k.r(x, h, 1, 1, "w")


def mini(k, x, y, face=0):
    for cx, cy, r in ((3, 3, 2.6), (6, 2.5, 2.8), (8.5, 3.5, 2.4), (5.5, 4.5, 3)):
        k.disc(x + cx, y + cy, r + 0.9, "n")
    for cx, cy, r in ((3, 3, 2.6), (6, 2.5, 2.8), (8.5, 3.5, 2.4), (5.5, 4.5, 3)):
        k.disc(x + cx, y + cy, r, "u")
    k.r(x + 2, y + 2, 7, 4, "s"), k.p(x + 3, y + 3 + face, "cy"), k.p(x + 7, y + 3 + face, "cy")


def conducting(k, t):
    a = t % 8 < 4
    buddy(k, 12, 2, "happy", arm_l=-4 if a else 0, arm_r=0 if a else -4)
    k.r(17, 20, 14, 7, "k"), k.r(22, 20, 4, 5, "w"), k.p(23, 21, "r"), k.p(24, 21, "r")
    y = 23 if a else 18
    k.line(34, y, 40, y - 5, "w")
    for i in range(4):
        hop = round(abs(wave(t, 3, 2, i * 0.25)))
        mini(k, 1 + i * 12, 38 - hop, i % 2)
    for i in range(4):
        q = (t + i * 4) % N
        if q < 11:
            k.art((3, 14, 32, 43)[i], 33 - q, [".x", ".x", "xx"], {"x": ("y", "pk", "t", "gr")[i]})


def painting(k, t):
    buddy(k, 0, 17, blink(t), arm_r=-2 + round(wave(t, 2, 2)), look=1)
    k.r(4, 17, 15, 3, "r"), k.r(6, 14, 12, 3, "r"), k.r(10, 12, 2, 2, "r")
    k.line(28, 14, 25, 46, "br", 2), k.line(44, 14, 46, 46, "br", 2)
    k.r(25, 12, 22, 21, "brd"), k.r(27, 14, 18, 17, "w")
    n = t / (N - 1)
    if n > 0.1:
        k.r(27, 14, 18, 10, "b")
    if n > 0.3:
        k.disc(40, 18, 2.6, "y")
    if n > 0.5:
        k.r(27, 25, 18, 6, "gr")
    if n > 0.7:
        for i in range(5):
            k.r(33 - i, 20 + i, 1 + i * 2, 1, "p")
    bx, by = 30 + round(wave(t, 5, 2)), 24 + round(wave(t, 4, 1, 0.2))
    k.line(22, 35, bx, by, "br"), k.r(bx, by - 1, 2, 2, ("r", "y", "gr", "p")[t // 4])


def tinkering(k, t):
    a = t / N * math.pi / 2
    for cx, cy, r, ang, c in ((37, 14, 7, a, "g2"), (41, 31, 5, 0.3 - a * 1.5, "o")):
        k.disc(cx, cy, r, c)
        for i in range(8):
            q = ang + i * math.pi / 4
            k.r(cx + math.cos(q) * (r + 1) - 1, cy + math.sin(q) * (r + 1) - 1, 3, 3, c)
        k.disc(cx, cy, r * 0.35, "none")
    w = t % 8 < 4
    buddy(k, 2, 17, blink(t), arm_r=-3 if w else 0, look=1)
    y = 30 if w else 34
    k.line(23, y + 3, 32, y - 6, "g1", 2), k.r(31, y - 10, 2, 4, "g1"), k.r(35, y - 10, 2, 4, "g1"), k.r(31, y - 7, 6, 2, "g1")
    k.box(28, 39, 18, 8, "r"), k.r(34, 37, 6, 2, "n"), k.r(35, 42, 4, 2, "y")


def juggling(k, t):
    d = t % 8 < 4
    buddy(k, 12, 18, "up", arm_l=-3 if d else 0, arm_r=0 if d else -3, look=round(wave(t, 1)))
    for i, c in enumerate(("r", "y", "gr", "pk")):
        q = (t / N + i / 4) % 1
        if q < 0.7:
            u = q / 0.7
            x, y = 8 + u * 31, 34 - 29 * 4 * u * (1 - u)
        else:
            u = (q - 0.7) / 0.3
            x, y = 39 - u * 31, 34 + 5 * 4 * u * (1 - u)
        k.disc(x + 0.5, y, 2.6, c), k.p(x - 1, y - 1, "w")


def packing(k, t):
    shut = t > 11
    buddy(k, 12, 4 + (2 if shut else 0), "happy" if shut else "down", arm_l=2, arm_r=2)
    k.box(7, 33, 34, 13, "br"), k.r(12, 34, 3, 11, "brd"), k.r(33, 34, 3, 11, "brd")
    if shut:
        k.box(7, 30, 34, 5, "br"), k.r(20, 33, 3, 3, "y"), k.r(26, 33, 3, 3, "y")
        if t < 14:
            k.p(4, 30, "w"), k.p(43, 30, "w"), k.p(3, 34, "w"), k.p(44, 34, "w")
    else:
        for i, c in enumerate(("w", "y", "pk")):
            q = t - i * 3
            if 0 <= q < 5:
                x = (2, 40, 3)[i] + (0, 0, 0)[i]
                k.box(x + (18 - x) * q / 5, 20 + q * 2.6 - 7 * math.sin(math.pi * q / 5), 7, 6, c)
            elif q >= 5:
                k.r(16 + i * 6, 31, 5, 3, c)


def waiting(k, t):
    b = 1 if t % 8 < 4 else 0
    buddy(k, 2, 18 - b, blink(t), arm_r=None)
    ay = 28 - b if t % 4 < 2 else 31 - b
    k.line(19, 37 - b, 26, ay + 3, "n", 3), k.line(20, 38 - b, 27, ay + 3, "u"), k.r(26, ay, 5, 5, "n"), k.r(27, ay + 1, 3, 3, "u")
    j = -1 if t % 8 > 4 else 0
    k.r(28, 3 + j, 18, 14, "w"), k.r(30, 1 + j, 14, 18, "w"), k.r(28, 18 + j, 5, 3, "w")
    k.art(34, 4 + j, [".xxxx.", "xx..xx", "....xx", "...xx.", "..xx..", "..xx..", "......", "..xx..", "..xx.."], {"x": "ud"})


def shipping(k, t):
    y = 1 + round(wave(t, 1))
    s = round(wave(t, 2, 1, 0.25))
    for i in range(5):
        k.disc((4, 42, 8, 45, 2)[i], (i * 13 - t * 3) % 60 - 6, (2.4, 3, 2, 2.2, 1.8)[i], "g1")
    for i in range(13):
        h = round(math.sqrt(max(0, 1 - ((i - 6) / 6.5) ** 2)) * 9)
        k.r(5 + i * 3 + s, y + 10 - h, 3, h, ("r", "w")[i // 2 % 2])
    for x in (6, 18, 29, 42):
        k.line(x + s, y + 10, 24 + (x - 24) * 0.35 + s, y + 19, "g2")
    buddy(k, 12 + s, y + 13, "happy", arm_l=2, arm_r=2, body=False)
    k.box(14 + s, y + 31, 20, 13, "br"), k.r(22 + s, y + 32, 4, 11, "cr"), k.art(16 + s, y + 35, ["x.x", "xxx", ".x."], {"x": "w"})


def napping(k, t):
    b = 1 if t < 8 else 0
    k.disc(24, 30, 15.5, "y"), k.disc(24, 21, 15, "none")
    buddy(k, 12, 16 + b, "sleep", body=False)
    k.r(17, 14 + b, 14, 4, "p"), k.r(22, 10 + b, 10, 4, "p"), k.r(30, 12 + b, 5, 4, "p"), k.disc(36, 17 + b, 1.8, "w"), k.r(16, 17 + b, 17, 2, "w")
    big, small = ["xxxx", "..x.", ".x..", "xxxx"], ["xxx", ".x.", "xxx"]
    for i in range(3):
        q = (t + i * 5) % N
        if q < 14:
            k.art(37 + q // 3 + round(wave(q, 1)), 14 - q, big if q > 5 else small, {"x": "ul"})
    for i, (x, y) in enumerate(((5, 8), (11, 3), (4, 22), (44, 32), (3, 38))):
        k.spark(x, y, "y", (t + i * 5) % 8 < 4)


SCENES = {f.__name__: f for f in (
    pondering, brainstorming, stargazing, typing, building, welding, gardening, reading, exploring, sleuthing, treadmill, controls,
    spinning, testing, surfing, sailing, conducting, painting, tinkering, juggling, packing, waiting, shipping, napping)}


def render(name):
    frames = []
    for t in range(N):
        k = Canvas()
        SCENES[name](k, t)
        frames.append(k.im.resize((G * SCALE, G * SCALE), Image.NEAREST))
    path = OUT / f"{name}.gif"
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=MS, loop=0, transparency=0, disposal=2, optimize=False)
    return path


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in sys.argv[1:] or SCENES:
        path = render(name)
        gif = Image.open(path)
        clear = gif.convert("RGBA").getchannel("A").getextrema()[0] == 0
        assert clear, f"{name} has no transparent background"
        print(f"{name:14} {path.stat().st_size // 1024} KB")
