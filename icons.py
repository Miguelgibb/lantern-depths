"""Draws the lantern icon in every size the app and the website need."""
from PIL import Image
import os
ROWS = ["................","......oooo......",".....o....o.....",".....o....o.....","....bbbbbbbb....","...bggggggggb...","....bbbbbbbb....","....bpyyyypb....",
        "....byywwyyb....","....byywwyyb....","....byowwoyb....","....bpooooPb....","....bbbbbbbb....","...bggggggggb...","...bbbbbbbbbb...","................"]
PAL = dict(o="#c98a2b", b="#2b1f14", g="#d8902b", p="#ffb04e", P="#ffb04e", y="#ffd34e", w="#fff8d0")
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def draw(size, frac, bg):
    im = Image.new("RGBA", (size, size), (18, 12, 7, 255) if bg else (0, 0, 0, 0))
    px = im.load(); u = max(1, int(size * frac / 16)); off = (size - 16 * u) // 2; c = size / 2
    if bg:
        for y in range(size):
            for x in range(size):
                d = (((x // u) * u + u / 2 - c) ** 2 + ((y // u) * u + u / 2 - c - u) ** 2) ** .5 / size
                a = .62 if d < .24 else .4 if d < .33 else .2 if d < .42 else 0
                px[x, y] = tuple(int(q + (w - q) * a) for q, w in zip((18, 12, 7), (178, 104, 34))) + (255,)
    for j, r in enumerate(ROWS):
        for i, ch in enumerate(r):
            if ch != ".": im.paste(rgb(PAL[ch]) + (255,), (off + i * u, off + j * u, off + (i + 1) * u, off + (j + 1) * u))
    return im
for name, s in dict(mdpi=48, hdpi=72, xhdpi=96, xxhdpi=144, xxxhdpi=192).items():
    d = f"android/res/mipmap-{name}"; os.makedirs(d, exist_ok=True)
    draw(s, .92, True).save(f"{d}/ic_launcher.png"); draw(s * 108 // 48, .6, False).save(f"{d}/ic_fore.png")
for s in (180, 192, 512): draw(s, .9, True).save(f"site/play/icon-{s}.png")
draw(512, .7, True).save("site/play/icon-mask.png")
