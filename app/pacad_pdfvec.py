# -*- coding: utf-8 -*-
# PA CAD - pacad_pdfvec.py
# Version : 7.6.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : PDF drawings as vector geometry (v7.6.0). Reads the drawing commands of a PDF page with PDFium
#           (pypdfium2, ships with PA CAD) - lines, Bezier curves, filled areas, texts, nested forms - and turns
#           them into single elements in mm on the paper:
#             line / polyline (with line weight thick / thin and dash pattern hidden / center),
#             circle and arc (Bezier curves that lie on a circle are recognised: holes keep their diameter),
#             filled area (arrow heads, hatches), text (position, height, rotation).
#           The drawing scale is read from the title block ("Maßstab 1:5", "M 1:10", "Scale 2:1").
#           Writers: PA CAD drawing elements (annos) and DXF (for the sketch and the plan viewer).
import math
import os
import re
import ctypes

PT = 25.4 / 72.0                       # PDF point -> mm

SEG_LINE, SEG_BEZ, SEG_MOVE = 0, 1, 2  # FPDF_SEGMENT_LINETO, _BEZIERTO, _MOVETO
OBJ_TEXT, OBJ_PATH, OBJ_IMAGE, OBJ_SHADING, OBJ_FORM = 1, 2, 3, 4, 5


class Prim(object):
    """neutral result: everything in mm on the paper, origin bottom left of the page"""

    def __init__(self):
        self.lines = []      # (pts, kind, colour, width mm)      kind: thick / thin / hidden / center; colour None = black
        self.circles = []    # (cx, cy, r, kind, colour, width)
        self.arcs = []       # (cx, cy, r, a0, a1, kind, colour, width)   degrees, counter-clockwise from a0 to a1
        self.fills = []      # (pts, colour)
        self.texts = []      # (x, y, s, h, rot, colour)
        self.images = []     # (pts top-left, top-right, bottom-right, bottom-left, picture file)
        self.w = self.h = 0.0
        self.scale = None    # (n, d) read from the drawing, or None

    def count(self):
        return len(self.lines) + len(self.circles) + len(self.arcs) + len(self.fills) + len(self.texts) + len(self.images)


def _hex(c):
    """(r, g, b, a) -> '#rrggbb' (transparency blended onto white paper), None for black (the default of the drawing)"""
    if c is None:
        return None
    if len(c) > 3 and c[3] < 255:
        al = c[3] / 255.0
        c = tuple(int(round(255 - al * (255 - v))) for v in c[:3]) + (255,)
    if c[0] < 12 and c[1] < 12 and c[2] < 12:
        return None
    return "#%02x%02x%02x" % (min(255, c[0]), min(255, c[1]), min(255, c[2]))


def _mul(m1, m2):
    """m1 applied first, then m2 (PDF matrices a b c d e f)"""
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (a1 * a2 + b1 * c2, a1 * b2 + b1 * d2, c1 * a2 + d1 * c2, c1 * b2 + d1 * d2,
            e1 * a2 + f1 * c2 + e2, e1 * b2 + f1 * d2 + f2)


def _ap(m, x, y):
    return (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])


def _circle3(p, q, r_):
    """circle through three points -> (cx, cy, r) or None"""
    ax, ay = p
    bx, by = q
    cx, cy = r_
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return None
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    return ux, uy, math.hypot(ax - ux, ay - uy)


def _bez(p0, p1, p2, p3, t):
    u = 1.0 - t
    return (u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
            u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1])


def _bez_arc(p0, p1, p2, p3):
    """Bezier on a circle -> (cx, cy, r, a0, sweep) with sweep signed (degrees), else None"""
    m = _bez(p0, p1, p2, p3, 0.5)
    c = _circle3(p0, m, p3)
    if c is None:
        return None
    cx, cy, r = c
    if r < 0.05 or r > 5000:
        return None
    tol = max(0.01, 0.003 * r)
    for t in (0.15, 0.3, 0.7, 0.85):
        q = _bez(p0, p1, p2, p3, t)
        if abs(math.hypot(q[0] - cx, q[1] - cy) - r) > tol:
            return None
    a0 = math.degrees(math.atan2(p0[1] - cy, p0[0] - cx))
    am = math.degrees(math.atan2(m[1] - cy, m[0] - cx))
    a3 = math.degrees(math.atan2(p3[1] - cy, p3[0] - cx))
    s1 = (am - a0 + 540) % 360 - 180
    s2 = (a3 - am + 540) % 360 - 180
    sweep = s1 + s2
    if abs(sweep) > 200 or abs(sweep) < 0.2:
        return None
    return cx, cy, r, a0, sweep


