"""Draws the README banner, card demo and share image into assets/. Usage: python3 src/art.py"""
import colorsys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import draw

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def cells(text):
    for i, ch in enumerate(text):
        for y, row in enumerate(FONT[ch].split()):
            for x, bit in enumerate(row):
                if bit == "1":
                    yield i, i * 6 + x, y


def scene(name, t, size):
    k = draw.Canvas()
    draw.SCENES[name](k, t % draw.N)
    im = k.im.resize((size, size), Image.NEAREST)
    return im.convert("RGB"), im.point(lambda v: 255 if v else 0, "L")


def save(frames, name, colors):
    """Rounded, transparent corners; one shared palette so colors never flicker."""
    w, h = frames[0].size
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 44, fill=255)
    mask = mask.resize((w, h)).point(lambda v: 255 if v > 127 else 0)
    picks = frames[:: max(1, len(frames) // 12)]
    strip = Image.new("RGB", (w, h * len(picks)))
    for i, f in enumerate(picks):
        strip.paste(f, (0, i * h))
    pal = strip.quantize(colors, dither=Image.Dither.NONE)
    clear, out = colors, []
    for f in frames:
        q = f.quantize(palette=pal, dither=Image.Dither.NONE)
        q.paste(clear, (0, 0), mask.point(lambda v: 255 - v))
        out.append(q)
    out[0].save(ASSETS / name, save_all=True, append_images=out[1:], duration=draw.MS, loop=0, transparency=clear, disposal=1)


def banner():
    import math
    W, H, S = 320, 104, 4
    stars = [((i * 73 + 11) % W, (i * 37 + 5) % 50, i % 4) for i in range(46)]
    cast = ["building", "spinning", "brainstorming", "sailing", "gardening", "shipping"]
    frames = []
    for t in range(draw.N):
        im = Image.new("RGB", (W, H), (20, 21, 34))
        d = ImageDraw.Draw(im)
        for x, y, kind in stars:
            glow = 70 + int(60 * (1 + math.sin(2 * math.pi * (t / draw.N + kind / 4))))
            d.point((x, y), (glow, glow - 10 if glow > 10 else 0, min(255, glow + 25)))
        title = "CODEX CARDS"
        x0 = (W - (len(title) * 6 - 1) * 4) // 2
        for i, x, y in cells(title):
            lift = round(1.5 * math.sin(2 * math.pi * (t / draw.N - i / 11)))
            d.rectangle([x0 + x * 4 + 1, 9 + y * 3 + lift + 1, x0 + x * 4 + 4, 9 + y * 3 + lift + 3], fill=(38, 40, 110))
        for i, x, y in cells(title):
            lift = round(1.5 * math.sin(2 * math.pi * (t / draw.N - i / 11)))
            r, g, b = colorsys.hsv_to_rgb(0.655 - 0.13 * (6 - y) / 6, 0.62 - 0.2 * (6 - y) / 6, 1.0)
            c = (int(r * 255), int(g * 255), int(b * 255))
            d.rectangle([x0 + x * 4, 9 + y * 3 + lift, x0 + x * 4 + 3, 9 + y * 3 + lift + 2], fill=c)
        sub = "ANIMATED DISCORD ART FOR CODEX"
        sx = (W - (len(sub) * 6 - 1)) // 2
        for _, x, y in cells(sub):
            d.point((sx + x, 39 + y), (176, 170, 190))
        for i, n in enumerate(cast):
            art, m = scene(n, t + i * 3, 48)
            im.paste(art, (8 + i * 51, 51), m)
        frames.append(im.resize((W * S, H * S), Image.NEAREST))
    save(frames, "banner.gif", 120)


def card():
    W, H = 880, 330
    f = lambda s, i=0: ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", s, index=i)
    mono = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 22)
    story = [("edit", "editing code", "building", "Building"), ("search", "searching files", "sleuthing", "On the case"),
             ("shell", "running a command", "spinning", "Spinning things up"), ("web", "searching the web", "sailing", "Sailing the web"),
             ("team", "using subagents", "conducting", "Leading the team"), ("...", "thinking it over", "brainstorming", "Brainstorming")]
    frames = []
    for s, (tool, doing, art_name, text) in enumerate(story):
        for t in range(draw.N):
            im = Image.new("RGB", (W, H), (20, 21, 34))
            d = ImageDraw.Draw(im)
            d.ellipse([34, 31, 46, 43], fill=(108, 146, 255) if t % 8 < 5 else (52, 66, 130))
            d.text((60, 24), tool, font=mono, fill=(250, 212, 120))
            d.text((60 + d.textlength(tool, mono) + 18, 24), f"Codex is {doing}", font=mono, fill=(165, 160, 180))
            d.rounded_rectangle([28, 70, W - 28, H - 28], 20, fill=(49, 51, 56))
            d.text((54, 88), "Playing", font=f(22, 10), fill=(219, 222, 225))
            art, m = scene(art_name, t, 144)
            im.paste(art, (54, 134), m)
            d.text((226, 146), "Codex", font=f(30, 1), fill=(255, 255, 255))
            d.text((226, 188), f"{text} with GPT-6.3 Astra", font=f(25), fill=(219, 222, 225))
            d.text((226, 223), "1.2M tokens today", font=f(25), fill=(181, 186, 193))
            sec = 760 + (s * draw.N + t) * draw.MS // 1000
            d.text((226, 256), f"{sec // 60}:{sec % 60:02d}", font=mono, fill=(110, 200, 130))
            frames.append(im)
    save(frames, "card.gif", 160)


def social():
    """The 1280 x 640 image shown when the repo is shared (set in the repo's settings)."""
    W, H, S = 320, 160, 4
    im = Image.new("RGB", (W, H), (20, 21, 34))
    d = ImageDraw.Draw(im)
    for i in range(90):
        x, y, glow = (i * 73 + 11) % W, (i * 47 + 5) % 96, 80 + (i * 29) % 110
        d.point((x, y), (glow, glow - 8, min(255, glow + 25)))
    title = "CODEX CARDS"
    x0 = (W - (len(title) * 6 - 1) * 4) // 2
    for dx, dy, shade in ((1, 1, True), (0, 0, False)):
        for _, x, y in cells(title):
            r, g, b = colorsys.hsv_to_rgb(0.655 - 0.13 * (6 - y) / 6, 0.62 - 0.2 * (6 - y) / 6, 1.0)
            c = (38, 40, 110) if shade else (int(r * 255), int(g * 255), int(b * 255))
            d.rectangle([x0 + x * 4 + dx, 16 + y * 4 + dy, x0 + x * 4 + 3 + dx, 16 + y * 4 + 3 + dy], fill=c)
    for row, text in enumerate(("CODEX ON DISCORD", "NOW ANIMATED")):
        sx = (W - (len(text) * 6 - 1)) // 2
        for _, x, y in cells(text):
            d.point((sx + x, 54 + row * 12 + y), (196, 190, 210) if row == 0 else (150, 240, 232))
    for i, (n, t) in enumerate((("building", 9), ("spinning", 5), ("brainstorming", 5), ("sailing", 6), ("gardening", 13), ("shipping", 5))):
        art, m = scene(n, t, 48)
        im.paste(art, (8 + i * 51, 96), m)
    im.resize((W * S, H * S), Image.NEAREST).save(ASSETS / "social.png", optimize=True)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    banner()
    card()
    social()
    for p in sorted(ASSETS.glob("*.gif")):
        print(p.name, Image.open(p).size, f"{p.stat().st_size // 1024} KB")
