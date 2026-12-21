# gen4: "Expedição" style — dark, cinematic, 4:5 pages, Anton headlines (based on gen3)
import re
_base = open("/home/claude/gen3_base.py").read()
_FD = "/home/claude/fonts/"
_base = open("/home/claude/gen3_base.py").read() if "_base" not in dir() else _base
MODE = globals().get("GEN4_MODE", "front"); OFF = globals().get("GEN4_OFF", 0)
_base = _base.replace("W, H = A4; M = 16 * mm", "W, H = 810.0, 1012.5; M = 22 * mm" if MODE == "front" else "W, H = 595.0, 743.8; M = 15 * mm")
_base = _base.replace("def fx(t): return t.replace(", "def fx(t): return t.replace('#1D4ED8', '#F2EBDD').replace(")
_base = _base.replace('INK = colors.HexColor("#1B1F2A"); MUTED = colors.HexColor("#6B7280"); SOFT = colors.HexColor("#F5F3EF")',
                      'INK = colors.HexColor("#ECECEC"); MUTED = colors.HexColor("#A0A5AD"); SOFT = colors.HexColor("#15171B")')
_base = _base.replace('LINE = colors.HexColor("#E6E2DA"); WHITE = colors.white; LINK = "#1D4ED8"',
                      'LINE = colors.HexColor("#2C2F35"); WHITE = colors.white; LINK = "#F2EBDD"\n'
                      'BG = colors.HexColor("#0B0C0F"); CARD = colors.HexColor("#131519"); YEL = colors.HexColor("#F2EBDD"); GRN = colors.HexColor("#1E4A35"); BLU = colors.HexColor("#B9CBA9"); HEADBG = colors.HexColor("#1D2025")')
_base = _base.replace("def tint(c, f):  # mix color with white\n    return colors.Color(c.red + (1 - c.red) * f, c.green + (1 - c.green) * f, c.blue + (1 - c.blue) * f)",
                      "def tint(c, f):  # mix color with the dark background\n    return colors.Color(c.red * (1 - f) + 0.043 * f, c.green * (1 - f) + 0.047 * f, c.blue * (1 - f) + 0.059 * f)")
_base = _base.replace('registerFontFamily("Sans"', 'pdfmetrics.registerFont(TTFont("Disp", "/home/claude/fonts/CormorantGaramond_600SemiBold.ttf"))\nregisterFontFamily("Sans"')
for _a, _b in [('FS + "Regular.ttf"', '"/home/claude/fonts/Manrope_400Regular.ttf"'), ('FS + "Medium.ttf"', '"/home/claude/fonts/Manrope_500Medium.ttf"'),
               ('FS + "SemiBold.ttf"', '"/home/claude/fonts/Manrope_700Bold.ttf"'), ('FS + "Italic.ttf"', '"/home/claude/fonts/Manrope_400Regular.ttf"'),
               ('FS + "Light.ttf"', '"/home/claude/fonts/Manrope_300Light.ttf"'), ('GF + "Poppins-Bold.ttf"', '"/home/claude/fonts/Manrope_700Bold.ttf"'),
               ('GF + "Poppins-Medium.ttf"', '"/home/claude/fonts/Manrope_600SemiBold.ttf"'), ('GF + "Poppins-Light.ttf"', '"/home/claude/fonts/Manrope_300Light.ttf"')]:
    _base = _base.replace(_a, _b)
_base = _base.replace('s["h1"] = ParagraphStyle("h1", fontName="Head", fontSize=21, leading=26, textColor=INK, spaceAfter=3)',
                      's["h1"] = ParagraphStyle("h1", fontName="Disp", fontSize=34, leading=40, textColor=YEL, spaceAfter=4)')
_base = _base.replace('s["h2"] = ParagraphStyle("h2", fontName="Head", fontSize=12.5, leading=16, textColor=INK, spaceBefore=10, spaceAfter=5)',
                      's["h2"] = ParagraphStyle("h2", fontName="Disp", fontSize=17, leading=22, textColor=WHITE, spaceBefore=10, spaceAfter=6)')
_base = _base.replace('s["cellw"] = ParagraphStyle("cw", fontName="Sans-B", fontSize=8.2, leading=11, textColor=WHITE)',
                      's["cellw"] = ParagraphStyle("cw", fontName="Sans-B", fontSize=8.2, leading=11, textColor=BG)\n'
                      's["cellh"] = ParagraphStyle("chh", fontName="Sans-B", fontSize=8.2, leading=11, textColor=YEL)')
