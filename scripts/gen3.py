exec(open("/home/claude/gen3_base.py").read())
_card_row = card_row
def card_row(cards, gap=5, pad=6):
    # equal-height cards: the box is drawn on the outer cell, so every card in a row has the same height
    n = len(cards); w = (CW - gap * (n - 1)) / n
    row = []; widths = []; st = [("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                 ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")]
    for i, (fl, col) in enumerate(cards):
        if fl is not None:
            t = Table([[fl]], colWidths=[w])
            t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                   ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), pad), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            row.append(t); widths.append(w)
            c = 2 * i
            st += [("BACKGROUND", (c, 0), (c, 0), WHITE), ("BOX", (c, 0), (c, 0), 0.6, LINE)]
            if col: st.append(("LINEABOVE", (c, 0), (c, 0), 2.5, col))
        else:
            row.append(""); widths.append(w)
        if i < n - 1: row.append(""); widths.append(gap)
    o = Table([row], colWidths=widths); o.setStyle(TableStyle(st))
    return o
import re as _re
from reportlab.lib.utils import ImageReader
from reportlab.platypus.tableofcontents import TableOfContents
exec(open("/home/claude/facts.py").read())
IMG_OLD = "/home/claude/img/"
MAPS = "/home/claude/maps/"; os.makedirs(MAPS, exist_ok=True)

def imgpath(name):  # override: new dir first, then old dir
    if not name: return None
    if name.startswith("/"):
        for c in (name, name + ".jpg", name + ".png"):
            if os.path.exists(c): return c
        return None
    for base in (IMG, IMG_OLD):
        p = base + name + ".jpg"
        if os.path.exists(p): return p
    return None

def season_box(txt, col):
    m = _re.match(r"<b>([^<]*?):?</b>\s*(.*)", txt, _re.S)
    if m: return callout(m.group(2), col, title=m.group(1).rstrip(":"))
    return callout(txt, col, title="Quando ir")

def lv3(v): return tuple(v) if isinstance(v, (tuple, list)) else (v, v, v)

class Banner(Flowable):
    """Full-bleed photo band at the top of a page, with title. Must be first on the page."""
    def __init__(self, img, kicker, title, col, h=62 * mm, top=14 * mm):
        super().__init__(); self.img, self.kicker, self.title, self.col, self.h, self.top = img, kicker, title, col, h, top
        self.width = CW; self.height = h - top + 9 * mm
    def draw(self):
        c = self.canv; c.saveState()
        x0 = -M; y0 = self.height - 6 * mm - (self.h - self.top); w = W; h = self.h
        p = cropped(self.img, w / h) if self.img else None
        if p: c.drawImage(p, x0, y0, w, h)
        else: c.setFillColor(self.col); c.rect(x0, y0, w, h, stroke=0, fill=1)
        steps = 30
        for i in range(steps):
            a_ = 0.78 * (1 - i / steps) ** 1.5
            c.setFillColor(INK); c.setFillAlpha(a_); c.rect(x0, y0 + i * (h * 0.7 / steps), w, h * 0.7 / steps + 0.4, stroke=0, fill=1)
        c.setFillAlpha(1)
        c.setFillColor(self.col); c.rect(x0, y0 - 2.2 * mm, w, 2.2 * mm, stroke=0, fill=1)
        c.setFillColor(self.col); c.roundRect(0, y0 + 25 * mm, c.stringWidth(self.kicker.upper(), "Sans-B", 8) + 8 * mm, 6.5 * mm, 3.2 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE); c.setFont("Sans-B", 8); c.drawString(4 * mm, y0 + 27.2 * mm, self.kicker.upper())
        fs = 26
        while c.stringWidth(self.title, "Head", fs) > CW and fs > 16: fs -= 1
        c.setFont("Head", fs); c.drawString(0, y0 + 9 * mm, self.title)
        c.restoreState()

def opener(img, kicker, title, col):
    return [PageBreak(), Banner(img, kicker, title, col), Spacer(1, 2)]

class SecMark(Flowable):
    def __init__(self, title): super().__init__(); self._sec = title; self.width = self.height = 0
    def draw(self): pass

def nsec(num, kicker, title, col, img=None, toc=None, soft=False):
    k = f"{num:02d} · {kicker}"
    mk = SecMark(toc or f"{num:02d}   {kicker}")
    if soft: return [CondPageBreak(95 * mm), Spacer(1, 12), mk] + section(k, title, col)
    if img: return [PageBreak(), mk, Banner(img, k, title, col), Spacer(1, 2)]
    return [PageBreak(), mk] + section(k, title, col)

class TDoc(BaseDocTemplate):
    def afterFlowable(self, f):
        t = getattr(f, "_sec", None)
        if t:
            key = "sec%d" % (abs(hash(t)) % 10**8)
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(t, key, 0, closed=True)
            self.notify("TOCEntry", (0, t, self.page, key)); self._cursec = t

