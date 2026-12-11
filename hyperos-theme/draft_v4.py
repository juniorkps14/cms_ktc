"""Draft v4: icon-only control centers (no text at all)."""
import os, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
s3 = open(f"{HERE}/draft_v3.py").read(); ns = {"__name__": "x", "__file__": f"{HERE}/draft_v3.py"}
exec(s3[:s3.index("# C: squircle grid")], ns)
panel, T, glyph, PEACH, GREY, PW, PH, tile, put_glyph, ITEMS, BLK, WHT = (ns[k] for k in ("panel","T","glyph","PEACH","GREY","PW","PH","tile","put_glyph","ITEMS","BLK","WHT"))
acc = PEACH

def mk():
    im, d = panel()
    return im, d
def hsl(im, d, y, x0=30, x1=420, h=54, frac=.6, sym="☀"):
    box = [x0, y, x1, y+h]; tile(d, box, False, acc, 18)
    f = Image.new("RGBA", im.size, (0,0,0,0)); m = Image.new("L", im.size, 0)
    ImageDraw.Draw(f).rectangle([x0, y, x0+int((x1-x0)*frac), y+h], fill=acc+(255,)); ImageDraw.Draw(m).rounded_rectangle(box, 18, fill=255)
    f.putalpha(Image.fromarray(np.minimum(np.asarray(f)[...,3], np.asarray(m)))); im.alpha_composite(f); T(d, (x0+30, y+h//2), sym, 22, BLK, a="mm")
def bars(d, x, y, on, n=4):   # signal strength glyph instead of text
    for i in range(n): d.rounded_rectangle([x+i*9, y+24-i*7, x+i*9+5, y+24], 2, fill=(BLK if on else WHT) + (255,) if i < 3 else (110,110,110,255))
def top(im, d, y=110, h=76):
    tile(d, [30, y, 225, y+h], True, acc, 26); im.alpha_composite(glyph("wifi", BLK, acc, 34), (52, y+h//2-17)); bars(d, 150, y+h//2-12, True)
    tile(d, [235, y, 420, y+h], False, acc, 26); im.alpha_composite(glyph("data", WHT, (20,20,20,255), 34), (257, y+h//2-17)); bars(d, 352, y+h//2-12, False)
def media(d, box):
    x0, y0, x1, y1 = box; cy = (y0+y1)//2; cx = (x0+x1)//2; tile(d, box, False, acc, 28)
    d.polygon([(cx-10,cy-18),(cx-10,cy+18),(cx+20,cy)], fill=WHT)
    d.polygon([(cx-60,cy-12),(cx-60,cy+12),(cx-80,cy)], fill=GREY); d.rectangle([cx-84,cy-12,cx-81,cy+12], fill=GREY)
    d.polygon([(cx+60,cy-12),(cx+60,cy+12),(cx+80,cy)], fill=GREY); d.rectangle([cx+81,cy-12,cx+84,cy+12], fill=GREY)

def C():
    im, d = mk(); top(im, d); hsl(im, d, 206, frac=.62); hsl(im, d, 270, frac=.4, sym="♫"); media(d, [30, 334, 420, 404])
    for i, (g, _, on) in enumerate(ITEMS):
        x = 30 + (i % 4)*100; y = 430 + (i // 4)*108; tile(d, [x, y, x+90, y+90], on, acc, 28); put_glyph(im, g, on, acc, x+45, y+45)
    return im
def D():
    im, d = mk(); top(im, d)
    for i, (g, _, on) in enumerate(ITEMS):
        x = 30 + (i % 2)*200; y = 206 + (i // 2)*80; tile(d, [x, y, x+190, y+68], on, acc, 22)
        d.rounded_rectangle([x+10, y+10, x+58, y+58], 16, fill=(0,0,0,255) if on else (36,36,36,255)); im.alpha_composite(glyph(g, acc if on else WHT, (0,0,0) if on else (36,36,36), 30), (x+19, y+19))
        sx = x+112; d.rounded_rectangle([sx, y+22, sx+62, y+46], 12, fill=(0,0,0,255) if on else (50,50,50,255))   # switch replaces On/Off text
        kx = sx+40 if on else sx+4; d.ellipse([kx, y+26, kx+18, y+42], fill=acc+(255,) if on else (150,150,150,255))
    hsl(im, d, 700, frac=.62); hsl(im, d, 764, frac=.4, sym="♫"); media(d, [30, 830, 420, 900]); return im
def E():
    im, d = mk(); top(im, d); media(d, [30, 206, 225, 406])
    for k, (frac, sym) in enumerate(((.62, "☀"), (.40, "♫"))):
        x = 235 + k*100; box = [x, 206, x+85, 406]; tile(d, box, False, acc, 28)
        f = Image.new("RGBA", im.size, (0,0,0,0)); m = Image.new("L", im.size, 0)
        ImageDraw.Draw(f).rectangle([x, 406-int(200*frac), x+85, 406], fill=acc+(255,)); ImageDraw.Draw(m).rounded_rectangle(box, 28, fill=255)
        f.putalpha(Image.fromarray(np.minimum(np.asarray(f)[...,3], np.asarray(m)))); im.alpha_composite(f); T(d, (x+42, 378), sym, 24, BLK, a="mm")
    for i, (g, _, on) in enumerate(ITEMS):
        x = 30 + (i % 4)*100; y = 430 + (i // 4)*108; tile(d, [x, y, x+90, y+90], on, acc, 28); put_glyph(im, g, on, acc, x+45, y+45)
    return im
sheet = Image.new("RGB", (PW*3 + 120, 960), (14,14,14))
for i, p in enumerate((C(), D(), E())): sheet.paste(p.convert("RGB").crop((0, 0, PW, 920)), (30 + i*(PW+30), 20))
sheet.save(f"{HERE}/draft_v4.png"); print("ok")
