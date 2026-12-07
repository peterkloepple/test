# -*- coding: utf-8 -*-
# ==========================================================================
# PA CAD - pacad_sheet.py
# Version : 5.0.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Blech-Umgebung (wie Inventor Blech): Grundflaeche aus einer
#           geschlossenen Skizze (Aussenmass), Laschen an beliebigen Kanten
#           mit Hoehe, Winkel, Richtung und Biegeradius, Abwicklung mit
#           K-Faktor, Biegelinien und Biegetabelle, Export DWG/DXF/PDF.
# ==========================================================================
import math
import json

import cadquery as cq

import pacad_sketch as SKM

# K-factor defaults (DIN 6935 rule of thumb: r/t >= 1 -> ~0.44 .. 0.5)
K_DEFAULT = {"Stahl": 0.44, "Edelstahl": 0.45, "Aluminium": 0.43}


class SheetError(Exception):
    pass


# ---------------------------------------------------------------- outline
def outline(sketch):
    """Closed polygon of the sketch lines (normal geometry), counter-clockwise,
    starting at the lower left corner. -> [(x, y), ...]"""
    sk = SKM.Sk(sketch)
    segs = []
    for e in sketch["ents"]:
        if e.get("cons") or e.get("ref"):
            continue
        if e["t"] != "line":
            raise SheetError("Blech-Grundfläche: nur Linien erlaubt (keine Bögen/Kreise) - Kontur als Polygon zeichnen")
        a, b = sk.xy(e["p1"]), sk.xy(e["p2"])
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-6:
            segs.append((tuple(a), tuple(b)))
    if len(segs) < 3:
        raise SheetError("Blech-Grundfläche braucht eine geschlossene Kontur aus mindestens 3 Linien")
    eq = lambda p, q: abs(p[0] - q[0]) < 1e-4 and abs(p[1] - q[1]) < 1e-4
    pts = [segs[0][0], segs[0][1]]
    rest = segs[1:]
    while rest:
        for i, (a, b) in enumerate(rest):
            if eq(a, pts[-1]):
                pts.append(b)
                break
            if eq(b, pts[-1]):
                pts.append(a)
                break
        else:
            raise SheetError("Kontur der Blech-Skizze ist nicht geschlossen oder verzweigt")
        rest.pop(i)
    if not eq(pts[0], pts[-1]):
        raise SheetError("Kontur der Blech-Skizze ist nicht geschlossen")
    pts = pts[:-1]
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
    if area < 0:
        pts.reverse()
    # drop collinear points
    clean = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        cr = (p1[0] - p0[0]) * (p2[1] - p1[1]) - (p1[1] - p0[1]) * (p2[0] - p1[0])
        if abs(cr) > 1e-6:
            clean.append(p1)
    pts = clean
    s = min(range(len(pts)), key=lambda i: (round(pts[i][1], 3), pts[i][0]))
    return pts[s:] + pts[:s]


def edge_info(pts):
    """[(length, angle_deg_of_outward_normal)] per edge i = pts[i] -> pts[i+1]."""
    out = []
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        out.append((math.hypot(dx, dy), math.degrees(math.atan2(-dx, dy)) % 360))
    return out


