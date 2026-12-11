"""KTC Green (light) theme for Xiaomi 15: builds KTC_Green_Mi15.mtz + editor_kit/ (assets & tokens for Xiaomi Theme Editor)."""
import os, io, json, shutil, zipfile, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/pkg_green"; KIT = f"{HERE}/editor_kit"
W, H = 1200, 2670
P = {"__name__": "x", "__file__": f"{HERE}/build_proto.py"}; src = open(f"{HERE}/build_proto.py").read(); exec(src[:src.index("apps_html = ")], P)
D2 = P["ns"]; icon = D2["icon"]; ICONS = dict(D2["ns"]["ICONS"]); gmask = P["gmask"]; TOG = P["TOG"]
ICONS.update({"com.google.android.dialer": "phone", "com.google.android.apps.messaging": "msg", "com.google.android.apps.photos": "photos", "com.google.android.calendar": "cal", "com.google.android.deskclock": "clock", "com.google.android.calculator": "calc", "com.google.android.contacts": "phone", "com.google.android.apps.nbu.files": "files", "com.google.android.apps.docs": "notes"})
def font(sz, b=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""); return ImageFont.truetype(p, sz)
ACC, GOLD, INK = (38, 163, 46), (227, 185, 60), (20, 48, 26)

def mesh(w, h, seed, flip=False):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); img = np.full((h, w, 3), 255, np.float32)
    bl = [(0.05, 0.05, .75, (168, 224, 138), .95), (1.0, 0.38, .70, (205, 238, 187), .90), (0.98, 1.0, .75, (134, 212, 110), .95), (0.0, 0.85, .60, (214, 242, 192), .75)]
    if flip: bl = [(1-a, b, c, d, e) for a, b, c, d, e in bl]
    for cx, cy, r, col, s in bl:
        d = ((xx - cx*w)**2 + (yy - cy*h)**2) / (r*h)**2; k = (s*np.exp(-d*1.6))[..., None]; img = img*(1-k) + np.array(col, np.float32)*k
    img += np.random.default_rng(seed).normal(0, .8, img.shape); return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def shadowed_icon(g, size=192, img=None):
    ic = (img if img is not None else icon(g)).resize((164, 164), Image.LANCZOS); cv = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    avg = tuple(int(v) for v in np.asarray(ic.convert("RGB").resize((1, 1), Image.BOX))[0, 0])
    sh = Image.new("RGBA", (size, size), (0, 0, 0, 0)); a = ic.split()[3].point(lambda v: int(v*.5)); sh.paste(Image.new("RGBA", ic.size, avg+(255,)), (14, 24), a)
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); cv.alpha_composite(ic, (14, 10)); return cv

shutil.rmtree(OUT, ignore_errors=True); shutil.rmtree(KIT, ignore_errors=True)
for d in ("wallpaper", "preview"): os.makedirs(f"{OUT}/{d}")
home, lock = mesh(W, H, 1), mesh(W, H, 2, True); home.save(f"{OUT}/wallpaper/default_wallpaper.jpg", quality=95); lock.save(f"{OUT}/wallpaper/default_lock_wallpaper.jpg", quality=95)

# icons module
idir = f"{HERE}/_icons_g/res/drawable-xxhdpi"; shutil.rmtree(f"{HERE}/_icons_g", ignore_errors=True); os.makedirs(idir)
made = {g: shadowed_icon(g) for g in set(ICONS.values())}
for pkg, g in ICONS.items(): made[g].save(f"{idir}/{pkg}.png")
# ---- icon pack: many extra apps (+ user's own package->icon map in custom_map.json) ----
import icon_pack as IP
PM = dict(IP.PACK_PKGS)
if os.path.exists(f"{HERE}/custom_map.json"): PM.update({k: v for k, v in json.load(open(f"{HERE}/custom_map.json")).items() if not k.startswith("_")})
pk = {k: shadowed_icon(k, img=IP.pack_icon(k)) for k in IP.SPEC}
for k, im in pk.items(): made["pk_" + k] = im
for pkg, k in PM.items():
    if k in pk: pk[k].save(f"{idir}/{pkg}.png")
    elif k in made: made[k].save(f"{idir}/{pkg}.png")
    else: print("unknown icon key", k, "for", pkg)
os.makedirs(f"{HERE}/icon_pack_png", exist_ok=True)
for k, im in pk.items(): im.save(f"{HERE}/icon_pack_png/{k}.png")
Image.new("RGBA", (192, 192), (0, 0, 0, 0)).save(f"{idir}/icon_border.png"); Image.new("RGBA", (192, 192), (0, 0, 0, 0)).save(f"{idir}/icon_pattern.png")
m = Image.new("RGBA", (768, 768), (0, 0, 0, 0)); ImageDraw.Draw(m).rounded_rectangle([24, 24, 743, 743], 200, fill=(255, 255, 255, 255)); m.resize((192, 192), Image.LANCZOS).save(f"{idir}/icon_mask.png")
open(f"{HERE}/_icons_g/transform_config.xml", "w").write('<?xml version="1.0" encoding="utf-8"?>\n<IconTransform><Config name="scale" value="0.98"/></IconTransform>\n')
with zipfile.ZipFile(f"{OUT}/icons", "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(f"{HERE}/_icons_g"):
        for f in fs: z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), f"{HERE}/_icons_g"))
