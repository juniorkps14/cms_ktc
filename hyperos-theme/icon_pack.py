"""KTC Green icon pack: many extra apps in the same squircle / flat-glass style. Import `pack_icon(key)`; PACK_PKGS maps package -> key."""
import os, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(f"{HERE}/draft_v2.py").read(); _ns = {"__name__": "x", "__file__": f"{HERE}/draft_v2.py"}
exec(src[:src.index("def shadowed")], _ns)
S, font, _finish = _ns["S"], _ns["font"], _ns["finish"]
RED, BLUE, GRN, YEL, ORG = (234,67,53), (66,133,244), (52,168,83), (251,188,4), (255,112,40)
DK, ACC, WH = (20,48,26), (38,163,46), (255,255,255)
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1,3,5))

def squircle(bg):
    sc = 4; n = S*sc; m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).rounded_rectangle([0,0,n-1,n-1], int(n*.28), fill=255)
    if isinstance(bg[0], tuple):                       # diagonal 2-colour gradient
        yy, xx = np.mgrid[0:n, 0:n]; t = ((xx + yy) / (2*n))[..., None]
        a = np.array(bg[0], np.float32); b = np.array(bg[1], np.float32); arr = (a*(1-t) + b*t).astype(np.uint8)
        im = Image.fromarray(arr).convert("RGBA")
    else: im = Image.new("RGBA", (n, n), bg + (255,))
    im.putalpha(m); return im, sc, n

def pack_icon(key):
    bg, code = SPEC[key]; im, sc, n = squircle(bg); d = ImageDraw.Draw(im); u = n/100.0; Wh = WH + (255,); B = bg if not isinstance(bg[0], tuple) else bg[0]
    c = lambda col: tuple(col) if len(col) == 4 else tuple(col) + (255,)
    E  = lambda x0,y0,x1,y1,**k: d.ellipse([x0*u,y0*u,x1*u,y1*u], **k)
    R  = lambda x0,y0,x1,y1,r,**k: d.rounded_rectangle([x0*u,y0*u,x1*u,y1*u], int(r*u), **k)
    P  = lambda pts,**k: d.polygon([(x*u,y*u) for x,y in pts], **k)
    L  = lambda pts,w,col=Wh: d.line([(x*u,y*u) for x,y in pts], fill=col, width=max(1,int(w*u)), joint="curve")
    def LR(pts, w, col=Wh):                              # line with round caps
        L(pts, w, col)
        for x, y in (pts[0], pts[-1]): E(x-w/2, y-w/2, x+w/2, y+w/2, fill=col)
    T  = lambda x,y,t,sz,col=Wh,b=True: d.text((x*u,y*u), t, font=font(int(sz*u), b), fill=col, anchor="mm")
    AR = lambda cx,cy,r,a0,a1,w,col=Wh: d.arc([(cx-r)*u,(cy-r)*u,(cx+r)*u,(cy+r)*u], a0, a1, fill=col, width=max(1,int(w*u)))
    RING = lambda cx,cy,r,w,col=Wh: E(cx-r,cy-r,cx+r,cy+r, outline=col, width=max(1,int(w*u)))
    def STAR(cx, cy, r, k=4, ir=.28, col=Wh, rot=-90):
        pts = []
        for i in range(k*2):
            a = np.deg2rad(rot + i*180/k); rr = r if i % 2 == 0 else r*ir; pts.append((cx+rr*np.cos(a), cy+rr*np.sin(a)))
        P(pts, fill=col)
    exec(code, {"np": np, "Image": Image, "d": d, "u": u, "E": E, "R": R, "P": P, "L": L, "LR": LR, "T": T, "AR": AR, "RING": RING, "STAR": STAR,
                "Wh": Wh, "BG": c(B), "c": c, "RED": RED, "BLUE": BLUE, "GRN": GRN, "YEL": YEL, "ORG": ORG, "DK": DK, "ACC": ACC, "rgb": rgb, "H": rgb})
    return _finish(im, n, sc).resize((S, S), Image.LANCZOS)