def side_name(ang):
    return ["rechts", "oben", "links", "unten"][int(((ang + 45) % 360) // 90)]


def parse_flanges(txt):
    """JSON {edge_no(str): {"h","a","dir"}} -> dict int -> dict"""
    try:
        d = json.loads(txt or "{}")
    except Exception:
        d = {}
    out = {}
    for k, v in d.items():
        try:
            out[int(k)] = {"h": float(v.get("h", 30)), "a": float(v.get("a", 90)), "dir": v.get("dir", "oben")}
        except Exception:
            pass
    return out


# ---------------------------------------------------------------- geometry
def _isect(p, d, q, e):
    """intersection of lines p + s*d and q + u*e"""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-12:
        return (q[0], q[1])
    s = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return (p[0] + s * d[0], p[1] + s * d[1])


def _shrink(pts, d):
    """move edge i inwards by d[i] (CCW polygon) -> new vertices"""
    n = len(pts)
    lines = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L                     # outward normal
        lines.append(((a[0] - nx * d[i], a[1] - ny * d[i]), (dx, dy)))
    return [_isect(lines[i - 1][0], lines[i - 1][1], lines[i][0], lines[i][1]) for i in range(n)]


def _section(t, r, ang, s, up):
    """bend + straight flange cross section in (u, w): u outward from the bend start, w plate normal.
    Returns list of segments ('L', p, q) / ('A', p, m, q)."""
    C = (0.0, t + r)
    a0 = -math.pi / 2
    a1 = a0 + math.radians(ang)
    am = (a0 + a1) / 2
    P = lambda R, a: (C[0] + R * math.cos(a), C[1] + R * math.sin(a))
    O0, Om, Oe = P(r + t, a0), P(r + t, am), P(r + t, a1)
    I0, Im, Ie = P(r, a0), P(r, am), P(r, a1)
    dvec = (-math.sin(a1), math.cos(a1))
    Os = (Oe[0] + s * dvec[0], Oe[1] + s * dvec[1])
    Is = (Ie[0] + s * dvec[0], Ie[1] + s * dvec[1])
    segs = [("A", O0, Om, Oe)]
    if s > 1e-6:
        segs += [("L", Oe, Os), ("L", Os, Is), ("L", Is, Ie)]
    else:
        segs += [("L", Oe, Ie)]
    segs += [("A", Ie, Im, I0), ("L", I0, O0)]
    if not up:
        mir = lambda p: (p[0], t - p[1])
        segs = [(sg[0],) + tuple(mir(p) for p in sg[1:]) for sg in segs]
    return segs


def build(sketch, t, r, k, flanges):
    """-> (solid, info). info holds the flat pattern and bend table."""
    if t <= 0:
        raise SheetError("Blechstärke muss > 0 sein")
    if r < 0:
        raise SheetError("Biegeradius darf nicht negativ sein")
    pts = outline(sketch)
    n = len(pts)
    pl = SKM.cq_plane(sketch["plane"])
    zdir = pl.zDir
    fl = {i: v for i, v in flanges.items() if 1 <= i <= n}
    d = [(r + t) if (i + 1) in fl else 0.0 for i in range(n)]
    base = _shrink(pts, d)
    W = lambda x, y, z=0.0: pl.toWorldCoords((x, y)) + zdir * z
    # base plate
    wire = cq.Wire.makePolygon([W(x, y) for x, y in base], close=True)
    face = cq.Face.makeFromWires(wire)
    solid = cq.Solid.extrudeLinear(face, zdir * t)
    bends = []
    flat_parts = [list(base)]
    bend_lines = []
    for i in range(n):
        if (i + 1) not in fl:
            continue
        p = fl[i + 1]
        ang = max(1.0, min(179.0, p["a"]))
        up = p["dir"] != "unten"
        s = max(0.0, p["h"] - (r + t))
        a2, b2 = base[i], base[(i + 1) % n]
        ex, ey = b2[0] - a2[0], b2[1] - a2[1]
        L = math.hypot(ex, ey)
        if L < 1e-6:
            continue
        nx, ny = ey / L, -ex / L
        # 3D section at the edge start
        U = lambda u, w: W(a2[0] + nx * u, a2[1] + ny * u, w)
        edges = []
        for sg in _section(t, r, ang, s, up):
            if sg[0] == "L":
                edges.append(cq.Edge.makeLine(U(*sg[1]), U(*sg[2])))
            else:
                edges.append(cq.Edge.makeThreePointArc(U(*sg[1]), U(*sg[2]), U(*sg[3])))
        sec = cq.Face.makeFromWires(cq.Wire.assembleEdges(edges))
        evec = pl.toWorldCoords((b2[0], b2[1])) - pl.toWorldCoords((a2[0], a2[1]))
        fsol = cq.Solid.extrudeLinear(sec, evec)
        solid = solid.fuse(fsol)
        # flat pattern
        BA = math.radians(ang) * (r + k * t)
        dep = BA + s
        flat_parts.append([a2, b2, (b2[0] + nx * dep, b2[1] + ny * dep), (a2[0] + nx * dep, a2[1] + ny * dep)])
        for off, kind in ((0.0, "Biegezone"), (BA / 2, "Biegelinie"), (BA, "Biegezone")):
            bend_lines.append(((a2[0] + nx * off, a2[1] + ny * off), (b2[0] + nx * off, b2[1] + ny * off), kind))
        bends.append({"kante": i + 1, "seite": side_name(edge_info(pts)[i][1]), "winkel": ang,
                      "richtung": "oben" if up else "unten", "radius": r, "hoehe": p["h"], "laenge": L,
                      "ba": BA, "gerade": s, "abstand": None})
    solid = solid.clean()
    # flat outline as one contour
    ff = None
    for part in flat_parts:
        fc = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in part], close=True))
        ff = fc if ff is None else ff.fuse(fc)
    ff = ff.clean()
    faces = ff.Faces() if hasattr(ff, "Faces") else [ff]
    contour = []
    for fc in faces:
        for w in [fc.outerWire()] + fc.innerWires():
            for e in w.Edges():
                a, b = e.startPoint(), e.endPoint()
                contour.append(((a.x, a.y), (b.x, b.y)))
    xs = [p[0] for seg in contour for p in seg]
    ys = [p[1] for seg in contour for p in seg]
    bb = (min(xs), min(ys), max(xs), max(ys))
    area = sum(fc.Area() for fc in faces)
    info = {"plane": sketch["plane"], "t": t, "r": r, "k": k, "outline": pts, "base": base, "contour": contour, "bend_lines": bend_lines,
            "bends": bends, "bbox": bb, "size": (bb[2] - bb[0], bb[3] - bb[1]), "area": area}
    return solid, info


