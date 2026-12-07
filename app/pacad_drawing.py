# ==========================================================================
# PA CAD - pacad_drawing.py
# Version : 5.7.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Zeichnungsableitung (HLR-Projektion, Projektionsmethode 1),
#           editierbarer Zeichnungszustand (Ansichten, Masse, Texte),
#           Schriftfeld, Export PDF / SVG / PNG / DXF / DWG
# ==========================================================================
import math
import os
import pacad_drawing_x as X
import datetime

from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line

VERSION = "7.6.0"

SHEETS = {"A4": (297.0, 210.0), "A3": (420.0, 297.0), "A2": (594.0, 420.0),
          "A1": (841.0, 594.0), "A0": (1189.0, 841.0)}
for _f in ("A4", "A3", "A2", "A1", "A0"):       # v7.6.0: upright sheets (rack views, PDF pages in portrait format)
    SHEETS[_f + " hoch"] = (SHEETS[_f][1], SHEETS[_f][0])
SCALES = [(50, 1), (20, 1), (10, 1), (5, 1), (2, 1), (1, 1), (1, 2), (1, 5),
          (1, 10), (1, 20), (1, 50), (1, 100)]
# offered in the lists (DIN ISO 5455 plus common in-between values); any other value can be typed
SCALE_LIST = [(50, 1), (20, 1), (10, 1), (5, 1), (4, 1), (2, 1), (1, 1), (1, 1.5), (1, 2), (1, 2.5), (1, 3), (1, 4),
              (1, 5), (1, 7.5), (1, 10), (1, 15), (1, 20), (1, 25), (1, 30), (1, 40), (1, 50), (1, 75), (1, 100),
              (1, 200), (1, 250), (1, 500), (1, 1000)]


def _n(v):
    v = float(v)
    return ("%d" % v) if abs(v - round(v)) < 1e-9 else ("%.4f" % v).rstrip("0").rstrip(".").replace(".", ",")


def fmt_scale(sc):
    """[1, 12.5] -> '1:12,5'"""
    try:
        return "%s:%s" % (_n(sc[0]), _n(sc[1]))
    except Exception:
        return "1:1"


def parse_scale(text):
    """Any scale the user types: '1:7', '1 : 12,5', '3:1', '2,5:1', '1/7', 'M 1:20', '0,25' (factor).
    -> [a, b] (floats) or None."""
    t = str(text or "").strip().upper().replace("M", "").replace(" ", "").replace(",", ".")
    if not t:
        return None
    try:
        for sep in (":", "/"):
            if sep in t:
                a, b = t.split(sep, 1)
                a, b = float(a), float(b)
                break
        else:
            f = float(t)
            if f <= 0:
                return None
            a, b = (f, 1.0) if f >= 1 else (1.0, 1.0 / f)
        if a <= 0 or b <= 0 or not (1e-4 < a / b < 1e4):
            return None
        return [int(a) if abs(a - round(a)) < 1e-9 else a, int(b) if abs(b - round(b)) < 1e-9 else b]
    except Exception:
        return None

# view name -> (N toward viewer, X direction)  first angle (Methode 1)
VIEWS = {
    "Vorderansicht": ((0, -1, 0), (1, 0, 0)),
    "Draufsicht": ((0, 0, 1), (1, 0, 0)),
    "Seitenansicht von links": ((-1, 0, 0), (0, -1, 0)),
    "Isometrie": ((1, -1, 1), (1, 1, 0)),
    # v5.6.0: further directions for freely added views
    "Rückansicht": ((0, 1, 0), (-1, 0, 0)),
    "Untersicht": ((0, 0, -1), (1, 0, 0)),
    "Seitenansicht von rechts": ((1, 0, 0), (0, 1, 0)),
    "Isometrie von links": ((-1, -1, 1), (1, -1, 0)),
    "Isometrie von hinten rechts": ((1, 1, 1), (-1, 1, 0)),
    "Isometrie von hinten links": ((-1, 1, 1), (-1, -1, 0)),
    "Isometrie von unten": ((1, -1, -1), (1, 1, 0)),
}
ORTHO = ["Vorderansicht", "Draufsicht", "Seitenansicht von links"]
CUSTOM = "3D-Blickrichtung"            # view as seen in the 3D window, direction stored in the view (v["dir"])
FREE_KINDS = ["Vorderansicht", "Rückansicht", "Draufsicht", "Untersicht", "Seitenansicht von links",
              "Seitenansicht von rechts", "Isometrie", "Isometrie von links", "Isometrie von hinten rechts",
              "Isometrie von hinten links", "Isometrie von unten"]


def is_iso(kind):
    return kind.startswith("Isometrie") or kind == CUSTOM

LW = {"thick": 0.5, "thin": 0.25, "hidden": 0.25, "center": 0.25,
      "dim": 0.25, "frame": 0.7, "tb": 0.35}
TB_W, TB_H = 180.0, 55.0          # default size (3 rows a 10 mm + Bemerkung 25 mm)
TB_POS = ["unten rechts", "unten links", "oben rechts", "oben links", "frei"]


def tb_cfg(state):
    """Title block layout settings (position, width, Bemerkung height)."""
    c = state.setdefault("tbl", {})
    c.setdefault("pos", "unten rechts")
    c.setdefault("w", 180.0)
    c.setdefault("bem_h", 25.0)
    c["w"] = max(150.0, min(260.0, float(c["w"])))
    c["bem_h"] = max(12.0, min(80.0, float(c["bem_h"])))
    return c


TB_EXT = ".pctb"
_TB = {}
TB_FIELDS = [("massstab", ("MASSSTAB", "MAßSTAB", "MASSTAB", "SCALE")), ("masse", ("GEWICHT", "MASSE", "WEIGHT", "MASS")),
             ("zeichnungsnr", ("ZEICHNUNGSN", "ZEICHN_N", "ZEICHN.N", "ZNR", "DWG_N", "DWGN", "DRAWING_N", "SACHNUMMER", "TEILENUMMER",
                               "PART_NUMBER", "BAUTEILNUMMER", "NUMMER")),
             ("benennung", ("BENENN", "TITEL", "TITLE", "BEZEICHN")), ("werkstoff", ("WERKST", "MATERIAL")),
             ("datum", ("DATUM", "DATE")), ("gezeichnet", ("GEZ", "DRAWN", "ERSTELL", "KONSTR", "AUTOR", "AUTHOR", "BEARB")),
             ("blatt", ("BLATT", "SHEET")), ("toleranz", ("TOLERANZ", "TOLERANCE")), ("oberflaeche", ("OBERFL", "SURFACE")),
             ("bemerkung", ("BEMERK", "COMMENT", "NOTIZ")), ("projekt", ("PROJEKT", "PROJECT"))]


def tb_dir():
    import os
    return os.path.join(os.path.expanduser("~"), ".pa_cad", "schriftfelder")


def tb_templates():
    """names of the title blocks taken from DWG / DXF files (v7.3.0)"""
    import os
    try:
        return sorted(f[:-len(TB_EXT)] for f in os.listdir(tb_dir()) if f.lower().endswith(TB_EXT))
    except OSError:
        return []


def tb_template(name):
    import os
    import json
    p = os.path.join(tb_dir(), name + TB_EXT)
    try:
        key = (p, os.path.getmtime(p))
    except OSError:
        return None
    if key not in _TB:
        try:
            with open(p, encoding="utf-8") as fh:
                _TB[key] = json.load(fh)
        except Exception:
            return None
    return _TB[key]


def tb_save(name, tpl):
    import os
    import json
    os.makedirs(tb_dir(), exist_ok=True)
    safe = "".join(c if c.isalnum() or c in "-_ ." else "_" for c in name).strip() or "Schriftfeld"
    with open(os.path.join(tb_dir(), safe + TB_EXT), "w", encoding="utf-8") as fh:
        json.dump(tpl, fh, ensure_ascii=False)
    return safe


def tb_delete(name):
    import os
    try:
        os.remove(os.path.join(tb_dir(), name + TB_EXT))
    except OSError:
        pass


def tb_mode(state):
    """'std' (built-in), 'none' (the drawing brings its own) or 'tpl' (taken from a DWG)"""
    c = state.setdefault("tbl", {})
    m = c.get("mode", "std")
    if m == "tpl" and tb_template(c.get("tpl", "")) is None:
        m = "std"
    return m if m in ("std", "none", "tpl") else "std"


def tb_field(tag):
    """title block field a DXF attribute tag stands for, or None"""
    t = str(tag or "").upper()
    for key, words in TB_FIELDS:
        if any(w in t for w in words):
            return key
    return None


def tb_candidates(doc, layout):
    """blocks placed on a layout that could be the title block: [(index, name, (x0, y0, x1, y1), texts, guess score)]"""
    lay = doc.layouts.get(layout) if layout and layout in doc.layouts else doc.modelspace()
    lw_layer = {L.dxf.name: L.dxf.get("lineweight", -3) for L in doc.layers}
    out = []
    allb = None
    for i, e in enumerate(lay):
        if e.dxftype() != "INSERT":
            continue
        g = ViewGeom()
        g.thin, g.texts, g.fills = [], [], []
        try:
            _collector(doc, g, [0], lw_layer, True)(e, lambda x, y: (x, y, 1.0, 0.0), 0)
        except Exception:
            continue
        pts = [q for pl in g.visible + g.thin for q in pl]
        if len(pts) < 4:
            continue
        bb = (min(q[0] for q in pts), min(q[1] for q in pts), max(q[0] for q in pts), max(q[1] for q in pts))
        out.append([i, e.dxf.name, bb, len(g.texts), 0.0])
        allb = bb if allb is None else (min(allb[0], bb[0]), min(allb[1], bb[1]), max(allb[2], bb[2]), max(allb[3], bb[3]))
    for c in out:
        x0, y0, x1, y1 = c[2]
        w, h = x1 - x0, y1 - y0
        sc = min(c[3], 30) * 1.0
        if any(k in c[1].upper() for k in ("SCHRIFT", "TITLE", "TITEL", "KOPF", "STAMP")):
            sc += 40
        if 90 <= w <= 300 and 15 <= h <= 150:
            sc += 15
        if allb and abs(x1 - allb[2]) < 0.12 * (allb[2] - allb[0] + 1) and abs(y0 - allb[1]) < 0.15 * (allb[3] - allb[1] + 1):
            sc += 10
        c[4] = sc
    return [tuple(c) for c in out]


def tb_from_plan(doc, layout, index=None, region=None):
    """title block template from a drawing: one placed block (index), a region (w, h) at the lower right corner of the sheet,
    or the whole sheet (both None). -> {"w", "h", "lines": [[pts, thick]], "texts": [[x, y, text, h, ha, rot, tag]]}"""
    lay = doc.layouts.get(layout) if layout and layout in doc.layouts else doc.modelspace()
    lw_layer = {L.dxf.name: L.dxf.get("lineweight", -3) for L in doc.layers}
    g = ViewGeom()
    g.thin, g.texts, g.fills = [], [], []
    add = _collector(doc, g, [0], lw_layer, True)
    ident = lambda x, y: (x, y, 1.0, 0.0)
    for i, e in enumerate(lay):
        if e.dxftype() == "VIEWPORT" or (index is not None and i != index):
            continue
        add(e, ident, 0)
    lines = [(pl, True) for pl in g.visible] + [(pl, False) for pl in g.thin]
    fills = list(g.fills)
    if not lines:
        raise ValueError("Dort wurde keine Geometrie gefunden.")
    x1 = max(q[0] for pl, _k in lines for q in pl)
    y0 = min(q[1] for pl, _k in lines for q in pl)
    if region:
        rx0, ry1 = x1 - region[0] - 1e-6, y0 + region[1] + 1e-6
        lines = [(pl, k) for pl, k in lines if all(rx0 <= q[0] <= x1 + 1e-6 and y0 - 1e-6 <= q[1] <= ry1 for q in pl)]
        g.texts = [t for t in g.texts if rx0 <= t[0] <= x1 and y0 <= t[1] <= ry1]
        fills = [pl for pl in fills if all(rx0 <= q[0] <= x1 + 1e-6 and y0 - 1e-6 <= q[1] <= ry1 for q in pl)]
        if not lines:
            raise ValueError("In diesem Bereich liegt keine Geometrie.")
    x0 = min(q[0] for pl, _k in lines for q in pl)
    y0 = min(q[1] for pl, _k in lines for q in pl)
    x1 = max(q[0] for pl, _k in lines for q in pl)
    y1 = max(q[1] for pl, _k in lines for q in pl)
    tpl = {"w": round(x1 - x0, 4), "h": round(y1 - y0, 4),
           "lines": [[[[round(q[0] - x0, 4), round(q[1] - y0, 4)] for q in pl], bool(k)] for pl, k in lines],
           "texts": [[round(t[0] - x0, 4), round(t[1] - y0, 4), t[2], round(t[3], 3), t[4], t[5], t[6]] for t in g.texts],
           "fills": [[[round(q[0] - x0, 4), round(q[1] - y0, 4)] for q in pl] for pl in fills]}
    if not any(t[6] and tb_field(t[6]) for t in tpl["texts"]):
        tb_guess(tpl)
    return tpl


TB_LABELS = [("werkstoff", "WERKSTOFF", "r"), ("material", "WERKSTOFF", "r"), ("gew", "MASSE", "r"), ("gewicht", "MASSE", "r"), ("masse", "MASSE", "r"),
             ("massstab", "MASSSTAB", "b"), ("maßstab", "MASSSTAB", "b"), ("masstab", "MASSSTAB", "b"), ("benennung", "BENENNUNG", "r"),
             ("bezeichnung", "BENENNUNG", "r"), ("titel", "BENENNUNG", "r"), ("zeichnungsnr", "ZEICHNUNGSNR", "r"), ("zeichnungs-nr", "ZEICHNUNGSNR", "r"),
             ("zeichn.-nr", "ZEICHNUNGSNR", "r"), ("zeichnungsnummer", "ZEICHNUNGSNR", "r"), ("auftrag-nr", "PROJEKT", "r"), ("auftrag", "PROJEKT", "r"),
             ("auftragsnr", "PROJEKT", "r"), ("projekt", "PROJEKT", "r"), ("kommission", "BEMERKUNG", "r"), ("bemerkung", "BEMERKUNG", "r")]
TB_WORDS = ("datum", "name", "gezeichnet", "kontrolliert", "norm", "status", "änderungen", "aenderungen", "anzahl", "geprüft", "blatt", "format")


def tb_guess(tpl):
    """title block without attributes (e.g. from Inventor): find the fields by their labels - 'Werkstoff:', 'Gew.:', 'Massstab:',
    the date and the name behind it. The old entry next to a label becomes the field; where none stands, an empty field is added."""
    import re
    tx = tpl["texts"]
    norm = lambda t: re.sub(r"[\s:.]+$", "", t.strip()).lower()
    lab = {}
    for t in tx:
        n = norm(t[2])
        for word, tag, side in TB_LABELS:
            if n == word:
                lab[id(t)] = (tag, side)
    is_label = lambda t: id(t) in lab or norm(t[2]) in TB_WORDS or not re.search(r"\w", t[2])
    used = set()
    for t in tx:                                    # date and the name of the draughtsman behind it
        if re.fullmatch(r"\d{1,2}\.\d{1,2}\.\d{2,4}", t[2].strip()) and "DATUM" not in used:
            t[6] = "DATUM"
            used.add("DATUM")
            near = [u for u in tx if u is not t and not u[6] and not is_label(u) and abs(u[1] - t[1]) < 1.0 and 0 < u[0] - t[0] < 40]
            if near:
                min(near, key=lambda u: u[0])[6] = "GEZEICHNET"
                used.add("GEZEICHNET")
    add = []
    for t in list(tx):
        if id(t) not in lab or lab[id(t)][0] in used:
            continue
        tag, side = lab[id(t)]
        x, y, h = t[0], t[1], t[3]
        end = x + len(t[2].strip()) * h * 0.72
        row = sorted((u for u in tx if u is not t and abs(u[1] - y) < 0.8 * h and u[0] > x), key=lambda u: u[0])
        val = None
        for u in row:
            if id(u) in lab or norm(u[2]) in TB_WORDS:
                break
            if not re.search(r"\w", u[2]):         # a lone ':' behind the label
                end = max(end, u[0] + u[3] * 0.5)
                continue
            if u[0] - end < 45 and not u[6]:
                val = u
            break
        if val is not None:
            val[6] = tag
        elif side == "b":
            add.append([round(x + 1.0, 3), round(y - 3.3 * h, 3), "", round(h * 1.4, 3), "left", 0.0, tag])
        else:
            add.append([round(end + 1.5, 3), y, "", h, "left", 0.0, tag])
        used.add(tag)
    tx.extend(add)
    return sorted(used)


def tb_origin(state):
    """lower left corner of the template title block on the sheet"""
    tpl = tb_template(tb_cfg(state).get("tpl", ""))
    if tpl is not None and _tb_full(state, tpl):
        W, H = SHEETS[state["fmt"]]
        return (W - tpl["w"]) / 2, (H - tpl["h"]) / 2
    return tb_rect(state)[:2]