SPEC = {}
def add(key, bg, code): SPEC[key] = (bg if isinstance(bg, tuple) and isinstance(bg[0], (int, tuple)) else rgb(bg), code)
H = rgb
# ---- social / messaging ----
add("ig", (H("#8A3AB9"), H("#FD8D32")), 'R(24,24,76,76,16,outline=Wh,width=int(5*u)); RING(50,50,12,5); E(63,30,71,38,fill=Wh)')
add("tiktok", H("#111111"), 'LR([(54,24),(54,60)],8,ACC); E(36,56,56,76,fill=ACC); LR([(54,24),(68,34)],8,ACC); LR([(50,22),(50,58)],8); E(32,54,52,74,fill=Wh); LR([(50,22),(65,32)],8)')
add("discord", H("#5865F2"), 'R(20,30,80,68,20,fill=Wh); P([(26,34),(34,24),(44,30)],fill=Wh); P([(74,34),(66,24),(56,30)],fill=Wh); E(33,43,45,57,fill=BG); E(55,43,67,57,fill=BG)')
add("x", H("#0F0F0F"), 'LR([(28,26),(72,74)],9); LR([(72,26),(28,74)],9)')
add("telegram", H("#27A9E0"), 'P([(20,48),(80,24),(68,76),(50,62),(40,72),(40,56),(70,34),(36,52)],fill=Wh)')
add("reddit", H("#FF4500"), 'E(24,42,76,76,fill=Wh); E(22,40,36,54,fill=Wh); E(64,40,78,54,fill=Wh); E(36,54,44,62,fill=BG); E(56,54,64,62,fill=BG); AR(50,60,10,20,160,3,BG); LR([(50,42),(58,26)],4); E(56,22,66,32,fill=Wh)')
add("pinterest", H("#E60023"), 'T(50,53,"P",74)')
add("snap", H("#FFFC00"), 'E(28,22,72,66,fill=Wh,outline=DK,width=int(4*u)); R(28,44,72,76,10,fill=Wh,outline=DK,width=int(4*u)); R(30,40,70,74,8,fill=Wh); E(38,40,45,47,fill=DK); E(55,40,62,47,fill=DK)')
add("twitch", H("#9146FF"), 'R(22,24,78,66,6,fill=Wh); P([(34,66),(34,78),(46,66)],fill=Wh); L([(44,34),(44,50)],6,BG); L([(58,34),(58,50)],6,BG)')
add("zoom", H("#2D8CFF"), 'R(18,34,60,68,10,fill=Wh); P([(62,46),(82,34),(82,68),(62,56)],fill=Wh)')
add("meet", H("#FFFFFF"), 'R(18,32,60,68,8,fill=c(rgb("#00897B"))); P([(62,46),(82,34),(82,66),(62,54)],fill=c(YEL)); P([(18,32),(18,44),(30,32)],fill=c(RED)); R(18,56,36,68,0,fill=c(BLUE))')
add("teams", H("#5059C9"), 'R(24,32,76,76,8,fill=Wh); R(40,20,60,28,0,fill=BG); T(50,53,"T",46,BG); E(64,22,82,40,fill=Wh)')
add("outlook", H("#0078D4"), 'R(22,30,80,72,6,fill=Wh); L([(24,34),(51,56),(78,34)],5,BG); R(14,40,44,70,6,fill=BG); T(29,55,"O",26,Wh)')
add("line_man", H("#06C755"), 'T(50,40,"LINE",20); T(50,62,"MAN",24)')
# ---- shopping / finance / transport ----
add("shopee", H("#EE4D2D"), 'R(24,36,76,78,8,fill=Wh); AR(50,34,12,180,360,5); T(50,58,"S",30,BG)')
add("lazada", (H("#1B1464"), H("#F0327E")), 'P([(50,76),(24,48),(24,36),(36,28),(50,38),(64,28),(76,36),(76,48)],fill=Wh)')
add("grab", H("#00B14F"), 'T(50,50,"Grab",28)')
add("kplus", H("#13A74C"), 'T(50,42,"K",52); T(50,74,"PLUS",14)')
add("scb", H("#4E2E83"), 'RING(50,50,24,7); T(50,50,"S",30)')
add("ktb", H("#00A6E6"), 'T(50,46,"ktb",36); L([(26,66),(74,66)],5)')
add("bbl", H("#1E408C"), 'RING(50,50,26,6); T(50,50,"B",34)')
add("bank", H("#2E7D6B"), 'P([(50,22),(80,38),(20,38)],fill=Wh); R(26,42,36,66,0,fill=Wh); R(45,42,55,66,0,fill=Wh); R(64,42,74,66,0,fill=Wh); R(20,70,80,78,2,fill=Wh)')
add("wallet", H("#26A32E"), 'R(20,30,80,72,10,fill=Wh); R(54,46,82,60,6,fill=BG); E(62,50,70,58,fill=Wh)')
add("gwallet", H("#FFFFFF"), 'R(18,30,82,70,10,fill=c(BLUE)); R(18,42,82,70,10,fill=c(GRN)); R(54,48,82,62,6,fill=c(YEL)); E(63,52,71,60,fill=Wh)')
add("money", H("#E3B93C"), 'RING(50,50,26,6); T(50,52,"$",34)')
# ---- media ----
add("netflix", H("#141414"), 'R(34,22,44,78,0,fill=c(RED)); R(56,22,66,78,0,fill=c(RED)); P([(34,22),(44,22),(66,78),(56,78)],fill=c((200,40,40)))')
add("spotify", H("#1ED760"), 'AR(50,50,26,200,340,6,DK); AR(50,52,19,205,335,5,DK); AR(50,54,12,210,330,4,DK)')
add("ytmusic", H("#FF0033"), 'RING(50,50,28,5); P([(44,38),(44,62),(64,50)],fill=Wh)')
add("capcut", H("#0C0C0C"), 'AR(50,50,22,40,320,8); LR([(34,70),(68,30)],6)')
add("shazam", H("#0A84FF"), 'RING(50,50,28,5); T(50,52,"S",42)')
add("podcast", H("#7C4DFF"), 'E(42,24,58,50,fill=Wh); AR(50,44,18,10,170,5); L([(50,62),(50,76)],5); L([(40,76),(60,76)],5)')
add("music2", H("#FF5722"), 'E(26,56,46,74,fill=Wh); L([(44,62),(44,26)],6); P([(44,26),(74,32),(74,44),(44,38)],fill=Wh)')
# ---- google / office / cloud ----
add("google", H("#FFFFFF"), 'AR(50,50,24,-40,40,10,c(BLUE)); AR(50,50,24,40,140,10,c(GRN)); AR(50,50,24,140,220,10,c(YEL)); AR(50,50,24,220,320,10,c(RED)); L([(50,50),(76,50)],10,c(BLUE))')
add("drive", H("#FFFFFF"), 'P([(40,24),(60,24),(80,58),(70,74),(50,40)],fill=c(YEL)); P([(40,24),(50,40),(30,74),(20,58)],fill=c(GRN)); P([(30,74),(70,74),(80,58),(40,58)],fill=c(BLUE))')
add("gdocs", H("#4285F4"), 'P([(28,20),(60,20),(74,34),(74,80),(28,80)],fill=Wh); P([(60,20),(60,34),(74,34)],fill=c((190,210,250))); [L([(36,48+i*10),(66,48+i*10)],4,BG) for i in range(3)]')
add("gsheets", H("#0F9D58"), 'P([(28,20),(60,20),(74,34),(74,80),(28,80)],fill=Wh); R(36,46,66,72,0,outline=BG,width=int(3*u)); L([(36,59),(66,59)],3,BG); L([(51,46),(51,72)],3,BG)')
add("gslides", H("#F4B400"), 'P([(28,20),(60,20),(74,34),(74,80),(28,80)],fill=Wh); R(36,46,66,68,3,outline=BG,width=int(3*u))')
add("translate", H("#4285F4"), 'R(20,22,60,62,6,fill=Wh); T(40,43,"A",30,BG); R(44,48,80,80,6,fill=c((190,210,250))); T(62,65,"G",24,BG)')
add("lens", H("#FFFFFF"), 'AR(50,50,24,0,90,9,c(BLUE)); AR(50,50,24,90,180,9,c(GRN)); AR(50,50,24,180,270,9,c(YEL)); AR(50,50,24,270,360,9,c(RED)); E(42,42,58,58,fill=c(RED))')
add("gemini", H("#FFFFFF"), 'STAR(50,50,34,4,.22,c(BLUE)); STAR(50,50,22,4,.22,c((155,114,203)))')
add("gmail2", H("#FFFFFF"), 'R(20,30,80,72,6,fill=c((240,240,240))); L([(20,34),(50,58),(80,34)],8,c(RED)); L([(20,32),(20,72)],8,c(RED)); L([(80,32),(80,72)],8,c(RED))')
add("keep", H("#FBBC04"), 'E(32,22,68,58,fill=Wh); R(40,56,60,72,3,fill=Wh); R(42,74,58,80,2,fill=Wh)')
add("gcal", H("#FFFFFF"), 'R(20,20,80,80,10,outline=c(BLUE),width=int(5*u)); R(20,20,80,36,0,fill=c(BLUE)); T(50,62,"31",32,c(BLUE))')
add("ghome", H("#FBBC04"), 'P([(50,24),(80,50),(72,50),(72,76),(28,76),(28,50),(20,50)],fill=Wh); E(42,48,58,64,fill=BG)')
add("auth", H("#4285F4"), 'R(30,44,70,76,6,fill=Wh); AR(50,44,13,180,360,6); E(46,54,54,62,fill=BG)')
add("fitness", H("#00897B"), 'RING(50,50,26,7,c(RED)); P([(50,64),(34,48),(40,40),(50,46),(60,40),(66,48)],fill=Wh)')
add("auto", H("#34A853"), 'P([(24,64),(34,36),(66,36),(76,64)],fill=Wh); E(30,62,44,76,fill=Wh); E(56,62,70,76,fill=Wh); R(38,42,62,54,2,fill=BG)')
add("word", H("#185ABD"), 'P([(28,20),(62,20),(74,34),(74,80),(28,80)],fill=Wh); T(50,56,"W",34,BG)')
add("excel", H("#107C41"), 'P([(28,20),(62,20),(74,34),(74,80),(28,80)],fill=Wh); T(50,56,"X",34,BG)')
add("ppt", H("#C43E1C"), 'P([(28,20),(62,20),(74,34),(74,80),(28,80)],fill=Wh); T(50,56,"P",34,BG)')
add("onedrive", H("#0078D4"), 'E(22,44,50,70,fill=Wh); E(36,30,68,62,fill=Wh); E(56,46,80,70,fill=Wh); R(30,56,76,70,7,fill=Wh)')
add("dropbox", H("#0061FF"), 'P([(34,26),(50,38),(34,50),(18,38)],fill=Wh); P([(66,26),(82,38),(66,50),(50,38)],fill=Wh); P([(34,50),(50,62),(34,74),(18,62)],fill=Wh); P([(66,50),(82,62),(66,74),(50,62)],fill=Wh); P([(34,76),(50,64),(66,76),(50,86)],fill=Wh)')
add("notion", H("#FFFFFF"), 'R(24,24,76,76,6,outline=DK,width=int(4*u)); T(50,52,"N",42,DK)')
add("canva", (H("#00C4CC"), H("#7D2AE8")), 'T(50,52,"Canva",24)')
add("pdf", H("#E53935"), 'P([(28,20),(60,20),(74,34),(74,80),(28,80)],fill=Wh); T(51,60,"PDF",18,BG)')
add("firefox", (H("#FF980E"), H("#9059FF")), 'AR(50,50,24,40,330,9); E(54,26,70,42,fill=Wh)')
# ---- AI ----
add("chatgpt", H("#10A37F"), 'P([(50,22),(74,36),(74,64),(50,78),(26,64),(26,36)],outline=Wh,width=int(5*u)); RING(50,50,10,5)')
add("claude", H("#D97757"), '[LR([(50-26*np.cos(np.deg2rad(a)),50-26*np.sin(np.deg2rad(a))),(50+26*np.cos(np.deg2rad(a)),50+26*np.sin(np.deg2rad(a)))],8) for a in range(0,180,36)]')
# ---- games ----
add("game", H("#26A32E"), 'R(18,36,82,70,16,fill=Wh); L([(32,46),(32,60)],5,BG); L([(25,53),(39,53)],5,BG); E(60,45,68,53,fill=BG); E(70,53,78,61,fill=BG)')
add("roblox", H("#E2231A"), 'P([(32,24),(76,34),(66,78),(22,68)],fill=Wh); R(42,44,56,58,0,fill=BG)')
add("minecraft", H("#5B8731"), 'R(20,26,80,80,2,fill=c(rgb("#866043"))); R(20,26,80,42,0,fill=c(rgb("#5B8731"))); [R(24+i*12,40,32+i*12,50,0,fill=c(rgb("#5B8731"))) for i in (0,2,4)]; R(34,56,46,66,0,fill=DK); R(54,56,66,66,0,fill=DK)')
add("freefire", H("#FF7A00"), 'P([(50,20),(66,40),(72,58),(62,76),(50,80),(38,76),(28,58),(36,42),(42,52)],fill=Wh)')
add("rov", (H("#1E3C96"), H("#9C27B0")), 'P([(50,20),(76,32),(72,60),(50,80),(28,60),(24,32)],fill=Wh); L([(36,44),(50,66),(64,44)],6,BG)')
add("mlbb", (H("#1565C0"), H("#E3B93C")), 'P([(50,20),(76,32),(72,60),(50,80),(28,60),(24,32)],fill=Wh); STAR(50,50,16,4,.35,BG)')
add("genshin", (H("#3D5AFE"), H("#B388FF")), 'STAR(50,50,34,4,.2,Wh); E(44,44,56,56,fill=BG)')
add("pubg", H("#B0802C"), 'RING(50,50,26,5); L([(50,18),(50,36)],5); L([(50,64),(50,82)],5); L([(18,50),(36,50)],5); L([(64,50),(82,50)],5); E(46,46,54,54,fill=Wh)')
add("steam", H("#171A21"), 'RING(60,42,16,5); E(55,37,65,47,fill=Wh); L([(30,66),(46,52)],6); E(22,58,40,76,fill=Wh); E(28,64,34,70,fill=BG)')
# ---- Xiaomi / system ----
add("mihome", H("#FF6900"), 'P([(50,22),(80,48),(72,48),(72,76),(28,76),(28,48),(20,48)],fill=Wh); AR(50,58,7,200,340,3,BG); AR(50,58,13,210,330,3,BG); E(48,60,52,64,fill=BG)')
add("remote", H("#FF6900"), 'R(36,20,64,80,10,fill=Wh); E(43,28,57,42,fill=BG); [E(41+x*10,50+y*10,47+x*10,56+y*10,fill=BG) for x in range(3) for y in range(2)]')
add("scanner", H("#00897B"), '[L(p,5) for p in ([(26,38),(26,26),(38,26)],[(62,26),(74,26),(74,38)],[(74,62),(74,74),(62,74)],[(38,74),(26,74),(26,62)])]; L([(30,50),(70,50)],4)')
add("recorder", H("#E53935"), 'R(42,22,58,56,8,fill=Wh); AR(50,52,16,0,180,5); L([(50,68),(50,78)],5)')
add("screenrec", H("#E53935"), 'R(20,28,80,72,8,outline=Wh,width=int(5*u)); E(40,40,60,60,fill=Wh)')
add("compass", H("#546E7A"), 'RING(50,50,28,5); P([(50,26),(58,50),(50,46),(42,50)],fill=c(RED)); P([(50,74),(42,50),(50,54),(58,50)],fill=Wh)')
add("fm", H("#8E24AA"), 'R(20,38,80,74,8,fill=Wh); L([(30,38),(64,22)],4); E(56,46,72,62,fill=BG); L([(28,52),(44,52)],4,BG); L([(28,62),(44,62)],4,BG)')
add("cleaner", H("#26A32E"), 'L([(62,24),(44,50)],7); P([(30,52),(52,46),(60,70),(34,76)],fill=Wh); STAR(70,70,10,4,.3,Wh)')
add("downloads", H("#1E88E5"), 'L([(50,24),(50,58)],8); P([(32,48),(68,48),(50,68)],fill=Wh); L([(28,76),(72,76)],7)')
add("health", H("#E91E63"), 'P([(50,78),(24,52),(24,38),(36,28),(50,40),(64,28),(76,38),(76,52)],fill=Wh); L([(30,52),(42,52),(47,42),(55,62),(60,52),(70,52)],4,BG)')
add("community", H("#00ACC1"), 'R(20,24,80,64,14,fill=Wh); P([(34,60),(32,78),(52,62)],fill=Wh); E(36,38,46,48,fill=BG); E(54,38,64,48,fill=BG)')
add("getapps", H("#FF6900"), 'R(24,36,76,78,8,fill=Wh); AR(50,36,14,180,360,6); P([(44,50),(44,66),(60,58)],fill=BG)')
add("cloud", H("#29B6F6"), 'E(22,42,50,70,fill=Wh); E(34,28,68,62,fill=Wh); E(56,44,80,70,fill=Wh); R(30,54,74,70,8,fill=Wh)')
add("share", H("#26A32E"), 'E(60,22,80,42,fill=Wh); E(20,40,40,60,fill=Wh); E(60,58,80,78,fill=Wh); L([(32,46),(66,32)],5); L([(32,54),(66,68)],5)')
add("turbo", H("#FF6900"), 'P([(56,18),(30,56),(48,56),(42,82),(70,42),(52,42)],fill=Wh)')
add("email", H("#1E88E5"), 'R(20,30,80,72,6,fill=Wh); L([(22,34),(50,56),(78,34)],5,BG)')
add("contacts", H("#1E88E5"), 'E(36,22,64,50,fill=Wh); P([(24,80),(24,66),(36,56),(64,56),(76,66),(76,80)],fill=Wh)')
add("vpn", H("#3F51B5"), 'P([(50,20),(78,30),(74,62),(50,80),(26,62),(22,30)],fill=Wh); RING(50,48,12,4,BG); L([(38,48),(62,48)],3,BG); L([(50,36),(50,60)],3,BG)')
add("speedtest", H("#141526"), 'AR(50,56,28,160,380,8,c(ACC)); AR(50,56,28,300,380,8,c(YEL)); L([(50,56),(64,36)],5); E(44,50,56,62,fill=Wh)')
add("qr", H("#37474F"), 'R(24,24,44,44,3,outline=Wh,width=int(4*u)); R(56,24,76,44,3,outline=Wh,width=int(4*u)); R(24,56,44,76,3,outline=Wh,width=int(4*u)); R(56,56,66,66,0,fill=Wh); R(68,68,76,76,0,fill=Wh)')
add("files2", H("#FFB300"), 'P([(20,30),(42,30),(48,38),(80,38),(80,72),(20,72)],fill=Wh)')
add("weather2", H("#29B6F6"), 'E(26,24,52,50,fill=c((255,213,79))); R(22,44,78,72,14,fill=Wh); E(36,34,64,62,fill=Wh)')
add("bag", H("#26A32E"), 'R(24,38,76,78,8,fill=Wh); AR(50,38,13,180,360,6)')
add("pay", H("#E3B93C"), 'R(18,30,82,70,8,fill=Wh); L([(18,44),(82,44)],7,BG); R(26,56,44,62,0,fill=BG)')
add("map2", H("#4285F4"), 'P([(50,82),(30,50),(34,28),(66,28),(70,50)],fill=Wh); E(42,34,58,50,fill=BG)')

