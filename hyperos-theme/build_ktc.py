"""KTC Black Glass theme for Xiaomi 15: pure-black AMOLED + white,
'Aero Glass Flat' icons, KTC palette (peach #FFB98E / sky #BFE4F8) and the
Praewa pixel pattern from www.ktc.ac.th. Output: KTC_BlackGlass_Mi15.mtz"""
import os, re, io, shutil, zipfile, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = f"{HERE}/pkg_ktc"
W, H = 1200, 2670
PEACH, SKY, WHITE = (255, 185, 142), (191, 228, 248), (255, 255, 255)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(s, bold=False):
    p = FONT.replace("Sans.ttf", "Sans-Bold.ttf") if bold else FONT
    return ImageFont.truetype(p if os.path.exists(p) else FONT, s)

# ---------- Praewa pattern (from the college site) ----------
def praewa_tile(scale=3):
    svg = open(f"{HERE}/praewa.svg").read()
    t = Image.new("L", (144 * scale, 144 * scale), 0); d = ImageDraw.Draw(t)
    for x, y, w, h in re.findall(r"M(\d+) (\d+)h(\d+)v(\d+)h-\d+z", svg):
        x, y, w, h = map(int, (x, y, w, h))
        d.rectangle([x*scale, y*scale, (x+w)*scale-1, (y+h)*scale-1], fill=255)
    return t

def tiled(tile):
    m = Image.new("L", (W, H), 0)
    for y in range(0, H, tile.height):
        for x in range(0, W, tile.width): m.paste(tile, (x, y))
    return m

def wallpaper(lock=False):
    base = Image.new("RGB", (W, H), (0, 0, 0))          # pure black = pixels off
    pat = tiled(praewa_tile(3)).point(lambda v: int(v * 0.07))   # ~7% white
    # fade pattern toward the centre so the middle stays clean/black
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fade = np.clip(np.abs(yy / H - 0.5) * 2.2, 0, 1) ** 1.2
    pat = Image.fromarray((np.asarray(pat, np.float32) * fade).astype(np.uint8))
    base.paste(Image.new("RGB", (W, H), WHITE), mask=pat)
    # thin flat KTC accent rail at the bottom edge (peach -> sky), 6 px
    d = ImageDraw.Draw(base)
    for x in range(W):
        t = x / (W - 1)
        d.line([(x, H-6), (x, H)], fill=tuple(int(PEACH[i]*(1-t)+SKY[i]*t) for i in range(3)))
    return base

# ---------- Aero Glass Flat icon ----------
S = 192
def glass_base(accent):
    sc = 4; n = S * sc
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = int(n * 0.26)
    d.rounded_rectangle([0, 0, n-1, n-1], r, fill=(255, 255, 255, 26))       # flat frosted fill
    # flat diagonal gloss band (no gradient) clipped to the shape
    gl = Image.new("RGBA", (n, n), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    g.polygon([(0, 0), (n*0.62, 0), (0, n*0.62)], fill=(255, 255, 255, 30))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, n-1, n-1], r, fill=255)
    im = Image.alpha_composite(im, Image.composite(gl, Image.new("RGBA", (n, n)), mask))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([sc, sc, n-1-sc, n-1-sc], r, outline=(255, 255, 255, 150), width=3*sc)  # glass edge
    d.rounded_rectangle([5*sc, 5*sc, n-1-5*sc, n-1-5*sc], r-5*sc, outline=accent+(70,), width=sc)  # inner tint line
    return im, sc, n

