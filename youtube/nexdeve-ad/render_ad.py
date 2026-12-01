import sys, math, random, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SCR = sys.argv[1]; LOGO = sys.argv[2]; CUT = sys.argv[3]; OUT = sys.argv[4]
PREVIEW = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
W, H, FPS = 1080, 1920, 30
INTER = "/usr/share/fonts/opentype/inter/"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
BN = SCR + "/fontpkg/package/files/noto-sans-bengali-bengali-700-normal.woff"
F_B = INTER + "Inter-Bold.otf"; F_SB = INTER + "Inter-SemiBold.otf"; F_R = INTER + "Inter-Regular.otf"
F_BLK = INTER + "InterDisplay-Black.otf"; F_XB = INTER + "InterDisplay-ExtraBold.otf"
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]
RX = re.compile(r"[ঀ-৿।॥‌‍]+(?:[\s,—-]+[ঀ-৿।॥‌‍]+)*|[^ঀ-৿।॥]+")
def runs(t, sz, lat):
    return [(m.group(0), font(BN, int(sz * 1.02)) if 'ঀ' <= m.group(0)[0] <= '৿' else font(lat, sz)) for m in RX.finditer(t)]
def tw(d, t, sz, lat=F_XB): return sum(d.textlength(s, font=f) for s, f in runs(t, sz, lat))

# palette
BG0 = (4, 9, 22); BG1 = (10, 28, 58); NAVY = (13, 24, 46); PANEL = (16, 30, 56); LINE = (40, 62, 100)
BLUE = (59, 130, 246); CYAN = (34, 211, 238); WHITE = (240, 246, 255); MUTED = (140, 160, 195)
GREEN = (52, 211, 153); AMBER = (251, 191, 36); RED = (248, 113, 113); PURPLE = (167, 139, 250)

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def eio(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def A(c, a): return c + (max(0, min(255, int(255 * a))),)

class Cv:
    """RGBA canvas with helpers; all drawing goes to one layer then composited."""
    def __init__(s, w=W, h=H): s.im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def rr(s, b, r, fill=None, outline=None, width=1): s.d.rounded_rectangle([int(v) for v in b], r, fill=fill, outline=outline, width=width)
    def text(s, xy, t, sz, col, a=1, lat=F_SB, anchor="l"):
        if a <= 0: return
        x, y = xy; w = tw(s.d, t, sz, lat)
        if anchor == "c": x -= w / 2
        elif anchor == "r": x -= w
        for seg, f in runs(t, sz, lat):
            s.d.text((x, y), seg, font=f, fill=A(col, a)); x += s.d.textlength(seg, font=f)
        return w

def glow(layer, rad=18, strength=0.6):
    g = layer.filter(ImageFilter.GaussianBlur(rad))
    if strength != 1: g.putalpha(g.getchannel("A").point(lambda v: int(v * strength)))
    return g

# ---------------- background ----------------
def make_bg():
    bg = Image.new("RGBA", (W, H)); px = bg.load()
    for y in range(H):
        k = y / H
        c = tuple(int(BG0[i] + (BG1[i] - BG0[i]) * (0.35 + 0.65 * math.sin(k * math.pi) * 0.9)) for i in range(3))
        for x in range(W): px[x, y] = c + (255,)
    d = ImageDraw.Draw(bg)
    for x in range(0, W, 60): d.line((x, 0, x, H), fill=(80, 130, 220, 10))
    for y in range(0, H, 60): d.line((0, y, W, y), fill=(80, 130, 220, 10))
    # vignette blobs
    blob = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(blob)
    bd.ellipse((-300, 300, 700, 1300), fill=(30, 90, 200, 70)); bd.ellipse((500, 900, 1500, 1900), fill=(20, 160, 200, 45))
    bg.alpha_composite(blob.filter(ImageFilter.GaussianBlur(160)))
    return bg
BG = make_bg()
random.seed(7)
PARTS = [(random.random() * W, random.random() * H, random.uniform(1, 3), random.uniform(8, 30), random.random()) for _ in range(70)]
def particles(img, t):
    lay = Cv()
    for x, y, r, sp, ph in PARTS:
        yy = (y - t * sp) % H; a = 0.25 + 0.35 * (0.5 + 0.5 * math.sin(t * 1.5 + ph * 6))
        lay.d.ellipse((x - r, yy - r, x + r, yy + r), fill=A(CYAN, a * 0.6))
    img.alpha_composite(lay.im)

# ---------------- logo ----------------
_logo = Image.open(LOGO).convert("RGBA")
def logo_round(size, radius_frac=0.22):
    im = _logo.resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 3, size * 3), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size * 3, size * 3), int(size * 3 * radius_frac), fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS)); return im
LOGO_S = logo_round(96); LOGO_L = logo_round(360)

def wordmark(cv, cx, y, sz, a=1, track=0):
    f = font(F_BLK, sz); w1 = cv.d.textlength("NEX", font=f); w2 = cv.d.textlength("DEVE", font=f)
    x = cx - (w1 + w2) / 2
    cv.d.text((x, y), "NEX", font=f, fill=A(WHITE, a)); cv.d.text((x + w1, y), "DEVE", font=f, fill=A((56, 189, 248), a))
    return w1 + w2

def brand_bug(img, a):
    """small persistent brand mark top-left"""
    if a <= 0: return
    cv = Cv(); lg = LOGO_S.resize((64, 64)); m = lg.getchannel("A").point(lambda v: int(v * a)); lg.putalpha(m)
    cv.im.alpha_composite(lg, (56, 70))
    f = font(F_BLK, 34); cv.d.text((134, 82), "NEX", font=f, fill=A(WHITE, a)); w = cv.d.textlength("NEX", font=f)
    cv.d.text((134 + w, 82), "DEVE", font=f, fill=A((56, 189, 248), a))
    img.alpha_composite(cv.im)

