"""Builds prototype.html: interactive green-theme prototype with motion effects (self-contained)."""
import os, io, base64
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
s2 = open(f"{HERE}/draft_v2.py").read(); ns = {"__name__": "x", "__file__": f"{HERE}/draft_v2.py"}
exec(s2[:s2.index("p3 = cc(")], ns)
def uri(im, s):
    b = io.BytesIO(); im.resize((s, s), Image.LANCZOS).save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
APPS = ["phone","msg","camera","photos","settings","clock","cal","chrome","music","notes","calc","files","weather","play","maps","gmail"]
COL = {"phone":"#34a853","msg":"#1a73e8","camera":"#455a64","photos":"#fbbc04","settings":"#607d8b","clock":"#3949ab","cal":"#1a73e8","chrome":"#ea4335","music":"#ff5722","notes":"#fbc02d","calc":"#00897b","files":"#1a73e8","weather":"#29b6f6","play":"#00a0ff","maps":"#ea4335","gmail":"#ea4335"}
icons = {g: uri(ns["icon"](g), 144) for g in set(APPS) | {"browser","fb","msgr","line","yt","wa"}}
import sys; sys.path.insert(0, HERE) if 'HERE' in dir() else None
import icon_pack as IP
for _k in IP.SPEC: icons[_k] = uri(IP.pack_icon(_k), 144)
for _k in IP.SPEC: COL.setdefault(_k, "#26a32e")
for _k in ("fb","msgr","line","yt","wa"): COL.setdefault(_k, "#26a32e")
TOG = ["bt","flash","rot","plane","pin","moon","batt","hot","eye","lock","turbo","vib","nfc","rec","dark","sync","cast","mute","timer","shot","auto","share","wallet","qr"]
REM = {"flash","batt","turbo","hot","rec","cast","timer"}      # temporary modes -> also nudge when left on
ON = {"bt","rot","pin","vib","flash","batt","turbo","nfc","sync"}
FX = {"flash":"spin","batt":"spin","turbo":"spin","hot":"spin"}   # tiles that are normally left off -> animate while on
from PIL import ImageDraw
def book():   # friendly open-book glyph for reading mode (replaces the eye)
    from PIL import ImageDraw
    k = 4; c = Image.new("L", (96*k, 96*k), 0); d = ImageDraw.Draw(c); u = 96*k/100
    for sgn in (1, -1):
        x = lambda v: (50 + sgn*(v-50))*u
        d.polygon([(x(10), 24*u), (x(47), 32*u), (x(47), 82*u), (x(10), 74*u)], fill=255)
        for i in range(3): d.line([(x(18), (38+i*11)*u), (x(40), (42+i*11)*u)], fill=0, width=int(3.2*u))
    return c.resize((96, 96), Image.LANCZOS)