def _poly_circle(pts):
    """polyline whose points all lie on a circle (circles exported as many short lines) -> (cx, cy, r, a0, a1) with
    a0 = None for a full circle, else None"""
    n = len(pts)
    if n < 9:
        return None
    c = _circle3(pts[0], pts[n // 3], pts[(2 * n) // 3])
    if c is None:
        return None
    cx, cy, r = c
    if r < 0.2 or r > 2000:
        return None
    tol = max(0.01, 0.004 * r)
    for p in pts:
        if abs(math.hypot(p[0] - cx, p[1] - cy) - r) > tol:
            return None
    seg = max(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    if seg > 0.6 * r:                                  # coarse polygon (hexagon ...), no circle
        return None
    ang = [math.degrees(math.atan2(p[1] - cy, p[0] - cx)) for p in pts]
    sw = sum((b - a + 540) % 360 - 180 for a, b in zip(ang, ang[1:]))
    if abs(sw) >= 358.0:
        return cx, cy, r, None, None
    if sw > 0:
        return cx, cy, r, ang[0] % 360, (ang[0] + sw) % 360
    return cx, cy, r, (ang[0] + sw) % 360, ang[0] % 360


def _flatten(p0, p1, p2, p3, n=12):
    return [_bez(p0, p1, p2, p3, i / float(n)) for i in range(1, n + 1)]


class _Reader(object):
    def __init__(self, pdf, page):
        import pypdfium2.raw as R
        self.R = R
        self.pdf = pdf
        self.page = page
        self.nimg = 0
        self.tp = page.get_textpage()
        self.prim = Prim()

    # ---- colours / styles
    def _rgba(self, obj, stroke):
        R = self.R
        r, g, b, a = ctypes.c_uint(), ctypes.c_uint(), ctypes.c_uint(), ctypes.c_uint()
        fn = R.FPDFPageObj_GetStrokeColor if stroke else R.FPDFPageObj_GetFillColor
        if not fn(obj, r, g, b, a):
            return (0, 0, 0, 255)
        return (r.value, g.value, b.value, a.value)

    def _kind(self, obj, msc):
        R = self.R
        w = ctypes.c_float()
        width = w.value * msc * PT if R.FPDFPageObj_GetStrokeWidth(obj, w) else 0.25
        self.width = max(0.05, width)
        kind = "thick" if width >= 0.42 else "thin"
        try:
            n = R.FPDFPageObj_GetDashCount(obj)
        except Exception:
            n = 0
        if n and n > 0:
            arr = (ctypes.c_float * n)()
            pat = []
            if R.FPDFPageObj_GetDashArray(obj, arr, n):
                pat = [x * msc * PT for x in arr]
            kind = "center" if len(pat) >= 4 or (pat and max(pat) > 6 * max(0.05, min(pat))) else "hidden"
        return kind

    # ---- objects
    def walk(self, m_page):
        R = self.R
        n = R.FPDFPage_CountObjects(self.page.raw)
        for i in range(n):
            self.obj(R.FPDFPage_GetObject(self.page.raw, i), m_page)

    def obj(self, o, m_parent):
        R = self.R
        t = R.FPDFPageObj_GetType(o)
        fm = R.FS_MATRIX()
        if R.FPDFPageObj_GetMatrix(o, fm):
            m_o = (fm.a, fm.b, fm.c, fm.d, fm.e, fm.f)
        else:
            m_o = (1, 0, 0, 1, 0, 0)
        if t == OBJ_FORM:
            m = _mul(m_o, m_parent)
            for i in range(R.FPDFFormObj_CountObjects(o)):
                self.obj(R.FPDFFormObj_GetObject(o, i), m)
        elif t == OBJ_PATH:
            self.path(o, _mul(m_o, m_parent))
        elif t == OBJ_TEXT:
            pass                                            # texts: read character by character (chars_to_texts)
        elif t == OBJ_IMAGE:
            self.image(o, _mul(m_o, m_parent))

    def image(self, o, m):
        """picture of the page: as rendered (masks and colours applied) into the picture folder of PA CAD"""
        try:
            import pypdfium2 as pdfium
            import hashlib
            R = self.R
            bm = R.FPDFImageObj_GetRenderedBitmap(self.pdf.raw, self.page.raw, o)
            if not bm:
                return
            im = pdfium.PdfBitmap.from_raw(bm).to_pil()
            if im.width < 2 or im.height < 2:
                return
            d = os.path.join(os.path.expanduser("~"), ".pa_cad", "bilder")
            os.makedirs(d, exist_ok=True)
            key = hashlib.sha1(im.tobytes()[:2000000] + ("%dx%d" % im.size).encode()).hexdigest()[:16]
            fn = os.path.join(d, "pdfbild_%s.png" % key)
            if not os.path.isfile(fn):
                im.save(fn)
            q = lambda x, y: (_ap(m, x, y)[0] * PT, _ap(m, x, y)[1] * PT)
            self.prim.images.append(([q(0, 1), q(1, 1), q(1, 0), q(0, 0)], fn))
        except Exception:
            pass

    def path(self, o, m):
        R = self.R
        fill_mode, stroke = ctypes.c_int(), ctypes.c_int()
        if not R.FPDFPath_GetDrawMode(o, fill_mode, stroke):
            return
        stroke, fill = bool(stroke.value), fill_mode.value != 0
        if not stroke and not fill:
            return                                      # clipping path / invisible
        msc = math.sqrt(abs(m[0] * m[3] - m[1] * m[2])) or 1.0
        white = lambda c: c[3] == 0 or (c[0] >= 250 and c[1] >= 250 and c[2] >= 250)
        scol = self._rgba(o, True) if stroke else (0, 0, 0, 0)
        fcol = self._rgba(o, False) if fill else (0, 0, 0, 0)
        if stroke and white(scol):
            stroke = False                              # white lines: masks, invisible
        if fill and white(fcol):
            fill = False                                # white areas: masks, background
        if not stroke and not fill:
            return
        self.width = 0.25
        kind = self._kind(o, msc) if stroke else "thin"
        self.col = _hex(scol)
        fhex = _hex(fcol)
        subs, cur = [], None
        n = R.FPDFPath_CountSegments(o)
        px, py = ctypes.c_float(), ctypes.c_float()
        bz = []
        for i in range(n):
            sg = R.FPDFPath_GetPathSegment(o, i)
            if not R.FPDFPathSegment_GetPoint(sg, px, py):
                continue
            x, y = _ap(m, px.value, py.value)
            p = (x * PT, y * PT)
            st = R.FPDFPathSegment_GetType(sg)
            if st == SEG_MOVE or cur is None:
                cur = {"start": p, "segs": [], "closed": False}
                subs.append(cur)
                last = p
            elif st == SEG_LINE:
                cur["segs"].append(("L", last, p))
                last = p
            elif st == SEG_BEZ:
                bz.append(p)
                if len(bz) == 3:
                    cur["segs"].append(("C", last, bz[0], bz[1], bz[2]))
                    last = bz[2]
                    bz = []
            if R.FPDFPathSegment_GetClose(sg) and cur is not None:
                if math.hypot(last[0] - cur["start"][0], last[1] - cur["start"][1]) > 1e-6:
                    cur["segs"].append(("L", last, cur["start"]))
                    last = cur["start"]
                cur["closed"] = True
        for sp in subs:
            if not sp["segs"]:
                continue
            if fill:
                pts = [sp["start"]]
                for s in sp["segs"]:
                    pts.extend([s[-1]] if s[0] == "L" else _flatten(*s[1:], n=8))
                if len(pts) >= 3:
                    self.prim.fills.append((pts, fhex))
            if stroke:
                self.sub(sp, kind)

    def sub(self, sp, kind):
        """one sub path -> lines, arcs and circles"""
        P = self.prim
        run = []                       # current polyline

        def flush():
            if len(run) >= 2:
                c = _poly_circle(run)
                if c is None:
                    P.lines.append((list(run), kind, self.col, round(self.width, 3)))
                elif c[3] is None:
                    P.circles.append((c[0], c[1], c[2], kind, self.col, round(self.width, 3)))
                else:
                    P.arcs.append((c[0], c[1], c[2], c[3], c[4], kind, self.col, round(self.width, 3)))
            del run[:]
        arcs = []                      # consecutive arc pieces: [cx, cy, r, a0, sweep]
        for s in sp["segs"]:
            if s[0] == "C":
                a = _bez_arc(*s[1:])
                if a is not None:
                    if arcs and abs(arcs[-1][0] - a[0]) < max(0.02, 0.004 * a[2]) and abs(arcs[-1][1] - a[1]) < max(0.02, 0.004 * a[2]) \
                            and abs(arcs[-1][2] - a[2]) < max(0.02, 0.004 * a[2]) and (arcs[-1][4] > 0) == (a[4] > 0):
                        arcs[-1][4] += a[4]
                    else:
                        self._arcs_out(arcs, kind)
                        flush()
                        arcs = [list(a)]
                    continue
                self._arcs_out(arcs, kind)
                arcs = []
                if not run:
                    run.append(s[1])
                run.extend(_flatten(*s[1:]))
            else:
                if arcs:
                    self._arcs_out(arcs, kind)
                    arcs = []
                if math.hypot(s[2][0] - s[1][0], s[2][1] - s[1][1]) < 1e-6:
                    continue
                if not run:
                    run.append(s[1])
                run.append(s[2])
        self._arcs_out(arcs, kind)
        flush()

    def _arcs_out(self, arcs, kind):
        for cx, cy, r, a0, sweep in arcs:
            if abs(sweep) >= 359.0:
                self.prim.circles.append((cx, cy, r, kind, self.col, round(self.width, 3)))
            elif sweep > 0:
                self.prim.arcs.append((cx, cy, r, a0 % 360, (a0 + sweep) % 360, kind, self.col, round(self.width, 3)))
            else:
                self.prim.arcs.append((cx, cy, r, (a0 + sweep) % 360, a0 % 360, kind, self.col, round(self.width, 3)))
        del arcs[:]

    def text(self, o, m):
        R = self.R
        n = R.FPDFTextObj_GetText(o, self.tp.raw, None, 0)
        if n <= 2:
            return
        buf = ctypes.create_string_buffer(n * 2)
        R.FPDFTextObj_GetText(o, self.tp.raw, ctypes.cast(buf, ctypes.POINTER(ctypes.c_ushort)), n)
        s = buf.raw[:(n - 1) * 2].decode("utf-16-le", "ignore").replace("\r", " ").replace("\n", " ").replace("\x00", "")
        s = s.strip()
        if not s:
            return
        fs = ctypes.c_float()
        size = fs.value if R.FPDFTextObj_GetFontSize(o, fs) else 10.0
        hy = math.hypot(m[2], m[3]) * size * PT          # em size in mm
        x, y = _ap(m, 0.0, 0.0)
        rot = math.degrees(math.atan2(m[1], m[0]))
        self.prim.texts.append((x * PT, y * PT, s, round(0.7 * hy, 3), round(rot, 2), None))


def chars_to_texts(page, m_page):
    """texts of the page from its characters, joined to words / lines: many PDF writers put every letter in its own
    object. Characters with the same base line, angle and size that follow each other close enough belong together."""
    import pypdfium2.raw as R
    tp = page.get_textpage()
    n = R.FPDFText_CountChars(tp.raw)
    ox, oy = ctypes.c_double(), ctypes.c_double()
    L, Rr, B, T = ctypes.c_double(), ctypes.c_double(), ctypes.c_double(), ctypes.c_double()
    chars = []
    for i in range(n):
        u = R.FPDFText_GetUnicode(tp.raw, i)
        if u in (0, 0xFFFE, 0xFFFF):
            continue
        ch = chr(u) if u != 0xE088 else "-"           # hyphen that some fonts map into the private area
        if ch in "\r\n":
            continue                                    # line breaks come from the position (PDFium adds some that are none)
        size = R.FPDFText_GetFontSize(tp.raw, i) or 10.0
        ang = None
        if hasattr(R, "FPDFText_GetTextObject"):       # direction from the matrix of the text object (reliable also for mirrored matrices)
            to = R.FPDFText_GetTextObject(tp.raw, i)
            fm = R.FS_MATRIX()
            if to and R.FPDFPageObj_GetMatrix(to, fm):
                mm_ = _mul((fm.a, fm.b, fm.c, fm.d, 0, 0), (m_page[0], m_page[1], m_page[2], m_page[3], 0, 0))
                ang = math.degrees(math.atan2(mm_[1], mm_[0])) % 360.0
        if ang is None:
            a_ = R.FPDFText_GetCharAngle(tp.raw, i)
            ang = (360.0 - math.degrees(a_)) % 360.0 if a_ and a_ > 0 else 0.0
        if not R.FPDFText_GetCharOrigin(tp.raw, i, ox, oy):
            continue
        R.FPDFText_GetCharBox(tp.raw, i, L, Rr, B, T)
        x, y = _ap(m_page, ox.value, oy.value)
        gen = bool(R.FPDFText_IsGenerated(tp.raw, i)) if hasattr(R, "FPDFText_IsGenerated") else False
        bw, bh = (Rr.value - L.value) * PT, (T.value - B.value) * PT
        lr = R.FS_RECTF()
        if hasattr(R, "FPDFText_GetLooseCharBox") and R.FPDFText_GetLooseCharBox(tp.raw, i, lr):
            lh = abs(lr.top - lr.bottom) * PT if abs(math.sin(math.radians(ang))) <= 0.7 else abs(lr.right - lr.left) * PT
            if lh > 0.05:
                size = lh / 1.15 / PT                  # em from ascent + descent of the font (sizes in the file may be scaled)
        sn = abs(math.sin(math.radians(ang)))
        along_w, cap = (bh, bw) if sn > 0.7 else (bw, bh)          # box is axis-parallel: swap for upright texts
        tcr, tcg, tcb, tca = ctypes.c_uint(), ctypes.c_uint(), ctypes.c_uint(), ctypes.c_uint()
        tcol = _hex((tcr.value, tcg.value, tcb.value, 255)) if R.FPDFText_GetFillColor(tp.raw, i, tcr, tcg, tcb, tca) else None
        chars.append((ch, x * PT, y * PT, size * PT, ang, along_w, gen, cap, tcol))
    texts, cur = [], None

    def close():
        if cur and cur["s"].strip():
            a_ = cur["ang"]
            hh = cur["cap"] if cur["cap"] > 0 else 0.7 * cur["h"]
            texts.append((cur["x"], cur["y"], cur["s"].strip(), round(hh, 3), round(a_ if a_ <= 180 else a_ - 360, 2), cur["col"]))
    for c in chars:
        if c is None:
            close()
            cur = None
            continue
        ch, x, y, h, ang, wch, gen, cap, tcol = c
        if ch.isspace():                                # spaces (often generated, without a sensible position): only a gap
            if cur is not None and not cur["s"].endswith(" "):
                cur["s"] += " "
            continue
        if cur is not None and cur.get("cap", 0) > 0:
            h = cur["h"]                                   # em size of the run from its glyphs (sizes in the file may be off)
        elif cap > 0 and ch.isalnum():
            h = min(h, cap / 0.68) if h > 0 else cap / 0.68
        if cur is not None:
            ca, sa = math.cos(math.radians(cur["ang"])), math.sin(math.radians(cur["ang"]))
            dx, dy = x - cur["ex"], y - cur["ey"]
            along, across = dx * ca + dy * sa, -dx * sa + dy * ca
            lim = 1.6 * cur["h"] if cur["s"].endswith(" ") else 1.2 * cur["h"]
            same = tcol == cur["col"] and abs(ang - cur["ang"]) < 2 and abs(h - cur["h"]) < 0.3 * cur["h"] and abs(across) < 0.25 * cur["h"] and -0.3 * cur["h"] < along < lim
            if not same:
                close()
                cur = None
            elif along > 0.5 * cur["h"] and not cur["s"].endswith(" ") and ch != " ":
                cur["s"] += " "
        if cur is None:
            if ch == " ":
                continue
            cur = {"x": x, "y": y, "s": "", "h": h, "ang": ang, "ex": x, "ey": y, "cap": 0.0, "col": tcol}
        cur["s"] += ch
        if ch.isalnum() and cap > cur["cap"]:
            cur["cap"] = cap
        adv = wch if wch > 0 else 0.5 * h
        cur["ex"] = x + adv * math.cos(math.radians(ang))
        cur["ey"] = y + adv * math.sin(math.radians(ang))
    close()
    return texts


def _page_matrix(page):
    """page space -> displayed page (crop box at 0/0, page rotation applied); returns (matrix, w_pt, h_pt)"""
    l, b, r, t = page.get_cropbox()
    W, H = r - l, t - b
    rot = page.get_rotation() % 360
    m = (1, 0, 0, 1, -l, -b)
    if rot == 90:
        m = _mul(m, (0, -1, 1, 0, 0, W))
        W, H = H, W
    elif rot == 180:
        m = _mul(m, (-1, 0, 0, -1, W, H))
    elif rot == 270:
        m = _mul(m, (0, 1, -1, 0, H, 0))
        W, H = H, W
    return m, W, H


SCALE_RX = re.compile(r"(?<![\d.,])(\d{1,3}(?:[.,]\d+)?)\s*:\s*(\d{1,4}(?:[.,]\d+)?)(?![\d.,:])")


def detect_scale(texts):
    """drawing scale from the texts of the page -> (n, d) or None. Prefers a text right of / below 'Maßstab' / 'M' / 'Scale'."""
    labels = [t for t in texts if re.fullmatch(r"(?i)\s*(ma(ß|ss)stab|m\.?|scale|massst\.?)\s*:?\s*", t[2])]
    cands = []
    for t in texts:
        s = t[2]
        mm = SCALE_RX.search(s)
        if not mm:
            continue
        try:
            n_ = float(mm.group(1).replace(",", "."))
            d_ = float(mm.group(2).replace(",", "."))
        except ValueError:
            continue
        if n_ <= 0 or d_ <= 0 or not (n_ == 1 or d_ == 1) or max(n_, d_) > 1000:
            continue
        if re.search(r"\d{1,2}:\d{2}(:\d{2})?", s) and ("uhr" in s.lower() or s.count(":") > 1):
            continue                                       # a time of day
        score = 0
        if re.search(r"(?i)(ma(ß|ss)stab|\bm\b|scale)", s):
            score += 3
        for lb in labels:
            if 0 <= t[0] - lb[0] < 60 and abs(t[1] - lb[1]) < 12:
                score += 2
            if abs(t[0] - lb[0]) < 25 and 0 < lb[1] - t[1] < 12:
                score += 2
        cands.append((score, (n_, d_)))
    if not cands:
        return None
    cands.sort(key=lambda c: -c[0])
    n_, d_ = cands[0][1]
    return (int(n_) if n_ == int(n_) else n_, int(d_) if d_ == int(d_) else d_)


def _area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2.0


def _sample_fills(page, P):
    """areas PDFium reports as black although they are filled with a pattern or gradient: colour from the rendered page"""
    big = [i for i, (pts, col) in enumerate(P.fills) if col is None and _area(pts) > 25.0]
    if not big:
        return
    try:
        im = page.render(scale=4.0 * 25.4 / 72.0).to_pil().convert("RGB")
        W, H = im.size
        for i in big:
            pts, _c = P.fills[i]
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            px, py = int(cx * 4.0), int(H - cy * 4.0)
            if 0 <= px < W and 0 <= py < H:
                c = im.getpixel((px, py))
                P.fills[i] = (pts, _hex((c[0], c[1], c[2], 255)))
    except Exception:
        pass


def page_count(path):
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(path)
    try:
        return len(pdf)
    finally:
        pdf.close()


def read_page(path, index=0):
    """vector content of one PDF page -> Prim (mm, origin bottom left)"""
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(path)
    try:
        page = pdf[index]
        m, W, H = _page_matrix(page)
        rd = _Reader(pdf, page)
        rd.walk(m)
        P = rd.prim
        try:
            P.texts = chars_to_texts(page, m)
        except Exception:
            P.texts = []
        P.w, P.h = W * PT, H * PT
        P.scale = detect_scale(P.texts)
        _sample_fills(page, P)
        return P
    finally:
        pdf.close()


# ---------------------------------------------------------------- writers
def arc_pts(cx, cy, r, a0, a1, n=None):
    sw = (a1 - a0) % 360 or 360
    n = n or max(6, int(sw / 6))
    return [(cx + r * math.cos(math.radians(a0 + sw * i / n)), cy + r * math.sin(math.radians(a0 + sw * i / n))) for i in range(n + 1)]


def to_annos(P, ox=0.0, oy=0.0):
    """PA CAD drawing elements (free on the sheet, paper mm) with colour and line width of the PDF"""
    out = []
    q = lambda p: [round(ox + p[0], 4), round(oy + p[1], 4)]

    def put(a, col, lw=None):
        if col:
            a["col"] = col
        if lw:
            a["lw"] = lw
        out.append(a)
    for pts, fn in P.images:
        out.append({"t": "img", "pts": [q(p) for p in pts], "file": fn})
    for pts, col in P.fills:
        a = {"t": "fill", "pts": [q(p) for p in pts]}
        if col:
            a["under"] = True                    # coloured areas lie under the lines (headers, rooms)
        put(a, col)
    for pts, kind, col, lw in P.lines:
        if len(pts) == 2:
            put({"t": "line", "p1": q(pts[0]), "p2": q(pts[1]), "kind": kind}, col, lw)
        else:
            put({"t": "pl", "pts": [q(p) for p in pts], "kind": kind}, col, lw)
    for cx, cy, r, kind, col, lw in P.circles:
        put({"t": "geo", "g": "circ", "c": q((cx, cy)), "r": round(r, 4), "kind": kind}, col, lw)
    for cx, cy, r, a0, a1, kind, col, lw in P.arcs:
        put({"t": "geo", "g": "arc", "c": q((cx, cy)), "r": round(r, 4), "a0": round(a0, 3), "a1": round(a1, 3), "kind": kind}, col, lw)
    for x, y, s, h, rot, col in P.texts:
        if h >= 0.4:
            put({"t": "text", "x": round(ox + x, 4), "y": round(oy + y, 4), "s": s, "h": h, "ha": "left", "rot": rot}, col)
    return out


def to_dxf(P, path, k=1.0):
    """DXF file; k = factor paper mm -> model mm (scale denominator for a drawing 1:k)"""
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    lw = {"thick": 50, "thin": 25, "hidden": 25, "center": 25}
    lt = {"hidden": "DASHED", "center": "CENTER"}
    att = lambda kind: dict({"lineweight": lw.get(kind, 25)}, **({"linetype": lt[kind]} if kind in lt else {}))
    S = lambda p: (p[0] * k, p[1] * k)
    for pts, kind, _c, _w in P.lines:
        if len(pts) == 2:
            msp.add_line(S(pts[0]), S(pts[1]), dxfattribs=att(kind))
        else:
            msp.add_lwpolyline([S(p) for p in pts], dxfattribs=att(kind))
    for cx, cy, r, kind, _c, _w in P.circles:
        msp.add_circle(S((cx, cy)), r * k, dxfattribs=att(kind))
    for cx, cy, r, a0, a1, kind, _c, _w in P.arcs:
        msp.add_arc(S((cx, cy)), r * k, a0, a1, dxfattribs=att(kind))
    for pts, _c in P.fills:
        h = msp.add_hatch(color=7)
        h.paths.add_polyline_path([S(p) for p in pts], is_closed=True)
    for x, y, s, h, rot, _c in P.texts:
        if h >= 0.4:
            msp.add_text(s, height=h * k, rotation=rot, dxfattribs={"insert": S((x, y))})
    doc.saveas(path)
    return path


def cache_dxf(path, index, k=1.0):
    """DXF of one PDF page in the cache of PA CAD (the original PDF is not touched) -> path"""
    d = os.path.join(os.path.expanduser("~"), ".pa_cad", "pdf_vektor")
    os.makedirs(d, exist_ok=True)
    stem = os.path.splitext(os.path.basename(path))[0]
    out = os.path.join(d, "%s_Seite%d%s.dxf" % (stem, index + 1, "" if k == 1 else "_1zu%s" % ("%g" % k)))
    to_dxf(read_page(path, index), out, k)
    return out