# ---------------- headline ----------------
def headline(img, kicker, lines, lt, out=1.0, y0=210):
    cv = Cv()
    ka = ease((lt - 0.05) / 0.35) * out
    if kicker:
        f = font(F_B, 28); spaced = "  ".join(kicker)
        w = cv.d.textlength(spaced, font=f)
        cv.rr((W / 2 - w / 2 - 26, y0 - 8, W / 2 + w / 2 + 26, y0 + 44), 26, fill=A((20, 60, 110), 0.7 * ka), outline=A(CYAN, 0.8 * ka), width=2)
        cv.d.text((W / 2 - w / 2, y0), spaced, font=f, fill=A(CYAN, ka))
    y = y0 + 84
    for i, ln in enumerate(lines):
        a = ease((lt - 0.15 - i * 0.12) / 0.4) * out
        sz = 70
        while tw(cv.d, ln, sz) > W - 120: sz -= 2
        dy = int((1 - a) * 30)
        cv.text((W / 2, y + dy), ln, sz, WHITE if i < len(lines) - 1 or len(lines) == 1 else (186, 230, 253), a, lat=F_XB, anchor="c")
        y += int(sz * 1.32)
    sh = Cv(); sh.im = cv.im.filter(ImageFilter.GaussianBlur(10)); sh.im.putalpha(sh.im.getchannel("A").point(lambda v: v // 2))
    img.alpha_composite(sh.im); img.alpha_composite(cv.im)

# ---------------- device frames ----------------
def laptop(content, a, cx=W / 2, top=640, w=960):
    """content: RGBA screen image (w-60 x h). returns layer"""
    sw, sh = content.size; lay = Cv()
    bx0, by0 = cx - w / 2, top; bx1, by1 = cx + w / 2, top + sh + 50
    lay.rr((bx0, by0, bx1, by1), 28, fill=A((22, 28, 40), a), outline=A((90, 110, 150), a), width=3)
    scr = content.copy()
    if a < 1: scr.putalpha(scr.getchannel("A").point(lambda v: int(v * a)))
    lay.im.alpha_composite(scr, (int(cx - sw / 2), int(top + 25)))
    lay.rr((cx - w / 2 - 50, by1, cx + w / 2 + 50, by1 + 34), 14, fill=A((60, 72, 96), a))
    lay.rr((cx - 90, by1, cx + 90, by1 + 12), 6, fill=A((35, 44, 60), a))
    return lay.im

def phone(content, a, x, y, w=380, h=780):
    lay = Cv(w + 40, h + 40)
    lay.rr((10, 10, w + 30, h + 30), 58, fill=A((18, 22, 32), a), outline=A((100, 120, 160), a), width=3)
    scr = content.resize((w - 20, h - 20))
    m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, scr.size[0], scr.size[1]), 46, fill=int(255 * a))
    lay.im.paste(scr, (20, 20), m)
    lay.rr((w / 2 - 40, 34, w / 2 + 80, 58), 12, fill=A((5, 5, 8), a))
    return lay.im

def screen(w, h):
    c = Cv(w, h); c.rr((0, 0, w, h), 16, fill=(9, 17, 34, 255)); return c

def topbar(c, w, title, accent=BLUE):
    c.rr((0, 0, w, 64), 16, fill=(14, 26, 50, 255)); c.d.rectangle((0, 40, w, 64), fill=(14, 26, 50, 255))
    c.d.ellipse((22, 18, 50, 46), fill=A(accent, 1)); c.text((64, 16), title, 26, WHITE, lat=F_B)
    for i in range(3): c.rr((w - 60 - i * 54, 20, w - 26 - i * 54, 44), 8, fill=(30, 48, 84, 255))

def bar_chart(c, x, y, w, h, vals, p, col=BLUE):
    n = len(vals); bw = w / n * 0.62
    for i, v in enumerate(vals):
        k = ease((p - i * 0.06) / 0.5); bh = h * v * k; bx = x + i * w / n
        c.rr((bx, y + h - bh, bx + bw, y + h), 6, fill=A(col if i != n - 1 else CYAN, 0.95))

def line_chart(c, x, y, w, h, vals, p, col=CYAN, width=6):
    pts = [(x + i * w / (len(vals) - 1), y + h - v * h) for i, v in enumerate(vals)]
    n = max(2, int(len(pts) * ease(p) + 1)); pts2 = pts[:n]
    if len(pts2) >= 2:
        poly = pts2 + [(pts2[-1][0], y + h), (pts2[0][0], y + h)]
        c.d.polygon(poly, fill=A(col, 0.12)); c.d.line(pts2, fill=A(col, 1), width=width, joint="curve")
        lx, ly = pts2[-1]; c.d.ellipse((lx - 10, ly - 10, lx + 10, ly + 10), fill=A(WHITE, 1), outline=A(col, 1), width=4)

def counter(v, p): return int(v * ease(p))

