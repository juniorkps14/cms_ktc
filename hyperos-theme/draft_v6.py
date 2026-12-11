"""Draft v6: light 'soft mesh + white cards' theme (inspired by the reference screenshots)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
s2 = open(f"{HERE}/draft_v2.py").read(); ns = {"__name__": "x", "__file__": f"{HERE}/draft_v2.py"}
exec(s2[:s2.index("p3 = cc(")], ns)
icon, glyph, font = ns["icon"], ns["glyph"], ns["font"]
PW, PH = 450, 960; ACC = (22, 163, 98); INK = (20, 45, 38); MUTE = (95, 120, 112); WHT = (255, 255, 255)

def mesh():
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32); img = np.full((PH, PW, 3), 255, np.float32)
    for cx, cy, r, col, s in ((0.05, 0.05, .75, (150, 225, 185), .95), (1.0, 0.38, .70, (190, 235, 215), .90),
                              (0.98, 1.0, .75, (120, 210, 165), .95), (0.0, 0.85, .60, (200, 240, 205), .70)):
        d = ((xx - cx*PW)**2 + (yy - cy*PH)**2) / (r*PH)**2; w = (s*np.exp(-d*1.6))[..., None]; img = img*(1-w) + np.array(col, np.float32)*w
    img += np.random.default_rng(3).normal(0, .8, img.shape); return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
def card(im, box, r=26, fill=(255, 255, 255, 240), sh=True):
    if sh:
        l = Image.new("RGBA", im.size, (0, 0, 0, 0)); x0, y0, x1, y1 = box
        ImageDraw.Draw(l).rounded_rectangle([x0, y0+6, x1, y1+6], r, fill=(30, 110, 80, 55)); im.alpha_composite(l.filter(ImageFilter.GaussianBlur(9)))
    l = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).rounded_rectangle(box, r, fill=fill); im.alpha_composite(l)
def Tx(d, xy, t, sz, c=INK, b=False, a="la"): d.text(xy, t, font=font(sz, b), fill=c, anchor=a)

def home():
    im = mesh(); d = ImageDraw.Draw(im); Tx(d, (225, 90), "09:41", 64, INK, True, "mm"); Tx(d, (225, 142), "Fri, Dec 11", 17, MUTE, a="mm")
    gs = ["phone","msg","camera","photos","settings","clock","cal","chrome","music","notes","calc","files","weather","play","maps","gmail"]
    for i, g in enumerate(gs): ns["put"](im, g, 38 + (i % 4)*104, 210 + (i // 4)*128, 72)
    card(im, [24, 800, 426, 900], 40, (255, 255, 255, 150), False)
    for i, g in enumerate(("phone", "msg", "chrome", "camera")): ns["put"](im, g, 46 + i*98, 814, 72)
    return im
def notif():
    im = mesh(); d = ImageDraw.Draw(im); Tx(d, (30, 80), "Fri, Dec 11", 32, INK, True); Tx(d, (30, 126), "3 need you  ·  4 quiet", 15, MUTE)
    for i, (g, t, b, tm) in enumerate((("phone", "Missed call", "Mom · 2 calls", "09:12"), ("msg", "KTC Registrar", "Schedule updated: Room B204", "08:40"), ("cal", "Open house", "Starts in 30 min · Hall 1", "09:30"))):
        y = 180 + i*108; card(im, [24, y, 426, y+92]); ns["put"](im, g, 44, y+22, 48); d = ImageDraw.Draw(im)
        Tx(d, (108, y+22), t, 17, INK, True); Tx(d, (108, y+50), b, 14, MUTE); Tx(d, (406, y+24), tm, 12, MUTE, a="ra")
    card(im, [24, 520, 426, 580], 30, (255, 255, 255, 150), False); d = ImageDraw.Draw(im); Tx(d, (225, 550), "4 quiet notifications  ›", 15, MUTE, a="mm")
    Tx(d, (225, 624), "Clear all", 15, ACC, True, "mm"); return im
def cc():
    im = mesh()
    def gl(g, c, s=32, bg=WHT): return glyph(g, c, bg, s)
    card(im, [30, 70, 225, 146], 26, ACC + (255,)); im.alpha_composite(gl("wifi", WHT, 34, ACC), (52, 91)); card(im, [235, 70, 420, 146], 26)
    im.alpha_composite(gl("data", INK, 34), (257, 91)); d = ImageDraw.Draw(im)
    for x, on in ((150, True), (352, False)):
        for i in range(4): d.rounded_rectangle([x+i*9, 120-i*7, x+i*9+5, 120], 2, fill=(WHT if on else INK) if i < 3 else (170, 195, 185))
    card(im, [30, 166, 225, 366], 28)
    d.polygon([(110, 246), (110, 286), (142, 266)], fill=INK); d.polygon([(66, 255), (66, 277), (48, 266)], fill=MUTE); d.polygon([(184, 255), (184, 277), (202, 266)], fill=MUTE)
    for k, (fr, sym) in enumerate(((.62, "☀"), (.40, "♫"))):
        x = 235 + k*100; box = [x, 166, x+85, 366]; card(im, box, 28)
        l = Image.new("RGBA", im.size, (0, 0, 0, 0)); m = Image.new("L", im.size, 0); ImageDraw.Draw(l).rectangle([x, 366-int(200*fr), x+85, 366], fill=ACC + (255,)); ImageDraw.Draw(m).rounded_rectangle(box, 28, fill=255)
        l.putalpha(Image.fromarray(np.minimum(np.asarray(l)[..., 3], np.asarray(m)))); im.alpha_composite(l); Tx(ImageDraw.Draw(im), (x+42, 338), sym, 24, WHT, a="mm")
    items = [("bt",1),("flash",0),("rot",1),("plane",0),("pin",1),("moon",0),("batt",0),("hot",0),("eye",0),("lock",0),("scan",0),("vib",1)]
    for i, (g, on) in enumerate(items):
        x = 30 + (i % 4)*100; y = 390 + (i // 4)*108; card(im, [x, y, x+90, y+90], 28, ACC + (255,) if on else (255, 255, 255, 235))
        im.alpha_composite(gl(g, WHT if on else INK, 40, ACC if on else WHT), (x+25, y+25))
    return im
sheet = Image.new("RGB", (PW*3 + 120, PH + 40), (14, 14, 14))
for i, p in enumerate((home(), notif(), cc())): sheet.paste(p.convert("RGB"), (30 + i*(PW+30), 20))
sheet.save(f"{HERE}/draft_v6.png"); print("ok")
