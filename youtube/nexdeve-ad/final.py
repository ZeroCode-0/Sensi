# Final NexDeve promo synced to the client's ElevenLabs voiceover (95.7s)
# usage: final.py SCR LOGO x OUT [preview_times]
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "final_base.py")).read())
import numpy as np
from PIL import ImageChops

VOICE_END = 95.7; T = 96.6

# ---------- premium dark backdrop matched to the logo ----------
LOGO_RGB = Image.open(LOGO).convert("RGB")
lb = np.array(LOGO_RGB)[:20, :20].reshape(-1, 3).mean(0)
_yy, _xx = np.mgrid[0:H, 0:W]
def _bg(cy):
    r = np.sqrt(((_xx - W / 2) / 900) ** 2 + ((_yy - cy) / 1100) ** 2); k = np.clip(r, 0, 1) ** 1.4
    rgb = lb * (1 - k)[..., None] + np.array([5, 8, 14]) * k[..., None]
    return Image.fromarray(np.dstack([rgb, np.full((H, W), 255)]).astype(np.uint8), "RGBA")
DARK = _bg(760)
LS = 660
LOGO_F = LOGO_RGB.resize((LS, LS), Image.LANCZOS).convert("RGBA")
_m = Image.new("L", (LS, LS), 0); ImageDraw.Draw(_m).ellipse((40, 40, LS - 40, LS - 40), fill=255)
LOGO_F.putalpha(_m.filter(ImageFilter.GaussianBlur(45)))
LUM = LOGO_RGB.resize((LS, LS)).convert("L").point(lambda v: max(0, v - 70) * 2)

def put_logo(img, scale, cy, alpha=1.0, blur=0):
    s = int(LS * scale); im = LOGO_F.resize((s, s), Image.LANCZOS)
    if blur > 0.5: im = im.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(im, (int(W / 2 - s / 2), int(cy - s / 2)))

def shine(img, p, scale, cy):
    if not 0 < p < 1: return
    s = int(LS * scale); band = Image.new("L", (s, s), 0); x = -s * 0.6 + p * s * 2.2
    ImageDraw.Draw(band).polygon([(x, 0), (x + 90, 0), (x - 260, s), (x - 350, s)], fill=200)
    msk = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(28)), LUM.resize((s, s)))
    w = Image.new("RGBA", (s, s), (255, 255, 255, 255)); w.putalpha(msk); img.alpha_composite(w, (int(W / 2 - s / 2), int(cy - s / 2)))

def flare(img, y, a, width=1.0):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); hw = W * 0.55 * width
    d.ellipse((W / 2 - hw, y - 3, W / 2 + hw, y + 3), fill=A((180, 230, 255), a))
    g = lay.filter(ImageFilter.GaussianBlur(14)); img.alpha_composite(g); img.alpha_composite(g); img.alpha_composite(lay)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(c).ellipse((W / 2 - 60, y - 60, W / 2 + 60, y + 60), fill=A((120, 200, 255), a * 0.8))
    img.alpha_composite(c.filter(ImageFilter.GaussianBlur(40)))

def ctext(img, y, t, sz, col, a=1, lat=F_XB, maxw=W - 120, track=0):
    if a <= 0: return sz
    cv = Cv()
    if track:
        f = font(lat, sz); ws = [cv.d.textlength(c, font=f) for c in t]; w = sum(ws) + track * (len(t) - 1); x = W / 2 - w / 2
        for c, cw in zip(t, ws): cv.d.text((x, y), c, font=f, fill=A(col, a)); x += cw + track
    else:
        while tw(cv.d, t, sz, lat) > maxw and sz > 20: sz -= 2
        cv.text((W / 2, y), t, sz, col, a, lat=lat, anchor="c")
    img.alpha_composite(cv.im); return sz

