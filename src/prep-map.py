"""NASA uydu haritasını iki yarımküre dokusuna böler; kıyı çizgilerini sadeleştirir: prep-map.py <harita.jpg> <land-10m.json>"""
import json, sys, os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
d = os.path.dirname(os.path.abspath(__file__)) + "/map"; im = Image.open(sys.argv[1]).convert("RGB"); W, H = im.size
for i, n in enumerate("we"): im.crop((i*W//2, 0, (i+1)*W//2, H)).save(f"{d}/{n}.jpg", quality=90)
t = json.load(open(sys.argv[2])); (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]; out = []
for a in t["arcs"]:
    x = y = 0; L = []
    for dx, dy in a:
        x += dx; y += dy; p = [round(x*sx+tx, 2), round(y*sy+ty, 2)]
        if not L or abs(p[0]-L[-1][0]) + abs(p[1]-L[-1][1]) >= .06: L.append(p)
    if len(L) > 6: out.append(L)
open(f"{d}/coast.js", "w").write("const COAST=" + json.dumps(out, separators=(",", ":")) + ";"); print(W, H, len(out), sum(map(len, out)))
