import sys, math, random, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SCR, LOGO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
W, H, FPS = 1080, 1920, 30
INTER = "/usr/share/fonts/opentype/inter/"
BN = SCR + "/fontpkg/package/files/noto-sans-bengali-bengali-700-normal.woff"
F_BLK = INTER + "InterDisplay-Black.otf"; F_XB = INTER + "InterDisplay-ExtraBold.otf"; F_SB = INTER + "InterDisplay-SemiBold.otf"
F_M = INTER + "InterDisplay-Medium.otf"; F_L = INTER + "InterDisplay-Light.otf"
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[(p, s)]
RX = re.compile(r"[ঀ-৿।॥‌‍]+(?:\s+[ঀ-৿।॥‌‍]+)*|[^ঀ-৿।॥]+")
def runs(t, sz, lat): return [(m.group(0), font(BN, sz) if ('ঀ' <= m.group(0)[0] <= '৿' or m.group(0)[0] in '।॥') else font(lat, sz)) for m in RX.finditer(t)]
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def eio(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
WHITE = (236, 243, 250); CYAN = (64, 196, 255); BLUE = (40, 140, 230); MUTED = (150, 168, 190); GREEN = (37, 211, 102)
def A(c, a): return c + (max(0, min(255, int(255 * a))),)

def text_c(img, cx, y, t, sz, col, a=1, lat=F_XB, track=0):
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if track:
        chars = list(t); ws = [d.textlength(c, font=font(lat, sz)) for c in chars]
        w = sum(ws) + track * (len(chars) - 1); x = cx - w / 2
        for c, cw in zip(chars, ws): d.text((x, y), c, font=font(lat, sz), fill=A(col, a)); x += cw + track
    else:
        rs = runs(t, sz, lat); w = sum(d.textlength(s, font=f) for s, f in rs); x = cx - w / 2
        for s, f in rs: d.text((x, y), s, font=f, fill=A(col, a)); x += d.textlength(s, font=f)
    img.alpha_composite(lay)

# ---- background matched to the logo's own backdrop so its square edge disappears
LOGO_IM = Image.open(LOGO).convert("RGB")
lb = np.array(LOGO_IM)[:20, :20].reshape(-1, 3).mean(0)
yy, xx = np.mgrid[0:H, 0:W]
def make_bg(cy):
    r = np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - cy) / 1100) ** 2)
    k = np.clip(r, 0, 1) ** 1.4
    edge = np.array([5, 8, 14])
    rgb = lb * (1 - k)[..., None] + edge * k[..., None]
    return Image.fromarray(np.dstack([rgb, np.full((H, W), 255)]).astype(np.uint8), "RGBA")
BG = make_bg(760)
BLACK = Image.new("RGBA", (W, H), (3, 5, 9, 255))

# logo with feathered edge
LS = 660
logo = LOGO_IM.resize((LS, LS), Image.LANCZOS).convert("RGBA")
m = Image.new("L", (LS, LS), 0); ImageDraw.Draw(m).ellipse((40, 40, LS - 40, LS - 40), fill=255)
m = m.filter(ImageFilter.GaussianBlur(45)); logo.putalpha(m)
lum = LOGO_IM.resize((LS, LS)).convert("L").point(lambda v: max(0, v - 70) * 2)  # bright parts for shine

random.seed(3)
N = 260
PS = [(random.uniform(-200, W + 200), random.uniform(-300, H + 300), random.uniform(0, 2 * math.pi), random.uniform(220, 380), random.uniform(1.5, 3.5)) for _ in range(N)]

SERV = [("Website Development", "ওয়েবসাইট"), ("Android & iOS Apps", "মোবাইল অ্যাপ"), ("E-commerce Solutions", "ই-কমার্স"),
        ("AI & Automation", "এআই ও অটোমেশন"), ("Custom Software", "কাস্টম সফটওয়্যার"), ("Domain & Hosting", "ডোমেইন ও হোস্টিং")]
T_REV = 3.0; T_UP = 7.2; T_S0 = 8.0; SD = 1.55; T_END = T_S0 + SD * len(SERV) + 0.3; T = T_END + 8.5

def logo_layer(t, scale, cy, alpha, blur):
    s = int(LS * scale); im = logo.resize((s, s), Image.LANCZOS)
    if blur > 0.5: im = im.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(im, (int(W / 2 - s / 2), int(cy - s / 2)))
    return lay, s