def _tb_full(state, tpl):
    W, H = SHEETS[state["fmt"]]
    return tpl["w"] > 0.7 * W and tpl["h"] > 0.6 * H


def _tb_template(sheet, state, tpl, info, scale_txt):
    """draw a title block taken from a DWG; attribute fields are filled from the title block entries of the drawing"""
    import datetime
    c = tb_cfg(state)
    if _tb_full(state, tpl):
        x0, y0 = (sheet.W - tpl["w"]) / 2, (sheet.H - tpl["h"]) / 2
    else:
        x0, y0, _w, _h = tb_rect(state)
    sheet.owner = ("tb", 0)
    for pts, thick in tpl["lines"]:
        sheet.line([(x0 + q[0], y0 + q[1]) for q in pts], "tb" if thick else "thin")
    for pts in tpl.get("fills", []):
        sheet.fills.append(([(x0 + q[0], y0 + q[1]) for q in pts], sheet.owner))
    vals = dict(info)
    vals["massstab"] = scale_txt
    vals.setdefault("datum", "")
    vals["datum"] = vals["datum"] or datetime.date.today().strftime("%d.%m.%Y")
    vals["blatt"] = info.get("blatt", "1/1")
    for x, y, txt, h, ha, rot, tag in tpl["texts"]:
        key = tb_field(tag) if tag else None
        if key is not None:
            txt = str(vals.get(key, "") or "")
        elif not c.get("tpl_texts", True) and not tag:
            continue
        if txt and h >= 0.6:
            sheet.text(x0 + x, y0 + y, txt, h, ha, "bottom", rot)
    sheet.owner = None


def tb_rect(state):
    """(x0, y0, w, h) of the title block on the sheet."""
    c = tb_cfg(state)
    left, right, bottom, top = _frame(state["fmt"])
    w, h = c["w"], 30.0 + c["bem_h"]
    mode = tb_mode(state)
    if mode == "none":
        return right, bottom, 0.0, 0.0
    if mode == "tpl":
        tpl = tb_template(c.get("tpl", ""))
        if _tb_full(state, tpl):
            return right, bottom, 0.0, 0.0
        w, h = tpl["w"], tpl["h"]
    pos = c["pos"]
    if pos == "frei":
        x0 = float(c.get("x", right - w))
        y0 = float(c.get("y", bottom))
        x0 = max(left, min(right - w, x0))
        y0 = max(bottom, min(top - h, y0))
        return x0, y0, w, h
    x0 = left if "links" in pos else right - w
    y0 = top - h if "oben" in pos else bottom
    return x0, y0, w, h


BOM_POS = ["neben Schriftfeld bis Blattrand", "über / unter Schriftfeld", "frei"]
BOM_RH = 6.0                        # row height of the parts list [mm]
BOM_MIN_BESIDE = 120.0              # less room beside the title block (e.g. A4): list goes above / below instead


def bom_cfg(state):
    """Parts list on the sheet: position, width (only 'frei'), row height."""
    c = state.setdefault("boml", {})
    if c.get("pos") not in BOM_POS:
        c["pos"] = BOM_POS[0]
    c["w"] = max(60.0, min(400.0, float(c.get("w", 180.0))))
    return c


def bom_rect(state, nrows):
    """(x0, y0, w, row height, header_at_top) of the parts list with nrows data rows."""
    c = bom_cfg(state)
    left, right, bottom, top = _frame(state["fmt"])
    tx, ty, tw, th = tb_rect(state)
    n = nrows + 1
    low = ty + th / 2 < (bottom + top) / 2          # title block in the lower half of the sheet
    pos = c["pos"]
    if pos == "frei":
        w = min(c["w"], right - left)
        rh = min(BOM_RH, max(3.5, (top - bottom) / n))
        x0 = max(left, min(right - w, float(c.get("x", left))))
        y0 = max(bottom, min(top - n * rh, float(c.get("y", bottom))))
        return x0, y0, w, rh, False
    if pos == BOM_POS[0]:
        lw, rw = tx - left, right - (tx + tw)        # free width left / right of the title block
        if max(lw, rw) >= BOM_MIN_BESIDE:
            x0, w = (left, lw) if lw >= rw else (tx + tw, rw)
            rh = min(BOM_RH, max(3.5, (top - bottom) / n))
            return x0, (ty if low else ty + th - n * rh), w, rh, not low
        # no room beside it (title block as wide as the sheet): fall through to above / below
    room = (top - (ty + th)) if low else (ty - bottom)
    rh = min(BOM_RH, max(3.5, room / n))
    return tx, ((ty + th) if low else (ty - n * rh)), tw, rh, not low


def tb_reserved(state):
    """Height reserved at the bottom / top of the frame for the title block."""
    left, right, bottom, top = _frame(state["fmt"])
    x0, y0, w, h = tb_rect(state)
    low = y0 + h / 2 < (bottom + top) / 2
    res_b, res_t = ((y0 + h) - bottom, 0.0) if low else (0.0, top - y0)
    n = int(state.get("bom_n") or 0)
    if state.get("bom") and n and bom_cfg(state)["pos"] != "frei":     # room for the parts list as well
        bx, by, bw, rh, _t = bom_rect(state, n)
        if low:
            res_b = max(res_b, by + (n + 1) * rh - bottom)
        else:
            res_t = max(res_t, top - by)
        lim = (top - bottom) * 0.65                  # never give the list more than two thirds of the sheet
        res_b, res_t = min(res_b, lim), min(res_t, lim)
    return res_b, res_t


def fmt(v):
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace(".", ",")


# --------------------------------------------------------------------------
# HLR projection (view coordinates = projection plane coordinates, mm)
# --------------------------------------------------------------------------
class ViewGeom:
    def __init__(self):
        self.visible = []
        self.hidden = []
        self.circles = []   # (cx, cy, r, visible)
        self.arcs = []      # (cx, cy, r, visible) - partial arcs, for radius dimensions (v5.6.0)
        self.snaps = []     # (x, y)
        self.bbox = (0, 0, 1, 1)
        self.images = []    # v7.4.3: pictures of a DWG drawing (4 corners ul ur lr ll, file)

    def finish(self):
        xs, ys = [], []
        seen = set()
        for pl in self.visible + self.hidden:
            for x, y in pl:
                xs.append(x)
                ys.append(y)
            for x, y in (pl[0], pl[-1]):
                k = (round(x, 3), round(y, 3))
                if k not in seen:
                    seen.add(k)
                    self.snaps.append((x, y))
        for cx, cy, r, _v in self.circles:
            k = (round(cx, 3), round(cy, 3))
            if k not in seen:
                seen.add(k)
                self.snaps.append((cx, cy))
        if xs:
            self.bbox = (min(xs), min(ys), max(xs), max(ys))

    @property
    def w(self):
        return self.bbox[2] - self.bbox[0]

    @property
    def h(self):
        return self.bbox[3] - self.bbox[1]


def _edges(shape):
    exp = TopExp_Explorer(shape, TopAbs_EDGE)
    while exp.More():
        yield TopoDS.Edge_s(exp.Current())
        exp.Next()


def _collect(comp, target, arcs, visible, defl):
    if comp is None or comp.IsNull():
        return
    BRepLib.BuildCurves3d_s(comp)
    for e in _edges(comp):
        try:
            c = BRepAdaptor_Curve(e)
        except Exception:
            continue
        t = c.GetType()
        f, l = c.FirstParameter(), c.LastParameter()
        if t == GeomAbs_Line:
            p1, p2 = c.Value(f), c.Value(l)
            pts = [(p1.X(), p1.Y()), (p2.X(), p2.Y())]
        else:
            d = GCPnts_QuasiUniformDeflection(c, defl)
            if not d.IsDone() or d.NbPoints() < 2:
                continue
            pts = [(d.Value(i).X(), d.Value(i).Y()) for i in range(1, d.NbPoints() + 1)]
        target.append(pts)
        if t == GeomAbs_Circle:
            ci = c.Circle()
            if abs(abs(ci.Axis().Direction().Z()) - 1.0) < 1e-6:
                key = (round(ci.Location().X(), 3), round(ci.Location().Y(), 3),
                       round(ci.Radius(), 3))
                arcs.setdefault(key, [0.0, visible])
                arcs[key][0] += abs(l - f)
                arcs[key][1] = arcs[key][1] or visible


_CACHE = {}


def project(shape, view, hidden=True, defl=0.05, dirs=None):
    """Hidden line view. One HLR run per body and direction - visible and hidden lines are kept,
    so that switching hidden lines on / off does not compute again (v5.6.0).
    dirs = (N, X) for a free direction (view as seen in 3D)."""
    if dirs is not None:
        N, X = tuple(float(v) for v in dirs[0]), tuple(float(v) for v in dirs[1])
        dkey = (tuple(round(v, 6) for v in N), tuple(round(v, 6) for v in X))
    else:
        N, X = VIEWS[view]
        dkey = view
    iso = is_iso(view)
    key = (id(shape), dkey, bool(hidden) and not iso)
    if key in _CACHE and _CACHE[key][0] is shape:
        return _CACHE[key][1]
    rkey = (id(shape), dkey)
    raw = _RAW.get(rkey)
    if raw is None or raw[0] is not shape:
        algo = HLRBRep_Algo()
        algo.Add(shape.wrapped)
        ax = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*N), gp_Dir(*X))
        algo.Projector(HLRAlgo_Projector(ax))
        algo.Update()
        algo.Hide()
        h = HLRBRep_HLRToShape(algo)
        vis, hid, arcs_v, arcs_h = [], [], {}, {}
        _collect(h.VCompound(), vis, arcs_v, True, defl)
        _collect(h.OutLineVCompound(), vis, arcs_v, True, defl)
        if not iso:
            _collect(h.HCompound(), hid, arcs_h, False, defl)
            _collect(h.OutLineHCompound(), hid, arcs_h, False, defl)
        if len(_RAW) > 16:
            _RAW.clear()
        raw = (shape, vis, hid, arcs_v, arcs_h)
        _RAW[rkey] = raw
    _sh, vis, hid, arcs_v, arcs_h = raw
    g = ViewGeom()
    g.visible = vis
    arcs = {k: list(v) for k, v in arcs_v.items()}
    if hidden and not iso:
        g.hidden = hid
        for k, v in arcs_h.items():
            if k in arcs:
                arcs[k][0] += v[0]
            else:
                arcs[k] = list(v)
    for (cx, cy, r), (ang, vi) in arcs.items():
        if ang >= 2 * math.pi - 1e-3 and r > 0.4:
            g.circles.append((cx, cy, r, vi))
        elif r > 0.4 and ang > 0.2:
            g.arcs.append((cx, cy, r, vi))
    g.finish()
    if len(_CACHE) > 32:
        _CACHE.clear()
    _CACHE[key] = (shape, g)
    return g


_RAW = {}


# --------------------------------------------------------------------------
# Section view (cut + hatch)
# --------------------------------------------------------------------------
SECTION = "Schnitt A-A"
SEC_MODES = {"parallel zur Vorderansicht": "Y", "parallel zur Seitenansicht": "X"}
_SEC = {}


def section_pos(shape, sec):
    bb = shape.BoundingBox()
    pct = float(sec.get("pct", 50)) / 100.0
    if sec.get("mode", "Y") == "Y":
        return bb.ymin + (bb.ymax - bb.ymin) * pct
    return bb.xmin + (bb.xmax - bb.xmin) * pct


def section_geom(shape, sec, spacing):
    import cadquery as cq
    mode = sec.get("mode", "Y")
    key = (mode, round(float(sec.get("pct", 50)), 3), round(spacing, 4))
    hit = _SEC.get(id(shape))
    if hit and hit[0] is shape and key in hit[1]:
        return hit[1][key]
    bb = shape.BoundingBox()
    c0 = section_pos(shape, sec)
    m = 10.0
    if mode == "Y":
        box = cq.Solid.makeBox(bb.xlen + 2 * m, (bb.ymax - c0) + m, bb.zlen + 2 * m,
                               cq.Vector(bb.xmin - m, c0, bb.zmin - m))
        view = "Vorderansicht"
        to3 = lambda u, v: cq.Vector(u, c0, v)
        to2 = lambda p: (p.x, p.z)
        axis = 1
    else:
        box = cq.Solid.makeBox((bb.xmax - c0) + m, bb.ylen + 2 * m, bb.zlen + 2 * m,
                               cq.Vector(c0, bb.ymin - m, bb.zmin - m))
        view = "Seitenansicht von links"
        to3 = lambda u, v: cq.Vector(c0, -u, v)
        to2 = lambda p: (-p.y, p.z)
        axis = 0
    solids = shape.Solids() or [shape]
    cuts = []
    for sol in solids:
        try:
            c = sol.intersect(box)
            if c.Volume() > 1e-6:
                cuts.append(c)
        except Exception:
            continue
    if not cuts:
        raise ValueError("Schnittebene trifft das Bauteil nicht")
    comp = cuts[0] if len(cuts) == 1 else cq.Compound.makeCompound(cuts)
    base = project(comp, view, False)
    g = ViewGeom()
    g.visible = list(base.visible)
    g.circles = list(base.circles)
    g.hatch = []
    g._keep = comp
    for i, c in enumerate(cuts):
        sgn = 1 if i % 2 == 0 else -1
        for f in c.Faces():
            if f.geomType() != "PLANE":
                continue
            ce = f.Center()
            n = f.normalAt(ce)
            if abs(abs((n.x, n.y, n.z)[axis]) - 1.0) > 1e-6 or abs((ce.x, ce.y, ce.z)[axis] - c0) > 1e-4:
                continue
            pts = [to2(v.Center()) for v in f.Vertices()] or [to2(ce)]
            fb = f.BoundingBox()
            cor = [to2(cq.Vector(x, y, z)) for x in (fb.xmin, fb.xmax) for y in (fb.ymin, fb.ymax) for z in (fb.zmin, fb.zmax)]
            u1, u2 = min(p[0] for p in cor), max(p[0] for p in cor)
            v1, v2 = min(p[1] for p in cor), max(p[1] for p in cor)
            step = spacing * 1.41421356
            edges = []
            lo, hi = (u1 - v2, u2 - v1) if sgn > 0 else (u1 + v1, u2 + v2)
            k = math.floor(lo / step) * step
            while k <= hi:
                if sgn > 0:      # u - v = k
                    a, b = (v1 + k, v1), (v2 + k, v2)
                else:            # u + v = k
                    a, b = (k - v1, v1), (k - v2, v2)
                edges.append(cq.Edge.makeLine(to3(*a), to3(*b)))
                k += step
            if not edges:
                continue
            try:
                res = f.intersect(cq.Compound.makeCompound(edges))
                for e in res.Edges():
                    g.hatch.append([to2(e.startPoint()), to2(e.endPoint())])
            except Exception:
                continue
    g.finish()
    if not hit or hit[0] is not shape:
        _SEC.clear()
        _SEC[id(shape)] = (shape, {})
    _SEC[id(shape)][1][key] = g
    return g


DETAIL = "Detail"
DETAIL_LETTERS = "ZYXWVUTSRQPONMLKJIHGFEDCBA"


def _clip_seg(p, q, cx, cy, r):
    """part of segment p-q inside the circle -> (t0, t1) or None"""
    dx, dy = q[0] - p[0], q[1] - p[1]
    fx, fy = p[0] - cx, p[1] - cy
    a = dx * dx + dy * dy
    if a < 1e-18:
        return (0.0, 1.0) if fx * fx + fy * fy <= r * r else None
    b = 2 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - r * r
    disc = b * b - 4 * a * c
    if disc <= 0:
        return None
    sq = math.sqrt(disc)
    t0, t1 = max(0.0, (-b - sq) / (2 * a)), min(1.0, (-b + sq) / (2 * a))
    return (t0, t1) if t1 > t0 else None


def _clip_polys(polys, cx, cy, r):
    out = []
    for pl in polys:
        cur = []
        for p, q in zip(pl[:-1], pl[1:]):
            iv = _clip_seg(p, q, cx, cy, r)
            if iv is None:
                if len(cur) > 1:
                    out.append(cur)
                cur = []
                continue
            a = (p[0] + (q[0] - p[0]) * iv[0], p[1] + (q[1] - p[1]) * iv[0])
            b = (p[0] + (q[0] - p[0]) * iv[1], p[1] + (q[1] - p[1]) * iv[1])
            if cur and math.hypot(cur[-1][0] - a[0], cur[-1][1] - a[1]) < 1e-9:
                cur.append(b)
            else:
                if len(cur) > 1:
                    out.append(cur)
                cur = [a, b]
            if iv[1] < 1.0 - 1e-12:
                out.append(cur)
                cur = []
        if len(cur) > 1:
            out.append(cur)
    return out