def glyph(d, name, n, c):
    u = n / 100.0; W_ = (255, 255, 255, 255); A = c + (255,)
    def R(x0, y0, x1, y1, **k): d.rounded_rectangle([x0*u, y0*u, x1*u, y1*u], **k)
    def E(x0, y0, x1, y1, **k): d.ellipse([x0*u, y0*u, x1*u, y1*u], **k)
    lw = int(6*u)
    if name == "phone":   # handset: quarter arc centred (72,28), ear top-left, mouth bottom-right
        pts = [((72+44*np.cos(np.deg2rad(t)))*u, (28+44*np.sin(np.deg2rad(t)))*u) for t in range(90, 181, 3)]
        d.line(pts, fill=W_, width=int(12*u), joint="curve")
        for (px, py), (w_, h_) in ((pts[-1], (22, 14)), (pts[0], (14, 22))):
            d.rounded_rectangle([px-w_*u/2, py-h_*u/2, px+w_*u/2, py+h_*u/2], int(5*u), fill=A)
    elif name == "msg":
        R(22, 26, 78, 62, radius=int(10*u), fill=W_); d.polygon([(34*u, 60*u), (34*u, 76*u), (52*u, 60*u)], fill=W_)
        for i in range(3): E(34+i*12, 40, 42+i*12, 48, fill=A)
    elif name == "camera":
        R(20, 34, 80, 72, radius=int(9*u), outline=W_, width=lw); R(34, 27, 50, 36, radius=int(3*u), fill=W_)
        E(36, 43, 64, 71, outline=A, width=lw); E(46, 53, 54, 61, fill=W_)
    elif name == "gallery":
        R(22, 24, 78, 76, radius=int(8*u), outline=W_, width=lw)
        d.polygon([(26*u, 70*u), (44*u, 46*u), (56*u, 62*u), (64*u, 52*u), (74*u, 70*u)], fill=W_); E(60, 32, 70, 42, fill=A)
    elif name == "gear":
        cx = cy = 50*u
        for a in range(0, 360, 45):
            v = np.deg2rad(a); d.line([cx+np.cos(v)*20*u, cy+np.sin(v)*20*u, cx+np.cos(v)*32*u, cy+np.sin(v)*32*u], fill=W_, width=int(10*u))
        E(26, 26, 74, 74, fill=W_); E(40, 40, 60, 60, fill=(40, 40, 40, 255)); E(44, 44, 56, 56, fill=A)
    elif name == "clock":
        E(22, 22, 78, 78, outline=W_, width=lw); d.line([50*u, 50*u, 50*u, 32*u], fill=W_, width=lw); d.line([50*u, 50*u, 64*u, 56*u], fill=A, width=lw)
    elif name == "cal":
        R(22, 26, 78, 78, radius=int(8*u), outline=W_, width=lw); R(22, 26, 78, 42, radius=int(8*u), fill=A)
        for i in range(3):
            for j in range(2): E(30+i*16, 50+j*14, 38+i*16, 58+j*14, fill=W_)
    elif name == "globe":
        E(22, 22, 78, 78, outline=W_, width=lw); E(38, 22, 62, 78, outline=W_, width=int(4*u)); d.line([22*u, 50*u, 78*u, 50*u], fill=A, width=int(4*u))
    elif name == "music":
        d.line([40*u, 66*u, 40*u, 28*u], fill=W_, width=lw); d.line([40*u, 28*u, 68*u, 22*u], fill=W_, width=lw)
        d.line([68*u, 22*u, 68*u, 58*u], fill=W_, width=lw); E(26, 58, 42, 72, fill=A); E(56, 52, 72, 66, fill=A)
    elif name == "note":
        R(26, 22, 74, 78, radius=int(6*u), outline=W_, width=lw)
        for i in range(3): d.line([36*u, (40+i*12)*u, 64*u, (40+i*12)*u], fill=A if i == 0 else W_, width=int(4*u))
    elif name == "calc":
        R(26, 22, 74, 78, radius=int(7*u), outline=W_, width=lw); R(33, 29, 67, 42, radius=int(2*u), fill=A)
        for i in range(3):
            for j in range(2): E(34+i*12, 50+j*13, 40+i*12, 56+j*13, fill=W_)
    elif name == "folder":
        d.polygon([(22*u, 34*u), (42*u, 34*u), (48*u, 42*u), (78*u, 42*u), (78*u, 72*u), (22*u, 72*u)], fill=W_); R(22, 48, 78, 72, radius=int(4*u), fill=A)
    elif name == "weather":
        E(34, 26, 56, 48, fill=A); R(24, 46, 76, 70, radius=int(12*u), fill=W_); E(36, 38, 62, 62, fill=W_)
    elif name == "play":
        d.polygon([(32*u, 24*u), (32*u, 76*u), (76*u, 50*u)], fill=W_); d.polygon([(32*u, 24*u), (52*u, 50*u), (32*u, 76*u)], fill=A)
    elif name == "map":
        d.polygon([(50*u, 78*u), (30*u, 46*u), (36*u, 28*u), (64*u, 28*u), (70*u, 46*u)], fill=W_); E(43, 36, 57, 50, fill=A)
    elif name == "mail":
        R(20, 30, 80, 70, radius=int(7*u), outline=W_, width=lw); d.line([22*u, 34*u, 50*u, 54*u, 78*u, 34*u], fill=A, width=lw)
    elif name == "video":
        R(20, 32, 80, 68, radius=int(8*u), outline=W_, width=lw); d.polygon([(44*u, 40*u), (44*u, 60*u), (62*u, 50*u)], fill=A)
    elif name == "chat":
        E(22, 24, 78, 72, fill=W_); d.polygon([(30*u, 66*u), (28*u, 80*u), (46*u, 70*u)], fill=W_)
        for i in range(3): E(36+i*10, 44, 42+i*10, 50, fill=A)
    elif name == "shield":
        d.polygon([(50*u, 22*u), (76*u, 32*u), (72*u, 62*u), (50*u, 78*u), (28*u, 62*u), (24*u, 32*u)], outline=W_, width=lw)
        d.line([38*u, 50*u, 47*u, 60*u, 64*u, 40*u], fill=A, width=lw)
    elif name == "brush":
        d.polygon([(30*u, 30*u), (72*u, 30*u), (72*u, 54*u), (30*u, 54*u)], fill=W_); d.rectangle([44*u, 54*u, 56*u, 76*u], fill=A)
    elif name == "store":
        d.polygon([(24*u, 40*u), (30*u, 26*u), (70*u, 26*u), (76*u, 40*u)], fill=A); R(26, 40, 74, 76, radius=int(4*u), outline=W_, width=lw)
    elif name == "face":
        R(22, 22, 78, 78, radius=int(10*u), fill=W_); d.rectangle([46*u, 40*u, 56*u, 78*u], fill=A); d.rectangle([46*u, 40*u, 64*u, 48*u], fill=A)
    elif name == "yt":
        R(18, 30, 82, 70, radius=int(14*u), fill=A); d.polygon([(43*u, 40*u), (43*u, 60*u), (60*u, 50*u)], fill=(20, 20, 20, 255))

