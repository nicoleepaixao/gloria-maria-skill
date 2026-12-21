from reportlab.lib.pagesizes import A4
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Flowable,
                                Table, TableStyle, PageBreak, KeepTogether, NextPageTemplate, CondPageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from urllib.parse import quote
from PIL import Image as PILImage, ImageOps
import os, hashlib

GF = "/usr/share/fonts/truetype/google-fonts/"
FS = GF + "ofl/firasans/FiraSans-"
pdfmetrics.registerFont(TTFont("Sans", "/home/claude/fonts/Manrope_400Regular.ttf"))
pdfmetrics.registerFont(TTFont("Sans-M", "/home/claude/fonts/Manrope_500Medium.ttf"))
pdfmetrics.registerFont(TTFont("Sans-B", "/home/claude/fonts/Manrope_700Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-I", "/home/claude/fonts/Manrope_400Regular.ttf"))
pdfmetrics.registerFont(TTFont("Sans-L", "/home/claude/fonts/Manrope_300Light.ttf"))
pdfmetrics.registerFont(TTFont("Head", "/home/claude/fonts/Manrope_700Bold.ttf"))
pdfmetrics.registerFont(TTFont("Head-M", "/home/claude/fonts/Manrope_600SemiBold.ttf"))
pdfmetrics.registerFont(TTFont("Head-L", "/home/claude/fonts/Manrope_300Light.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans-I", boldItalic="Sans-B")

INK = colors.HexColor("#1B1F2A"); MUTED = colors.HexColor("#6B7280"); SOFT = colors.HexColor("#F5F3EF")
LINE = colors.HexColor("#E6E2DA"); WHITE = colors.white; LINK = "#1D4ED8"
W, H = A4; M = 16 * mm; CW = W - 2 * M
IMG = "/home/claude/img2/"; CACHE = "/tmp/imgcache/"; os.makedirs(CACHE, exist_ok=True)

def tint(c, f):  # mix color with white
    return colors.Color(c.red + (1 - c.red) * f, c.green + (1 - c.green) * f, c.blue + (1 - c.blue) * f)

s = {}
s["h1"] = ParagraphStyle("h1", fontName="Head", fontSize=21, leading=26, textColor=INK, spaceAfter=3)
s["kicker"] = ParagraphStyle("k", fontName="Sans-B", fontSize=8, leading=10, textColor=MUTED, spaceAfter=1)
s["h2"] = ParagraphStyle("h2", fontName="Head", fontSize=12.5, leading=16, textColor=INK, spaceBefore=10, spaceAfter=5)
s["body"] = ParagraphStyle("b", fontName="Sans", fontSize=9.6, leading=14, textColor=INK, spaceAfter=5)
s["lead"] = ParagraphStyle("lead", fontName="Sans-L", fontSize=10.6, leading=15.5, textColor=INK, spaceAfter=6)
s["small"] = ParagraphStyle("sm", fontName="Sans", fontSize=7.8, leading=10.5, textColor=MUTED)
s["cap"] = ParagraphStyle("cap", fontName="Sans-M", fontSize=7.4, leading=9, textColor=MUTED, alignment=TA_LEFT)
s["cell"] = ParagraphStyle("c", fontName="Sans", fontSize=8.5, leading=11.6, textColor=INK)
s["cellb"] = ParagraphStyle("cb", fontName="Sans-B", fontSize=8.5, leading=11.6, textColor=INK)
s["cellw"] = ParagraphStyle("cw", fontName="Sans-B", fontSize=8.2, leading=11, textColor=WHITE)
s["cellm"] = ParagraphStyle("cm", fontName="Sans", fontSize=7.8, leading=10.4, textColor=MUTED)
s["bul"] = ParagraphStyle("bul", parent=s["body"], fontSize=9.2, leading=13.4, leftIndent=11, bulletIndent=1, spaceAfter=3)
s["cardt"] = ParagraphStyle("ct", fontName="Sans-B", fontSize=9.4, leading=12, textColor=INK, spaceAfter=1)

def fx(t): return t.replace("⇄", '<font name="DejaVu">⇄</font>').replace("↔", '<font name="DejaVu">↔</font>')
def P(t, st="body"): return Paragraph(fx(t), s[st] if isinstance(st, str) else st)
def bullets(items, st="bul", color=None):
    bt = f'<font color="{color.hexval()[2:] if False else ""}">•</font>'
    return [Paragraph(fx(i), s[st], bulletText="•") for i in items]
def a(url, text=None): return f'<a href="{url}" color="{LINK}">{text or url.replace("https://","").rstrip("/")}</a>'
def brl(v): return "R$ " + f"{v:,.0f}".replace(",", ".")

def imgpath(name):
    p = name if name.startswith("/") else IMG + name + ".jpg"
    return p if os.path.exists(p) else None

def cropped(name, ratio):
    p = imgpath(name)
    if not p: return None
    key = hashlib.md5(f"{p}{ratio}{os.path.getmtime(p)}".encode()).hexdigest()[:12]
    out = CACHE + key + ".jpg"
    if not os.path.exists(out):
        im = PILImage.open(p).convert("RGB"); w, h = im.size
        if w / h > ratio: nw = int(h * ratio); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else: nh = int(w / ratio); top = max(0, int((h - nh) * 0.4)); im = im.crop((0, top, w, top + nh))
        im.save(out, quality=90)
    return out

def pimg(name, w, h):
    p = cropped(name, w / h)
    return Image(p, width=w, height=h) if p else Spacer(w, h)

class Badge(Flowable):
    def __init__(self, txt, col, d=7.5 * mm, fs=10):
        super().__init__(); self.txt, self.col, self.d, self.fs = txt, col, d, fs; self.width = self.height = d
    def draw(self):
        c = self.canv; c.setFillColor(self.col); c.circle(self.d / 2, self.d / 2, self.d / 2, stroke=0, fill=1)
        c.setFillColor(WHITE); c.setFont("Head", self.fs); c.drawCentredString(self.d / 2, self.d / 2 - self.fs * 0.35, self.txt)

class Rule(Flowable):
    def __init__(self, col, w=14 * mm, h=1.6): super().__init__(); self.col, self.width, self.height = col, w, h + 2
    def draw(self): self.canv.setFillColor(self.col); self.canv.roundRect(0, 0, self.width, self.height - 2, 0.8, stroke=0, fill=1)

def section(kicker, title, col):
    return [Rule(col), Spacer(1, 3), P(kicker.upper(), ParagraphStyle("kk", parent=s["kicker"], textColor=col)), P(title, "h1"), Spacer(1, 2)]

def tbl(data, widths, head=INK, bold_last=False, zebra=True, pad=5):
    rows = []
    for i, r in enumerate(data):
        st = "cellw" if i == 0 else ("cellb" if (bold_last and i == len(data) - 1) else "cell")
        rows.append([x if not isinstance(x, str) else Paragraph(fx(x), s[st]) for x in r])
    t = Table(rows, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), head), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
          ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
          ("LINEBELOW", (0, 1), (-1, -1), 0.5, LINE)]
    if zebra: st += [("BACKGROUND", (0, i), (-1, i), SOFT) for i in range(2, len(data), 2)]
    if bold_last: st += [("BACKGROUND", (0, len(data) - 1), (-1, len(data) - 1), tint(head, 0.85)), ("LINEABOVE", (0, len(data) - 1), (-1, len(data) - 1), 1, head)]
    t.setStyle(TableStyle(st)); return t

