"""Ham arşiv fotoğraflarını kırpar ve 4K'ya hazırlar: prep.py <ham klasör> <bölüm.json>
Yalnızca kırpma, boyutlandırma ve (wb) renk dengesi yapılır; içerik değiştirilmez."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps
raw, epf = sys.argv[1:3]; ep = json.load(open(epf)); root = os.path.dirname(os.path.dirname(os.path.abspath(epf)))
out = f"{root}/photos/{ep['id']}"; os.makedirs(out, exist_ok=True)
for k, p in ep["photos"].items():
    src = next(f for f in (f"{raw}/{p['raw']}_orig.jpg", f"{raw}/{p['raw']}.jpg") if os.path.exists(f))
    im = Image.open(src).convert("RGB"); W, H = im.size; x0, y0, x1, y1 = p.get("box", [0, 0, 1, 1])
    im = im.crop((int(x0*W), int(y0*H), int(x1*W), int(y1*H))); size = im.size
    if p.get("wb"): im = Image.blend(im, ImageOps.autocontrast(im, cutoff=(1, 12), preserve_tone=False), p["wb"])
    if p.get("fit") == "contain":                       # küçük nesne (madalya): siyah zeminde
        im = ImageOps.pad(im, (2160, 2480), Image.LANCZOS, color=(0, 0, 0)) if size[0] > 1500 else ImageOps.expand(im.resize((1700, int(1700*size[1]/size[0])), Image.LANCZOS), (230, 390))
    else:
        s = 2600 / im.height
        if im.width * s < 2300: s = 2300 / im.width
        im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
        if s > 1.6: im = im.filter(ImageFilter.UnsharpMask(3, 60, 2))
    im.save(f"{out}/{k}.jpg", quality=88); print(k, src.split("/")[-1], size, "->", im.size)
    if k == "reveal": im.resize((im.width//40, im.height//40)).filter(ImageFilter.GaussianBlur(1.6)).resize((im.width//4, im.height//4), Image.BICUBIC).save(f"{out}/blur.jpg", quality=85)