_base = _base.replace('st = "cellw" if i == 0 else', 'st = "cellh" if i == 0 else')
_base = _base.replace('st = [("BACKGROUND", (0, 0), (-1, 0), head), ("VALIGN"', 'st = [("BACKGROUND", (0, 0), (-1, 0), HEADBG), ("VALIGN"')
_base = _base.replace("def section(kicker, title, col):\n    return [Rule(col), Spacer(1, 3), P(kicker.upper(), ParagraphStyle(\"kk\", parent=s[\"kicker\"], textColor=col)), P(title, \"h1\"), Spacer(1, 2)]",
                      "def section(kicker, title, col):\n    return [Rule(col), Spacer(1, 3), P(kicker.upper(), ParagraphStyle(\"kk\", parent=s[\"kicker\"], textColor=col)), P(title.upper(), \"h1\"), Spacer(1, 2)]")

src = open("/home/claude/gen3.py").read()
src = src.replace('exec(open("/home/claude/gen3_base.py").read())', 'exec(_base)')
src = src.replace('("BACKGROUND", (c, 0), (c, 0), WHITE)', '("BACKGROUND", (c, 0), (c, 0), CARD)')
src = src.replace('("LINEBEFORE", (0, 0), (0, -1), 3, col), ("BACKGROUND", (0, 0), (-1, -1), WHITE)', '("LINEBEFORE", (0, 0), (0, -1), 3, col), ("BACKGROUND", (0, 0), (-1, -1), CARD)')
src = src.replace('("LINEBELOW", (0, 0), (-1, -2), 0.5, WHITE), ("LINEAFTER", (0, 0), (-2, -1), 0.5, WHITE)', '("LINEBELOW", (0, 0), (-1, -2), 0.5, BG), ("LINEAFTER", (0, 0), (-2, -1), 0.5, BG)')
src = src.replace("def build(T):\n", "def build(T):\n    T['accent'] = T.get('accent', '#F2EBDD'); T['mono'] = True\n", 1)
src = src.replace("LV = [colors.Color(min(c.red, 1), min(c.green, 1), min(c.blue, 1)) for c in LV];",
                  "LV = [BLU, YEL, colors.HexColor('#E8833A')];")
src = src.replace("    def cover(c, d):\n        c.saveState()", "    def cover(c, d):\n        return EXP_COVER(c, T, I, tot)\n        c.saveState()")
src = src.replace("    def inner(c, d):\n        c.saveState()", "    def inner(c, d):\n        c.saveState(); c.setFillColor(BG); c.rect(0, 0, W, H, stroke=0, fill=1)")
src = src.replace('c.setFillColor(WHITE); c.setFont("Head", 7.5); c.drawCentredString(W - M - 3 * mm, 9.1 * mm, str(d.page))',
                  'c.setFillColor(BG); c.setFont("Head", 7.5); c.drawCentredString(W - M - 3 * mm, 9.1 * mm, str(d.page))')
src = src.replace("pagesize=A4,", "pagesize=(W, H),")
src = src.replace('doc.addPageTemplates([PageTemplate("cover", [fr], onPage=cover), ',
                  'doc.addPageTemplates([PageTemplate("bleed", [Frame(0, 0, W, H, id="b", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=lambda c, d: (c.setFillColor(BG), c.rect(0, 0, W, H, stroke=0, fill=1))), PageTemplate("cover", [fr], onPage=cover), ')
src = src.replace('story = [NextPageTemplate("inner"), PageBreak()] + section("Neste guia"', 'story = EXP_FRONT(T, I, tot, tot1, hot, PAX) + [NextPageTemplate("inner"), PageBreak()] + section("Neste guia"')
src = src.replace("    doc.multiBuild(story)", "    story += EXP_END(T, I)\n    doc.multiBuild(story)")
# doc must start on the cover template: cover is template index 1 now
src = src.replace("    EX = T.get(\"sections\", {})", "    doc.pageTemplates.insert(0, doc.pageTemplates.pop(1))\n    EX = T.get(\"sections\", {})", 1)

