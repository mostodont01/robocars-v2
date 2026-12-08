"""Draw tracks (red = top, blue = bottom), pads, vias and part boxes: python3 plot_tracks.py dump.json out.png"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
d = json.load(open(sys.argv[1])); S = 6
x0, y0, x1, y1 = d["edge"]
im = Image.new("RGB", (int((x1 - x0) * S) + 20, int((y1 - y0) * S) + 20), "#12301f"); g = ImageDraw.Draw(im)
P = lambda x, y: (10 + (x - x0) * S, 10 + (y - y0) * S)
for r, a, b, c, e in d["fps"]:
    g.rectangle([P(a, b), P(c, e)], outline="#5a7a66"); g.text(P(a + 0.5, b + 0.3), r, fill="#cfe")
for layer in (False, True):
    for xa, ya, xb, yb, w, top, n in d["tracks"]:
        if top == layer:
            g.line([P(xa, ya), P(xb, yb)], fill=("#e8504a" if top else "#4a8ae8"), width=max(1, int(w * S)))
for x, y, s in d["pads"]:
    r = s * S / 2; g.ellipse([P(x, y)[0] - r, P(x, y)[1] - r, P(x, y)[0] + r, P(x, y)[1] + r], fill="#d9b34a")
for x, y, s in d["vias"]:
    r = s * S / 2; g.ellipse([P(x, y)[0] - r, P(x, y)[1] - r, P(x, y)[0] + r, P(x, y)[1] + r], fill="#ddd")
im.save(sys.argv[2])
