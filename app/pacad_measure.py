# -*- coding: utf-8 -*-
# PA CAD - pacad_measure.py  v5.0.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Messen wie in Inventor - ueberall gleich (Bauteil, Baugruppe, Skizze,
#           Zeichnung): Panel "Messen" bleibt offen, Elemente anklicken,
#           Ergebnisse sofort. 1 Element: Laenge / Flaeche / Durchmesser / Umfang /
#           Koordinate. 2 Elemente: kleinster Abstand mit dX dY dZ, Mitte-Mitte,
#           Winkel, Punkt-zu-Punkt. Strg+Klick: Kette (Summe der Laengen/Flaechen).
#           Zeichnung misst in Bauteil-mm (Massstab herausgerechnet).

import math

import cadquery as cq
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (QFrame, QVBoxLayout, QHBoxLayout, QLabel, QTextBrowser, QPushButton,
                               QCheckBox, QApplication)


def num(v, d=2):
    s = ("%." + str(d) + "f") % v
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace(".", ",")


def _v(p):
    return cq.Vector(*p) if not isinstance(p, cq.Vector) else p


# ----------------------------------------------------------------------------- items
def item_face(face, pt, name=None):
    return {"k": "f", "shape": face, "pt": tuple(pt), "name": name or "Fläche"}


def item_edge(edge, pt, name=None):
    return {"k": "e", "shape": edge, "pt": tuple(pt), "name": name or "Kante"}


def item_vertex(pt, name=None):
    p = tuple(pt)
    return {"k": "v", "shape": cq.Vertex.makeVertex(*p), "pt": p, "name": name or "Punkt"}


def _circle_info(shape):
    """(center Vector, radius, axis Vector, full) for circle edges / cylinder faces, else None."""
    try:
        if isinstance(shape, cq.Edge) and shape.geomType() == "CIRCLE":
            from OCP.BRepAdaptor import BRepAdaptor_Curve
            c = BRepAdaptor_Curve(shape.wrapped).Circle()
            p, a = c.Location(), c.Axis().Direction()
            full = shape.startPoint().sub(shape.endPoint()).Length < 1e-6
            return cq.Vector(p.X(), p.Y(), p.Z()), c.Radius(), cq.Vector(a.X(), a.Y(), a.Z()), full
        if isinstance(shape, cq.Face) and shape.geomType() == "CYLINDER":
            from OCP.BRepAdaptor import BRepAdaptor_Surface
            cy = BRepAdaptor_Surface(shape.wrapped).Cylinder()
            ax = cy.Axis()
            p, a = ax.Location(), ax.Direction()
            av = cq.Vector(a.X(), a.Y(), a.Z())
            # center = axis point at the middle of the face
            cen = shape.Center()
            base = cq.Vector(p.X(), p.Y(), p.Z())
            t = (cen - base).dot(av)
            return base + av * t, cy.Radius(), av, True
    except Exception:
        pass
    return None


def _direction(it):
    """('t', tangent) for straight edges, ('n', normal) for plane faces, else None."""
    s = it["shape"]
    try:
        if it["k"] == "e" and isinstance(s, cq.Edge) and s.geomType() == "LINE":
            return "t", (s.endPoint() - s.startPoint()).normalized()
        if it["k"] == "f" and s.geomType() == "PLANE":
            return "n", s.normalAt(s.Center()).normalized()
        ci = _circle_info(s)
        if ci and it["k"] == "f":
            return "t", ci[2].normalized()          # cylinder: its axis
    except Exception:
        pass
    return None


def _xyz(p, two_d):
    return ("X %s   Y %s" % (num(p.x, 3), num(p.y, 3))) if two_d else \
        ("X %s   Y %s   Z %s" % (num(p.x, 3), num(p.y, 3), num(p.z, 3)))


def _head(it, typ):
    n = it["name"]
    return ("<b>%s</b>" % n) if n.lower().endswith(typ.lower()) else ("<b>%s</b> %s" % (n, typ))


