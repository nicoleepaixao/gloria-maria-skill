# gen5: detailed pages in the same cinematic "Expedição" identity as the front pages (full size 810 x 1012.5)
import os, hashlib, unicodedata
import numpy as np
from PIL import Image as PILImage
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Flowable, Table, TableStyle,
                                PageBreak, KeepTogether, CondPageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

GF = "/usr/share/fonts/truetype/google-fonts/"; FS = GF + "ofl/firasans/FiraSans-"
for n, f in [("Sans", "Manrope_400Regular"), ("Sans-M", "Manrope_500Medium"), ("Sans-B", "Manrope_700Bold"), ("Sans-I", "Manrope_400Regular"),
             ("Sans-L", "Manrope_300Light"), ("Head", "Manrope_700Bold"), ("Disp", "CormorantGaramond_600SemiBold"), ("DejaVu", None)]:
    pdfmetrics.registerFont(TTFont(n, "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf" if f is None else "/home/claude/fonts/" + f + ".ttf"))
registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans-I", boldItalic="Sans-B")


W, H = 810.0, 1012.5; M = 62; CW = W - 2 * M
BG = colors.HexColor("#0B0C0F"); YEL = colors.HexColor("#F2EBDD"); BLU = colors.HexColor("#B9CBA9"); ORA = colors.HexColor("#D9A86C"); GRN = colors.HexColor("#1E4A35")
TXT = colors.HexColor("#E6E6E6"); MUT = colors.HexColor("#9DA2AA"); LINE = colors.HexColor("#2E3138"); BOX = colors.HexColor("#3A3E46")
HEADBG = colors.HexColor("#17191E"); CACHE = "/tmp/imgcache5/"; os.makedirs(CACHE, exist_ok=True)
LVC = [BLU, YEL, ORA]; LVN = ["ECONÔMICO", "INTERMEDIÁRIO", "CONFORTO"]

def hx(c): return c.hexval().replace("0x", "#")
def brl(v): return "R$ " + f"{v:,.0f}".replace(",", ".")
def fx(t): return t.replace("#1D4ED8", "#B9CBA9").replace("<a href", "<u><a href").replace("</a>", "</a></u>").replace("⇄", '<font name="DejaVu">⇄</font>').replace("↔", '<font name="DejaVu">↔</font>').replace("☐", '<font name="DejaVu">☐</font>')

S = dict(
    body=ParagraphStyle("b", fontName="Sans", fontSize=11, leading=16, textColor=TXT, spaceAfter=6),
    small=ParagraphStyle("s", fontName="Sans", fontSize=9, leading=12.5, textColor=MUT),
    cell=ParagraphStyle("c", fontName="Sans", fontSize=9.6, leading=13, textColor=TXT),
    cellm=ParagraphStyle("cm", fontName="Sans", fontSize=8.8, leading=12, textColor=MUT),
    cellh=ParagraphStyle("ch", fontName="Sans-B", fontSize=9, leading=12, textColor=YEL),
    h2=ParagraphStyle("h2", fontName="Disp", fontSize=21, leading=26, textColor=YEL, spaceBefore=8, spaceAfter=8),
    h3=ParagraphStyle("h3", fontName="Disp", fontSize=16, leading=20, textColor=TXT, spaceBefore=4, spaceAfter=6),
    bul=ParagraphStyle("bu", fontName="Sans", fontSize=10.6, leading=15.5, textColor=TXT, leftIndent=12, bulletIndent=0, spaceAfter=3),
)
def P(t, st="body"): return Paragraph(fx(t), S[st] if isinstance(st, str) else st)
def bullets(items): return [Paragraph(fx(i), S["bul"], bulletText="•") for i in items]

def resolver(T):
    N = T.get("imgdir", "")
    def find(name):
        if not name: return None
        if name.startswith("/"):
            for c in (name, name + ".jpg", name + ".png"):
                if os.path.exists(c): return c
            return None
        for base in ("/home/claude/img2/", "/home/claude/img/", "/home/claude/img2/" + N, "/home/claude/img/" + N):
            for ext in (".jpg", ".png"):
                if os.path.exists(base + name + ext): return base + name + ext
        return None
    return find