# ============ SCENES (each: draw(img, t_scene, dur)) ============
def s_hook(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, None, ["আপনার মাথায় যে আইডিয়া,", "সেটাই হতে পারে আপনার", "পরবর্তী Business!"], lt - 0.6, out, y0=150)
    # laptop with idea cursor -> ecosystem
    sc = screen(900, 520)
    p = lt / dur
    if lt < 2.2:
        typed = "আমার একটা Idea আছে..."
        n = int(len(typed) * ease((lt - 0.3) / 1.4))
        sc.text((70, 220), typed[:n] + ("|" if int(lt * 3) % 2 == 0 else ""), 46, WHITE, lat=F_SB)
        sc.text((70, 150), "> new_project", 26, CYAN, lat=MONO)
    else:
        k = ease((lt - 2.2) / 1.0)
        cards = [("E-commerce", BLUE), ("Tournament", PURPLE), ("Finance", GREEN), ("AI Assistant", CYAN), ("Mobile App", AMBER), ("Hosting", (56, 189, 248))]
        for i, (nm, col) in enumerate(cards):
            r, cc = divmod(i, 3); x = 40 + cc * 285; y = 70 + r * 220
            kk = ease((lt - 2.2 - i * 0.1) / 0.5)
            if kk <= 0: continue
            yy = y + (1 - kk) * 40
            sc.rr((x, yy, x + 260, yy + 190), 18, fill=A((18, 34, 66), kk), outline=A(col, kk), width=3)
            sc.d.ellipse((x + 24, yy + 24, x + 70, yy + 70), fill=A(col, kk))
            sc.text((x + 24, yy + 92), nm, 30, WHITE, kk, lat=F_B)
            for j in range(2): sc.rr((x + 24, yy + 140 + j * 18, x + 24 + (180 - j * 60), yy + 150 + j * 18), 5, fill=A((50, 80, 130), kk))
    z = 1 + 0.05 * p
    lap = laptop(sc.im, ease(lt / 0.5) * out, top=760)
    if z != 1:
        lap = lap.resize((int(W * z), int(H * z))); lap = lap.crop(((lap.width - W) // 2, (lap.height - H) // 2 + 20, (lap.width - W) // 2 + W, (lap.height - H) // 2 + 20 + H))
    img.alpha_composite(glow(lap, 30, 0.35)); img.alpha_composite(lap)

def s_ecom(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, "E-COMMERCE", ["নিজের E-commerce Business?"], lt, out)
    sc = screen(900, 560); topbar(sc, 900, "YourBrand Shop", BLUE)
    prods = [("Smart Watch", "৳ 2,450", (99, 102, 241)), ("Headphone", "৳ 1,890", (236, 72, 153)), ("Sneakers", "৳ 3,200", (245, 158, 11)),
             ("Backpack", "৳ 1,250", (16, 185, 129)), ("Sunglass", "৳ 990", (59, 130, 246)), ("Perfume", "৳ 1,600", (168, 85, 247))]
    phase2 = lt > dur * 0.48
    if not phase2:
        for i, (nm, pr, col) in enumerate(prods):
            r, c = divmod(i, 3); x = 30 + c * 285; y = 90 + r * 230
            k = ease((lt - 0.2 - i * 0.08) / 0.4)
            if k <= 0: continue
            sc.rr((x, y, x + 265, y + 215), 16, fill=A((18, 32, 60), k))
            sc.rr((x + 14, y + 14, x + 251, y + 120), 12, fill=A(col, 0.85 * k))
            sc.d.ellipse((x + 105, y + 40, x + 160, y + 95), fill=A(WHITE, 0.35 * k))
            sc.text((x + 18, y + 132), nm, 26, WHITE, k, lat=F_B); sc.text((x + 18, y + 168), pr, 26, CYAN, k, lat=F_B)
            sc.rr((x + 175, y + 166, x + 250, y + 202), 10, fill=A(BLUE, k)); sc.text((x + 196, y + 170), "+", 28, WHITE, k, lat=F_B)
        cart = min(3, int((lt - 1.0) / 0.6) + 1) if lt > 1.0 else 0
        sc.d.ellipse((820, 10, 858, 48), fill=A(RED, 1)); sc.text((839, 14), str(cart), 24, WHITE, lat=F_B, anchor="c")
    else:
        q = lt - dur * 0.48
        # checkout + analytics
        sc.rr((30, 90, 430, 530), 16, fill=(18, 32, 60, 255)); sc.text((54, 110), "Checkout", 30, WHITE, lat=F_B)
        for i, (nm, pr, col) in enumerate(prods[:3]):
            k = ease((q - i * 0.1) / 0.3); y = 170 + i * 80
            sc.rr((54, y, 104, y + 50), 10, fill=A(col, k)); sc.text((120, y + 10), nm, 24, WHITE, k); sc.text((410, y + 10), pr, 24, MUTED, k, anchor="r")
        sc.d.line((54, 420, 406, 420), fill=(50, 70, 110, 255), width=2)
        sc.text((54, 432), "Total", 26, MUTED); sc.text((406, 432), "৳ 7,540", 28, WHITE, lat=F_B, anchor="r")
        pk = ease((q - 0.5) / 0.3); sc.rr((54, 474, 406, 516), 12, fill=A(GREEN if q > 1.4 else BLUE, 1))
        sc.text((230, 480), "✓ Order Placed" if q > 1.4 else "Place Order", 26, WHITE, lat=F_B, anchor="c")
        sc.rr((450, 90, 870, 300), 16, fill=(18, 32, 60, 255)); sc.text((474, 108), "Sales Analytics", 24, MUTED)
        sc.text((474, 140), f"৳ {counter(184500, q / 1.6):,}", 40, WHITE, lat=F_B)
        line_chart(sc, 474, 200, 370, 80, [0.2, 0.35, 0.3, 0.5, 0.45, 0.7, 0.9], q / 1.5)
        sc.rr((450, 320, 870, 530), 16, fill=(18, 32, 60, 255)); sc.text((474, 338), "Orders", 24, MUTED)
        sts = [("#1042", "Delivered", GREEN), ("#1043", "Shipped", BLUE), ("#1044", "Processing", AMBER)]
        for i, (o, st, col) in enumerate(sts):
            k = ease((q - 0.3 - i * 0.12) / 0.3); y = 380 + i * 48
            sc.text((474, y), o, 24, WHITE, k, lat=MONO); sc.rr((700, y - 2, 850, y + 34), 17, fill=A(col, 0.25 * k)); sc.text((775, y + 2), st, 22, col, k, anchor="c")
    lap = laptop(sc.im, ease(lt / 0.4) * out, top=720)
    img.alpha_composite(glow(lap, 30, 0.3)); img.alpha_composite(lap)

def s_game(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, "GAMING & ESPORTS", ["নিজের Gaming &", "Tournament Platform?"], lt, out)
    sc = screen(900, 600); topbar(sc, 900, "YourCup Esports", PURPLE)
    teams = ["Team Alpha", "Storm X", "Night Owls", "Red Viper", "Blue Titans", "Zero Lag", "Phoenix", "Ghost Squad"]
    # bracket
    for i, tm in enumerate(teams):
        k = ease((lt - 0.2 - i * 0.06) / 0.3); y = 90 + i * 60
        sc.rr((24, y, 244, y + 48), 10, fill=A((24, 30, 64), k), outline=A(PURPLE, 0.6 * k), width=2)
        sc.d.ellipse((34, y + 10, 62, y + 38), fill=A([BLUE, RED, GREEN, AMBER][i % 4], k)); sc.text((72, y + 10), tm, 22, WHITE, k, lat=F_SB)
    for r, (n, x) in enumerate([(4, 300), (2, 520)]):
        for j in range(n):
            k = ease((lt - 1.0 - r * 0.5 - j * 0.08) / 0.35)
            step = 60 * (2 ** (r + 1)); y = 90 + step / 2 - 24 + j * step
            sc.d.line((x - 56, y + 24, x, y + 24), fill=A(PURPLE, k), width=3)
            sc.rr((x, y, x + 180, y + 48), 10, fill=A((24, 30, 64), k), outline=A(CYAN, 0.6 * k), width=2)
            sc.text((x + 16, y + 10), teams[j * (2 ** (r + 1))], 22, WHITE, k)
    # live scoreboard
    k = ease((lt - 1.8) / 0.4)
    sc.rr((730, 90, 880, 380), 14, fill=A((40, 16, 40), k), outline=A(RED, k), width=2)
    sc.d.ellipse((748, 108, 764, 124), fill=A(RED, k if int(lt * 2) % 2 == 0 else 0.3 * k)); sc.text((772, 102), "LIVE", 24, RED, k, lat=F_B)
    sc.text((805, 150), "Alpha", 22, MUTED, k, anchor="c"); sc.text((805, 180), str(min(13, counter(13, (lt - 1.8) / 2.5))), 60, WHITE, k, lat=F_BLK, anchor="c")
    sc.text((805, 260), "Storm X", 22, MUTED, k, anchor="c"); sc.text((805, 290), str(min(9, counter(9, (lt - 1.8) / 2.5))), 60, WHITE, k, lat=F_BLK, anchor="c")
    k2 = ease((lt - 2.6) / 0.4)
    sc.rr((730, 400, 880, 580), 14, fill=A((18, 32, 60), k2)); sc.text((805, 418), "Players", 22, MUTED, k2, anchor="c")
    sc.text((805, 450), f"{counter(1280, (lt - 2.6) / 1.5):,}", 40, WHITE, k2, lat=F_B, anchor="c")
    sc.rr((748, 520, 862, 560), 10, fill=A(PURPLE, k2)); sc.text((805, 526), "Register", 22, WHITE, k2, lat=F_B, anchor="c")
    lap = laptop(sc.im, ease(lt / 0.4) * out, top=700)
    img.alpha_composite(glow(lap, 30, 0.3)); img.alpha_composite(lap)

def s_fin(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, "FINANCE & BUSINESS", ["Finance & Business", "Management Software?"], lt, out)
    sc = screen(900, 600); topbar(sc, 900, "YourPay Dashboard", GREEN)
    k = ease((lt - 0.2) / 0.4)
    sc.rr((24, 90, 440, 280), 18, fill=A((14, 80, 70), k))
    sc.text((50, 110), "Wallet Balance", 24, (190, 240, 225), k); sc.text((50, 150), f"৳ {counter(1258400, (lt - 0.2) / 1.6):,}", 50, WHITE, k, lat=F_BLK)
    sc.rr((50, 224, 160, 262), 10, fill=A(WHITE, 0.2 * k)); sc.text((105, 228), "Send", 22, WHITE, k, anchor="c")
    sc.rr((176, 224, 300, 262), 10, fill=A(WHITE, 0.2 * k)); sc.text((238, 228), "Receive", 22, WHITE, k, anchor="c")
    sc.rr((460, 90, 876, 280), 18, fill=A((18, 32, 60), k)); sc.text((484, 108), "Monthly Revenue", 22, MUTED, k)
    bar_chart(sc, 484, 150, 370, 110, [0.4, 0.55, 0.5, 0.7, 0.65, 0.85, 1.0], (lt - 0.5) / 1.2, GREEN)
    sc.rr((24, 300, 560, 584), 18, fill=A((18, 32, 60), k)); sc.text((48, 318), "Transactions", 24, WHITE, k, lat=F_B)
    tx = [("Invoice #2031", "+ ৳ 45,000", GREEN), ("Office Rent", "- ৳ 25,000", RED), ("Client Payment", "+ ৳ 80,500", GREEN), ("Server Bill", "- ৳ 6,200", RED)]
    for i, (nm, am, col) in enumerate(tx):
        kk = ease((lt - 0.9 - i * 0.15) / 0.3); y = 368 + i * 52
        sc.d.ellipse((48, y, 84, y + 36), fill=A(col, 0.3 * kk)); sc.text((100, y + 4), nm, 24, WHITE, kk); sc.text((536, y + 4), am, 24, col, kk, lat=F_B, anchor="r")
    k3 = ease((lt - 1.6) / 0.4)
    sc.rr((580, 300, 876, 584), 18, fill=A((18, 32, 60), k3)); sc.text((604, 318), "CRM • ERP", 24, WHITE, k3, lat=F_B)
    for i, (lbl, v, col) in enumerate([("Leads", 0.8, BLUE), ("Deals", 0.55, CYAN), ("Stock", 0.7, AMBER), ("Staff", 0.45, PURPLE)]):
        y = 372 + i * 52; sc.text((604, y), lbl, 22, MUTED, k3); sc.rr((700, y + 6, 852, y + 22), 8, fill=A((40, 60, 100), k3))
        sc.rr((700, y + 6, 700 + 152 * v * ease((lt - 1.8 - i * 0.1) / 0.6), y + 22), 8, fill=A(col, k3))
    lap = laptop(sc.im, ease(lt / 0.4) * out, top=700)
    img.alpha_composite(glow(lap, 30, 0.3)); img.alpha_composite(lap)

def s_ai(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, "AI & AUTOMATION", ["নিজের AI Assistant", "অথবা Automation System?"], lt, out)
    lay = Cv(); a = ease(lt / 0.4) * out
    # chat panel
    lay.rr((60, 640, 640, 1500), 30, fill=A((12, 22, 44), a), outline=A(CYAN, 0.5 * a), width=2)
    lay.d.ellipse((90, 670, 146, 726), fill=A(CYAN, a)); lay.text((118, 680), "AI", 26, BG0, a, lat=F_BLK, anchor="c")
    lay.text((164, 676), "YourAI Assistant", 28, WHITE, a, lat=F_B); lay.text((164, 710), "● Online", 20, GREEN, a)
    msgs = [("u", "আজকের সেলস রিপোর্ট দাও"), ("b", "আজ ১২৪টি অর্ডার, সবচেয়ে বেশি বিক্রি Smart Watch।"), ("u", "নতুন অর্ডারে কাস্টমারকে SMS পাঠাও"), ("b", "✓ Automation চালু হয়েছে।")]
    y = 770
    for i, (who, m) in enumerate(msgs):
        st = 0.5 + i * 1.0; k = ease((lt - st) / 0.3) * out
        if k <= 0: break
        fz = 26; words = m; lines = []; cur = ""
        for wd in words.split(" "):
            if tw(lay.d, cur + " " + wd, fz, F_SB) > 400 and cur: lines.append(cur); cur = wd
            else: cur = (cur + " " + wd).strip()
        lines.append(cur); bh = 28 + len(lines) * 40
        if who == "b" and lt < st + 0.6:
            lay.rr((90, y, 220, y + 60), 24, fill=A((30, 50, 90), k))
            for j in range(3): lay.d.ellipse((115 + j * 30, y + 22, 131 + j * 30, y + 38), fill=A(CYAN, 0.4 + 0.6 * (int(lt * 6 + j) % 3 == 0)))
            y += 80; break
        x0 = 90 if who == "b" else 610 - max(tw(lay.d, l, fz, F_SB) for l in lines) - 40
        lay.rr((x0, y, x0 + max(tw(lay.d, l, fz, F_SB) for l in lines) + 40, y + bh), 24, fill=A((30, 50, 90) if who == "b" else BLUE, k))
        for j, l in enumerate(lines): lay.text((x0 + 20, y + 14 + j * 40), l, fz, WHITE, k)
        y += bh + 24
    # workflow nodes
    nodes = [("Website", 840, 700, BLUE), ("AI", 840, 900, CYAN), ("CRM", 760, 1100, GREEN), ("SMS", 930, 1100, AMBER), ("Report", 840, 1300, PURPLE)]
    edges = [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4)]
    for ei, (i, j) in enumerate(edges):
        k = ease((lt - 1.0 - ei * 0.2) / 0.4) * out
        x1, y1 = nodes[i][1], nodes[i][2]; x2, y2 = nodes[j][1], nodes[j][2]
        lay.d.line((x1, y1, x1 + (x2 - x1) * k, y1 + (y2 - y1) * k), fill=A(CYAN, 0.7 * out), width=4)
        if k >= 1:
            ph = (lt * 0.8 + ei * 0.3) % 1; px, py = x1 + (x2 - x1) * ph, y1 + (y2 - y1) * ph
            lay.d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=A(WHITE, out))
    for i, (nm, x, yy, col) in enumerate(nodes):
        k = ease((lt - 0.8 - i * 0.15) / 0.3) * out
        lay.d.ellipse((x - 62, yy - 62, x + 62, yy + 62), fill=A((14, 26, 50), k), outline=A(col, k), width=4)
        lay.text((x, yy - 16), nm, 26, WHITE, k, lat=F_B, anchor="c")
    img.alpha_composite(glow(lay.im, 26, 0.35)); img.alpha_composite(lay.im)