CUSTOM = {"turbo","nfc","rec","dark","sync","cast","mute","timer","shot","auto","share","wallet","qr"}
def custom(g):
    k = 4; c = Image.new("L", (96*k, 96*k), 0); d = ImageDraw.Draw(c); u = 96*k/100; W = int(7*u)
    P = lambda pts: [(x*u, y*u) for x, y in pts]
    ln = lambda pts, w=7, v=255: d.line(P(pts), fill=v, width=int(w*u), joint="curve")
    el = lambda x0, y0, x1, y1, **kw: d.ellipse([x0*u, y0*u, x1*u, y1*u], **kw)
    rr = lambda x0, y0, x1, y1, r, **kw: d.rounded_rectangle([x0*u, y0*u, x1*u, y1*u], int(r*u), **kw)
    if g == "turbo": d.polygon(P([(60,4),(20,56),(46,56),(38,96),(80,40),(54,40)]), fill=255)
    elif g == "nfc": rr(12, 12, 88, 88, 16, outline=255, width=W); ln([(32,68),(32,32),(68,68),(68,32)], 7)
    elif g == "rec": el(12, 12, 88, 88, outline=255, width=W); el(34, 34, 66, 66, fill=255)
    elif g == "dark": el(12, 12, 88, 88, outline=255, width=W); d.pieslice([12*u, 12*u, 88*u, 88*u], -90, 90, fill=255)
    elif g == "sync":
        d.arc([16*u, 16*u, 84*u, 84*u], 30, 170, fill=255, width=W); d.arc([16*u, 16*u, 84*u, 84*u], 210, 350, fill=255, width=W)
        d.polygon(P([(4,58),(29,58),(16.5,38)]), fill=255); d.polygon(P([(71,42),(96,42),(83.5,62)]), fill=255)
    elif g == "cast": rr(10, 22, 90, 78, 10, outline=255, width=W); d.polygon(P([(42,38),(42,62),(64,50)]), fill=255)
    elif g == "mute":
        d.chord([26*u, 14*u, 74*u, 62*u], 180, 360, fill=255); d.polygon(P([(22,72),(78,72),(70,38),(30,38)]), fill=255); el(42, 72, 58, 88, fill=255)
        ln([(18,16),(82,86)], 15, 0); ln([(18,16),(82,86)], 7, 255)
    elif g == "timer": el(14, 22, 86, 94, outline=255, width=W); rr(40, 6, 60, 16, 3, fill=255); ln([(50,58),(50,40)], 7); ln([(72,32),(80,24)], 6)
    elif g == "shot":
        for p in ([(8,34),(8,8),(34,8)], [(66,8),(92,8),(92,34)], [(92,66),(92,92),(66,92)], [(34,92),(8,92),(8,66)]): ln(p, 8)
        ln([(24,50),(76,50)], 7)
    elif g == "auto":
        el(32, 32, 68, 68, fill=255)
        import math
        for i in range(8):
            t = math.radians(i*45); ln([(50+30*math.cos(t), 50+30*math.sin(t)), (50+42*math.cos(t), 50+42*math.sin(t))], 6)
    elif g == "share":
        ln([(24,50),(76,26)], 5); ln([(24,50),(76,74)], 5); el(12, 38, 36, 62, fill=255); el(64, 14, 88, 38, fill=255); el(64, 62, 88, 86, fill=255)
    elif g == "wallet": rr(10, 24, 90, 78, 12, outline=255, width=W); ln([(10,40),(90,40)], 6); el(62, 52, 76, 66, fill=255)
    elif g == "qr":
        for x, y in ((12,12),(58,12),(12,58)): rr(x, y, x+30, y+30, 4, outline=255, width=int(6*u)); rr(x+10, y+10, x+20, y+20, 1, fill=255)
        for x, y in ((60,60),(78,60),(60,78),(78,78),(69,69)): rr(x, y, x+8, y+8, 1, fill=255)
    return c.resize((96, 96), Image.LANCZOS)