def baked(path, w, h, g=None):
    key = hashlib.md5(f"{path}{w:.0f}{h:.0f}{g}{os.path.getmtime(path)}".encode()).hexdigest()[:14]
    out = CACHE + key + ".jpg"
    if not os.path.exists(out):
        im = PILImage.open(path).convert("RGB"); iw, ih = im.size; r = w / h
        if iw / ih > r: nw = int(ih * r); im = im.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
        else: nh = int(iw / r); t = max(0, int((ih - nh) * 0.4)); im = im.crop((0, t, iw, t + nh))
        if g:
            iw, ih = im.size; a = np.asarray(im).astype(np.float32); al = np.zeros(ih, np.float32); yy = np.arange(ih) / max(1, ih - 1)
            for kind, frac, av in g:
                if kind == "veil": al = 1 - (1 - al) * (1 - av)
                elif kind == "bottom": t = np.clip((yy - (1 - frac)) / frac, 0, 1); al = 1 - (1 - al) * (1 - av * t ** 1.3)
                elif kind == "top": t = np.clip((frac - yy) / frac, 0, 1); al = 1 - (1 - al) * (1 - av * t ** 1.3)
            a = a * (1 - al[:, None, None]) + np.array([11, 12, 15], np.float32) * al[:, None, None]
            im = PILImage.fromarray(a.clip(0, 255).astype("uint8"))
        im.save(out, quality=88)
    return out

class SecHead(Flowable):
    """Photo band at the top of a page (bleeds to the edges), yellow Anton title with dotted line, like the ITINERÁRIO page."""
    def __init__(self, img, title, kicker="", sub="", h=215):
        super().__init__(); self.img, self.title, self.kicker, self.sub, self.h = img, title, kicker, sub, h
    def wrap(self, aw, ah): return CW, self.h
    def draw(self):
        c = self.canv; top = self.h + 44
        if self.img:
            p = baked(self.img, W, top + 10, g=[("veil", 0, 0.15), ("bottom", 0.75, 1.0), ("top", 0.2, 0.35)])
            c.drawImage(p, -M, -10, W, top + 10)
        if self.kicker:
            c.setFillColor(BLU); c.setFont("Head", 10.5); c.drawString(0, 74, self.kicker.upper())
        c.setFillColor(YEL); fs = 46
        while c.stringWidth(self.title.upper(), "Disp", fs) > CW - 60 and fs > 20: fs -= 1
        c.setFont("Disp", fs); c.drawString(0, 22, self.title.upper()); tw = c.stringWidth(self.title.upper(), "Disp", fs)
        c.setStrokeColor(colors.white); c.setLineWidth(1.6); c.setDash(1, 4); c.line(tw + 14, 30, CW - 8, 30); c.setDash(); c.circle(CW - 4, 30, 4, stroke=1, fill=0)
        if self.sub:
            c.setFillColor(MUT); c.setFont("Sans", 10.5); c.drawString(0, 2, self.sub)

class DayBox(Flowable):
    def __init__(self, n, w=74, h=30): super().__init__(); self.n, self.width, self.height = n, w, h
    def draw(self):
        c = self.canv; c.setStrokeColor(colors.white); c.setLineWidth(1.2); c.rect(0, 0, self.width, self.height, stroke=1, fill=0)
        c.setFillColor(colors.white); c.setFont("Head", 12); c.drawCentredString(self.width / 2, 10, f"DIA {self.n}")

def tbl(rows, widths, total=False):
    data = []
    for i, r in enumerate(rows):
        st = "cellh" if i == 0 else "cell"
        data.append([x if not isinstance(x, str) else Paragraph(fx(x), S[st]) for x in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), HEADBG), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
          ("LINEBELOW", (0, 0), (-1, -1), 0.6, LINE)]
    if total: st += [("LINEABOVE", (0, -1), (-1, -1), 1.2, YEL)]
    t.setStyle(TableStyle(st)); return t

def boxed(fl, w, pad=10, col=BOX):
    t = Table([[fl]], colWidths=[w]); t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.9, col), ("LEFTPADDING", (0, 0), (-1, -1), pad), ("RIGHTPADDING", (0, 0), (-1, -1), pad),
                                                          ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)])); return t