def facts_box(fd, col):
    items = list(fd.items()); cells = []
    for k, v in items:
        cells.append([P(f'<font name="Sans-B" size="6.8" color="{hexs(col)}">{k.upper()}</font>', "cell"), P(v, ParagraphStyle("fv", parent=s["cell"], fontSize=8.6, leading=11))])
    rows = [[cells[i], cells[i + 1] if i + 1 < len(cells) else "", cells[i + 2] if i + 2 < len(cells) else ""] for i in range(0, len(cells), 3)]
    t = Table(rows, colWidths=[CW / 3] * 3)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), tint(col, 0.92)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                           ("LINEBELOW", (0, 0), (-1, -2), 0.5, WHITE), ("LINEAFTER", (0, 0), (-2, -1), 0.5, WHITE)]))
    return t

def checklist(items, col):
    rows = [[P('<font name="DejaVu" size="11">☐</font>', "cell"), P(f"<b>{w}</b>", "cell"), P(t, "cell")] for w, t in items]
    tb = Table(rows, colWidths=[8 * mm, 36 * mm, CW - 44 * mm])
    tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
                            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
    return tb

def table_block(head, rows, ratios, col, bold_last=False):
    ws = [CW * r for r in ratios]
    return tbl([head] + rows, ws, head=col, bold_last=bold_last)

def extra_blocks(blocks, col):
    out = []
    for b in blocks or []:
        c_ = b.get("color", col); fl = []
        if b.get("title"): fl.append(P(b["title"], "h2"))
        if b.get("intro"): fl.append(P(b["intro"], "body"))
        if b.get("table"):
            hd, rows, ratios = b["table"]; fl.append(table_block(hd, rows, ratios, c_, b.get("bold_last", False)))
        if b.get("bullets"): fl += bullets(b["bullets"])
        if b.get("callout"): fl += [Spacer(1, 4), callout(b["callout"], c_, b.get("callout_title"))]
        if b.get("small"): fl += [Spacer(1, 3), P(b["small"], "small")]
        out += ([KeepTogether(fl)] if len(fl) <= 4 else [KeepTogether(fl[:3])] + fl[3:]) + [Spacer(1, 4)]
    return out

def air_cards(rows_data, cols, pax=2):
    out = []
    for city, lab, opts in rows_data:
        cs = []
        for k, (img, tipo, bairro, nota, rev, total, rid, ci, co) in enumerate(opts):
            w = (CW - 5) / 2
            url = f"https://www.airbnb.com.br/rooms/{rid}?check_in={ci}&check_out={co}&adults={pax}"
            fl = [pimg(img, w, w * 0.5), Spacer(1, 5), padded(P(chip(f"Opção {k+1} · {bairro}", cols[k % 3]), "cell")),
                  padded(P(a(url, f"{tipo} em {bairro}"), "cardt")),
                  padded(P(f'<font name="Head" size="12">{total}</font>  <font size="7.6" color="#6B7280">total · nota {nota} ({rev} avaliações)</font>', ParagraphStyle("ap", parent=s["cell"], leading=15)))]
            cs.append((fl, None))
        out.append(KeepTogether([P(f'{city}  <font name="Sans" size="9" color="#6B7280">{lab}</font>', "h2"), card_row(cs, pad=7)]))
    return out



def day_cards(T, DI, I, fallback):
    out = []
    W1 = 56 * mm; W2 = CW - W1
    lab = ParagraphStyle("dlab", parent=s["cellb"], fontSize=7.4, leading=9.5)
    for i, ((dt, t_, txt), det) in enumerate(zip(T["days"], T["daydetail"])):
        col = T["daycol"](i)
        im = (DI[i] if i < len(DI) else None) or det.get("img") or fallback
        if det.get("img"): im = det["img"]
        d1, _, d2 = dt.partition(" ")
        head = P(f'<font name="Head" size="15" color="{hexs(col)}">Dia {i+1}</font>  <font name="Sans-B" size="8.6" color="#6B7280">{d1} · {d2.upper()}</font>', ParagraphStyle("dh", parent=s["cell"], leading=17))
        rows = [[head, ""], [P(f"<b>{t_}</b>", ParagraphStyle("dt2", parent=s["cellb"], fontSize=10.5, leading=13)), ""]]
        for k, nm in (("manha", "MANHÃ"), ("tarde", "TARDE"), ("noite", "NOITE")):
            if det.get(k): rows.append([P(f'<font color="{hexs(col)}">{nm}</font>', lab), P(det[k], "cell")])
        if det.get("transp"): rows.append([P('<font color="#6B7280">TRANSPORTE</font>', lab), P(det["transp"], "cellm")])
        if det.get("dica"): rows.append([P('<font color="#6B7280">DICA</font>', lab), P(det["dica"], "cellm")])
        inner = Table(rows, colWidths=[19 * mm, W2 - 19 * mm - 14])
        inner.setStyle(TableStyle([("SPAN", (0, 0), (1, 0)), ("SPAN", (0, 1), (1, 1)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                                   ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
                                   ("LINEBELOW", (0, 1), (-1, 1), 0.6, LINE)]))
        ph = pimg(I(im), W1 - 8, 50 * mm) if im else ""
        card = Table([[ph, inner]], colWidths=[W1, W2])
        card.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.6, LINE),
                                  ("LINEBEFORE", (0, 0), (0, -1), 3, col), ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                                  ("LEFTPADDING", (0, 0), (0, -1), 6), ("LEFTPADDING", (1, 0), (1, -1), 8),
                                  ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        out += [KeepTogether([card]), Spacer(1, 6)]
    return out

