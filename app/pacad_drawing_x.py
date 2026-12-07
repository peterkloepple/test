# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# ---------------------------------------------------------------------------
# PA CAD - pacad_drawing_x.py
# Version : 7.5.0
# Autor   : T. Pfeiffer
# Inhalt  : Zeichnung wie Inventor - Massstil (Genauigkeit, Toleranzarten, ISO-Passungen nach ISO 286,
#           theoretisch genau, Hilfsmass, Pruefmass, Pfeilarten, Hilfslinien), Basis-, Ketten- und
#           Koordinatenmass, Bogenlaenge, Fasen- und Bohrungsbeschriftung, Mittelpunktmarkierung,
#           Symmetrielinie, Lochkreis, Positionsnummern-Formen, Bezugsstelle, Kennzeichnung,
#           Schweissraupe, Nahtende, eigene Symbole, allgemeine Tabelle, Skizze auf dem Blatt
# ---------------------------------------------------------------------------
import math
import os
import json

CHAR_W = 0.64

# ---------------------------------------------------------------------------
# ISO 286 - IT grades and fundamental deviations (micrometre), sizes up to 500 mm
# ---------------------------------------------------------------------------
_R = [3, 6, 10, 18, 30, 50, 80, 120, 180, 250, 315, 400, 500]
IT = {
    3: [2, 2.5, 2.5, 3, 4, 4, 5, 6, 8, 10, 12, 13, 15],
    4: [3, 4, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 20],
    5: [4, 5, 6, 8, 9, 11, 13, 15, 18, 20, 23, 25, 27],
    6: [6, 8, 9, 11, 13, 16, 19, 22, 25, 29, 32, 36, 40],
    7: [10, 12, 15, 18, 21, 25, 30, 35, 40, 46, 52, 57, 63],
    8: [14, 18, 22, 27, 33, 39, 46, 54, 63, 72, 81, 89, 97],
    9: [25, 30, 36, 43, 52, 62, 74, 87, 100, 115, 130, 140, 155],
    10: [40, 48, 58, 70, 84, 100, 120, 140, 160, 185, 210, 230, 250],
    11: [60, 75, 90, 110, 130, 160, 190, 220, 250, 290, 320, 360, 400],
    12: [100, 120, 150, 180, 210, 250, 300, 350, 400, 460, 520, 570, 630],
    13: [140, 180, 220, 270, 330, 390, 460, 540, 630, 720, 810, 890, 970],
}
# shafts: es (a..h) - upper deviation
_ES = {
    "c": [-60, -70, -80, -95, -110, -120, -140, -170, -200, -240, -300, -360, -440],
    "d": [-20, -30, -40, -50, -65, -80, -100, -120, -145, -170, -190, -210, -230],
    "e": [-14, -20, -25, -32, -40, -50, -60, -72, -85, -100, -110, -125, -135],
    "f": [-6, -10, -13, -16, -20, -25, -30, -36, -43, -50, -56, -62, -68],
    "g": [-2, -4, -5, -6, -7, -9, -10, -12, -14, -15, -17, -18, -20],
    "h": [0] * 13,
}
# shafts: ei (k..s) - lower deviation
_EI = {
    "m": [2, 4, 6, 7, 8, 9, 11, 13, 15, 17, 20, 21, 23],
    "n": [4, 8, 10, 12, 15, 17, 20, 23, 27, 31, 34, 37, 40],
    "p": [6, 12, 15, 18, 22, 26, 32, 37, 43, 50, 56, 62, 68],
}
_K47 = [0, 1, 1, 1, 2, 2, 2, 3, 3, 4, 4, 4, 5]
_FINE = [3, 6, 10, 18, 30, 50, 65, 80, 100, 120, 140, 160, 180, 200, 225, 250, 280, 315, 355, 400, 450, 500]
_EI_FINE = {
    "r": [10, 15, 19, 23, 28, 34, 41, 43, 51, 54, 63, 65, 68, 77, 80, 84, 94, 98, 108, 114, 126, 132],
    "s": [14, 19, 23, 28, 35, 43, 53, 59, 71, 79, 92, 100, 108, 122, 130, 140, 158, 170, 190, 208, 232, 252],
}


def _ri(d, tab=_R):
    for i, b in enumerate(tab):
        if d <= b + 1e-9:
            return i
    return None


def it_value(d, grade):
    i = _ri(d)
    if i is None or grade not in IT:
        return None
    return IT[grade][i]


def _shaft(d, letter, grade):
    """-> (es, ei) micrometre"""
    i = _ri(d)
    t = it_value(d, grade)
    if i is None or t is None:
        return None
    if letter == "js":
        return (t / 2.0, -t / 2.0)
    if letter in _ES:
        es = _ES[letter][i]
        return (es, es - t)
    if letter == "k":
        ei = _K47[i] if 4 <= grade <= 7 else 0
        return (ei + t, ei)
    if letter in _EI:
        ei = _EI[letter][i]
        return (ei + t, ei)
    if letter in _EI_FINE:
        ei = _EI_FINE[letter][_ri(d, _FINE)]
        return (ei + t, ei)
    return None


def _hole(d, letter, grade):
    """-> (ES, EI) micrometre"""
    lo = letter.lower()
    i = _ri(d)
    t = it_value(d, grade)
    if i is None or t is None:
        return None
    if lo == "js":
        return (t / 2.0, -t / 2.0)
    if lo in _ES:                                       # A..H: EI = -es
        ei = -_ES[lo][i]
        return (ei + t, ei)
    sh = _shaft(d, lo, grade)
    if sh is None:
        return None
    ei_s = sh[1]
    tm = it_value(d, grade - 1) if grade - 1 in IT else None
    delta = (t - tm) if (tm is not None and i > 0) else 0.0
    if lo == "k":
        es = (-ei_s + delta) if grade <= 8 else 0.0
    elif lo == "m":
        es = (-ei_s + delta) if grade <= 8 else -ei_s
    elif lo == "n":
        es = (-ei_s + delta) if grade <= 8 else 0.0
    else:                                               # P, R, S
        es = (-ei_s + delta) if grade <= 7 else -ei_s
    return (es, es - t)


def fit_deviations(d, code):
    """'H7' / 'g6' / 'JS9' -> (upper, lower) in mm, or None"""
    code = str(code or "").strip()
    k = 0
    while k < len(code) and code[k].isalpha():
        k += 1
    letter, num = code[:k], code[k:]
    if not letter or not num.isdigit():
        return None
    grade = int(num)
    r = _hole(d, letter, grade) if letter[0].isupper() else _shaft(d, letter, grade)
    if r is None:
        return None
    return (round(r[0] / 1000.0, 4), round(r[1] / 1000.0, 4))


# ---------------------------------------------------------------------------
# numbers, dimension style
# ---------------------------------------------------------------------------
TOL_KINDS = [("", "Standard (ohne)"), ("sym", "Symmetrisch  ±"), ("dev", "Abweichung  + / -"), ("lim", "Grenzmaße gestapelt"),
             ("liml", "Grenzmaße linear (min - max)"), ("max", "Max"), ("min", "Min"), ("fit", "Passung (ISO 286)"),
             ("basic", "Theoretisch genau (Rahmen)"), ("ref", "Hilfsmaß ( )"), ("insp", "Prüfmaß")]