def s_mobile(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, "MOBILE APPS", ["Android & iOS", "Mobile Application?"], lt, out)
    def login():
        c = screen(400, 820); c.rr((0, 0, 400, 820), 40, fill=(10, 20, 40, 255))
        c.d.ellipse((150, 120, 250, 220), fill=A(BLUE, 1)); c.text((200, 250), "Welcome Back", 34, WHITE, lat=F_B, anchor="c")
        for i, ph in enumerate(["Phone / Email", "Password"]):
            c.rr((40, 330 + i * 90, 360, 400 + i * 90), 16, fill=(24, 40, 72, 255)); c.text((64, 350 + i * 90), ph, 24, MUTED)
        k = ease((lt - 1.0) / 0.3); c.rr((40, 520, 360, 590), 18, fill=A(BLUE, 1)); c.text((200, 536), "Logging in..." if k > 0 else "Login", 28, WHITE, lat=F_B, anchor="c")
        return c.im
    def dash():
        c = screen(400, 820); c.rr((0, 0, 400, 820), 40, fill=(10, 20, 40, 255))
        c.text((36, 90), "Hi, Rahim 👋".replace(" 👋", ""), 34, WHITE, lat=F_B); c.text((36, 136), "Your dashboard", 22, MUTED)
        c.rr((36, 190, 364, 340), 24, fill=A(BLUE, 1)); c.text((60, 210), "Total Orders", 22, (210, 225, 255)); c.text((60, 250), str(counter(1248, (lt - 2.4) / 1.2)), 52, WHITE, lat=F_BLK)
        for i, (nm, col) in enumerate([("Orders", GREEN), ("Wallet", AMBER), ("Profile", PURPLE), ("Support", CYAN)]):
            r, cc = divmod(i, 2); x = 36 + cc * 170; y = 370 + r * 160
            c.rr((x, y, x + 158, y + 140), 22, fill=(20, 36, 66, 255)); c.d.ellipse((x + 20, y + 20, x + 70, y + 70), fill=A(col, 1)); c.text((x + 20, y + 90), nm, 24, WHITE, lat=F_SB)
        c.rr((0, 720, 400, 820), 40, fill=(16, 30, 56, 255))
        for i in range(4): c.d.ellipse((50 + i * 92, 752, 86 + i * 92, 788), fill=A(BLUE if i == 0 else MUTED, 1 if i == 0 else 0.5))
        return c.im
    s1 = dash() if lt > 2.2 else login()
    s2 = dash()
    a = ease(lt / 0.5) * out
    p1 = phone(s1, a, 0, 0); p2 = phone(s2, ease((lt - 0.3) / 0.5) * out, 0, 0, w=360, h=740)
    lay = Cv()
    lay.im.alpha_composite(p2.rotate(-6, expand=True, resample=Image.BICUBIC), (520, 640 + int((1 - a) * 80)))
    lay.im.alpha_composite(p1.rotate(5, expand=True, resample=Image.BICUBIC), (110, 620 + int((1 - a) * 60)))
    # notification
    k = ease((lt - 3.2) / 0.35) * out
    if k > 0:
        y = 560 + int((1 - k) * -60)
        lay.rr((130, y, 950, y + 110), 28, fill=A((24, 40, 72), k), outline=A(CYAN, 0.7 * k), width=2)
        lay.d.ellipse((156, y + 26, 214, y + 84), fill=A(GREEN, k)); lay.text((185, y + 34), "✓", 32, WHITE, k, lat=F_B, anchor="c")
        lay.text((234, y + 18), "New Order Received", 28, WHITE, k, lat=F_B); lay.text((234, y + 58), "API synced • just now", 22, MUTED, k)
    lbl = Cv(); kk = ease((lt - 0.8) / 0.4) * out
    lbl.rr((170, 1520, 420, 1580), 30, fill=A((20, 50, 40), kk), outline=A(GREEN, kk), width=2); lbl.text((295, 1530), "Android", 28, GREEN, kk, lat=F_B, anchor="c")
    lbl.rr((620, 1520, 870, 1580), 30, fill=A((30, 40, 70), kk), outline=A(WHITE, kk), width=2); lbl.text((745, 1530), "iOS", 28, WHITE, kk, lat=F_B, anchor="c")
    img.alpha_composite(glow(lay.im, 30, 0.3)); img.alpha_composite(lay.im); img.alpha_composite(lbl.im)