def describe(it, two_d=False):
    s, k = it["shape"], it["k"]
    out = []
    if k == "v":
        out.append("<b>%s</b>: %s" % (it["name"], _xyz(_v(it["pt"]), two_d)))
        return out
    if k == "e":
        gt = s.geomType() if isinstance(s, cq.Edge) else "WIRE"
        ci = _circle_info(s)
        if gt == "LINE":
            out.append("%s: Länge <b>%s mm</b>" % (_head(it, "gerade"), num(s.Length(), 3)))
            d = s.endPoint() - s.startPoint()
            out.append("&nbsp;&nbsp;dX %s   dY %s%s" % (num(abs(d.x), 3), num(abs(d.y), 3),
                                                       "" if two_d else "   dZ %s" % num(abs(d.z), 3)))
        elif ci:
            c, r, _a, full = ci
            if full:
                out.append("%s: <b>Ø %s mm</b>  (R %s)" % (_head(it, "Kreis"), num(2 * r, 3), num(r, 3)))
                out.append("&nbsp;&nbsp;Umfang %s mm,  Mittelpunkt %s" % (num(s.Length(), 3), _xyz(c, two_d)))
            else:
                ang = math.degrees(s.Length() / r) if r > 0 else 0
                out.append("%s: R <b>%s mm</b> (Ø %s), Winkel %s°" % (_head(it, "Bogen"), num(r, 3), num(2 * r, 3), num(ang, 2)))
                out.append("&nbsp;&nbsp;Bogenlänge %s mm,  Mittelpunkt %s" % (num(s.Length(), 3), _xyz(c, two_d)))
        else:
            out.append("%s: Länge <b>%s mm</b>" % (_head(it, "Kurve"), num(s.Length(), 3)))
        return out
    gt = s.geomType()
    out.append("<b>%s</b> %s: <b>%s mm²</b>" % (it["name"], {"PLANE": "eben", "CYLINDER": "Zylinder", "CONE": "Kegel",
                                                             "SPHERE": "Kugel"}.get(gt, gt.lower()), num(s.Area(), 2)))
    if gt == "PLANE":
        try:
            per = sum(e.Length() for e in s.outerWire().Edges())
            out.append("&nbsp;&nbsp;Umfang (Außenkontur) %s mm" % num(per, 2))
        except Exception:
            pass
    ci = _circle_info(s)
    if ci:
        out.append("&nbsp;&nbsp;Ø %s mm  (R %s)" % (num(2 * ci[1], 3), num(ci[1], 3)))
    return out


def compare(a, b, two_d=False, points=False):
    out = []
    if points:
        pa, pb = _v(a["pt"]), _v(b["pt"])
        d = pb - pa
        out.append("Punkt zu Punkt: <b>%s mm</b>" % num(d.Length, 3))
        out.append("&nbsp;&nbsp;dX %s   dY %s%s" % (num(abs(d.x), 3), num(abs(d.y), 3), "" if two_d else "   dZ %s" % num(abs(d.z), 3)))
    try:
        from OCP.BRepExtrema import BRepExtrema_DistShapeShape
        ds = BRepExtrema_DistShapeShape(a["shape"].wrapped, b["shape"].wrapped)
        if ds.IsDone() and ds.NbSolution() > 0:
            p1, p2 = ds.PointOnShape1(1), ds.PointOnShape2(1)
            d = cq.Vector(p2.X() - p1.X(), p2.Y() - p1.Y(), p2.Z() - p1.Z())
            out.append("Kleinster Abstand: <b>%s mm</b>" % num(ds.Value(), 3))
            if ds.Value() > 1e-9:
                out.append("&nbsp;&nbsp;dX %s   dY %s%s" % (num(abs(d.x), 3), num(abs(d.y), 3),
                                                           "" if two_d else "   dZ %s" % num(abs(d.z), 3)))
    except Exception:
        pass
    ca, cb = _circle_info(a["shape"]), _circle_info(b["shape"])
    ma = ca[0] if ca else (_v(a["pt"]) if a["k"] == "v" else None)
    mb = cb[0] if cb else (_v(b["pt"]) if b["k"] == "v" else None)
    if ma is not None and mb is not None and (ca or cb):
        d = mb - ma
        out.append("Mitte zu Mitte: <b>%s mm</b>" % num(d.Length, 3))
        out.append("&nbsp;&nbsp;dX %s   dY %s%s" % (num(abs(d.x), 3), num(abs(d.y), 3), "" if two_d else "   dZ %s" % num(abs(d.z), 3)))
    da, db = _direction(a), _direction(b)
    if da and db:
        c = max(-1.0, min(1.0, abs(da[1].dot(db[1]))))
        ang = math.degrees(math.acos(c))
        if da[0] != db[0]:
            ang = 90.0 - ang
        out.append("Winkel: <b>%s°</b>  (Ergänzung %s°)" % (num(ang, 2), num(180.0 - ang, 2)))
    return out