def soft_shadow_text(img, y, t, sz, col, a, lat=F_XB):
    cv = Cv(); s2 = sz
    while tw(cv.d, t, s2, lat) > W - 120 and s2 > 20: s2 -= 2
    cv.text((W / 2, y), t, s2, col, a, lat=lat, anchor="c")
    sh = cv.im.filter(ImageFilter.GaussianBlur(12)); sh.putalpha(sh.getchannel("A").point(lambda v: int(v * 0.8)))
    img.alpha_composite(sh); img.alpha_composite(cv.im)

def dark_bg(img, t):
    img.alpha_composite(DARK)

random.seed(11)
PS2 = [(random.uniform(-200, W + 200), random.uniform(-300, H + 300), random.uniform(0, 6.28), random.uniform(220, 380), random.uniform(1.5, 3.5)) for _ in range(240)]

# ---------- segments ----------
def g_hook(img, lt, d):
    img.alpha_composite(Image.new("RGBA", (W, H), (3, 5, 9, 255)))
    lay = Cv(); p = eio(lt / 2.4)
    for x0, y0, ang, rad, r in PS2:
        tx, ty = W / 2 + math.cos(ang + lt) * rad * (1.2 - p * 0.6), 820 + math.sin(ang + lt) * rad * (1.2 - p * 0.6)
        x = x0 + (tx - x0) * p * 0.85; y = y0 + (ty - y0) * p * 0.85
        lay.d.ellipse((x - r, y - r, x + r, y + r), fill=A(CYAN, 0.75 * min(1, lt / 0.4)))
    img.alpha_composite(lay.im.filter(ImageFilter.GaussianBlur(1.2))); img.alpha_composite(lay.im)
    a = eio((lt - 0.1) / 0.4)
    soft_shadow_text(img, 700, "আপনার মাথায় কি", 84, WHITE, a)
    soft_shadow_text(img, 820, "কোনো Business Idea", 96, (186, 230, 253), eio((lt - 0.5) / 0.4))
    soft_shadow_text(img, 950, "আছে?", 120, CYAN, eio((lt - 1.0) / 0.35), lat=F_BLK)

def scene(fn, off=0.0, dur=None, hl=None, kick=None):
    def g(img, lt, d):
        img.alpha_composite(BG); particles(img, lt + 50)
        if hl: HLMAP.clear(); HLMAP[hl[0]] = hl[1]
        if kick: KMAP.clear(); KMAP[kick[0]] = kick[1]
        fn(img, lt + off, (dur or d) + off)
        HLMAP.clear(); KMAP.clear()
    return g

def g_reveal(img, lt, d):
    dark_bg(img, lt)
    k = ease(lt / 1.1)
    flare(img, 700, (1 - lt / 0.6) if lt < 0.6 else 0, 0.7)
    put_logo(img, 1.0 - 0.06 * k + 0.08 * (1 - k), 700, k, (1 - k) * 16)
    shine(img, (lt - 1.2) / 0.9, 1.0 - 0.06 * k, 700)
    soft_shadow_text(img, 1120, "আপনার আইডিয়াকে বাস্তবে রূপ দিতে", 60, WHITE, eio((lt - 0.6) / 0.5))
    soft_shadow_text(img, 1210, "পাশে আছে NexDeve", 88, CYAN, eio((lt - 2.2) / 0.5), lat=F_BLK)

SERV = [(0.0, "Professional Website", "প্রফেশনাল ওয়েবসাইট"), (2.2, "Android & iOS Apps", "মোবাইল অ্যাপ্লিকেশন"),
        (4.3, "E-commerce Platforms", "ই-কমার্স প্ল্যাটফর্ম"), (5.6, "Gaming Solutions", "গেমিং সলিউশন"),
        (6.8, "Finance Software", "ফিন্যান্স সফটওয়্যার"), (8.0, "AI Applications", "এআই অ্যাপ্লিকেশন"),
        (9.25, "Business Management & Automation", "বিজনেস ম্যানেজমেন্ট ও অটোমেশন")]