FIT_SHOW = [("code", "nur Kurzzeichen  H7"), ("dev", "Kurzzeichen und Abmaße  H7 (+0,025 / 0)"), ("lim", "Grenzmaße"), ("devonly", "nur Abmaße")]
ARROWS = [("pfeil", "Pfeil gefüllt"), ("offen", "Pfeil offen"), ("punkt", "Punkt"), ("strich", "Schrägstrich"), ("keine", "ohne")]
BAL_SHAPES = [("kreis", "Kreis"), ("sechseck", "Sechseck"), ("quadrat", "Quadrat"), ("dreieck", "Dreieck"), ("ohne", "ohne (unterstrichen)"),
              ("geteilt", "Kreis geteilt (Pos. / Menge)")]


def style(state):
    st = state.setdefault("dimstyle", {})
    st.setdefault("prec", None)            # None = as many places as needed (up to 2)
    st.setdefault("aprec", None)
    st.setdefault("arrow", "pfeil")
    st.setdefault("h", 3.5)
    st.setdefault("gap", 8.0)              # spacing of baseline dimensions (mm on the paper)
    st.setdefault("bal_shape", "kreis")
    st.setdefault("bal_r", 5.0)
    return st


_CUR = {"style": {"prec": None, "aprec": None, "arrow": "pfeil", "h": 3.5, "gap": 8.0, "bal_shape": "kreis", "bal_r": 5.0}}


def set_style(state):
    _CUR["style"] = dict(style(state))


def S(a, key):
    v = a.get(key) if a is not None else None
    return _CUR["style"].get(key) if v is None or v == "" else v


def fnum(v, prec=None, sign=False):
    if prec is None or prec == "":
        s = ("%.2f" % v).rstrip("0").rstrip(".")
    else:
        s = "%.*f" % (int(prec), v)
    if s in ("-0", "", "-0,0", "-0.0") or (s.replace("0", "").replace(".", "").replace("-", "") == ""):
        s = s.lstrip("-") or "0"
    s = s.replace(".", ",")
    if sign and not s.startswith("-") and abs(v) > 1e-12:
        s = "+" + s
    return s


def compose(a, value, kind="lin"):
    """text parts of a dimension: dict(main, up, lo, box, paren, insp, rate, suffix)
    kind: lin, dia, rad, ang"""
    prec = a.get("prec", None)
    if prec is None:
        prec = S(None, "aprec" if kind == "ang" else "prec")
    unit = "°" if kind == "ang" else ""
    pre = a.get("pre", "")
    sym = {"dia": "Ø", "rad": "R"}.get(kind, "")
    out = {"main": "", "up": None, "lo": None, "box": False, "paren": False, "insp": False, "rate": "", "suffix": ""}
    if a.get("txt"):
        out["main"] = a["txt"]
        return out
    tk = a.get("tolk", "")
    v = value
    num = fnum(v, prec) + unit
    tol_old = a.get("tol", "")                       # free addition (until 7.4.6) - kept
    if tk == "sym":
        out["main"] = "%s%s%s%s ±%s%s" % (pre, sym, num, "", fnum(abs(float(a.get("tp", 0.1) or 0)), a.get("tprec")), unit)
    elif tk == "dev":
        out["main"] = pre + sym + num
        out["up"] = fnum(float(a.get("tp", 0.1) or 0), a.get("tprec"), True) + unit
        out["lo"] = fnum(-abs(float(a.get("tm", 0.1) or 0)) if float(a.get("tm", 0.1) or 0) > 0 else float(a.get("tm", 0) or 0), a.get("tprec"), True) + unit
        if abs(float(a.get("tm", 0) or 0)) < 1e-12:
            out["lo"] = "0"
        if abs(float(a.get("tp", 0) or 0)) < 1e-12:
            out["up"] = "0"
    elif tk in ("lim", "liml"):
        up, lo = v + float(a.get("tp", 0.1) or 0), v - abs(float(a.get("tm", 0.1) or 0))
        if tk == "lim":
            out["main"] = pre + sym
            out["up"], out["lo"] = fnum(up, a.get("tprec") or prec) + unit, fnum(lo, a.get("tprec") or prec) + unit
            out["big"] = True
        else:
            out["main"] = "%s%s%s - %s%s" % (pre, sym, fnum(lo, a.get("tprec") or prec), fnum(up, a.get("tprec") or prec), unit)
    elif tk in ("max", "min"):
        out["main"] = "%s%s%s %s" % (pre, sym, num, tk)
    elif tk == "fit":
        code = str(a.get("fit", "H7")).strip()
        show = a.get("fshow", "code")
        codes = [c.strip() for c in code.split("/") if c.strip()]
        devs = [fit_deviations(v, c) for c in codes]
        if show == "code" or not all(devs):
            out["main"] = "%s%s%s %s" % (pre, sym, num, code)
        elif show == "lim" and len(codes) == 1:
            out["main"] = pre + sym
            out["up"], out["lo"] = fnum(v + devs[0][0], 3), fnum(v + devs[0][1], 3)
            out["big"] = True
        elif show == "devonly" and len(codes) == 1:
            out["main"] = pre + sym + num
            out["up"], out["lo"] = fnum(devs[0][0], 3, True), fnum(devs[0][1], 3, True)
        elif len(codes) == 1:
            out["main"] = "%s%s%s %s" % (pre, sym, num, code)
            out["up"], out["lo"] = fnum(devs[0][0], 3, True), fnum(devs[0][1], 3, True)
            out["paren2"] = True
        else:                                        # H7/g6: hole above, shaft below
            out["main"] = pre + sym + num
            out["up"] = "%s %s / %s" % (codes[0], fnum(devs[0][0], 3, True), fnum(devs[0][1], 3, True))
            out["lo"] = "%s %s / %s" % (codes[1], fnum(devs[1][0], 3, True), fnum(devs[1][1], 3, True))
        for k in ("up", "lo"):
            if out.get(k) in ("+0", "-0", "0,000", "+0,000"):
                out[k] = "0"
    else:
        out["main"] = pre + sym + num
    if tol_old and tk in ("", "basic", "ref", "insp"):
        out["main"] += tol_old
    out["main"] += a.get("suf", "")
    if tk == "basic":
        out["box"] = True
    elif tk == "ref":
        out["paren"] = True
    elif tk == "insp":
        out["insp"] = True
        out["rate"] = str(a.get("rate", "100%"))
    return out


def plain(comp):
    s = comp["main"]
    if comp.get("up") is not None:
        s += " %s/%s" % (comp["up"], comp["lo"])
    if comp.get("paren"):
        s = "(%s)" % s
    return s


