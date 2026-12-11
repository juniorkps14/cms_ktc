"""Draft v3: three non-circular control-center layouts."""
import os, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
s2 = open(f"{HERE}/draft_v2.py").read(); ns = {"__name__": "x", "__file__": f"{HERE}/draft_v2.py"}
exec(s2[:s2.index("p3 = cc(")], ns)
panel, T, glyph, PEACH, GREY, DIM, PW, PH = (ns[k] for k in ("panel","T","glyph","PEACH","GREY","DIM","PW","PH"))
ITEMS = [("bt","Bluetooth",1),("flash","Torch",0),("rot","Rotation",1),("plane","Airplane",0),("pin","Location",1),("moon","Do not disturb",0),
         ("batt","Battery saver",0),("hot","Hotspot",0),("eye","Reading",0),("lock","Lock",0),("scan","Scanner",0),("vib","Vibrate",1)]
BLK, WHT = (0,0,0), (255,255,255)

def base(title, acc):
    im, d = panel(); T(d, (225, 28), title, 17, GREY, a="mm")
    T(d, (30, 84), "Fri, Dec 11", 18, WHT, True); T(d, (420, 84), "AIS | TRUE-H   87%", 13, GREY, a="ra"); return im, d
def tile(d, box, on, acc, r=26):
    d.rounded_rectangle(box, r, fill=acc+(255,) if on else (20,20,20,255), outline=None if on else (58,58,58), width=2)
    x0, y0, x1, y1 = box   # flat glass gloss: hard-edged corner wedge, 1 tone
    if not on: d.line([x0+r, y0+3, x1-r, y0+3], fill=(80,80,80), width=1)
def put_glyph(im, g, on, acc, cx, cy, s=40):
    im.alpha_composite(glyph(g, BLK if on else WHT, acc if on else (20,20,20), s), (cx-s//2, cy-s//2))
def sliders_h(im, d, acc, y):
    for k, (lab, frac, sym) in enumerate((("Brightness", .62, "☀"), ("Volume", .40, "♫"))):
        yy = y + k*66; box = [30, yy, 420, yy+54]; tile(d, box, False, acc, 18)
        f = Image.new("RGBA", im.size, (0,0,0,0)); m = Image.new("L", im.size, 0)
        ImageDraw.Draw(f).rectangle([30, yy, 30+int(390*frac), yy+54], fill=acc+(255,)); ImageDraw.Draw(m).rounded_rectangle(box, 18, fill=255)
        f.putalpha(Image.fromarray(np.minimum(np.asarray(f)[...,3], np.asarray(m)))); im.alpha_composite(f)
        T(d, (60, yy+27), sym, 22, BLK, a="mm"); T(d, (408, yy+27), lab, 13, GREY, a="rm")

# C: squircle grid
def ccC(acc):
    im, d = base("C  Squircle grid", acc)
    for i, (g, t, s) in enumerate((("wifi","Wi-Fi","Sangsadoh"),("data","Data","TRUE-H"))):
        x = 30 + i*200; tile(d, [x, 120, x+190, 196], i == 0, acc, 26); on = i == 0
        im.alpha_composite(glyph(g, BLK if on else WHT, acc if on else (20,20,20), 30), (x+18, 143)); T(d, (x+60, 138), s, 15, BLK if on else WHT, True); T(d, (x+60, 160), "Connected" if on else "On", 12, (70,70,70) if on else GREY)
    sliders_h(im, d, acc, 216)
    for i, (g, lab, on) in enumerate(ITEMS):
        x = 30 + (i % 4) * 100; y = 370 + (i // 4) * 130; tile(d, [x, y, x+90, y+90], on, acc, 28)
        put_glyph(im, g, on, acc, x+45, y+45); T(d, (x+45, y+106), lab, 12, (215,215,215) if on else GREY, a="mm")
    return im

# D: pill list (2 columns, glyph + label + state)
def ccD(acc):
    im, d = base("D  Pill list", acc)
    for i, (g, lab, on) in enumerate(ITEMS):
        x = 30 + (i % 2) * 200; y = 130 + (i // 2) * 84; tile(d, [x, y, x+190, y+72], on, acc, 22)
        d.rounded_rectangle([x+10, y+10, x+62, y+62], 16, fill=(0,0,0,255) if on else (36,36,36,255)); im.alpha_composite(glyph(g, acc if on else WHT, (0,0,0) if on else (36,36,36), 32), (x+20, y+20))
        T(d, (x+72, y+26), lab if len(lab) < 11 else lab[:9]+".", 14, BLK if on else WHT, True); T(d, (x+72, y+48), "On" if on else "Off", 12, (60,60,60) if on else GREY)
    sliders_h(im, d, acc, 650)
    d.rounded_rectangle([30, 786, 420, 850], 22, outline=(58,58,58), width=2, fill=(20,20,20,255)); T(d, (52, 818), "Not playing", 16, GREY, a="lm")
    d.polygon([(372,800),(372,836),(400,818)], fill=WHT); return im

# E: bento (mixed sizes, vertical sliders)
def ccE(acc):
    im, d = base("E  Bento", acc)
    tile(d, [30, 120, 225, 196], True, acc, 26); im.alpha_composite(glyph("wifi", BLK, acc, 30), (46, 143)); T(d, (86, 138), "Sangsadoh", 15, BLK, True); T(d, (86, 160), "Connected", 12, (70,70,70))
    tile(d, [235, 120, 420, 196], False, acc, 26); im.alpha_composite(glyph("data", WHT, (20,20,20,255), 30), (251, 143)); T(d, (291, 138), "TRUE-H", 15, WHT, True); T(d, (291, 160), "On", 12, GREY)
    tile(d, [30, 210, 225, 410], False, acc, 28); T(d, (127, 290), "Not playing", 16, GREY, a="mm")
    d.polygon([(114,340),(114,376),(142,358)], fill=WHT)
    for k, (frac, sym) in enumerate(((.62, "☀"), (.40, "♫"))):
        x = 235 + k*100; box = [x, 210, x+85, 410]; tile(d, box, False, acc, 28)
        f = Image.new("RGBA", im.size, (0,0,0,0)); m = Image.new("L", im.size, 0)
        ImageDraw.Draw(f).rectangle([x, 410-int(200*frac), x+85, 410], fill=acc+(255,)); ImageDraw.Draw(m).rounded_rectangle(box, 28, fill=255)
        f.putalpha(Image.fromarray(np.minimum(np.asarray(f)[...,3], np.asarray(m)))); im.alpha_composite(f); T(d, (x+42, 382), sym, 24, BLK, a="mm")
    for i, (g, lab, on) in enumerate(ITEMS):
        x = 30 + (i % 4) * 100; y = 430 + (i // 4) * 108; tile(d, [x, y, x+90, y+90], on, acc, 28); put_glyph(im, g, on, acc, x+45, y+45)
    return im
sheet = Image.new("RGB", (PW*3 + 120, PH + 40), (14,14,14))
for i, p in enumerate((ccC(PEACH), ccD(PEACH), ccE(PEACH))): sheet.paste(p.convert("RGB"), (30 + i*(PW+30), 20))
sheet.save(f"{HERE}/draft_v3.png"); print("ok")
