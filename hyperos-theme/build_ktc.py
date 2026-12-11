"""KTC Black Glass theme for Xiaomi 15: pure-black AMOLED + white,
Pixel-style 'Aero Glass Flat' icons and KTC accents (peach #FFB98E / sky #BFE4F8). Output: KTC_BlackGlass_Mi15.mtz"""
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


def wallpaper(lock=False):
    return Image.new("RGB", (W, H), (0, 0, 0))     # pure black: AMOLED pixels fully off

# ---------- Pixel-style icons with Aero Glass Flat finish ----------
S = 192
BLUE, GREEN, RED, YELLOW = (26, 115, 232), (52, 168, 83), (234, 67, 53), (251, 188, 4)
def bold(sz): return font(sz, True)

def disc(bg):
    sc = 4; n = S * sc
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, n-1, n-1], fill=bg + (255,))
    return im, sc, n

def finish(im, n, sc):
    """flat gloss (hard-edged, no gradient) + thin glass rim, clipped to the circle"""
    mask = Image.new("L", (n, n), 0); ImageDraw.Draw(mask).ellipse([0, 0, n-1, n-1], fill=255)
    gl = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(gl).polygon([(0, 0), (n*.70, 0), (0, n*.70)], fill=(255, 255, 255, 34))
    im = Image.alpha_composite(im, Image.composite(gl, Image.new("RGBA", (n, n)), mask))
    ImageDraw.Draw(im).ellipse([sc, sc, n-1-sc, n-1-sc], outline=(255, 255, 255, 170), width=2*sc)
    return im