SERV_BG = [("dev", 2.2), ("mobile", 3.0), ("ecom", 1.5), ("game", 3.0), ("fin", 2.5), ("ai", 3.5), ("ai", 5.0)]
def g_services(img, lt, d):
    i = max(j for j in range(len(SERV)) if SERV[j][0] <= lt)
    st = SERV[i][0]; nx = SERV[i + 1][0] if i + 1 < len(SERV) else d; sl = lt - st
    # blurred product scene behind
    b = BG.copy(); particles(b, lt); nm, off = SERV_BG[i]
    NOHEAD[0] = True; SCENES_F[nm](b, off + sl * 0.6, off + 6); NOHEAD[0] = False
    b = b.filter(ImageFilter.GaussianBlur(14)); img.alpha_composite(b)
    img.alpha_composite(Image.new("RGBA", (W, H), (4, 8, 18, 170)))
    ctext(img, 520, "আমরা তৈরি করি", 46, (186, 230, 253), eio(lt / 0.4))
    a = eio(sl / 0.25) * (1 - eio((sl - (nx - st - 0.18)) / 0.18) if i + 1 < len(SERV) else 1)
    en, bn = SERV[i][1], SERV[i][2]; dy = int((1 - eio(sl / 0.35)) * 40)
    sz = ctext(img, 820 + dy, en, 96, WHITE, a)
    ctext(img, 820 + sz + 40 + dy, bn, 56, CYAN, a)
    lay = Cv(); lw = 240 * eio((sl - 0.05) / 0.4); lay.d.line((W / 2 - lw, 1130, W / 2 + lw, 1130), fill=A(CYAN, a), width=3); img.alpha_composite(lay.im)
    lay = Cv()
    for j in range(len(SERV)):
        x = W / 2 - (len(SERV) - 1) * 24 + j * 48; on = j == i; r = 8 if on else 5
        lay.d.ellipse((x - r, 1220 - r, x + r, 1220 + r), fill=A(CYAN if on else MUTED, 1 if on else 0.5))
    img.alpha_composite(lay.im)

def g_tech(img, lt, d):
    b = BG.copy(); particles(b, lt); s_dev(b, lt + 1.5, d + 1.5)
    img.alpha_composite(b)
    # override headline area with keyword chips
    img.alpha_composite(Image.new("RGBA", (W, 560), (4, 9, 22, 255)), (0, 0)) if False else None

def g_tech2(img, lt, d):
    img.alpha_composite(BG); particles(img, lt + 20)
    HLMAP[("Website, Software &", "Custom Digital Solutions")] = ["আপনার স্বপ্নের", "Digital Solution"]
    KMAP["CUSTOM DEVELOPMENT"] = "BUILT WITH"
    s_dev(img, lt * 0.8 + 0.3, d)
    HLMAP.clear(); KMAP.clear()
    chips = [("Modern UI/UX", CYAN), ("Powerful Backend", BLUE), ("Secure Database", GREEN), ("Advanced Technology", PURPLE)]
    lay = Cv()
    for i, (c, col) in enumerate(chips):
        k = ease((lt - 0.4 - i * 1.6) / 0.4); r_, cc = divmod(i, 2)
        w = tw(lay.d, c, 34, F_B) + 60; x = (W / 2 - 15 - w) if cc == 0 else (W / 2 + 15); y = 470 + r_ * 88
        lay.rr((x, y, x + w, y + 72), 36, fill=A((10, 22, 46), 0.9 * k), outline=A(col, k), width=3)
        lay.text((x + 30, y + 14), c, 34, col, k, lat=F_B)
    img.alpha_composite(lay.im)

def g_notonly(img, lt, d):
    dark_bg(img, lt); img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 120)))
    s = 1 + 0.25 * (1 - ease(lt / 0.3))
    soft_shadow_text(img, 820, "শুধু Development", int(100 * s), WHITE, eio(lt / 0.2))
    soft_shadow_text(img, 960, "নয়!", int(150 * s), CYAN, eio((lt - 0.3) / 0.2), lat=F_BLK)

