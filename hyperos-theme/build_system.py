"""Builds system.html: green theme applied to system screens (lock, settings, recents, app list, components)."""
import os, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(f"{HERE}/build_proto.py").read(); head = src[:src.index("apps_html = ")]
ns = {"__name__": "x", "__file__": f"{HERE}/build_proto.py"}; exec(head, ns)
uri, icons, COL, css_masks, APPS = ns["uri"], ns["icons"], ns["COL"], ns["css_masks"], ns["APPS"]

def xmask(fn):   # extra glyph masks, same optical size as the rest
    k = 4; c = Image.new("L", (384, 384), 0); d = ImageDraw.Draw(c); u = 3.84
    P = lambda pts: [(x*u, y*u) for x, y in pts]
    ln = lambda pts, w=8: d.line(P(pts), fill=255, width=int(w*u), joint="curve")
    fn(d, u, ln, P); a = c.resize((96, 96), Image.LANCZOS); a = a.crop(a.getbbox()); kk = 80/max(a.size)
    a = a.resize((max(1, round(a.width*kk)), max(1, round(a.height*kk))), Image.LANCZOS)
    cv = Image.new("L", (96, 96), 0); cv.paste(a, ((96-a.width)//2, (96-a.height)//2)); out = Image.new("RGBA", (96, 96), (0, 0, 0, 255)); out.putalpha(cv); return uri(out, 96)
def power(d, u, ln, P): d.arc([14*u, 14*u, 86*u, 92*u], -60, 240, fill=255, width=int(8*u)); ln([(50, 8), (50, 50)], 9)
def search(d, u, ln, P): d.ellipse([12*u, 12*u, 60*u, 60*u], outline=255, width=int(8*u)); ln([(54, 54), (86, 86)], 10)
def chev(d, u, ln, P): ln([(34, 14), (66, 50), (34, 86)], 10)
def check(d, u, ln, P): ln([(16, 54), (40, 78), (86, 26)], 12)
def close(d, u, ln, P): ln([(18, 18), (82, 82)], 11); ln([(82, 18), (18, 82)], 11)
def finger(d, u, ln, P):
    for r, a0, a1 in ((40, 200, 340), (28, 190, 350), (16, 180, 360)): d.arc([(50-r)*u, (52-r)*u, (50+r)*u, (52+r)*u], a0, a1, fill=255, width=int(6*u))
    ln([(50, 52), (50, 80)], 7); ln([(34, 58), (34, 74)], 7); ln([(66, 58), (66, 70)], 7)
def minus(d, u, ln, P): ln([(16, 50), (84, 50)], 11)
XM = {"power": power, "search": search, "chev": chev, "check": check, "close": close, "finger": finger}
xcss = "\n".join(f".g-{k}{{-webkit-mask-image:url({xmask(f)});mask-image:url({xmask(f)})}}" for k, f in XM.items())
iccss = "\n".join(f".ic-{g}{{background-image:url({icons[g]})}}" for g in icons)
NAME = {"phone":"Phone","msg":"Messages","camera":"Camera","photos":"Gallery","settings":"Settings","clock":"Clock","cal":"Calendar","chrome":"Chrome","music":"Music","notes":"Notes","calc":"Calculator","files":"Files","weather":"Weather","play":"Play Store","maps":"Maps","gmail":"Gmail"}
G = lambda g: f'<i class="g g-{g}"></i>'
IC = lambda g, c="": f'<i class="ic ic-{g} {c}"></i>'

# ---------- screens ----------
lock = f'''<div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="lock">
<div class="sb"><span>AIS | TRUE-H</span><span>86%</span></div><div class="lk-clock" id="lc">09:41</div><div class="lk-date" id="ld"></div>
<div class="lk-n"><div class="n"><b>Missed call</b><span>Mom · 2 calls</span><time>09:12</time></div><div class="n"><b>KTC Registrar</b><span>Schedule updated: Room B204</span><time>08:40</time></div></div>
<div class="lk-bot"><button class="sqb">{G("flash")}</button><button class="fp" id="fp"><i class="ring"></i>{G("finger")}</button><button class="sqb">{IC("camera","mini")}</button></div><div class="bar"></div></div></div>'''
def row(c, g, label, val="", sw=None, last=False):
    right = f'<span class="sw{" on" if sw else ""}"></span>' if sw is not None else (f'<em>{val}</em>{G("chev")}' if val != "" else G("chev"))
    return f'<div class="row"><span class="chip" style="--c:{c}">{G(g)}</span><b>{label}</b><div class="rt">{right}</div></div>'
settings = f'''<div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="scroll"><h2>Settings</h2>
<div class="search">{G("search")}<span>Search settings</span></div>
<div class="card prof"><span class="av">K</span><div><b>KTC Student</b><small>Kalasin Technical College</small></div>{G("chev")}</div>
<div class="grp card">{row("#26a32e","wifi","Wi-Fi",sw=True)}{row("#1a73e8","bt","Bluetooth",sw=True)}{row("#00897b","data","Mobile network","TRUE-H")}{row("#ff9800","hot","Hotspot",sw=False)}</div>
<div class="grp card">{row("#607d8b","auto","Display","")}{row("#8e24aa","mute","Sound","")}{row("#43a047","batt","Battery","86%")}{row("#455a64","dark","Dark mode",sw=False)}</div>
<div class="grp card">{row("#e53935","lock","Privacy","")}{row("#ea4335","pin","Location",sw=True)}{row("#3949ab","qr","About phone","HyperOS")}</div></div></div>'''
recents = f'''<div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="rc-top"><span class="chip2">4 apps · 1.8 GB free</span></div>
<div class="rc" id="rc">{"".join(f'<div class="rcard"><div class="rh">{IC(g)}<b>{NAME[g]}</b></div><div class="rb"><i style="background:{COL[g]}"></i><i></i><i></i><i style="width:60%"></i><div class="blk"><u></u><u></u></div></div></div>' for g in ("maps","msg","settings","chrome"))}</div>
<div class="rc-hint">swipe a card up to close it</div><button class="pillbtn" id="rcclr">{G("close")}<span>Clear all</span></button></div>'''
drawer = f'''<div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="scroll"><div class="search">{G("search")}<span>Search apps</span></div>
<div class="sect">Suggested</div><div class="sug">{"".join(f'<div class="s1">{IC(g)}<small>{NAME[g]}</small></div>' for g in ("phone","camera","chrome","music"))}</div>
<div class="sect">All apps</div><div class="card list">{"".join(f'<div class="arow">{IC(g,"sm")}<b>{NAME[g]}</b></div>' for g in sorted(NAME, key=lambda k: NAME[k]))}</div></div>
<div class="rail">{"".join(f"<span>{c}</span>" for c in "ACFGMNPSW")}</div></div>'''
comps = f'''<div class="phone"><div class="mesh"><i></i><i></i><i></i><i></i></div><div class="scroll"><h2>Components</h2>
<div class="sect">Buttons</div><div class="brow"><button class="btn f">Confirm</button><button class="btn t">Tonal</button></div><div class="brow"><button class="btn o">Outline</button><button class="btn x">Text</button></div>
<div class="sect">Controls</div><div class="card pad"><div class="ctl"><span>Switch</span><span class="sw on"></span></div><div class="ctl"><span>Checkbox</span><span class="cb on">{G("check")}</span></div><div class="ctl"><span>Radio</span><span class="rd on"></span></div></div>
<div class="sect">Chips</div><div class="chips"><span class="chip3 sel">Today</span><span class="chip3">Week</span><span class="chip3">Month</span><span class="chip3">Year</span></div>
<div class="sect">Progress</div><div class="card pad"><div class="prog"><b style="width:72%"></b></div><div class="prog"><b style="width:38%"></b></div><div class="hs" id="hs"><b style="width:55%"></b></div></div>
<div class="sect">Tabs</div><div class="seg" id="seg"><i></i><span class="on">Chats</span><span>Calls</span><span>Files</span></div>
<div class="sect">Dialog</div><div class="card dlg"><b>Allow camera access?</b><small>KTC Chat wants to use your camera while the app is open.</small><div class="brow"><button class="btn x">Deny</button><button class="btn f">Allow</button></div></div>
<div class="sect">Power menu</div><div class="pm"><button class="sqb big">{G("power")}<small>Power off</small></button><button class="sqb big">{G("sync")}<small>Restart</small></button><button class="sqb big">{G("rec")}<small>Record</small></button></div>
<button class="btn f wide" id="tbtn">Show toast</button></div><div class="toast" id="toast">{G("check")}<span>Saved</span></div></div>'''
tokens = '''<div class="tokens"><span style="background:#26a32e">#26A32E accent</span><span style="background:#a8e08a;color:#14301a">#A8E08A mesh</span><span style="background:#fff;color:#14301a">#FFFFFF card</span><span style="background:#e3b93c;color:#14301a">#E3B93C gold (sliders, alerts)</span><span style="background:#14301a">#14301A ink</span><span class="rad">radius 26 · shadow 0 8 20 -8</span></div>'''
CSS = r'''
:root{--ink:#14301a;--mute:#667a5e;--acc:#26a32e;--gold:#e3b93c;--r:26px}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
body{background:#0e1512;font-family:system-ui,-apple-system,'Noto Sans Thai',sans-serif;color:var(--ink);padding:24px 12px 50px}
h1{color:#a8dd90;font:500 14px system-ui;text-align:center;margin-bottom:6px}.hint{color:#6b8c7e;font-size:12px;text-align:center;margin-bottom:14px}
.tokens{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-bottom:22px}.tokens span{font:600 11px system-ui;color:#fff;padding:7px 12px;border-radius:14px}.tokens .rad{background:#1d2b23;color:#9fc}
.stage{display:flex;flex-wrap:wrap;gap:28px;justify-content:center}.cap{color:#a8dd90;text-align:center;font-size:12px;margin-top:10px;max-width:340px}
.phone{position:relative;width:340px;height:720px;border-radius:44px;overflow:hidden;background:#fff;box-shadow:0 30px 60px #0008;isolation:isolate}
.mesh{position:absolute;inset:-20%;z-index:-1;filter:blur(30px)}.mesh i{position:absolute;border-radius:50%;width:70%;height:50%;animation:drift 14s ease-in-out infinite alternate}
.mesh i:nth-child(1){background:#a8e08a;left:0;top:0}.mesh i:nth-child(2){background:#cdeebb;right:0;top:30%;animation-delay:-4s}.mesh i:nth-child(3){background:#86d46e;right:0;bottom:0;animation-delay:-8s}.mesh i:nth-child(4){background:#d6f2c0;left:0;bottom:12%;animation-delay:-2s}
@keyframes drift{to{transform:translate(12%,10%) scale(1.15)}}@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.g{display:block;width:60%;height:60%;margin:auto;background:var(--ink);-webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center}
.ic{display:block;width:44px;height:44px;border-radius:13px;background-size:cover;box-shadow:0 6px 10px -5px #2a7a2a99}.ic.sm{width:40px;height:40px}.ic.mini{width:100%;height:100%;border-radius:inherit;box-shadow:none}
.card{background:#fffffff0;border-radius:var(--r);box-shadow:0 8px 20px -8px #2a7a2a88}
.scroll{height:100%;overflow-y:auto;scrollbar-width:none;padding:52px 16px 30px}.scroll::-webkit-scrollbar{display:none}
h2{font:700 28px system-ui;margin:0 4px 14px}.sect{font:600 12px system-ui;color:var(--mute);letter-spacing:.8px;text-transform:uppercase;margin:16px 6px 8px}
.sb{display:flex;justify-content:space-between;font-size:12px;color:var(--mute);padding:0 6px}
/* lock */
.lock{height:100%;padding:40px 18px 20px;display:flex;flex-direction:column}.lk-clock{text-align:center;font:700 80px/1 system-ui;margin-top:46px;letter-spacing:1px}.lk-date{text-align:center;color:var(--mute);margin-top:8px}
.lk-n{margin-top:40px}.n{position:relative;background:#fffffff2;border-radius:var(--r);padding:12px 14px;margin-bottom:10px;display:flex;flex-direction:column;gap:2px;box-shadow:0 8px 20px -8px #2a7a2a88;animation:rise .6s backwards}.n:nth-child(2){animation-delay:.12s}.n span{font-size:13px;color:var(--mute)}.n time{position:absolute;right:14px;top:12px;font-size:11px;color:var(--mute)}
.lk-bot{margin-top:auto;display:flex;justify-content:space-between;align-items:center;padding:0 6px}.sqb{width:56px;height:56px;border:0;border-radius:20px;background:#fffffff0;box-shadow:0 8px 20px -8px #2a7a2a88;overflow:hidden;cursor:pointer;transition:transform .15s}.sqb:active{transform:scale(.88)}
.fp{position:relative;width:78px;height:78px;border:0;border-radius:50%;background:#fffffff5;box-shadow:0 10px 24px -8px #2a7a2a99;cursor:pointer;overflow:hidden;transition:transform .15s}.fp:active{transform:scale(.92)}.fp .g{position:relative;z-index:2;width:46%;height:46%;background:var(--acc)}
.fp .ring{position:absolute;inset:-40%;background:conic-gradient(transparent 0 55%,#d9a21f 72%,#ffd75a 90%,#fff3b0 100%);opacity:0;transition:opacity .3s}.fp::after{content:'';position:absolute;inset:4px;border-radius:50%;background:#fff;z-index:1}
.fp.scan .ring{opacity:1;animation:spin 1s linear infinite}.fp.ok .g{background:#fff}.fp.ok::after{background:var(--acc)}@keyframes spin{to{transform:rotate(360deg)}}
.bar{align-self:center;width:110px;height:5px;border-radius:3px;background:#14301a55;margin-top:18px;animation:bob 2.6s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-5px);opacity:.5}}
/* settings */
.search{display:flex;align-items:center;gap:10px;background:#ffffffb0;border-radius:24px;padding:11px 16px;margin-bottom:14px;color:var(--mute);font-size:14px}.search .g{width:18px;height:18px;margin:0;background:var(--mute)}
.prof{display:flex;align-items:center;gap:12px;padding:14px;margin-bottom:14px}.prof div{flex:1;display:flex;flex-direction:column}.prof small{color:var(--mute);font-size:12px}.av{width:44px;height:44px;border-radius:50%;background:var(--acc);color:#fff;display:grid;place-items:center;font-weight:700}.prof .g{width:18px;height:18px;margin:0;background:#9aa}
.grp{margin-bottom:14px;padding:4px 0}.row{display:flex;align-items:center;gap:12px;padding:10px 14px;cursor:pointer;transition:background .2s;position:relative}.row:hover{background:#26a32e10}.row+.row::before{content:'';position:absolute;left:62px;right:14px;top:0;height:1px;background:#14301a14}
.chip{width:36px;height:36px;border-radius:11px;background:var(--c);display:grid;place-items:center;box-shadow:0 5px 9px -4px var(--c)}.chip .g{background:#fff;width:62%;height:62%}.row b{flex:1;font-weight:600;font-size:15px}.rt{display:flex;align-items:center;gap:6px;color:var(--mute);font-size:13px}.rt em{font-style:normal}.rt .g{width:14px;height:14px;margin:0;background:#9aa}
.sw{display:inline-block;position:relative;width:46px;height:28px;border-radius:14px;background:#cdd8c9;transition:background .25s;cursor:pointer;flex:none}.sw::after{content:'';position:absolute;left:3px;top:3px;width:22px;height:22px;border-radius:50%;background:#fff;box-shadow:0 2px 5px #0003;transition:transform .3s cubic-bezier(.3,1.6,.5,1)}.sw.on{background:var(--acc)}.sw.on::after{transform:translateX(18px)}.sw:active::after{width:28px}.sw.on:active::after{transform:translateX(12px)}
/* recents */
.rc-top{text-align:center;padding-top:48px}.chip2{display:inline-block;background:#ffffffb0;border-radius:20px;padding:7px 14px;font-size:12px;color:var(--mute)}
.rc{position:absolute;left:0;right:0;top:100px;height:470px;display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding:0 65px;scrollbar-width:none;align-items:flex-start}.rc::-webkit-scrollbar{display:none}
.rcard{flex:0 0 210px;height:440px;background:#fffffff2;border-radius:28px;scroll-snap-align:center;box-shadow:0 14px 28px -10px #2a7a2a99;padding:12px;display:flex;flex-direction:column;gap:10px;touch-action:pan-x;cursor:grab;transition:transform .4s cubic-bezier(.3,1.2,.5,1),opacity .4s;animation:rise .6s backwards}.rcard:nth-child(2){animation-delay:.1s}.rcard:nth-child(3){animation-delay:.2s}.rcard:nth-child(4){animation-delay:.3s}
.rcard.drag{transition:none}.rcard.gone{transform:translateY(-120%)!important;opacity:0}.rh{display:flex;align-items:center;gap:8px}.rh .ic{width:28px;height:28px;border-radius:9px}.rh b{font-size:13px}
.rb{flex:1;border-radius:18px;background:#f1f6ee;padding:12px;display:flex;flex-direction:column;gap:9px}.rb i{display:block;height:34px;border-radius:10px;background:#dbe8d4}.rb i:first-child{height:70px;opacity:.9}.blk{display:flex;gap:9px;margin-top:auto}.blk u{flex:1;height:70px;border-radius:12px;background:#dbe8d4}
.rc-hint{position:absolute;left:0;right:0;bottom:104px;text-align:center;font-size:12px;color:var(--mute)}.pillbtn{position:absolute;left:50%;bottom:36px;transform:translateX(-50%);display:flex;align-items:center;gap:8px;border:0;border-radius:26px;padding:12px 22px;background:#fffffff0;box-shadow:0 8px 20px -8px #2a7a2a88;font:600 14px system-ui;color:var(--ink);cursor:pointer;transition:transform .15s}.pillbtn:active{transform:translateX(-50%) scale(.92)}.pillbtn .g{width:14px;height:14px;margin:0}
/* drawer */
.sug{display:flex;justify-content:space-between;padding:0 4px}.s1{display:flex;flex-direction:column;align-items:center;gap:6px;cursor:pointer;transition:transform .2s cubic-bezier(.3,1.6,.5,1)}.s1:hover{transform:translateY(-4px)}.s1:active{transform:scale(.88)}.s1 .ic{width:58px;height:58px;border-radius:17px}.s1 small{font-size:11px;color:var(--mute)}
.list{padding:6px 0}.arow{display:flex;align-items:center;gap:14px;padding:8px 16px;cursor:pointer;transition:background .2s,transform .15s}.arow:hover{background:#26a32e12}.arow:active{transform:scale(.97)}.arow b{font-weight:600;font-size:15px}
.rail{position:absolute;right:6px;top:170px;bottom:70px;display:flex;flex-direction:column;justify-content:space-between;font-size:10px;color:var(--mute);font-weight:600}
/* components */
.brow{display:flex;gap:10px;margin-bottom:10px}.btn{flex:1;border:0;border-radius:22px;padding:13px;font:600 14px system-ui;cursor:pointer;transition:transform .15s,box-shadow .2s;position:relative;overflow:hidden}.btn:active{transform:scale(.94)}.btn.wide{width:100%;margin-top:16px}
.btn.f{background:var(--acc);color:#fff;box-shadow:0 8px 16px -6px #26a32ecc}.btn.t{background:#26a32e22;color:#177d1f}.btn.o{background:#ffffff80;color:var(--ink);box-shadow:inset 0 0 0 2px #26a32e}.btn.x{background:transparent;color:#177d1f}.btn.x:hover{background:#26a32e14}
.pad{padding:6px 14px}.ctl{display:flex;justify-content:space-between;align-items:center;padding:10px 0;font-size:14px;font-weight:600}.ctl+.ctl{border-top:1px solid #14301a14}
.cb,.rd{width:24px;height:24px;border:2px solid #aab8a6;display:grid;place-items:center;transition:.2s;cursor:pointer}.cb{border-radius:8px}.rd{border-radius:50%}.cb .g{width:15px;height:15px;margin:0;background:#fff;opacity:0;transform:scale(.4);transition:.25s cubic-bezier(.3,1.6,.5,1)}
.cb.on{background:var(--acc);border-color:var(--acc)}.cb.on .g{opacity:1;transform:none}.rd.on{border-color:var(--acc);box-shadow:inset 0 0 0 5px #fff,inset 0 0 0 12px var(--acc)}
.chips{display:flex;gap:8px;flex-wrap:wrap}.chip3{padding:8px 16px;border-radius:18px;background:#ffffffb0;font-size:13px;font-weight:600;cursor:pointer;transition:.2s}.chip3.sel{background:var(--acc);color:#fff;box-shadow:0 6px 12px -5px #26a32ecc}.chip3:active{transform:scale(.92)}
.prog,.hs{height:10px;border-radius:5px;background:#14301a14;margin:12px 0;overflow:hidden}.prog b,.hs b{display:block;height:100%;border-radius:5px;background:linear-gradient(90deg,#26a32e,#9ccb34 65%,#e3b93c);background-size:260px 100%;position:relative;transition:width .4s}.prog b::after{content:'';position:absolute;inset:0;background:linear-gradient(100deg,transparent 30%,#ffffffaa 50%,transparent 70%);animation:sh 2.4s infinite}@keyframes sh{from{transform:translateX(-100%)}to{transform:translateX(100%)}}.hs{cursor:ew-resize;height:14px}
.seg{position:relative;display:flex;background:#ffffffa0;border-radius:22px;padding:4px}.seg span{flex:1;text-align:center;padding:9px 0;font-size:13px;font-weight:600;position:relative;z-index:1;cursor:pointer;transition:color .2s}.seg span.on{color:#fff}.seg i{position:absolute;top:4px;bottom:4px;left:4px;width:calc((100% - 8px)/3);border-radius:18px;background:var(--acc);box-shadow:0 6px 12px -5px #26a32ecc;transition:transform .35s cubic-bezier(.3,1.4,.5,1)}
.dlg{padding:18px}.dlg b{font-size:16px;display:block;margin-bottom:6px}.dlg small{display:block;color:var(--mute);font-size:13px;margin-bottom:14px;line-height:1.4}.dlg .brow{margin:0}
.pm{display:flex;gap:10px}.sqb.big{flex:1;height:84px;width:auto;border-radius:24px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}.sqb.big .g{width:28px;height:28px;margin:0}.sqb.big small{font-size:11px;color:var(--mute)}
.toast{position:absolute;left:50%;bottom:30px;transform:translate(-50%,120px);display:flex;align-items:center;gap:8px;background:#14301aee;color:#fff;padding:11px 18px;border-radius:24px;font-size:14px;font-weight:600;transition:transform .45s cubic-bezier(.3,1.5,.5,1);z-index:5}.toast.show{transform:translate(-50%,0)}.toast .g{width:16px;height:16px;margin:0;background:#9ced8a}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
'''
JS = r'''
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const tick=()=>{const d=new Date();$('#lc').textContent=d.toTimeString().slice(0,5);$('#ld').textContent=d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long'})};tick();setInterval(tick,10000);
$$('.sw').forEach(s=>s.addEventListener('click',()=>s.classList.toggle('on')));$$('.cb').forEach(s=>s.addEventListener('click',()=>s.classList.toggle('on')));
$$('.rd').forEach(s=>s.addEventListener('click',()=>s.classList.toggle('on')));
$$('.chip3').forEach(c=>c.addEventListener('click',()=>{$$('.chip3').forEach(x=>x.classList.remove('sel'));c.classList.add('sel')}));
$('#fp').addEventListener('click',()=>{const f=$('#fp');f.classList.remove('ok');f.classList.add('scan');setTimeout(()=>{f.classList.remove('scan');f.classList.add('ok');f.querySelector('.g').className='g g-check'},1400);setTimeout(()=>{f.classList.remove('ok');f.querySelector('.g').className='g g-finger'},3000)});
$$('.seg span').forEach((s,i)=>s.addEventListener('click',()=>{$$('.seg span').forEach(x=>x.classList.remove('on'));s.classList.add('on');$('#seg i').style.transform=`translateX(${i*100}%)`}));
const hs=$('#hs'),setH=e=>{const r=hs.getBoundingClientRect();hs.firstElementChild.style.width=Math.max(4,Math.min(100,(e.clientX-r.left)/r.width*100))+'%'};hs.addEventListener('pointerdown',e=>{hs.setPointerCapture(e.pointerId);setH(e);hs.onpointermove=setH});hs.addEventListener('pointerup',()=>hs.onpointermove=null);
$('#tbtn').addEventListener('click',()=>{const t=$('#toast');t.classList.add('show');clearTimeout(t.h);t.h=setTimeout(()=>t.classList.remove('show'),1800)});
$$('.rcard').forEach(c=>{let y0=null;c.addEventListener('pointerdown',e=>{y0=e.clientY;c.classList.add('drag');c.setPointerCapture(e.pointerId)});c.addEventListener('pointermove',e=>{if(y0!==null){const d=Math.min(0,e.clientY-y0);c.style.transform=`translateY(${d}px)`;c.style.opacity=1+d/320}});c.addEventListener('pointerup',e=>{const d=e.clientY-y0;y0=null;c.classList.remove('drag');if(d<-90){c.classList.add('gone');setTimeout(()=>c.remove(),420)}else{c.style.transform='';c.style.opacity=''}})});
$('#rcclr').addEventListener('click',()=>$$('.rcard').forEach((c,i)=>setTimeout(()=>{c.classList.add('gone');setTimeout(()=>c.remove(),420)},i*110)));
'''
html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>KTC Green - system screens</title>
<meta name="claude:search" content="Interactive phone-theme prototype of system screens in a fresh green flat style: lock screen with fingerprint scan, settings list with switches, recents cards you swipe up to close, app list, and a component sheet with buttons, controls, tabs, dialog and power menu. Resembles a Pixel or HyperOS style system UI concept.">
<style>{CSS}{css_masks}{xcss}{iccss}</style></head><body><h1>KTC Green - system screens</h1><p class="hint">same tokens as the home and control center prototype</p>{tokens}
<div class="stage"><div>{lock}<p class="cap">Lock screen: tap the fingerprint</p></div><div>{settings}<p class="cap">Settings: scroll, toggle switches</p></div><div>{recents}<p class="cap">Recents: swipe cards up, Clear all</p></div><div>{drawer}<p class="cap">App list: scroll</p></div><div>{comps}<p class="cap">Components: scroll, tap everything</p></div></div>
<script>{JS}</script></body></html>'''
open(f"{HERE}/system.html", "w", encoding="utf-8").write(html); print(len(html)//1024, "KB")