shutil.rmtree(f"{HERE}/_icons_g")

# previews
def grid_preview(wall, clock):
    im = wall.resize((W, H)).convert("RGBA"); d = ImageDraw.Draw(im)
    if clock:
        d.text((W//2, 420), "09:41", font=font(300, True), fill=INK, anchor="mm"); d.text((W//2, 610), "Friday, 11 December", font=font(50), fill=(102, 122, 94), anchor="mm")
    else:
        gs = ["phone","msg","camera","photos","settings","clock","cal","chrome","music","notes","calc","files","weather","play","maps","gmail"]
        for i, g in enumerate(gs): im.alpha_composite(made[g].resize((200, 200), Image.LANCZOS), (70 + (i % 4)*270, 330 + (i // 4)*330))
    return im.convert("RGB").resize((int(W*.3), int(H*.3)), Image.LANCZOS)
pv = grid_preview(home, False); pv.save(f"{OUT}/preview/preview_launcher_0.jpg", quality=92); pv.save(f"{OUT}/preview/preview_cover_0.jpg", quality=92)
grid_preview(lock, True).save(f"{OUT}/preview/preview_lockscreen_0.jpg", quality=92)
open(f"{OUT}/description.xml", "w", encoding="utf-8").write('''<?xml version="1.0" encoding="utf-8"?>
<theme>
  <title>KTC Green</title>
  <author>KTC</author>
  <designer>KTC</designer>
  <version>1.0</version>
  <uiVersion>15</uiVersion>
  <description>Fresh green flat theme: soft mesh wallpapers and rounded-square icons with soft shadow (Xiaomi 15, 1200x2670)</description>
</theme>
''')
mtz = f"{HERE}/KTC_Green_Mi15.mtz"
with zipfile.ZipFile(mtz, "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(OUT):
        for f in fs: z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), OUT))

# ---------- editor kit ----------
for d in ("control_center/glyphs_white", "control_center/glyphs_ink", "notification", "settings", "wallpaper"): os.makedirs(f"{KIT}/{d}")
home.save(f"{KIT}/wallpaper/home.png"); lock.save(f"{KIT}/wallpaper/lock.png")
def rrect(w, h, r, fill, outline=None, shadow=False):
    pad = 24 if shadow else 0; im = Image.new("RGBA", (w+2*pad, h+2*pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([pad, pad+8, pad+w-1, pad+h+7], r, fill=(42, 122, 42, 110)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    s = 4; l = Image.new("RGBA", (w*s, h*s), (0, 0, 0, 0)); ImageDraw.Draw(l).rounded_rectangle([0, 0, w*s-1, h*s-1], r*s, fill=fill, outline=outline, width=3*s if outline else 0)
    im.alpha_composite(l.resize((w, h), Image.LANCZOS), (pad, pad)); return im
rrect(204, 204, 78, (255, 255, 255, 242), shadow=True).save(f"{KIT}/control_center/tile_off.png")
rrect(204, 204, 78, ACC + (255,), shadow=True).save(f"{KIT}/control_center/tile_on.png")
rrect(460, 204, 78, ACC + (255,), shadow=True).save(f"{KIT}/control_center/tile_wide_on.png"); rrect(460, 204, 78, (255, 255, 255, 242), shadow=True).save(f"{KIT}/control_center/tile_wide_off.png")
sl = Image.new("RGBA", (204, 600)); sd = ImageDraw.Draw(sl)
stops = [(0, (26, 143, 42)), (.3, (47, 176, 52)), (.62, (156, 203, 52)), (.85, (227, 185, 60)), (1, (242, 207, 99))]
def lerp(t):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b: k = (t-a)/(b-a); return tuple(int(ca[i]+(cb[i]-ca[i])*k) for i in range(3))
    return stops[-1][1]
for y in range(600): sd.line([(0, y), (204, y)], fill=lerp(1 - y/599) + (255,))
sl.save(f"{KIT}/control_center/slider_fill_gradient.png"); rrect(204, 600, 78, (255, 255, 255, 242), shadow=True).save(f"{KIT}/control_center/slider_track.png")
for g in TOG + ["wifi", "data"]:
    try: a = gmask(g).split()[3]
    except Exception: continue
    for nm, col in (("glyphs_white", (255, 255, 255)), ("glyphs_ink", INK)):
        o = Image.new("RGBA", (96, 96), col + (255,)); o.putalpha(a); o.resize((192, 192), Image.LANCZOS).save(f"{KIT}/control_center/{nm}/{g}.png")
rrect(1040, 280, 78, (255, 255, 255, 242), shadow=True).save(f"{KIT}/notification/card_bg.png"); rrect(1040, 150, 75, (255, 255, 255, 140)).save(f"{KIT}/notification/quiet_row_bg.png")
rrect(138, 84, 42, (205, 216, 201, 255)).save(f"{KIT}/settings/switch_track_off.png"); rrect(138, 84, 42, ACC + (255,)).save(f"{KIT}/settings/switch_track_on.png")
th = Image.new("RGBA", (84, 84), (0, 0, 0, 0)); td = ImageDraw.Draw(th); td.ellipse([6, 8, 78, 80], fill=(0, 0, 0, 50)); th = th.filter(ImageFilter.GaussianBlur(2)); ImageDraw.Draw(th).ellipse([6, 3, 78, 75], fill=(255, 255, 255, 255)); th.save(f"{KIT}/settings/switch_thumb.png")
tokens = {"color": {"accent": "#26A32E", "accent_deep": "#177D1F", "mesh": ["#A8E08A", "#CDEEBB", "#86D46E", "#D6F2C0"], "card": "#FFFFFFF2", "ink": "#14301A", "muted": "#667A5E", "gold": "#E3B93C", "danger": "#E53935"},
          "shape": {"radius_card": 26, "radius_tile": 26, "radius_icon": "28% of side", "shadow": "0 8 20 -8 rgba(42,122,42,.53)"},
          "slider_gradient": ["#1A8F2A", "#2FB034", "#9CCB34", "#E3B93C", "#F2CF63"], "motion": {"press_scale": 0.88, "pop_ms": 550, "spring": "cubic-bezier(.3,1.6,.5,1)", "entrance_ms": 600, "reminder_after": "10 min (demo 7 s)"}}
json.dump(tokens, open(f"{KIT}/tokens.json", "w"), indent=2)
open(f"{KIT}/README_TH.md", "w", encoding="utf-8").write("""# KTC Green - ชุดไฟล์ต้นทางสำหรับ Xiaomi Theme Editor

ไฟล์ `KTC_Green_Mi15.mtz` ที่อยู่ข้างนอกมีเฉพาะส่วนที่แพ็กได้แน่นอน: วอลเปเปอร์หน้าโฮม/ล็อก, ไอคอนแอป 37 แพ็กเกจพร้อมเงานุ่ม และภาพตัวอย่าง
โฟลเดอร์นี้คือสินทรัพย์ (assets) สำหรับส่วนที่ต้องไปทำต่อใน Theme Editor บน Windows

## เนื้อหา
- `tokens.json` ค่าสี มุมมน เงา สไลด์ไล่เฉด และเวลาแอนิเมชัน ใช้อ้างอิงทุกหน้า
- `wallpaper/` วอลเปเปอร์ต้นฉบับ 1200x2670
- `control_center/` พื้นปุ่มเปิด/ปิด (tile_on/off), ปุ่มกว้าง, แท่งสไลด์ (track + แถบไล่เขียว→ทอง), ไอคอนปุ่ม 24 ตัว สีขาวและสีเข้ม
- `notification/` พื้นการ์ดแจ้งเตือนและแถว quiet
- `settings/` สวิตช์ (พื้น เปิด/ปิด และปุ่มกลม)

## ขั้นตอนโดยสรุป
1. เปิด Theme Editor สร้างโปรเจกต์ใหม่ ความละเอียด 1200x2670 แล้วนำเข้า `KTC_Green_Mi15.mtz` เป็นฐาน
2. โมดูล Control Center / Notification / Settings: แทนภาพพื้นด้วยไฟล์ในโฟลเดอร์ที่ตรงกัน ตั้งสีตัวหนังสือเป็น `ink` (#14301A)
3. ส่งออกเป็น .mtz แล้วติดตั้งผ่านแอปธีมบนเครื่องเพื่อทดสอบ

## สิ่งที่ธีมทำให้ไม่ได้ (ต้องพึ่งระบบหรือแอปแยก)
- เส้นทองวิ่งรอบปุ่ม การสั่นเตือนเมื่อลืมปิด และแอนิเมชันเด้งต่างๆ ในต้นแบบเว็บ ไฟล์ธีมไม่รองรับ ตัวแอนิเมชันของ HyperOS ควบคุมโดยระบบ
- ฟอนต์ Sukhumvit: ยังไม่ได้รับไฟล์ฟอนต์
- ยังไม่ได้ทดสอบบนเครื่องจริง ชื่อโมดูลและโครงสร้างอาจต่างกันตามรุ่น HyperOS
""")
print("built", mtz, len(ICONS), "packages")