def g_host(img, lt, d):
    img.alpha_composite(BG); particles(img, lt + 30)
    HLMAP[("Development থেকে Domain & Hosting", "— সব এক জায়গায়।")] = ["Domain, Hosting,", "cPanel, WHM ও VPS"]
    s_host(img, lt * 0.55, d * 0.55 + 0.4)
    HLMAP.clear()

def g_subidha(img, lt, d):
    dark_bg(img, lt)
    k = ease(lt / 0.5); flare(img, 900, (1 - lt / 0.5) if lt < 0.5 else 0, 0.8)
    ctext(img, 640, "আমাদের রয়েছে", 52, (186, 230, 253), k)
    lay = Cv(); s = 0.9 + 0.1 * k
    lay.rr((W / 2 - 400 * s, 780, W / 2 + 400 * s, 1080), 40, fill=A((8, 24, 22), 0.95 * k), outline=A(GREEN, k), width=4)
    img.alpha_composite(glow(lay.im, 24, 0.6)); img.alpha_composite(lay.im)
    ctext(img, 820, "HOSTING", 110, WHITE, k, lat=F_BLK); ctext(img, 950, "SUBIDHA", 110, GREEN, eio((lt - 0.25) / 0.4), lat=F_BLK)
    ctext(img, 1140, "hostingsubidha.com", 50, WHITE, eio((lt - 0.6) / 0.4), lat=F_B)

def g_allinone(img, lt, d):
    dark_bg(img, lt)
    ctext(img, 380, "সবকিছুর সমাধান", 88, WHITE, eio(lt / 0.4))
    ctext(img, 500, "এক জায়গায়", 110, CYAN, eio((lt - 0.4) / 0.4), lat=F_BLK)
    steps = [("Website", BLUE), ("Application", GREEN), ("Domain", AMBER), ("Hosting", (110, 231, 183))]
    lay = Cv()
    for i, (nm, col) in enumerate(steps):
        k = ease((lt - 0.9 - i * 0.9) / 0.45); y = 760 + i * 190
        if i: lay.d.line((W / 2, y - 120, W / 2, y - 120 + 110 * k), fill=A(CYAN, k), width=4)
        lay.rr((W / 2 - 300, y - 70, W / 2 + 300, y + 70), 34, fill=A((12, 22, 44), 0.95 * k), outline=A(col, k), width=3)
        lay.d.ellipse((W / 2 - 270, y - 38, W / 2 - 194, y + 38), fill=A(col, k))
        lay.text((W / 2 - 160, y - 26), nm, 50, WHITE, k, lat=F_XB)
    img.alpha_composite(glow(lay.im, 20, 0.4)); img.alpha_composite(lay.im)
    k = eio((lt - 4.8) / 0.6)
    lay = Cv(); f = font(F_BLK, 54); w1 = lay.d.textlength("NEXDEVE", font=f); w2 = lay.d.textlength("HOSTING SUBIDHA", font=f)
    tot = w1 + w2 + 90; x = W / 2 - tot / 2
    lay.d.text((x, 1560), "NEX", font=f, fill=A(WHITE, k)); lay.d.text((x + lay.d.textlength("NEX", font=f), 1560), "DEVE", font=f, fill=A((56, 189, 248), k))
    lay.d.text((x + w1 + 30, 1560), "+", font=f, fill=A(MUTED, k)); lay.d.text((x + w1 + 90, 1560), "HOSTING SUBIDHA", font=f, fill=A(GREEN, k))
    img.alpha_composite(lay.im)