ICONS = {  # package -> (glyph, accent)
 "com.android.contacts": ("phone", PEACH), "com.android.mms": ("msg", SKY), "com.android.camera": ("camera", PEACH),
 "com.miui.gallery": ("gallery", SKY), "com.android.settings": ("gear", SKY), "com.android.deskclock": ("clock", PEACH),
 "com.android.calendar": ("cal", PEACH), "com.android.browser": ("globe", SKY), "com.android.chrome": ("globe", PEACH),
 "com.miui.player": ("music", PEACH), "com.miui.notes": ("note", PEACH), "com.miui.calculator": ("calc", SKY),
 "com.mi.android.globalFileexplorer": ("folder", PEACH), "com.android.fileexplorer": ("folder", PEACH),
 "com.miui.weather2": ("weather", PEACH), "com.android.vending": ("play", SKY),
 "com.google.android.apps.maps": ("map", PEACH), "com.google.android.gm": ("mail", PEACH),
 "com.miui.videoplayer": ("video", SKY), "com.miui.video": ("video", SKY), "com.google.android.youtube": ("yt", PEACH),
 "com.whatsapp": ("chat", SKY), "jp.naver.line.android": ("chat", PEACH), "com.facebook.orca": ("chat", SKY),
 "com.facebook.katana": ("face", SKY), "com.miui.securitycenter": ("shield", SKY), "com.android.thememanager": ("brush", PEACH),
 "com.xiaomi.market": ("store", PEACH),
}
def make_icon(g, accent):
    im, sc, n = glass_base(accent); glyph(ImageDraw.Draw(im), g, n, accent)
    return im.resize((S, S), Image.LANCZOS)