# ------------------------------------------------------------------ cinematic pages
EXP = r'''
from reportlab.lib.colors import Color

class BleedPage(Flowable):
    def __init__(self, fn): super().__init__(); self.fn = fn; self.width = W; self.height = H - 0.01
    def wrap(self, aw, ah): return W, H - 0.01
    def draw(self):
        c = self.canv; c.saveState(); c.setFillColor(BG); c.rect(0, 0, W, H, stroke=0, fill=1); self.fn(c); c.restoreState()

def _img(c, I, name, x, y, w, h, g=None):
    # g: list of (kind, frac, alpha) baked into the image: ("bottom", 0.6, 0.97) darkens the lower 60%; ("top", f, a); ("veil", 0, a)
    p = cropped(I(name), w / h)
    if not p: return
    if g:
        import numpy as _np, hashlib as _hl
        key = _hl.md5((p + repr(g) + f"{w:.0f}x{h:.0f}").encode()).hexdigest()[:12]
        out = CACHE + "g" + key + ".jpg"
        if not os.path.exists(out):
            im = PILImage.open(p).convert("RGB"); iw, ih = im.size
            sc = max(1.0, 1400.0 / iw); im = im.resize((int(iw * sc), int(ih * sc)), PILImage.LANCZOS); iw, ih = im.size
            a = _np.asarray(im).astype(_np.float32); alpha = _np.zeros(ih, _np.float32)
            yy = _np.arange(ih) / (ih - 1)  # 0 top .. 1 bottom
            for kind, frac, av in g:
                if kind == "veil": alpha = 1 - (1 - alpha) * (1 - av)
                elif kind == "bottom":
                    t = _np.clip((yy - (1 - frac)) / frac, 0, 1); alpha = 1 - (1 - alpha) * (1 - av * t ** 1.3)
                elif kind == "top":
                    t = _np.clip((frac - yy) / frac, 0, 1); alpha = 1 - (1 - alpha) * (1 - av * t ** 1.3)
            bg = _np.array([11, 12, 15], _np.float32)
            a = a * (1 - alpha[:, None, None]) + bg * alpha[:, None, None]
            PILImage.fromarray(a.clip(0, 255).astype("uint8")).save(out, quality=90)
        p = out
    c.drawImage(p, x, y, w, h)

def _grad(*a, **k): pass

def _veil(*a, **k): pass

def _ctext(c, txt, y, font="Disp", size=40, col=None, x=None):
    c.setFillColor(col or WHITE); c.setFont(font, size)
    while c.stringWidth(txt, font, size) > W - 2 * M and size > 10: size -= 1; c.setFont(font, size)
    c.drawCentredString(x if x is not None else W / 2, y, txt)

def _pin(c, x, y, label, s_=1.0):
    c.setFillColor(WHITE)
    r = 7 * s_; c.circle(x, y, r, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(x - r * 0.86, y - r * 0.5); p.lineTo(x + r * 0.86, y - r * 0.5); p.lineTo(x, y - r * 2.1); p.close(); c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(BG); c.circle(x, y, r * 0.42, stroke=0, fill=1)
    c.setFillColor(WHITE); c.setFont("Head", 8.5 * s_)
    for i, ln in enumerate(label.upper().split("\n")): c.drawString(x - r, y - r * 2.1 - 13 * s_ - i * 10 * s_, ln)

def _para(c, txt, x, y, w, style):
    p = Paragraph(txt, style); _, h = p.wrap(w, 2000); p.drawOn(c, x, y - h); return y - h

def _quote(c, lines, hl, x, y, size=26, text=None):
    # editorial: big cream serif caps, then a short paragraph with bold keywords
    size = 64
    mw = max(c.stringWidth(ln.upper(), "Disp", size) for ln in lines)
    while mw > W - x - 50 and size > 30: size -= 2; mw = max(c.stringWidth(ln.upper(), "Disp", size) for ln in lines)
    for i, ln in enumerate(lines):
        c.setFillColor(YEL); c.setFont("Disp", size); c.drawString(x, y - i * size * 0.98, ln.upper())
    if text:
        st = ParagraphStyle("qt", fontName="Sans", fontSize=13.5, leading=19, textColor=colors.HexColor("#EDEDED"))
        _para(c, text, 70, y - len(lines) * size * 0.98 - 60, 330, st)

def EXP_COVER(c, T, I, tot):
    X = T["exp"]; c.saveState()
    _img(c, I, T["cover"][0], 0, 0, W, H, g=[("bottom", 0.62, 0.97), ("top", 0.14, 0.4)])
    yb = H * 0.36
    kk = X.get("kicker", "EXPEDIÇÃO").upper(); ky = yb + 92 * (len(X["title"]) - 1) + (150 if max(len(l) for l in X["title"]) <= 7 else 110)
    c.setFont("Sans-B", 15); kw = c.stringWidth(kk, "Sans-B", 15) + 6 * (len(kk) - 1)
    c.setFillColor(GRN); c.rect(W / 2 - kw / 2 - 16, ky - 9, kw + 32, 32, stroke=0, fill=1)
    c.saveState(); t = c.beginText(W / 2 - kw / 2, ky); t.setFont("Sans-B", 15); t.setCharSpace(6); t.setFillColor(YEL); t.textLine(kk); t.setCharSpace(0); c.drawText(t); c.restoreState()
    for i, ln in enumerate(X["title"]): _ctext(c, ln.upper(), yb + 92 * (len(X["title"]) - 1 - i), size=150 if len(ln) <= 7 else 96, col=YEL)
    c.setFillColor(colors.HexColor("#E6E6E6")); c.setFont("Sans", 17); c.drawCentredString(W / 2, yb - 40, X["sub"])
    c.setStrokeColor(WHITE); c.setStrokeAlpha(0.5); c.setLineWidth(0.6); c.line(W / 2 - 120, yb - 58, W / 2 + 120, yb - 58); c.setStrokeAlpha(1)
    c.setFont("Sans-M", 10.5); c.setFillColor(colors.HexColor("#D6D6D6"))
    c.drawCentredString(W / 2, yb - 80, f'{T["length"].upper()}  ·  {T["dates"]}  ·  A PARTIR DE {brl(tot[0])} POR PESSOA')
    c.setFont("Sans", 8.5); c.setFillColor(colors.HexColor("#8A8F97"))
    c.drawCentredString(W / 2, 40, "Cotação de viagem · " + T.get("quoted", "preços consultados na data da cotação"))
    c.restoreState()

def EXP_FRONT(T, I, tot, tot1, hot, PAX):
    X = T["exp"]; pages = []
    body = ParagraphStyle("eb", fontName="Sans", fontSize=12.2, leading=19, textColor=colors.HexColor("#E8E8E8"), alignment=4, spaceAfter=10)
    def chamado(c):
        _img(c, I, X["chamado_img"], 0, 0, W, H, g=[("veil", 0, 0.8), ("bottom", 0.4, 0.7)])
        _ctext(c, X.get("chamado_title", "O CHAMADO"), H - 190, size=48, col=YEL)
        y = H - 250
        for ptxt in X["chamado"]: y = _para(c, ptxt, 110, y, W - 220, body) - 12
        c.setFont("Head", 13); c.setFillColor(WHITE); c.drawCentredString(W / 2, 150, X["chamado_end"])
    pages.append(chamado)
    def quotepage(q):
        def f(c):
            _img(c, I, q["img"], 0, 0, W, H, g=[("veil", 0, 0.28), ("bottom", 0.5, 0.92), ("top", 0.2, 0.3)])
            if q.get("pin"): _pin(c, q.get("px", 100), q.get("py", H - 120), q["pin"])
            _quote(c, q["lines"], [], q.get("qx", W * 0.42), q.get("qy", H * 0.62), size=34, text=q.get("text"))
        return f
    qs = X.get("quotes", [])
    if qs: pages.append(quotepage(qs[0]))
    # itinerary (one or two pages)
    days = X["itin"]; per = 20
    for pg in range(0, len(days), per):
        chunk = days[pg:pg + per]
        def itin(c, chunk=chunk, start=pg):
            _img(c, I, X["itin_img"], 0, H - 330, W, 330, g=[("veil", 0, 0.3), ("bottom", 0.85, 1.0)])
            c.setFillColor(YEL); c.setFont("Disp", 40); c.drawString(70, H - 120, "ITINERÁRIO")
            tw = c.stringWidth("ITINERÁRIO", "Disp", 40)
            c.setStrokeColor(WHITE); c.setLineWidth(1.6); c.setDash(1, 4); c.line(80 + tw, H - 112, W - 90, H - 112); c.setDash()
            c.circle(W - 84, H - 112, 4, stroke=1, fill=0)
            half = (len(chunk) + 1) // 2
            colw = (W - 140 - 30) / 2
            bst = ParagraphStyle("ib", fontName="Sans", fontSize=8.6, leading=11.2, textColor=colors.HexColor("#E4E4E4"))
            for col_i, part in enumerate((chunk[:half], chunk[half:])):
                x0 = 70 + col_i * (colw + 30); y = H - 165
                avail = (y - 70) / max(1, half)
                for k, (lab, items) in enumerate(part):
                    n = start + (k if col_i == 0 else half + k) + 1
                    c.setStrokeColor(WHITE); c.setLineWidth(1.1); c.rect(x0, y - 28, 58, 26, stroke=1, fill=0)
                    c.setFillColor(WHITE); c.setFont("Head", 10.5); c.drawCentredString(x0 + 29, y - 19, f"DIA {n}")
                    txt = f'<font name="Sans-B" color="#F2EBDD">{lab}</font><br/>' + "<br/>".join("• " + it for it in items)
                    p = Paragraph(txt, bst); _, h = p.wrap(colw - 70, 400); p.drawOn(c, x0 + 68, y - h + 2)
                    y -= max(avail, h + 10)
            if start + per >= len(days) and X.get("itin_note"):
                st = ParagraphStyle("in", fontName="Sans", fontSize=7.6, leading=10, textColor=colors.HexColor("#CFCFCF"), alignment=1)
                p = Paragraph(X["itin_note"], st); _, h = p.wrap(170, 200)
                c.setStrokeColor(WHITE); c.rect(W - 70 - 186, 56, 186, h + 16, stroke=1, fill=0); p.drawOn(c, W - 70 - 178, 64)
        pages.append(itin)
    def incl(c):
        _img(c, I, X["incl_img"], 0, 0, W, H, g=[("bottom", 0.62, 1.0)])
        if X.get("incl_pin"): _pin(c, W - 190, H - 210, X["incl_pin"])
        lst = ParagraphStyle("il", fontName="Sans", fontSize=11.5, leading=16, textColor=WHITE)
        c.setFillColor(BLU); c.setFont("Head", 16); c.drawString(110, 360, "ESTÁ NA COTAÇÃO")
        y = 340
        for it in X["incl"]: y = _para(c, "• " + it, 110, y, 380, lst) - 1
        c.setFillColor(colors.HexColor("#E8833A")); c.setFont("Head", 15); c.drawString(520, 250, "NÃO INCLUI")
        y = 230
        for it in X["notincl"]: y = _para(c, "• " + it, 520, y, 230, ParagraphStyle("nl", parent=lst, fontSize=10.5, leading=14.5)) - 1
    pages.append(incl)
    if len(qs) > 1: pages.append(quotepage(qs[1]))
    def valor(c):
        _img(c, I, X["valor_img"], 0, 0, W, H, g=[("bottom", 0.7, 1.0)])
        _ctext(c, "VALOR DO", 520, size=50, col=YEL); _ctext(c, "INVESTIMENTO", 466, size=50, col=YEL)
        bw = 196; gap = 22; x0 = (W - 3 * bw - 2 * gap) / 2
        for i, lab in enumerate(["ECONÔMICO", "INTERMEDIÁRIO", "CONFORTO"]):
            x = x0 + i * (bw + gap); c.setStrokeColor(WHITE); c.setLineWidth(1.4); c.rect(x, 300, bw, 112, stroke=1, fill=0)
            c.setFillColor(WHITE); c.setFont("Head", 10); c.drawCentredString(x + bw / 2, 388, lab)
            c.setFillColor(YEL); c.setFont("Head", 9); c.drawCentredString(x + bw / 2, 368, "POR PESSOA, EM DUPLA")
            c.setFillColor(WHITE); c.setFont("Head", 25); c.drawCentredString(x + bw / 2, 334, brl(tot[i]))
            if tot1: c.setFont("Sans", 9); c.setFillColor(colors.HexColor("#CFCFCF")); c.drawCentredString(x + bw / 2, 312, "sozinha: " + brl(tot1[i]))
        st = ParagraphStyle("vn", fontName="Sans", fontSize=10.5, leading=15, textColor=colors.HexColor("#DDDDDD"), alignment=1)
        y = 270
        for n_ in X.get("valor_notes", []): y = _para(c, n_, 130, y, W - 260, st) - 6
        c.setStrokeColor(WHITE); c.rect(W / 2 - 150, 92, 300, 48, stroke=1, fill=0)
        c.setFillColor(WHITE); c.setFont("Head", 11); c.drawCentredString(W / 2, 120, "DUPLA: " + brl(tot[0] * 2) + " A " + brl(tot[2] * 2))
        c.setFont("Sans", 8.5); c.setFillColor(colors.HexColor("#CFCFCF")); c.drawCentredString(W / 2, 104, "total da viagem para as duas pessoas")
    pages.append(valor)
    def collage(c):
        g = 8; cw_ = (W - g) / 2; rows = (len(X["collage"]) + 1) // 2; ch_ = (H - g * (rows - 1)) / rows
        for i, (im, lab) in enumerate(X["collage"]):
            col_, row_ = i % 2, i // 2; x = col_ * (cw_ + g); y = H - (row_ + 1) * ch_ - row_ * g
            _img(c, I, im, x, y, cw_, ch_)
            c.setFillColor(BG); c.setFillAlpha(0.35); c.rect(x, y, cw_, 60, stroke=0, fill=1); c.setFillAlpha(1)
            _pin(c, x + 28, y + ch_ - 40, lab, 0.9)
    pages.append(collage)
    def atr(c):
        _img(c, I, X["atr_img"], 0, 0, W, H, g=[("bottom", 0.75, 1.0)])
        st = ParagraphStyle("al", fontName="Sans", fontSize=10, leading=13.4, textColor=WHITE)
        items = X["atrativos"]; bx = W - 70 - 270; bh = len(items) * 13.6 + 26
        c.setStrokeColor(WHITE); c.setLineWidth(1.1); c.rect(bx, 70, 270, bh, stroke=1, fill=0)
        y = 70 + bh - 14
        for it in items: c.setFillColor(WHITE); c.setFont("Sans", 10); c.drawString(bx + 14, y - 8, "• " + it); y -= 13.6
        _pin(c, 100, 330, "", 2.4)
        c.setFillColor(WHITE); c.setFont("Disp", 32); c.drawString(70, 230, "ATRATIVOS")
        _para(c, X["atr_text"], 70, 212, bx - 100, ParagraphStyle("at", fontName="Sans", fontSize=10.5, leading=14.5, textColor=colors.HexColor("#DDDDDD")))
    pages.append(atr)
    return [NextPageTemplate("bleed"), PageBreak()] + [BleedPage(f) for f in pages]

def EXP_END(T, I):
    X = T["exp"]
    def end(c):
        _img(c, I, X["end_img"], 0, 0, W, H, g=[("bottom", 0.5, 1.0)])
        _ctext(c, X.get("end_title", "E AÍ, PARTIU?"), 150, size=54, col=WHITE)
        c.setFont("Sans", 10); c.setFillColor(colors.HexColor("#BBBBBB")); c.drawCentredString(W / 2, 110, X.get("end_sub", ""))
    return [NextPageTemplate("bleed"), PageBreak(), BleedPage(end)]
'''
src = src.replace("import re as _re", EXP + "\nimport re as _re", 1)
_ST = 'story = EXP_FRONT(T, I, tot, tot1, hot, PAX) + [NextPageTemplate("inner"), PageBreak()] + section("Neste guia"'
if MODE == "detail":
    src = src.replace("def nsec(num, kicker, title, col, img=None, toc=None, soft=False):", "def nsec(num, kicker, title, col, img=None, toc=None, soft=False):\n    img = None; soft = num > 1")
    src = src.replace('self.notify("TOCEntry", (0, t, self.page, key))', 'self.notify("TOCEntry", (0, t, self.page + OFF, key))')
    src = src.replace("c.drawCentredString(W - M - 3 * mm, 9.1 * mm, str(d.page))", "c.drawCentredString(W - M - 3 * mm, 9.1 * mm, str(d.page + OFF))")
    src = src.replace("for i, col in enumerate(LV):\n            c.setFillColor(col); c.rect(i * W / 3, H - 3 * mm, W / 3, 3 * mm, stroke=0, fill=1)",
                      "c.setFillColor(YEL); c.rect(0, H - 1.6 * mm, W, 1.6 * mm, stroke=0, fill=1)")
    src = src.replace(_ST, 'story = section("Neste guia"')
    src = src.replace(', Spacer(1, 8), mosaic([(I(a_), b_) for a_, b_ in T["photos"]], h=82 * mm)]', ']')
    src = src.replace("    story += EXP_END(T, I)\n", "")
    src = src.replace("    doc.pageTemplates.insert(0, doc.pageTemplates.pop(1))\n", "    doc.pageTemplates.insert(0, doc.pageTemplates.pop(2))\n")
else:
    src = src.replace(_ST, 'story = EXP_FRONT(T, I, tot, tot1, hot, PAX) + EXP_END(T, I)\n    doc.build(story); return tot\n    story = section("Neste guia"')
exec(src)