def gmask(g):
    if g in CUSTOM: a = custom(g)
    elif g == "eye": a = book()
    else:
        im = ns["glyph"](g, (0,0,0), (255,255,255,255), 96); w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im); a = w.convert("L").point(lambda v: 255 - v)
    im = Image.new("RGBA", (96, 96)); bb = a.getbbox(); a = a.crop(bb)       # trim to the real shape
    k = 80 / max(a.size); a = a.resize((max(1, round(a.width*k)), max(1, round(a.height*k))), Image.LANCZOS)   # same optical size for all
    cv = Image.new("L", im.size, 0); cv.paste(a, ((im.width-a.width)//2, (im.height-a.height)//2))
    out = Image.new("RGBA", im.size, (0,0,0,255)); out.putalpha(cv); return out
mask = {g: uri(gmask(g), 96) for g in TOG + ["wifi","data"]}
css_masks = "\n".join(f".g-{g}{{-webkit-mask-image:url({u});mask-image:url({u})}}" for g, u in mask.items())
apps_html = "".join(f'<button class="app" style="--c:{COL[g]};--d:{i*0.05:.2f}s;background-image:url({icons[g]})" aria-label="{g}"></button>' for i, g in enumerate(APPS))
dock = "".join(f'<button class="app" style="--c:{COL[g]};background-image:url({icons[g]})"></button>' for g in ("phone","msg","chrome","camera"))

def _fold(names, label):
    inner = "".join(f'<img src="{icons[n]}">' for n in names)
    return f'<button class="hi"><span class="fold">{inner}</span><em>{label}</em></button>'
def _app(g, label): return f'<button class="hi"><span class="ic" style="--c:{COL[g]};background-image:url({icons[g]})"></span><em>{label}</em></button>'
F = [["gdocs","drive","keep","gsheets"],["calc","compass","recorder","cleaner"],["telegram","discord","reddit"],["kplus","scb","wallet","money"],["shopee","lazada","grab","line_man"],["netflix","spotify","ytmusic","twitch"]]
lab = ["Productivity","Tools","Folder","Folder","Action","Tools","Finance","Food & Drink","Social","Lifestyle","Folder","Tools","Folder","Social","Shopping"]
home_rows = "".join(_fold(F[i % len(F)] + (["settings","camera","photos","music"][:max(0, 4-len(F[i % len(F)]))] if i % 3 == 0 else []), lab[i]) for i in range(15))
home_rows += _fold(["google","drive","gmail2","maps","lens","gemini","translate","gcal","photos"], "Google") + _app("clock","Clock") + _app("notes","Notes")
home_rows += '<div class="hi games"><span class="fold big">' + "".join(f'<img src="{icons[n]}">' for n in ["rov","mlbb","roblox","pubg","genshin","freefire"]) + '</span><em>Games</em></div>'
home_rows += '<div class="hi note"><span class="nt"><b>Note</b></span><em>Inspiration notes</em></div>' + _app("settings","Settings") + _app("cal","Calendar")
home_rows += '<div class="hi lucky"><span class="lk">Lucky Dice</span><em>Lucky Dice</em></div>'
home_rows += '<div class="hi wx"><span class="wxc"><div class="clock" id="clk">09:41</div><div class="date" id="dt"></div><div class="wxt">24&deg; <small>Mostly clear 33&deg;/22&deg;</small></div></span><em>Weather</em></div>'
home_rows += _app("yt","YouTube") + _app("ytmusic","YT Music")
home_rows += "".join(_app(g,l) for g,l in [("msg","Facebook"),("msgr","Messenger"),("line","LINE"),("video","TikTok"),("photos","Instagram")]) if False else "".join(_app(g,l) for g,l in [("fb","Facebook"),("msgr","Messenger"),("line","LINE"),("tiktok","TikTok"),("ig","Instagram")])
home_dock = "".join(f'<button class="ic dk" style="--c:{COL[g]};background-image:url({icons[g]})"></button>' for g in ("chrome","maps","camera","phone"))
tiles = "".join(f'<button class="t{" on" if g in ON else ""}" data-fx="spin" data-g="{g}"{" data-r=1" if g in REM else ""}><i class="g g-{g}"></i></button>' for g in TOG)
notes = [("phone","Missed call","Mom · 2 calls","09:12"),("msg","KTC Registrar","Schedule updated: Room B204","08:40"),("cal","Open house","Starts in 30 min · Hall 1","09:30")]
notif = "".join(f'<div class="n" style="--i:{i}"><img src="{icons[g]}"><div><b>{t}</b><span>{b}</span></div><time>{tm}</time></div>' for i, (g, t, b, tm) in enumerate(notes))
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>KTC Green - motion prototype</title>
<meta name="claude:search" content="Interactive phone-theme prototype with three screens: a home screen of app icons, a minimal notification shade and an icon-only control center. Soft green mesh-gradient background with white cards; tap tiles, drag sliders, swipe notifications away and move the pointer to tilt the phones. Resembles a Pixel or HyperOS-style launcher concept.">
<style>
:root{{--ink:#14301a;--mute:#667a5e;--acc:#26a32e;--r:26px}}
*{{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}}
body{{background:#0e1512;font-family:system-ui,-apple-system,'Noto Sans Thai',sans-serif;color:var(--ink);padding:24px 12px 40px}}
h1{{color:#a8dd90;font:500 14px system-ui;text-align:center;margin-bottom:6px}} .hint{{color:#6b8c7e;font-size:12px;text-align:center;margin-bottom:22px}}
.stage{{display:flex;flex-wrap:wrap;gap:28px;justify-content:center;perspective:1200px}}
.phone{{position:relative;width:340px;height:720px;border-radius:44px;overflow:hidden;background:#fff;box-shadow:0 30px 60px #0008;transform:rotateX(var(--rx,0)) rotateY(var(--ry,0));transition:transform .25s ease-out;isolation:isolate}}
.mesh{{position:absolute;inset:-20%;z-index:-1;filter:blur(30px);transform:translate(var(--mx,0),var(--my,0));transition:transform .3s ease-out}}
.mesh i{{position:absolute;border-radius:50%;width:70%;height:50%;animation:drift 14s ease-in-out infinite alternate}}
.mesh i:nth-child(1){{background:#a8e08a;left:0;top:0}} .mesh i:nth-child(2){{background:#cdeebb;right:0;top:30%;animation-delay:-4s}}
.mesh i:nth-child(3){{background:#86d46e;right:0;bottom:0;animation-delay:-8s}} .mesh i:nth-child(4){{background:#d6f2c0;left:0;bottom:12%;animation-delay:-2s}}
@keyframes drift{{to{{transform:translate(12%,10%) scale(1.15)}}}}
.clock{{text-align:center;margin-top:46px;font:700 54px/1 system-ui;letter-spacing:1px}} .date{{text-align:center;color:var(--mute);margin-top:6px;font-size:14px}}
.grid{{display:grid;grid-template-columns:repeat(4,64px);justify-content:space-between;padding:0 26px;gap:26px 0;margin-top:44px}}
.app{{width:64px;height:64px;border:0;border-radius:18px;background-size:cover;position:relative;overflow:hidden;cursor:pointer;box-shadow:0 8px 14px -6px var(--c);animation:rise .55s cubic-bezier(.2,.8,.2,1) backwards;animation-delay:var(--d,0s);transition:transform .18s,box-shadow .18s}}
.app::after{{content:"";position:absolute;inset:0;background:linear-gradient(115deg,transparent 38%,#ffffffb0 50%,transparent 62%);transform:translateX(-130%);animation:shine 7s infinite;animation-delay:calc(var(--d,0s) * 3 + 1s)}}
.app:hover{{transform:translateY(-4px) scale(1.06);box-shadow:0 14px 22px -6px var(--c)}} .app:active{{transform:scale(.88)}} .app:hover::after{{animation:shine .7s}}
@keyframes rise{{from{{opacity:0;transform:translateY(22px) scale(.85)}}to{{opacity:1;transform:none}}}} @keyframes shine{{0%,80%{{transform:translateX(-130%)}}100%{{transform:translateX(130%)}}}}
.dock{{position:absolute;left:16px;right:16px;bottom:18px;height:92px;border-radius:34px;background:#ffffff80;backdrop-filter:blur(14px);display:flex;justify-content:space-around;align-items:center}}
.phone.home{{width:380px;height:844px}}
.hg{{display:grid;grid-template-columns:repeat(5,1fr);grid-auto-rows:71px;padding:62px 10px 0;gap:0}}
.hi{{border:0;background:none;display:flex;flex-direction:column;align-items:center;gap:3px;font:inherit;color:var(--ink);position:relative}}
.hi em{{font:normal 500 8.5px system-ui;color:var(--ink);white-space:nowrap;letter-spacing:.1px}}
.ic{{width:38px;height:38px;border-radius:11px;background-size:cover;box-shadow:0 6px 10px -5px var(--c);display:block;transition:transform .18s;animation:rise .55s backwards}} .hi:hover .ic,.dk:hover{{transform:translateY(-3px) scale(1.08)}} .hi:active .ic,.dk:active{{transform:scale(.88)}}
.fold{{width:38px;height:38px;border-radius:11px;background:#ffffffb8;box-shadow:0 6px 10px -6px #2a7a2a88;display:grid;grid-template-columns:repeat(3,1fr);gap:2px;padding:4px;align-content:center}} .fold img{{width:100%;border-radius:3px}}
.fold:has(img:nth-child(4):last-child),.fold:has(img:nth-child(2):last-child),.fold:has(img:nth-child(3):last-child){{grid-template-columns:repeat(2,1fr);gap:3px;padding:5px}}
.games{{grid-column:span 2;grid-row:span 2}} .games .big{{width:160px;height:96px;grid-template-columns:repeat(3,1fr);padding:10px;gap:6px;background:#ffffffa0;border-radius:18px}} .games .big img{{border-radius:7px}}
.note{{grid-column:span 2;grid-row:span 2;align-items:flex-start;padding-left:2px}} .nt{{width:108px;height:104px;border-radius:20px;background:linear-gradient(#fff8e0,#f3e8bf);box-shadow:0 8px 14px -8px #2a7a2a88;display:block;padding:14px;font:italic 600 20px Georgia,serif;color:#8a6a2a;border-left:8px solid #86d46e}} .note em{{margin:3px 0 0 6px}}
.lucky{{grid-column:span 2}} .lk{{width:152px;height:38px;border-radius:19px;background:linear-gradient(90deg,#26a32e,#9ccb34);color:#fff;font:700 11px/38px system-ui;padding-left:14px;display:block;box-shadow:0 6px 10px -5px #26a32e88}}
.wx{{grid-column:span 4;grid-row:span 2;align-items:stretch}} .wxc{{height:104px;border-radius:20px;background:#ffffffd8;box-shadow:0 10px 18px -10px #2a7a2a88;display:block;padding:10px 16px;text-align:left}}
.wxc .clock{{margin:0;text-align:left;font-size:34px}} .wxc .date{{text-align:left;margin:2px 0 0;font-size:11px}} .wxt{{font:700 22px system-ui;margin-top:6px;color:var(--acc)}} .wxt small{{font:500 10px system-ui;color:var(--mute);margin-left:6px}} .wx em{{align-self:center}}
.dots{{position:absolute;left:0;right:0;bottom:120px;display:flex;justify-content:center;gap:10px}} .dots i{{width:6px;height:6px;border-radius:50%;background:#26a32e55}} .dots i.a{{background:var(--acc)}}
.phone.home .dock{{height:80px;border-radius:30px}} .dk{{width:52px;height:52px;border:0;border-radius:15px}}
.title{{font:700 28px system-ui;margin:60px 24px 4px}} .sub{{color:var(--mute);margin:0 24px 22px;font-size:14px}}
.n{{display:flex;gap:12px;align-items:center;background:#fffffff2;border-radius:var(--r);margin:0 16px 12px;padding:14px;box-shadow:0 8px 20px -8px #2a7a2a88;animation:slide .6s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--i)*.12s);touch-action:pan-y;cursor:grab;position:relative;overflow:hidden}}
.n img{{width:46px;height:46px;border-radius:14px}} .n div{{flex:1;display:flex;flex-direction:column;gap:3px}} .n span{{font-size:13px;color:var(--mute)}} .n time{{font-size:11px;color:var(--mute);align-self:flex-start}}
.n.gone{{transition:transform .45s ease-in,opacity .45s;transform:translateX(120%);opacity:0}} .n.drag{{transition:none}}
@keyframes slide{{from{{opacity:0;transform:translateX(-40px)}}to{{opacity:1;transform:none}}}}
.quiet{{margin:6px 16px;padding:14px;text-align:center;border-radius:30px;background:#ffffff80;color:var(--mute);font-size:14px;cursor:pointer;transition:background .2s}} .quiet:hover{{background:#ffffffc0}}
.clear{{display:block;margin:18px auto;background:none;border:0;color:var(--acc);font:600 15px system-ui;cursor:pointer}}
.cc{{height:100%;overflow-y:auto;scrollbar-width:none;padding:46px 16px 28px;display:grid;align-content:start;grid-auto-rows:max-content;grid-template-columns:repeat(4,1fr);gap:12px}}
.card{{border:0;background:#fffffff0;border-radius:var(--r);box-shadow:0 8px 20px -8px #2a7a2a88;position:relative;overflow:hidden;cursor:pointer}}
.wide{{grid-column:span 2;height:70px;display:flex;align-items:center;justify-content:space-around}} .wide.on{{background:var(--acc)}}
.media{{grid-column:span 2;display:flex;align-items:center;justify-content:center;gap:12px;height:180px}}
.slider{{height:180px;position:relative;touch-action:none;cursor:ns-resize}} .slider b{{position:absolute;left:0;right:0;bottom:0;height:60%;background:linear-gradient(to top,#1a8f2a 0%,#2fb034 30%,#9ccb34 62%,#e3b93c 85%,#f2cf63 100%);background-size:100% 180px;background-position:bottom;transition:height .05s}} .slider b::after{{content:'';position:absolute;left:18%;right:18%;top:8px;height:5px;border-radius:3px;background:#ffffffcc}}
.t{{height:68px;border:0;border-radius:var(--r);background:#fffffff0;box-shadow:0 8px 20px -8px #2a7a2a88;position:relative;overflow:hidden;cursor:pointer;transition:transform .15s,background .25s,box-shadow .25s}}
.t:active{{transform:scale(.86)}} .t.on{{background:var(--acc);box-shadow:0 10px 24px -6px #26a32ecc}}
.g{{display:block;width:74%;height:74%;margin:auto;background:var(--ink);-webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center;transition:background .25s}}
.on .g{{background:#fff}} .wide .g{{width:42px;height:42px;margin:0}} .wide .bars{{display:flex;gap:3px;align-items:flex-end;height:22px}} .bars u{{width:5px;border-radius:2px;background:currentColor;animation:bar 1.6s ease-in-out infinite alternate}}
.wide.on{{color:#fff}} @keyframes bar{{to{{opacity:.35}}}} .play{{width:0;height:0;border-left:28px solid var(--ink);border-top:18px solid transparent;border-bottom:18px solid transparent;transition:.2s}} .play.pause{{width:28px;height:36px;border:0;background:linear-gradient(90deg,var(--ink) 38%,transparent 38% 62%,var(--ink) 62%)}}
.ripple{{position:absolute;border-radius:50%;background:#ffffff90;transform:scale(0);animation:rip .55s ease-out forwards;pointer-events:none}} @keyframes rip{{to{{transform:scale(4);opacity:0}}}}
.cap{{color:#a8dd90;text-align:center;font-size:12px;margin-top:10px;max-width:340px}}
{css_masks}
.t .g{{position:relative;z-index:2}}
.t[data-fx]::before{{content:'';position:absolute;pointer-events:none;opacity:0;transition:opacity .4s}} .t[data-fx].on::before{{opacity:1}}
.t[data-fx=beam].on{{background:linear-gradient(160deg,#f7da72,#e0b030)}} .t[data-fx=beam].on .g{{background:#4a3300;animation:flick 1.7s infinite}}
.t[data-fx=beam]::before{{inset:-60%;background:repeating-conic-gradient(#fff6c0b0 0 7deg,transparent 7deg 22deg);-webkit-mask-image:radial-gradient(circle,#000 8%,transparent 60%);mask-image:radial-gradient(circle,#000 8%,transparent 60%)}}
.t[data-fx=beam].on::before{{animation:spin 8s linear infinite}}
.t[data-fx=fill]::before{{left:0;right:0;bottom:0;height:150%;background:linear-gradient(to top,#ffe27add,#ffffff00 75%)}} .t[data-fx=fill].on::before{{animation:fillup 2.4s ease-in-out infinite}}
.t[data-fx=spin]::before{{inset:-60%;background:conic-gradient(from 0deg,transparent 0 55%,#d9a21f 72%,#ffd75a 90%,#fff3b0 100%)}} .t[data-fx=spin].on::before{{animation:spin 1.1s linear infinite}}
.t[data-fx=spin].on::after{{inset:4px;border-radius:22px;background:var(--acc);animation:none;box-shadow:none;z-index:1}} .t[data-g=turbo].on .g{{animation:shake .32s linear infinite}}
.t[data-fx=wave]::before,.t[data-fx=wave].on::after{{position:absolute;inset:auto;left:50%;top:50%;width:30%;height:30%;border:2px solid #ffffffcc;border-radius:50%;background:none;box-shadow:none;transform:translate(-50%,-50%) scale(.6);opacity:0}}
.t[data-fx=wave].on::before{{animation:wave 2s ease-out infinite}} .t[data-fx=wave].on::after{{animation:wave 2s ease-out 1s infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}} @keyframes flick{{0%,100%{{opacity:1}}45%{{opacity:.75}}50%{{opacity:1}}58%{{opacity:.85}}}}
@keyframes fillup{{from{{transform:translateY(100%)}}to{{transform:translateY(-40%)}}}} @keyframes shake{{25%{{transform:translateX(-1.3px) rotate(-4deg)}}75%{{transform:translateX(1.3px) rotate(4deg)}}}}
@keyframes wave{{0%{{transform:translate(-50%,-50%) scale(.6);opacity:.9}}100%{{transform:translate(-50%,-50%) scale(4.2);opacity:0}}}}
.t.on.long{{animation:remind 3.4s ease-in-out infinite}}
@keyframes remind{{0%,64%,100%{{transform:none;box-shadow:0 10px 24px -6px #26a32ecc,0 0 0 0 #e3b93c00}} 66%{{box-shadow:0 10px 24px -6px #26a32ecc,0 0 0 0 #e3b93ccc}} 70%{{transform:rotate(-6deg) scale(1.06)}} 75%{{transform:rotate(6deg) scale(1.06)}} 80%{{transform:rotate(-4deg)}} 85%{{transform:rotate(3deg)}} 90%{{transform:none}} 96%{{box-shadow:0 10px 24px -6px #26a32ecc,0 0 0 14px #e3b93c00}}}}
.cc.ready>*{{animation:none}}
.cc>*{{animation:rise .6s cubic-bezier(.2,.8,.2,1) backwards;animation-delay:calc(var(--i,0)*.045s)}}
.t:hover,.wide:hover{{transform:translateY(-3px)}} .t.on::after,.wide.on::after{{content:'';position:absolute;inset:0;border-radius:inherit;pointer-events:none;animation:breathe 2.6s ease-in-out infinite alternate}}
@keyframes breathe{{from{{box-shadow:inset 0 0 0 0 #ffffff00}}to{{box-shadow:inset 0 0 16px 2px #ffffff55}}}}
.pop{{animation:pop .55s cubic-bezier(.3,1.6,.5,1)!important}} @keyframes pop{{0%{{transform:scale(1)}}22%{{transform:scale(.8)}}62%{{transform:scale(1.1)}}100%{{transform:scale(1)}}}}
.pop .g{{animation:wig .6s ease}} @keyframes wig{{0%{{transform:rotate(0) scale(1)}}30%{{transform:rotate(-16deg) scale(1.3)}}62%{{transform:rotate(9deg) scale(.92)}}100%{{transform:rotate(0) scale(1)}}}}
.boing{{animation:boing .55s!important}} @keyframes boing{{0%{{transform:scale(1)}}28%{{transform:scale(.8,1.14)}}55%{{transform:scale(1.12,.9)}}80%{{transform:scale(.97,1.03)}}100%{{transform:scale(1)}}}}
.mb{{display:inline-block;cursor:pointer;transition:color .2s}} .mb:hover{{color:var(--ink)!important}} .mb:active{{transform:scale(.8)}}
.nl{{animation:nl .35s ease}} .nr{{animation:nr .35s ease}} @keyframes nl{{40%{{transform:translateX(-9px)}}}} @keyframes nr{{40%{{transform:translateX(9px)}}}}
.play{{cursor:pointer}} .play:hover{{filter:drop-shadow(0 0 6px #26a32e88)}}
.slider{{transition:transform .2s cubic-bezier(.3,1.6,.5,1)}} .slider.drag{{transform:scale(1.06)}} .slider.drag b::after{{left:10%;right:10%;height:6px}}
.clear{{transition:transform .15s,letter-spacing .25s}} .clear:hover{{letter-spacing:1.5px}} .clear:active{{transform:scale(.9)}} .quiet:active{{transform:scale(.96)}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}.app,.n{{opacity:1}}}}
</style></head><body>
<h1>KTC Green - motion prototype</h1><p class="hint">hover / tap icons, toggle tiles, drag sliders, swipe or clear notifications, move the pointer over a phone</p>
<div class="stage">
 <div><div class="phone home"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="hg">{home_rows}</div><div class="dots"><i></i><i class="a"></i><i></i></div><div class="dock">{home_dock}</div></div><p class="cap">Home: 5-column wide-dpi layout (matches Mi15 screenshot)</p></div>
 <div><div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="title" id="dt2"></div><div class="sub">3 need you · 4 quiet</div><div id="list">{notif}</div><div class="quiet" id="q">4 quiet notifications ›</div><button class="clear" id="clr">Clear all</button></div><p class="cap">Notifications: swipe to dismiss</p></div>
 <div><div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="cc">
  <button class="card wide on"><i class="g g-wifi"></i><span class="bars"><u style="height:8px"></u><u style="height:13px;animation-delay:.2s"></u><u style="height:20px;animation-delay:.4s"></u></span></button>
  <button class="card wide"><i class="g g-data"></i><span class="bars"><u style="height:8px"></u><u style="height:13px;animation-delay:.2s"></u><u style="height:20px;animation-delay:.4s"></u></span></button>
  <div class="card media"><span class="mb" data-d="-1" style="font-size:26px;color:#8aa">&#9664;</span><span class="play" id="pl"></span><span class="mb" data-d="1" style="font-size:26px;color:#8aa">&#9654;</span></div>
  <div class="card slider"><b style="height:62%"></b></div><div class="card slider"><b style="height:40%"></b></div>{tiles}</div></div><p class="cap">Control Center: 24 toggles (scroll inside): gold line runs around every one while on; temporary modes nudge after 7s</p></div>
</div>
<script>
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const tick=()=>{{const d=new Date();$('#clk').textContent=d.toTimeString().slice(0,5);const t=d.toLocaleDateString('en-GB',{{weekday:'short',day:'numeric',month:'short'}});$('#dt').textContent=t;$('#dt2').textContent=t}};tick();setInterval(tick,10000);
$$('.phone').forEach(p=>{{p.addEventListener('pointermove',e=>{{const r=p.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;p.style.setProperty('--ry',x*8+'deg');p.style.setProperty('--rx',-y*6+'deg');p.querySelector('.mesh').style.setProperty('--mx',x*-30+'px');p.querySelector('.mesh').style.setProperty('--my',y*-30+'px')}});p.addEventListener('pointerleave',()=>{{p.style.setProperty('--rx','0deg');p.style.setProperty('--ry','0deg')}})}});
function ripple(el,e){{const r=el.getBoundingClientRect(),s=Math.max(r.width,r.height)/2,i=document.createElement('span');i.className='ripple';i.style.cssText=`width:${{s}}px;height:${{s}}px;left:${{e.clientX-r.left-s/2}}px;top:${{e.clientY-r.top-s/2}}px`;el.appendChild(i);setTimeout(()=>i.remove(),600)}}
function replay(el,c){{el.classList.remove(c);void el.offsetWidth;el.classList.add(c);el.addEventListener('animationend',ev=>{{if(ev.target===el)el.classList.remove(c)}},{{once:true}})}}
$$('.cc>*').forEach((e,i)=>e.style.setProperty('--i',i));
const timers=new Map();function arm(t){{clearTimeout(timers.get(t));t.classList.remove('long');if(t.classList.contains('on')&&t.dataset.r)timers.set(t,setTimeout(()=>t.classList.add('long'),7000))}}
$$('.t[data-fx]').forEach(arm);
setTimeout(()=>$('.cc').classList.add('ready'),2300);
$$('.t,.wide').forEach(t=>t.addEventListener('click',e=>{{ripple(t,e);t.classList.toggle('on');replay(t,'pop');if(t.dataset.fx)arm(t)}}));
$$('.app').forEach(a=>a.addEventListener('click',()=>replay(a,'boing')));
$$('.mb').forEach(m=>m.addEventListener('click',()=>{{const c=m.dataset.d<0?'nl':'nr';m.classList.remove(c);void m.offsetWidth;m.classList.add(c)}}));
$('#q').addEventListener('click',()=>replay($('#q'),'pop'));
$('#pl').addEventListener('click',()=>{{$('#pl').classList.toggle('pause');replay($('#pl'),'pop')}});
$$('.slider').forEach(s=>{{const b=s.querySelector('b'),set=e=>{{const r=s.getBoundingClientRect();b.style.height=Math.max(8,Math.min(100,(r.bottom-e.clientY)/r.height*100))+'%'}};s.addEventListener('pointerdown',e=>{{s.setPointerCapture(e.pointerId);s.classList.add('drag');set(e);s.onpointermove=set}});s.addEventListener('pointerup',()=>{{s.onpointermove=null;s.classList.remove('drag')}})}});
function dismiss(n,delay=0){{setTimeout(()=>{{n.classList.add('gone');setTimeout(()=>n.remove(),450)}},delay)}}
$$('.n').forEach(n=>{{let x0=null;n.addEventListener('pointerdown',e=>{{x0=e.clientX;n.setPointerCapture(e.pointerId);n.classList.add('drag')}});n.addEventListener('pointermove',e=>{{if(x0!==null){{const d=e.clientX-x0;n.style.transform=`translateX(${{d}}px)`;n.style.opacity=1-Math.abs(d)/260}}}});n.addEventListener('pointerup',e=>{{const d=e.clientX-x0;x0=null;n.classList.remove('drag');if(Math.abs(d)>90)dismiss(n);else{{n.style.transform='';n.style.opacity=''}}}})}});
$('#clr').onclick=()=>$$('.n').forEach((n,i)=>dismiss(n,i*110));
$('#q').onclick=()=>{{$('#q').textContent='\\u2014 nothing urgent \\u2014'}};
</script></body></html>"""
open(f"{HERE}/prototype.html", "w", encoding="utf-8").write(html); print(len(html)//1024, "KB")