def detail_geom(shape, state, v):
    """Detail view (Inventor Detailansicht): circular cut-out of the parent view, own scale."""
    par = next((x for x in state.get("views", []) if x["id"] == v.get("parent")), None)
    if par is None or par["kind"] == DETAIL or is_iso(par["kind"]):
        raise ValueError("Ausgangsansicht fehlt")
    pg = view_geom(shape, state, par["kind"], view_scale(state, par), par)
    cx, cy = v["c"]
    r = v["r"]
    g = ViewGeom()
    g.visible = _clip_polys(pg.visible, cx, cy, r)
    g.hidden = _clip_polys(pg.hidden, cx, cy, r)
    g.circles = [c for c in pg.circles if math.hypot(c[0] - cx, c[1] - cy) + c[2] <= r * 1.0001]
    if getattr(pg, "hatch", None):
        g.hatch = _clip_polys(pg.hatch, cx, cy, r)
    g.finish()
    g.bbox = (cx - r, cy - r, cx + r, cy + r)
    return g


def next_detail_letter(state):
    used = {v.get("letter") for v in state.get("views", []) if v["kind"] == DETAIL}
    return next((c for c in DETAIL_LETTERS if c not in used), "Z")


def _circle_pts(cx, cy, r, n=72):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


SHAPE_HOOK = None        # v5.7.0: set by the assembly window - body without the components hidden in one view


MODEL_LOADER = None      # v7.1.0: fn(path) -> body; views with "model" show a file instead of the open part
_MODELS = {}


def model_shape(path):
    """body of a model file placed on the drawing (cached by path and file time)"""
    import os
    try:
        key = (path, os.path.getmtime(path))
    except OSError:
        raise ValueError("Modelldatei fehlt: %s" % path)
    if key not in _MODELS:
        if MODEL_LOADER is None:
            raise ValueError("Modelle aus Dateien sind hier nicht verfügbar")
        for k in [k for k in _MODELS if k[0] == path]:
            del _MODELS[k]
        _MODELS[key] = MODEL_LOADER(path)
    return _MODELS[key]


def shape_for(shape, v):
    if v is not None and v.get("model"):
        return model_shape(v["model"])
    if shape is None:
        raise ValueError("kein Modell")
    if v is not None and v.get("hide") and SHAPE_HOOK is not None:
        try:
            return SHAPE_HOOK(tuple(sorted(v["hide"]))) or shape
        except Exception:
            return shape
    return shape


PLAN_LOADER = None       # v7.2.0: fn(path) -> ezdxf document; views with "dwg" show a DWG / DXF drawing
_PLANS = {}
PLAN_MAX = 120000        # polylines; larger plans stay in the plan viewer


def _collector(doc, g, count, lw_layer, tags=False):
    """fn(entity, transform, depth): adds the lines and texts of a DXF entity to g (blocks and dimensions resolved)"""
    from ezdxf import path as EP

    def add(e, tf, depth):
        t = e.dxftype()
        if t in ("INSERT", "DIMENSION", "LEADER", "MLEADER", "MULTILEADER") and depth < 6:
            try:
                for sub_ in e.virtual_entities():
                    add(sub_, tf, depth + 1)
            except Exception:
                pass
            if t == "INSERT":
                for at in getattr(e, "attribs", []):
                    add(at, tf, depth + 1)
            return
        if t in ("TEXT", "MTEXT", "ATTRIB"):
            try:
                if t == "MTEXT":
                    txt, p, h, rot = e.plain_text().replace("\n", " "), e.dxf.insert, e.dxf.char_height, e.get_rotation() if hasattr(e, "get_rotation") else 0.0
                    ha = {1: "left", 2: "center", 3: "right"}.get((e.dxf.get("attachment_point", 1) - 1) % 3 + 1, "left")
                    yoff = -h if e.dxf.get("attachment_point", 1) <= 3 else (-h / 2 if e.dxf.get("attachment_point", 1) <= 6 else 0.0)
                else:
                    txt, h, rot = e.dxf.text, e.dxf.height, e.dxf.get("rotation", 0.0)
                    hal = e.dxf.get("halign", 0)
                    p = e.dxf.insert if (hal == 0 and e.dxf.get("valign", 0) == 0) or not e.dxf.hasattr("align_point") else e.dxf.align_point
                    ha = {1: "center", 2: "right", 4: "center"}.get(hal, "left")
                    yoff = 0.0
                if txt.strip():
                    if t == "MTEXT" and e.dxf.hasattr("text_direction"):     # v7.4.3: turned texts
                        td = e.dxf.text_direction
                        rot = math.degrees(math.atan2(td[1], td[0]))
                    if yoff and abs(rot) > 1e-6:
                        rr = math.radians(rot)
                        x, y, k_, r_ = tf(p[0] - math.sin(rr) * yoff, p[1] + math.cos(rr) * yoff)
                    else:
                        x, y, k_, r_ = tf(p[0], p[1] + yoff)
                    g.texts.append((x, y, txt.strip(), h * k_, ha, rot) + (((e.dxf.get("tag", "") if t == "ATTRIB" else ""),) if tags else ()))
            except Exception:
                pass
            return
        if t == "IMAGE":                             # v7.4.3: pictures (shaded views, logos)
            try:
                idf = e.image_def
                fn = idf.dxf.filename
                p0, u, v = e.dxf.insert, e.dxf.u_pixel, e.dxf.v_pixel
                w, h = e.dxf.image_size[0], e.dxf.image_size[1]
                cs = [(p0[0] + v[0] * h, p0[1] + v[1] * h), (p0[0] + u[0] * w + v[0] * h, p0[1] + u[1] * w + v[1] * h),
                      (p0[0] + u[0] * w, p0[1] + u[1] * w), (p0[0], p0[1])]
                if not hasattr(g, "images"):
                    g.images = []
                g.images.append(([tf(x, y)[:2] for x, y in cs], fn))
                count[0] += 1
            except Exception:
                pass
            return
        if t in ("SOLID", "TRACE", "3DFACE"):        # v7.4.3: filled areas (black bars, arrow heads) stay filled
            try:
                q = [e.dxf.vtx0, e.dxf.vtx1, e.dxf.get("vtx3", e.dxf.vtx2), e.dxf.vtx2] if t != "3DFACE" else \
                    [e.dxf.vtx0, e.dxf.vtx1, e.dxf.vtx2, e.dxf.get("vtx3", e.dxf.vtx2)]
                poly = []
                for v_ in q:
                    pt = tf(v_.x, v_.y)[:2]
                    if not poly or abs(pt[0] - poly[-1][0]) + abs(pt[1] - poly[-1][1]) > 1e-9:
                        poly.append(pt)
                if len(poly) >= 3:
                    if t == "3DFACE":
                        (g.thin).append(poly + [poly[0]])
                    else:
                        g.fills.append(poly)
                    count[0] += 1
            except Exception:
                pass
            return
        if t == "HATCH":
            try:
                if e.dxf.get("solid_fill", 0):
                    from ezdxf.path import from_hatch
                    for pth in from_hatch(e):
                        poly = [tf(q.x, q.y)[:2] for q in pth.flattening(0.05, segments=6)]
                        if len(poly) >= 3:
                            g.fills.append(poly)
                            count[0] += 1
            except Exception:
                pass
            return
        if t in ("VIEWPORT", "IMAGE", "POINT", "WIPEOUT", "ACAD_PROXY_ENTITY", "OLE2FRAME"):
            return
        try:
            pth = EP.make_path(e)
            pts = [(q.x, q.y) for q in pth.flattening(0.05, segments=6)]
        except Exception:
            return
        if len(pts) < 2:
            return
        pts = [tf(x, y)[:2] for x, y in pts]
        lw = e.dxf.get("lineweight", -1)
        if lw in (-1, -2):
            lw = lw_layer.get(e.dxf.get("layer", "0"), -3)
        (g.visible if lw >= 35 else g.thin).append(pts)
        count[0] += 1
        if count[0] > PLAN_MAX:
            raise ValueError("Die Zeichnung ist für den Zeichnungseditor zu groß (über %d Linien). Sie bleibt im Plan-Betrachter; "
                             "ein einzelnes Blatt oder ein Ausschnitt lässt sich dort als PDF speichern." % PLAN_MAX)
    return add


def plan_is_sheet(g):
    """True if the geometry of a model space is a whole drawing sheet: proportions of a paper format and a frame
    line along all four sides (drawings that were drawn with frame and title block in the model space)"""
    try:
        w, h = g.w, g.h
        if w <= 0 or h <= 0 or abs(max(w, h) / min(w, h) - 2 ** 0.5) > 0.09:
            return False
        x0, y0, x1, y1 = g.bbox
        tol = 0.004 * max(w, h)
        cov = [0.0, 0.0, 0.0, 0.0]
        for pl in g.visible + g.thin:
            for (ax, ay), (bx, by) in zip(pl, pl[1:]):
                if abs(ay - by) < tol:
                    if abs(ay - y0) < tol:
                        cov[0] += abs(bx - ax)
                    elif abs(ay - y1) < tol:
                        cov[1] += abs(bx - ax)
                if abs(ax - bx) < tol:
                    if abs(ax - x0) < tol:
                        cov[2] += abs(by - ay)
                    elif abs(ax - x1) < tol:
                        cov[3] += abs(by - ay)
        ok = [cov[0] >= 0.9 * w, cov[1] >= 0.9 * w, cov[2] >= 0.9 * h, cov[3] >= 0.9 * h]
        return sum(ok) >= 3                         # one side may be open (a stamp or a band stands there)
    except Exception:
        return False


def plan_sheet_fit(g):
    """paper format and standard scale that a whole-sheet drawing fills best -> (format, (n, d)) or None"""
    best = None
    for f_ in ("A4", "A3", "A2", "A1", "A0"):
        W, H = SHEETS[f_]
        for n_, d_ in SCALE_LIST:
            k = n_ / d_
            if g.w * k <= W + 0.5 and g.h * k <= H + 0.5:
                fill = min(g.w * k / W, g.h * k / H)
                if best is None or fill > best[0] + 0.02:
                    best = (fill, f_, (n_, d_))
                break
    return (best[1], best[2]) if best and best[0] >= 0.8 else None


def plan_layouts(doc):
    """[(name, number of entities)] - Model first"""
    out = [("Model", len(doc.modelspace()))]
    for l in doc.layouts:
        if l.name != "Model":
            out.append((l.name, len(l)))
    return out


def plan_geom(path, layout=None):
    """lines and texts of one layout of a DWG / DXF as a view (blocks and dimensions resolved, model space seen through viewports)"""
    import os
    from ezdxf import path as EP
    try:
        key = (path, os.path.getmtime(path), layout)
    except OSError:
        raise ValueError("Datei fehlt: %s" % path)
    if key in _PLANS:
        return _PLANS[key]
    if PLAN_LOADER is None:
        raise ValueError("DWG-Zeichnungen sind hier nicht verfügbar")
    doc = PLAN_LOADER(path)
    lay = doc.layouts.get(layout) if layout and layout in doc.layouts else doc.modelspace()
    g = ViewGeom()
    g.thin, g.texts, g.fills = [], [], []
    lw_layer = {}
    for L in doc.layers:
        lw_layer[L.dxf.name] = L.dxf.get("lineweight", -3)
    count = [0]
    add = _collector(doc, g, count, lw_layer)
    ident = lambda x, y: (x, y, 1.0, 0.0)
    for e in lay:
        if e.dxftype() == "VIEWPORT":
            try:
                if e.dxf.get("id", 2) == 1 or e.dxf.get("status", 1) == 0:
                    continue
                k_ = e.dxf.height / e.dxf.view_height
                cx, cy = e.dxf.center.x, e.dxf.center.y
                vx, vy = e.dxf.view_center_point.x, e.dxf.view_center_point.y
                hw, hh = e.dxf.width / 2, e.dxf.height / 2
                tfv = lambda x, y, k_=k_, cx=cx, cy=cy, vx=vx, vy=vy: (cx + (x - vx) * k_, cy + (y - vy) * k_, k_, 0.0)
                n0, m0, t0, f0 = len(g.visible), len(g.thin), len(g.texts), len(g.fills)
                for m_ in doc.modelspace():
                    add(m_, tfv, 0)
                ins = lambda q: cx - hw - 1e-6 <= q[0] <= cx + hw + 1e-6 and cy - hh - 1e-6 <= q[1] <= cy + hh + 1e-6
                g.visible[n0:] = [pl for pl in g.visible[n0:] if all(ins(q) for q in pl)]
                g.thin[m0:] = [pl for pl in g.thin[m0:] if all(ins(q) for q in pl)]
                g.texts[t0:] = [x for x in g.texts[t0:] if ins(x)]
                g.fills[f0:] = [pl for pl in g.fills[f0:] if all(ins(q) for q in pl)]
            except ValueError:
                raise
            except Exception:
                pass
            continue
        add(e, ident, 0)
    if not g.visible and not g.thin and not g.fills:
        raise ValueError("Dieses Blatt der Zeichnung enthält keine Linien.")
    xs = [x for pl in g.visible + g.thin + g.fills for x, _y in pl]
    ys = [y for pl in g.visible + g.thin + g.fills for _x, y in pl]
    g.bbox = (min(xs), min(ys), max(xs), max(ys))
    seen = set()
    for pl in g.visible + g.thin:
        for x, y in (pl if len(pl) <= 12 else (pl[0], pl[-1])):      # corners of polylines too; curves only at their ends
            k2 = (round(x, 3), round(y, 3))
            if k2 not in seen and len(seen) < 60000:
                seen.add(k2)
                g.snaps.append((x, y))
    if len(_PLANS) > 6:
        _PLANS.clear()
    _PLANS[key] = g
    return g


STAMP = "stempel:"                  # v7.4.4: pictures that come with the program (AV stamps) - stored by name, not by path


def img_path(fn):
    """file of a picture on the sheet: stamps lie in the folder 'stempel' beside the program"""
    fn = str(fn or "")
    if fn.startswith(STAMP):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "stempel", fn[len(STAMP):])
    return fn


def stamp_list():
    """[(number, name, base name without colour)] of the AV stamps"""
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stempel")
    out = []
    try:
        for f in sorted(os.listdir(d)):
            if f.endswith("_Schwarz.png"):
                b = f[:-len("_Schwarz.png")]
                nr, _sep, nm = b.partition("_")
                out.append((nr, nm.replace("_", " "), b))
    except Exception:
        pass
    return out


def stamp_anno(base, colour, cx, cy, size, rot=0):
    """anno of a stamp: middle (cx, cy) on the sheet in mm, edge length size, turned by rot (steps of 90)"""
    h = size / 2.0
    cs = [(-h, h), (h, h), (h, -h), (-h, -h)]                    # upper left, upper right, lower right, lower left
    cs = [rot_pt(q, rot) for q in cs]
    return {"t": "img", "pts": [[cx + q[0], cy + q[1]] for q in cs], "file": "%s%s_%s.png" % (STAMP, base, colour),
            "stamp": base, "col": colour, "size": float(size), "rot": float(rot) % 360.0}


_ROT = {}


def rot_pt(p, deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c)


def rotate_geom(g, deg):
    """v7.4.4: the geometry of a view turned in the sheet plane (deg, counter-clockwise) - works for every kind of view"""
    key = (id(g), round(float(deg), 4))
    hit = _ROT.get(key)
    if hit is not None and hit[0] is g:
        return hit[1]
    R = lambda p: rot_pt(p, deg)
    n = ViewGeom()
    for k_, val in g.__dict__.items():
        if k_ not in ("visible", "hidden", "circles", "arcs", "snaps", "bbox", "images", "thin", "texts", "fills", "hatch"):
            setattr(n, k_, val)
    xs, ys = [], []

    def polys(lst):
        out = []
        for pl in lst:
            q = [R(pt) for pt in pl]
            out.append(q)
            xs.extend(x for x, _y in q)
            ys.extend(y for _x, y in q)
        return out
    n.visible, n.hidden = polys(g.visible), polys(g.hidden)
    for nm in ("thin", "fills", "hatch"):
        if hasattr(g, nm):
            setattr(n, nm, polys(getattr(g, nm) or []))
    for nm in ("circles", "arcs"):
        lst = []
        for c in getattr(g, nm):
            q = R(c)
            lst.append((q[0], q[1]) + tuple(c[2:]))
            if nm == "circles":
                xs.extend((q[0] - c[2], q[0] + c[2]))
                ys.extend((q[1] - c[2], q[1] + c[2]))
        setattr(n, nm, lst)
    if hasattr(g, "texts"):
        n.texts = []
        for t in g.texts:
            q = R(t)
            n.texts.append((q[0], q[1], t[2], t[3], t[4], (t[5] or 0.0) + deg) + tuple(t[6:]))
            xs.append(q[0])
            ys.append(q[1])
    n.images = []
    for cs, fn in getattr(g, "images", []):
        q = [R(c) for c in cs]
        n.images.append((q, fn))
        xs.extend(x for x, _y in q)
        ys.extend(y for _x, y in q)
    seen = set()
    for pl in n.visible + n.hidden + list(getattr(n, "thin", [])):
        for x, y in (pl[0], pl[-1]):
            kk = (round(x, 3), round(y, 3))
            if kk not in seen:
                seen.add(kk)
                n.snaps.append((x, y))
    for c in n.circles:
        kk = (round(c[0], 3), round(c[1], 3))
        if kk not in seen:
            seen.add(kk)
            n.snaps.append((c[0], c[1]))
    if xs:
        n.bbox = (min(xs), min(ys), max(xs), max(ys))
    else:
        b = [R((g.bbox[i], g.bbox[j])) for i in (0, 2) for j in (1, 3)]
        n.bbox = (min(q[0] for q in b), min(q[1] for q in b), max(q[0] for q in b), max(q[1] for q in b))
    if len(_ROT) > 24:
        _ROT.clear()
    _ROT[key] = (g, n)
    return n