# ---------- previews ----------
def mock_home(wall, icons):
    im = wall.convert("RGBA"); names = ["com.android.contacts","com.android.mms","com.android.camera","com.miui.gallery",
        "com.android.settings","com.android.deskclock","com.android.calendar","com.android.browser",
        "com.miui.player","com.miui.notes","com.miui.calculator","com.android.fileexplorer",
        "com.miui.weather2","com.android.vending","com.google.android.apps.maps","com.google.android.gm"]
    cell, size = 270, 190
    for i, p in enumerate(names):
        x = 40 + (i % 4) * cell + 20; y = 360 + (i // 4) * 330
        im.alpha_composite(icons[p].resize((size, size), Image.LANCZOS), (x, y))
    d = ImageDraw.Draw(im); d.text((W//2, 160), "KTC", font=font(120, True), fill=WHITE, anchor="mm")
    d.rectangle([W//2-60, 230, W//2+60, 236], fill=PEACH)
    dock = Image.new("RGBA", (W-120, 250), (0, 0, 0, 0)); ImageDraw.Draw(dock).rounded_rectangle([0, 0, W-121, 249], 70, fill=(255,255,255,28), outline=(255,255,255,120), width=3)
    im.alpha_composite(dock, (60, H-380))
    for i, p in enumerate(["com.android.contacts","com.android.mms","com.android.browser","com.android.camera"]):
        im.alpha_composite(icons[p].resize((170, 170), Image.LANCZOS), (118 + i*265, H-340))
    return im.convert("RGB")

def glass_card(im, box, title, body, accent):
    x0, y0, x1, y1 = box; ov = Image.new("RGBA", im.size, (0,0,0,0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle(box, 56, fill=(255,255,255,30), outline=(255,255,255,140), width=3)
    d.rounded_rectangle([x0+30, y0+34, x0+110, y0+114], 22, fill=accent+(255,))
    d.text((x0+140, y0+56), title, font=font(38, True), fill=WHITE); d.text((x0+140, y0+112), body, font=font(32), fill=(255,255,255,190))
    im.alpha_composite(ov)

def mock_lock(wall):
    im = wall.convert("RGBA"); d = ImageDraw.Draw(im)
    d.text((W//2, 420), "09:41", font=font(300, True), fill=WHITE, anchor="mm")
    d.text((W//2, 600), "Friday, 11 December", font=font(48), fill=(255,255,255,210), anchor="mm")
    glass_card(im, (70, 900, W-70, 1090), "KTC Announcement", "Welcome to Kalasin Technical College", PEACH)
    glass_card(im, (70, 1120, W-70, 1310), "Messages", "Your class schedule has been updated", SKY)
    glass_card(im, (70, 1340, W-70, 1530), "Calendar", "Open house starts 10:00", PEACH)
    return im.convert("RGB")

# ---------- build ----------
shutil.rmtree(PKG, ignore_errors=True)
for p in ("wallpaper", "preview"): os.makedirs(f"{PKG}/{p}")
home, lock = wallpaper(), wallpaper(True)
home.save(f"{PKG}/wallpaper/default_wallpaper.jpg", quality=96); lock.save(f"{PKG}/wallpaper/default_lock_wallpaper.jpg", quality=96)

icons = {p: make_icon(*v) for p, v in ICONS.items()}
icon_dir = f"{HERE}/_icons/res/drawable-xxhdpi"; shutil.rmtree(f"{HERE}/_icons", ignore_errors=True); os.makedirs(icon_dir)
for p, im in icons.items(): im.save(f"{icon_dir}/{p}.png")
# MIUI icon-pack helper layers: transparent border/pattern, rounded mask for apps without a custom icon
Image.new("RGBA", (S, S), (0,0,0,0)).save(f"{icon_dir}/icon_border.png")
Image.new("RGBA", (S, S), (0,0,0,0)).save(f"{icon_dir}/icon_pattern.png")
m = Image.new("RGBA", (S*4, S*4), (0,0,0,0)); ImageDraw.Draw(m).rounded_rectangle([0,0,S*4-1,S*4-1], int(S*4*.26), fill=(255,255,255,255))
m.resize((S, S), Image.LANCZOS).save(f"{icon_dir}/icon_mask.png")
open(f"{HERE}/_icons/transform_config.xml", "w").write('<?xml version="1.0" encoding="utf-8"?>\n<IconTransform><Config name="scale" value="0.98"/></IconTransform>\n')
with zipfile.ZipFile(f"{PKG}/icons", "w", zipfile.ZIP_DEFLATED) as z:    # module files are extension-less zips
    for r, _, fs in os.walk(f"{HERE}/_icons"):
        for f in fs: z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), f"{HERE}/_icons"))
shutil.rmtree(f"{HERE}/_icons")

hm, lk = mock_home(home, icons), mock_lock(lock)
sm = lambda i: i.resize((int(W*.3), int(H*.3)), Image.LANCZOS)
sm(hm).save(f"{PKG}/preview/preview_launcher_0.jpg", quality=92); sm(hm).save(f"{PKG}/preview/preview_cover_0.jpg", quality=92)
sm(lk).save(f"{PKG}/preview/preview_lockscreen_0.jpg", quality=92)
hm.resize((600, 1335), Image.LANCZOS).save(f"{HERE}/preview_home.png"); lk.resize((600, 1335), Image.LANCZOS).save(f"{HERE}/preview_lock.png")

open(f"{PKG}/description.xml", "w", encoding="utf-8").write("""<?xml version="1.0" encoding="utf-8"?>
<theme>
  <title>KTC Black Glass</title>
  <author>KTC</author>
  <designer>KTC</designer>
  <version>1.0</version>
  <uiVersion>15</uiVersion>
  <description>Pure-black AMOLED, white text, Aero Glass Flat icons, Praewa pattern - Kalasin Technical College</description>
</theme>
""")
out = f"{HERE}/KTC_BlackGlass_Mi15.mtz"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(PKG):
        for f in fs: z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), PKG))
print("built", out, len(icons), "icons")
