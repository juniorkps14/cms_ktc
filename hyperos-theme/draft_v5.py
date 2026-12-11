"""Draft v5: 3-stop vertical gradients (colour -> white -> colour) behind the icon-only Bento control center."""
import os, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
s4 = open(f"{HERE}/draft_v4.py").read(); ns = {"__name__": "x", "__file__": f"{HERE}/draft_v4.py"}
exec(s4[:s4.index("sheet = Image.new")], ns)
PW = ns["PW"]; SENT = (131, 7, 211, 255); H = 920
orig_panel = ns["panel"]
def panel(): im, d = orig_panel(); d.rectangle([0, 0, PW, 1000], fill=SENT); return im, d
ns["panel"] = panel
def grad(top, bot, h=H):
    t = np.linspace(0, 1, h)[:, None]; w = 2*np.minimum(t, 1-t)                  # 0 at ends, 1 at middle
    w = w*w*(3-2*w)                                                             # smoothstep, white peaks at centre
    ends = np.where(t < .5, np.array(top)[None, :], np.array(bot)[None, :]).astype(np.float32)
    col = ends*(1-w) + 255*w
    return np.repeat(col[:, None, :], PW, axis=1) + np.random.default_rng(5).normal(0, .8, (h, PW, 3))
OPTS = [  # (top, bottom, active-tile colour)
    ((255,185,142), (191,228,248), (255,140,80)),    # 1 KTC: peach -> white -> sky
    ((191,228,248), (255,185,142), (30,120,200)),    # 2 reverse: sky -> white -> peach
    ((27,111,166),  (178,76,23),   (255,255,255)),   # 3 bold: deep blue -> white -> deep orange
    ((0,0,0),       (0,0,0),       (255,185,142)),   # 4 OLED: black -> white -> black
]
sheet = Image.new("RGB", (PW*4 + 150, H + 40), (14,14,14))
for i, (a, b, acc) in enumerate(OPTS):
    ns["acc"] = acc; im = ns["E"]().convert("RGB").crop((0, 0, PW, H)); arr = np.asarray(im).astype(np.float32)
    bg = (np.abs(arr - np.array(SENT[:3])).max(axis=2) <= 1); g = grad(a, b); arr[bg] = g[bg]
    sheet.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (30 + i*(PW+30), 20))
sheet.save(f"{HERE}/draft_v5.png"); print("ok")