def rotate_view(state, sheet, vid, deg):
    """v7.4.4: turn a view on the sheet by deg (counter-clockwise), about its middle. Dimensions, texts, balloons and
    detail views of the view turn with it. -> None or the reason why not"""
    v = next((x for x in state["views"] if x["id"] == vid), None)
    if v is None or vid not in sheet.views or abs(deg) < 1e-9:
        return None
    if v["kind"] == DETAIL:
        return "Eine Detailansicht dreht sich mit ihrer Ausgangsansicht - bitte die Ausgangsansicht drehen."
    if v.get("bo") or v.get("brk") or v.get("crop"):
        return "Die Ansicht hat einen Ausbruch, eine Unterbrechung oder einen Zuschnitt. Bitte erst entfernen (Doppelklick auf die Ansicht), dann drehen."
    _v, s, g = sheet.views[vid]
    cx, cy = (g.bbox[0] + g.bbox[2]) / 2.0, (g.bbox[1] + g.bbox[3]) / 2.0
    mid = (v["ox"] + cx * s, v["oy"] + cy * s)
    kids = [x["id"] for x in state["views"] if x["kind"] == DETAIL and x.get("parent") == vid]
    right = abs((deg / 90.0) - round(deg / 90.0)) < 1e-9
    odd = right and int(round(deg / 90.0)) % 2 == 1
    for a in state["annos"]:
        if a.get("v") != vid and a.get("v") not in kids:
            continue
        for k_ in ("p", "p1", "p2", "p3", "pos", "c", "q"):
            if isinstance(a.get(k_), (list, tuple)) and len(a[k_]) == 2 and all(isinstance(c, (int, float)) for c in a[k_]):
                a[k_] = list(rot_pt(a[k_], deg))
        if "pts" in a:
            a["pts"] = [list(rot_pt(q, deg)) for q in a["pts"]]
        if "x" in a and "y" in a and isinstance(a["x"], (int, float)):
            a["x"], a["y"] = rot_pt((a["x"], a["y"]), deg)
        if a["t"] == "dim" and a.get("mode") in ("h", "v"):
            if odd:
                a["mode"] = "v" if a["mode"] == "h" else "h"
            elif not right:
                a["mode"] = "a"
    for x in state["views"]:
        if x["id"] in kids and x.get("c"):
            x["c"] = list(rot_pt(x["c"], deg))
    v["rot"] = (float(v.get("rot", 0.0)) + deg) % 360.0
    if abs(v["rot"]) < 1e-9:
        v.pop("rot")
    nc = rot_pt((cx, cy), deg)
    v["ox"], v["oy"] = mid[0] - nc[0] * s, mid[1] - nc[1] * s
    v["free"] = True
    return None


def view_geom(shape, state, kind, scale=None, v=None):
    g = _view_geom0(shape, state, kind, scale, v)
    if v is not None and v.get("rot") and kind != DETAIL:        # a detail view is cut from the turned parent
        g = rotate_geom(g, float(v["rot"]))
    return g


def _view_geom0(shape, state, kind, scale=None, v=None):
    if v is not None and v.get("dwg"):
        return plan_geom(v["dwg"], v.get("layout"))
    shape = shape_for(shape, v)
    if kind == DETAIL:
        return detail_geom(shape, state, v)
    if kind == SECTION:
        return section_geom(shape, state.get("section") or {}, 2.5 / (scale or scale_of(state)))
    if kind == X.SECTION2 and v is not None and v.get("cut"):       # v7.5.0: section with a cutting line drawn in a view
        return X.section_plane_geom(shape, v["cut"], 2.5 / (scale or scale_of(state)))
    hid = state.get("hidden", True)
    if v is not None and v.get("hidden") is not None:        # v5.6.0: hidden lines per view
        hid = bool(v["hidden"])
    if kind == CUSTOM:
        return project(shape, kind, False, dirs=v["dir"])
    return project(shape, kind, hid)


# --------------------------------------------------------------------------
# Drawing state
# --------------------------------------------------------------------------
def new_state():
    return {"fmt": "A3", "scale": "auto", "hidden": True, "center": True,
            "want": list(ORTHO) + ["Isometrie"], "auto_dims": True,
            "views": [], "annos": [], "tb": {}, "bom": False,
            "section": {"on": False, "mode": "Y", "pct": 50},
            "tbl": {"pos": "unten rechts", "w": 180.0, "bem_h": 25.0}}


def scale_of(state):
    s = state.get("scale_used") or [1, 1]
    return s[0] / s[1]


def view_scale(state, v):
    if v.get("s"):
        return v["s"][0] / v["s"][1]
    return scale_of(state)


def _frame(fmt_name):
    W, H = SHEETS[fmt_name]
    return 20.0, W - 10.0, 10.0, H - 10.0


def auto_layout(shape, state):
    """(Re)compute scale, view positions and automatic dimensions.
    Manual annotations (without flag 'auto') are kept."""
    if shape is None:                # v7.1.0: drawing without an open model - sheet scale only, views keep their place
        sc = state.get("scale", "auto")
        state["scale_used"] = [1, 1] if sc == "auto" else list(sc)
        state["manual"] = True
        state["views"] = [v for v in state.get("views", []) if v.get("model")]
        ids = {v["id"] for v in state["views"]}
        state["annos"] = [a for a in state.get("annos", []) if not a.get("auto") and (a.get("v") is None or a.get("v") in ids)]
        return state
    want = state.get("want") or ([] if state.get("manual") else list(ORTHO))     # manual: added sheets start empty
    dims = state.get("auto_dims", True)
    hidden = state.get("hidden", True)
    left, right, bottom, top = _frame(state["fmt"])
    geo = {v: project(shape, v, hidden) for v in want if v in ORTHO}
    fv, tv, sv = (geo.get(k) for k in ORTHO)
    gap = 30.0 if dims else 18.0
    m_left, m_top = (28.0 if dims else 12.0), (22.0 if dims else 12.0)
    avail_w = right - left - m_left - 10
    res_b, res_t = tb_reserved(state)
    avail_h = top - bottom - res_b - res_t - m_top - 10

    sec = state.get("section") or {}
    sec_on = bool(sec.get("on"))
    sec_src = None
    if sec_on:
        sec_src = project(shape, "Vorderansicht" if sec.get("mode", "Y") == "Y" else "Seitenansicht von links", False)

    def need(s):
        w = (fv.w if fv else 0) * s
        if sec_on:
            w += gap + sec_src.w * s
        if sv:
            w += (gap if fv else 0) + sv.w * s
        h = (fv.h if fv else (sv.h if sv else 0)) * s
        if tv:
            h += (gap if (fv or sv) else 0) + tv.h * s
        if not fv and tv:
            w = max(w, tv.w * s)
        return w, h

    if state.get("scale", "auto") == "auto":
        sel = SCALES[-1]
        for n, d in SCALES:
            w, h = need(n / d)
            if w <= avail_w and h <= avail_h:
                sel = (n, d)
                break
        if not (fv or tv or sv):
            sel = (1, 1)                                 # nothing to fit: empty sheet starts at 1:1
    else:
        sel = tuple(state["scale"])
    state["scale_used"] = list(sel)
    s = sel[0] / sel[1]
    w, h = need(s)
    x0 = left + m_left + max(0.0, (avail_w - w) / 2.0) * 0.5
    y_top = top - res_t - m_top - max(0.0, (avail_h - h) / 2.0) * 0.5
    old_ids = {v["kind"]: v["id"] for v in state.get("views", []) if v["kind"] != DETAIL and not v.get("added")}
    old_details = [v for v in state.get("views", []) if v["kind"] == DETAIL]
    old_added = [v for v in state.get("views", []) if v.get("added")]       # v5.6.0: views added by hand stay
    views = []
    n_id = [len(old_ids) + len(old_details) + len(old_added)]

    def vid(kind):
        if kind in old_ids:
            return old_ids[kind]
        n_id[0] += 1
        return "V%d" % n_id[0]

    def add(kind, g, px, py):
        # (px, py) = paper position of bbox min corner
        views.append({"id": vid(kind), "kind": kind,
                      "ox": px - g.bbox[0] * s, "oy": py - g.bbox[1] * s})
        return views[-1]

    placed = {}
    if fv:
        placed["Vorderansicht"] = (add("Vorderansicht", fv, x0, y_top - fv.h * s), fv)
    if tv:
        py = (y_top - fv.h * s - gap - tv.h * s) if fv else (y_top - tv.h * s)
        if fv:
            v = {"id": vid("Draufsicht"), "kind": "Draufsicht",
                 "ox": placed["Vorderansicht"][0]["ox"], "oy": py - tv.bbox[1] * s}
            views.append(v)
        else:
            v = add("Draufsicht", tv, x0, py)
        placed["Draufsicht"] = (v, tv)
    if sv:
        px = x0 + ((fv.w * s + gap) if fv else 0)
        if fv:
            v = {"id": vid("Seitenansicht von links"), "kind": "Seitenansicht von links",
                 "ox": px - sv.bbox[0] * s, "oy": placed["Vorderansicht"][0]["oy"]}
            views.append(v)
        else:
            v = add("Seitenansicht von links", sv, px, y_top - sv.h * s)
        placed["Seitenansicht von links"] = (v, sv)

    if sec_on:
        try:
            sg = section_geom(shape, sec, 2.5 / s)
            xs0 = [v["ox"] + g.bbox[2] * s for v, g in placed.values()] or [x0 - gap]
            oy = placed["Vorderansicht"][0]["oy"] if "Vorderansicht" in placed else (y_top - sg.bbox[3] * s)
            v = {"id": vid(SECTION), "kind": SECTION, "ox": max(xs0) + gap - sg.bbox[0] * s, "oy": oy}
            views.append(v)
            placed[SECTION] = (v, sg)
        except Exception:
            pass
    if "Isometrie" in want:
        ig = project(shape, "Isometrie", False)
        xs = [v["ox"] + g.bbox[2] * s for v, g in placed.values()] or [x0]
        right_of = max(xs)
        side = placed.get("Seitenansicht von links")
        below = (side[0]["oy"] + side[1].bbox[1] * s) if side else y_top
        regions = [(right_of + 15, bottom + res_b + 8, right - 8, top - res_t - 8)]
        if side:
            regions.append((side[0]["ox"] + side[1].bbox[0] * s, bottom + res_b + 8, right - 8, below - 12))
        best = None
        for rx0, ry0, rx1, ry1 in regions:
            rw, rh = rx1 - rx0, ry1 - ry0
            if rw < 30 or rh < 30:
                continue
            for n, d in SCALES:
                si = n / d
                if si > s:
                    continue
                if ig.w * si <= rw and ig.h * si <= rh:
                    if best is None or si > best[0]:
                        best = (si, (n, d), rx0, ry0, rw, rh)
                    break
        if best:
            si, sc, rx0, ry0, rw, rh = best
            px = rx0 + (rw - ig.w * si) / 2
            py = ry0 + (rh - ig.h * si) / 2
            v = {"id": vid("Isometrie"), "kind": "Isometrie",
                 "ox": px - ig.bbox[0] * si, "oy": py - ig.bbox[1] * si}
            if not placed:                           # isometric view alone: its scale is the scale of the sheet
                state["scale_used"] = list(sc)
            elif abs(si - s) > 1e-9:
                v["s"] = list(sc)
            views.append(v)
    # detail views stay (with their own scale) as long as the parent view exists
    views += old_added
    pids = {v["id"] for v in views}
    views += [v for v in old_details if v.get("parent") in pids]
    state["views"] = views
    ids = {v["id"] for v in views}
    annos = [a for a in state.get("annos", [])
             if not a.get("auto") and (a.get("v") is None or a.get("v") in ids)]
    if dims:
        o = 10.0 / s
        done = set()
        for kind in ORTHO:
            if kind not in placed:
                continue
            v, g = placed[kind]
            x1, y1, x2, y2 = g.bbox
            if kind == "Vorderansicht":
                annos.append({"t": "dim", "v": v["id"], "mode": "h", "p1": [x1, y2], "p2": [x2, y2],
                              "pos": [(x1 + x2) / 2, y2 + o], "auto": True})
                annos.append({"t": "dim", "v": v["id"], "mode": "v", "p1": [x1, y1], "p2": [x1, y2],
                              "pos": [x1 - o, (y1 + y2) / 2], "auto": True})
            elif kind == "Draufsicht":
                annos.append({"t": "dim", "v": v["id"], "mode": "v", "p1": [x1, y1], "p2": [x1, y2],
                              "pos": [x1 - o, (y1 + y2) / 2], "auto": True})
                if "Vorderansicht" not in placed:
                    annos.append({"t": "dim", "v": v["id"], "mode": "h", "p1": [x1, y1], "p2": [x2, y1],
                                  "pos": [(x1 + x2) / 2, y1 - o], "auto": True})
            elif kind == "Seitenansicht von links" and "Draufsicht" not in placed:
                annos.append({"t": "dim", "v": v["id"], "mode": "h", "p1": [x1, y1], "p2": [x2, y1],
                              "pos": [(x1 + x2) / 2, y1 - o], "auto": True})
            for cx, cy, r, vis in g.circles:
                key = round(2 * r, 2)
                if vis and key not in done and r * s >= 0.8:
                    done.add(key)
                    n_same = sum(1 for c2 in g.circles if abs(c2[2] - r) < 1e-3)
                    k = 0.7071 * (r + 9.0 / s)
                    annos.append({"t": "dia", "v": v["id"], "c": [cx, cy], "r": r,
                                  "pos": [cx + k, cy + k], "auto": True,
                                  "pre": ("%dx " % n_same) if n_same > 1 else ""})
    state["annos"] = annos
    return state


# --------------------------------------------------------------------------
# Sheet (paper space, mm, origin bottom left)
# --------------------------------------------------------------------------
class Sheet:
    def __init__(self, fmt_name):
        self.fmt = fmt_name
        self.W, self.H = SHEETS[fmt_name]
        self.lines = []    # (pts, kind, owner)
        self.texts = []    # (x, y, text, height, ha, va, rot, owner)
        self.fills = []    # (polygon, owner)
        self.images = []   # v7.4.3: (4 corners ul ur lr ll, file, owner)
        self.snaps = []    # (px, py, vid, vx, vy)
        self.circles = []  # (px, py, pr, vid, cx, cy, r)
        self.arcs = []     # same for partial arcs (v5.6.0)
        self.free = []     # v7.1.0: points of geometry drawn by hand (paper mm) - snap targets
        self.fcircles = [] # v7.1.0: circles drawn by hand (cx, cy, r)
        self.views = {}    # vid -> (view dict, scale, geom)
        self.vmap = {}     # vid -> map of a view point to its shown place (broken views, v5.7.0)
        self.owner = None
        self.tb_rect = None
        self.lcol, self.fcol, self.tcol = {}, {}, {}      # v7.6.0: colours by index of lines / fills / texts
        self.lwid = {}                                    # v7.6.0: own line widths (mm) by index
        self.under = set()                                # v7.6.0: fills that lie under the lines (areas of PDF drawings)

    def line(self, pts, kind):
        self.lines.append((list(pts), kind, self.owner))

    def text(self, x, y, s, h=3.5, ha="left", va="bottom", rot=0.0):
        self.texts.append((x, y, s, h, ha, va, rot, self.owner))

    def arrow(self, x, y, ang):
        L, Wd = 3.0, 1.0
        ca, sa = math.cos(ang), math.sin(ang)
        bx, by = x - L * ca, y - L * sa
        px, py = -sa * Wd / 2, ca * Wd / 2
        self.fills.append(([(x, y), (bx + px, by + py), (bx - px, by - py)], self.owner))

    def dim(self, P1, P2, A, B, txt):
        """Extension lines P1->A, P2->B, dimension line A-B, text above."""
        for P, Q in ((P1, A), (P2, B)):
            dx, dy = Q[0] - P[0], Q[1] - P[1]
            L = math.hypot(dx, dy)
            if L > 1e-6:
                ux, uy = dx / L, dy / L
                self.line([(P[0] + ux * 1.0, P[1] + uy * 1.0), (Q[0] + ux * 2.0, Q[1] + uy * 2.0)], "dim")
        self.line([A, B], "dim")
        ang = math.atan2(B[1] - A[1], B[0] - A[0])
        L = math.hypot(B[0] - A[0], B[1] - A[1])
        if L >= 8.0:
            self.arrow(A[0], A[1], ang + math.pi)
            self.arrow(B[0], B[1], ang)
        else:   # arrows outside
            self.arrow(A[0], A[1], ang)
            self.arrow(B[0], B[1], ang + math.pi)
            ca, sa = math.cos(ang), math.sin(ang)
            self.line([(A[0] - 6 * ca, A[1] - 6 * sa), A], "dim")
            self.line([B, (B[0] + 6 * ca, B[1] + 6 * sa)], "dim")
        rot = math.degrees(ang)
        if rot > 90.0 + 1e-6 or rot <= -90.0 + 1e-6:
            rot += 180.0
            ang += math.pi
        nx, ny = -math.sin(ang), math.cos(ang)
        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        self.text(mx + nx * 0.8, my + ny * 0.8, txt, 3.5, "center", "bottom", rot)