def g_idea(img, lt, d):
    img.alpha_composite(BG); particles(img, lt + 40)
    ctext(img, 300, "আপনার Business Idea", 80, WHITE, eio(lt / 0.4))
    ctext(img, 410, "আমাদের জানান", 96, CYAN, eio((lt - 0.4) / 0.4), lat=F_BLK)
    # chat mock (WhatsApp-like)
    lay = Cv(); a = ease((lt - 0.3) / 0.5)
    lay.rr((150, 620, 930, 1460), 44, fill=A((11, 20, 30), a), outline=A((60, 90, 120), a), width=2)
    lay.rr((150, 620, 930, 730), 44, fill=A((18, 60, 48), a)); lay.d.rectangle((150, 690, 930, 730), fill=A((18, 60, 48), a))
    lay.im.alpha_composite(LOGO_S.resize((70, 70)), (180, 640)) if a > 0.5 else None
    lay.text((270, 646), "NexDeve", 34, WHITE, a, lat=F_B); lay.text((270, 690), "online", 22, (150, 230, 190), a)
    msgs = [(0.8, "me", "আমার একটা Business Idea আছে!"), (2.2, "nx", "দারুণ! আপনার প্রয়োজনটা বলুন।"), (3.6, "me", "আমার Budget অনুযায়ী করা যাবে?"), (4.6, "nx", "অবশ্যই! চলুন আলোচনা করি ✓")]
    y = 780
    for st, who, m in msgs:
        k = ease((lt - st) / 0.3)
        if k <= 0: break
        m = m.replace(" ✓", ""); w = tw(lay.d, m, 32, F_SB) + 50
        x = 190 if who == "nx" else 890 - w
        lay.rr((x, y + (1 - k) * 20, x + w, y + 84 + (1 - k) * 20), 26, fill=A((32, 44, 58) if who == "nx" else (0, 110, 90), k))
        lay.text((x + 25, y + 20 + (1 - k) * 20), m, 32, WHITE, k); y += 120
    img.alpha_composite(glow(lay.im, 26, 0.3)); img.alpha_composite(lay.im)
    ctext(img, 1530, "প্রয়োজন ও Budget অনুযায়ী Solution", 54, (186, 230, 253), eio((lt - 2.4) / 0.5))

CONTACT_T0 = 70.1
def g_contact(img, lt, d):
    dark_bg(img, lt); t = CONTACT_T0 + lt
    put_logo(img, 0.42, 300, eio(lt / 0.5))
    soft_shadow_text(img, 520, "আজই যোগাযোগ করুন", 84, WHITE, eio(lt / 0.4))
    rows = [(72.6, "WEBSITE", "nexdeve.com", CYAN), (75.0, "HOSTING", "hostingsubidha.com", (110, 231, 183)),
            (77.5, "WHATSAPP", "+8801897216101", WHITE), (83.7, "WHATSAPP", "+8801949109245", WHITE)]
    lay = Cv(); ka = eio((lt - 0.8) / 0.5)
    lay.rr((90, 680, 990, 1500), 40, fill=A((8, 14, 26), 0.85 * ka), outline=A((70, 100, 140), 0.8 * ka), width=2)
    img.alpha_composite(lay.im)
    for j, (st, lbl, val, col) in enumerate(rows):
        k = eio((t - st) / 0.45); y = 720 + j * 195
        hi = 1 if st <= t < (rows[j + 1][0] if j + 1 < len(rows) else 999) else 0
        if hi and k > 0:
            hl = Cv(); hl.rr((110, y - 10, 970, y + 165), 30, fill=A((20, 60, 110), 0.5 * k)); img.alpha_composite(hl.im)
        ctext(img, y + 10, lbl, 26, MUTED, k, lat=F_SB, track=6)
        ctext(img, y + 55 + int((1 - k) * 20), val, 66, col, k, lat=F_XB)
    p = eio((t - 86.5) / 0.6); pul = 1 + 0.025 * math.sin(lt * 4.5)
    lay = Cv(); hw = 440 * pul; lay.rr((W / 2 - hw, 1560, W / 2 + hw, 1670), 55, fill=A((37, 211, 102), p)); img.alpha_composite(lay.im)
    ctext(img, 1586, "WhatsApp করুন এখনই", 46, (5, 30, 15), p, lat=F_BLK)