def draw_label(sheet, x, y, rot, ha, va, comp, h=None):
    """text of a dimension at (x, y) (anchor ha/va like sheet.text), turned by rot degrees: main text, stacked
    tolerance, frame (theoretisch genau), parentheses (Hilfsmass), oval with rate (Pruefmass)"""
    h = h or S(None, "h")
    r = math.radians(rot)
    cu, su = math.cos(r), math.sin(r)
    main = comp["main"]
    if comp.get("paren"):
        main = "(" + main + ")"
    ht = h * 0.68
    wm = len(main) * h * CHAR_W
    stacked = comp.get("up") is not None
    wt = max(len(comp.get("up") or ""), len(comp.get("lo") or "")) * (h if comp.get("big") else ht) * CHAR_W if stacked else 0.0
    if comp.get("paren2") and stacked:
        wt += 2 * h * CHAR_W
    wr = (len(comp.get("rate", "")) * h * CHAR_W + 2.0) if comp.get("insp") else 0.0
    W = wm + (0.6 + wt if stacked else 0.0) + wr
    u0 = {"left": 0.0, "center": -W / 2.0, "right": -W}.get(ha, -W / 2.0)
    v0 = {"bottom": 0.0, "top": -h, "center": -h / 2.0}.get(va, 0.0)
    P = lambda u, v: (x + u * cu - v * su, y + u * su + v * cu)
    if main:
        px, py = P(u0, v0)
        sheet.text(px, py, main, h, "left", "bottom", rot)
    if stacked:
        hs = h if comp.get("big") else ht
        uu = u0 + wm + 0.6
        if comp.get("paren2"):
            px, py = P(uu, v0)
            sheet.text(px, py, "(", h, "left", "bottom", rot)
            uu += h * CHAR_W
        px, py = P(uu, v0 + (h * 0.55 if not comp.get("big") else h * 0.6))
        sheet.text(px, py, comp["up"], hs, "left", "bottom", rot)
        px, py = P(uu, v0 - (0.15 if not comp.get("big") else h * 0.6))
        sheet.text(px, py, comp["lo"], hs, "left", "bottom", rot)
        if comp.get("paren2"):
            px, py = P(uu + wt - 2 * h * CHAR_W, v0)
            sheet.text(px, py, ")", h, "left", "bottom", rot)
    if comp.get("box"):
        m = 0.6
        q = [P(u0 - m, v0 - m), P(u0 + W + m, v0 - m), P(u0 + W + m, v0 + h + m), P(u0 - m, v0 + h + m), P(u0 - m, v0 - m)]
        sheet.line(q, "dim")
    if comp.get("insp"):
        rr = h / 2.0 + 0.7
        cy = v0 + h / 2.0
        a0, a1 = u0 - 0.3, u0 + W + 0.3
        pts = []
        for i in range(13):                       # left half circle
            t = math.pi / 2 + math.pi * i / 12
            pts.append(P(a0 + rr * math.cos(t), cy + rr * math.sin(t)))
        for i in range(13):                       # right half circle
            t = -math.pi / 2 + math.pi * i / 12
            pts.append(P(a1 + rr * math.cos(t), cy + rr * math.sin(t)))
        pts.append(pts[0])
        sheet.line(pts, "dim")
        if comp.get("rate"):
            ux = u0 + wm + (0.6 + wt if stacked else 0.0) + 0.8
            sheet.line([P(ux, cy - rr), P(ux, cy + rr)], "dim")
            px, py = P(ux + 1.0, v0)
            sheet.text(px, py, comp["rate"], h, "left", "bottom", rot)
    return W


def arrow(sheet, x, y, ang, kind=None):
    """arrow head at (x, y) pointing in direction ang"""
    kind = kind or S(None, "arrow")
    L, Wd = 3.0, 1.0
    ca, sa = math.cos(ang), math.sin(ang)
    if kind == "keine":
        return
    if kind == "punkt":
        r = 0.6
        sheet.fills.append(([(x + r * math.cos(2 * math.pi * i / 10), y + r * math.sin(2 * math.pi * i / 10)) for i in range(10)], sheet.owner))
        return
    if kind == "strich":
        d = 1.6
        tx, ty = (ca - sa) * 0.7071, (sa + ca) * 0.7071
        sheet.line([(x - tx * d, y - ty * d), (x + tx * d, y + ty * d)], "thick_dim" if False else "dim")
        sheet.line([(x - tx * d * 0.98, y - ty * d * 0.98), (x + tx * d * 0.98, y + ty * d * 0.98)], "dim")
        return
    bx, by = x - L * ca, y - L * sa
    px, py = -sa * Wd / 2, ca * Wd / 2
    if kind == "offen":
        sheet.line([(bx + px, by + py), (x, y), (bx - px, by - py)], "dim")
        return
    sheet.fills.append(([(x, y), (bx + px, by + py), (bx - px, by - py)], sheet.owner))


def dim_lines(sheet, P1, P2, A, B, a, comp, toff=None):
    """linear dimension: extension lines, dimension line, arrows, text (with style)"""
    h = S(None, "h")
    kind = a.get("arrow") or S(None, "arrow")
    for P, Q, key in ((P1, A, "ext1"), (P2, B, "ext2")):
        if a.get(key) is False:
            continue
        dx, dy = Q[0] - P[0], Q[1] - P[1]
        L = math.hypot(dx, dy)
        if L > 1e-6:
            ux, uy = dx / L, dy / L
            sheet.line([(P[0] + ux * 1.0, P[1] + uy * 1.0), (Q[0] + ux * 2.0, Q[1] + uy * 2.0)], "dim")
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    sheet.line([A, B], "dim")
    if L >= 8.0 or kind in ("strich", "punkt", "keine"):
        arrow(sheet, A[0], A[1], ang + math.pi, kind)
        arrow(sheet, B[0], B[1], ang, kind)
    else:
        arrow(sheet, A[0], A[1], ang, kind)
        arrow(sheet, B[0], B[1], ang + math.pi, kind)
        ca, sa = math.cos(ang), math.sin(ang)
        sheet.line([(A[0] - 6 * ca, A[1] - 6 * sa), A], "dim")
        sheet.line([B, (B[0] + 6 * ca, B[1] + 6 * sa)], "dim")
    rot = math.degrees(ang)
    if rot > 90.0 + 1e-6 or rot <= -90.0 + 1e-6:
        rot += 180.0
        ang += math.pi
    nx, ny = -math.sin(ang), math.cos(ang)
    ux, uy = math.cos(ang), math.sin(ang)
    mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
    t = float(a.get("tx", 0.0) or 0.0) if toff is None else toff
    draw_label(sheet, mx + ux * t + nx * 0.8, my + uy * t + ny * 0.8, rot, "center", "bottom", comp, h)


def _axis_pts(P1, P2, Q, mode):
    if mode == "h":
        return (P1[0], Q[1]), (P2[0], Q[1]), abs(P2[0] - P1[0])
    if mode == "v":
        return (Q[0], P1[1]), (Q[0], P2[1]), abs(P2[1] - P1[1])
    dx, dy = P2[0] - P1[0], P2[1] - P1[1]
    L = math.hypot(dx, dy) or 1e-9
    nx, ny = -dy / L, dx / L
    off = (Q[0] - P1[0]) * nx + (Q[1] - P1[1]) * ny
    return (P1[0] + nx * off, P1[1] + ny * off), (P2[0] + nx * off, P2[1] + ny * off), L


def draw_linear(sheet, a, P1, P2, Q, value):
    A, B, _L = _axis_pts(P1, P2, Q, a.get("mode", "a"))
    if A[0] > B[0] + 1e-9 or (abs(A[0] - B[0]) < 1e-9 and A[1] > B[1]):
        A, B, P1, P2 = B, A, P2, P1
    dim_lines(sheet, P1, P2, A, B, a, compose(a, value, "lin"))