def anno_text(a, value):
    if a.get("txt"):
        return a["txt"]
    base = fmt(value)
    if a["t"] == "dia":
        base = ("R" if a.get("rad") else "Ø") + base
    return "%s%s%s" % (a.get("pre", ""), base, a.get("tol", ""))


def anno_value(a):
    if a["t"] == "dia":
        return a["r"] if a.get("rad") else 2 * a["r"]
    (x1, y1), (x2, y2) = a["p1"], a["p2"]
    if a["mode"] == "h":
        return abs(x2 - x1)
    if a["mode"] == "v":
        return abs(y2 - y1)
    return math.hypot(x2 - x1, y2 - y1)


def _title_block(sheet, x0, y0, W, bem_h, info, scale_txt):
    """Title block: 3 rows a 10 mm on top, a tall Bemerkung field at the bottom
    (room for handwritten notes) and the projection method cell to its right."""
    H = 30.0 + bem_h
    cw = W / 3.0
    x1, y1 = x0 + W, y0 + H
    yb = y0 + bem_h                      # top edge of the Bemerkung row
    sheet.owner = ("tb", 0)
    sheet.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], "tb")
    for y in (yb, yb + 10, yb + 20):
        sheet.line([(x0, y), (x1, y)], "thin")
    for x in (x0 + cw, x0 + 2 * cw):
        sheet.line([(x, yb), (x, y1)], "thin")
    sheet.line([(x0 + 2 * cw, y0), (x0 + 2 * cw, yb)], "thin")       # Bemerkung | Projektion
    t = sheet.text

    def cell(cx, cy, label, value, vh=3.5):
        t(cx + 1.2, cy + 7.2, label, 1.8)
        t(cx + 1.2, cy + 1.6, value, vh)
    cell(x0, yb + 20, "Benennung", info.get("benennung", ""))
    cell(x0 + cw, yb + 20, "Zeichnungsnummer", info.get("zeichnungsnr", ""))
    cell(x0 + 2 * cw, yb + 20, "Masse", info.get("masse", ""))
    cell(x0, yb + 10, "Werkstoff", info.get("werkstoff", ""), 2.8)
    cell(x0 + cw, yb + 10, "Allgemeintoleranz", info.get("toleranz") or "ISO 2768-mK", 3.0)
    cell(x0 + 2 * cw, yb + 10, "Maßstab", scale_txt)
    cell(x0, yb, "Gezeichnet", info.get("gezeichnet") or "T. Pfeiffer", 3.0)
    cell(x0 + cw, yb, "Datum", info.get("datum") or datetime.date.today().strftime("%d.%m.%Y"), 3.0)
    cell(x0 + 2 * cw, yb, "Format / Blatt", "%s   %s" % (sheet.fmt, info.get("blatt", "1/1")), 3.0)
    # v7.5.0: Projekt as a field of its own - top of the Bemerkung area (left two thirds)
    yp = yb
    if bem_h >= 18.0:
        sheet.line([(x0, yb - 10), (x0 + 2 * cw, yb - 10)], "thin")
        cell(x0, yb - 10, "Projekt", info.get("projekt", ""), 3.5)
        yp = yb - 10
    elif info.get("projekt"):
        t(x0 + cw, yb - 2.8, "Projekt: %s" % info["projekt"], 2.5)
    # Bemerkung: label on top, printed text below it, rest stays free for handwriting
    t(x0 + 1.2, yp - 2.8, "Bemerkung", 1.8)
    if info.get("bemerkung"):
        t(x0 + 1.2, yp - 7.0, info["bemerkung"], 2.5)
    # right column of the bottom row: Oberflaeche (10 mm) + projection method
    px0 = x0 + 2 * cw
    if bem_h >= 22:
        sheet.line([(px0, yb - 10), (x1, yb - 10)], "thin")
        cell(px0, yb - 10, "Oberfläche", info.get("oberflaeche") or "ISO 1302", 2.5)
        ptop = yb - 10
    else:
        t(px0 + 1.2, yb - 2.8, "Oberfläche: " + (info.get("oberflaeche") or "ISO 1302"), 1.8)
        ptop = yb - 4
    ph = ptop - y0
    t(px0 + 1.2, ptop - 2.8, "Projektionsmethode 1", 1.8)
    t(px0 + 1.2, y0 + 1.0, "DIN ISO 5456-2  -  PA CAD %s" % VERSION, 1.6)
    k = max(0.45, min(1.0, (ph - 7.0) / 9.0))
    sx, sy = px0 + cw / 2 - 13 * k, y0 + 3.6 + (ph - 7.0) / 2
    sheet.line([(sx, sy - 2.5 * k), (sx + 9 * k, sy - 4 * k), (sx + 9 * k, sy + 4 * k),
                (sx, sy + 2.5 * k), (sx, sy - 2.5 * k)], "thin")
    for r in (2.5 * k, 4.0 * k):
        n = 32
        cx = sx + 20 * k
        sheet.line([(cx + r * math.cos(2 * math.pi * i / n), sy + r * math.sin(2 * math.pi * i / n))
                    for i in range(n + 1)], "thin")
    sheet.line([(sx - 2 * k, sy), (sx + 26 * k, sy)], "center")
    sheet.owner = None


# ---- v5.7.0: break-out section, crop, broken view ------------------------------------
def _clip_out(polys, cx, cy, r):
    """parts of the polylines outside a circle"""
    out = []
    for pl in polys:
        cur = []
        for p, q in zip(pl[:-1], pl[1:]):
            iv = _clip_seg(p, q, cx, cy, r)
            pt = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            if iv is None or iv[1] - iv[0] < 1e-12:
                if not cur:
                    cur = [p]
                cur.append(q)
                continue
            if iv[0] > 1e-12:
                if not cur:
                    cur = [p]
                cur.append(pt(iv[0]))
            if len(cur) > 1:
                out.append(cur)
            cur = [pt(iv[1]), q] if iv[1] < 1.0 - 1e-12 else []
        if len(cur) > 1:
            out.append(cur)
    return out


def _clip_half(polys, ax, lim, less):
    """keep the part with coordinate[ax] <= lim (less) or >= lim"""
    out = []
    ok = (lambda c: c <= lim + 1e-12) if less else (lambda c: c >= lim - 1e-12)
    for pl in polys:
        cur = []
        for p, q in zip(pl[:-1], pl[1:]):
            ip, iq = ok(p[ax]), ok(q[ax])
            if ip and iq:
                if not cur:
                    cur = [p]
                cur.append(q)
                continue
            if not ip and not iq:
                if len(cur) > 1:
                    out.append(cur)
                cur = []
                continue
            t = (lim - p[ax]) / (q[ax] - p[ax])
            m = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            if ip:
                if not cur:
                    cur = [p]
                cur.append(m)
                out.append(cur)
                cur = []
            else:
                if len(cur) > 1:
                    out.append(cur)
                cur = [m, q]
        if len(cur) > 1:
            out.append(cur)
    return out


def _clip_rect(polys, x1, y1, x2, y2):
    for ax, lim, less in ((0, x1, False), (0, x2, True), (1, y1, False), (1, y2, True)):
        polys = _clip_half(polys, ax, lim, less)
    return polys


BRK_GAP = 4.0            # paper mm between the two halves of a broken view
BO_KINDS = {"Vorderansicht": "Y", "Seitenansicht von links": "X"}


def view_lines(shape, state, v, s, g):
    """Lines of a view after break-out, crop and break.
    Returns (visible, hidden, thin, fwd, inside): fwd maps a view point to its place on the sheet (view mm),
    inside tells whether a view point is still shown."""
    vis, hid, thin = list(g.visible), list(g.hidden), []
    bo = v.get("bo")
    if bo and v["kind"] in BO_KINDS:
        try:
            sg = section_geom(shape_for(shape, v), {"mode": BO_KINDS[v["kind"]], "pct": bo.get("pct", 50)}, 2.5 / s)
            cx, cy = bo["c"]
            r = bo["r"]
            vis = _clip_out(vis, cx, cy, r) + _clip_polys(sg.visible, cx, cy, r)
            hid = _clip_out(hid, cx, cy, r)
            thin += _clip_polys(getattr(sg, "hatch", []), cx, cy, r)
            n = 48                                   # irregular boundary (freehand line)
            thin.append([(cx + r * (1 + 0.035 * math.sin(7 * 2 * math.pi * i / n)) * math.cos(2 * math.pi * i / n),
                          cy + r * (1 + 0.035 * math.sin(7 * 2 * math.pi * i / n)) * math.sin(2 * math.pi * i / n)) for i in range(n + 1)])
        except Exception:
            pass
    cr = v.get("crop")
    if cr:
        x1, y1, x2, y2 = min(cr[0], cr[2]), min(cr[1], cr[3]), max(cr[0], cr[2]), max(cr[1], cr[3])
        vis, hid, thin = (_clip_rect(q, x1, y1, x2, y2) for q in (vis, hid, thin))
    brk = v.get("brk")
    fwd = lambda x, y: (x, y)
    if brk:
        ax, a, b = int(brk["ax"]), min(brk["a"], brk["b"]), max(brk["a"], brk["b"])
        sh = (b - a) - BRK_GAP / s

        def fwd(x, y, ax=ax, a=a, b=b, sh=sh):
            c = (x, y)[ax]
            c2 = c - sh if c >= b else (c if c <= a else a + (BRK_GAP / s) / 2)
            return (c2, y) if ax == 0 else (x, c2)
        o = 1 - ax
        lo = min([p[o] for pl in vis for p in pl] or [g.bbox[o]])
        hi = max([p[o] for pl in vis for p in pl] or [g.bbox[o + 2]])
        vis2, hid2, thin2 = [], [], []
        for src, dst in ((vis, vis2), (hid, hid2), (thin, thin2)):
            for part in (_clip_half(src, ax, a, True), _clip_half(src, ax, b, False)):
                dst += [[fwd(*p) for p in pl] for pl in part]
        vis, hid, thin = vis2, hid2, thin2
        k = 1.5 / s
        for c0 in (a, a + BRK_GAP / s):              # break lines (thin zigzag)
            n = max(4, int((hi - lo + 2 * k) / (3.0 / s)))
            zz = [(c0 + (k * 0.5 if i % 2 else -k * 0.5), lo - k + (hi - lo + 2 * k) * i / n) for i in range(n + 1)]
            thin.append(zz if ax == 0 else [(q, p_) for p_, q in zz])

    def inside(x, y):
        if cr and not (min(cr[0], cr[2]) - 1e-9 <= x <= max(cr[0], cr[2]) + 1e-9 and min(cr[1], cr[3]) - 1e-9 <= y <= max(cr[1], cr[3]) + 1e-9):
            return False
        if brk:
            c = (x, y)[int(brk["ax"])]
            if min(brk["a"], brk["b"]) + 1e-9 < c < max(brk["a"], brk["b"]) - 1e-9:
                return False
        return True
    return vis, hid, thin, fwd, inside


def _rev_table(sheet, state):
    """Revision table (Inventor: Revisionstabelle) in the corner opposite to the title block."""
    rows = [r for r in (state.get("rev") or []) if any(str(x).strip() for x in r)]
    if not rows:
        return
    left, right, bottom, top = _frame(state["fmt"])
    tx, ty, tw, th = tb_rect(state)
    cw, rh = [12.0, 86.0, 24.0, 28.0], 5.5
    W = sum(cw)
    at_top = ty + th / 2 < (bottom + top) / 2            # title block low -> table at the top
    n = len(rows) + 1
    X = right - W
    Y = top if at_top else bottom + n * rh               # Y = upper edge
    sheet.owner = None
    sheet.line([(X, Y), (X + W, Y), (X + W, Y - n * rh), (X, Y - n * rh), (X, Y)], "tb")
    for i in range(1, n):
        sheet.line([(X, Y - i * rh), (X + W, Y - i * rh)], "thin")
    xx = X
    for w in cw[:-1]:
        xx += w
        sheet.line([(xx, Y), (xx, Y - n * rh)], "thin")
    for i, row in enumerate([["Index", "Änderung", "Datum", "Name"]] + [list(r) + [""] * 4 for r in rows]):
        for j in range(4):
            sheet.text(X + sum(cw[:j]) + 1.2, Y - (i + 1) * rh + 1.5, str(row[j])[:int(cw[j] / 1.7)], 2.2 if i == 0 else 2.6)