def callout(text, color, title=None):
    inner = ([P(f"<b>{title}</b>", ParagraphStyle("ctt", parent=s["cellb"], textColor=color, fontSize=9))] if title else []) + [P(text, "cell")]
    t = Table([[inner]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), tint(color, 0.9)), ("LINEBEFORE", (0, 0), (0, -1), 3, color),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t

def photo_grid(items, h=44 * mm, gap=4):
    n = len(items); w = (CW - gap * (n - 1)) / n
    cells = [[pimg(nm, w, h), Spacer(1, 2), P(c, "cap")] for nm, c in items]
    t = Table([cells], colWidths=[w + gap if i < n - 1 else w for i in range(n)])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t

def mosaic(items, h=78 * mm, gap=4):
    big = CW * 0.62; sw = CW - big - gap; sh = (h - gap - 9) / 2
    (b, bc), (s1, c1), (s2, c2) = items[:3]
    left = [pimg(b, big, h), Spacer(1, 2), P(bc, "cap")]
    right = [pimg(s1, sw, sh - 9), Spacer(1, 2), P(c1, "cap"), Spacer(1, gap), pimg(s2, sw, sh - 9), Spacer(1, 2), P(c2, "cap")]
    t = Table([[left, right]], colWidths=[big + gap, sw])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t

def card_row(cards, gap=5, pad=6):
    """cards: list of (flowables, accent_color or None)"""
    n = len(cards); w = (CW - gap * (n - 1)) / n
    row = []; widths = []
    for i, (fl, col) in enumerate(cards):
        t = Table([[fl]], colWidths=[w])
        st = [("BACKGROUND", (0, 0), (-1, -1), WHITE), ("BOX", (0, 0), (-1, -1), 0.6, LINE),
              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
              ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), pad), ("VALIGN", (0, 0), (-1, -1), "TOP")]
        if col: st.append(("LINEABOVE", (0, 0), (-1, 0), 2.5, col))
        t.setStyle(TableStyle(st)); row.append(t); widths.append(w + (gap if i < n - 1 else 0))
    o = Table([row], colWidths=widths)
    o.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return o

def padded(fl, l=7, r=7):
    t = Table([[fl]], colWidths=None)
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), l), ("RIGHTPADDING", (0, 0), (-1, -1), r),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t

def chip(text, col):
    return f'<font name="Sans-B" size="7.2" color="{col.hexval().replace("0x", "#")}">{text.upper()}</font>'

def hexs(c): return c.hexval().replace("0x", "#")

def infobox(title, items, col):
    rows = [[P(title, ParagraphStyle("ibt", parent=s["cellb"], fontName="Head", fontSize=10, leading=13, textColor=col))]]
    rows += [[Paragraph(fx(i), ParagraphStyle("ib", parent=s["cell"], fontSize=8.8, leading=12.4, leftIndent=9), bulletText="•")] for i in items]
    t = Table(rows, colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), tint(col, 0.93)), ("LINEBEFORE", (0, 0), (0, -1), 3, col),
                           ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
                           ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, -1), (-1, -1), 8)]))
    return t


