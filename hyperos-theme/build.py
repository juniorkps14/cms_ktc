"""Build an Aurora wallpaper theme (.mtz) sized for Xiaomi 15 (1200x2670)."""
import os, zipfile, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 2670
rng = np.random.default_rng(15)

def mesh(blobs, base):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array(base, np.float32)
    for (cx, cy, r, col, s) in blobs:
        d = ((xx - cx * W) ** 2 + (yy - cy * H) ** 2) / (r * W) ** 2
        w = (s * np.exp(-d))[..., None]
        img = img * (1 - w) + np.array(col, np.float32) * w
    img += rng.normal(0, 1.2, img.shape)  # dither, avoids banding
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

home = mesh([(0.2, 0.15, 0.9, (90, 140, 255), .95),
             (0.9, 0.35, 0.8, (170, 110, 255), .9),
             (0.3, 0.7, 0.9, (255, 140, 190), .85),
             (0.85, 0.95, 0.8, (255, 190, 120), .8)], (30, 30, 60))
lock = mesh([(0.8, 0.1, 0.9, (120, 90, 255), .95),
             (0.1, 0.45, 0.8, (60, 170, 255), .9),
             (0.7, 0.8, 0.9, (255, 100, 170), .85),
             (0.2, 1.0, 0.8, (255, 170, 90), .8)], (18, 20, 48))

def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def phone_preview(wall, clock):
    s = 0.3
    im = wall.resize((int(W * s), int(H * s)), Image.LANCZOS).convert("RGB")
    if clock:
        d = ImageDraw.Draw(im); f = font(110)
        d.text((im.width // 2, 230), "09:41", fill=(255, 255, 255), font=f, anchor="mm")
        d.text((im.width // 2, 330), "Friday, 11 December", fill=(255, 255, 255), font=font(26), anchor="mm")
    return im

os.makedirs(f"{OUT}/pkg/wallpaper", exist_ok=True)
os.makedirs(f"{OUT}/pkg/preview", exist_ok=True)
home.save(f"{OUT}/pkg/wallpaper/default_wallpaper.jpg", quality=95)
lock.save(f"{OUT}/pkg/wallpaper/default_lock_wallpaper.jpg", quality=95)
phone_preview(home, False).save(f"{OUT}/pkg/preview/preview_launcher_0.jpg", quality=92)
phone_preview(lock, True).save(f"{OUT}/pkg/preview/preview_lockscreen_0.jpg", quality=92)
phone_preview(home, False).save(f"{OUT}/pkg/preview/preview_cover_0.jpg", quality=92)

desc = """<?xml version="1.0" encoding="utf-8"?>
<theme>
  <title>Aurora Mi15</title>
  <author>Custom</author>
  <designer>Custom</designer>
  <version>1.0</version>
  <uiVersion>15</uiVersion>
  <description>Aurora mesh-gradient wallpapers for Xiaomi 15 (1200x2670)</description>
</theme>
"""
open(f"{OUT}/pkg/description.xml", "w", encoding="utf-8").write(desc)

mtz = f"{OUT}/Aurora_Mi15.mtz"
with zipfile.ZipFile(mtz, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(f"{OUT}/pkg"):
        for fn in files:
            p = os.path.join(root, fn)
            z.write(p, os.path.relpath(p, f"{OUT}/pkg"))
print("built", mtz)