def build_sheet(shape, state, info):
    """Render the drawing state to a Sheet."""
    state["bom_n"] = len(_bom_tab(info.get("bom"))["rows"]) if state.get("bom") else 0
    if shape is None and not state.get("scale_used"):
        auto_layout(None, state)
    if not state.get("views") and not state.get("manual"):
        auto_layout(shape, state)
    sheet = Sheet(state["fmt"])
    W, H = sheet.W, sheet.H
    left, right, bottom, top = _frame(state["fmt"])
    _m = tb_mode(state)
    if tb_cfg(state).get("frame", True) and not (_m == "tpl" and _tb_full(state, tb_template(state["tbl"].get("tpl", "")))):
        sheet.line([(left, bottom), (right, bottom), (right, top), (left, top), (left, bottom)], "frame")
    sheet.line([(0, 0), (W, 0), (W, H), (0, H), (0, 0)], "thin")
    hidden = state.get("hidden", True)
    for v in state["views"]:
        s = view_scale(state, v)
        try:
            g = view_geom(shape, state, v["kind"], s, v)
        except Exception:
            continue
        ox, oy = v["ox"], v["oy"]
        sheet.views[v["id"]] = (v, s, g)
        sheet.owner = ("view", v["id"])
        if v.get("bo") or v.get("crop") or v.get("brk"):
            l_vis, l_hid, l_thin, fwd, inside = view_lines(shape, state, v, s, g)
        else:
            l_vis, l_hid, l_thin, fwd, inside = g.visible, g.hidden, [], (lambda x, y: (x, y)), (lambda x, y: True)
        sheet.vmap[v["id"]] = fwd
        tr = lambda x, y, fwd=fwd: (ox + fwd(x, y)[0] * s, oy + fwd(x, y)[1] * s)
        tp = lambda x, y: (ox + x * s, oy + y * s)       # lines from view_lines are already mapped
        iso = is_iso(v["kind"])
        if (hidden if v.get("hidden") is None else v["hidden"]):
            for pl in l_hid:
                sheet.line([tp(*p) for p in pl], "hidden")
        for pl in l_vis:
            sheet.line([tp(*p) for p in pl], "thick")
        for pl in l_thin:
            sheet.line([tp(*p) for p in pl], "thin")
        for cs, fn in getattr(g, "images", []):           # v7.4.3: pictures of a DWG drawing
            sheet.images.append(([tp(*p) for p in cs], fn, sheet.owner))
        for pl in getattr(g, "fills", []):               # v7.4.3: filled areas of a DWG drawing
            sheet.fills.append(([tp(*p) for p in pl], sheet.owner))
        for pl in getattr(g, "thin", []):                # v7.2.0: a DWG drawing as a view
            sheet.line([tp(*p) for p in pl], "thin")
        for x, y, txt, h, ha, rot in getattr(g, "texts", []):
            if h * s >= 0.6:
                sheet.text(ox + x * s, oy + y * s, txt, h * s, ha, "bottom", rot)
        for x, y in g.snaps:
            if not inside(x, y):
                continue
            px, py = tr(x, y)
            sheet.snaps.append((px, py, v["id"], x, y))
        for cx, cy, r, vis in getattr(g, "arcs", []):
            if not inside(cx, cy):
                continue
            px, py = tr(cx, cy)
            sheet.arcs.append((px, py, r * s, v["id"], cx, cy, r))
        if not iso:
            for cx, cy, r, vis in g.circles:
                if not inside(cx, cy):
                    continue
                px, py = tr(cx, cy)
                rr = r * s
                sheet.circles.append((px, py, rr, v["id"], cx, cy, r))
                if state.get("center", True) and rr >= 0.8:
                    ext = rr + 2.5
                    sheet.line([(px - ext, py), (px + ext, py)], "center")
                    sheet.line([(px, py - ext), (px, py + ext)], "center")
        if v["kind"] == X.SECTION2:
            for pl in getattr(g, "hatch", []):
                sheet.line([tr(*p) for p in pl], "thin")
            lbl = "Schnitt %s-%s" % (v.get("letter", "B"), v.get("letter", "B"))
            own = v.get("s") and fmt_scale(v["s"]) != fmt_scale(state.get("scale_used") or [1, 1])
            sheet.text(ox + (g.bbox[0] + g.bbox[2]) / 2 * s, oy + g.bbox[1] * s - 8, lbl + ("  (%s)" % fmt_scale(v["s"]) if own else ""), 5.0, "center", "bottom")
        elif v.get("added") and v["kind"] not in (DETAIL, SECTION):
            lbl = v.get("label", v["kind"])
            own = v.get("s") and fmt_scale(v["s"]) != fmt_scale(state.get("scale_used") or [1, 1])
            if lbl or own:
                sheet.text(ox + g.bbox[0] * s, oy + g.bbox[1] * s - 6, (lbl + ("  M %s" % fmt_scale(v["s"]) if own else "")).strip(), 2.5)
        elif v["kind"] == "Isometrie":
            lbl = "Isometrie" + ("  M %s" % fmt_scale(v["s"]) if v.get("s") else "")
            sheet.text(ox + g.bbox[0] * s, oy + g.bbox[1] * s - 6, lbl, 2.5)
        elif v["kind"] != DETAIL and v.get("s") and fmt_scale(v["s"]) != fmt_scale(state.get("scale_used") or [1, 1]):
            # view with its own scale (like Inventor: scale under the view)
            sheet.text(ox + g.bbox[0] * s, oy + g.bbox[1] * s - 6, "M %s" % fmt_scale(v["s"]), 2.5)
        if v["kind"] == DETAIL:
            cx, cy = v["c"]
            sheet.line([tr(*p) for p in _circle_pts(cx, cy, v["r"])], "thin")
            sheet.text(ox + cx * s, oy + (cy - v["r"]) * s - 7, "%s (%s)" % (v.get("letter", "Z"), fmt_scale(v["s"])) if v.get("s")
                       else v.get("letter", "Z"), 5.0, "center", "bottom")
        if v["kind"] == DETAIL:
            for pl in getattr(g, "hatch", []):
                sheet.line([tr(*p) for p in pl], "thin")
        if v["kind"] == SECTION:
            for pl in getattr(g, "hatch", []):
                sheet.line([tr(*p) for p in pl], "thin")
            sheet.text(ox + (g.bbox[0] + g.bbox[2]) / 2 * s, oy + g.bbox[3] * s + 5, "A-A", 5.0, "center", "bottom")
    # detail boundary + letter in the parent view
    for v in state["views"]:
        if v["kind"] != DETAIL or v.get("parent") not in sheet.views:
            continue
        pv, ps, _pg = sheet.views[v["parent"]]
        sheet.owner = ("view", v["id"])
        cx, cy = v["c"]
        sheet.line([(pv["ox"] + x * ps, pv["oy"] + y * ps) for x, y in _circle_pts(cx, cy, v["r"])], "thin")
        k = 0.7071 * v["r"] * ps
        sheet.text(pv["ox"] + cx * ps + k + 1.2, pv["oy"] + cy * ps + k + 1.2, v.get("letter", "Z"), 5.0)
    sheet.owner = None
    try:
        X.cut_lines(sheet, state)                    # v7.5.0
    except Exception:
        pass
    if any(v["kind"] == SECTION for v in state["views"]):
        try:
            if shape is not None:
                _cut_line(sheet, shape, state)
        except Exception:
            pass
    X.set_style(state)                           # v7.5.0: dimension style of this drawing
    for i, a in enumerate(state.get("annos", [])):
        sheet.owner = ("anno", i)
        n_l, n_f, n_t = len(sheet.lines), len(sheet.fills), len(sheet.texts)
        try:
            _draw_anno(sheet, a)
        except Exception:
            continue
        col = a.get("col")                       # v7.6.0: colour of single elements (PDF drawings, plans of PA Schematic)
        if col:
            for k_ in range(n_l, len(sheet.lines)):
                sheet.lcol[k_] = col
            for k_ in range(n_f, len(sheet.fills)):
                sheet.fcol[k_] = col
                if a.get("under"):
                    sheet.under.add(k_)
            for k_ in range(n_t, len(sheet.texts)):
                sheet.tcol[k_] = col
        if a.get("lw"):                          # v7.6.0: line width of its own (mm)
            for k_ in range(n_l, len(sheet.lines)):
                sheet.lwid[k_] = a["lw"]
    sheet.owner = None
    su = state.get("scale_used") or [1, 1]
    c = tb_cfg(state)
    tx, ty, tw, th = tb_rect(state)
    _m = tb_mode(state)
    if _m == "std":
        _title_block(sheet, tx, ty, tw, c["bem_h"], info, fmt_scale(su))
    elif _m == "tpl":
        _tb_template(sheet, state, tb_template(c.get("tpl", "")), info, fmt_scale(su))
    sheet.tb_rect = (tx, ty, tw, th)
    try:
        _rev_table(sheet, state)
    except Exception:
        pass
    tab = _bom_tab(info.get("bom"))
    sheet.bom_rect = None
    if state.get("bom") and tab["rows"]:
        bx, by, bw, rh, head_top = bom_rect(state, len(tab["rows"]))
        _bom_table(sheet, bx, by, tab, bw, rh, head_top)
        sheet.bom_rect = (bx, by, bw, (len(tab["rows"]) + 1) * rh)
    return sheet


def _cut_line(sheet, shape, state):
    """Cutting plane line with arrows and letters in the parent view."""
    sec = state.get("section") or {}
    c0 = section_pos(shape, sec)
    kinds = {v["kind"]: v for v in state["views"]}
    if sec.get("mode", "Y") == "Y":
        cands = [("Draufsicht", "h", c0, (0, 1)), ("Seitenansicht von links", "v", -c0, (-1, 0))]
    else:
        cands = [("Vorderansicht", "v", c0, (1, 0)), ("Draufsicht", "v", c0, (1, 0))]
    for kind, ori, val, ad in cands:
        if kind not in kinds:
            continue
        v, s, g = sheet.views[kinds[kind]["id"]]
        sheet.owner = ("view", v["id"])
        ext = 8.0
        if ori == "h":
            y = v["oy"] + val * s
            a, b = (v["ox"] + g.bbox[0] * s - ext, y), (v["ox"] + g.bbox[2] * s + ext, y)
        else:
            x = v["ox"] + val * s
            a, b = (x, v["oy"] + g.bbox[1] * s - ext), (x, v["oy"] + g.bbox[3] * s + ext)
        sheet.line([a, b], "center")
        ang = math.atan2(ad[1], ad[0])
        for p in (a, b):
            dx, dy = (b[0] - a[0]), (b[1] - a[1])
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            sg = 1 if p is a else -1
            sheet.line([p, (p[0] + sg * ux * 6, p[1] + sg * uy * 6)], "frame")
            tip = (p[0] + ad[0] * 8, p[1] + ad[1] * 8)
            sheet.line([p, tip], "dim")
            sheet.arrow(tip[0], tip[1], ang)
            sheet.text(tip[0] + ad[0] * 3 - sg * ux * 3, tip[1] + ad[1] * 3 - sg * uy * 3, "A", 5.0, "center", "center")
        sheet.owner = None
        return


def _bom_tab(bom):
    """parts list for the sheet: edited table (dict) or old row list"""
    if not bom:
        return {"cols": [], "rows": []}
    if isinstance(bom, dict):
        return bom
    import pacad_bom
    return pacad_bom.legacy_table(bom)


CHAR_W = 0.64                       # mean character width / text height (Arial)


def _bom_widths(tab, W, h_head=2.2, h_txt=2.6):
    """column widths from the content: every column as wide as its longest text needs,
    the rest of the width is shared by the weights of the BOM editor; too little room -> all shrink alike"""
    cols = tab["cols"]
    need = []
    for ci, c in enumerate(cols):
        n = len(str(c[0])) * h_head
        for r in tab["rows"]:
            if ci < len(r):
                n = max(n, len(str(r[ci])) * h_txt)
        need.append(n * CHAR_W + 3.0)
    tot = sum(need) or 1.0
    if tot >= W:
        # too little room: number columns (right aligned) keep their width, text columns give way
        num = [bool(c[2]) if len(c) > 2 else False for c in cols]
        fixed = sum(x for x, n in zip(need, num) if n)
        rest = tot - fixed
        if rest > 0 and fixed <= W * 0.6:
            k = (W - fixed) / rest
            return [x if n else x * k for x, n in zip(need, num)]
        return [x * W / tot for x in need]
    wsum = sum(float(c[1]) for c in cols) or 1.0
    return [x + (W - tot) * float(c[1]) / wsum for x, c in zip(need, cols)]


def _bom_table(sheet, x0, y0, tab, W=TB_W, rh=BOM_RH, head_top=False):
    """parts list on the sheet - columns as edited in the BOM editor.
    head_top False: header at the bottom, Pos 1 above it (DIN, beside / above the title block);
    True: header at the top, rows downwards (title block at the top of the sheet)."""
    tab = _bom_tab(tab)
    ws = _bom_widths(tab, W)
    cols = [(c[0], w, c[2] if len(c) > 2 else False) for c, w in zip(tab["cols"], ws)]
    n = len(tab["rows"]) + 1
    sheet.line([(x0, y0), (x0, y0 + n * rh), (x0 + W, y0 + n * rh), (x0 + W, y0), (x0, y0)], "tb")
    x = x0
    for name, w, _r in cols[:-1]:
        x += w
        sheet.line([(x, y0), (x, y0 + n * rh)], "thin")
    for i in range(1, n):
        sheet.line([(x0, y0 + i * rh), (x0 + W, y0 + i * rh)], "tb" if i == (n - 1 if head_top else 1) else "thin")
    data = [[c[0] for c in cols]] + [[str(v) for v in r] for r in tab["rows"]]
    k = min(1.0, rh / BOM_RH)
    for i, row in enumerate(data):
        head = i == 0
        yy = y0 + ((n - 1 - i) if head_top else i) * rh
        x = x0
        for (name, w, right), val in zip(cols, row):
            h = (2.2 if head else 2.6) * k
            room = w - 2.4
            # too long for the column: smaller text first (down to 1.6 mm), then shorten
            if val and len(val) * h * CHAR_W > room:
                h = max(1.6, room / (len(val) * CHAR_W))
            maxc = max(1, int(room / (h * CHAR_W)))
            if len(val) > maxc and not (right and not head):      # numbers are never cut - a cut number is a wrong number
                val = val[:max(1, maxc - 1)] + "."
            elif len(val) > maxc:
                h = max(1.1, room / (len(val) * CHAR_W))
            ty = yy + (rh - h) / 2.0
            if right and not head:
                sheet.text(x + w - 1.2, ty, val, h, "right")
            else:
                sheet.text(x + 1.2, ty, val, h)
            x += w