def chain(items):
    ls = [it["shape"].Length() for it in items if it["k"] == "e"]
    fs = [it["shape"].Area() for it in items if it["k"] == "f"]
    out = ["<b>Kette: %d Elemente</b>" % len(items)]
    if ls:
        out.append("Summe Längen (%d Kanten): <b>%s mm</b>" % (len(ls), num(sum(ls), 3)))
    if fs:
        out.append("Summe Flächen (%d Flächen): <b>%s mm²</b>" % (len(fs), num(sum(fs), 2)))
    return out


# ----------------------------------------------------------------------------- panel
class MeasurePanel(QFrame):
    """Small tool window 'Messen' (like the Inventor measure panel). Stays open while
    elements are clicked. Esc / Schliessen ends measuring."""

    def __init__(self, parent, where="", two_d=False, on_close=None):
        super().__init__(parent, Qt.Tool)
        self.setWindowTitle("Messen")
        self.two_d = two_d
        self.on_close = on_close
        self.items = []
        self.resize(400, 390)
        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)
        hint = QLabel("%sElement anklicken = messen, zweites Element = Abstand/Winkel.\n"
                      "Strg+Klick = zur Kette hinzufügen (Summe). Esc = beenden." % (("%s: " % where) if where else ""))
        hint.setWordWrap(True)
        hint.setStyleSheet("color:#8e96a6;")
        v.addWidget(hint)
        self.out = QTextBrowser()
        self.out.setFont(QFont("Segoe UI", 10))
        v.addWidget(self.out, 1)
        self.cb_pts = QCheckBox("Klickpunkte messen (Punkt zu Punkt)")
        self.cb_pts.setToolTip("Zusätzlich den Abstand zwischen den angeklickten Stellen zeigen.\n"
                               "Ecken und Endpunkte werden dabei gefangen.")
        self.cb_pts.toggled.connect(lambda _on: self.refresh())
        v.addWidget(self.cb_pts)
        h = QHBoxLayout()
        for txt, fn in (("Neu", self.clear), ("Kopieren", self.copy), ("Schließen", self.close)):
            b = QPushButton(txt)
            b.clicked.connect(fn)
            h.addWidget(b)
        v.addLayout(h)
        sc = QShortcut(QKeySequence(Qt.Key_Escape), self)
        sc.activated.connect(self.close)
        self.refresh()

    def add(self, it, chain_mode=None):
        if chain_mode is None:
            chain_mode = bool(QApplication.keyboardModifiers() & Qt.ControlModifier)
        if chain_mode:
            self.items.append(it)
        elif len(self.items) >= 2:
            self.items = [it]
        else:
            self.items.append(it)
        self.refresh()

    def clear(self):
        self.items = []
        self.refresh()
        if self.on_change:
            self.on_change()

    on_change = None

    def lines(self):
        it = self.items
        if not it:
            return ["<i>Noch nichts gewählt - Fläche, Kante, Linie, Kreis oder Punkt anklicken.</i>"]
        out = []
        for i, x in enumerate(it[:2] if len(it) <= 2 else it):
            out += describe(dict(x, name="%d. %s" % (i + 1, x["name"])), self.two_d)
        if len(it) == 2:
            out.append("<hr>")
            out += compare(it[0], it[1], self.two_d, self.cb_pts.isChecked())
        elif len(it) > 2:
            out.append("<hr>")
            out += chain(it)
        return out

    def refresh(self):
        try:
            self.out.setHtml("<br>".join(self.lines()))
        except Exception as e:
            self.out.setHtml("Messen nicht möglich: %s" % e)

    def copy(self):
        import re
        txt = "\n".join(re.sub(r"<[^>]+>", "", ln).replace("&nbsp;", " ") for ln in self.lines() if ln != "<hr>")
        QApplication.clipboard().setText(txt)

    def closeEvent(self, ev):
        cb, self.on_close = self.on_close, None
        super().closeEvent(ev)
        if cb:
            cb()