def tour_cards(items, I, col):
    out = []; w = (CW - 6) / 2
    for k in range(0, len(items), 2):
        cs = []
        for it in items[k:k + 2]:
            nm, pr, im, ag, ct, nt = it
            prs = brl(pr) if isinstance(pr, (int, float)) else pr
            fl = [pimg(I(im), w, w * 0.5) if im else Spacer(1, 0), Spacer(1, 5),
                  padded(P(nm, "cardt")),
                  padded(P(f'<font name="Head" size="12.5">{prs}</font>  <font size="7.4" color="#6B7280">por pessoa</font>', ParagraphStyle("tp", parent=s["cell"], leading=16))),
                  Spacer(1, 2), padded(P(f'<font color="{hexs(col)}"><b>Agência:</b></font> {ag}', "cell")),
                  padded(P(f"<b>Contato:</b> {ct}", "cellm"))] + ([padded(P(nt, "cellm"))] if nt else [])
            cs.append((fl, col))
        while len(cs) < 2: cs.append((None, None))
        out += [card_row(cs, gap=6, pad=7), Spacer(1, 6)]
    return out

def accent_from(path):
    import colorsys
    from PIL import Image as _PI
    im = _PI.open(path).convert("RGB"); im.thumbnail((80, 80))
    q = im.quantize(10, method=_PI.Quantize.MEDIANCUT).convert("RGB")
    best, bs = (40, 70, 110), -1
    for cnt, (r, g_, b) in q.getcolors(10000):
        h, l, s_ = colorsys.rgb_to_hls(r / 255, g_ / 255, b / 255)
        if l < 0.12 or l > 0.92: continue
        sc = cnt * (s_ ** 1.5)
        if sc > bs: best, bs = (r, g_, b), sc
    h, l, s_ = colorsys.rgb_to_hls(*[x / 255 for x in best])
    r, g_, b = colorsys.hls_to_rgb(h, 0.36, min(max(s_, 0.35), 0.62))
    return colors.Color(r, g_, b)
def shade(c, f):  # f<1 darker
    return colors.Color(c.red * f, c.green * f, c.blue * f)