def cards(items, ncol, gap=12):
    """items: list of flowable-lists; each card = photo + text, thin outline."""
    w = (CW - gap * (ncol - 1)) / ncol; rows = []
    for k in range(0, len(items), ncol):
        row = []; ws = []; st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                 ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]
        for j in range(ncol):
            if k + j < len(items):
                inner = Table([[x] for x in items[k + j]], colWidths=[w])
                inner.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
                row.append(inner); st += [("BOX", (2 * j, 0), (2 * j, 0), 0.9, BOX), ("BOTTOMPADDING", (2 * j, 0), (2 * j, 0), 10)]
            else: row.append("")
            ws.append(w)
            if j < ncol - 1: row.append(""); ws.append(gap)
        t = Table([row], colWidths=ws); t.setStyle(TableStyle(st)); rows += [t, Spacer(1, gap)]
    return rows

def pad(fl, l=10, r=10, t=0):
    x = Table([[fl]]); x.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), l), ("RIGHTPADDING", (0, 0), (-1, -1), r), ("TOPPADDING", (0, 0), (-1, -1), t), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)])); return x

def img(path, w, h):
    return Image(baked(path, w, h), width=w, height=h) if path else Spacer(w, h)

def build_detail(T, out, off, chapters):
    F = resolver(T)
    hot = [sum(hh[5][i][1] for hh in T["hotels"]) for i in range(3)]
    crow = [(l, v if isinstance(v, (tuple, list)) else (v, v, v)) for l, v in T["costrows"]]
    crow.insert(1, ("Hospedagem (metade do quarto)", tuple(x / 2 for x in hot)))
    tot = [sum(r[1][i] for r in crow) for i in range(3)]; tot1 = [tot[i] + hot[i] / 2 for i in range(3)]

    def page(c, d):
        c.saveState(); c.setFillColor(BG); c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(MUT); c.setFont("Sans", 8.5); c.drawString(M, 30, T["exp"].get("footer", T["footer"]).upper())
        c.setFillColor(YEL); c.setFont("Disp", 13); c.drawRightString(W - M, 28, str(d.page + off)); c.restoreState()
    doc = BaseDocTemplate(out, pagesize=(W, H), leftMargin=M, rightMargin=M, topMargin=44, bottomMargin=58, title=T["footer"])
    doc.addPageTemplates([PageTemplate("d", [Frame(M, 58, CW, H - 44 - 58, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=page)])
    st = []
    lab = ParagraphStyle("lab", fontName="Sans-B", fontSize=8.4, leading=12, textColor=BLU)

    # ---------- O ROTEIRO (mapa) ----------
    if T["exp"].get("map") and os.path.exists(T["exp"]["map"]):
        from reportlab.lib.utils import ImageReader
        iw, ih = ImageReader(T["exp"]["map"]).getSize(); mh = min(CW * ih / iw, 520); mw = mh * iw / ih
        st += [SecHead(None, "O roteiro", T.get("mapkick") or (f"{len(T['hotels'])} bases · " + T["length"].lower()), T["route"], h=110), Spacer(1, 14), Image(T["exp"]["map"], width=mw, height=mh), Spacer(1, 16)]
        fd = T.get("facts") or {}
        if not fd:
            try: exec(open("/home/claude/facts.py").read(), globals()); fd = FACTS.get(T.get("mapname", ""), {})
            except Exception: fd = {}
        if fd:
            cells = [[P(f'<font name="Sans-B" size="8.4" color="{hx(BLU)}">{k.upper()}</font><br/>{v}', "cell") for k, v in list(fd.items())[i:i + 3]] for i in range(0, len(fd), 3)]
            ft = Table(cells, colWidths=[CW / 3] * 3); ft.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.9, BOX), ("INNERGRID", (0, 0), (-1, -1), 0.6, LINE),
                                                                              ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            st.append(ft)
        st.append(PageBreak())
    # ---------- DIA A DIA, by chapter ----------
    first = True
    for ch in chapters:
        if not first: st.append(PageBreak())
        first = False
        a, b = ch["days"]
        st += [SecHead(F(ch["img"]), ch["title"], ch["kicker"], ch.get("sub", ""), h=175), Spacer(1, 4)]
        for i in range(a - 1, b):
            (dt, t_, _), det = T["days"][i], T["daydetail"][i]
            d1, _, d2 = dt.partition(" ")
            right = [Table([[DayBox(i + 1), P(f'<font name="Sans-B" color="{hx(MUT)}">{d1} · {d2.upper()}</font>', "cell")]], colWidths=[84, None],
                           style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]),
                     Spacer(1, 4), P(t_.upper(), ParagraphStyle("dt", fontName="Disp", fontSize=15, leading=18, textColor=YEL)), Spacer(1, 2)]
            rows = []
            for k, nm in (("manha", "MANHÃ"), ("tarde", "TARDE"), ("noite", "NOITE"), ("transp", "COMO IR"), ("dica", "DICA")):
                if det.get(k): rows.append([Paragraph(nm, lab), P(det[k], ParagraphStyle("dc", parent=S["cellm" if k in ("transp", "dica") else "cell"], fontSize=8.8 if k in ("transp", "dica") else 9.3, leading=12))])
            rt = Table(rows, colWidths=[62, CW - 190 - 18 - 62]); rt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                                                                         ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
            right.append(rt)
            im = F(det.get("img"))
            row = Table([[img(im, 190, 122), right]], colWidths=[208, CW - 208])
            row.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                     ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7), ("LINEBELOW", (0, 0), (-1, -1), 0.7, LINE)]))
            st.append(KeepTogether([row]))
        if ch.get("callout"):
            t_, txt = ch["callout"]
            st += [Spacer(1, 10), KeepTogether([boxed([P(t_.upper(), ParagraphStyle("ct", fontName="Disp", fontSize=15, leading=19, textColor=YEL)), Spacer(1, 4), P(txt, "cell")], CW, 14, colors.white)])]

    # ---------- ONDE FICAR ----------
    st += [PageBreak(), SecHead(F(T["exp"]["hotel_img"]), "Onde ficar", "Hotéis em 3 níveis · Booking.com", "Preço total das noites para 2 pessoas no mesmo quarto. Toque no nome para abrir a reserva."), Spacer(1, 16)]
    from urllib.parse import quote
    for city, n, dts, ci, co, opts in T["hotels"]:
        w = (CW - 24) / 3; items = []
        for i, (nm, p, sc, im) in enumerate(opts):
            url = f"https://www.booking.com/searchresults.pt-br.html?ss={quote(nm)}&checkin={ci}&checkout={co}&group_adults=2&no_rooms=1&selected_currency=BRL"
            items.append([img(F(im), w, w * 0.62), Spacer(1, 8), pad(P(f'<font name="Sans-B" size="8.4" color="{hx(LVC[i])}">{LVN[i]}</font>', "cell")),
                          pad(P(f'<a href="{url}" color="#FFFFFF"><b>{nm}</b></a>', "cell")),
                          pad(P(f'<font name="Head" size="15" color="#FFFFFF">{brl(p)}</font>  <font size="8.6" color="{hx(MUT)}">total · nota {sc}</font>', ParagraphStyle("hp", parent=S["cell"], leading=20)))])
        st.append(KeepTogether([P(f'{city.upper()}  <font name="Sans" size="10.5" color="{hx(MUT)}">{n} · {dts}</font>', "h3")] + cards(items, 3)))
    st += [Spacer(1, 4), KeepTogether([tbl([["Total da hospedagem", *[x.title() for x in LVN]], ["Todas as noites (o quarto)"] + [brl(v) for v in hot], ["Por pessoa, em dupla"] + [brl(v / 2) for v in hot]],
                                           [CW * 0.4] + [CW * 0.2] * 3)])]
    if T.get("hotel_notes"): st += [Spacer(1, 10)] + bullets(T["hotel_notes"])
    if T.get("air"):
        items = []
        for city, labx, opts in T["air"]:
            for (im, tipo, bairro, nota, rev, total, rid, ci, co) in opts:
                url = f"https://www.airbnb.com.br/rooms/{rid}?check_in={ci}&check_out={co}&adults=2"
                w = (CW - 24) / 3
                items.append([img(F(im), w, w * 0.6), Spacer(1, 8), pad(P(f'<a href="{url}" color="#FFFFFF"><b>{tipo} em {bairro}</b></a> · {city}', "cell")),
                              pad(P(f'<font name="Head" size="14" color="#FFFFFF">{total}</font>  <font size="8.6" color="{hx(MUT)}">nota {nota} ({rev} avaliações)</font>', ParagraphStyle("ap", parent=S["cell"], leading=19)))])
        st += [PageBreak(), P("ALTERNATIVA: AIRBNB", "h2"), P("Imóvel inteiro para 2 pessoas, preço total das noites com taxas. Toque no nome para abrir o anúncio com as datas.", "small"), Spacer(1, 10)] + cards(items, 3)
        if T.get("airnote"): st.append(P(T["airnote"], "small"))

    # ---------- COMO CHEGAR ----------
    st += [PageBreak(), SecHead(F(T["exp"]["transp_img"]), "Como chegar e se locomover", "Voos, barcos e transporte local", T.get("transp_intro", "")), Spacer(1, 16)]
    status = {r[0].split(",")[0].strip(): r[3] for r in T["transp_table"][1]}
    rows = [["Trecho", "Transporte", "Tempo", "Preço por pessoa", "Onde comprar"]]
    for a_, b_, c_, d_, e_ in T["transp_modes"]:
        s_ = status.get(a_.strip())
        rows.append([f"<b>{a_}</b>" + (f'<br/><font size="8" color="{hx(YEL if s_ == "Cotado" else MUT)}">{s_.upper()}</font>' if s_ else ""), b_, c_, d_, e_])
    st += [tbl(rows, [CW * 0.22, CW * 0.22, CW * 0.12, CW * 0.17, CW * 0.27]), Spacer(1, 12)] + bullets(T["howto"])

    # ---------- PASSEIOS ----------
    st += [PageBreak(), SecHead(F(T["exp"]["tours_img"]), "Experiências", "Passeios com agência local confiável", T.get("tours_intro", "")), Spacer(1, 16)]
    items = []; w = (CW - 24) / 3
    for nm, pr, im, ag, ct, nt in T["tourcards"]:
        prs = brl(pr) if isinstance(pr, (int, float)) else pr
        items.append([img(F(im), w, w * 0.62), Spacer(1, 8), pad(P(f"<b>{nm}</b>", ParagraphStyle("tn", parent=S["cell"], fontSize=10.4, leading=13))),
                      pad(P(f'<font name="Head" size="15" color="#FFFFFF">{prs}</font>  <font size="8.6" color="{hx(MUT)}">por pessoa</font>', ParagraphStyle("tp", parent=S["cell"], leading=20))),
                      pad(P(f'<font name="Sans-B" color="{hx(YEL)}">AGÊNCIA</font>  {ag}', "cell")), pad(P(f'<font name="Sans-B" color="{hx(BLU)}">CONTATO</font>  {ct}', "cellm"))]
                     + ([pad(P(nt, "cellm"))] if nt else []))
    st += cards(items, 3)
    if T.get("agencies"):
        rows = [["Alternativa", "Agência", "Avaliação", "Preço"]]
        seen = {c[0][:14] for c in T["tourcards"]}
        for g, col, lst in T["agencies"]:
            for p_, ag, av, pr in lst:
                if p_[:14] in seen: continue
                rows.append([f"<b>{p_}</b>", ag, av, pr])
        if len(rows) > 1: st += [CondPageBreak(200), P("OUTRAS OPÇÕES DE AGÊNCIA", "h2"), tbl(rows, [CW * 0.34, CW * 0.24, CW * 0.24, CW * 0.18])]

    # ---------- SABORES ----------
    if T.get("foods"):
        st += [PageBreak(), SecHead(F(T["exp"]["food_img"]), "Sabores", "Comidas para provar"), Spacer(1, 16)]
        fi = T["exp"].get("foodimg", {}); w = (CW - 36) / 4; items = []
        for a_, b_, c_ in T["foods"]:
            items.append([img(F(fi.get(a_)), w, w * 0.72), Spacer(1, 7), pad(P(f"<b>{a_}</b>", ParagraphStyle("fn", parent=S["cell"], fontSize=10.6, leading=13)), 8, 8),
                          pad(P(b_, "cellm"), 8, 8), Spacer(1, 3), pad(P(f'<font name="Sans-B" color="{hx(YEL)}">ONDE</font>  {c_}', "cellm"), 8, 8)])
        st += cards(items, 4)

    # ---------- QUANTO CUSTA ----------
    st += [CondPageBreak(330), Spacer(1, 20), P("DE ONDE VEM O VALOR", "h2"), P("Por pessoa, viajando em dupla. Comida e transporte local são uma estimativa diária.", "small"), Spacer(1, 8)]
    rows = [["Item", "Econômico", "Intermediário", "Conforto"]] + [[l, *[brl(v[i]) for i in range(3)]] for l, v in crow]
    rows += [["<b>Total por pessoa</b>", *[f"<b>{brl(x)}</b>" for x in tot]], ["Viajando sozinha (quarto inteiro)", *[brl(x) for x in tot1]]]
    st += [tbl(rows, [CW * 0.4] + [CW * 0.2] * 3), Spacer(1, 8)]
    if T.get("costnote"): st.append(P(T["costnote"], "small"))

    # ---------- ANTES DE IR ----------
    st += [PageBreak(), SecHead(F(T["exp"]["guide_img"]), "Antes de ir", "Documentos, seguro e dinheiro"), Spacer(1, 16)]
    st += [P("DOCUMENTOS E ENTRADA", "h2")] + bullets(T["docs"])
    if T.get("ins_quotes"):
        st += [Spacer(1, 6), KeepTogether([P("SEGURO VIAGEM", "h2"), tbl([["Plano", "Cobertura médica", "1 pessoa", "2 pessoas", "Onde"]] + [[f"<b>{a_}</b>", b_, brl(c_), brl(2 * c_), d_] for a_, b_, c_, d_ in T["ins_quotes"]],
                                                                       [CW * 0.3, CW * 0.2, CW * 0.13, CW * 0.13, CW * 0.24]), Spacer(1, 6), P(T.get("ins_note", ""), "small")])]
        st += bullets([x for x in T["insurance"] if "No orçamento" not in x][:2])
    st += [Spacer(1, 6), KeepTogether([P("DINHEIRO", "h2")] + bullets(T["money"]))]
    if T.get("atms"):
        rows = [["Cidade", "Onde sacar ou trocar", "Fica em", "Dica"]]
        for city, lst in T["atms"]:
            for k_, (a_, b_, c_) in enumerate(lst): rows.append([f"<b>{city}</b>" if k_ == 0 else "", f"<b>{a_}</b>", b_, c_])
        st += [CondPageBreak(200), Spacer(1, 6), P("CAIXAS ELETRÔNICOS E CÂMBIO", "h2"), tbl(rows, [CW * 0.14, CW * 0.27, CW * 0.25, CW * 0.34])]
    ck = [("Agora", "Passaporte com 6 meses de validade e alerta de preço das passagens"), ("6 meses antes", "Comprar as passagens internacionais"),
          ("3 meses antes", "Hotéis com cancelamento grátis, voos internos e seguro"), ("1 mês antes", "Passeios que esgotam; carregar Wise ou Nomad"),
          ("1 semana antes", "Formulários de entrada, eSIM e avisar o banco")]
    rows = [[Paragraph('<font name="DejaVu" size="12" color="#F2EBDD">☐</font>', S["cell"]), P(f"<b>{a_}</b>", "cell"), P(b_, "cell")] for a_, b_ in ck]
    t = Table(rows, colWidths=[24, 120, CW - 144]); t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.6, LINE), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    if T["exp"].get("links"):
        rows = [["Para quê", "Site oficial ou confiável", "O que fazer lá"]] + [[f"<b>{a_}</b>", b_, c_] for a_, b_, c_ in T["exp"]["links"]]
        st += [PageBreak(), P("LINKS CONFIÁVEIS", "h2"), P("Todos os sites usados nesta cotação, em um lugar só. Toque no nome para abrir. Comprem sempre no site oficial ou nas plataformas listadas.", "small"), Spacer(1, 8),
               tbl(rows, [CW * 0.26, CW * 0.34, CW * 0.40])]
    st += [CondPageBreak(230), Spacer(1, 10), KeepTogether([P("CHECKLIST", "h2"), t])]
    if T.get("official") and not T["exp"].get("links"): st += [Spacer(1, 10), KeepTogether([P("SITES OFICIAIS", "h2")] + bullets(T["official"]))]
    st += [Spacer(1, 10), P(T.get("endnote", "Preços pesquisados na data da cotação. Os preços mudam e devem ser confirmados na reserva."), "small")]
    doc.build(st)
    return tot