# ----------------------------------------------------------------------------- 3D (part and assembly)
class Measure3D:
    """Measuring in a 3D viewer (part window and assembly window)."""

    def __init__(self, win, viewer, where, on_end=None):
        self.win, self.viewer, self.on_end = win, viewer, on_end
        self.hl = []
        self.panel = MeasurePanel(win, where, False, self._closed)
        self.panel.on_change = self._highlight

    def start(self, preload=()):
        self.panel.items = list(preload)
        self.panel.refresh()
        g = self.win.geometry()
        self.panel.move(g.x() + g.width() - self.panel.width() - 40, g.y() + 120)
        self.panel.show()
        self.viewer.start_pick_any(self._hit)
        self.win.statusBar().showMessage("Messen: Flächen, Kanten oder Ecken anklicken - Esc beendet.", 8000)

    def active(self):
        return self.panel.isVisible()

    def stop(self):
        if self.panel.isVisible():
            self.panel.close()

    def _closed(self):
        self.viewer.stop_pick()
        self.viewer.show_selection([])
        self.hl = []
        if self.on_end:
            self.on_end()

    def _hit(self, hit):
        typ, idx, pos = hit
        V = self.viewer
        try:
            if typ == "f":
                shape = V.faces[idx]
            else:
                shape = V.edge_list[idx][0]
        except Exception:
            return
        it = self._snap_vertex(shape, pos)
        if it is None:
            it = item_face(shape, pos) if typ == "f" else item_edge(shape, pos)
        chain_mode = bool(QApplication.keyboardModifiers() & Qt.ControlModifier)
        if not chain_mode and len(self.panel.items) >= 2:
            self.hl = []
        self.hl.append((typ, idx, pos))
        self.panel.add(it, chain_mode)
        self._highlight()

    def _highlight(self):
        if not self.panel.items:
            self.hl = []
        self.viewer.show_selection(self.hl[-len(self.panel.items):] if self.panel.items else [])

    def _snap_vertex(self, shape, pos, px=12.0):
        """A click near a corner (on screen) measures the corner point."""
        if not self.panel.cb_pts.isChecked():
            return None
        r = self.viewer.ren

        def disp(p):
            r.SetWorldPoint(p[0], p[1], p[2], 1.0)
            r.WorldToDisplay()
            return r.GetDisplayPoint()
        hx, hy, _ = disp(pos)
        best = None
        for vtx in shape.Vertices():
            p = vtx.toTuple()
            x, y, _ = disp(p)
            dd = math.hypot(x - hx, y - hy)
            if dd < px and (best is None or dd < best[0]):
                best = (dd, p)
        return item_vertex(best[1], "Ecke") if best else None


# ----------------------------------------------------------------------------- 2D helpers
def edge_from_points(pts):
    """Polyline (list of (x, y)) -> cq.Edge (2 points) or cq.Wire, in the XY plane."""
    vs = [cq.Vector(x, y, 0) for x, y in pts]
    if len(vs) == 2:
        return cq.Edge.makeLine(vs[0], vs[1])
    return cq.Wire.makePolygon(vs)


def circle_edge(cx, cy, r):
    return cq.Edge.makeCircle(r, pnt=cq.Vector(cx, cy, 0), dir=cq.Vector(0, 0, 1))


def arc_edge(p1, pm, p2):
    return cq.Edge.makeThreePointArc(cq.Vector(p1[0], p1[1], 0), cq.Vector(pm[0], pm[1], 0), cq.Vector(p2[0], p2[1], 0))