HS = Image.open(f"{HERE}/handset.png").split()[3]   # standard handset silhouette (replaces the old arc that looked like a pipe)
def draw(name):
    BG = {"phone": GREEN, "msg": BLUE, "camera": (69, 90, 100), "photos": (255, 255, 255), "settings": (96, 125, 139),
          "clock": (57, 73, 171), "cal": (255, 255, 255), "chrome": (255, 255, 255), "browser": (255, 109, 0),
          "music": (255, 87, 34), "notes": (251, 192, 45), "calc": (0, 137, 123), "files": BLUE,
          "weather": (41, 182, 246), "play": (255, 255, 255), "maps": (255, 255, 255), "gmail": (255, 255, 255),
          "video": (255, 112, 67), "yt": (255, 255, 255), "wa": (37, 211, 102), "line": (6, 199, 85),
          "msgr": (0, 132, 255), "fb": (24, 119, 242), "sec": (67, 160, 71), "theme": (126, 87, 194), "store": (255, 105, 0)}[name]
    im, sc, n = disc(BG); d = ImageDraw.Draw(im); u = n / 100.0; Wh = (255, 255, 255, 255)
    E  = lambda x0, y0, x1, y1, **k: d.ellipse([x0*u, y0*u, x1*u, y1*u], **k)
    R  = lambda x0, y0, x1, y1, r, **k: d.rounded_rectangle([x0*u, y0*u, x1*u, y1*u], int(r*u), **k)
    P  = lambda pts, **k: d.polygon([(x*u, y*u) for x, y in pts], **k)
    L  = lambda pts, w, c=Wh: d.line([(x*u, y*u) for x, y in pts], fill=c, width=int(w*u), joint="curve")
    T  = lambda x, y, t, sz, c, b=True: d.text((x*u, y*u), t, font=font(int(sz*u), b), fill=c, anchor="mm")
    def handset(cx, cy, r, w, c=Wh):
        pts = [(cx + r*np.cos(np.deg2rad(t)), cy + r*np.sin(np.deg2rad(t))) for t in range(90, 181, 3)]
        L(pts, w, c)
        for (px, py), (a, b) in ((pts[-1], (w*1.5, w)), (pts[0], (w, w*1.5))):
            R(px-a/2, py-b/2, px+a/2, py+b/2, w*.35, fill=c)
    if name == "phone": d.bitmap((int(18*u), int(18*u)), HS.resize((int(64*u), int(64*u)), Image.LANCZOS), fill=Wh)
    elif name == "msg":
        R(20, 24, 80, 64, 14, fill=Wh); P([(32, 60), (30, 78), (50, 62)], fill=Wh)
        for i in range(3): E(34+i*12, 40, 42+i*12, 48, fill=BG)
    elif name == "camera":
        R(18, 32, 82, 74, 10, fill=Wh); R(34, 24, 52, 36, 4, fill=Wh); E(33, 38, 67, 72, fill=BG); E(39, 44, 61, 66, fill=Wh); E(45, 50, 55, 60, fill=(66, 133, 244, 255))
    elif name == "photos":
        for (x, y, c) in ((50, 34, RED), (66, 50, YELLOW), (50, 66, GREEN), (34, 50, BLUE)): E(x-16, y-16, x+16, y+16, fill=c + (255,))
        E(42, 42, 58, 58, fill=Wh)
    elif name == "settings":
        for a in range(0, 360, 45):
            v = np.deg2rad(a); L([(50+20*np.cos(v), 50+20*np.sin(v)), (50+32*np.cos(v), 50+32*np.sin(v))], 11)
        E(24, 24, 76, 76, fill=Wh); E(38, 38, 62, 62, fill=BG)
    elif name == "clock":
        E(20, 20, 80, 80, fill=Wh); L([(50, 50), (50, 30)], 6, BG + (255,)); L([(50, 50), (64, 58)], 6, BG + (255,))
    elif name == "cal":
        d.chord([0, 0, n-1, n-1], 203.6, 336.4, fill=BLUE + (255,))      # blue header = top 30% of the disc
        T(50, 17, "JAN", 13, Wh); T(50, 63, "31", 38, BLUE + (255,))
    elif name == "chrome":
        d.pieslice([14*u, 14*u, 86*u, 86*u], 210, 330, fill=RED + (255,)); d.pieslice([14*u, 14*u, 86*u, 86*u], 330, 450, fill=YELLOW + (255,)); d.pieslice([14*u, 14*u, 86*u, 86*u], 90, 210, fill=GREEN + (255,))
        E(32, 32, 68, 68, fill=Wh); E(38, 38, 62, 62, fill=BLUE + (255,))
    elif name == "browser":
        E(22, 22, 78, 78, outline=Wh, width=int(5*u)); E(38, 22, 62, 78, outline=Wh, width=int(4*u)); L([(22, 50), (78, 50)], 4)
    elif name == "music":
        L([(42, 66), (42, 28)], 6); L([(42, 28), (70, 22)], 6); L([(70, 22), (70, 58)], 6); E(28, 58, 46, 74, fill=Wh); E(56, 52, 74, 68, fill=Wh)
    elif name == "notes":
        R(26, 20, 74, 80, 6, fill=Wh)
        for i in range(3): L([(34, 38+i*12), (66, 38+i*12)], 4, BG + (255,))
    elif name == "calc":
        L([(30, 34), (46, 34)], 5); L([(38, 26), (38, 42)], 5); L([(56, 34), (72, 34)], 5)
        L([(30, 66), (46, 66)], 5); L([(56, 58), (72, 74)], 5); L([(56, 74), (72, 58)], 5)
    elif name == "files":
        P([(22, 32), (42, 32), (48, 40), (78, 40), (78, 72), (22, 72)], fill=Wh)
    elif name == "weather":
        E(28, 22, 54, 48, fill=(255, 213, 79, 255)); R(22, 44, 78, 72, 14, fill=Wh); E(36, 34, 64, 62, fill=Wh)
    elif name == "play":
        A, B, C, G = (30, 22), (30, 78), (78, 50), (48, 50)
        P([A, G, B], fill=(0, 160, 255, 255)); P([A, C, G], fill=GREEN + (255,)); P([B, G, C], fill=RED + (255,)); P([(62, 41), (78, 50), (62, 59)], fill=YELLOW + (255,))
    elif name == "maps":
        P([(50, 80), (31, 48), (36, 26), (64, 26), (69, 48)], fill=RED + (255,)); E(41, 33, 59, 51, fill=Wh)
    elif name == "gmail":
        L([(22, 68), (22, 34), (50, 56), (78, 34), (78, 68)], 9, RED + (255,))
    elif name == "video":
        E(24, 24, 76, 76, outline=Wh, width=int(5*u)); P([(44, 38), (44, 62), (64, 50)], fill=Wh)
    elif name == "yt":
        R(14, 28, 86, 72, 16, fill=RED + (255,)); P([(43, 38), (43, 62), (63, 50)], fill=Wh)
    elif name == "wa":
        E(20, 20, 80, 80, outline=Wh, width=int(6*u)); P([(22, 80), (26, 62), (38, 74)], fill=Wh); d.bitmap((int(35*u), int(28*u)), HS.resize((int(30*u), int(30*u)), Image.LANCZOS), fill=Wh)
    elif name == "line":
        R(14, 22, 86, 70, 22, fill=Wh); P([(40, 66), (44, 82), (56, 68)], fill=Wh); T(50, 47, "LINE", 17, BG + (255,))
    elif name == "msgr":
        E(18, 18, 82, 78, fill=Wh); P([(28, 76), (26, 88), (44, 78)], fill=Wh); P([(26, 56), (46, 36), (54, 48), (74, 36), (54, 62), (46, 50)], fill=BG + (255,))
    elif name == "fb": T(56, 56, "f", 100, Wh)
    elif name == "sec":
        P([(50, 20), (78, 30), (74, 62), (50, 80), (26, 62), (22, 30)], fill=Wh); L([(38, 50), (47, 60), (64, 40)], 7, BG + (255,))
    elif name == "theme":
        E(20, 20, 80, 80, fill=Wh)
        for (x, y, c) in ((38, 38, RED), (58, 38, YELLOW), (38, 58, GREEN), (58, 58, BLUE)): E(x-6, y-6, x+6, y+6, fill=c + (255,))
    elif name == "store":
        R(24, 36, 76, 78, 8, fill=Wh); d.arc([36*u, 20*u, 64*u, 52*u], 180, 360, fill=Wh, width=int(6*u)); E(40, 52, 48, 60, fill=BG); E(52, 52, 60, 60, fill=BG)
    return finish(im, n, sc).resize((S, S), Image.LANCZOS)

