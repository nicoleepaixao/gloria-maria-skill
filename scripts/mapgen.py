import json, math, functools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, FancyArrowPatch
from matplotlib.collections import PatchCollection
from matplotlib import font_manager as fm

FONT = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-SemiBold.ttf"
FONTR = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Regular.ttf"
fm.fontManager.addfont(FONT); fm.fontManager.addfont(FONTR)

@functools.lru_cache(None)
def load(res="50m"):
    tj = json.load(open(f"/tmp/wa/package/countries-{res}.json"))
    sc, tr = tj["transform"]["scale"], tj["transform"]["translate"]
    arcs = []
    for arc in tj["arcs"]:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)
    def ring(idx):
        out = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(a if not out else a[1:])
        return out
    polys = []
    for g in tj["objects"]["countries"]["geometries"]:
        name = g.get("properties", {}).get("name", "")
        if g["type"] == "Polygon": rings = [g["arcs"]]
        elif g["type"] == "MultiPolygon": rings = g["arcs"]
        else: continue
        for p in rings: polys.append((name, ring(p[0])))
    return polys

def merc(lon, lat):
    lat = max(min(lat, 85), -85)
    return lon, math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))

def make_map(out, stops, colors, bbox=None, res="50m", w_in=7.2, h_in=4.6, legs=None, home=None, highlight=()):
    """stops: list of (label, lon, lat, color_index). legs: list of (i, j, mode) mode in 'air','land'."""
    lons = [s[1] for s in stops]; lats = [s[2] for s in stops]
    if bbox is None:
        pad = max(max(lons) - min(lons), max(lats) - min(lats)) * 0.18 + 1
        bbox = (min(lons) - pad, max(lons) + pad, min(lats) - pad * 0.8, max(lats) + pad * 0.8)
    x0, y0 = merc(bbox[0], bbox[2]); x1, y1 = merc(bbox[1], bbox[3])
    # fit aspect
    ar = w_in / h_in; cw, ch = x1 - x0, y1 - y0
    if cw / ch > ar: d = (cw / ar - ch) / 2; y0 -= d; y1 += d
    else: d = (ch * ar - cw) / 2; x0 -= d; x1 += d
    fig = plt.figure(figsize=(w_in, h_in), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.axis("off")
    fig.patch.set_facecolor("#DCEBF2"); ax.set_facecolor("#DCEBF2")
    patches, hp = [], []
    for name, r in load(res):
        xs = [p[0] for p in r]
        if max(xs) < bbox[0] - 30 or min(xs) > bbox[1] + 30: continue
        pts = [merc(*p) for p in r]
        (hp if name in highlight else patches).append(MPoly(pts, closed=True))
    ax.add_collection(PatchCollection(patches, facecolor="#F4EFE6", edgecolor="#C9BFAE", linewidth=0.45))
    if hp: ax.add_collection(PatchCollection(hp, facecolor="#FBF3DF", edgecolor="#B7A98F", linewidth=0.7))
    P = [merc(s[1], s[2]) for s in stops]
    if legs is None: legs = [(i, i + 1, "land") for i in range(len(stops) - 1)]
    for i, j, mode in legs:
        a, b = P[i], P[j]
        rad = 0.25 if mode == "air" else 0.06
        ls = (0, (3, 2.2)) if mode == "air" else "solid"
        arr = FancyArrowPatch(a, b, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>,head_length=4,head_width=2.4",
                              color="#2B2F3A", lw=1.3 if mode != "air" else 1.0, linestyle=ls, shrinkA=9, shrinkB=9, zorder=4, alpha=.85)
        ax.add_patch(arr)
    seen = {}
    for k, ((lab, lon, lat, ci), (x, y)) in enumerate(zip(stops, P)):
        key = (round(lon, 2), round(lat, 2))
        if key in seen: continue
        seen[key] = 1
        col = colors[ci % len(colors)]
        ax.scatter([x], [y], s=150, color="white", zorder=5, linewidths=0)
        ax.scatter([x], [y], s=85, color=col, zorder=6, linewidths=0)
        ha, dx, dy = "left", (x1 - x0) * 0.014, (y1 - y0) * 0.012
        if isinstance(lab, tuple): lab, pos = lab
        else: pos = "r"
        if pos == "l": ha, dx = "right", -dx
        if pos == "t": ha, dx, dy = "center", 0, (y1 - y0) * 0.04
        if pos == "b": ha, dx, dy = "center", 0, -(y1 - y0) * 0.06
        t = ax.text(x + dx, y + dy, lab, fontsize=8.2, fontfamily="Fira Sans", fontweight="semibold", color="#1B1F2A", ha=ha, va="center", zorder=7)
        import matplotlib.patheffects as pe
        t.set_path_effects([pe.withStroke(linewidth=2.6, foreground="white")])
    if home:
        ax.text(x0 + (x1 - x0) * 0.02, y0 + (y1 - y0) * 0.04, home, fontsize=7, fontfamily="Fira Sans", color="#4B5563", ha="left", va="bottom", zorder=8)
    fig.savefig(out, dpi=300, facecolor=fig.get_facecolor()); plt.close(fig)