def build(T):
    N = T["imgdir"]; PAX = T.get("pax", 2); ROOMS = T.get("rooms", 1)
    C1, C2, C3 = T["colors"]
    if T.get("mono", True):
        cv = T.get("accent")
        if cv is None:
            cp = None
            for cand in [N + "cover", T["cover"][0]] if isinstance(T.get("cover"), list) else [N + "cover"]:
                cp = imgpath(cand) or imgpath(N + cand if cand and not cand.startswith(N) else cand)
                if cp: break
            cv = accent_from(cp) if cp else colors.HexColor("#1F4E79")
        elif isinstance(cv, str): cv = colors.HexColor(cv)
        C1 = C2 = C3 = cv
        T["daycol"] = lambda i, _c=cv: _c
        T["places"] = [(g_, cv, it) for g_, _, it in T["places"]]
        if T.get("agencies"): T["agencies"] = [(g_, cv, it) for g_, _, it in T["agencies"]]
        LV = [tint(cv, 0.45) if False else shade(cv, 1.25 if max(cv.red, cv.green, cv.blue) < 0.7 else 1.0), cv, shade(cv, 0.62)]
    else:
        LV = [C1, C2, C3]
    LV = [colors.Color(min(c.red, 1), min(c.green, 1), min(c.blue, 1)) for c in LV]; LVN = T.get("levelnames", ["Econômico", "Intermediário", "Conforto"]); NL = T.get("nlevels", 3)
    def nm_(x): return x if (x is None or x.startswith("/") or "/" in x and not x.startswith(N)) and imgpath(x) else (N + x if x else None)
    def I(x):
        if not x: return None
        if imgpath(N + x): return N + x
        return x
    def bk(name, ci, co):
        return f"https://www.booking.com/searchresults.pt-br.html?ss={quote(name)}&checkin={ci}&checkout={co}&group_adults={PAX}&no_rooms={ROOMS}&selected_currency=BRL"

    hot = [sum(h[5][i][1] for h in T["hotels"]) for i in range(3)] if T["hotels"] else [0, 0, 0]
    # ---- cost rows ----
    if T.get("costrows"):
        crow = [(l, lv3(v)) for l, v in T["costrows"]]
        if T["hotels"]: crow.insert(T.get("hotel_row_pos", 1), (T.get("hotel_label", "Hospedagem (metade do quarto)" if PAX == 2 and ROOMS == 1 else f"Hospedagem ({ROOMS} quartos ÷ {PAX})"), tuple(h / PAX for h in hot)))
    else:
        transp = [sum(lv3(v)[i] for _, v, _ in T["transp"]) for i in range(3)]
        tours = sum(x[1] for x in T["tours"]); FOOD = lv3(T.get("food", 150)); fd = T["fooddays"]
        share = "metade do quarto" if PAX == 2 and ROOMS == 1 else f"{ROOMS} quartos ÷ {PAX}"
        crow = [("Voos e transportes", tuple(transp)), (f"Hospedagem ({share})", tuple(h / PAX for h in hot))]
        crow += [(l, lv3(v)) for l, v in T.get("extras", [])]
        crow += [("Passeios e ingressos", (tours,) * 3),
                 (T.get("foodlabel", f"Comida (R$ {FOOD[0]} por dia, {fd} dias)" if FOOD[0] == FOOD[2] else f"Comida ({fd} dias)"), tuple(f * fd for f in FOOD))]
    tot = [sum(r[1][i] for r in crow) for i in range(3)]
    SOLO = PAX == 2 and not T.get("no_solo") and bool(T["hotels"])
    tot1 = [tot[i] + hot[i] / 2 for i in range(3)] if SOLO else None

    def draw_img(c, name, x, y, w, h):
        p = cropped(I(name), w / h)
        if p: c.drawImage(p, x, y, w, h)

    def cover(c, d):
        c.saveState()
        draw_img(c, T["cover"][0], 0, 0, W, H)
        steps = 60
        for i in range(steps):
            a_ = 0.86 * (1 - i / steps) ** 1.25
            c.setFillColor(INK); c.setFillAlpha(a_); c.rect(0, i * (H * 0.62 / steps), W, H * 0.62 / steps + 0.5, stroke=0, fill=1)
        for i in range(20):
            a_ = 0.45 * (1 - i / 20)
            c.setFillAlpha(a_); c.rect(0, H - (i + 1) * (40 * mm / 20), W, 40 * mm / 20 + 0.5, stroke=0, fill=1)
        c.setFillAlpha(1)
        c.setFillColor(C1); lw = c.stringWidth(T["label"], "Sans-B", 8.5) + 10 * mm
        c.roundRect(M, H - 22 * mm, lw, 7.5 * mm, 3.7 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE); c.setFont("Sans-B", 8.5); c.drawString(M + 5 * mm, H - 19.4 * mm, T["label"])
        c.setFont("Sans-M", 8.5); c.drawRightString(W - M, H - 19.4 * mm, "COTAÇÃO DE VIAGEM")
        lines = T["title"]; fs = 40 if max(len(l) for l in lines) < 22 else 33
        yb = 92 * mm + (len(lines) - 1) * fs * 1.06
        c.setFillColor(WHITE)
        for i, l in enumerate(lines):
            c.setFont("Head", fs); c.drawString(M, yb - i * fs * 1.06, l)
        c.setFont("Sans", 10.5); c.setFillColor(colors.HexColor("#E5E7EB"))
        r_ = T["route"]; fs2 = 10.5
        while c.stringWidth(r_, "Sans", fs2) > CW and fs2 > 7.5: fs2 -= 0.25
        c.setFont("Sans", fs2); c.drawString(M, 83 * mm, r_)
        for i, col in enumerate(LV):
            c.setFillColor(col); c.rect(M + i * 12 * mm, 76 * mm, 10 * mm, 1.6 * mm, stroke=0, fill=1)
        fy = 42 * mm; fw = (CW - 9 * mm) / 4
        facts = [("DATAS", T["dates"].replace(" A ", " a ")), ("DURAÇÃO", T["length"].capitalize() if T["length"].isupper() else T["length"]),
                 ("VIAJANTES", "1 ou 2 pessoas" if PAX == 2 else f"{PAX} adultos"), ("A PARTIR DE", brl(tot[0]) + " /pessoa")]
        for i, (k, v) in enumerate(facts):
            x = M + i * (fw + 3 * mm)
            c.setFillColor(WHITE); c.setFillAlpha(0.12); c.roundRect(x, fy, fw, 20 * mm, 2.5 * mm, stroke=0, fill=1); c.setFillAlpha(1)
            c.setStrokeColor(WHITE); c.setStrokeAlpha(0.25); c.setLineWidth(0.6); c.roundRect(x, fy, fw, 20 * mm, 2.5 * mm, stroke=1, fill=0); c.setStrokeAlpha(1)
            c.setFillColor(colors.HexColor("#D1D5DB")); c.setFont("Sans-B", 7); c.drawString(x + 4 * mm, fy + 13.5 * mm, k)
            c.setFillColor(WHITE); fsz = 12
            while c.stringWidth(v, "Head", fsz) > fw - 8 * mm and fsz > 7: fsz -= 0.5
            c.setFont("Head", fsz); c.drawString(x + 4 * mm, fy + 5.5 * mm, v)
        c.setFillColor(colors.HexColor("#E5E7EB")); c.setFont("Sans-M", 9.2); c.drawString(M, 30 * mm, T["why"])
        c.setFillColor(colors.HexColor("#9CA3AF")); c.setFont("Sans", 7.6)
        c.drawString(M, 22 * mm, T.get("quoted", "Hotéis cotados no Booking.com. Voos e passeios são estimativas a confirmar."))
        c.setFont("Sans", 6.6); c.drawString(M, 14 * mm, "Fotos dos lugares: Wikipédia/Wikimedia Commons. Fotos das hospedagens: anúncios no Booking.com e no Airbnb. Mapa: Natural Earth.")
        c.restoreState()

    def inner(c, d):
        c.saveState()
        for i, col in enumerate(LV):
            c.setFillColor(col); c.rect(i * W / 3, H - 3 * mm, W / 3, 3 * mm, stroke=0, fill=1)
        c.setStrokeColor(LINE); c.setLineWidth(0.5); c.line(M, 13 * mm, W - M, 13 * mm)
        c.setFont("Sans-M", 7.5); c.setFillColor(MUTED); c.drawString(M, 9 * mm, T["footer"][:70])
        c.setFillColor(C1); c.circle(W - M - 3 * mm, 10 * mm, 3.2 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE); c.setFont("Head", 7.5); c.drawCentredString(W - M - 3 * mm, 9.1 * mm, str(d.page))
        c.restoreState()
    def inner_end(c, d):
        sec = getattr(d, "_cursec", None)
        if sec and d.page > 2:
            c.saveState(); c.setFont("Sans-B", 7); c.setFillColor(MUTED); c.drawRightString(W - M - 9 * mm, 9.4 * mm, sec.upper()); c.restoreState()

    doc = TDoc(T["out"], pagesize=A4, leftMargin=M, rightMargin=M, topMargin=14 * mm, bottomMargin=18 * mm,
                          title=T["footer"], author=T.get("author", ""))
    fr = Frame(M, 18 * mm, CW, H - 32 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("cover", [fr], onPage=cover), PageTemplate("inner", [fr], onPage=inner, onPageEnd=inner_end)])
    EX = T.get("sections", {})
    B = T.get("banners", {})

    # ---------- VISÃO GERAL ----------
    toc = TableOfContents(); toc.dotsMinLevel = 0
    toc.levelStyles = [ParagraphStyle("toc0", fontName="Head-M", fontSize=12.5, leading=22, textColor=INK, leftIndent=0)]
    story = [NextPageTemplate("inner"), PageBreak()] + section("Neste guia", "Sumário", C1) + [Spacer(1, 6), toc, Spacer(1, 14)]
    fd = T.get("facts") or FACTS.get(T.get("mapname", ""), None)
    if fd: story += [P("Ficha rápida do destino", "h2"), facts_box(fd, C1)]
    story += nsec(1, "Visão geral", T["h1"], C1) + [P(T["intro"], "lead"), Spacer(1, 3)]
    mp = MAPS + T["mapname"] + ".png" if T.get("mapname") else None
    if mp and os.path.exists(mp):
        ir = ImageReader(mp); iw, ih = ir.getSize(); mh = CW * ih / iw
        mt = Table([[Image(mp, width=CW, height=mh)]], colWidths=[CW])
        mt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        story += [mt, Spacer(1, 2), P(T.get("mapcap", "Mapa do roteiro: a linha contínua indica estrada ou trem; a tracejada, voo."), "cap"), Spacer(1, 8)]
    grp = "para os dois" if PAX == 2 else f"para as {PAX} pessoas"
    cards = []
    for i in range(NL):
        fl = [Spacer(1, 7), padded(P(chip(LVN[i], LV[i]), "cell"), 10, 10), Spacer(1, 1),
              padded(P(f'<font name="Head" size="19">{brl(tot[i])}</font>', ParagraphStyle("pp", fontName="Head", fontSize=19, leading=24, textColor=INK)), 10, 10),
              padded(P((f"por pessoa, em dupla · {brl(2 * tot[i])} para os dois" if SOLO else f"por pessoa · {brl(PAX * tot[i])} {grp}"), "cellm"), 10, 10)]
        if SOLO:
            fl += [Spacer(1, 4), padded(P(f'<font name="Sans-B" size="7.2" color="#6B7280">VIAJANDO SOZINHA</font><br/><font name="Head" size="13">{brl(tot1[i])}</font>', ParagraphStyle("p1", parent=s["cell"], leading=15)), 10, 10)]
        cards.append((fl, LV[i]))
    story += [KeepTogether([card_row(cards, pad=8)])]

    # ---------- CUSTOS ----------
    story += nsec(2, "Orçamento", "Quanto custa, por pessoa", C2)
    W3 = [CW - 32 * NL * mm] + [32 * mm] * NL
    rows = [["Por pessoa", *LVN[:NL]]] + [[l, *[brl(v) for v in vals[:NL]]] for l, vals in crow] + [["Total por pessoa", *[brl(t) for t in tot[:NL]]]]
    story += [tbl(rows, W3, bold_last=True, pad=4.5)]
    if SOLO:
        srows = [["Resumo por número de pessoas", *LVN],
                 ["1 pessoa (quarto inteiro só para você)", *[brl(t) for t in tot1]],
                 ["2 pessoas, valor por pessoa", *[brl(t) for t in tot]],
                 ["2 pessoas, total da viagem", *[brl(2 * t) for t in tot]]]
        story += [Spacer(1, 8), tbl(srows, W3, head=C1, zebra=True, pad=4.5),
                  Spacer(1, 3), P(T.get("solo_note", "Para 1 pessoa, a hospedagem é o valor do quarto inteiro; os outros itens são iguais. Quarto individual pode sair um pouco mais barato em alguns hotéis."), "small")]
    if T.get("costnote"): story += [Spacer(1, 4), P(T["costnote"], "small")]
    story += [Spacer(1, 8), season_box(T["season"], C2), Spacer(1, 8), mosaic([(I(a_), b_) for a_, b_ in T["photos"]], h=82 * mm)]
    story += extra_blocks(EX.get("after_summary"), C2)

    # ---------- ROTEIRO ----------
    story += nsec(3, "Roteiro", "Dia a dia", C1, img=I(B.get("roteiro") or T["photos2"][0][0]) if len(T["days"]) > 5 else None)
    DI = T.get("dayimgs")
    if DI is None:
        import unicodedata
        def norm(x): return "".join(ch for ch in unicodedata.normalize("NFD", x.lower()) if unicodedata.category(ch) != "Mn")
        pool = []
        for _, _, items in T["places"]:
            for it in items:
                if it[4]: pool.append((it[0], it[4]))
        for a_, b_ in T.get("photos", []) + T.get("photos2", []): pool.append((b_, a_))
        stop = {"de", "da", "do", "e", "a", "o", "em", "dos", "das", "the", "na", "no"}
        DI = []; used = {}
        for dt, t_, txt in T["days"]:
            words = set(w for w in _re.findall(r"[a-z0-9]{3,}", norm(t_ + " " + txt)) if w not in stop)
            best, bs = None, 0
            for nm, im in pool:
                ws = set(w for w in _re.findall(r"[a-z0-9]{3,}", norm(nm)) if w not in stop)
                sc = len(words & ws) - 0.6 * used.get(im, 0)
                if sc > bs: best, bs = im, sc
            DI.append(best); 
            if best: used[best] = used.get(best, 0) + 1
    if T.get("daydetail"):
        story += [P(T.get("days_intro", "Cada dia tem foto, o que fazer de manhã, à tarde e à noite e o transporte usado. A ordem pode mudar conforme o clima e a abertura das atrações."), "body"), Spacer(1, 4)]
        story += day_cards(T, DI, I, T["cover"][0])
    rows = []
    for i, (dt, t_, txt) in enumerate(T["days"] if not T.get("daydetail") else []):
        col = T["daycol"](i)
        d1, _, d2 = dt.partition(" ")
        im = DI[i] if i < len(DI) else None
        rows.append([Badge(str(i + 1), col),
                     [P(f'<font name="Sans-B" color="{hexs(col)}">{d1}</font>', ParagraphStyle("dd", parent=s["cell"], fontSize=8.6, leading=10)),
                      P(d2.upper(), ParagraphStyle("dw", parent=s["cellm"], fontSize=7, leading=8.5))],
                     [P(f"<b>{t_}</b>", ParagraphStyle("dt", parent=s["cellb"], fontSize=9.6, leading=12.6))] + ([P(txt, "cell")] if txt else []),
                     pimg(I(im), 28 * mm, 16.5 * mm) if im else ""])
    tl = Table(rows or [[""]*4], colWidths=[11 * mm, 16 * mm, CW - 27 * mm - 31 * mm, 31 * mm])
    if rows: tl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                            ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (2, -1), 6), ("ALIGN", (3, 0), (3, -1), "RIGHT"),
                            ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE)]))
    if rows: story += [tl]
    story += extra_blocks(EX.get("after_days"), C1)

    # ---------- LUGARES ----------
    story += nsec(4, "Pontos turísticos", "Os lugares do roteiro", C3, img=I(B.get("lugares") or T["places"][0][2][0][4]))
    for g, col, items in T["places"]:
        n = len(items); ncol = 3 if n >= 3 else n
        hdr = Table([[P(g, ParagraphStyle("gh", parent=s["cellw"], fontName="Head", fontSize=9.5, leading=12))]], colWidths=[CW])
        hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), col), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                                 ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
        blocks = [hdr, Spacer(1, 5)]
        for k in range(0, n, ncol):
            chunk = items[k:k + ncol]
            w = (CW - 5 * (ncol - 1)) / ncol; ih = w * 0.58 if ncol == 3 else w * 0.42
            cs = []
            for it in chunk:
                nm, wh, dsc, dd, im = it
                fl = [pimg(I(im), w, ih) if im else Spacer(1, 0), Spacer(1, 5),
                      padded(P(chip(dd, col) + f'  <font name="Sans" size="7.2" color="#6B7280">{wh}</font>', "cell")),
                      Spacer(1, 2), padded(P(nm, "cardt")), padded(P(dsc, "cellm"))]
                cs.append((fl, None))
            while len(cs) < ncol: cs.append((None, None))
            blocks += [card_row(cs, pad=7), Spacer(1, 6)]
        story.append(KeepTogether(blocks[:3])); story += blocks[3:]
    story += extra_blocks(EX.get("after_places"), C3)

    # ---------- TRANSPORTE ----------
    story += nsec(5, "Como chegar", T.get("transp_title", "Voos e transporte"), C1)
    if T.get("transp_intro"): story += [P(T["transp_intro"], "body")]
    if T.get("transp_table"):
        hd, rows_, ratios = T["transp_table"]; story.append(table_block(hd, rows_, ratios, C1))
    else:
        tr_rows = []
        for n_, v, st in T["transp"]:
            v3 = lv3(v); tr_rows.append([n_, brl(v3[0]) if v3[0] == v3[2] else f"{brl(v3[0])} a {brl(v3[2])}", st])
        tsum = [sum(lv3(v)[i] for _, v, _ in T["transp"]) for i in range(3)]
        tr_rows.append(["Total por pessoa", brl(tsum[0]) if tsum[0] == tsum[2] else f"{brl(tsum[0])} a {brl(tsum[2])}", ""])
        story.append(tbl([["Trecho", "Por pessoa", "Situação"]] + tr_rows, [CW - 30 * mm - 50 * mm, 30 * mm, 50 * mm], bold_last=True, head=C1))
    if T.get("transp_modes"):
        story += [Spacer(1, 8), P("Cada trecho: tipo de transporte, tempo e preço", "h2"),
                  tbl([["Trecho", "Transporte", "Tempo", "Preço (aprox.)", "Onde comprar"]] + [[f"<b>{a_}</b>", b_, c_, d_, e_] for a_, b_, c_, d_, e_ in T["transp_modes"]],
                      [CW * 0.22, CW * 0.22, CW * 0.12, CW * 0.18, CW * 0.26], head=C1)]
    story += [Spacer(1, 6)] + bullets(T["howto"])
    story += extra_blocks(EX.get("after_transport"), C1)

    # ---------- HOSPEDAGEM ----------
    if T.get("hotel_block_replace"):
        story += nsec(6, "Onde ficar", "Hospedagem", C2) + extra_blocks(T["hotel_block_replace"], C2)
    who = "1 quarto para 1 ou 2 pessoas" if PAX == 2 and ROOMS == 1 else f"{PAX} adultos em {ROOMS} quartos"
    if T["hotels"]: story += nsec(6, "Onde ficar", "Hospedagem em 3 níveis", C2)
    if T["hotels"]: story += [P(T.get("hotel_intro", f"Cotação no Booking.com para {who}, com nota 8 ou mais. Valor total pelas noites indicadas; toque no nome para abrir com as datas."), "body")]
    for city, n, dts, ci, co, opts in (T["hotels"] or []):
        cs = []
        for i, (nm, p, sc, img) in enumerate(opts):
            w = (CW - 10) / 3
            fl = [pimg(I(img), w, w * 0.66), Spacer(1, 5),
                  padded(P(chip(LVN[i], LV[i]), "cell")), Spacer(1, 1),
                  padded(P(a(bk(nm, ci, co), nm), "cardt")),
                  padded(P(f'<font name="Head" size="12.5">{brl(p)}</font>  <font size="7.6" color="#6B7280">total · nota {sc}</font>', ParagraphStyle("hp", parent=s["cell"], leading=16)))]
            cs.append((fl, LV[i]))
        story.append(KeepTogether([P(f'{city}  <font name="Sans" size="9" color="#6B7280">{n} · {dts}</font>', "h2"), card_row(cs, pad=7)]))
    trow = [["Total da hospedagem", *LVN], ["Todas as noites (quarto inteiro, 1 pessoa)" if SOLO else "Todas as noites"] + [brl(v) for v in hot], ["Por pessoa em dupla" if SOLO else "Por pessoa"] + [brl(v / PAX) for v in hot]]
    if T["hotels"]: story += [Spacer(1, 8), KeepTogether([tbl(trow, W3, head=C2, zebra=False, pad=4)])]
    if T.get("hotel_notes"): story += [Spacer(1, 5)] + bullets(T["hotel_notes"])
    for blk in T.get("blocks", []):
        cs = []
        for i, (nm, p, link, img, desc) in enumerate(blk["items"]):
            w = (CW - 10) / 3
            fl = [pimg(I(img), w, w * 0.62), Spacer(1, 5), padded(P(chip(blk.get("labels", LVN)[i], LV[i]), "cell")),
                  padded(P(a(link, nm), "cardt")), padded(P(f'<font name="Head" size="12">{brl(p)}</font> <font size="7.6" color="#6B7280">{blk.get("unit", "por pessoa")}</font>', ParagraphStyle("hp2", parent=s["cell"], leading=15))),
                  padded(P(desc, "cellm"))]
            cs.append((fl, LV[i]))
        story.append(KeepTogether([P(blk["title"], "h2"), P(blk["intro"], "body"), card_row(cs, pad=7)] + ([Spacer(1, 4), P(blk["note"], "small")] if blk.get("note") else [])))
    if T.get("air"):
        story += [CondPageBreak(90 * mm), Spacer(1, 8)] + section("Alternativa", "Apartamentos e casas no Airbnb", C3)
        story += [P(T.get("air_intro", f"Imóveis inteiros para {PAX} pessoas, com nota alta e muitas avaliações. Valor total das noites, com taxas, como o Airbnb mostrou na data da consulta."), "body")]
        story += air_cards(T["air"], LV, PAX)
        if T.get("airnote"): story += [Spacer(1, 4), P(T["airnote"], "small")]
    story += extra_blocks(EX.get("after_hotels"), C2)

    # ---------- PASSEIOS ----------
    story += nsec(7, "Passeios e agências", "Passeios e agências locais", C3)
    if T.get("tours_intro"): story += [P(T["tours_intro"], "body")]
    if T.get("tourcards"):
        tcs = tour_cards(T["tourcards"], I, C3)
        story += [Spacer(1, 2)] + tcs
    if T.get("tournote"): story += [Spacer(1, 6), callout(T["tournote"], C3, "Atenção")]
    if T.get("tours"):
        trows = [["Passeio ou ingresso", "Onde comprar", "Por pessoa"]]
        for nm, v, ag, av in T["tours"]: trows.append([f"<b>{nm}</b>", ag, brl(v)])
        trows.append(["Total por pessoa", "", brl(sum(x[1] for x in T["tours"]))])
        story += [CondPageBreak(70 * mm), Spacer(1, 6), P("Resumo de preços dos passeios", "h2"),
                  tbl(trows, [CW * 0.52, CW * 0.32, CW * 0.16], bold_last=True, head=C3)]
    if T.get("agencies"):
        ar = [["Destino", "Passeio", "Agência", "Avaliação", "Preço por pessoa"]]
        for g, col, items in T["agencies"]:
            for k_, (p_, ag, av, pr) in enumerate(items):
                ar.append([f"<b>{g.title() if g.isupper() else g}</b>" if k_ == 0 else "", f"<b>{p_}</b>", ag, av, pr])
        story += [CondPageBreak(60 * mm), Spacer(1, 8), P("Outras agências confiáveis", "h2"),
                  tbl(ar, [CW * 0.12, CW * 0.28, CW * 0.2, CW * 0.22, CW * 0.18], head=C3)]
    story += extra_blocks(EX.get("after_tours"), C3)

    # ---------- GUIA ----------
    story += nsec(8, "Guia prático", "Documentos, seguro e dinheiro", C1, soft=True)
    for key, title, col in [("docs", "Documentos e entrada", C1), ("insurance", "Seguro viagem", C2),
                            ("money", "Dinheiro: câmbio, caixas eletrônicos, Wise e Nomad", C3), ("transfers", "Transfers e transporte local", C1)]:
        if T.get(key): story += [KeepTogether([infobox(title, T[key], col)]), Spacer(1, 7)]
        if key == "insurance" and T.get("ins_quotes"):
            qr = [["Plano", "Cobertura médica", "1 pessoa", "2 pessoas", "Onde cotar"]] + [[f"<b>{a_}</b>", b_, brl(c_), brl(2 * c_), d_] for a_, b_, c_, d_ in T["ins_quotes"]]
            story += [KeepTogether([P("Cotação de seguro viagem", "h2"), tbl(qr, [CW * 0.26, CW * 0.22, CW * 0.13, CW * 0.13, CW * 0.26], head=C2),
                      Spacer(1, 3), P(T.get("ins_note", "Preço total pelo período da viagem, para até 60 anos. Confirmem no comparador antes de comprar."), "small")]), Spacer(1, 8)]
        if key == "money" and T.get("atms"):
            ar = [["Cidade", "Onde sacar ou trocar", "Fica em", "Dica"]]
            for city, items in T["atms"]:
                for k_, (a_, b_, c_) in enumerate(items): ar.append([f"<b>{city}</b>" if k_ == 0 else "", f"<b>{a_}</b>", b_, c_])
            story += [CondPageBreak(60 * mm), P("Caixas eletrônicos e câmbio", "h2"),
                      tbl(ar, [CW * 0.14, CW * 0.26, CW * 0.26, CW * 0.34], head=C3), Spacer(1, 8)]
    story += extra_blocks(EX.get("after_guide"), C1)
    if T.get("foods"):
        story += nsec(9, "Sabores", "Comidas para provar", C2, soft=True)
        if T.get("photos3"): story += [photo_grid([(I(a_), b_) for a_, b_ in T["photos3"]], h=46 * mm), Spacer(1, 7)]
        fr_ = [["Prato", "O que é", "Onde provar"]] + [[f"<b>{a_}</b>", b_, c_] for a_, b_, c_ in T["foods"]]
        story.append(tbl(fr_, [CW * 0.24, CW * 0.48, CW * 0.28], head=C2))
    tail = []
    if T.get("official"): tail += [Spacer(1, 8), KeepTogether([infobox("Sites oficiais", T["official"], C3)])]
    if T.get("tips"): tail += [Spacer(1, 7), KeepTogether([infobox("Dicas finais", T["tips"], C1)])]
    tail += extra_blocks(EX.get("end"), C1)
    tail += [Spacer(1, 6), P(T.get("endnote", "Preços pesquisados na data da cotação. Os preços mudam e devem ser confirmados na reserva."), "small")]
    intl = T.get("mapname") not in ("ub", "rj", "am", "ne1", "ne2", "ne3", "ne4")
    ck = ([("Agora", "Conferir validade do passaporte (6 meses) e pedir visto ou autorização eletrônica, se houver"),
           ("6 a 10 meses antes", "Criar alerta de preço e comprar a passagem internacional"),
           ("4 a 6 meses antes", "Reservar hotéis com cancelamento grátis, começando pelas cidades que lotam"),
           ("2 a 3 meses antes", "Voos internos, trens, seguro viagem e vacinas (febre amarela pelo menos 10 dias antes)"),
           ("1 mês antes", "Passeios com hora marcada e ingressos que esgotam; carregar Wise ou Nomad"),
           ("1 semana antes", "eSIM, avisar o banco, imprimir reservas e seguro, formulários de chegada")] if intl else
          [("2 a 4 meses antes", "Comprar passagem ou planejar a ida de carro"),
           ("1 a 3 meses antes", "Reservar hospedagem com cancelamento grátis"),
           ("1 mês antes", "Fechar passeios com agência cadastrada no Cadastur"),
           ("1 semana antes", "Conferir previsão do tempo, maré e documentos; separar dinheiro vivo para vilas sem sinal")])
    story += nsec(10, "Antes de viajar", "Checklist e links úteis", C3, soft=True) + [checklist(T.get("checklist", ck), C3)] + tail
    doc.multiBuild(story)
    return tot