def _draw_anno(sheet, a):
    t = a["t"]
    if t in ("sym", "gtab", "sk") or (t in X.NEW_TYPES and a.get("v") is None):   # v7.5.0: on the sheet itself
        ident = lambda p: (p[0], p[1])
        X.draw(sheet, a, ident, ident, 1.0)
        return
    if t in ("text", "line") and a.get("v") is not None:          # v7.2.0: bound to a view (bend lines of a flat pattern)
        if a["v"] not in sheet.views:
            return
        v_, s_, _g = sheet.views[a["v"]]
        q = lambda p: (v_["ox"] + p[0] * s_, v_["oy"] + p[1] * s_)
        if t == "text":
            x, y = q((a["x"], a["y"]))
            sheet.text(x, y, a["s"], a.get("h", 3.5), a.get("ha", "left"), "bottom", a.get("rot", 0.0))
        else:
            sheet.line([q(a["p1"]), q(a["p2"])], a.get("kind", "thin"))
        return
    if t == "text":
        sheet.text(a["x"], a["y"], a["s"], a.get("h", 3.5), a.get("ha", "left"), "bottom", a.get("rot", 0.0))
        return
    if t == "pl":                                # v7.4.3: polyline of a DWG drawing that was broken up into single elements
        pts = [tuple(q) for q in a["pts"]]
        sheet.line(pts, a.get("kind", "thin"))
        if len(pts) <= 5:
            sheet.free.extend(pts)
        else:
            sheet.free.extend([pts[0], pts[-1]])
        return
    if t == "fill":
        sheet.fills.append(([tuple(q) for q in a["pts"]], sheet.owner))
        return
    if t == "img":
        sheet.images.append(([tuple(q) for q in a["pts"]], a.get("file", ""), sheet.owner))
        sheet.free.extend([tuple(q) for q in a["pts"]])
        return
    if t == "line":
        sheet.line([tuple(a["p1"]), tuple(a["p2"])], a.get("kind", "thin"))
        sheet.free.extend([tuple(a["p1"]), tuple(a["p2"])])
        return
    if t == "geo":                               # v7.1.0: drawn by hand - rectangle, circle, arc
        k = a.get("kind", "thick")
        if a["g"] == "rect":
            (x1, y1), (x2, y2) = a["p1"], a["p2"]
            sheet.line([(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)], k)
            sheet.free.extend([(x1, y1), (x2, y1), (x2, y2), (x1, y2), ((x1 + x2) / 2, (y1 + y2) / 2)])
        elif a["g"] == "circ":
            cx, cy = a["c"]
            sheet.line(_circle_pts(cx, cy, a["r"], 96), k)
            sheet.free.extend([(cx, cy), (cx + a["r"], cy), (cx - a["r"], cy), (cx, cy + a["r"]), (cx, cy - a["r"])])
            sheet.fcircles.append((cx, cy, a["r"]))
        elif a["g"] == "arc":                    # v7.6.0: arc (from PDF drawings), counter-clockwise a0 -> a1 in degrees
            cx, cy, r = a["c"][0], a["c"][1], a["r"]
            a0, a1 = a["a0"], a["a1"]
            sw = (a1 - a0) % 360 or 360
            n = max(6, int(sw / 4))
            pts = [(cx + r * math.cos(math.radians(a0 + sw * i / n)), cy + r * math.sin(math.radians(a0 + sw * i / n))) for i in range(n + 1)]
            sheet.line(pts, k)
            sheet.free.extend([pts[0], pts[-1], pts[n // 2], (cx, cy)])
            sheet.fcircles.append((cx, cy, r))
        return
    if t == "fdim":                              # v7.1.0: dimension between free points; value = paper length / sheet scale
        P1, P2, Q = tuple(a["p1"]), tuple(a["p2"]), tuple(a["pos"])
        if a.get("g") == "dia":
            ux, uy = Q[0] - P1[0], Q[1] - P1[1]
            L = math.hypot(ux, uy) or 1e-9
            ux, uy = ux / L, uy / L
            S0 = (P1[0] + ux * a["r"], P1[1] + uy * a["r"])
            sheet.line([S0, Q, (Q[0] + (10 if ux >= 0 else -10), Q[1])], "dim")
            sheet.arrow(S0[0], S0[1], math.atan2(-uy, -ux))
            comp = X.compose(a, 2 * a["r"] / a.get("sc", 1.0), "dia")
            X.draw_label(sheet, Q[0] + (0.5 if ux >= 0 else -0.5), Q[1] + 0.6, 0.0, "left" if ux >= 0 else "right", "bottom", comp)
            return
        if a["mode"] == "h":
            A, B, val = (P1[0], Q[1]), (P2[0], Q[1]), abs(P2[0] - P1[0])
        elif a["mode"] == "v":
            A, B, val = (Q[0], P1[1]), (Q[0], P2[1]), abs(P2[1] - P1[1])
        else:
            dx, dy = P2[0] - P1[0], P2[1] - P1[1]
            L = math.hypot(dx, dy) or 1e-9
            nx, ny = -dy / L, dx / L
            off = (Q[0] - P1[0]) * nx + (Q[1] - P1[1]) * ny
            A, B, val = (P1[0] + nx * off, P1[1] + ny * off), (P2[0] + nx * off, P2[1] + ny * off), L
        if A[0] > B[0] + 1e-9 or (abs(A[0] - B[0]) < 1e-9 and A[1] > B[1]):
            A, B, P1, P2 = B, A, P2, P1
        X.dim_lines(sheet, P1, P2, A, B, a, X.compose(a, val / a.get("sc", 1.0), "lin"))
        return
    if t == "balloon" and a.get("v") is None:                     # v7.4.4: free on the sheet (no view)
        v, s, g = {"ox": 0.0, "oy": 0.0}, 1.0, None
        fw = lambda x, y: (x, y)
    else:
        v, s, g = sheet.views[a["v"]]
        fw = sheet.vmap.get(a["v"]) or (lambda x, y: (x, y))
    tr = lambda p: (v["ox"] + fw(p[0], p[1])[0] * s, v["oy"] + fw(p[0], p[1])[1] * s)
    trl = lambda p: (v["ox"] + p[0] * s, v["oy"] + p[1] * s)      # placed positions are stored as clicked
    if t in X.NEW_TYPES:                         # v7.5.0
        return X.draw(sheet, a, tr, trl, s)
    if t in ("angle", "leader", "surf", "weld", "holes", "fcf", "datum"):
        return _draw_anno2(sheet, a, v, s, g, tr)
    if t == "balloon" and (a.get("shape") or a.get("more") or a.get("end") or X.S(None, "bal_shape") != "kreis" or X.S(None, "bal_r") != 5.0):
        return X.draw_balloon(sheet, a, tr(a["p"]), trl(a["pos"]))
    if t == "balloon":
        P0, Q = tr(a["p"]), trl(a["pos"])
        R = 5.0
        dx, dy = P0[0] - Q[0], P0[1] - Q[1]
        L = math.hypot(dx, dy) or 1e-9
        if L > R:
            sheet.line([P0, (Q[0] + dx / L * R, Q[1] + dy / L * R)], "dim")
        nseg = 36
        sheet.line([(Q[0] + R * math.cos(2 * math.pi * i / nseg), Q[1] + R * math.sin(2 * math.pi * i / nseg))
                    for i in range(nseg + 1)], "dim")
        sheet.fills.append(([(P0[0] + 0.7 * math.cos(2 * math.pi * i / 8), P0[1] + 0.7 * math.sin(2 * math.pi * i / 8))
                             for i in range(8)], sheet.owner))
        sheet.text(Q[0], Q[1] - 1.7, str(a.get("n", "")), 3.5, "center", "bottom")
        return
    txt = anno_text(a, anno_value(a))
    if t == "dim":
        P1, P2, Q = tr(a["p1"]), tr(a["p2"]), trl(a["pos"])
        if a["mode"] == "h":
            A, B = (P1[0], Q[1]), (P2[0], Q[1])
        elif a["mode"] == "v":
            A, B = (Q[0], P1[1]), (Q[0], P2[1])
        else:
            dx, dy = P2[0] - P1[0], P2[1] - P1[1]
            L = math.hypot(dx, dy) or 1e-9
            nx, ny = -dy / L, dx / L
            off = (Q[0] - P1[0]) * nx + (Q[1] - P1[1]) * ny
            A, B = (P1[0] + nx * off, P1[1] + ny * off), (P2[0] + nx * off, P2[1] + ny * off)
        if A[0] > B[0] + 1e-9 or (abs(A[0] - B[0]) < 1e-9 and A[1] > B[1]):
            A, B, P1, P2 = B, A, P2, P1
        X.dim_lines(sheet, P1, P2, A, B, a, X.compose(a, anno_value(a), "lin"))
    elif t == "dia":
        C, Q = tr(a["c"]), trl(a["pos"])
        rr = a["r"] * s
        dx, dy = Q[0] - C[0], Q[1] - C[1]
        L = math.hypot(dx, dy) or 1e-9
        ux, uy = dx / L, dy / L
        S0 = (C[0] + ux * rr, C[1] + uy * rr)
        comp = X.compose(a, anno_value(a) if not a.get("rad") else anno_value(a), "rad" if a.get("rad") else "dia")
        W = len(X.plain(comp)) * X.S(None, "h") * X.CHAR_W + 1.0
        sheet.line([S0, Q, (Q[0] + (W if ux >= 0 else -W), Q[1])], "dim")
        X.arrow(sheet, S0[0], S0[1], math.atan2(-uy, -ux), a.get("arrow"))
        X.draw_label(sheet, Q[0] + (0.5 if ux >= 0 else -0.5), Q[1] + 0.6, 0.0, "left" if ux >= 0 else "right", "bottom", comp)


# ---- v5.6.0: further annotations --------------------------------------------------
WELD_TYPES = ["Kehlnaht", "Doppelkehlnaht", "I-Naht", "V-Naht", "HV-Naht", "Y-Naht", "HY-Naht", "U-Naht",
              "X-Naht (Doppel-V)", "K-Naht (Doppel-HV)", "Lochnaht", "Punktnaht", "Bördelnaht"]
SURF_KINDS = ["Materialabtrag gefordert", "beliebig", "Materialabtrag unzulässig"]


def angle_value(a):
    (cx, cy), (x1, y1), (x2, y2) = a["c"], a["p1"], a["p2"]
    a1, a2 = math.atan2(y1 - cy, x1 - cx), math.atan2(y2 - cy, x2 - cx)
    d = math.degrees(a2 - a1) % 360.0
    return d, a1


def hole_rows(g):
    """holes of a view for the hole table: [(tag, x, y, d)] - origin = lower left corner of the view,
    same diameter = same letter, numbered left to right / bottom to top"""
    x0, y0 = g.bbox[0], g.bbox[1]
    cs = sorted({(round(cx - x0, 2), round(cy - y0, 2), round(2 * r, 2)) for cx, cy, r, _v in g.circles})
    # concentric circles (counterbore): the smaller one is the hole, the larger is listed too - keep all
    dias = sorted({c[2] for c in cs})
    out = []
    for i, d in enumerate(dias):
        L = chr(ord("A") + i % 26)
        for n, c in enumerate(sorted((c for c in cs if c[2] == d), key=lambda c: (c[0], c[1])), 1):
            out.append(("%s%d" % (L, n), c[0], c[1], d))
    return out


def _poly(sheet, pts, kind="dim"):
    sheet.line([tuple(p) for p in pts], kind)


def _draw_anno2(sheet, a, v, s, g, tr):
    t = a["t"]
    trl = lambda p: (v["ox"] + p[0] * s, v["oy"] + p[1] * s)
    if t == "angle":
        C, Q = tr(a["c"]), trl(a["pos"])
        d, a1 = angle_value(a)
        r = max(4.0, math.hypot(Q[0] - C[0], Q[1] - C[1]))
        aq = (math.atan2(Q[1] - C[1], Q[0] - C[0]) - a1) % (2 * math.pi)
        if aq > math.radians(d):                    # text placed on the other side: dimension the reflex side
            a1, d = a1 + math.radians(d), 360.0 - d
        n = max(8, int(d / 4))
        pts = [(C[0] + r * math.cos(a1 + math.radians(d) * i / n), C[1] + r * math.sin(a1 + math.radians(d) * i / n)) for i in range(n + 1)]
        _poly(sheet, pts)
        for P in (tr(a["p1"]), tr(a["p2"])):        # extension lines along the legs
            L = math.hypot(P[0] - C[0], P[1] - C[1]) or 1e-9
            if r + 2 > L:
                ux, uy = (P[0] - C[0]) / L, (P[1] - C[1]) / L
                _poly(sheet, [P, (C[0] + ux * (r + 2), C[1] + uy * (r + 2))])
        X.arrow(sheet, pts[0][0], pts[0][1], a1 - math.pi / 2, a.get("arrow"))
        X.arrow(sheet, pts[-1][0], pts[-1][1], a1 + math.radians(d) + math.pi / 2, a.get("arrow"))
        am = a1 + math.radians(d) / 2
        X.draw_label(sheet, C[0] + (r + 1.5) * math.cos(am), C[1] + (r + 1.5) * math.sin(am), 0.0,
                     "center" if abs(math.cos(am)) < 0.5 else ("left" if math.cos(am) > 0 else "right"),
                     "bottom" if math.sin(am) >= 0 else "top", X.compose(a, round(d, 4), "ang"))
        return
    if t == "holes":
        return _draw_holes(sheet, a, g, s, tr)
    P0, Q = tr(a["p"]), trl(a["pos"])
    right = Q[0] >= P0[0]
    sg = 1.0 if right else -1.0
    if t == "leader":
        lines = str(a.get("s", "")).split("\n")
        w = max(len(x) for x in lines) * 3.5 * 0.62 + 2
        _poly(sheet, [P0, Q, (Q[0] + sg * w, Q[1])])
        sheet.arrow(P0[0], P0[1], math.atan2(P0[1] - Q[1], P0[0] - Q[0]))
        for i, ln in enumerate(lines):
            sheet.text(Q[0] + (1.0 if right else -w + 1.0), Q[1] + 0.8 + (len(lines) - 1 - i) * 4.6, ln, 3.5)
        return
    if t == "surf":
        # ISO 1302 / ISO 21920 graphical symbol, standing on a short reference line with a leader
        if math.hypot(Q[0] - P0[0], Q[1] - P0[1]) > 1.0:
            _poly(sheet, [P0, Q])
            sheet.arrow(P0[0], P0[1], math.atan2(P0[1] - Q[1], P0[0] - Q[0]))
        h = 5.0
        k = math.tan(math.radians(30))
        A0, A1, A2 = (Q[0] - h * k, Q[1] + h), (Q[0], Q[1]), (Q[0] + 2.2 * h * k, Q[1] + 2.2 * h)
        _poly(sheet, [(Q[0] - 6, Q[1]), (Q[0] + 6, Q[1])])
        _poly(sheet, [A0, A1, A2])
        kind = a.get("kind", SURF_KINDS[0])
        if kind == SURF_KINDS[0]:
            _poly(sheet, [A0, (Q[0] + h * k, Q[1] + h)])
        elif kind == SURF_KINDS[2]:
            rr = h * 0.42
            cy = Q[1] + h * 0.62
            _poly(sheet, [(Q[0] + rr * math.cos(2 * math.pi * i / 24), cy + rr * math.sin(2 * math.pi * i / 24)) for i in range(25)])
        txt = str(a.get("s", "Ra 3,2"))
        _poly(sheet, [A2, (A2[0] + len(txt) * 3.5 * 0.62 + 2, A2[1])])
        sheet.text(A2[0] + 1.0, A2[1] - 4.8, txt, 3.5)
        if a.get("proc"):
            sheet.text(A2[0] + 1.0, A2[1] + 1.2, str(a["proc"]), 3.0)
        return
    if t == "weld":
        _weld(sheet, a, P0, Q, sg)
        return
    if t == "fcf":
        _fcf(sheet, a, P0, Q, sg)
        return
    if t == "datum":
        dx, dy = Q[0] - P0[0], Q[1] - P0[1]
        L = math.hypot(dx, dy) or 1e-9
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        b, h = 2.0, 3.2                                  # filled triangle standing on the feature
        sheet.fills.append(([(P0[0] + nx * b, P0[1] + ny * b), (P0[0] - nx * b, P0[1] - ny * b), (P0[0] + ux * h, P0[1] + uy * h)], sheet.owner))
        _poly(sheet, [(P0[0] + nx * b, P0[1] + ny * b), (P0[0] - nx * b, P0[1] - ny * b), (P0[0] + ux * h, P0[1] + uy * h), (P0[0] + nx * b, P0[1] + ny * b)])
        _poly(sheet, [(P0[0] + ux * h, P0[1] + uy * h), Q])
        q = 3.5
        C = (Q[0] + ux * q, Q[1] + uy * q)
        _poly(sheet, [(C[0] - q, C[1] - q), (C[0] + q, C[1] - q), (C[0] + q, C[1] + q), (C[0] - q, C[1] + q), (C[0] - q, C[1] - q)])
        sheet.text(C[0], C[1] - 1.8, str(a.get("letter", "A")), 3.5, "center", "bottom")
        return


def _draw_holes(sheet, a, g, s, tr):
    if True:
        rows = hole_rows(g)
        x0, y0 = g.bbox[0], g.bbox[1]
        for tag, x, y, d in rows:                    # tags at the holes
            px, py = tr((x0 + x, y0 + y))
            sheet.text(px + d * s / 2 + 0.8, py + 0.8, tag, 2.5)
        O = tr((x0, y0))                             # origin mark
        _poly(sheet, [(O[0] - 3, O[1]), (O[0] + 6, O[1])])
        _poly(sheet, [(O[0], O[1] - 3), (O[0], O[1] + 6)])
        sheet.text(O[0] - 1.0, O[1] - 1.0, "0", 2.5, "right", "top")
        X, Y = a["x"], a["y"]                        # table: top left corner on the sheet
        cw, rh = [16.0, 22.0, 22.0, 22.0], 5.5
        W = sum(cw)
        n = len(rows) + 1
        _poly(sheet, [(X, Y), (X + W, Y), (X + W, Y - n * rh), (X, Y - n * rh), (X, Y)], "tb")
        for i in range(1, n):
            _poly(sheet, [(X, Y - i * rh), (X + W, Y - i * rh)], "thin")
        xx = X
        for wcol in cw[:-1]:
            xx += wcol
            _poly(sheet, [(xx, Y), (xx, Y - n * rh)], "thin")
        for j, hd in enumerate(["Bohrung", "X", "Y", "Ø"]):
            sheet.text(X + sum(cw[:j]) + cw[j] / 2, Y - rh + 1.4, hd, 2.8, "center", "bottom")
        for i, (tag, x, y, d) in enumerate(rows, 2):
            for j, val in enumerate([tag, fmt(x), fmt(y), fmt(d)]):
                if j == 0:
                    sheet.text(X + cw[0] / 2, Y - i * rh + 1.4, val, 2.8, "center", "bottom")
                else:
                    sheet.text(X + sum(cw[:j + 1]) - 1.5, Y - i * rh + 1.4, val, 2.8, "right", "bottom")
        if not rows:
            sheet.text(X + 2, Y - rh - 4, "keine Bohrungen in dieser Ansicht", 2.8)


GDT = ["Geradheit", "Ebenheit", "Rundheit", "Zylinderform", "Linienprofil", "Flächenprofil", "Parallelität",
       "Rechtwinkligkeit", "Neigung", "Position", "Koaxialität", "Symmetrie", "Rundlauf", "Gesamtlauf"]


def _gdt_sym(sheet, name, x, y):
    """geometric tolerance symbol (ISO 1101), drawn as lines, centre (x, y)"""
    L = lambda pts: _poly(sheet, [(x + px, y + py) for px, py in pts])
    ci = lambda r, cx=0.0, cy=0.0, a0=0.0, a1=2 * math.pi, n=24: [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    if name == "Geradheit":
        L([(-2.4, 0), (2.4, 0)])
    elif name == "Ebenheit":
        L([(-2.6, -1.2), (1.4, -1.2), (2.6, 1.2), (-1.4, 1.2), (-2.6, -1.2)])
    elif name == "Rundheit":
        L(ci(1.9))
    elif name == "Zylinderform":
        L(ci(1.4))
        L([(-2.6, -1.9), (-0.9, 1.9)])
        L([(0.9, -1.9), (2.6, 1.9)])
    elif name == "Linienprofil":
        L(ci(2.2, 0, -1.0, 0, math.pi))
    elif name == "Flächenprofil":
        L(ci(2.2, 0, -1.0, 0, math.pi) + [(2.2, -1.0)])
    elif name == "Parallelität":
        L([(-2.0, -1.9), (-0.4, 1.9)])
        L([(0.4, -1.9), (2.0, 1.9)])
    elif name == "Rechtwinkligkeit":
        L([(-2.3, -1.8), (2.3, -1.8)])
        L([(0, -1.8), (0, 2.0)])
    elif name == "Neigung":
        L([(2.4, -1.6), (-2.4, -1.6), (1.6, 1.8)])
    elif name == "Position":
        L(ci(1.5))
        L([(-2.5, 0), (2.5, 0)])
        L([(0, -2.5), (0, 2.5)])
    elif name == "Koaxialität":
        L(ci(1.1))
        L(ci(2.1))
    elif name == "Symmetrie":
        L([(-1.4, 1.2), (1.4, 1.2)])
        L([(-2.5, 0), (2.5, 0)])
        L([(-1.4, -1.2), (1.4, -1.2)])
    elif name == "Rundlauf":
        L([(-1.8, -1.9), (1.6, 1.7)])
        sheet.arrow(x + 1.6, y + 1.7, math.atan2(3.6, 3.4))
    elif name == "Gesamtlauf":
        L([(-2.6, -1.9), (0.4, -1.9)])
        for o in (-2.6, 0.4):
            L([(o, -1.9), (o + 2.0, 1.7)])
            sheet.arrow(x + o + 2.0, y + 1.7, math.atan2(3.6, 2.0))


def _fcf(sheet, a, P0, Q, sg):
    """feature control frame (Form- und Lagetoleranz, ISO 1101) with leader"""
    cells = [None, str(a.get("tol", "0,1"))] + [str(a.get(k, "")).strip() for k in ("d1", "d2", "d3") if str(a.get(k, "")).strip()]
    hgt = 7.0
    ws = [7.5] + [max(7.0, len(c) * 3.5 * 0.64 + 3.0) for c in cells[1:]]
    W = sum(ws)
    x0 = Q[0] if sg > 0 else Q[0] - W
    y0 = Q[1] - hgt / 2
    _poly(sheet, [P0, Q])
    sheet.arrow(P0[0], P0[1], math.atan2(P0[1] - Q[1], P0[0] - Q[0]))
    _poly(sheet, [(x0, y0), (x0 + W, y0), (x0 + W, y0 + hgt), (x0, y0 + hgt), (x0, y0)], "tb")
    x = x0
    for i, (c, w) in enumerate(zip(cells, ws)):
        if i:
            _poly(sheet, [(x, y0), (x, y0 + hgt)], "thin")
            sheet.text(x + w / 2, y0 + 1.7, c, 3.5, "center", "bottom")
        else:
            _gdt_sym(sheet, a.get("sym", "Position"), x + w / 2, y0 + hgt / 2)
        x += w


def _weld_sym(sheet, kind, x, y, up):
    """elementary weld symbol (ISO 2553) on the reference line at x; up = above the line"""
    d = 1.0 if up else -1.0
    L = lambda pts: _poly(sheet, [(x + px, y + d * py) for px, py in pts])
    h = 4.5
    if kind == "Kehlnaht":
        L([(-2.2, 0), (-2.2, h), (2.3, 0)])
    elif kind == "I-Naht":
        L([(-1.0, 0), (-1.0, h)])
        L([(1.0, 0), (1.0, h)])
    elif kind == "V-Naht":
        L([(-2.6, h), (0, 0), (2.6, h)])
    elif kind == "HV-Naht":
        L([(-1.5, h), (-1.5, 0), (2.4, h)])
    elif kind == "Y-Naht":
        L([(-2.4, h), (0, h * 0.42), (2.4, h)])
        L([(0, 0), (0, h * 0.42)])
    elif kind == "HY-Naht":
        L([(-1.5, h), (-1.5, 0)])
        L([(-1.5, h * 0.42), (2.2, h)])
    elif kind == "U-Naht":
        L([(0, 0), (0, h * 0.35)])
        L([(-2.2 * math.cos(math.pi * i / 12), h - (h * 0.65) * math.sin(math.pi * i / 12)) for i in range(13)])
    elif kind == "Lochnaht":
        L([(-2.6, 0), (-2.6, h * 0.6), (2.6, h * 0.6), (2.6, 0)])
    elif kind == "Punktnaht":
        L([(2.2 * math.cos(2 * math.pi * i / 24), 2.2 + 2.2 * math.sin(2 * math.pi * i / 24)) for i in range(25)])
    elif kind == "Bördelnaht":
        L([(-0.8 - 2.0 * (1 - math.cos(math.pi / 2 * i / 8)), h - 2.0 * (1 - math.sin(math.pi / 2 * i / 8)) - (h - 2.0)) for i in range(9)][::-1] + [(-0.8, 0)])
        L([(0.8 + 2.0 * (1 - math.cos(math.pi / 2 * i / 8)), h - 2.0 * (1 - math.sin(math.pi / 2 * i / 8)) - (h - 2.0)) for i in range(9)][::-1] + [(0.8, 0)])


def _weld(sheet, a, P0, Q, sg):
    """Welding symbol to ISO 2553: arrow line, reference line (+ dashed identification line),
    elementary symbol, a / z size, length, all-around circle, field weld flag, tail with process."""
    kind = a.get("kind", "Kehlnaht")
    size, length, tail = str(a.get("a", "")).strip(), str(a.get("l", "")).strip(), str(a.get("tail", "")).strip()
    other = bool(a.get("other"))                    # weld on the other side: symbol on the dashed line side
    ch = 3.5 * 0.62
    w_size = len(size) * ch + (1.5 if size else 0)
    w_len = len(length) * ch + (1.5 if length else 0)
    W = 3 + w_size + 7 + w_len + 3
    x0, x1 = (Q[0], Q[0] + W) if sg > 0 else (Q[0] - W, Q[0])
    _poly(sheet, [P0, Q])
    sheet.arrow(P0[0], P0[1], math.atan2(P0[1] - Q[1], P0[0] - Q[0]))
    _poly(sheet, [(x0, Q[1]), (x1, Q[1])])
    double = kind in ("Doppelkehlnaht", "X-Naht (Doppel-V)", "K-Naht (Doppel-HV)")
    if not double:                                   # identification line (dashed) below the reference line
        sheet.line([(x0, Q[1] - 1.6), (x1, Q[1] - 1.6)], "hidden")
    xs = x0 + 3 + w_size + 3.5
    base = {"Doppelkehlnaht": "Kehlnaht", "X-Naht (Doppel-V)": "V-Naht", "K-Naht (Doppel-HV)": "HV-Naht"}.get(kind, kind)
    if double:
        _weld_sym(sheet, base, xs, Q[1], True)
        _weld_sym(sheet, base, xs, Q[1], False)
    else:
        _weld_sym(sheet, base, xs, Q[1] - (1.6 if other else 0.0), not other)
    ty = Q[1] + 0.9 if not other or double else Q[1] - 1.6 - 4.4
    if size:
        sheet.text(x0 + 3, ty, size, 3.5)
    if length:
        sheet.text(xs + 3.5 + 1.0, ty, length, 3.5)
    if a.get("around"):                              # weld all around: circle at the knee
        _poly(sheet, [(Q[0] + 1.6 * math.cos(2 * math.pi * i / 20), Q[1] + 1.6 * math.sin(2 * math.pi * i / 20)) for i in range(21)])
    if a.get("field"):                               # field (site) weld: flag at the knee
        _poly(sheet, [(Q[0], Q[1]), (Q[0], Q[1] + 7.5)])
        sheet.fills.append(([(Q[0], Q[1] + 7.5), (Q[0] + sg * 3.5, Q[1] + 6.4), (Q[0], Q[1] + 5.3)], sheet.owner))
    if tail:                                         # tail: process (e.g. 135), quality level, filler
        xe = x1 if sg > 0 else x0
        _poly(sheet, [(xe + sg * 3, Q[1] + 3), (xe, Q[1]), (xe + sg * 3, Q[1] - 3)])
        if sg > 0:
            sheet.text(xe + 4, Q[1] - 1.6, tail, 3.5)
        else:
            sheet.text(xe - 4, Q[1] - 1.6, tail, 3.5, "right", "bottom")


def bom_numbers(bom):
    """v7.4.4: rows of the parts list for the balloons: [(number, text of the row)]"""
    tab = _bom_tab(bom)
    titles = [str(c[0]) for c in tab["cols"]]
    ci = next((i for i, t in enumerate(titles) if t.lower().startswith(("pos", "p.", "item"))), None)
    out = []
    for ri, row in enumerate(tab["rows"]):
        num = str(row[ci]).strip() if ci is not None and ci < len(row) else str(ri + 1)
        if not num:
            continue
        cn = next((i for i, t in enumerate(titles) if t.lower().startswith(("benennung", "part", "bezeichnung", "name"))), None)
        cq = next((i for i, t in enumerate(titles) if t.lower().startswith(("stk", "menge", "qty", "anz"))), None)
        if cn is not None and cn < len(row):
            txt = str(row[cn]).strip()
            if cq is not None and cq < len(row) and str(row[cq]).strip():
                txt += "  (%s Stück)" % str(row[cq]).strip()
        else:
            txt = "  |  ".join(str(v_).strip() for k, v_ in enumerate(row) if k != ci and str(v_).strip())[:70]
        out.append((num, txt))
    return out


def auto_balloons(state, sheet, points, vid=None):
    """Positionsnummern automatisch (Inventor: Automatische Positionsnummern).
    points: [(number, (x, y, z))] - one model point per parts list row. Balloons are set around the view.
    Returns the number of balloons added."""
    views = [v for v in state["views"] if v["kind"] not in (DETAIL, SECTION)]
    v = next((x for x in views if x["id"] == vid), None) or next((x for x in views if is_iso(x["kind"])), None) or (views[0] if views else None)
    if v is None or v["id"] not in sheet.views:
        return 0
    _v, s, g = sheet.views[v["id"]]
    N, X = v["dir"] if v["kind"] == CUSTOM else VIEWS[v["kind"]]
    nv = [float(c) for c in N]
    ln = math.sqrt(sum(c * c for c in nv))
    nv = [c / ln for c in nv]
    lx = math.sqrt(sum(float(c) ** 2 for c in X))
    xv = [float(c) / lx for c in X]
    yv = [nv[1] * xv[2] - nv[2] * xv[1], nv[2] * xv[0] - nv[0] * xv[2], nv[0] * xv[1] - nv[1] * xv[0]]
    have = {str(a.get("n")) for a in state["annos"] if a["t"] == "balloon" and a.get("v") == v["id"]}
    cx, cy = (g.bbox[0] + g.bbox[2]) / 2, (g.bbox[1] + g.bbox[3]) / 2
    rx, ry = g.w / 2 + 14.0 / s, g.h / 2 + 14.0 / s
    items = []
    for num, p in points:
        if str(num) in have:
            continue
        u, w = sum(p[i] * xv[i] for i in range(3)), sum(p[i] * yv[i] for i in range(3))
        if v.get("rot"):
            u, w = rot_pt((u, w), float(v["rot"]))
        items.append((math.atan2(w - cy, u - cx), str(num), u, w))
    items.sort()
    n = len(items)
    angs = [it[0] for it in items]
    gap = min(math.radians(32), 2 * math.pi / max(n, 1) * 0.9)
    for _round in range(60):                         # push balloons apart until none sit on top of each other
        moved = False
        for i in range(n):
            j = (i + 1) % n
            if n < 2:
                break
            d = (angs[j] - angs[i]) % (2 * math.pi) if j != 0 else (angs[0] + 2 * math.pi - angs[-1])
            if d < gap - 1e-6:
                angs[i] -= (gap - d) / 2
                angs[j] += (gap - d) / 2
                moved = True
        if not moved:
            break
    for i, (ang, num, u, w) in enumerate(items):
        ang2 = angs[i]
        k = 1.0 / max(abs(math.cos(ang2)) / rx, abs(math.sin(ang2)) / ry)
        state["annos"].append({"t": "balloon", "v": v["id"], "p": [u, w], "n": num,
                               "pos": [cx + k * math.cos(ang2), cy + k * math.sin(ang2)], "autob": True})
    return n


# --------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------
def render_to_axes(sheet, ax):
    from matplotlib.patches import Polygon
    fw, fh = ax.figure.get_size_inches()
    k = min(fw * 25.4 / sheet.W, fh * 25.4 / sheet.H)
    ax.clear()
    ax.set_xlim(0, sheet.W)
    ax.set_ylim(0, sheet.H)
    ax.set_aspect("equal")
    ax.axis("off")
    pt = 72.0 / 25.4 * k
    dash = {"hidden": (3.0, 1.2), "center": (10.0, 1.5, 1.0, 1.5)}
    for cs, fn, _o in getattr(sheet, "images", []):      # v7.4.3: pictures first, the lines lie on top
        try:
            import matplotlib.image as _mi
            im = _mi.imread(img_path(fn))
            xs, ys = [q[0] for q in cs], [q[1] for q in cs]
            ang_ = math.degrees(math.atan2(cs[1][1] - cs[0][1], cs[1][0] - cs[0][0]))
            k90 = int(round(ang_ / 90.0)) % 4
            if k90:
                import numpy as _np
                im = _np.rot90(im, k90)
            ax.imshow(im, extent=(min(xs), max(xs), min(ys), max(ys)), zorder=(6 if str(fn).startswith(STAMP) else 0), aspect="auto", interpolation="bilinear")
        except Exception:
            pass
    ax.set_xlim(0, sheet.W)
    ax.set_ylim(0, sheet.H)
    lcol, fcol, tcol = getattr(sheet, "lcol", {}), getattr(sheet, "fcol", {}), getattr(sheet, "tcol", {})
    under, lwid = getattr(sheet, "under", set()), getattr(sheet, "lwid", {})
    for i_, (poly, _o) in enumerate(sheet.fills):           # v7.6.0: areas of PDF drawings under the lines
        if i_ in under:
            ax.add_patch(Polygon(poly, closed=True, facecolor=fcol.get(i_, "black"), edgecolor="none", zorder=0.5))
    for i_, (pts, kind, _o) in enumerate(sheet.lines):
        lw = (lwid[i_] if i_ in lwid else LW.get(kind, 0.25)) * pt
        ls = "-"
        if kind in dash:
            ls = (0, tuple(x * pt / lw for x in dash[kind]))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=lcol.get(i_, "black"), linewidth=lw,
                linestyle=ls, solid_capstyle="round", dash_capstyle="butt")
    for i_, (poly, _o) in enumerate(sheet.fills):
        if i_ not in under:
            ax.add_patch(Polygon(poly, closed=True, facecolor=fcol.get(i_, "black"), edgecolor="none"))
    for i_, (x, y, s, h, ha, va, rot, _o) in enumerate(sheet.texts):
        ax.text(x, y, s, fontsize=h * pt / 0.72, ha=ha, va=va, rotation=rot, color=tcol.get(i_, "black"),
                family="DejaVu Sans", rotation_mode="anchor")


def _mpl_figure(sheet):
    from matplotlib.figure import Figure
    fig = Figure(figsize=(sheet.W / 25.4, sheet.H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    render_to_axes(sheet, ax)
    return fig


def export_pdf(sheet, path):
    _mpl_figure(sheet).savefig(path, format="pdf")


def export_pdf_multi(sheets, path):
    """all sheets of a drawing in one PDF (v5.7.0)"""
    from matplotlib.backends.backend_pdf import PdfPages
    with PdfPages(path) as pdf:
        for sh in sheets:
            pdf.savefig(_mpl_figure(sh))


def export_svg(sheet, path):
    _mpl_figure(sheet).savefig(path, format="svg")


def export_png(sheet, path, dpi=150):
    _mpl_figure(sheet).savefig(path, format="png", dpi=dpi, facecolor="white")


def to_dxf_doc(sheet, version="R2010"):
    import ezdxf
    from ezdxf.enums import TextEntityAlignment
    doc = ezdxf.new(version, setup=True)
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LTSCALE"] = 1.0
    if "PACAD_VERDECKT" not in doc.linetypes:
        doc.linetypes.add("PACAD_VERDECKT", pattern=[4.2, 3.0, -1.2], description="__ __ __")
    if "PACAD_MITTE" not in doc.linetypes:
        doc.linetypes.add("PACAD_MITTE", pattern=[14.0, 10.0, -1.5, 1.0, -1.5], description="____ . ____")
    layers = {
        "thick": ("SICHTBAR", 7, "Continuous", 50),
        "thin": ("DUENN", 7, "Continuous", 25),
        "hidden": ("VERDECKT", 3, "PACAD_VERDECKT", 25),
        "center": ("MITTELLINIE", 1, "PACAD_MITTE", 25),
        "dim": ("BEMASSUNG", 4, "Continuous", 25),
        "frame": ("RAHMEN", 7, "Continuous", 70),
        "tb": ("SCHRIFTFELD", 7, "Continuous", 35),
    }
    for name, col, lt, lw in layers.values():
        if name not in doc.layers:
            doc.layers.add(name, color=col, linetype=lt, lineweight=lw)
    if "TEXT" not in doc.layers:
        doc.layers.add("TEXT", color=7)
    msp = doc.modelspace()
    lcol, fcol, tcol = getattr(sheet, "lcol", {}), getattr(sheet, "fcol", {}), getattr(sheet, "tcol", {})

    def tc(c):                                   # v7.6.0: colour of single elements as true colour
        try:
            c = c.lstrip("#")
            return {"true_color": int(c[0:2], 16) << 16 | int(c[2:4], 16) << 8 | int(c[4:6], 16)}
        except Exception:
            return {}
    for i_, (pts, kind, _o) in enumerate(sheet.lines):
        lay = layers.get(kind, layers["thin"])[0]
        at = dict({"layer": lay}, **(tc(lcol[i_]) if i_ in lcol else {}))
        if len(pts) == 2:
            msp.add_line(pts[0], pts[1], dxfattribs=at)
        else:
            msp.add_lwpolyline(pts, dxfattribs=at)
    for i_, (poly, _o) in enumerate(sheet.fills):
        at = dict({"layer": "BEMASSUNG"}, **(tc(fcol[i_]) if i_ in fcol else {}))
        if len(poly) == 3:
            a, b, c = poly
            msp.add_solid([a, b, c, c], dxfattribs=at)
        elif i_ in fcol:
            h_ = msp.add_hatch(dxfattribs=at)
            h_.paths.add_polyline_path(poly, is_closed=True)
        else:
            msp.add_lwpolyline(poly, close=True, dxfattribs=at)
    align = {("left", "bottom"): TextEntityAlignment.BOTTOM_LEFT,
             ("center", "bottom"): TextEntityAlignment.BOTTOM_CENTER,
             ("left", "center"): TextEntityAlignment.MIDDLE_LEFT,
             ("center", "center"): TextEntityAlignment.MIDDLE_CENTER,
             ("right", "bottom"): TextEntityAlignment.BOTTOM_RIGHT,
             ("right", "center"): TextEntityAlignment.MIDDLE_RIGHT}
    for i_, (x, y, s, h, ha, va, rot, _o) in enumerate(sheet.texts):
        txt = msp.add_text(s.replace("Ø", "%%c"),
                           dxfattribs=dict({"layer": "TEXT", "height": h, "rotation": rot}, **(tc(tcol[i_]) if i_ in tcol else {})))
        txt.set_placement((x, y), align=align.get((ha, va), TextEntityAlignment.BOTTOM_LEFT))
    return doc


def export_dxf(sheet, path):
    to_dxf_doc(sheet).saveas(path)


def export_dwg(sheet, path, version="R2018", oda=None):
    import pacad_io
    pacad_io.write_dwg(to_dxf_doc(sheet), path, version, oda)


def make_drawing(shape, info, fmt_name="A3", scale="auto", views=None,
                 hidden=True, dims=True, centerlines=True, iso=True):
    """One-shot helper (used by phone interface and tests)."""
    st = new_state()
    st["fmt"] = fmt_name
    st["scale"] = scale
    st["hidden"] = hidden
    st["center"] = centerlines
    st["auto_dims"] = dims
    st["want"] = list(views or ORTHO) + (["Isometrie"] if iso else [])
    auto_layout(shape, st)
    sheet = build_sheet(shape, st, info)
    return sheet, fmt_scale(st["scale_used"])