def g_outro(img, lt, d):
    dark_bg(img, lt)
    k = ease(lt / 0.8)
    put_logo(img, 0.95 + 0.05 * k, 700, k, (1 - k) * 10)
    shine(img, (lt - 0.6) / 0.9, 1.0, 700)
    ctext(img, 1090, "YOUR DIGITAL SOLUTION PARTNER", 38, (186, 226, 255), eio((lt - 0.6) / 0.5), lat=F_SB, track=6)
    lay = Cv(); lw = 380 * eio((lt - 0.9) / 0.6); lay.d.line((W / 2 - lw, 1170, W / 2 + lw, 1170), fill=A(CYAN, 0.8), width=2); img.alpha_composite(lay.im)
    soft_shadow_text(img, 1230, "আপনার আইডিয়া, আমাদের প্রযুক্তি।", 66, WHITE, eio((lt - 3.2) / 0.5))
    ctext(img, 1360, "nexdeve.com", 46, CYAN, eio((lt - 3.6) / 0.5), lat=F_B)

SCENES_F = {"ecom": s_ecom, "game": s_game, "fin": s_fin, "ai": s_ai, "mobile": s_mobile, "dev": s_dev, "host": s_host}
SEG = [
    (0.0, g_hook),
    (2.45, scene(s_ecom, 0.6, 9, hl=(("নিজের E-commerce Business?",), ["নিজের একটি", "E-commerce Website?"]))),
    (4.45, scene(s_ecom, 5.0, 9.5, hl=(("নিজের E-commerce Business?",), ["নিজের Online", "Shopping Platform?"]), kick=("E-COMMERCE", "ONLINE SHOPPING"))),
    (6.3, scene(s_game, 0.8, 8, hl=(("নিজের Gaming &", "Tournament Platform?"), ["Gaming ও Tournament", "Management Application?"]))),
    (9.2, scene(s_fin, 0.6, 8, hl=(("Finance & Business", "Management Software?"), ["নিজের", "Finance Platform"]), kick=("FINANCE & BUSINESS", "FINANCE"))),
    (12.55, scene(s_ai, 3.0, 9, hl=(("নিজের AI Assistant", "অথবা Automation System?"), ["AI Assistant"]), kick=("AI & AUTOMATION", "ARTIFICIAL INTELLIGENCE"))),
    (13.7, scene(s_ai, 5.5, 9, hl=(("নিজের AI Assistant", "অথবা Automation System?"), ["Advanced", "Automation System!"]), kick=("AI & AUTOMATION", "AUTOMATION"))),
    (15.9, g_reveal),
    (21.4, g_services),
    (33.75, g_tech2),
    (44.3, g_notonly),
    (45.75, g_host),
    (55.05, g_subidha),
    (57.1, g_allinone),
    (64.2, g_idea),
    (CONTACT_T0, g_contact),
    (90.1, g_outro),
]
SUBS = [(0.0, 2.17, "আপনার মাথায় কি কোনো Business Idea আছে?"), (2.71, 4.27, "নিজের একটি E-commerce Website?"), (4.66, 6.1, "নিজের Online Shopping Platform?"),
        (6.49, 8.9, "নাকি Gaming ও Tournament Management Application?"), (9.48, 12.35, "হতে পারে আপনি তৈরি করতে চান নিজের Finance Platform,"),
        (12.73, 15.65, "AI Assistant অথবা Advanced Automation System!"), (16.13, 21.07, "আপনার প্রয়োজন যেটাই হোক, আপনার আইডিয়াকে বাস্তবে রূপ দিতে পাশে আছে NexDeve।"),
        (21.63, 27.03, "আমরা তৈরি করি Professional Website, Android ও iOS Applications, E-commerce Platforms,"),
        (27.22, 33.51, "Gaming Solutions, Finance Software, AI Applications, Business Management Systems এবং Custom Automation।"),
        (33.98, 38.9, "আপনার প্রয়োজন অনুযায়ী Modern UI/UX Design, Powerful Backend,"), (38.9, 44.05, "Secure Database এবং Advanced Technology দিয়ে তৈরি করি আপনার স্বপ্নের Digital Solution।"),
        (44.56, 45.53, "শুধু Development নয়!"), (45.96, 50.4, "আপনার প্রয়োজনীয় Domain, Web Hosting, SSD Hosting,"), (50.4, 54.84, "cPanel, WHM এবং VPS-সহ Hosting Services-ও নিতে পারবেন আমাদের কাছ থেকে।"),
        (55.26, 56.94, "আমাদের রয়েছে Hosting Subidha।"), (57.29, 63.98, "অর্থাৎ, Website Development থেকে শুরু করে Application, Domain এবং Hosting—সবকিছুর সমাধান এক জায়গায়।"),
        (64.45, 66.3, "আপনার Business Idea আমাদের জানান।"), (66.7, 69.89, "আপনার প্রয়োজন ও Budget অনুযায়ী Solution নিয়ে আলোচনা করুন।"),
        (70.33, 72.22, "আজই যোগাযোগ করুন NexDeve-এর সঙ্গে।"), (90.3, 92.88, "NexDeve — Your Digital Solution Partner."), (93.37, 95.5, "আপনার আইডিয়া, আমাদের প্রযুক্তি।")]

