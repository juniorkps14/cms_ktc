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
icons = {g: uri(ns["icon"](g), 144) for g in set(APPS) | {"browser"}}
TOG = ["bt","flash","rot","plane","pin","moon","batt","hot","eye","lock","scan","vib"]
def book():   # friendly open-book glyph for reading mode (replaces the eye)
    from PIL import ImageDraw
    k = 4; c = Image.new("L", (96*k, 96*k), 0); d = ImageDraw.Draw(c); u = 96*k/100
    for sgn in (1, -1):
        x = lambda v: (50 + sgn*(v-50))*u
        d.polygon([(x(10), 24*u), (x(47), 32*u), (x(47), 82*u), (x(10), 74*u)], fill=255)
        for i in range(3): d.line([(x(18), (38+i*11)*u), (x(40), (42+i*11)*u)], fill=0, width=int(3.2*u))
    return c.resize((96, 96), Image.LANCZOS)
def gmask(g):
    if g == "eye": a = book()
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
tiles = "".join(f'<button class="t{" on" if g in ("bt","rot","pin","vib") else ""}"><i class="g g-{g}"></i></button>' for g in TOG)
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
.title{{font:700 28px system-ui;margin:60px 24px 4px}} .sub{{color:var(--mute);margin:0 24px 22px;font-size:14px}}
.n{{display:flex;gap:12px;align-items:center;background:#fffffff2;border-radius:var(--r);margin:0 16px 12px;padding:14px;box-shadow:0 8px 20px -8px #2a7a2a88;animation:slide .6s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--i)*.12s);touch-action:pan-y;cursor:grab;position:relative;overflow:hidden}}
.n img{{width:46px;height:46px;border-radius:14px}} .n div{{flex:1;display:flex;flex-direction:column;gap:3px}} .n span{{font-size:13px;color:var(--mute)}} .n time{{font-size:11px;color:var(--mute);align-self:flex-start}}
.n.gone{{transition:transform .45s ease-in,opacity .45s;transform:translateX(120%);opacity:0}} .n.drag{{transition:none}}
@keyframes slide{{from{{opacity:0;transform:translateX(-40px)}}to{{opacity:1;transform:none}}}}
.quiet{{margin:6px 16px;padding:14px;text-align:center;border-radius:30px;background:#ffffff80;color:var(--mute);font-size:14px;cursor:pointer;transition:background .2s}} .quiet:hover{{background:#ffffffc0}}
.clear{{display:block;margin:18px auto;background:none;border:0;color:var(--acc);font:600 15px system-ui;cursor:pointer}}
.cc{{padding:46px 16px 0;display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}
.card{{border:0;background:#fffffff0;border-radius:var(--r);box-shadow:0 8px 20px -8px #2a7a2a88;position:relative;overflow:hidden;cursor:pointer}}
.wide{{grid-column:span 2;height:70px;display:flex;align-items:center;justify-content:space-around}} .wide.on{{background:var(--acc)}}
.media{{grid-column:span 2;display:flex;align-items:center;justify-content:center;gap:12px;height:180px}}
.slider{{height:180px;position:relative;touch-action:none;cursor:ns-resize}} .slider b{{position:absolute;left:0;right:0;bottom:0;height:60%;background:linear-gradient(to top,#1a8f2a 0%,#2fb034 30%,#9ccb34 62%,#e3b93c 85%,#f2cf63 100%);background-size:100% 180px;background-position:bottom;transition:height .05s}} .slider b::after{{content:'';position:absolute;left:18%;right:18%;top:8px;height:5px;border-radius:3px;background:#ffffffcc}}
.t{{aspect-ratio:1;border:0;border-radius:var(--r);background:#fffffff0;box-shadow:0 8px 20px -8px #2a7a2a88;position:relative;overflow:hidden;cursor:pointer;transition:transform .15s,background .25s,box-shadow .25s}}
.t:active{{transform:scale(.86)}} .t.on{{background:var(--acc);box-shadow:0 10px 24px -6px #26a32ecc}}
.g{{display:block;width:74%;height:74%;margin:auto;background:var(--ink);-webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center;transition:background .25s}}
.on .g{{background:#fff}} .wide .g{{width:42px;height:42px;margin:0}} .wide .bars{{display:flex;gap:3px;align-items:flex-end;height:22px}} .bars u{{width:5px;border-radius:2px;background:currentColor;animation:bar 1.6s ease-in-out infinite alternate}}
.wide.on{{color:#fff}} @keyframes bar{{to{{opacity:.35}}}} .play{{width:0;height:0;border-left:28px solid var(--ink);border-top:18px solid transparent;border-bottom:18px solid transparent;transition:.2s}} .play.pause{{width:28px;height:36px;border:0;background:linear-gradient(90deg,var(--ink) 38%,transparent 38% 62%,var(--ink) 62%)}}
.ripple{{position:absolute;border-radius:50%;background:#ffffff90;transform:scale(0);animation:rip .55s ease-out forwards;pointer-events:none}} @keyframes rip{{to{{transform:scale(4);opacity:0}}}}
.cap{{color:#a8dd90;text-align:center;font-size:12px;margin-top:10px}}
{css_masks}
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
 <div><div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="clock" id="clk">09:41</div><div class="date" id="dt"></div><div class="grid">{apps_html}</div><div class="dock">{dock}</div></div><p class="cap">Home: shimmer, glow, parallax tilt</p></div>
 <div><div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="title" id="dt2"></div><div class="sub">3 need you · 4 quiet</div><div id="list">{notif}</div><div class="quiet" id="q">4 quiet notifications ›</div><button class="clear" id="clr">Clear all</button></div><p class="cap">Notifications: swipe to dismiss</p></div>
 <div><div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="cc">
  <button class="card wide on"><i class="g g-wifi"></i><span class="bars"><u style="height:8px"></u><u style="height:13px;animation-delay:.2s"></u><u style="height:20px;animation-delay:.4s"></u></span></button>
  <button class="card wide"><i class="g g-data"></i><span class="bars"><u style="height:8px"></u><u style="height:13px;animation-delay:.2s"></u><u style="height:20px;animation-delay:.4s"></u></span></button>
  <div class="card media"><span class="mb" data-d="-1" style="font-size:26px;color:#8aa">&#9664;</span><span class="play" id="pl"></span><span class="mb" data-d="1" style="font-size:26px;color:#8aa">&#9654;</span></div>
  <div class="card slider"><b style="height:62%"></b></div><div class="card slider"><b style="height:40%"></b></div>{tiles}</div></div><p class="cap">Control Center: ripple, glow, drag sliders</p></div>
</div>
<script>
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const tick=()=>{{const d=new Date();$('#clk').textContent=d.toTimeString().slice(0,5);const t=d.toLocaleDateString('en-GB',{{weekday:'short',day:'numeric',month:'short'}});$('#dt').textContent=t;$('#dt2').textContent=t}};tick();setInterval(tick,10000);
$$('.phone').forEach(p=>{{p.addEventListener('pointermove',e=>{{const r=p.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;p.style.setProperty('--ry',x*8+'deg');p.style.setProperty('--rx',-y*6+'deg');p.querySelector('.mesh').style.setProperty('--mx',x*-30+'px');p.querySelector('.mesh').style.setProperty('--my',y*-30+'px')}});p.addEventListener('pointerleave',()=>{{p.style.setProperty('--rx','0deg');p.style.setProperty('--ry','0deg')}})}});
function ripple(el,e){{const r=el.getBoundingClientRect(),s=Math.max(r.width,r.height)/2,i=document.createElement('span');i.className='ripple';i.style.cssText=`width:${{s}}px;height:${{s}}px;left:${{e.clientX-r.left-s/2}}px;top:${{e.clientY-r.top-s/2}}px`;el.appendChild(i);setTimeout(()=>i.remove(),600)}}
function replay(el,c){{el.classList.remove(c);void el.offsetWidth;el.classList.add(c);el.addEventListener('animationend',ev=>{{if(ev.target===el)el.classList.remove(c)}},{{once:true}})}}
$$('.cc>*').forEach((e,i)=>e.style.setProperty('--i',i));
$$('.t,.wide').forEach(t=>t.addEventListener('click',e=>{{ripple(t,e);t.classList.toggle('on');replay(t,'pop')}}));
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