def shine(img, t0, t, scale, cy):
    p = (t - t0) / 0.9
    if not 0 < p < 1: return
    s = int(LS * scale)
    band = Image.new("L", (s, s), 0); d = ImageDraw.Draw(band)
    x = -s * 0.6 + p * s * 2.2
    d.polygon([(x, 0), (x + 90, 0), (x - 260, s), (x - 350, s)], fill=200)
    band = band.filter(ImageFilter.GaussianBlur(28))
    msk = ImageChops.multiply(band, lum.resize((s, s)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wht = Image.new("RGBA", (s, s), (255, 255, 255, 255)); wht.putalpha(msk)
    lay.alpha_composite(wht, (int(W / 2 - s / 2), int(cy - s / 2))); img.alpha_composite(lay)

def flare(img, y, a, width=1.0):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hw = W * 0.55 * width
    d.ellipse((W / 2 - hw, y - 3, W / 2 + hw, y + 3), fill=A((180, 230, 255), a))
    g = lay.filter(ImageFilter.GaussianBlur(14)); img.alpha_composite(g); img.alpha_composite(g); img.alpha_composite(lay)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(c).ellipse((W / 2 - 60, y - 60, W / 2 + 60, y + 60), fill=A((120, 200, 255), a * 0.8))
    img.alpha_composite(c.filter(ImageFilter.GaussianBlur(40)))

def frame(t):
    img = BLACK.copy()
    # background fades in with the reveal
    ba = eio((t - 2.4) / 1.4)
    if ba > 0:
        b = BG.copy(); b.putalpha(int(255 * ba)); img.alpha_composite(b)
    # converging particles
    if t < 3.6:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        p = eio(t / 3.0); cy = 760
        for x0, y0, ang, rad, r in PS:
            tx, ty = W / 2 + math.cos(ang + t * 0.8) * rad * (1 - p * 0.9), cy + math.sin(ang + t * 0.8) * rad * (1 - p * 0.9)
            x = x0 + (tx - x0) * p; y = y0 + (ty - y0) * p
            a = min(1, t / 0.6) * (1 - eio((t - 2.9) / 0.5))
            d.ellipse((x - r, y - r, x + r, y + r), fill=A(CYAN, 0.8 * a))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2))); img.alpha_composite(lay)
    # intro line
    if t < 2.8:
        text_c(img, W / 2, 1500, "আপনার আইডিয়া কি প্রস্তুত?", 58, WHITE, eio((t - 0.4) / 0.5) * (1 - eio((t - 2.2) / 0.4)))
    # flare burst at reveal
    flare(img, 760, (1 - abs(t - 3.0) / 0.5) if abs(t - 3.0) < 0.5 else 0, 0.6 + 0.6 * eio((t - 2.5) / 0.5))
    # logo
    if t >= T_REV - 0.2:
        k = ease((t - T_REV + 0.2) / 1.2)
        up = eio((t - T_UP) / 0.8)
        scale = (1.12 - 0.12 * k) * (1 - 0.38 * up)
        cy = 760 - 300 * up
        if t > T_END: # end card: logo settles a bit higher
            e = eio((t - T_END) / 0.8); scale = scale * (1 + 0.15 * e); cy = cy + 30 * e
        lay, s = logo_layer(t, scale, cy, k, (1 - k) * 18)
        img.alpha_composite(lay)
        shine(img, 4.4, t, scale, cy)
        if t > T_END + 0.2: shine(img, T_END + 2.6, t, scale, cy)
    # tagline under logo (before services)
    if T_REV + 1.2 < t < T_UP + 0.6:
        a = eio((t - T_REV - 1.2) / 0.6) * (1 - eio((t - T_UP) / 0.5))
        text_c(img, W / 2, 1180, "YOUR DIGITAL SOLUTION PARTNER", 36, (186, 226, 255), a, lat=F_SB, track=6)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        lw = 360 * eio((t - T_REV - 1.5) / 0.7); d.line((W / 2 - lw, 1260, W / 2 + lw, 1260), fill=A(CYAN, 0.8 * a), width=2); img.alpha_composite(lay)
        text_c(img, W / 2, 1300, "আপনার আইডিয়া, আমাদের টেকনোলজি", 52, WHITE, eio((t - T_REV - 2.0) / 0.6) * (1 - eio((t - T_UP) / 0.5)))
    # services
    if T_S0 - 0.3 < t < T_END + 0.3:
        hdr = eio((t - T_S0 + 0.3) / 0.5) * (1 - eio((t - T_END) / 0.4))
        text_c(img, W / 2, 820, "WHAT WE BUILD", 30, CYAN, hdr, lat=F_SB, track=10)
        i = int((t - T_S0) / SD)
        if 0 <= i < len(SERV):
            lt = t - T_S0 - i * SD
            a = eio(lt / 0.35) * (1 - eio((lt - (SD - 0.3)) / 0.3))
            en, bn = SERV[i]; dy = int((1 - eio(lt / 0.45)) * 40)
            sz = 92
            dd = ImageDraw.Draw(img)
            while dd.textlength(en, font=font(F_XB, sz)) > W - 140: sz -= 2
            text_c(img, W / 2, 1000 + dy, en, sz, WHITE, a)
            text_c(img, W / 2, 1000 + sz + 40 + dy, bn, 54, (186, 226, 255), a)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            lw = 220 * eio((lt - 0.1) / 0.5); d.line((W / 2 - lw, 1300, W / 2 + lw, 1300), fill=A(CYAN, a), width=3); img.alpha_composite(lay)
            text_c(img, W / 2, 1340, f"{i + 1:02d} / {len(SERV):02d}", 28, MUTED, a, lat=F_M, track=4)
        # progress dots
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for j in range(len(SERV)):
            x = W / 2 - (len(SERV) - 1) * 22 + j * 44
            on = j == i
            d.ellipse((x - (7 if on else 5), 1460 - (7 if on else 5), x + (7 if on else 5), 1460 + (7 if on else 5)), fill=A(CYAN if on else MUTED, hdr * (1 if on else 0.5)))
        img.alpha_composite(lay)
    # end card
    if t > T_END:
        lt = t - T_END
        text_c(img, W / 2, 900, "YOUR DIGITAL SOLUTION PARTNER", 36, (186, 226, 255), eio((lt - 0.5) / 0.6), lat=F_SB, track=6)
        ca = eio((lt - 1.0) / 0.6)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((110, 990, 970, 1440), 36, fill=A((8, 14, 24), 0.75 * ca), outline=A((70, 100, 140), 0.8 * ca), width=2)
        img.alpha_composite(lay)
        rows = [("WEBSITE", "nexdeve.com", CYAN), ("HOSTING", "hostingsubidha.com", (110, 231, 183)),
                ("WHATSAPP", "+8801897216101", WHITE), ("", "+8801949109245", WHITE)]
        for j, (lbl, val, col) in enumerate(rows):
            a = eio((lt - 1.3 - j * 0.18) / 0.45); y = 1025 + j * 100
            if lbl: text_c(img, W / 2, y, lbl, 22, MUTED, a, lat=F_SB, track=5)
            text_c(img, W / 2, (y + 30) if lbl else (y - 5), val, 52, col, a, lat=F_XB)
        cta = eio((lt - 2.6) / 0.5); pul = 1 + (0.025 * math.sin(lt * 4.5) if lt > 3.2 else 0)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        hw = 470 * pul; d.rounded_rectangle((W / 2 - hw, 1500, W / 2 + hw, 1610), 55, fill=A(BLUE, cta)); img.alpha_composite(lay)
        text_c(img, W / 2, 1526, "আপনার Project নিয়ে আজই যোগাযোগ করুন", 40, WHITE, cta)
        text_c(img, W / 2, 1670, "YOUR IDEA. OUR TECHNOLOGY.", 40, CYAN, eio((lt - 3.6) / 0.6), lat=F_BLK, track=3)
    # global fade out at very end
    if t > T - 0.6: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * eio((t - T + 0.6) / 0.6)))))
    return img.convert("RGB")

if PREVIEW:
    ims = [frame(t).resize((270, 480)) for t in PREVIEW]
    sh = Image.new("RGB", (270 * len(ims), 480))
    for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
    sh.save(OUT); print("T", T); sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "17", OUT], stdin=subprocess.PIPE)
for fi in range(int(T * FPS)): p.stdin.write(frame(fi / FPS).tobytes())
p.stdin.close(); p.wait(); print("done", T)