def s_dev(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, "CUSTOM DEVELOPMENT", ["Website, Software &", "Custom Digital Solutions"], lt, out)
    lay = Cv(); a = ease(lt / 0.4) * out
    nodes = [("Website", 200, 760, BLUE), ("Mobile", 540, 760, GREEN), ("Admin", 880, 760, PURPLE),
             ("API Gateway", 540, 1000, CYAN), ("Database", 260, 1240, AMBER), ("Cloud Server", 820, 1240, (56, 189, 248))]
    edges = [(0, 3), (1, 3), (2, 3), (3, 4), (3, 5)]
    for ei, (i, j) in enumerate(edges):
        k = ease((lt - 0.8 - ei * 0.15) / 0.4) * out
        x1, y1 = nodes[i][1], nodes[i][2]; x2, y2 = nodes[j][1], nodes[j][2]
        lay.d.line((x1, y1, x1 + (x2 - x1) * k, y1 + (y2 - y1) * k), fill=A(LINE, out), width=5)
        if k >= 1:
            for q in range(2):
                ph = (lt * 0.9 + ei * 0.23 + q * 0.5) % 1; px, py = x1 + (x2 - x1) * ph, y1 + (y2 - y1) * ph
                lay.d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=A(CYAN, out))
    for i, (nm, x, y, col) in enumerate(nodes):
        k = ease((lt - 0.3 - i * 0.12) / 0.35) * out
        w = 250 if i != 3 else 300
        lay.rr((x - w / 2, y - 60, x + w / 2, y + 60), 22, fill=A((14, 26, 50), k), outline=A(col, k), width=3)
        lay.rr((x - w / 2 + 20, y - 30, x - w / 2 + 70, y + 20), 12, fill=A(col, 0.9 * k))
        lay.text((x - w / 2 + 86, y - 18), nm, 28, WHITE, k, lat=F_B)
    # code card
    k = ease((lt - 2.0) / 0.4) * out
    lay.rr((120, 1360, 960, 1560), 22, fill=A((8, 14, 28), k), outline=A(LINE, k), width=2)
    code = [("GET", "/api/v1/orders", "200 OK"), ("POST", "/api/v1/payments", "201 Created"), ("GET", "/api/v1/analytics", "200 OK")]
    for i, (m, path, st) in enumerate(code):
        kk = ease((lt - 2.2 - i * 0.2) / 0.3) * out; y = 1390 + i * 52
        lay.text((150, y), m, 28, GREEN if m == "GET" else AMBER, kk, lat=MONO); lay.text((260, y), path, 28, WHITE, kk, lat=MONO); lay.text((930, y), st, 26, CYAN, kk, lat=MONO, anchor="r")
    img.alpha_composite(glow(lay.im, 24, 0.3)); img.alpha_composite(lay.im)