# package name -> key (confident names; unknown ones can be added in custom_map.json)
PACK_PKGS = {
 "com.instagram.android":"ig","com.zhiliaoapp.musically":"tiktok","com.ss.android.ugc.trill":"tiktok","com.discord":"discord","com.twitter.android":"x",
 "org.telegram.messenger":"telegram","com.reddit.frontpage":"reddit","com.pinterest":"pinterest","com.snapchat.android":"snap","tv.twitch.android.app":"twitch",
 "us.zoom.videomeetings":"zoom","com.google.android.apps.tachyon":"meet","com.google.android.apps.meetings":"meet","com.microsoft.teams":"teams","com.microsoft.office.outlook":"outlook",
 "com.linecorp.linemanth":"line_man","com.shopee.th":"shopee","com.lazada.android":"lazada","com.grabtaxi.passenger":"grab","com.kasikorn.retail.mbanking.wap":"kplus",
 "com.scb.phone":"scb","com.google.android.apps.walletnfcrel":"gwallet","com.netflix.mediaclient":"netflix","com.spotify.music":"spotify",
 "com.google.android.apps.youtube.music":"ytmusic","com.lemon.lvoverseas":"capcut","com.shazam.android":"shazam","com.google.android.apps.podcasts":"podcast",
 "com.google.android.googlequicksearchbox":"google","com.google.android.apps.docs":"drive","com.google.android.apps.docs.editors.docs":"gdocs",
 "com.google.android.apps.docs.editors.sheets":"gsheets","com.google.android.apps.docs.editors.slides":"gslides","com.google.android.apps.translate":"translate",
 "com.google.ar.lens":"lens","com.google.android.apps.bard":"gemini","com.google.android.keep":"keep","com.google.android.apps.chromecast.app":"ghome",
 "com.google.android.apps.authenticator2":"auth","com.google.android.apps.fitness":"fitness","com.google.android.projection.gearhead":"auto",
 "com.microsoft.office.word":"word","com.microsoft.office.excel":"excel","com.microsoft.office.powerpoint":"ppt","com.microsoft.skydrive":"onedrive",
 "com.dropbox.android":"dropbox","notion.id":"notion","com.canva.editor":"canva","org.mozilla.firefox":"firefox","com.openai.chatgpt":"chatgpt","com.anthropic.claude":"claude",
 "com.roblox.client":"roblox","com.mojang.minecraftpe":"minecraft","com.dts.freefireth":"freefire","com.garena.game.kgth":"rov","com.mobile.legends":"mlbb",
 "com.miHoYo.GenshinImpact":"genshin","com.tencent.ig":"pubg","com.valvesoftware.android.steam.community":"steam",
 "com.xiaomi.smarthome":"mihome","com.duokan.phone.remotecontroller":"remote","com.xiaomi.scanner":"scanner","com.android.soundrecorder":"recorder",
 "com.miui.screenrecorder":"screenrec","com.miui.compass":"compass","com.miui.fm":"fm","com.miui.cleanmaster":"cleaner","com.android.providers.downloads.ui":"downloads",
 "com.mi.health":"health","com.mi.global.bbs":"community","com.xiaomi.mipicks":"getapps","com.miui.cloudservice":"cloud","com.miui.mishare.connectivity":"share",
 "com.android.email":"email","com.miui.gamebooster":"turbo","org.zwanoo.android.speedtest":"speedtest","com.google.android.contacts":"contacts",
}
if __name__ == "__main__":
    ks = list(SPEC); cols = 10; rows = (len(ks)+cols-1)//cols; cell = 150
    sheet = Image.new("RGB", (cols*cell, rows*(cell+18)), (232,246,222)); dr = ImageDraw.Draw(sheet)
    for i, k in enumerate(ks):
        ic = pack_icon(k).resize((110, 110), Image.LANCZOS); x, y = (i % cols)*cell+20, (i // cols)*(cell+18)+10
        sheet.paste(ic, (x, y), ic); dr.text((x+55, y+122), k, font=font(13), fill=(20,48,26), anchor="mm")
    sheet.save(f"{HERE}/icon_pack_sheet.png"); print(len(ks), "icons")