def with_holes(info, shape):
    """Copy of info with holes / cut-outs of the base plate (e.g. Bohrung, Abziehen) added
    to the flat contour. Cut-outs in the flanges are not unfolded."""
    import copy
    out = copy.copy(info)
    out["contour"] = list(info["contour"])
    out["holes"] = 0
    if shape is None:
        return out
    pl = SKM.cq_plane(info["plane"])
    z0 = pl.origin
    nz = pl.zDir
    for fc in shape.Faces():
        if fc.geomType() != "PLANE":
            continue
        c = fc.Center()
        if abs((c - z0).dot(nz)) > 1e-4 or abs(abs(fc.normalAt(c).dot(nz)) - 1) > 1e-6:
            continue
        for w in fc.innerWires():
            out["holes"] += 1
            for e in w.Edges():
                n = 1 if e.geomType() == "LINE" else 48
                q = [pl.toLocalCoords(e.positionAt(i / n)) for i in range(n + 1)]
                out["contour"] += [((a.x, a.y), (b.x, b.y)) for a, b in zip(q[:-1], q[1:])]
    return out


# ---------------------------------------------------------------- flat pattern export
def flat_dxf_doc(info, name="Abwicklung", material=""):
    import ezdxf
    doc = ezdxf.new("R2018", setup=True)
    doc.units = ezdxf.units.MM
    doc.layers.add("KONTUR", color=7)
    doc.layers.add("BIEGELINIE", color=1, linetype="DASHDOT")
    doc.layers.add("BIEGEZONE", color=8, linetype="DASHED")
    doc.layers.add("TEXT", color=3)
    msp = doc.modelspace()
    x0, y0 = info["bbox"][0], info["bbox"][1]
    T = lambda p: (p[0] - x0, p[1] - y0)
    for a, b in info["contour"]:
        msp.add_line(T(a), T(b), dxfattribs={"layer": "KONTUR"})
    for a, b, kind in info["bend_lines"]:
        msp.add_line(T(a), T(b), dxfattribs={"layer": "BIEGELINIE" if kind == "Biegelinie" else "BIEGEZONE"})
    bl = [x for x in info["bend_lines"] if x[2] == "Biegelinie"]
    for (a, b, _k), bd in zip(bl, info["bends"]):
        m = T(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if ang > 90 or ang < -90:
            ang += 180
        txt = "%s %g° R%g" % ("AUF" if bd["richtung"] == "oben" else "AB", round(bd["winkel"], 1), bd["r"] if "r" in bd else bd["radius"])
        msp.add_text(txt, height=max(2.5, info["t"] * 1.5), rotation=ang,
                     dxfattribs={"layer": "TEXT"}).set_placement(m)
    w, h = info["size"]
    msp.add_text("%s  t=%g  %s  Abwicklung %.1f x %.1f  K=%.2f" % (name, info["t"], material, w, h, info["k"]),
                 height=3.5, dxfattribs={"layer": "TEXT"}).set_placement((0, -8))
    return doc


def export_flat(info, path, name="Abwicklung", material="", dwg_version="R2018", oda=None):
    import os
    import pacad_io as IO
    ext = os.path.splitext(path)[1].lower()
    if ext in (".dxf", ".dwg"):
        doc = flat_dxf_doc(info, name, material)
        if ext == ".dwg":
            IO.write_dwg(doc, path, dwg_version, oda)
        else:
            doc.saveas(path)
        return
    # PDF / PNG / SVG with matplotlib - 1:1 scale on A4/A3 if it fits
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.figure import Figure
    w, h = info["size"]
    fw, fh = (297, 210) if w + 40 <= 297 and h + 60 <= 210 else (420, 297)
    sc = min(1.0, (fw - 40) / max(w, 1), (fh - 70) / max(h, 1))
    fig = Figure(figsize=(fw / 25.4, fh / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, fw)
    ax.set_ylim(0, fh)
    ax.axis("off")
    x0, y0 = info["bbox"][0], info["bbox"][1]
    ox, oy = 25, 55
    T = lambda p: (ox + (p[0] - x0) * sc, oy + (p[1] - y0) * sc)
    for a, b in info["contour"]:
        A, B = T(a), T(b)
        ax.plot([A[0], B[0]], [A[1], B[1]], color="black", lw=0.8)
    for a, b, kind in info["bend_lines"]:
        A, B = T(a), T(b)
        ax.plot([A[0], B[0]], [A[1], B[1]], color="#c0392b" if kind == "Biegelinie" else "#888888",
                lw=0.5, ls="-." if kind == "Biegelinie" else "--")
    # overall dimensions
    bx0, by0 = T((x0, y0))
    bx1, by1 = T((info["bbox"][2], info["bbox"][3]))
    kw = dict(color="#1a5fb4", lw=0.5)
    ax.annotate("", (bx0, by0 - 8), (bx1, by0 - 8), arrowprops=dict(arrowstyle="<->", color="#1a5fb4", lw=0.5))
    ax.plot([bx0, bx0], [by0 - 10, by0 - 1], **kw)
    ax.plot([bx1, bx1], [by0 - 10, by0 - 1], **kw)
    ax.text((bx0 + bx1) / 2, by0 - 7, "%.1f" % w, ha="center", fontsize=7, color="#1a5fb4")
    ax.annotate("", (bx0 - 8, by0), (bx0 - 8, by1), arrowprops=dict(arrowstyle="<->", color="#1a5fb4", lw=0.5))
    ax.plot([bx0 - 10, bx0 - 1], [by0, by0], **kw)
    ax.plot([bx0 - 10, bx0 - 1], [by1, by1], **kw)
    ax.text(bx0 - 9, (by0 + by1) / 2, "%.1f" % h, va="center", ha="right", rotation=90, fontsize=7, color="#1a5fb4")
    ax.text(20, 38, "%s   Blech t = %g mm  %s   Abwicklung %.1f x %.1f mm   K = %.2f   Maßstab %s"
            % (name, info["t"], material, w, h, info["k"], "1:1" if sc >= 0.999 else "1:%g" % round(1 / sc, 2)),
            fontsize=8)
    y = 30
    for bd in info["bends"]:
        ax.text(20, y, "Kante %d (%s): %s %g°  R %g  Lasche %g  Biegezugabe %.2f" % (
            bd["kante"], bd["seite"], "AUF" if bd["richtung"] == "oben" else "AB", bd["winkel"], bd["radius"],
            bd["hoehe"], bd["ba"]), fontsize=7)
        y -= 4
        if y < 5:
            break
    ax.text(fw - 20, 8, "PA CAD - T. Pfeiffer", fontsize=6, ha="right", color="#666666")
    fig.savefig(path)