def s_host(img, lt, dur):
    out = 1 - ease((lt - (dur - 0.35)) / 0.35)
    headline(img, "DOMAIN & HOSTING", ["Development থেকে Domain & Hosting", "— সব এক জায়গায়।"], lt, out)
    lay = Cv(); a = ease(lt / 0.4) * out
    # domain search
    lay.rr((90, 620, 990, 730), 55, fill=A((14, 26, 50), a), outline=A(CYAN, 0.8 * a), width=3)
    dom = "yourbrand.com"; n = int(len(dom) * ease((lt - 0.3) / 0.9))
    lay.text((140, 650), dom[:n] + ("|" if lt < 1.3 and int(lt * 4) % 2 == 0 else ""), 40, WHITE, a, lat=F_SB)
    k = ease((lt - 1.3) / 0.3) * out
    lay.rr((700, 640, 970, 710), 35, fill=A(GREEN, k)); lay.text((835, 652), "✓ Available", 30, BG0, k, lat=F_B, anchor="c")
    # server racks
    for r in range(3):
        x = 120 + r * 290; kr = ease((lt - 0.6 - r * 0.15) / 0.4) * out
        lay.rr((x, 780, x + 260, 1260), 20, fill=A((12, 20, 38), kr), outline=A(LINE, kr), width=3)
        for u in range(7):
            y = 806 + u * 64
            lay.rr((x + 18, y, x + 242, y + 48), 8, fill=A((22, 36, 64), kr))
            on = (int(lt * 6) + u + r) % 5 != 0
            lay.d.ellipse((x + 34, y + 16, x + 50, y + 32), fill=A(GREEN if on else (30, 80, 60), kr))
            lay.d.ellipse((x + 60, y + 16, x + 76, y + 32), fill=A(CYAN if (int(lt * 9) + u * 3 + r) % 4 else (20, 60, 80), kr))
            for b in range(5): lay.rr((x + 110 + b * 24, y + 14, x + 124 + b * 24, y + 34), 3, fill=A((40, 60, 100), kr))
    chips = [("NVMe SSD", CYAN), ("VPS", BLUE), ("Free SSL", GREEN), ("cPanel", AMBER)]
    x = 120
    for i, (c_, col) in enumerate(chips):
        k = ease((lt - 1.6 - i * 0.12) / 0.3) * out; w = tw(lay.d, c_, 28, F_B) + 50
        lay.rr((x, 1290, x + w, 1350), 30, fill=A((14, 26, 50), k), outline=A(col, k), width=2); lay.text((x + 25, 1300), c_, 28, col, k, lat=F_B); x += w + 18
    # two brands
    k = ease((lt - 2.6) / 0.4) * out
    lay.rr((90, 1400, 520, 1540), 26, fill=A((14, 26, 50), k), outline=A((56, 189, 248), k), width=2)
    f = font(F_BLK, 52); lay.d.text((130, 1440), "NEX", font=f, fill=A(WHITE, k)); w = lay.d.textlength("NEX", font=f); lay.d.text((130 + w, 1440), "DEVE", font=f, fill=A((56, 189, 248), k))
    lay.text((305, 1500), "Development", 22, MUTED, k, anchor="c")
    lay.text((540, 1440), "+", 52, WHITE, k, lat=F_B, anchor="c")
    lay.rr((560, 1400, 990, 1540), 26, fill=A((14, 26, 50), k), outline=A(GREEN, k), width=2)
    lay.text((775, 1428), "HOSTING", 40, WHITE, k, lat=F_BLK, anchor="c"); lay.text((775, 1470), "SUBIDHA", 40, GREEN, k, lat=F_BLK, anchor="c")
    img.alpha_composite(glow(lay.im, 24, 0.3)); img.alpha_composite(lay.im)