# ---------------------------------------------------------------------------
# new annotation types (all positions in view coordinates = model mm, placed with tr / trl)
# ---------------------------------------------------------------------------
NEW_TYPES = ("bdim", "cdim", "odim", "alen", "chamf", "hnote", "cmark", "cbis", "pcirc", "dtarget", "fid", "cater", "endfill",
             "sym", "gtab", "sk")


def _val_axis(p, q, mode):
    if mode == "h":
        return abs(q[0] - p[0])
    if mode == "v":
        return abs(q[1] - p[1])
    return math.hypot(q[0] - p[0], q[1] - p[1])


def draw(sheet, a, tr, trl, s):
    t = a["t"]
    gap = float(a.get("gap") or S(None, "gap"))
    if t == "bdim":                                    # baseline dimension: from one base to every point
        P0 = tr(a["p0"])
        Q = trl(a["pos"])
        mode = a.get("mode", "h")
        pts = sorted(a["pts"], key=lambda p: _val_axis(a["p0"], p, mode))
        ax = 1 if mode == "h" else 0
        sg = 1.0 if (Q[ax] - P0[ax]) >= 0 else -1.0
        for i, p in enumerate(pts):
            P = tr(p)
            q = list(Q)
            q[ax] = Q[ax] + sg * gap * i
            b = dict(a)
            b["mode"] = mode
            draw_linear(sheet, b, P0, P, tuple(q), _val_axis(a["p0"], p, mode))
        return
    if t == "cdim":                                    # chain dimension: one after another on one line
        Q = trl(a["pos"])
        mode = a.get("mode", "h")
        ax = 0 if mode == "h" else 1
        pts = sorted(a["pts"], key=lambda p: p[ax]) if mode in ("h", "v") else a["pts"]
        for p, q in zip(pts[:-1], pts[1:]):
            b = dict(a)
            draw_linear(sheet, b, tr(p), tr(q), Q, _val_axis(p, q, mode))
        return
    if t == "odim":                                    # ordinate dimension
        O = a["o"]
        Q = trl(a["pos"])
        mode = a.get("mode", "h")
        h = S(None, "h")
        pts = [O] + [p for p in a["pts"] if p != O]
        ax, ox = (0, 1) if mode == "h" else (1, 0)     # ax: measured axis on paper
        P = [tr(p) for p in pts]
        sg = 1.0 if Q[ox] >= P[0][ox] else -1.0
        order = sorted(range(len(P)), key=lambda i: P[i][ax])
        pos = {}
        last = None
        for i in order:                                 # texts at least one text height apart
            x = P[i][ax]
            if last is not None and x < last + h * 1.25:
                x = last + h * 1.25
            pos[i] = x
            last = x
        for i, p in enumerate(pts):
            Pp = P[i]
            val = (p[0] - O[0]) if mode == "h" else (p[1] - O[1])
            txt = compose(dict(a, tolk=a.get("tolk", ""), txt=""), abs(val) if a.get("abs", True) else val, "lin")
            if i == 0:
                txt["main"] = "0"
            tx = pos[i]
            line_end = Q[ox]
            def pt(u, v):
                return (u, v) if mode == "h" else (v, u)
            jog = abs(tx - Pp[ax]) > 0.05
            if jog:
                k1 = line_end - sg * 4.0
                k2 = line_end - sg * 2.0
                sheet.line([pt(Pp[ax], Pp[ox] + sg * 1.0), pt(Pp[ax], k1), pt(tx, k2), pt(tx, line_end)], "dim")
            else:
                sheet.line([pt(Pp[ax], Pp[ox] + sg * 1.0), pt(Pp[ax], line_end)], "dim")
            if mode == "h":
                draw_label(sheet, tx + h / 2.0, line_end + sg * 0.8, 90.0, "left" if sg > 0 else "right", "bottom", txt, h)
            else:
                draw_label(sheet, line_end + sg * 0.8, tx - h / 2.0, 0.0, "left" if sg > 0 else "right", "bottom", txt, h)
        return
    if t == "alen":                                    # arc length
        C = tr(a["c"])
        P1, P2, M, Q = tr(a["p1"]), tr(a["p2"]), tr(a["m"]), trl(a["pos"])
        a1 = math.atan2(P1[1] - C[1], P1[0] - C[0])
        a2 = math.atan2(P2[1] - C[1], P2[0] - C[0])
        am = math.atan2(M[1] - C[1], M[0] - C[0])
        sw = (a2 - a1) % (2 * math.pi)
        if (am - a1) % (2 * math.pi) > sw:            # the picked middle lies on the other side
            a1, a2 = a2, a1
            sw = (a2 - a1) % (2 * math.pi)
        R = max(math.hypot(Q[0] - C[0], Q[1] - C[1]), 3.0)
        n = max(8, int(math.degrees(sw) / 4))
        pts = [(C[0] + R * math.cos(a1 + sw * i / n), C[1] + R * math.sin(a1 + sw * i / n)) for i in range(n + 1)]
        sheet.line(pts, "dim")
        rr = math.hypot(P1[0] - C[0], P1[1] - C[1])
        for ang_, P in ((a1, P1), (a1 + sw, P2)):
            ux, uy = math.cos(ang_), math.sin(ang_)
            r0 = rr + (1.0 if R > rr else -1.0)
            sheet.line([(C[0] + ux * r0, C[1] + uy * r0), (C[0] + ux * (R + (2.0 if R > rr else -2.0)), C[1] + uy * (R + (2.0 if R > rr else -2.0)))], "dim")
        kind = a.get("arrow") or S(None, "arrow")
        arrow(sheet, pts[0][0], pts[0][1], a1 - math.pi / 2, kind)
        arrow(sheet, pts[-1][0], pts[-1][1], a1 + sw + math.pi / 2, kind)
        r_m = float(a["r"])
        val = r_m * sw
        comp = compose(a, val, "lin")
        comp["main"] = "⌒" + comp["main"]
        amid = a1 + sw / 2
        rot = math.degrees(amid) - 90.0
        if rot <= -90 or rot > 90:
            rot += 180.0
        draw_label(sheet, C[0] + (R + 0.8) * math.cos(amid), C[1] + (R + 0.8) * math.sin(amid), rot, "center", "bottom", comp)
        return
    if t in ("chamf", "hnote"):                        # leader with text
        if t == "chamf":
            P1, P2 = tr(a["p1"]), tr(a["p2"])
            P0 = ((P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2)
            lines = [chamfer_text(a)]
        else:
            C = tr(a["c"])
            Q0 = trl(a["pos"])
            rr = float(a["r"]) * s
            dx, dy = Q0[0] - C[0], Q0[1] - C[1]
            L = math.hypot(dx, dy) or 1e-9
            P0 = (C[0] + dx / L * rr, C[1] + dy / L * rr)
            lines = [x for x in a.get("lines", []) if x.strip()] or ["Ø" + fnum(2 * float(a["r"]))]
        Q = trl(a["pos"])
        h = S(None, "h")
        w = max(len(x) for x in lines) * h * CHAR_W + 2
        right = Q[0] >= P0[0]
        sg = 1.0 if right else -1.0
        sheet.line([P0, Q, (Q[0] + sg * w, Q[1])], "dim")
        arrow(sheet, P0[0], P0[1], math.atan2(P0[1] - Q[1], P0[0] - Q[0]), a.get("arrow") or "pfeil")
        for i, ln in enumerate(lines):
            sheet.text(Q[0] + (1.0 if right else -w + 1.0), Q[1] + 0.8 + (len(lines) - 1 - i) * (h + 1.1), ln, h)
        return
    if t == "cmark":                                   # centre mark
        C = tr(a["c"])
        r = float(a["r"]) * s
        e = r + float(a.get("ext", 2.0))
        sheet.line([(C[0] - e, C[1]), (C[0] + e, C[1])], "center")
        sheet.line([(C[0], C[1] - e), (C[0], C[1] + e)], "center")
        return
    if t == "cbis":                                    # centre line between two edges (symmetry line)
        p = [tr(q) for q in a["p"]]
        m1 = ((p[0][0] + p[2][0]) / 2, (p[0][1] + p[2][1]) / 2)
        m2 = ((p[1][0] + p[3][0]) / 2, (p[1][1] + p[3][1]) / 2)
        dx, dy = m2[0] - m1[0], m2[1] - m1[1]
        L = math.hypot(dx, dy) or 1e-9
        e = float(a.get("ext", 2.0))
        sheet.line([(m1[0] - dx / L * e, m1[1] - dy / L * e), (m2[0] + dx / L * e, m2[1] + dy / L * e)], "center")
        return
    if t == "pcirc":                                   # pitch circle with radial centre lines (centered pattern)
        C = tr(a["c"])
        R = float(a["R"]) * s
        n = 120
        sheet.line([(C[0] + R * math.cos(2 * math.pi * i / n), C[1] + R * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], "center")
        rh = float(a.get("rh", 1.0)) * s + 2.0
        for hc in a.get("holes", []):
            H = tr(hc)
            dx, dy = H[0] - C[0], H[1] - C[1]
            L = math.hypot(dx, dy) or 1e-9
            ux, uy = dx / L, dy / L
            sheet.line([(H[0] - ux * rh, H[1] - uy * rh), (H[0] + ux * rh, H[1] + uy * rh)], "center")
        sheet.line([(C[0] - 2, C[1]), (C[0] + 2, C[1])], "center")
        sheet.line([(C[0], C[1] - 2), (C[0], C[1] + 2)], "center")
        return
    if t == "dtarget":                                 # datum target: circle split, size above, label below, leader
        P0, Q = tr(a["p"]), trl(a["pos"])
        R = 5.0
        dx, dy = P0[0] - Q[0], P0[1] - Q[1]
        L = math.hypot(dx, dy) or 1e-9
        sheet.line([(Q[0] + dx / L * R, Q[1] + dy / L * R), P0], "dim")
        sheet.line([(Q[0] + R * math.cos(2 * math.pi * i / 40), Q[1] + R * math.sin(2 * math.pi * i / 40)) for i in range(41)], "dim")
        sheet.line([(Q[0] - R, Q[1]), (Q[0] + R, Q[1])], "dim")
        d = 0.9
        sheet.line([(P0[0] - d, P0[1] - d), (P0[0] + d, P0[1] + d)], "dim")
        sheet.line([(P0[0] - d, P0[1] + d), (P0[0] + d, P0[1] - d)], "dim")
        if a.get("size"):
            sheet.text(Q[0], Q[1] + 0.8, str(a["size"]), 2.5, "center", "bottom")
        sheet.text(Q[0], Q[1] - 3.6, str(a.get("label", "A1")), 2.8, "center", "bottom")
        return
    if t == "fid":                                     # feature identifier: letter in a frame on a leader
        P0, Q = tr(a["p"]), trl(a["pos"])
        h = S(None, "h")
        txt = str(a.get("s", "A"))
        w = max(len(txt) * h * CHAR_W + 2.0, h + 2.0)
        x0, y0 = Q[0] - w / 2, Q[1] - (h + 2.0) / 2
        sheet.line([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h + 2), (x0, y0 + h + 2), (x0, y0)], "dim")
        dx, dy = P0[0] - Q[0], P0[1] - Q[1]
        ex = (x0 if dx < 0 else x0 + w) if abs(dx) > abs(dy) else Q[0]
        ey = Q[1] if abs(dx) > abs(dy) else (y0 if dy < 0 else y0 + h + 2)
        sheet.line([(ex, ey), P0], "dim")
        arrow(sheet, P0[0], P0[1], math.atan2(P0[1] - ey, P0[0] - ex), "punkt")
        sheet.text(Q[0], y0 + 1.0, txt, h, "center", "bottom")
        return
    if t == "cater":                                   # weld bead (caterpillar) along an edge
        P1, P2 = tr(a["p1"]), tr(a["p2"])
        dx, dy = P2[0] - P1[0], P2[1] - P1[1]
        L = math.hypot(dx, dy) or 1e-9
        ux, uy = dx / L, dy / L
        nx, ny = -uy * (1 if a.get("side", 1) >= 0 else -1), ux * (1 if a.get("side", 1) >= 0 else -1)
        st = float(a.get("step", 1.5))
        wd = float(a.get("w", 2.0))
        n = max(1, int(L / st))
        for i in range(n + 1):
            bx, by = P1[0] + ux * st * i, P1[1] + uy * st * i
            pts = [(bx + nx * wd * math.sin(math.pi * k / 8) + ux * (wd * 0.35) * (1 - math.cos(math.pi * k / 8)),
                    by + ny * wd * math.sin(math.pi * k / 8) + uy * (wd * 0.35) * (1 - math.cos(math.pi * k / 8))) for k in range(9)]
            sheet.line(pts, "thin")
        return
    if t == "endfill":                                 # end fill of a weld (filled triangle)
        p = [tr(q) for q in a["pts"]]
        sheet.fills.append((p, sheet.owner))
        sheet.line(p + [p[0]], "thin")
        return
    if t == "sym":                                     # sketched symbol of the library, placed at pos
        lib = load_symbol(a.get("name", ""))
        Q = (a["x"], a["y"])
        k = float(a.get("scale", 1.0))
        r = math.radians(float(a.get("rot", 0.0)))
        cr, sr = math.cos(r), math.sin(r)
        T = lambda p: (Q[0] + (p[0] * cr - p[1] * sr) * k, Q[1] + (p[0] * sr + p[1] * cr) * k)
        if not lib:
            sheet.text(Q[0], Q[1], "[Symbol %s fehlt]" % a.get("name", ""), 2.5)
            return
        for pl, kind in lib.get("lines", []):
            sheet.line([T(p) for p in pl], kind)
        for x, y, txt, h in lib.get("texts", []):
            px, py = T((x, y))
            sheet.text(px, py, a.get("fields", {}).get(txt, txt) if txt.startswith("<") else txt, h * k, "left", "bottom", math.degrees(r))
        return
    if t == "gtab":                                    # general table
        x0, y0 = a["x"], a["y"]
        rows = a.get("rows", [[""]])
        hdr = a.get("title", "")
        h = 2.5
        ncol = max(len(r) for r in rows) if rows else 1
        ws = []
        for c in range(ncol):
            ws.append(max([len(str(r[c])) if c < len(r) else 0 for r in rows] + [2]) * h * CHAR_W + 3.0)
        rh = 6.0
        W = sum(ws)
        y = y0
        if hdr:
            sheet.line([(x0, y), (x0 + W, y), (x0 + W, y - rh), (x0, y - rh), (x0, y)], "thin")
            sheet.text(x0 + W / 2, y - rh + 1.6, hdr, 3.0, "center", "bottom")
            y -= rh
        for r in rows:
            xx = x0
            for c in range(ncol):
                sheet.line([(xx, y), (xx + ws[c], y), (xx + ws[c], y - rh), (xx, y - rh), (xx, y)], "thin")
                if c < len(r):
                    sheet.text(xx + 1.5, y - rh + 1.8, str(r[c]), h)
                xx += ws[c]
            y -= rh
        return
    if t == "sk":                                      # sketch on the sheet (geometry with constraints)
        for pl, kind in sketch_polylines(a.get("sketch") or {}):
            sheet.line(pl, kind)
            sheet.free.extend([pl[0], pl[-1]])
        return


def chamfer_text(a):
    (x1, y1), (x2, y2) = a["p1"], a["p2"]
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    pre = a.get("pre", "")
    if a.get("txt"):
        return a["txt"]
    if abs(dx - dy) < 1e-3 or a.get("form") == "45":
        return "%s%s x 45°" % (pre, fnum(max(dx, dy), a.get("prec")))
    if a.get("form") == "ang":
        ang = math.degrees(math.atan2(min(dx, dy), max(dx, dy)))
        return "%s%s x %s°" % (pre, fnum(max(dx, dy), a.get("prec")), fnum(ang, 0))
    return "%s%s x %s" % (pre, fnum(dx, a.get("prec")), fnum(dy, a.get("prec")))


# ---------------------------------------------------------------------------
# metric threads (ISO 261): nominal -> (pitch, core diameter of the nut ~ tap drill)
# ---------------------------------------------------------------------------
THREADS = [("M1,6", 1.6, 0.35), ("M2", 2.0, 0.4), ("M2,5", 2.5, 0.45), ("M3", 3.0, 0.5), ("M4", 4.0, 0.7), ("M5", 5.0, 0.8), ("M6", 6.0, 1.0),
           ("M8", 8.0, 1.25), ("M10", 10.0, 1.5), ("M12", 12.0, 1.75), ("M14", 14.0, 2.0), ("M16", 16.0, 2.0), ("M18", 18.0, 2.5),
           ("M20", 20.0, 2.5), ("M22", 22.0, 2.5), ("M24", 24.0, 3.0), ("M27", 27.0, 3.0), ("M30", 30.0, 3.5), ("M36", 36.0, 4.0),
           ("M42", 42.0, 4.5), ("M48", 48.0, 5.0)]


def thread_guess(d):
    """circle diameter -> thread whose tap drill (d - P) matches, or None (a bore at the nominal size stays a bore)"""
    for nm, D, P in THREADS:
        if abs((D - P) - d) < 0.06:
            return nm, D, P
    return None


def hole_note(cfg):
    """lines of a hole / thread note (Inventor style)"""
    n = int(cfg.get("n", 1) or 1)
    pre = ("%dx " % n) if n > 1 else ""
    kind = cfg.get("kind", "Bohrung")
    d = float(cfg.get("d", 0))
    depth = cfg.get("depth", "")
    out = []
    dpt = (" ↧ %s" % depth) if depth and str(depth).upper() != "DURCH" else (" DURCH" if str(depth).upper() == "DURCH" else "")
    if kind == "Gewinde":
        out.append("%s%s%s%s" % (pre, cfg.get("thread", "M8"), (" - " + cfg["tolcls"]) if cfg.get("tolcls") else "", dpt))
        if cfg.get("core"):
            out.append("Kernloch Ø%s%s" % (fnum(float(cfg["core"])), (" ↧ %s" % cfg["cdepth"]) if cfg.get("cdepth") else ""))
    else:
        out.append("%sØ%s%s%s" % (pre, fnum(d), (" " + cfg["fit"]) if cfg.get("fit") else "", dpt))
    if kind == "Senkung" or cfg.get("csk_d"):
        if cfg.get("csk_d"):
            out.append("⌵ Ø%s x %s°" % (fnum(float(cfg["csk_d"])), fnum(float(cfg.get("csk_a", 90)), 0)))
    if kind == "Ansenkung" or cfg.get("cb_d"):
        if cfg.get("cb_d"):
            out.append("⌴ Ø%s%s" % (fnum(float(cfg["cb_d"])), (" ↧ %s" % cfg["cb_t"]) if cfg.get("cb_t") else ""))
    return out


# ---------------------------------------------------------------------------
# balloons with shapes
# ---------------------------------------------------------------------------
def balloon_shape(sheet, Q, R, shape, txt, qty=""):
    """one balloon at Q; returns the point where the leader meets it (direction given by caller)"""
    def poly(n, rot0):
        return [(Q[0] + R * math.cos(rot0 + 2 * math.pi * i / n), Q[1] + R * math.sin(rot0 + 2 * math.pi * i / n)) for i in range(n + 1)]
    h = 3.5 if R >= 4.5 else R * 0.75
    if shape == "sechseck":
        sheet.line(poly(6, 0.0), "dim")
    elif shape == "quadrat":
        sheet.line([(Q[0] - R, Q[1] - R), (Q[0] + R, Q[1] - R), (Q[0] + R, Q[1] + R), (Q[0] - R, Q[1] + R), (Q[0] - R, Q[1] - R)], "dim")
    elif shape == "dreieck":
        sheet.line(poly(3, math.pi / 2), "dim")
        sheet.text(Q[0], Q[1] - h * 0.62, txt, h * 0.8, "center", "bottom")
        return
    elif shape == "ohne":
        w = max(len(txt) * h * CHAR_W + 1.0, R)
        sheet.line([(Q[0] - w / 2, Q[1] - h * 0.62), (Q[0] + w / 2, Q[1] - h * 0.62)], "dim")
    elif shape == "geteilt":
        sheet.line(poly(36, 0.0), "dim")
        sheet.line([(Q[0] - R, Q[1]), (Q[0] + R, Q[1])], "dim")
        sheet.text(Q[0], Q[1] + 0.7, txt, h * 0.75, "center", "bottom")
        sheet.text(Q[0], Q[1] - h * 0.75 - 0.5, str(qty), h * 0.7, "center", "bottom")
        return
    else:
        sheet.line(poly(36, 0.0), "dim")
    sheet.text(Q[0], Q[1] - h / 2.0 + 0.05, txt, h, "center", "bottom")


def draw_balloon(sheet, a, P0, Q):
    R = float(a.get("r") or S(None, "bal_r"))
    shape = a.get("shape") or S(None, "bal_shape")
    dx, dy = P0[0] - Q[0], P0[1] - Q[1]
    L = math.hypot(dx, dy) or 1e-9
    if L > R:
        sheet.line([P0, (Q[0] + dx / L * R, Q[1] + dy / L * R)], "dim")
    end = a.get("end", "punkt")
    if end == "punkt":
        sheet.fills.append(([(P0[0] + 0.7 * math.cos(2 * math.pi * i / 8), P0[1] + 0.7 * math.sin(2 * math.pi * i / 8)) for i in range(8)], sheet.owner))
    elif end == "pfeil":
        arrow(sheet, P0[0], P0[1], math.atan2(dy, dx), "pfeil")
    balloon_shape(sheet, Q, R, shape, str(a.get("n", "")), a.get("qty", ""))
    side = 1.0 if a.get("stack_dir", "r") == "r" else -1.0
    vertical = a.get("stack_dir") in ("o", "u")
    for k, more in enumerate(a.get("more", []) or [], 1):      # attached balloons (stacked)
        if vertical:
            Qk = (Q[0], Q[1] + (2 * R) * k * (1 if a.get("stack_dir") == "o" else -1))
        else:
            Qk = (Q[0] + side * 2 * R * k, Q[1])
        balloon_shape(sheet, Qk, R, shape, str(more), "")


# ---------------------------------------------------------------------------
# own symbols (Skizzierte Symbole): ~/.pa_cad/symbole/<name>.json  {"lines": [[pts, kind]], "texts": [[x, y, text, h]]}
# ---------------------------------------------------------------------------
def sym_dir():
    d = os.path.join(os.path.expanduser("~"), ".pa_cad", "symbole")
    os.makedirs(d, exist_ok=True)
    return d


_SYM = {}


def load_symbol(name):
    if not name:
        return None
    fn = os.path.join(sym_dir(), name + ".json")
    try:
        st = os.stat(fn)
        hit = _SYM.get(name)
        if hit and hit[0] == st.st_mtime:
            return hit[1]
        with open(fn, "r", encoding="utf-8") as f:
            d = json.load(f)
        _SYM[name] = (st.st_mtime, d)
        return d
    except Exception:
        return None


def save_symbol(name, lines, texts):
    fn = os.path.join(sym_dir(), name + ".json")
    with open(fn, "w", encoding="utf-8") as f:
        json.dump({"lines": lines, "texts": texts}, f, ensure_ascii=False, indent=1)
    _SYM.pop(name, None)
    return fn


def symbol_names():
    try:
        return sorted(os.path.splitext(f)[0] for f in os.listdir(sym_dir()) if f.endswith(".json"))
    except Exception:
        return []


def make_default_symbols():
    """a few symbols to start with (only if the library is empty)"""
    if symbol_names():
        return
    save_symbol("Schnittpfeil", [[[[0, 0], [0, 12]], "thick"], [[[0, 12], [6, 12]], "thin"], [[[6, 12], [4, 13], [4, 11], [6, 12]], "thin"]],
                [[1.0, 13.5, "A", 5.0]])
    save_symbol("Ansichtspfeil", [[[[0, 0], [10, 0]], "thin"], [[[10, 0], [7, 1], [7, -1], [10, 0]], "thin"]], [[2.0, 1.5, "B", 5.0]])
    save_symbol("Hinweis Entgraten", [[[[0, 0], [40, 0], [40, 8], [0, 8], [0, 0]], "thin"]], [[1.5, 2.2, "Alle Kanten entgratet", 3.5]])
    save_symbol("Werkstückkante ISO 13715", [[[[0, 0], [6, 0]], "thin"], [[[0, 0], [0, 6]], "thin"], [[[0, 6], [6, 6]], "thin"]],
                [[0.5, 6.8, "-0,3", 2.5]])


# ---------------------------------------------------------------------------
# sketch on the sheet: entities of a PA CAD sketch -> polylines (paper mm)
# ---------------------------------------------------------------------------
def sketch_polylines(sk):
    """PA CAD sketch dict (pts / ents / cons) -> [(polyline, kind)]; reference geometry is not drawn,
    construction lines as centre lines"""
    out = []
    if not sk or not sk.get("ents"):
        return out
    try:
        import pacad_sketch as SK
        k = SK.Sk(sk)
    except Exception:
        return out
    for e in sk.get("ents", []):
        if e.get("ref"):
            continue
        try:
            pl = SK.sample_entity(k, e, 64)
        except Exception:
            pl = None
        if pl and len(pl) >= 2:
            out.append(([(float(p[0]), float(p[1])) for p in pl], "center" if e.get("cons") else (e.get("kind") or "thin")))
    return out


# ---------------------------------------------------------------------------
# views: directions, section with a cutting line drawn in a view, auxiliary view
# ---------------------------------------------------------------------------
SECTION2 = "Schnittansicht"


def _v3(a):
    return tuple(float(x) for x in a)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _unit(a):
    L = math.sqrt(_dot(a, a)) or 1e-12
    return (a[0] / L, a[1] / L, a[2] / L)


def view_dirs(v):
    """(N, X) of a view: N = towards the viewer, X = right on the paper (HLR projector)"""
    import pacad_drawing as DR
    if v["kind"] == SECTION2:
        return _v3(v["cut"]["N"]), _v3(v["cut"]["X"])
    if v["kind"] == DR.CUSTOM or v.get("dir"):
        return _v3(v["dir"][0]), _v3(v["dir"][1])
    if v["kind"] in DR.VIEWS:
        N, Xd = DR.VIEWS[v["kind"]]
        return _unit(_v3(N)), _unit(_v3(Xd))
    return None


def to3d(v, p):
    """point of a view (view coordinates, turned views included) -> 3D direction components in the projection plane"""
    d = view_dirs(v)
    if d is None:
        return None
    N, Xd = d
    Y = _cross(N, Xd)
    u, w = p
    if v.get("rot"):
        r = -math.radians(float(v["rot"]))
        u, w = u * math.cos(r) - w * math.sin(r), u * math.sin(r) + w * math.cos(r)
    return (u * Xd[0] + w * Y[0], u * Xd[1] + w * Y[1], u * Xd[2] + w * Y[2])


def section_from_line(v, p1, p2, side_pt):
    """cutting line p1-p2 in view v (view coordinates); side_pt: where the section view is placed (view coords).
    -> cut dict (origin, N towards the viewer, X) or None"""
    d = view_dirs(v)
    if d is None:
        return None
    Np, Xp = d
    Yp = _cross(Np, Xp)
    A, B, Sd = to3d(v, p1), to3d(v, p2), to3d(v, side_pt)
    dl = _unit((B[0] - A[0], B[1] - A[1], B[2] - A[2]))
    n = _unit(_cross(dl, Np))                      # plane contains the line and the depth of the parent view
    if _dot((Sd[0] - A[0], Sd[1] - A[1], Sd[2] - A[2]), n) < 0:
        n = (-n[0], -n[1], -n[2])                  # viewer on the side where the view is placed
    if abs(_dot(dl, Yp)) > abs(_dot(dl, Xp)):      # steep line: it stays upright in the section view
        up = dl if _dot(dl, Yp) > 0 else (-dl[0], -dl[1], -dl[2])
        Xs = _unit(_cross(up, n))
    else:
        Xs = dl if _dot(dl, Xp) > 0 else (-dl[0], -dl[1], -dl[2])
    return {"o": list(A), "N": list(n), "X": list(Xs), "p1": list(p1), "p2": list(p2), "parent": v["id"]}


def aux_dirs(v, p1, p2, side_pt):
    """auxiliary view: looking square onto the face whose edge is p1-p2 in view v -> (N, X)"""
    d = view_dirs(v)
    if d is None:
        return None
    Np, _Xp = d
    A, B, Sd = to3d(v, p1), to3d(v, p2), to3d(v, side_pt)
    dl = _unit((B[0] - A[0], B[1] - A[1], B[2] - A[2]))
    n = _unit(_cross(dl, Np))
    if _dot((Sd[0] - A[0], Sd[1] - A[1], Sd[2] - A[2]), n) < 0:
        n = (-n[0], -n[1], -n[2])
    return [list(n), list(dl)]


_SEC2 = {}


def section_plane_geom(shape, cut, spacing):
    """section view of an arbitrary plane: material behind the plane (seen from N), cut faces hatched"""
    import cadquery as cq
    import pacad_drawing as DR
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeHalfSpace
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
    N, Xd = _v3(cut["N"]), _v3(cut["X"])
    Y = _cross(N, Xd)
    o = _v3(cut["o"])
    key = (tuple(round(x, 6) for x in N + Xd + o), round(spacing, 4))
    hit = _SEC2.get(id(shape))
    if hit and hit[0] is shape and key in hit[1]:
        return hit[1][key]
    # the plane through o: o is given in projection-plane coordinates of the parent - move it onto the part along N_parent
    bb = shape.BoundingBox()
    c = (bb.center.x, bb.center.y, bb.center.z)
    # keep the in-plane position, take depth from the part centre: o + ((c - o) . N) is not needed - plane is defined by N and o
    d0 = _dot(o, N)
    face = BRepBuilderAPI_MakeFace(gp_Pln(gp_Pnt(*[N[i] * d0 for i in range(3)]), gp_Dir(*N))).Face()
    ref = gp_Pnt(*[N[i] * d0 - N[i] * 1e6 for i in range(3)])
    hs = cq.Shape.cast(BRepPrimAPI_MakeHalfSpace(face, ref).Solid())
    cuts = []
    for sol in (shape.Solids() or [shape]):
        try:
            r = sol.intersect(hs)
            if r.Volume() > 1e-6:
                cuts.append(r)
        except Exception:
            continue
    if not cuts:
        raise ValueError("Die Schnittlinie trifft das Bauteil nicht")
    comp = cuts[0] if len(cuts) == 1 else cq.Compound.makeCompound(cuts)
    base = DR.project(comp, DR.CUSTOM, False, dirs=(N, Xd))
    g = DR.ViewGeom()
    g.visible = list(base.visible)
    g.circles = list(base.circles)
    g.arcs = list(base.arcs)
    g.hatch = []
    g._keep = comp
    to2 = lambda p: (p.x * Xd[0] + p.y * Xd[1] + p.z * Xd[2], p.x * Y[0] + p.y * Y[1] + p.z * Y[2])
    to3 = lambda u, w: cq.Vector(u * Xd[0] + w * Y[0] + d0 * N[0], u * Xd[1] + w * Y[1] + d0 * N[1], u * Xd[2] + w * Y[2] + d0 * N[2])
    for i, cc in enumerate(cuts):
        sgn = 1 if i % 2 == 0 else -1
        for f in cc.Faces():
            if f.geomType() != "PLANE":
                continue
            ce = f.Center()
            nn = f.normalAt(ce)
            if abs(abs(nn.x * N[0] + nn.y * N[1] + nn.z * N[2]) - 1.0) > 1e-6 or abs(ce.x * N[0] + ce.y * N[1] + ce.z * N[2] - d0) > 1e-4:
                continue
            fb = f.BoundingBox()
            cor = [to2(cq.Vector(x, y, z)) for x in (fb.xmin, fb.xmax) for y in (fb.ymin, fb.ymax) for z in (fb.zmin, fb.zmax)]
            u1, u2 = min(p[0] for p in cor), max(p[0] for p in cor)
            v1, v2 = min(p[1] for p in cor), max(p[1] for p in cor)
            step = spacing * 1.41421356
            edges = []
            lo, hi = (u1 - v2, u2 - v1) if sgn > 0 else (u1 + v1, u2 + v2)
            k = math.floor(lo / step) * step
            while k <= hi:
                if sgn > 0:
                    a_, b_ = (v1 + k, v1), (v2 + k, v2)
                else:
                    a_, b_ = (k - v1, v1), (k - v2, v2)
                edges.append(cq.Edge.makeLine(to3(*a_), to3(*b_)))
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
        _SEC2.clear()
        _SEC2[id(shape)] = (shape, {})
    _SEC2[id(shape)][1][key] = g
    return g


def cut_lines(sheet, state):
    """cutting plane lines of the section views (drawn in their parent views): thick ends, arrows, letters"""
    for v in state.get("views", []):
        if v["kind"] != SECTION2 or not v.get("cut"):
            continue
        cut = v["cut"]
        pid = cut.get("parent")
        if pid not in sheet.views:
            continue
        pv, s, g = sheet.views[pid]
        fw = sheet.vmap.get(pid) or (lambda x, y: (x, y))
        tr = lambda p: (pv["ox"] + fw(p[0], p[1])[0] * s, pv["oy"] + fw(p[0], p[1])[1] * s)
        A, B = tr(cut["p1"]), tr(cut["p2"])
        dx, dy = B[0] - A[0], B[1] - A[1]
        L = math.hypot(dx, dy) or 1e-9
        ux, uy = dx / L, dy / L
        ext = 6.0
        A2, B2 = (A[0] - ux * ext, A[1] - uy * ext), (B[0] + ux * ext, B[1] + uy * ext)
        sheet.owner = ("view", v["id"])
        sheet.line([A2, B2], "center")
        sheet.line([A2, (A2[0] + ux * 7, A2[1] + uy * 7)], "frame")
        sheet.line([B2, (B2[0] - ux * 7, B2[1] - uy * 7)], "frame")
        # arrows point in the viewing direction (away from the viewer = -N, projected into the parent)
        d3 = view_dirs(pv)
        Nn = _v3(cut["N"])
        if d3:
            Np, Xp = d3
            Yp = _cross(Np, Xp)
            ad = (-_dot(Nn, Xp), -_dot(Nn, Yp))
            if pv.get("rot"):
                r = math.radians(float(pv["rot"]))
                ad = (ad[0] * math.cos(r) - ad[1] * math.sin(r), ad[0] * math.sin(r) + ad[1] * math.cos(r))
            la = math.hypot(*ad) or 1e-9
            ad = (ad[0] / la, ad[1] / la)
            for P in (A2, B2):
                tip = (P[0] + ad[0] * 9, P[1] + ad[1] * 9)
                sheet.line([P, tip], "dim")
                arrow(sheet, tip[0], tip[1], math.atan2(ad[1], ad[0]), "pfeil")
                sheet.text(tip[0] + ad[0] * 2.5, tip[1] + ad[1] * 2.5 - 2.5, v.get("letter", "B"), 5.0, "center", "bottom")
        sheet.owner = None