ICONS = {"com.android.contacts": "phone", "com.android.mms": "msg", "com.android.camera": "camera", "com.miui.gallery": "photos",
 "com.android.settings": "settings", "com.android.deskclock": "clock", "com.android.calendar": "cal", "com.android.browser": "browser",
 "com.android.chrome": "chrome", "com.miui.player": "music", "com.miui.notes": "notes", "com.miui.calculator": "calc",
 "com.mi.android.globalFileexplorer": "files", "com.android.fileexplorer": "files", "com.miui.weather2": "weather",
 "com.android.vending": "play", "com.google.android.apps.maps": "maps", "com.google.android.gm": "gmail",
 "com.miui.videoplayer": "video", "com.miui.video": "video", "com.google.android.youtube": "yt", "com.whatsapp": "wa",
 "jp.naver.line.android": "line", "com.facebook.orca": "msgr", "com.facebook.katana": "fb", "com.miui.securitycenter": "sec",
 "com.android.thememanager": "theme", "com.xiaomi.market": "store"}
def make_icon(g): return draw(g)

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

def glass_card(im, box, title, body, icon):
    x0, y0, x1, y1 = box; ov = Image.new("RGBA", im.size, (0,0,0,0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle(box, 56, fill=(255,255,255,30), outline=(255,255,255,140), width=3)
    d.text((x0+140, y0+56), title, font=font(38, True), fill=WHITE); d.text((x0+140, y0+112), body, font=font(32), fill=(255,255,255,190))
    im.alpha_composite(ov); im.alpha_composite(icon.resize((90, 90), Image.LANCZOS), (x0+30, y0+50))

def mock_lock(wall, icons):
    im = wall.convert("RGBA"); d = ImageDraw.Draw(im)
    d.text((W//2, 420), "09:41", font=font(300, True), fill=WHITE, anchor="mm")
    d.text((W//2, 600), "Friday, 11 December", font=font(48), fill=(255,255,255,210), anchor="mm")
    glass_card(im, (70, 900, W-70, 1090), "KTC Announcement", "Welcome to Kalasin Technical College", icons["com.android.browser"])
    glass_card(im, (70, 1120, W-70, 1310), "Messages", "Your class schedule has been updated", icons["com.android.mms"])
    glass_card(im, (70, 1340, W-70, 1530), "Calendar", "Open house starts 10:00", icons["com.android.calendar"])
    return im.convert("RGB")

# ---------- build ----------
shutil.rmtree(PKG, ignore_errors=True)
for p in ("wallpaper", "preview"): os.makedirs(f"{PKG}/{p}")
home, lock = wallpaper(), wallpaper(True)
home.save(f"{PKG}/wallpaper/default_wallpaper.jpg", quality=96); lock.save(f"{PKG}/wallpaper/default_lock_wallpaper.jpg", quality=96)

icons = {p: make_icon(g) for p, g in ICONS.items()}
icon_dir = f"{HERE}/_icons/res/drawable-xxhdpi"; shutil.rmtree(f"{HERE}/_icons", ignore_errors=True); os.makedirs(icon_dir)
for p, im in icons.items(): im.save(f"{icon_dir}/{p}.png")
# MIUI icon-pack helper layers: transparent border/pattern, rounded mask for apps without a custom icon
Image.new("RGBA", (S, S), (0,0,0,0)).save(f"{icon_dir}/icon_border.png")
Image.new("RGBA", (S, S), (0,0,0,0)).save(f"{icon_dir}/icon_pattern.png")
m = Image.new("RGBA", (S*4, S*4), (0,0,0,0)); ImageDraw.Draw(m).ellipse([0,0,S*4-1,S*4-1], fill=(255,255,255,255))
m.resize((S, S), Image.LANCZOS).save(f"{icon_dir}/icon_mask.png")
open(f"{HERE}/_icons/transform_config.xml", "w").write('<?xml version="1.0" encoding="utf-8"?>\n<IconTransform><Config name="scale" value="0.98"/></IconTransform>\n')
with zipfile.ZipFile(f"{PKG}/icons", "w", zipfile.ZIP_DEFLATED) as z:    # module files are extension-less zips
    for r, _, fs in os.walk(f"{HERE}/_icons"):
        for f in fs: z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), f"{HERE}/_icons"))
shutil.rmtree(f"{HERE}/_icons")

hm, lk = mock_home(home, icons), mock_lock(lock, icons)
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
  <description>Pure-black AMOLED, white text, Pixel-style Aero Glass Flat icons - Kalasin Technical College</description>
</theme>
""")
out = f"{HERE}/KTC_BlackGlass_Mi15.mtz"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(PKG):
        for f in fs: z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), PKG))
print("built", out, len(icons), "icons")