def s_reveal(img, lt, dur):
    # darker
    img.alpha_composite(Image.new("RGBA", (W, H), (2, 5, 14, int(150 * ease(lt / 0.5)))))
    lay = Cv()
    k = ease((lt - 0.2) / 0.7)
    s = int(360 * (0.85 + 0.15 * k)); lg = LOGO_L.resize((s, s)); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * k)))
    ring = Cv(); ring.d.ellipse((W / 2 - 250, 420 - 250 + 200, W / 2 + 250, 420 + 250 + 200), outline=A(CYAN, 0.5 * k), width=3)
    ang = lt * 90
    ring.d.arc((W / 2 - 280, 370, W / 2 + 280, 930), ang, ang + 80, fill=A(CYAN, k), width=6)
    img.alpha_composite(glow(ring.im, 14, 0.8)); img.alpha_composite(ring.im)
    lay.im.alpha_composite(lg, (int(W / 2 - s / 2), int(650 - s / 2)))
    k2 = ease((lt - 0.8) / 0.5)
    wordmark(lay, W / 2, 900 + int((1 - k2) * 30), 120, k2)
    k3 = ease((lt - 1.2) / 0.5)
    f = font(F_B, 34); t = "  ".join("YOUR DIGITAL SOLUTION PARTNER".split(" ")); t2 = " ".join(list("YOUR DIGITAL SOLUTION PARTNER"))
    lay.text((W / 2, 1050), "YOUR DIGITAL SOLUTION PARTNER", 36, (186, 230, 253), k3, lat=F_B, anchor="c")
    # contact card
    k4 = ease((lt - 2.0) / 0.5)
    lay.rr((90, 1130, 990, 1540), 30, fill=A((10, 20, 42), 0.9 * k4), outline=A(LINE, k4), width=2)
    rows = [("WEB", "nexdeve.com", CYAN), ("HOSTING", "hostingsubidha.com", GREEN), ("WHATSAPP", "+8801897216101", (37, 211, 102)), ("", "+8801949109245", (37, 211, 102))]
    for i, (lbl, val, col) in enumerate(rows):
        kk = ease((lt - 2.2 - i * 0.15) / 0.35); y = 1160 + i * 92
        if lbl: lay.text((140, y + 14), lbl, 24, MUTED, kk, lat=F_B)
        lay.text((940, y), val, 46, col if i < 2 else WHITE, kk, lat=F_B, anchor="r")
        if i < 3 and i != 2: lay.d.line((140, y + 80, 940, y + 80), fill=A(LINE, kk), width=1)
    k5 = ease((lt - 3.4) / 0.5)
    pulse = 1 + 0.03 * math.sin(lt * 5) if lt > 4 else 1
    cw = 880 * pulse
    lay.rr((W / 2 - cw / 2, 1580, W / 2 + cw / 2, 1690), 55, fill=A(BLUE, k5))
    lay.text((W / 2, 1604), "আপনার Project নিয়ে আজই যোগাযোগ করুন!", 42, WHITE, k5, lat=F_XB, anchor="c")
    k6 = ease((lt - 5.0) / 0.6)
    lay.text((W / 2, 1740), "YOUR IDEA. OUR TECHNOLOGY.", 44, CYAN, k6, lat=F_BLK, anchor="c")
    img.alpha_composite(glow(lay.im, 20, 0.25)); img.alpha_composite(lay.im)

