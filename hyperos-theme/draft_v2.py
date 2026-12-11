"""Quick design draft (one PNG): squircle icons + shadow, minimal notifications, 2 control-center variants."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(f"{HERE}/build_ktc.py").read(); head = src[:src.index("# ---------- previews")]
head = head.replace("d.chord([0, 0, n-1, n-1], 203.6, 336.4, fill=BLUE + (255,))", "d.rectangle([0, 0, n, int(n*.3)], fill=BLUE + (255,))")
head = head.replace("""        E(20, 20, 80, 80, fill=Wh)
        for (x, y, c) in ((38, 38, RED), (58, 38, YELLOW), (38, 58, GREEN), (58, 58, BLUE)): E(x-6, y-6, x+6, y+6, fill=c + (255,))""",
"""        E(16, 20, 84, 80, fill=Wh); E(60, 54, 80, 74, fill=BG)
        for (x, y, c) in ((32, 42, RED), (46, 32, YELLOW), (62, 36, GREEN), (30, 60, BLUE)): E(x-6, y-6, x+6, y+6, fill=c + (255,))""")
head = head.replace("E(24, 24, 76, 76, outline=Wh, width=int(5*u)); P([(44, 38), (44, 62), (64, 50)], fill=Wh)",
                    "R(18, 28, 82, 74, 10, fill=Wh); P([(43, 39), (43, 63), (64, 51)], fill=BG + (255,))")
ns = {"__name__": "x", "__file__": f"{HERE}/build_ktc.py"}; exec(head, ns)
S = ns["S"]; font = ns["font"]; PEACH = ns["PEACH"]
def disc(bg):
    sc = 4; n = S*sc; im = Image.new("RGBA", (n, n), (0,0,0,0))
    ImageDraw.Draw(im).rounded_rectangle([0,0,n-1,n-1], int(n*.28), fill=bg+(255,)); return im, sc, n
def finish(im, n, sc):
    mask = Image.new("L", (n,n), 0); ImageDraw.Draw(mask).rounded_rectangle([0,0,n-1,n-1], int(n*.28), fill=255)
    gl = Image.new("RGBA", (n,n), (0,0,0,0)); ImageDraw.Draw(gl).polygon([(0,0),(n*.7,0),(0,n*.7)], fill=(255,255,255,34))
    im = Image.alpha_composite(im, gl); a = np.minimum(np.asarray(im)[...,3], np.asarray(mask)); im.putalpha(Image.fromarray(a))
    ImageDraw.Draw(im).rounded_rectangle([sc,sc,n-1-sc,n-1-sc], int(n*.28), outline=(255,255,255,150), width=2*sc); return im
ns["disc"], ns["finish"] = disc, finish
cache = {}
def icon(g):
    if g not in cache: cache[g] = ns["draw"](g)
    return cache[g]
def shadowed(g, size):
    ic = icon(g).resize((size, size), Image.LANCZOS); pad = size//2
    avg = tuple(int(v) for v in np.asarray(ic.convert("RGB").resize((1,1), Image.BOX))[0,0])
    sh = Image.new("RGBA", (size+2*pad, size+2*pad), (0,0,0,0)); a = ic.split()[3].point(lambda v: int(v*.55))
    sh.paste(Image.new("RGBA", ic.size, avg+(255,)), (pad, pad+size//10), a); sh = sh.filter(ImageFilter.GaussianBlur(size/7))
    sh.alpha_composite(ic, (pad, pad)); return sh, pad
def put(canvas, g, x, y, size):
    im, pad = shadowed(g, size); canvas.alpha_composite(im, (x-pad, y-pad))

PW, PH = 450, 1000
def panel(): im = Image.new("RGBA", (PW, PH), (0,0,0,255)); return im, ImageDraw.Draw(im)
GREY, DIM = (150,150,150), (90,90,90)
def T(d, xy, t, sz, c=(255,255,255), b=False, a="la"): d.text(xy, t, font=font(sz, b), fill=c, anchor=a)

# 1 icon sheet
p1, d = panel(); T(d, (225, 28), "Icons: squircle + coloured shadow", 17, GREY, a="mm")
names = [("phone","Phone"),("msg","Messages"),("camera","Camera"),("photos","Gallery"),("settings","Settings"),("clock","Clock"),("cal","Calendar"),("chrome","Chrome"),
 ("browser","Browser"),("music","Music"),("notes","Notes"),("calc","Calculator"),("files","Files"),("weather","Weather"),("play","Play Store"),("maps","Maps"),
 ("gmail","Gmail"),("video","Video"),("yt","YouTube"),("wa","WhatsApp"),("line","LINE"),("msgr","Messenger"),("fb","Facebook"),("sec","Security"),("theme","Themes"),("store","Mi Store")]
for i, (g, lab) in enumerate(names):
    x = 36 + (i % 4) * 106; y = 70 + (i // 4) * 132
    put(p1, g, x, y, 76); T(d, (x+38, y+96), lab, 13, (210,210,210), a="mm")

# 2 notifications
p2, d = panel(); T(d, (30, 40), "09:41", 15, (255,255,255), True); T(d, (420, 40), "87%", 15, GREY, a="ra")
T(d, (30, 96), "Fri, Dec 11", 34, (255,255,255), True); T(d, (30, 140), "3 need you  ·  4 quiet", 16, GREY)
rows = [("phone","Missed call","Mom · 2 calls","09:12"),("msg","KTC Registrar","Schedule updated: Room B204","08:40"),("cal","Open house","Starts in 30 min · Hall 1","09:30")]
for i, (g, t, b, tm) in enumerate(rows):
    y = 210 + i*104; put(p2, g, 30, y, 52); T(d, (100, y+4), t, 18, (255,255,255), True); T(d, (100, y+32), b, 15, (170,170,170)); T(d, (420, y+8), tm, 13, DIM, a="ra")
    if i < 2: d.line([100, y+82, 420, y+82], fill=(28,28,28), width=1)
d.rounded_rectangle([30, 540, 420, 600], 30, outline=(60,60,60), width=2); T(d, (225, 570), "4 quiet notifications  ›", 16, GREY, a="mm")
T(d, (225, 660), "Clear all", 16, PEACH, a="mm")
T(d, (225, 940), "no cards, no gradients, one line each.", 13, DIM, a="mm")
T(d, (225, 962), "silent apps fold away into one row", 13, DIM, a="mm")

# 3/4 control centre
def glyph(name, c, bg, s=48):
    k = 4; n = s*k; im = Image.new("RGBA", (n,n), (0,0,0,0)); d = ImageDraw.Draw(im); u = n/100.0; w = int(7*u)
    L = lambda pts, ww=7: d.line([(x*u,y*u) for x,y in pts], fill=c, width=int(ww*u), joint="curve")
    P = lambda pts: d.polygon([(x*u,y*u) for x,y in pts], fill=c)
    A = lambda box, a0, a1, ww=7: d.arc([v*u for v in box], a0, a1, fill=c, width=int(ww*u))
    if name == "wifi": [A((50-r,78-r,50+r,78+r),228,312,8) for r in (16,32,48)]; d.ellipse([44*u,72*u,56*u,84*u], fill=c)
    elif name == "data": L([(34,84),(34,22)],8); P([(34,8),(18,28),(50,28)]); L([(66,16),(66,78)],8); P([(66,92),(50,72),(82,72)])
    elif name == "bt": L([(26,66),(72,34),(50,12),(50,88),(72,66),(26,34)], 8)
    elif name == "flash": P([(34,10),(66,10),(60,36),(40,36)]); d.rounded_rectangle([40*u,36*u,60*u,90*u], int(6*u), fill=c); d.ellipse([46*u,48*u,54*u,56*u], fill=bg)
    elif name == "rot": A((14,14,86,86),40,320,8); P([(78,8),(94,36),(62,32)]); d.rounded_rectangle([36*u,46*u,64*u,68*u], int(4*u), fill=c); A((40,30,60,56),180,360,6)
    elif name == "plane": P([(50,8),(58,36),(92,60),(92,70),(58,60),(55,82),(68,90),(68,96),(50,92),(32,96),(32,90),(45,82),(42,60),(8,70),(8,60),(42,36)])
    elif name == "pin": P([(50,92),(24,52),(28,26),(50,10),(72,26),(76,52)]); d.ellipse([38*u,28*u,62*u,52*u], fill=bg)
    elif name == "moon": d.ellipse([16*u,12*u,84*u,80*u], fill=c); d.ellipse([40*u,2*u,100*u,62*u], fill=bg)
    elif name == "batt": d.rounded_rectangle([10*u,28*u,82*u,72*u], int(8*u), outline=c, width=w); d.rounded_rectangle([84*u,42*u,92*u,58*u], int(3*u), fill=c); L([(46,40),(46,60)],7); L([(36,50),(56,50)],7)
    elif name == "hot": d.ellipse([40*u,40*u,60*u,60*u], fill=c); A((24,24,76,76),-50,50,7); A((24,24,76,76),130,230,7); A((8,8,92,92),-50,50,7); A((8,8,92,92),130,230,7)
    elif name == "eye": d.ellipse([6*u,28*u,94*u,72*u], outline=c, width=w); d.ellipse([36*u,36*u,64*u,64*u], fill=c)
    elif name == "lock": d.rounded_rectangle([22*u,44*u,78*u,90*u], int(8*u), fill=c); A((32,10,68,64),180,360,8)
    elif name == "scan": [L(p, 8) for p in ([(10,34),(10,10),(34,10)],[(66,10),(90,10),(90,34)],[(90,66),(90,90),(66,90)],[(34,90),(10,90),(10,66)])]; L([(24,50),(76,50)], 7)
    elif name == "vib": d.rounded_rectangle([34*u,18*u,66*u,82*u], int(6*u), outline=c, width=w); L([(20,36),(20,64)],7); L([(80,36),(80,64)],7); L([(8,44),(8,56)],7); L([(92,44),(92,56)],7)
    return im.resize((s,s), Image.LANCZOS)

def cc(title, acc):
    im, d = panel(); T(d, (225, 28), title, 17, GREY, a="mm")
    T(d, (30, 84), "Fri, Dec 11", 18, (255,255,255), True); T(d, (420, 84), "AIS | TRUE-H   87%", 13, GREY, a="ra")
    def pill(x0, y0, x1, y1, fill, outline=None, r=34): d.rounded_rectangle([x0,y0,x1,y1], r, fill=fill, outline=outline, width=2)
    for i, (g, t, s2) in enumerate((("wifi","Sangsadoh","Connected"),("data","TRUE-H","On"))):
        x = 30 + i*200; pill(x, 120, x+190, 196, (255,255,255,255) if i == 0 else (22,22,22,255), None if i == 0 else (60,60,60)); fg = (0,0,0) if i == 0 else (255,255,255)
        im.alpha_composite(glyph(g, (0,0,0) if (i == 0 and acc == (255,255,255)) else (acc if i == 0 else (255,255,255)), (255,255,255,255), 30), (x+18, 143)); T(d, (x+60, 138), t, 15, fg, True); T(d, (x+60, 160), s2, 12, (90,90,90) if i == 0 else GREY)
    for k, (lab, frac) in enumerate((("Brightness", .62), ("Volume", .40))):
        y = 216 + k*68; pill(30, y, 420, y+56, (24,24,24,255), (48,48,48), 28)
        m = Image.new("L", (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle([30, y, 420, y+56], 28, fill=255)
        f = Image.new("RGBA", (PW, PH), (0,0,0,0)); ImageDraw.Draw(f).rectangle([30, y, 30+int(390*frac), y+56], fill=acc+(255,)); f.putalpha(Image.fromarray(np.minimum(np.asarray(f)[...,3], np.asarray(m)))); im.alpha_composite(f)
        T(d, (62, y+28), "☀" if k == 0 else "♫", 22, (0,0,0), a="mm"); T(d, (410, y+28), lab, 13, (230,230,230) if frac < .2 else (150,150,150), a="rm")
    pill(30, 356, 420, 426, (20,20,20,255), (48,48,48), 35); T(d, (50, 391), "Not playing", 16, GREY, a="lm")
    d.polygon([(370,375),(370,407),(396,391)], fill=(255,255,255)); d.rectangle([318,376,322,406], fill=GREY); d.polygon([(342,376),(342,406),(326,391)], fill=GREY)
    items = [("bt","Bluetooth",1),("flash","Torch",0),("rot","Rotation",1),("plane","Airplane",0),("pin","Location",1),("moon","Do not disturb",0),("batt","Saver",0),("hot","Hotspot",0),
             ("eye","Reading",0),("lock","Lock",0),("scan","Scanner",0),("vib","Vibrate",1)]
    for i, (g, lab, on) in enumerate(items):
        cx = 30 + 39 + (i % 4) * 104; cy = 480 + 39 + (i // 4) * 124
        d.ellipse([cx-39, cy-39, cx+39, cy+39], fill=acc+(255,) if on else (20,20,20,255), outline=None if on else (58,58,58), width=2)
        im.alpha_composite(glyph(g, (0,0,0) if on else (255,255,255), acc if on else (20,20,20), 40), (cx-20, cy-20)); T(d, (cx, cy+56), lab, 12, (215,215,215) if on else GREY, a="mm")
    T(d, (225, 900), "active = solid fill, inactive = dark ring", 13, DIM, a="mm"); T(d, (225, 922), "pure black, one accent colour", 13, DIM, a="mm")
    return im
p3 = cc("Control Center A: Mono white", (255,255,255)); p4 = cc("Control Center B: Peach accent", PEACH)
sheet = Image.new("RGB", (PW*4 + 30*5, PH + 40), (14,14,14))
for i, p in enumerate((p1, p2, p3, p4)): sheet.paste(p.convert("RGB"), (30 + i*(PW+30), 20))
sheet.save(f"{HERE}/draft_v2.png"); print("ok", sheet.size)
