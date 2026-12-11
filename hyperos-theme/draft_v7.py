"""Draft v7: 'Green & Gold Thai luxe' (glossy green, metallic gold swooshes + white pinstripe, diamond weave, black glass)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
s2 = open(f"{HERE}/draft_v2.py").read(); ns = {"__name__": "x", "__file__": f"{HERE}/draft_v2.py"}
exec(s2[:s2.index("p3 = cc(")], ns)
icon, glyph, font = ns["icon"], ns["glyph"], ns["font"]
PW, PH, SS = 450, 960, 2
STOPS = [(0, (255, 244, 176)), (.28, (240, 196, 70)), (.55, (178, 118, 16)), (.8, (240, 190, 60)), (1, (255, 232, 130))]
def gold(f):  # f 0..1 across the ribbon -> metallic colour
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if f <= b: t = (f-a)/(b-a); return tuple(int(ca[i]+(cb[i]-ca[i])*t) for i in range(3))
    return STOPS[-1][1]
def bez(p, n=160):
    t = np.linspace(0, 1, n)[:, None]; p = np.array(p, np.float32)
    return (1-t)**3*p[0] + 3*(1-t)**2*t*p[1] + 3*(1-t)*t**2*p[2] + t**3*p[3]
def ribbon(im, pts, w, stripe=True):
    d = ImageDraw.Draw(im); c = bez(pts)*SS; tg = np.gradient(c, axis=0); nm = np.stack([-tg[:, 1], tg[:, 0]], 1); nm /= np.linalg.norm(nm, axis=1, keepdims=True)+1e-6
    t = np.linspace(0, 1, len(c)); wt = (w*SS)*np.sin(np.pi*t)**.55
    for f in np.linspace(-1, 1, 36):
        q = c + nm*(f*wt)[:, None]; d.line([tuple(x) for x in q], fill=gold((f+1)/2)+(255,), width=int(2.4*SS), joint="curve")
    if stripe:
        for off, col, ww in ((1.35, (255, 255, 255, 235), 3), (1.75, (255, 226, 130, 255), 2)):
            q = c + nm*(off*wt+ (off*3*SS))[:, None]; d.line([tuple(x) for x in q], fill=col, width=int(ww*SS/1.5), joint="curve")
def weave(w, h):
    cell = 34; tile = Image.new("RGBA", (cell, cell), (0, 0, 0, 0)); d = ImageDraw.Draw(tile); m = cell//2
    d.polygon([(m, 1), (cell-1, m), (m, cell-1), (1, m)], outline=(150, 230, 120, 110)); d.polygon([(m, 9), (cell-9, m), (m, cell-9), (9, m)], outline=(255, 220, 110, 120))
    d.rectangle([m-2, m-2, m+2, m+2], fill=(255, 220, 110, 150)); out = Image.new("RGBA", (w, h))
    for y in range(0, h, cell):
        for x in range(0, w, cell): out.paste(tile, (x, y))
    return out
def bg(variant=0):
    yy, xx = np.mgrid[0:PH*SS, 0:PW*SS].astype(np.float32); ty = yy/(PH*SS); tx = xx/(PW*SS)
    base = np.zeros((PH*SS, PW*SS, 3), np.float32)
    top, mid, bot = np.array((14, 120, 34)), np.array((52, 190, 52)), np.array((6, 70, 22))
    w = np.clip(1 - np.abs(ty-.45)*2.2, 0, 1)[..., None]; base = (np.where(ty[..., None] < .45, top, bot)*(1-w) + mid*w)
    hl = np.exp(-(((tx-.25)**2)/.05 + ((ty-.28)**2)/.02))[..., None]*70; base = base + hl            # glossy highlight
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    pat = weave(PW*SS, PH*SS); m = Image.fromarray((np.clip((ty-.55)*2.4, 0, 1)*255).astype(np.uint8)); a = pat.split()[3].point(lambda v: int(v*.55)); pat.putalpha(Image.fromarray(np.minimum(np.asarray(a), np.asarray(m))))
    im.alpha_composite(pat)
    ribbon(im, [(-40, 760), (160, 700), (300, 520), (500, 470)] if variant == 0 else [(-40, 330), (170, 360), (330, 240), (500, 120)], 26)
    ribbon(im, [(-40, 880), (200, 840), (360, 700), (500, 690)], 15)
    return im.resize((PW, PH), Image.LANCZOS)
def glass(im, box, r=26, on=False):
    x0, y0, x1, y1 = box; l = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    if on:
        g = Image.new("RGBA", (x1-x0, y1-y0)); gd = ImageDraw.Draw(g)
        for y in range(y1-y0): gd.line([(0, y), (x1-x0, y)], fill=gold(y/(y1-y0))+(255,))
        mk = Image.new("L", g.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, g.width-1, g.height-1], r, fill=255); l.paste(g, (x0, y0), mk)
    else: d.rounded_rectangle(box, r, fill=(6, 22, 12, 225))
    d.rounded_rectangle(box, r, outline=(255, 226, 130, 230), width=2); d.line([x0+r, y0+4, x1-r, y0+4], fill=(255, 255, 255, 90), width=1); im.alpha_composite(l)
def T(d, xy, t, sz, c=(255, 255, 255), b=False, a="la"): d.text(xy, t, font=font(sz, b), fill=c, anchor=a)
GOLD, CREAM = (246, 208, 96), (255, 247, 220)
def book():
    k = 4; c = Image.new("L", (96*k, 96*k), 0); d = ImageDraw.Draw(c); u = 96*k/100
    for sg in (1, -1):
        x = lambda v: (50 + sg*(v-50))*u
        d.polygon([(x(10), 24*u), (x(47), 32*u), (x(47), 82*u), (x(10), 74*u)], fill=255)
        for i in range(3): d.line([(x(18), (38+i*11)*u), (x(40), (42+i*11)*u)], fill=0, width=int(3.2*u))
    return c.resize((96, 96), Image.LANCZOS)
def mono(g, color, s):
    if g == "book": a = book()
    else:
        im = glyph(g, (0, 0, 0), (255, 255, 255, 255), 96); w = Image.new("RGBA", im.size, (255, 255, 255, 255)); w.alpha_composite(im); a = w.convert("L").point(lambda v: 255 - v)
    a = a.crop(a.getbbox()); k = 76/max(a.size); a = a.resize((max(1, round(a.width*k)), max(1, round(a.height*k))), Image.LANCZOS)
    cv = Image.new("L", (96, 96), 0); cv.paste(a, ((96-a.width)//2, (96-a.height)//2)); out = Image.new("RGBA", (96, 96), tuple(color)+(255,)); out.putalpha(cv)
    return out.resize((s, s), Image.LANCZOS)

def home():
    im = bg(0); d = ImageDraw.Draw(im); T(d, (225, 92), "09:41", 62, CREAM, True, "mm"); T(d, (225, 142), "Fri, Dec 11", 16, GOLD, a="mm")
    gs = ["phone","msg","camera","photos","settings","clock","cal","chrome","music","notes","calc","files"]
    for i, g in enumerate(gs): ns["put"](im, g, 40 + (i % 4)*104, 200 + (i // 4)*128, 72)
    glass(im, [24, 810, 426, 910], 40)
    for i, g in enumerate(("phone", "msg", "chrome", "camera")): ns["put"](im, g, 46 + i*98, 824, 72)
    return im
def notif():
    im = bg(1); d = ImageDraw.Draw(im); T(d, (30, 80), "Fri, Dec 11", 32, CREAM, True); T(d, (30, 126), "3 need you  ·  4 quiet", 15, GOLD)
    for i, (g, t, b, tm) in enumerate((("phone", "Missed call", "Mom · 2 calls", "09:12"), ("msg", "KTC Registrar", "Schedule updated: Room B204", "08:40"), ("cal", "Open house", "Starts in 30 min · Hall 1", "09:30"))):
        y = 180 + i*108; glass(im, [24, y, 426, y+92]); ns["put"](im, g, 44, y+22, 48); d = ImageDraw.Draw(im)
        T(d, (108, y+22), t, 17, CREAM, True); T(d, (108, y+50), b, 14, (190, 215, 190)); T(d, (406, y+24), tm, 12, GOLD, a="ra")
    glass(im, [24, 520, 426, 580], 30); d = ImageDraw.Draw(im); T(d, (225, 550), "4 quiet notifications  ›", 15, GOLD, a="mm"); T(d, (225, 624), "Clear all", 15, CREAM, True, "mm"); return im
def cc():
    im = bg(1); d = ImageDraw.Draw(im)
    def gl(g, c, s, bgc): return mono(g, c, s)
    glass(im, [30, 70, 225, 146], 26, True); im.alpha_composite(gl("wifi", (8, 60, 20), 46, 0), (52, 85)); glass(im, [235, 70, 420, 146], 26); im.alpha_composite(gl("data", GOLD, 46, 0), (257, 85))
    glass(im, [30, 166, 225, 366], 28); d = ImageDraw.Draw(im); d.polygon([(110, 246), (110, 286), (142, 266)], fill=GOLD); d.polygon([(66, 255), (66, 277), (48, 266)], fill=(150, 170, 140)); d.polygon([(184, 255), (184, 277), (202, 266)], fill=(150, 170, 140))
    for k, fr in enumerate((.62, .40)):
        x = 235 + k*100; box = [x, 166, x+85, 366]; glass(im, box, 28)
        l = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
        for y in range(366-int(200*fr), 366): ld.line([(x, y), (x+85, y)], fill=gold(1-(366-y)/200)+(255,))
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle(box, 28, fill=255); l.putalpha(Image.fromarray(np.minimum(np.asarray(l)[..., 3], np.asarray(m)))); im.alpha_composite(l)
        ImageDraw.Draw(im).rounded_rectangle(box, 28, outline=(255, 226, 130, 230), width=2)
    items = [("bt",1),("flash",0),("rot",1),("plane",0),("pin",1),("moon",0),("batt",0),("hot",0),("book",0),("lock",0),("scan",0),("vib",1)]
    for i, (g, on) in enumerate(items):
        x = 30 + (i % 4)*100; y = 390 + (i // 4)*108; glass(im, [x, y, x+90, y+90], 28, bool(on))
        im.alpha_composite(gl(g, (8, 60, 20) if on else GOLD, 56, (230, 180, 60, 255) if on else (6, 22, 12, 255)), (x+17, y+17))
    return im
sheet = Image.new("RGB", (PW*3 + 120, PH + 40), (14, 14, 14))
for i, p in enumerate((home(), notif(), cc())): sheet.paste(p.convert("RGB"), (30 + i*(PW+30), 20))
sheet.save(f"{HERE}/draft_v7.png"); print("ok")