SCENES = {"hook": s_hook, "ecom": s_ecom, "game": s_game, "fin": s_fin, "ai": s_ai, "mobile": s_mobile, "dev": s_dev, "host": s_host, "reveal": s_reveal}
CUTS = {
    "main": [("hook", 6), ("ecom", 9), ("game", 8), ("fin", 8), ("ai", 9), ("mobile", 9), ("dev", 8), ("host", 7), ("reveal", 11)],
    "30": [("hook", 3.5), ("ecom", 3.5), ("game", 3), ("fin", 3), ("ai", 3.5), ("mobile", 3), ("host", 3), ("reveal", 7.5)],
    "15": [("hook", 3), ("ecom", 2), ("ai", 2), ("mobile", 2), ("reveal", 6)],
    "contact": [("reveal", 7)],
}
plan = CUTS[CUT]; starts = []; acc = 0
for nm, d in plan: starts.append(acc); acc += d
T = acc

def frame(t):
    img = BG.copy(); particles(img, t)
    i = max(j for j in range(len(plan)) if starts[j] <= t)
    nm, d = plan[i]; lt = t - starts[i]
    if CUT == "15" and nm in ("ecom", "ai", "mobile"):
        lt = lt + 2.2  # jump into the busiest part of the scene for short cuts
        d2 = d + 2.2
    else:
        d2 = d
    if CUT == "30" and nm not in ("hook", "reveal"): lt, d2 = lt + 1.0, d + 1.0
    SCENES[nm](img, lt, d2)
    if nm != "reveal": brand_bug(img, ease(t / 0.6) * (1 - ease((lt - (d2 - 0.3)) / 0.3)))
    # scene-in flash
    if lt < 0.12 and i > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (180, 230, 255, int(60 * (1 - lt / 0.12)))))
    # progress line
    ImageDraw.Draw(img).rectangle((0, H - 8, int(W * t / T), H), fill=A(CYAN, 0.9))
    return img.convert("RGB")

if PREVIEW:
    ims = [frame(t).resize((270, 480)) for t in PREVIEW]
    sheet = Image.new("RGB", (270 * len(ims), 480))
    for i, im in enumerate(ims): sheet.paste(im, (i * 270, 0))
    sheet.save(OUT); print("preview", OUT); sys.exit()

p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "18", OUT], stdin=subprocess.PIPE)
for fi in range(int(T * FPS)):
    p.stdin.write(frame(fi / FPS).tobytes())
p.stdin.close(); p.wait()
print("done", CUT, T, [round(s, 2) for s in starts])