def subtitle(img, t):
    for st, en, txt in SUBS:
        if st - 0.05 <= t <= en + 0.15:
            a = eio((t - st + 0.05) / 0.15) * (1 - eio((t - en) / 0.15))
            cv = Cv(); sz = 40; words = txt.split(" "); lines = []; cur = ""
            for wd in words:
                if tw(cv.d, (cur + " " + wd).strip(), sz, F_B) > 900 and cur: lines.append(cur); cur = wd
                else: cur = (cur + " " + wd).strip()
            lines.append(cur)
            y0 = 1790 - len(lines) * 58
            wmax = max(tw(cv.d, l, sz, F_B) for l in lines)
            cv.rr((W / 2 - wmax / 2 - 30, y0 - 16, W / 2 + wmax / 2 + 30, y0 + len(lines) * 58 + 8), 22, fill=A((0, 0, 0), 0.55 * a))
            for i, l in enumerate(lines): cv.text((W / 2, y0 + i * 58), l, sz, WHITE, a, lat=F_B, anchor="c")
            img.alpha_composite(cv.im); return

XF = 0.28
def render_seg(i, t):
    st = SEG[i][0]; en = SEG[i + 1][0] if i + 1 < len(SEG) else T
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); SEG[i][1](img, t - st, en - st); return img

def frame(t):
    i = max(j for j in range(len(SEG)) if SEG[j][0] <= t)
    img = render_seg(i, t)
    if i > 0 and t - SEG[i][0] < XF:
        prev = render_seg(i - 1, t); k = eio((t - SEG[i][0]) / XF)
        img = Image.blend(prev, img, k)
        if SEG[i][1] in (g_reveal, g_subidha, g_notonly, g_outro):
            img.alpha_composite(Image.new("RGBA", (W, H), (200, 235, 255, int(70 * (1 - k)))))
    if SEG[i][1] not in (g_reveal, g_contact, g_outro, g_subidha): brand_bug(img, 1.0)
    subtitle(img, t)
    if t > T - 0.7: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * eio((t - T + 0.7) / 0.7)))))
    return img.convert("RGB")

if PREVIEW:
    ims = [frame(t).resize((270, 480)) for t in PREVIEW]
    sh = Image.new("RGB", (270 * len(ims), 480))
    for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
    sh.save(OUT); print("preview"); sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "18", OUT], stdin=subprocess.PIPE)
N = int(T * FPS); a = int(os.environ.get("FA", 0)); b = int(os.environ.get("FB", N))
for fi in range(a, min(b, N)): p.stdin.write(frame(fi / FPS).tobytes())
p.stdin.close(); p.wait(); print("done", a, b)
