# -*- coding: utf-8 -*-
# PA CAD - pacad_fea_ui.py
# Version : 7.0.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : analysis environment (Gestellanalyse): 3D view of the beam model, supports, ground,
#           load cases, results, force diagrams, tests, report (PDF) and tables (Excel)
"""Window of the analysis environment."""
import os
import math
import html as _html
import numpy as np
from PySide6.QtCore import Qt, QPointF, QRectF, QSizeF, QMarginsF, Signal, QUrl
from PySide6.QtGui import (QPainter, QPen, QColor, QBrush, QFont, QImage, QPolygonF, QAction, QKeySequence, QPdfWriter, QPageSize,
                           QPageLayout, QTextDocument, QFontMetricsF)
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QToolBar, QDockWidget, QTabWidget,
                               QTableWidget, QTableWidgetItem, QComboBox, QLabel, QPushButton, QDialog, QDialogButtonBox,
                               QDoubleSpinBox, QCheckBox, QMessageBox, QFileDialog, QInputDialog, QTextBrowser, QHeaderView,
                               QAbstractItemView, QSlider, QMenu, QToolButton, QLineEdit, QApplication, QSpinBox)
import pacad_fea as F

APP = "PA CAD"
BG, FG, GRID = QColor("#1c1c1e"), QColor("#e5e5ea"), QColor("#3a3a3c")
ORANGE, BLUE, GREEN, RED = QColor("#ff9f0a"), QColor("#0a84ff"), QColor("#30d158"), QColor("#ff453a")


def de(v, nd=1, unit=""):
    """German number"""
    if v is None:
        return "-"
    if isinstance(v, float) and (math.isinf(v) or math.isnan(v)):
        return "∞" if v > 0 else "-"
    s = ("%%.%df" % nd) % v
    if float(s) == 0:
        s = s.lstrip("-")
    a, _, b = s.partition(".")
    neg = a.startswith("-")
    a = a.lstrip("-")
    a = ".".join([a[max(0, i - 3):i] for i in range(len(a), 0, -3)][::-1])
    return ("-" if neg else "") + a + (("," + b) if b else "") + ((" " + unit) if unit else "")


def kn(v):
    """force for labels: N below 1000, else kN"""
    return de(v, 0, "N") if abs(v) < 1000 else de(v / 1000.0, 2, "kN")


def knm(v):
    return de(v / 1000.0, 1, "Nm") if abs(v) < 1e6 else de(v / 1e6, 2, "kNm")


def heat(t):
    """0 .. 1 -> blue, green, yellow, red"""
    t = min(max(float(t), 0.0), 1.0)
    stops = [(0.0, (10, 132, 255)), (0.35, (48, 209, 88)), (0.7, (255, 214, 10)), (1.0, (255, 69, 58))]
    for k in range(len(stops) - 1):
        a, b = stops[k], stops[k + 1]
        if t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return QColor(*[int(a[1][i] + (b[1][i] - a[1][i]) * f) for i in range(3)])
    return QColor(*stops[-1][1])


# ==========================================================================
# 3D view of the beam model (own painter: the same picture on screen, in the report and in tests)
# ==========================================================================
class FrameView(QWidget):
    picked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.model = None
        self.res = None
        self.mode = "util"
        self.defo = 1.0              # factor on the automatic deformation scale (0 = off)
        self.dscale = 1.0            # factor on the diagram size
        self.show = {"loads": True, "sup": True, "names": False, "react": True, "values": True, "conn": True}
        self.az, self.el, self.zoom, self.pan = -35.0, 22.0, 1.0, QPointF(0, 0)
        self.sel = []                # picked points: (member index, s, xyz)
        self.sel_member = None
        self.shape = None            # mode shape (n x 6) instead of a result
        self.title = ""
        self.light = False
        self._drag = None
        self.setMinimumSize(420, 320)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)

    # ---- camera
    def _basis(self):
        up = -self.model.g_dir() if self.model is not None else np.array([0, 0, 1.0])
        h = np.array([1.0, 0, 0]) if abs(up[0]) < 0.9 else np.array([0, 1.0, 0])
        e1 = F._unit(np.cross(up, h))
        e2 = np.cross(up, e1)
        a, b = math.radians(self.az), math.radians(self.el)
        right = math.cos(a) * e1 + math.sin(a) * e2
        fwd = -math.sin(a) * e1 + math.cos(a) * e2
        upv = math.cos(b) * up + math.sin(b) * fwd
        return right, upv

    def _fit(self, w, h):
        pts = self._all_points()
        if len(pts) == 0:
            return np.zeros(3), 1.0
        c = (pts.min(0) + pts.max(0)) / 2
        r, u = self._basis()
        x, y = (pts - c) @ r, (pts - c) @ u
        sx = (w - 150) / max(np.ptp(x), 1e-6)
        sy = (h - 120) / max(np.ptp(y), 1e-6)
        return c, min(sx, sy)

    def _all_points(self):
        m = self.model
        if m is None or not m.members:
            return np.zeros((0, 3))
        return np.array([q for mb in m.members if mb["include"] for q in mb["line"]])

    def size_model(self):
        p = self._all_points()
        return float(np.linalg.norm(np.ptp(p, axis=0))) if len(p) else 1.0

    def project(self, p, w=None, h=None):
        w, h = w or self.width(), h or self.height()
        c, s = self._cam
        r, u = self._basis()
        d = np.asarray(p, float) - c
        return QPointF(w / 2 + self.pan.x() + (d @ r) * s * self.zoom, h / 2 + self.pan.y() - (d @ u) * s * self.zoom)

    # ---- interaction
    def mousePressEvent(self, ev):
        self._drag = (ev.position(), ev.button(), False)

    def mouseMoveEvent(self, ev):
        if not self._drag:
            return
        p0, btn, _ = self._drag
        d = ev.position() - p0
        if abs(d.x()) + abs(d.y()) < 3:
            return
        if btn == Qt.LeftButton and not (ev.modifiers() & Qt.ShiftModifier):
            self.az -= d.x() * 0.4
            self.el = min(89.0, max(-89.0, self.el + d.y() * 0.4))
        else:
            self.pan += d
        self._drag = (ev.position(), btn, True)
        self.update()

    def mouseReleaseEvent(self, ev):
        if self._drag and not self._drag[2] and ev.button() == Qt.LeftButton:
            self.pick(ev.position(), bool(ev.modifiers() & Qt.ControlModifier))
        self._drag = None

    def wheelEvent(self, ev):
        self.zoom = min(60.0, max(0.1, self.zoom * (1.15 if ev.angleDelta().y() > 0 else 1 / 1.15)))
        self.update()

    def mouseDoubleClickEvent(self, ev):
        self.zoom, self.pan = 1.0, QPointF(0, 0)
        self.update()

    def pick(self, pos, add=False):
        """nearest point on a member (snaps to ends, connection points and existing model nodes)"""
        m = self.model
        if m is None:
            return
        self._cam = self._fit(self.width(), self.height())
        best = None
        for i in m.used():
            ln = m.members[i]["line"]
            s0 = 0.0
            for k in range(len(ln) - 1):
                a, b = self.project(ln[k]), self.project(ln[k + 1])
                d = b - a
                ll = d.x() ** 2 + d.y() ** 2
                t = 0.0 if ll < 1e-9 else min(1.0, max(0.0, ((pos.x() - a.x()) * d.x() + (pos.y() - a.y()) * d.y()) / ll))
                q = a + d * t
                dist = math.hypot(pos.x() - q.x(), pos.y() - q.y())
                seg = float(np.linalg.norm(ln[k + 1] - ln[k]))
                if best is None or dist < best[0]:
                    best = (dist, i, s0 + t * seg)
                s0 += seg
        if best is None or best[0] > 14:
            if not add:
                self.sel, self.sel_member = [], None
            self.update()
            self.picked.emit()
            return
        _, i, s = best
        mb = m.members[i]
        cands = [0.0, mb["L"], mb["L"] / 2] + [c["si"] for c in m.connections if c["i"] == i] + [c["sj"] for c in m.connections if c["j"] == i]
        cands += [F._closest_on_line(mb["line"], np.asarray(sp["pos"], float))[1] for sp in m.supports
                  if F._closest_on_line(mb["line"], np.asarray(sp["pos"], float))[2] < 1.0]
        px = max(np.linalg.norm(np.array([self.project(F.point_at(mb["line"], 0)).x() - self.project(F.point_at(mb["line"], mb["L"])).x(),
                                         self.project(F.point_at(mb["line"], 0)).y() - self.project(F.point_at(mb["line"], mb["L"])).y()])), 1e-6) / mb["L"]
        near = min(cands, key=lambda c: abs(c - s))
        if abs(near - s) * px < 12:
            s = near
        hit = (i, float(s), F.point_at(mb["line"], s))
        self.sel = (self.sel + [hit]) if add else [hit]
        self.sel_member = i
        self.update()
        self.picked.emit()

    # ---- painting
    def paintEvent(self, ev):
        p = QPainter(self)
        self.draw(p, self.width(), self.height())
        p.end()

    def image(self, w=1500, h=950, light=True):
        img = QImage(w, h, QImage.Format_RGB32)
        old = (self.light, self.pan, self.zoom)
        self.light, self.pan, self.zoom = light, QPointF(0, 0), 1.0
        p = QPainter(img)
        self.draw(p, w, h, 1.6)
        p.end()
        self.light, self.pan, self.zoom = old
        return img

    def _value(self, mres, key):
        d = mres["diag"]
        return {"util": d["util"] * 100.0, "sv": d["sv"], "disp": None}.get(key, d.get(key))

    def draw(self, p, w, h, fs=1.0):
        bg, fg = (QColor("#ffffff"), QColor("#1c1c1e")) if self.light else (BG, FG)
        p.fillRect(0, 0, w, h, bg)
        p.setRenderHint(QPainter.Antialiasing, True)
        m = self.model
        f = QFont(self.font())
        f.setPointSizeF(max(7.0, f.pointSizeF() * fs))
        p.setFont(f)
        if m is None or not m.members:
            p.setPen(fg)
            p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, "Kein Modell")
            return
        self._cam = self._fit(w, h)
        P = lambda q: self.project(q, w, h)
        size = self.size_model()
        up = -m.g_dir()
        res = self.res if (self.res and "error" not in self.res) else None
        # ground
        gs = [np.asarray(s["pos"], float) for s in m.supports if s.get("ground") or s.get("kind") in ("gelenkig", "eingespannt")]
        if gs:
            base = min(float(q @ up) for q in gs)
            pts = self._all_points()
            c = (pts.min(0) + pts.max(0)) / 2
            hh = np.array([1.0, 0, 0]) if abs(up[0]) < 0.9 else np.array([0, 1.0, 0])
            e1 = F._unit(np.cross(up, hh))
            e2 = np.cross(up, e1)
            r1 = max(np.ptp(pts @ e1), size * 0.2) * 0.62
            r2 = max(np.ptp(pts @ e2), size * 0.2) * 0.62
            c0 = c - up * (c @ up - base)
            poly = QPolygonF([P(c0 + sx * r1 * e1 + sy * r2 * e2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            p.setPen(QPen(QColor(120, 120, 128, 120), 1))
            p.setBrush(QBrush(QColor(120, 120, 128, 28 if not self.light else 40)))
            p.drawPolygon(poly)
        # deformation
        U = None
        if self.shape is not None and m.nodes is not None:
            U = self.shape[:, :3]
        elif res is not None:
            U = res["U"][:, :3]
        fac = 0.0
        if U is not None and self.defo > 0:
            umax = float(np.max(np.linalg.norm(U, axis=1)))
            fac = (0.06 * size / umax * self.defo) if umax > 1e-12 else 0.0
        vmax = 1.0
        key = self.mode
        diag = key in ("N", "Vy", "Vz", "T", "My", "Mz")
        if res is not None:
            if key == "util":
                vmax = max(100.0, max((mr["util"] for mr in res["members"].values()), default=0) * 100)
            elif key == "sv":
                vmax = max((mr["sv"] for mr in res["members"].values()), default=1.0) or 1.0
            elif key == "disp":
                vmax = res["umax"] or 1.0
            else:
                vmax = max((float(np.max(np.abs(mr["diag"][key]))) for mr in res["members"].values()), default=1.0) or 1.0
        # links
        if self.show["conn"] and m.nodes is not None:
            for a, b, ci in getattr(m, "links", []):
                pa, pb = m.nodes[a], m.nodes[b]
                if U is not None and fac:
                    pa, pb = pa + U[a] * fac, pb + U[b] * fac
                kind = m.connections[ci].get("kind") if ci < len(m.connections) else "starr"
                p.setPen(QPen(QColor("#bf5af2") if kind == "gelenkig" else QColor(142, 142, 147), 1.4 * fs, Qt.DashLine))
                p.drawLine(P(pa), P(pb))
        # members
        for i, mb in enumerate(m.members):
            if not mb["include"] or mb["E"] <= 0:
                continue
            wd = min(8.0, max(2.2, mb["dim"] * self._cam[1] * self.zoom * 0.5)) * fs
            ln = mb["line"]
            if res is None and self.shape is None or i not in getattr(m, "m_nodes", {}):
                col = ORANGE if i == self.sel_member else (QColor("#5e7ea8") if not self.light else QColor("#3c4860"))
                p.setPen(QPen(col, wd, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                p.drawPolyline(QPolygonF([P(q) for q in ln]))
            else:
                ids, sl = m.m_nodes[i]
                p.setPen(QPen(QColor(110, 110, 115, 150), 1.0 * fs))
                p.drawPolyline(QPolygonF([P(q) for q in ln]))
                pos = np.array([m.nodes[n] + (U[n] * fac if fac else 0) for n in ids])
                mr = res["members"].get(i) if res is not None else None
                for k in range(len(ids) - 1):
                    if mr is None:
                        col = BLUE
                    elif key == "disp":
                        col = heat((np.linalg.norm(U[ids[k]]) + np.linalg.norm(U[ids[k + 1]])) / 2 / vmax)
                    elif diag:
                        col = QColor("#8e8e93")
                    else:
                        v = self._value(mr, key)
                        col = heat(max(abs(v[2 * k]), abs(v[2 * k + 1])) / vmax)
                    p.setPen(QPen(col, wd, Qt.SolidLine, Qt.RoundCap))
                    p.drawLine(P(pos[k]), P(pos[k + 1]))
                if mr is not None and diag:
                    self._diagram(p, P, m, mb, mr, key, vmax, size, pos, fs, fg)
                if i == self.sel_member:
                    p.setPen(QPen(ORANGE, 1.5 * fs, Qt.DotLine))
                    p.drawPolyline(QPolygonF([P(q) for q in pos]))
            if self.show["names"]:
                p.setPen(fg)
                p.drawText(P(F.point_at(ln, mb["L"] / 2)) + QPointF(6, -6), mb["name"])
        # supports
        if self.show["sup"]:
            for k, s in enumerate(m.supports):
                q = np.asarray(s["pos"], float)
                lifted = res is not None and k in res.get("lifted", [])
                c = P(q)
                col = RED if lifted else GREEN
                p.setPen(QPen(col, 1.6 * fs))
                p.setBrush(QBrush(QColor(col.red(), col.green(), col.blue(), 70)))
                r = 9 * fs
                if all(s["fix"]):
                    p.drawRect(QRectF(c.x() - r * 0.8, c.y(), r * 1.6, r * 0.9))
                else:
                    p.drawPolygon(QPolygonF([c, c + QPointF(-r, r * 1.5), c + QPointF(r, r * 1.5)]))
                if s.get("ground"):
                    p.drawLine(c + QPointF(-r * 1.3, r * 1.5 + 3 * fs), c + QPointF(r * 1.3, r * 1.5 + 3 * fs))
        # loads of the case
        cs = self.case
        if self.show["loads"] and cs is not None:
            fm = max([np.linalg.norm(l["vec"]) for l in cs["loads"] if l["type"] == "F"] + [1e-9])
            for l in cs["loads"]:
                if l["type"] == "F":
                    v = np.array(l["vec"], float)
                    n = np.linalg.norm(v)
                    if n < 1e-12:
                        continue
                    ln_ = size * (0.07 + 0.09 * n / fm)
                    self._arrow(p, P(np.array(l["pos"]) - v / n * ln_), P(l["pos"]), ORANGE, 2.2 * fs, kn(n), fs)
                elif l["type"] == "M":
                    c = P(l["pos"])
                    p.setPen(QPen(QColor("#bf5af2"), 2 * fs))
                    p.setBrush(Qt.NoBrush)
                    p.drawArc(QRectF(c.x() - 14 * fs, c.y() - 14 * fs, 28 * fs, 28 * fs), 30 * 16, 280 * 16)
                    p.drawText(c + QPointF(16 * fs, -10 * fs), knm(np.linalg.norm(l["vec"])))
                elif l["type"] == "m":
                    c = P(l["pos"])
                    p.setPen(QPen(ORANGE, 1.5 * fs))
                    p.setBrush(QBrush(ORANGE))
                    p.drawEllipse(c, 6 * fs, 6 * fs)
                    p.drawText(c + QPointF(9 * fs, -6 * fs), de(l["kg"], 1, "kg"))
                elif l["type"] == "q" and 0 <= l.get("member", -1) < len(m.members):
                    mb = m.members[l["member"]]
                    v = np.array(l["vec"], float)
                    n = np.linalg.norm(v)
                    if n > 1e-12:
                        for t in np.linspace(0, 1, 7):
                            q = F.point_at(mb["line"], mb["L"] * t)
                            self._arrow(p, P(q - v / n * size * 0.05), P(q), ORANGE, 1.2 * fs, "", fs)
                        p.setPen(ORANGE)
                        p.drawText(P(F.point_at(mb["line"], mb["L"] / 2) - v / n * size * 0.06) + QPointF(4, -4), de(n, 3, "N/mm"))
        # reactions
        if res is not None and self.show["react"]:
            rm = max([np.linalg.norm(r["F"]) for r in res["reactions"]] + [1e-9])
            for r in res["reactions"]:
                n = np.linalg.norm(r["F"])
                if n < 1e-6 * rm or r["lifted"]:
                    continue
                v = r["F"] / n
                self._arrow(p, P(r["pos"] - v * size * (0.05 + 0.07 * n / rm)), P(r["pos"]), GREEN, 2.0 * fs, kn(n), fs, below=True)
        # selection
        for (i, s, q) in self.sel:
            c = P(q)
            p.setPen(QPen(ORANGE, 2 * fs))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(c, 7 * fs, 7 * fs)
            p.drawLine(c + QPointF(-11 * fs, 0), c + QPointF(11 * fs, 0))
            p.drawLine(c + QPointF(0, -11 * fs), c + QPointF(0, 11 * fs))
        # gravity arrow, axes, legend, title
        o = QPointF(54 * fs, h - 60 * fs)
        r_, u_ = self._basis()
        for name, v, col in (("X", (1, 0, 0), RED), ("Y", (0, 1, 0), GREEN), ("Z", (0, 0, 1), BLUE)):
            v = np.array(v, float)
            e = o + QPointF(float(v @ r_), -float(v @ u_)) * 30 * fs
            p.setPen(QPen(col, 2 * fs))
            p.drawLine(o, e)
            p.drawText(e + QPointF(3, 3), name)
        g = m.g_dir()
        go = QPointF(w - 60 * fs, h - 92 * fs)
        self._arrow(p, go, go + QPointF(float(g @ r_), -float(g @ u_)) * 46 * fs, QColor("#64d2ff"), 2.4 * fs, "g", fs)
        if res is not None and self.shape is None:
            name = dict((k, n) for k, n, _ in F.RESULTS)[key]
            unit = dict((k, u) for k, _, u in F.RESULTS)[key]
            if not diag:
                x0, y0, bw, bh = w - 34 * fs, 40 * fs, 14 * fs, min(260 * fs, h * 0.5)
                for k in range(60):
                    p.fillRect(QRectF(x0, y0 + bh * (1 - (k + 1) / 60.0), bw, bh / 60.0 + 1), heat((k + 0.5) / 60.0))
                p.setPen(fg)
                for t in (0, 0.25, 0.5, 0.75, 1.0):
                    p.drawText(QRectF(x0 - 110 * fs, y0 + bh * (1 - t) - 9 * fs, 104 * fs, 18 * fs), Qt.AlignRight | Qt.AlignVCenter,
                               de(vmax * t, 0 if vmax >= 20 else 2))
                p.drawText(QRectF(x0 - 150 * fs, y0 - 26 * fs, 164 * fs, 20 * fs), Qt.AlignRight, "%s [%s]" % (name, unit))
        p.setPen(fg)
        f2 = QFont(f)
        f2.setBold(True)
        p.setFont(f2)
        tw = w - (200 if (res is not None and self.shape is None and not diag) else 24) * fs
        p.drawText(QRectF(12 * fs, 8 * fs, tw, 24 * fs), Qt.AlignLeft | Qt.AlignVCenter, QFontMetricsF(f2).elidedText(self.title, Qt.ElideRight, tw))
        p.setFont(f)

    case = None

    def _arrow(self, p, a, b, col, wd, text, fs, below=False):
        p.setPen(QPen(col, wd, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(QBrush(col))
        p.drawLine(a, b)
        d = b - a
        n = math.hypot(d.x(), d.y())
        if n > 1e-6:
            ux, uy = d.x() / n, d.y() / n
            s = 5.5 * fs + wd
            p.drawPolygon(QPolygonF([b, b - QPointF(ux * 2 * s - uy * s * 0.6, uy * 2 * s + ux * s * 0.6), b - QPointF(ux * 2 * s + uy * s * 0.6, uy * 2 * s - ux * s * 0.6)]))
        if text:
            p.drawText(a + QPointF(5 * fs, (14 if below else -5) * fs), text)

    def _diagram(self, p, P, m, mb, mr, key, vmax, size, pos, fs, fg):
        v = mr["diag"][key]
        s = mr["diag"]["s"]
        sec = mb["sec"]
        ax = {"Vy": sec["ey"], "Mz": sec["ey"]}.get(key, sec["ez"])
        if key in ("N", "T"):
            up = -m.g_dir()
            a = F._unit(mb["line"][-1] - mb["line"][0])
            ax = F._unit(np.cross(a, np.cross(up, a))) if abs(a @ up) < 0.95 else sec["ey"]
        sc = 0.13 * size * self.dscale / vmax
        col = {"N": QColor("#64d2ff"), "T": QColor("#bf5af2"), "Vy": QColor("#30d158"), "Vz": QColor("#30d158")}.get(key, ORANGE)
        base, top = [], []
        ids, sl = m.m_nodes[m.members.index(mb)]
        pmap = dict(zip([round(x, 4) for x in sl], pos))
        for k in range(len(v)):
            q = pmap.get(round(float(s[k]), 4))
            if q is None:
                q = F.point_at(mb["line"], float(s[k]))
            base.append(P(q))
            top.append(P(q + ax * float(v[k]) * sc))
        p.setPen(QPen(col, 1.2 * fs))
        p.setBrush(QBrush(QColor(col.red(), col.green(), col.blue(), 60)))
        for k in range(0, len(v) - 1, 2):
            p.drawPolygon(QPolygonF([base[k], top[k], top[k + 1], base[k + 1]]))
        if self.show["values"]:
            k = int(np.argmax(np.abs(v)))
            if abs(v[k]) > 0.02 * vmax:
                p.setPen(fg)
                p.drawText(top[k] + QPointF(4, -4), kn(v[k]) if key in ("N", "Vy", "Vz") else knm(v[k]))


# ==========================================================================
# chart: any result along a member, several load cases; polar chart for direction tests
# ==========================================================================
class Chart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.series = []             # [(label, x array, y array)]
        self.polar = None            # [(label angle deg, value)]
        self.xlab, self.ylab, self.title = "Lage auf dem Stab [mm]", "", ""
        self.limit = None
        self.setMinimumSize(320, 220)

    def paintEvent(self, ev):
        p = QPainter(self)
        self.draw(p, self.width(), self.height())
        p.end()

    def image(self, w=1300, h=640):
        img = QImage(w, h, QImage.Format_RGB32)
        p = QPainter(img)
        self.draw(p, w, h, True, 1.5)
        p.end()
        return img

    def draw(self, p, w, h, light=False, fs=1.0):
        bg, fg, grid = (QColor("#ffffff"), QColor("#1c1c1e"), QColor("#d1d1d6")) if light else (BG, FG, GRID)
        p.fillRect(0, 0, w, h, bg)
        p.setRenderHint(QPainter.Antialiasing, True)
        f = QFont(self.font())
        f.setPointSizeF(max(7.0, f.pointSizeF() * fs))
        p.setFont(f)
        cols = [BLUE, ORANGE, GREEN, RED, QColor("#bf5af2"), QColor("#64d2ff"), QColor("#ffd60a"), QColor("#ac8e68")]
        p.setPen(fg)
        p.drawText(QRectF(0, 4 * fs, w, 22 * fs), Qt.AlignHCenter, self.title)
        if self.polar:
            c = QPointF(w / 2, h / 2 + 10 * fs)
            R = min(w, h) / 2 - 46 * fs
            vm = max(max(v for _, v in self.polar if math.isfinite(v)), self.limit or 0, 1e-9) * 1.05
            p.setPen(QPen(grid, 1))
            p.setBrush(Qt.NoBrush)
            for t in (0.25, 0.5, 0.75, 1.0):
                p.drawEllipse(c, R * t, R * t)
                p.drawText(c + QPointF(4, -R * t - 2), de(vm * t, 0 if vm > 20 else 2))
            pts = []
            n = len(self.polar)
            for k, (lab, v) in enumerate(self.polar):
                a = 2 * math.pi * k / n
                d = QPointF(math.cos(a), -math.sin(a))
                p.setPen(QPen(grid, 1))
                p.drawLine(c, c + d * R)
                p.setPen(fg)
                p.drawText(QRectF(c.x() + d.x() * (R + 22 * fs) - 30 * fs, c.y() + d.y() * (R + 16 * fs) - 9 * fs, 60 * fs, 18 * fs), Qt.AlignCenter, lab)
                pts.append(c + d * (R * (min(v, vm) if math.isfinite(v) else vm) / vm))
            if self.limit:
                p.setPen(QPen(RED, 1.5 * fs, Qt.DashLine))
                p.drawEllipse(c, R * self.limit / vm, R * self.limit / vm)
            p.setPen(QPen(BLUE, 2 * fs))
            p.setBrush(QBrush(QColor(10, 132, 255, 60)))
            p.drawPolygon(QPolygonF(pts))
            p.setPen(fg)
            p.drawText(QRectF(0, h - 22 * fs, w, 20 * fs), Qt.AlignHCenter, self.ylab)
            return
        if not self.series:
            p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, "Erst berechnen, dann einen Stab anklicken")
            return
        L, T, Rm, B = 86 * fs, 34 * fs, 18 * fs, 46 * fs
        xs = np.concatenate([s[1] for s in self.series])
        ys = np.concatenate([s[2] for s in self.series])
        x0, x1 = float(xs.min()), float(xs.max())
        y0, y1 = min(float(ys.min()), 0.0), max(float(ys.max()), 0.0)
        if x1 - x0 < 1e-9:
            x1 = x0 + 1
        if y1 - y0 < 1e-12:
            y1 = y0 + 1
        pad = (y1 - y0) * 0.08
        y0, y1 = y0 - pad, y1 + pad
        X = lambda x: L + (x - x0) / (x1 - x0) * (w - L - Rm)
        Y = lambda y: T + (1 - (y - y0) / (y1 - y0)) * (h - T - B)
        p.setPen(QPen(grid, 1))
        for k in range(6):
            yy = y0 + (y1 - y0) * k / 5
            p.drawLine(QPointF(L, Y(yy)), QPointF(w - Rm, Y(yy)))
            xx = x0 + (x1 - x0) * k / 5
            p.drawLine(QPointF(X(xx), T), QPointF(X(xx), h - B))
        p.setPen(fg)
        for k in range(6):
            yy = y0 + (y1 - y0) * k / 5
            p.drawText(QRectF(0, Y(yy) - 9 * fs, L - 6, 18 * fs), Qt.AlignRight | Qt.AlignVCenter, de(yy, 0 if max(abs(y0), abs(y1)) >= 100 else 2))
            xx = x0 + (x1 - x0) * k / 5
            p.drawText(QRectF(X(xx) - 40 * fs, h - B + 4, 80 * fs, 18 * fs), Qt.AlignCenter, de(xx, 0))
        p.setPen(QPen(fg, 1.4))
        p.drawLine(QPointF(L, Y(0)), QPointF(w - Rm, Y(0)))
        for k, (lab, x, y) in enumerate(self.series):
            col = cols[k % len(cols)]
            p.setPen(QPen(col, 2 * fs))
            p.drawPolyline(QPolygonF([QPointF(X(a), Y(b)) for a, b in zip(x, y)]))
            p.drawText(QPointF(L + 8 + 150 * fs * (k % 5), T - 6 + 14 * fs * (k // 5)), lab)
        p.setPen(fg)
        p.drawText(QRectF(L, h - 22 * fs, w - L - Rm, 20 * fs), Qt.AlignHCenter, self.xlab)
        p.save()
        p.translate(14 * fs, h / 2)
        p.rotate(-90)
        p.drawText(QRectF(-h / 2, -10 * fs, h, 20 * fs), Qt.AlignHCenter, self.ylab)
        p.restore()


# ==========================================================================
# dialogs
# ==========================================================================
DIRS = [("nach unten (Schwerkraft)", None), ("nach oben", "up"), ("+X", (1, 0, 0)), ("-X", (-1, 0, 0)), ("+Y", (0, 1, 0)), ("-Y", (0, -1, 0)),
        ("+Z", (0, 0, 1)), ("-Z", (0, 0, -1)), ("frei: Komponenten", "xyz"), ("frei: Winkel", "ang")]


class LoadDialog(QDialog):
    """force, moment, extra mass or line load"""

    def __init__(self, parent, model, kind, where):
        super().__init__(parent)
        self.model, self.kind = model, kind
        self.setWindowTitle({"F": "Kraft", "M": "Moment", "m": "Zusatzmasse", "q": "Streckenlast"}[kind])
        f = QFormLayout(self)
        f.addRow(QLabel(where))
        self.val = QDoubleSpinBox()
        self.val.setRange(0, 1e9)
        self.val.setDecimals(3)
        self.unit = QComboBox()
        self.unit.addItems({"F": ["N", "kN", "kg (Gewichtskraft)"], "M": ["Nm", "Nmm", "kNm"], "m": ["kg"], "q": ["N/mm", "N/m", "kN/m", "kg/m"]}[kind])
        self.val.setValue({"F": 1000, "M": 100, "m": 50, "q": 1}[kind])
        h = QHBoxLayout()
        h.addWidget(self.val, 1)
        h.addWidget(self.unit)
        f.addRow("Größe", h)
        self.dir = QComboBox()
        self.dir.addItems([d[0] for d in DIRS] if kind != "M" else ["um +X", "um -X", "um +Y", "um -Y", "um +Z", "um -Z", "frei: Komponenten"])
        self.xyz = [QDoubleSpinBox() for _ in range(3)]
        for s_ in self.xyz:
            s_.setRange(-1e9, 1e9)
            s_.setDecimals(3)
        hx = QHBoxLayout()
        for n, s_ in zip("XYZ", self.xyz):
            hx.addWidget(QLabel(n))
            hx.addWidget(s_, 1)
        self.a1, self.a2 = QDoubleSpinBox(), QDoubleSpinBox()
        self.a1.setRange(-360, 360)
        self.a2.setRange(-90, 90)
        self.a1.setSuffix(" ° in der Bodenebene")
        self.a2.setSuffix(" ° nach oben (+) / unten (-)")
        ha = QHBoxLayout()
        ha.addWidget(self.a1)
        ha.addWidget(self.a2)
        if kind != "m":
            f.addRow("Richtung", self.dir)
            self.rx = QWidget()
            self.rx.setLayout(hx)
            self.ra = QWidget()
            self.ra.setLayout(ha)
            f.addRow("Anteile X / Y / Z", self.rx)
            if kind != "M":
                f.addRow("Winkel", self.ra)
            self.dir.currentIndexChanged.connect(self._upd)
            self._upd()
        else:
            f.addRow(QLabel("Die Masse wirkt mit der Schwerkraft und den Beschleunigungen des Lastfalls."))
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def _upd(self):
        t = self.dir.currentText()
        self.rx.setVisible("Komponenten" in t)
        if self.kind != "M":
            self.ra.setVisible("Winkel" in t)

    def vector(self):
        """load vector in N, Nmm or N/mm"""
        v = self.val.value()
        u = self.unit.currentText()
        fac = {"N": 1, "kN": 1000, "kg (Gewichtskraft)": F.G_ACC, "Nm": 1000, "Nmm": 1, "kNm": 1e6, "N/mm": 1, "N/m": 1e-3, "kN/m": 1,
               "kg/m": F.G_ACC * 1e-3, "kg": 1}[u]
        v *= fac
        if self.kind == "m":
            return v
        t = self.dir.currentText()
        g = self.model.g_dir()
        if self.kind == "M":
            if "Komponenten" in t:
                d = np.array([s.value() for s in self.xyz])
                return (F._unit(d) * v) if np.linalg.norm(d) > 1e-12 else np.zeros(3)
            return np.array(F.AXES[t.replace("um ", "")], float) * v
        d = dict(DIRS)[t]
        if d is None:
            d = g
        elif isinstance(d, str) and d == "up":
            d = -g
        elif isinstance(d, str) and d == "xyz":
            d = np.array([s.value() for s in self.xyz])
        elif isinstance(d, str) and d == "ang":
            up = -g
            hh = np.array([1.0, 0, 0]) if abs(up[0]) < 0.9 else np.array([0, 1.0, 0])
            e1 = hh - up * (hh @ up)
            e1 = F._unit(e1)
            e2 = np.cross(up, e1)
            a, b = math.radians(self.a1.value()), math.radians(self.a2.value())
            d = math.cos(b) * (math.cos(a) * e1 + math.sin(a) * e2) + math.sin(b) * up
        d = np.array(d, float)
        return (F._unit(d) * v) if np.linalg.norm(d) > 1e-12 else np.zeros(3)


class SupportDialog(QDialog):
    def __init__(self, parent, where):
        super().__init__(parent)
        self.setWindowTitle("Lager")
        f = QFormLayout(self)
        f.addRow(QLabel(where))
        self.kind = QComboBox()
        self.kind.addItems(["fest eingespannt (nichts bewegt sich)", "gelenkig (hält, dreht frei)", "aufliegend auf dem Boden (nur Druck, kann abheben)",
                            "Loslager (hält nur gegen die Schwerkraft)", "frei wählen"])
        f.addRow("Art", self.kind)
        self.cb = [QCheckBox(t) for t in ("X", "Y", "Z", "Drehung um X", "Drehung um Y", "Drehung um Z")]
        h = QHBoxLayout()
        for c in self.cb:
            h.addWidget(c)
        self.row = QWidget()
        self.row.setLayout(h)
        f.addRow("gehalten", self.row)
        self.kind.currentIndexChanged.connect(lambda *_: self.row.setVisible(self.kind.currentIndex() == 4))
        self.row.setVisible(False)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def result_for(self, model):
        k = self.kind.currentIndex()
        g = np.abs(model.g_dir())
        if k == 0:
            return [True] * 6, False, "eingespannt"
        if k == 1:
            return [True] * 3 + [False] * 3, False, "gelenkig"
        if k == 2:
            return [True] * 3 + [False] * 3, True, "aufliegend"
        if k == 3:
            return [bool(x > 0.5) for x in g] + [False] * 3, False, "Loslager"
        return [c.isChecked() for c in self.cb], False, "frei"


class CaseDialog(QDialog):
    """properties of a load case: gravity and accelerations"""

    def __init__(self, parent, case):
        super().__init__(parent)
        self.setWindowTitle("Lastfall")
        f = QFormLayout(self)
        self.name = QLineEdit(case["name"])
        f.addRow("Name", self.name)
        self.grav = QCheckBox("Eigengewicht (Schwerkraft) wirkt")
        self.grav.setChecked(case["gravity"])
        f.addRow(self.grav)
        self.gf = QDoubleSpinBox()
        self.gf.setRange(0, 20)
        self.gf.setDecimals(2)
        self.gf.setValue(case["g_factor"])
        f.addRow("Faktor auf das Eigengewicht", self.gf)
        self.acc = [QDoubleSpinBox() for _ in range(3)]
        h = QHBoxLayout()
        for n, s_, v in zip("XYZ", self.acc, case["acc"]):
            s_.setRange(-50, 50)
            s_.setDecimals(2)
            s_.setValue(v)
            s_.setSuffix(" g")
            h.addWidget(QLabel(n))
            h.addWidget(s_, 1)
        f.addRow("Zusätzliche Beschleunigung", h)
        pre = QComboBox()
        pre.addItems(["Vorgabe wählen ...", "Bremsen 0,8 g nach +X", "Bremsen 0,8 g nach -X", "Kurvenfahrt 0,5 g nach +Y", "Kurvenfahrt 0,5 g nach -Y",
                      "Stoß 1 g nach unten zusätzlich", "Anheben mit Kran 1,3-fach", "keine"])
        pre.currentIndexChanged.connect(self._pre)
        f.addRow("Vorgaben", pre)
        self.pre = pre
        self.note = QLineEdit(case.get("note", ""))
        f.addRow("Bemerkung", self.note)
        f.addRow(QLabel("Beschleunigungen wirken als Trägheitskraft auf alle Massen (Eigengewicht und Zusatzmassen):\n"
                        "0,8 g nach +X drückt alles mit dem 0,8-fachen Gewicht in Richtung +X."))
        self.gdir = parent.model.g_dir() if hasattr(parent, "model") else np.array([0, 0, -1.0])
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def _pre(self, i):
        v = {1: (0.8, 0, 0), 2: (-0.8, 0, 0), 3: (0, 0.5, 0), 4: (0, -0.5, 0), 5: tuple(self.gdir), 7: (0, 0, 0)}.get(i)
        if i == 6:
            self.gf.setValue(1.3)
            v = (0, 0, 0)
        if v is not None:
            for s_, x in zip(self.acc, v):
                s_.setValue(x)

    def apply(self, case):
        case["name"] = self.name.text().strip() or case["name"]
        case["gravity"] = self.grav.isChecked()
        case["g_factor"] = self.gf.value()
        case["acc"] = [s_.value() for s_ in self.acc]
        case["note"] = self.note.text()


# ==========================================================================
# the window
# ==========================================================================
class AnalysisWindow(QMainWindow):
    """bodies: [(name, located solid, material name, component id)], store: dict saved with the assembly, save_cb(dict)"""

    def __init__(self, parent, bodies, materials, default_material, title="", store=None, save_cb=None):
        super().__init__(parent)
        self.setWindowFlag(Qt.Window, True)
        self.setWindowTitle("Analyse - %s - %s" % (title or "Gestell", APP))
        self.resize(1500, 900)
        if parent is not None:
            try:
                import pacad_win
                pacad_win.over_main(self, parent)
            except Exception:
                pass
        self.bodies, self.materials, self.default_material, self.title = bodies, materials, default_material, title
        self.store, self.save_cb = store or {}, save_cb
        self.model = F.Model()
        self.results = {}
        self.tests = {}              # results of the tests for the report
        self.cur = 0
        self._shape_title = ""
        self.min_len = float(self.store.get("min_len", 0.0))
        self.view = FrameView(self)
        self.setCentralWidget(self.view)
        self.view.picked.connect(self._picked)
        self._build_ui()
        self.rebuild(first=True)

    # ---- ui
    def _build_ui(self):
        self.acts = {}

        def bar(name):
            tb = QToolBar(name)
            tb.setObjectName("tb_" + name)
            self.addToolBar(tb)
            return tb

        def act(tb, key, text, fn, tip, sc=None):
            a = QAction(text, self)
            a.setToolTip(tip)
            a.triggered.connect(fn)
            if sc:
                a.setShortcut(QKeySequence(sc))
            tb.addAction(a)
            self.acts[key] = a
            return a
        t1 = bar("Modell")
        act(t1, "build", "Modell neu aufbauen", lambda: self.rebuild(), "Stäbe und Verbindungen neu aus den Körpern ableiten")
        t1.addWidget(QLabel("  Schwerkraft wirkt nach "))
        self.c_down = QComboBox()
        self.c_down.addItems(list(F.AXES))
        self.c_down.setCurrentText("-Z")
        self.c_down.setToolTip("Wohin die Schwerkraft zeigt - legt fest, was unten ist. Der Boden liegt an den tiefsten Punkten.")
        self.c_down.currentTextChanged.connect(self._down_changed)
        t1.addWidget(self.c_down)
        self.c_ground = QComboBox()
        self.c_ground.addItems(["aufliegend", "gelenkig", "eingespannt"])
        self.c_ground.setToolTip("aufliegend: steht frei auf dem Boden, kann abheben, kippen und rutschen (wie in Wirklichkeit)\n"
                                 "gelenkig: am Boden befestigt, Drehung frei\neingespannt: fest mit dem Boden verbunden")
        t1.addWidget(QLabel("  Boden: "))
        t1.addWidget(self.c_ground)
        act(t1, "ground", "Boden festlegen", self.set_ground, "Setzt die Aufstandspunkte an den tiefsten Punkten des Modells")
        t1.addSeparator()
        act(t1, "sup", "Lager ...", self.add_support, "Lager am gewählten Punkt setzen (Punkt vorher im Bild anklicken)")
        act(t1, "pt", "Punkt auf Stab ...", self.add_point, "Zusätzlichen Punkt auf dem gewählten Stab anlegen (Abstand vom Stabanfang)")
        act(t1, "opt", "Einstellungen ...", self.settings, "Sicherheitsbeiwert, Reibzahl, Durchbiegungsgrenze, Verbindungsabstand, Elementlänge")
        self.addToolBarBreak()
        t2 = bar("Lasten")
        t2.addWidget(QLabel(" Lastfall "))
        self.c_case = QComboBox()
        self.c_case.setMinimumWidth(190)
        self.c_case.currentIndexChanged.connect(self._case_changed)
        t2.addWidget(self.c_case)
        act(t2, "c_new", "Neu", self.case_new, "Neuen Lastfall anlegen")
        act(t2, "c_copy", "Kopieren", self.case_copy, "Lastfall mit allen Lasten kopieren")
        act(t2, "c_edit", "Eigenschaften ...", self.case_edit, "Name, Eigengewicht, Beschleunigungen (Bremsen, Kurve, Stoß)")
        act(t2, "c_del", "Löschen", self.case_del, "Lastfall löschen")
        t2.addSeparator()
        act(t2, "F", "Kraft ...", lambda: self.add_load("F"), "Einzelkraft am gewählten Punkt (Punkt vorher im Bild anklicken)")
        act(t2, "M", "Moment ...", lambda: self.add_load("M"), "Moment am gewählten Punkt")
        act(t2, "q", "Streckenlast ...", lambda: self.add_load("q"), "Gleichmäßige Last auf dem gewählten Stab")
        act(t2, "m", "Zusatzmasse ...", lambda: self.add_load("m"), "Masse am gewählten Punkt (Motor, Ladung, Person)")
        self.addToolBarBreak()
        t3 = bar("Ergebnis")
        act(t3, "run", "Berechnen", self.run, "Alle Lastfälle berechnen (F5)", "F5")
        t3.addWidget(QLabel("  Anzeige "))
        self.c_mode = QComboBox()
        self.c_mode.addItems([n for _, n, _ in F.RESULTS])
        self.c_mode.currentIndexChanged.connect(self._mode_changed)
        t3.addWidget(self.c_mode)
        t3.addWidget(QLabel("  Verformung "))
        self.s_defo = QSlider(Qt.Horizontal)
        self.s_defo.setRange(0, 40)
        self.s_defo.setValue(10)
        self.s_defo.setFixedWidth(110)
        self.s_defo.valueChanged.connect(self._view_opts)
        t3.addWidget(self.s_defo)
        t3.addWidget(QLabel("  Diagramm "))
        self.s_diag = QSlider(Qt.Horizontal)
        self.s_diag.setRange(2, 40)
        self.s_diag.setValue(10)
        self.s_diag.setFixedWidth(110)
        self.s_diag.valueChanged.connect(self._view_opts)
        t3.addWidget(self.s_diag)
        self.cb_show = {}
        for key, text in (("loads", "Lasten"), ("react", "Lagerkräfte"), ("names", "Namen"), ("values", "Werte")):
            c = QCheckBox(text)
            c.setChecked(self.view.show[key])
            c.toggled.connect(self._view_opts)
            t3.addWidget(c)
            self.cb_show[key] = c
        t3.addSeparator()
        tb = QToolButton()
        tb.setText("Tests")
        tb.setPopupMode(QToolButton.InstantPopup)
        mn = QMenu(tb)
        for key, text, fn in (("t_dir", "Richtungstest: Kraft aus allen Richtungen ...", self.test_directions),
                              ("t_cap", "Tragfähigkeit: größte Kraft am Punkt ...", self.test_capacity),
                              ("t_tip", "Kippwinkel des stehenden Gestells", self.test_tipping),
                              ("t_mod", "Eigenfrequenzen (Schwingungen)", self.test_modal),
                              ("t_all", "Alle Lastfälle vergleichen", self.test_compare)):
            a = mn.addAction(text)
            a.triggered.connect(fn)
            self.acts[key] = a
        tb.setMenu(mn)
        t3.addWidget(tb)
        act(t3, "rep", "Bericht (PDF) ...", lambda: self.report(), "Vollständiger Bericht mit Bildern, Tabellen und Bewertung")
        act(t3, "xls", "Tabellen (Excel) ...", lambda: self.export_tables(), "Stäbe, Lager, Lasten und Ergebnisse aller Lastfälle als Excel-Datei")
        act(t3, "png", "Bild ...", lambda: self.save_image(), "Aktuelles Bild speichern")
        # left dock
        self.tabs_l = QTabWidget()
        self.t_mem = self._table(["✓", "Stab", "Werkstoff", "Länge mm", "A mm²", "Iy cm⁴", "Iz cm⁴", "Art", "Masse kg", "Hinweis"])
        self.t_mem.itemChanged.connect(self._mem_changed)
        self.t_mem.itemSelectionChanged.connect(self._mem_selected)
        self.t_con = self._table(["Stab A", "Stab B", "Abstand mm", "Art"])
        self.t_sup = self._table(["Lager", "X", "Y", "Z", "gehalten", "Art"])
        self.t_load = self._table(["Typ", "Ort", "Wert", "Richtung"])
        for t, n in ((self.t_mem, "Stäbe"), (self.t_con, "Verbindungen"), (self.t_sup, "Lager"), (self.t_load, "Lasten")):
            self.tabs_l.addTab(t, n)
        for t, fn in ((self.t_sup, self.del_support), (self.t_load, self.del_load)):
            t.setContextMenuPolicy(Qt.ActionsContextMenu)
            a = QAction("Löschen (Entf)", t)
            a.setShortcut(QKeySequence(Qt.Key_Delete))
            a.setShortcutContext(Qt.WidgetShortcut)
            a.triggered.connect(fn)
            t.addAction(a)
        d1 = QDockWidget("Modell", self)
        d1.setObjectName("dock_model")
        d1.setWidget(self.tabs_l)
        self.addDockWidget(Qt.LeftDockWidgetArea, d1)
        # right dock
        self.tabs_r = QTabWidget()
        self.summary = QTextBrowser()
        self.t_res = self._table(["Stab", "Auslastung %", "σv N/mm²", "Sicherheit", "N", "V", "M", "Durchhang mm", "L / x", "Knicken %"])
        self.t_res.itemSelectionChanged.connect(self._res_selected)
        self.t_rea = self._table(["Lager", "Fx N", "Fy N", "Fz N", "senkrecht N", "waagerecht N", "nötige Reibzahl", "Zustand"])
        wd = QWidget()
        vd = QVBoxLayout(wd)
        hd = QHBoxLayout()
        self.c_dq = QComboBox()
        self.c_dq.addItems([n for k, n, _ in F.RESULTS if k != "disp"] + ["Durchbiegung"])
        self.c_dq.setCurrentIndex(7)
        self.c_dm = QComboBox()
        self.cb_allc = QCheckBox("alle Lastfälle")
        b1 = QPushButton("Bild ...")
        b2 = QPushButton("Werte (CSV) ...")
        for wdg in (QLabel("Größe"), self.c_dq, QLabel("Stab"), self.c_dm, self.cb_allc, b1, b2):
            hd.addWidget(wdg)
        hd.addStretch(1)
        vd.addLayout(hd)
        self.chart = Chart()
        vd.addWidget(self.chart, 1)
        self.c_dq.currentIndexChanged.connect(self._chart)
        self.c_dm.currentIndexChanged.connect(self._chart)
        self.cb_allc.toggled.connect(self._chart)
        b1.clicked.connect(lambda: self.save_image(chart=True))
        b2.clicked.connect(lambda: self.export_chart())
        self.log = QTextBrowser()
        self.t_test = QTextBrowser()
        for t, n in ((self.summary, "Bewertung"), (self.t_res, "Stäbe"), (self.t_rea, "Lagerkräfte"), (wd, "Kraftdiagramm"), (self.t_test, "Tests"),
                     (self.log, "Protokoll")):
            self.tabs_r.addTab(t, n)
        d2 = QDockWidget("Ergebnisse", self)
        d2.setObjectName("dock_res")
        d2.setWidget(self.tabs_r)
        self.addDockWidget(Qt.RightDockWidgetArea, d2)
        self.resizeDocks([d1, d2], [430, 520], Qt.Horizontal)
        self.statusBar().showMessage("Punkt anklicken = Ort für Lager und Lasten wählen (Strg = mehrere).  Ziehen = drehen, Umschalt + Ziehen = schieben, "
                                     "Rad = Zoom, Doppelklick = alles zeigen.")

    def _table(self, heads):
        t = QTableWidget(0, len(heads))
        t.setHorizontalHeaderLabels(heads)
        t.verticalHeader().setVisible(False)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.horizontalHeader().setStretchLastSection(True)
        t.setAlternatingRowColors(True)
        return t

    def _fill(self, t, rows, align_right=()):
        t.blockSignals(True)
        srt = t.isSortingEnabled()
        t.setSortingEnabled(False)
        t.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                it = QTableWidgetItem()
                if isinstance(v, tuple):                 # (text, sort value, colour)
                    it.setText(v[0])
                    it.setData(Qt.UserRole, v[1])
                    if len(v) > 2 and v[2] is not None:
                        it.setForeground(QBrush(v[2]))
                else:
                    it.setText(str(v))
                if c in align_right:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                t.setItem(r, c, it)
        t.setSortingEnabled(srt)
        t.blockSignals(False)
        t.resizeColumnsToContents()

    # ---- model
    def rebuild(self, first=False):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            keep = F.to_store(self.model) if not first else self.store
            mem, notes = F.members_from_bodies(self.bodies, self.materials, self.default_material, min_len=self.min_len)
            gap = float((keep or {}).get("gap", 1.0))
            self.model = F.Model(mem, [])
            F.from_store(self.model, {k: v for k, v in (keep or {}).items() if k != "conn"})
            self.model.connections = F.find_connections(mem, gap)
            F.from_store(self.model, {"conn": (keep or {}).get("conn", [])})
            self.model.gap = gap
            self.notes = notes
        finally:
            QApplication.restoreOverrideCursor()
        self.c_down.blockSignals(True)
        self.c_down.setCurrentText(self.model.down)
        self.c_down.blockSignals(False)
        if first and not self.model.supports and self.model.used():
            self.model.set_ground("aufliegend")
        gk = next((s.get("kind") for s in self.model.supports if s.get("kind") in ("aufliegend", "gelenkig", "eingespannt")), "aufliegend")
        self.c_ground.setCurrentText(gk)
        self.results, self.tests = {}, {}
        self.view.model, self.view.res, self.view.shape = self.model, None, None
        self.view.sel, self.view.sel_member = [], None
        self._refresh_all()
        n_w = sum(1 for m in self.model.members if m["warn"])
        self._log("Modell: %d Körper, %d Stäbe im Modell, %d Verbindungen, %d Lager. Masse %s kg.%s"
                  % (len(self.model.members), len(self.model.used()), len(self.model.connections), len(self.model.supports),
                     de(self.model.total_mass(), 1), (" %d Stäbe mit Hinweis (Spalte Hinweis)." % n_w) if n_w else ""))
        for n in notes:
            self._log(n)
        try:
            self.model.mesh()
            if self.model.loose:
                self._log("<b>Achtung:</b> ohne Verbindung zu einem Lager: %s" % ", ".join(self.model.members[i]["name"] for i in self.model.loose))
        except F.FeaError as e:
            self._log(str(e))

    def _refresh_all(self):
        m = self.model
        rows = []
        for mb in m.members:
            s = mb["sec"]
            rows.append(["", mb["name"], mb["material"], de(mb["L"], 0), de(s["A"], 0), de(s["Iy"] / 1e4, 2), de(s["Iz"] / 1e4, 2),
                         {"hohl": "Hohlprofil", "offen": "offenes Profil / Flach", "voll": "Vollquerschnitt"}[s["kind"]], de(mb["mass"], 2),
                         "; ".join(mb["warn"])])
        self._fill(self.t_mem, rows, (3, 4, 5, 6, 8))
        self.t_mem.blockSignals(True)
        for r, mb in enumerate(m.members):
            it = self.t_mem.item(r, 0)
            it.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            it.setCheckState(Qt.Checked if mb["include"] else Qt.Unchecked)
            if mb["warn"]:
                self.t_mem.item(r, 9).setForeground(QBrush(ORANGE))
                self.t_mem.item(r, 9).setToolTip("\n".join(mb["warn"]))
        self.t_mem.blockSignals(False)
        self._fill(self.t_con, [[m.members[c["i"]]["name"], m.members[c["j"]]["name"], de(c["dist"], 2), ""] for c in m.connections], (2,))
        for r, c in enumerate(m.connections):
            cb = QComboBox()
            cb.addItems(["starr", "gelenkig", "aus"])
            cb.setCurrentText(c["kind"])
            cb.currentTextChanged.connect(lambda t, c=c: self._conn_changed(c, t))
            self.t_con.setCellWidget(r, 3, cb)
        self._refresh_supports()
        self._refresh_cases()
        self.c_dm.blockSignals(True)
        self.c_dm.clear()
        for i in m.used():
            self.c_dm.addItem(m.members[i]["name"], i)
        self.c_dm.blockSignals(False)
        self._show()

    def _refresh_supports(self):
        names = ["X", "Y", "Z", "RX", "RY", "RZ"]
        self._fill(self.t_sup, [[s.get("name", "Lager"), de(s["pos"][0], 1), de(s["pos"][1], 1), de(s["pos"][2], 1),
                                 " ".join(n for n, f in zip(names, s["fix"]) if f), s.get("kind", "") + (" (kann abheben)" if s.get("ground") else "")]
                                for s in self.model.supports], (1, 2, 3))

    def _refresh_cases(self):
        self.c_case.blockSignals(True)
        self.c_case.clear()
        self.c_case.addItems([c["name"] for c in self.model.cases])
        self.cur = min(self.cur, len(self.model.cases) - 1)
        self.c_case.setCurrentIndex(self.cur)
        self.c_case.blockSignals(False)
        self._refresh_loads()

    def case(self):
        return self.model.cases[self.cur]

    def _refresh_loads(self):
        cs = self.case()
        rows = []
        if cs["gravity"]:
            rows.append(["Eigengewicht", "alle Körper", "Faktor " + de(cs["g_factor"], 2), "Schwerkraft " + self.model.down])
        if any(abs(a) > 1e-9 for a in cs["acc"]):
            rows.append(["Beschleunigung", "alle Massen", " / ".join(de(a, 2) for a in cs["acc"]) + " g", "X / Y / Z"])
        for l in cs["loads"]:
            if l["type"] == "q":
                v = np.array(l["vec"])
                rows.append(["Streckenlast", self.model.members[l["member"]]["name"] if 0 <= l["member"] < len(self.model.members) else "?",
                             de(np.linalg.norm(v), 3, "N/mm"), self._dir_text(v)])
            elif l["type"] == "m":
                rows.append(["Zusatzmasse", self._pos_text(l["pos"]), de(l["kg"], 1, "kg"), "mit der Schwerkraft"])
            else:
                v = np.array(l["vec"])
                rows.append(["Kraft" if l["type"] == "F" else "Moment", self._pos_text(l["pos"]),
                             kn(np.linalg.norm(v)) if l["type"] == "F" else knm(np.linalg.norm(v)), self._dir_text(v)])
        self._fill(self.t_load, rows)
        self._fixed_rows = len(rows) - len(cs["loads"])

    def _dir_text(self, v):
        n = np.linalg.norm(v)
        if n < 1e-12:
            return "-"
        u = v / n
        for name, a in F.AXES.items():
            if np.allclose(u, a, atol=1e-6):
                return name + (" (nach unten)" if name == self.model.down else "")
        return "(%s / %s / %s)" % tuple(de(x, 2) for x in u)

    def _pos_text(self, p):
        hit = self.model.snap(p)
        if hit:
            return "%s bei %s mm" % (self.model.members[hit[0]]["name"], de(hit[1], 0))
        return "(%s / %s / %s)" % tuple(de(x, 0) for x in p)

    def _log(self, text):
        self.log.append(text)

    def _changed(self, mesh=True):
        """the model was edited: results are no longer valid"""
        self.results, self.tests = {}, {}
        self.view.res, self.view.shape = None, None
        if mesh:
            self.model.nodes = None
            try:
                self.model.mesh()
            except F.FeaError:
                pass
        self._store()
        self._show()

    def _store(self):
        d = F.to_store(self.model)
        d["min_len"] = self.min_len
        for c, cs in zip(d["cases"], self.model.cases):
            for l, lo in zip(c["loads"], cs["loads"]):
                if l["type"] == "q" and 0 <= lo["member"] < len(self.model.members):
                    l["name"] = self.model.members[lo["member"]]["name"]
        self.store = d
        if self.save_cb:
            try:
                self.save_cb(d)
            except Exception:
                pass

    def closeEvent(self, ev):
        self._store()
        super().closeEvent(ev)

    # ---- edits
    def _down_changed(self, t):
        self.model.down = t
        if any(s.get("kind") in ("aufliegend", "gelenkig", "eingespannt") for s in self.model.supports) or not self.model.supports:
            self.model.set_ground(self.c_ground.currentText())
        self._refresh_supports()
        self._refresh_loads()
        self._changed()

    def set_ground(self):
        n = self.model.set_ground(self.c_ground.currentText())
        self._refresh_supports()
        self._changed()
        self._log("Boden: %d Aufstandspunkte (%s), Schwerkraft nach %s." % (n, self.c_ground.currentText(), self.model.down))
        self.tabs_l.setCurrentWidget(self.t_sup)
        return n

    def _need_points(self, what):
        if not self.view.sel:
            QMessageBox.information(self, APP, "Zuerst im Bild den Punkt anklicken, an dem %s sitzen soll.\n\n"
                                    "Der Klick rastet an Stabenden, Stabmitte und Verbindungen. Für einen Punkt dazwischen: Stab anklicken, "
                                    "dann 'Punkt auf Stab ...'." % what)
            return None
        return self.view.sel

    def add_support(self, preset=None):
        pts = self._need_points("das Lager")
        if not pts:
            return
        if preset is None:
            dlg = SupportDialog(self, "%d Punkt(e): %s" % (len(pts), self._pos_text(pts[0][2])))
            if dlg.exec() != QDialog.Accepted:
                return
            fix, ground, kind = dlg.result_for(self.model)
        else:
            fix, ground, kind = preset
        for (i, s, q) in pts:
            self.model.supports = [x for x in self.model.supports if np.linalg.norm(np.array(x["pos"]) - q) > 0.5]
            self.model.supports.append({"pos": [float(x) for x in q], "fix": list(fix), "ground": ground, "kind": kind if kind != "aufliegend" else "Punkt aufliegend",
                                        "name": "Lager %d" % (len(self.model.supports) + 1)})
        self._refresh_supports()
        self._changed()

    def del_support(self):
        rows = sorted({i.row() for i in self.t_sup.selectedIndexes()}, reverse=True)
        for r in rows:
            del self.model.supports[r]
        self._refresh_supports()
        self._changed()

    def add_point(self, s=None):
        i = self.view.sel_member
        if i is None:
            QMessageBox.information(self, APP, "Zuerst den Stab im Bild anklicken.")
            return
        mb = self.model.members[i]
        if s is None:
            s, ok = QInputDialog.getDouble(self, "Punkt auf Stab", "%s - Abstand vom Stabanfang in mm (Länge %s mm):" % (mb["name"], de(mb["L"], 0)),
                                           mb["L"] / 2, 0, mb["L"], 1)
            if not ok:
                return
        self.model.points.append({"member": i, "s": float(s)})
        self.view.sel = [(i, float(s), F.point_at(mb["line"], s))]
        self._changed()

    def add_load(self, kind, vec=None):
        cs = self.case()
        if kind == "q":
            i = self.view.sel_member
            if i is None:
                QMessageBox.information(self, APP, "Zuerst den Stab im Bild anklicken.")
                return
            if vec is None:
                dlg = LoadDialog(self, self.model, "q", "Stab: %s (%s mm)" % (self.model.members[i]["name"], de(self.model.members[i]["L"], 0)))
                if dlg.exec() != QDialog.Accepted:
                    return
                vec = dlg.vector()
            cs["loads"].append({"type": "q", "member": i, "name": self.model.members[i]["name"], "vec": [float(x) for x in vec]})
        else:
            pts = self._need_points({"F": "die Kraft", "M": "das Moment", "m": "die Masse"}[kind])
            if not pts:
                return
            if vec is None:
                dlg = LoadDialog(self, self.model, kind, "%d Punkt(e): %s" % (len(pts), self._pos_text(pts[0][2])))
                if dlg.exec() != QDialog.Accepted:
                    return
                vec = dlg.vector()
            for (i, s, q) in pts:
                if kind == "m":
                    cs["loads"].append({"type": "m", "pos": [float(x) for x in q], "kg": float(vec)})
                else:
                    cs["loads"].append({"type": kind, "pos": [float(x) for x in q], "vec": [float(x) for x in vec]})
        self._refresh_loads()
        self._changed()
        self.tabs_l.setCurrentWidget(self.t_load)

    def del_load(self):
        cs = self.case()
        rows = sorted({i.row() - self._fixed_rows for i in self.t_load.selectedIndexes()}, reverse=True)
        for r in rows:
            if 0 <= r < len(cs["loads"]):
                del cs["loads"][r]
        self._refresh_loads()
        self._changed()

    def case_new(self, name=None):
        if not name:
            name, ok = QInputDialog.getText(self, "Neuer Lastfall", "Name:", text="Lastfall %d" % (len(self.model.cases) + 1))
            if not ok or not name.strip():
                return
        name = self._unique(name.strip())
        self.model.cases.append(F.new_case(name))
        self.cur = len(self.model.cases) - 1
        self._refresh_cases()
        self._changed(False)

    def _unique(self, name):
        names = {c["name"] for c in self.model.cases}
        base, k = name, 2
        while name in names:
            name = "%s (%d)" % (base, k)
            k += 1
        return name

    def case_copy(self):
        import copy
        c = copy.deepcopy(self.case())
        c["name"] = self._unique(c["name"] + " Kopie")
        self.model.cases.append(c)
        self.cur = len(self.model.cases) - 1
        self._refresh_cases()
        self._changed(False)

    def case_edit(self):
        dlg = CaseDialog(self, self.case())
        if dlg.exec() == QDialog.Accepted:
            old = self.case()["name"]
            dlg.apply(self.case())
            if self.case()["name"] != old and sum(1 for c in self.model.cases if c["name"] == self.case()["name"]) > 1:
                self.case()["name"] = self._unique(self.case()["name"])
            self._refresh_cases()
            self._changed(False)

    def case_del(self):
        if len(self.model.cases) < 2:
            QMessageBox.information(self, APP, "Der letzte Lastfall kann nicht gelöscht werden.")
            return
        del self.model.cases[self.cur]
        self.cur = max(0, self.cur - 1)
        self._refresh_cases()
        self._changed(False)

    def _case_changed(self, i):
        if i < 0:
            return
        self.cur = i
        self.view.shape = None
        self._refresh_loads()
        self._show()

    def _mem_changed(self, it):
        if it.column() == 0:
            self.model.members[it.row()]["include"] = it.checkState() == Qt.Checked
            self._changed()

    def _mem_selected(self):
        r = self.t_mem.currentRow()
        if r >= 0:
            self.view.sel_member = r
            self.view.update()

    def _conn_changed(self, c, t):
        c["kind"] = t
        self._changed()

    def _picked(self):
        s = self.view.sel
        if s:
            i, sv, q = s[-1]
            self.statusBar().showMessage("Gewählt: %s bei %s mm  (X %s  Y %s  Z %s)%s" % (self.model.members[i]["name"], de(sv, 0), de(q[0], 1), de(q[1], 1),
                                                                                         de(q[2], 1), "   - %d Punkte" % len(s) if len(s) > 1 else ""))
            k = self.c_dm.findData(i)
            if k >= 0:
                self.c_dm.setCurrentIndex(k)

    def settings(self):
        d = QDialog(self)
        d.setWindowTitle("Einstellungen der Analyse")
        f = QFormLayout(d)

        def spin(v, lo, hi, dec, suf=""):
            s = QDoubleSpinBox()
            s.setRange(lo, hi)
            s.setDecimals(dec)
            s.setValue(v)
            s.setSuffix(suf)
            return s
        m = self.model
        w = {"gamma_m": spin(m.gamma_m, 1.0, 5.0, 2), "mu": spin(m.mu, 0.0, 2.0, 2), "defl_limit": spin(m.defl_limit, 50, 2000, 0),
             "gap": spin(m.gap, 0.0, 50.0, 2, " mm"), "elem_len": spin(m.elem_len, 0.0, 2000.0, 0, " mm"), "min_len": spin(self.min_len, 0.0, 1000.0, 0, " mm")}
        f.addRow("Sicherheitsbeiwert γM auf die Streckgrenze", w["gamma_m"])
        f.addRow("Reibzahl Fuß / Boden", w["mu"])
        f.addRow("Durchbiegungsgrenze L / ...", w["defl_limit"])
        f.addRow("Verbindungsabstand (Körper gelten als verbunden bis)", w["gap"])
        f.addRow("Elementlänge (0 = automatisch)", w["elem_len"])
        f.addRow("Kleinteile kürzer als ... nur als Gewicht", w["min_len"])
        cb = QCheckBox("Gewicht ausgeschlossener Körper mitrechnen (am nächsten Knoten)")
        cb.setChecked(m.extra_weight)
        f.addRow(cb)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        if d.exec() != QDialog.Accepted:
            return
        re_build = abs(w["gap"].value() - m.gap) > 1e-9 or abs(w["min_len"].value() - self.min_len) > 1e-9
        m.gamma_m, m.mu, m.defl_limit, m.gap, m.elem_len = w["gamma_m"].value(), w["mu"].value(), w["defl_limit"].value(), w["gap"].value(), w["elem_len"].value()
        m.extra_weight = cb.isChecked()
        self.min_len = w["min_len"].value()
        if re_build:
            self.rebuild()
        else:
            self._changed()

    # ---- solve and show
    def run(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.results = self.model.solve_all()
        except F.FeaError as e:
            self.results = {c["name"]: {"case": c["name"], "error": str(e)} for c in self.model.cases}
        finally:
            QApplication.restoreOverrideCursor()
        self.tests = {}
        for name, r in self.results.items():
            self._log("<b>%s</b>: %s" % (_html.escape(name), _html.escape(self.verdict(r, short=True))))
        self._show()
        self.tabs_r.setCurrentWidget(self.summary)
        return self.results

    def verdict(self, r, short=False):
        if "error" in r:
            return "nicht berechenbar - " + r["error"]
        m = self.model
        t = "in Ordnung" if r["ok"] else "NICHT in Ordnung"
        mb = m.members[r["util_member"]]["name"] if r["util_member"] is not None else "-"
        s = "%s: Auslastung %s %% (%s), größte Verschiebung %s mm" % (t, de(r["util"] * 100, 1), mb, de(r["umax"], 2))
        if r["buckle"] > 0.01:
            s += ", Knicken %s %%" % de(r["buckle"] * 100, 1)
        if r["warn"]:
            s += ". " + "; ".join(r["warn"])
        return s

    def _mode_changed(self, i):
        self.view.mode = F.RESULTS[i][0]
        self.view.shape = None
        self._show()

    def _view_opts(self, *_):
        self.view.defo = self.s_defo.value() / 10.0
        self.view.dscale = self.s_diag.value() / 10.0
        for k, c in self.cb_show.items():
            self.view.show[k] = c.isChecked()
        self.view.update()

    def _show(self):
        cs = self.case()
        r = self.results.get(cs["name"])
        self.view.case = cs
        self.view.res = r
        self.view.title = "%s%s" % (cs["name"], ("  -  " + self.verdict(r, True)) if r else "  -  noch nicht berechnet (F5)")
        if self.view.shape is not None:
            self.view.title = self._shape_title
        self.view.update()
        self._summary(r)
        self._chart()

    def _summary(self, r):
        m = self.model
        if not r:
            self.summary.setHtml("<p>Noch nicht berechnet. <b>Berechnen</b> (F5) rechnet alle Lastfälle.</p>" + self._model_html())
            self._fill(self.t_res, [])
            self._fill(self.t_rea, [])
            return
        if "error" in r:
            self.summary.setHtml("<h3 style='color:#ff453a'>Nicht berechenbar</h3><p>%s</p>" % _html.escape(r["error"]) + self._model_html())
            self._fill(self.t_res, [])
            self._fill(self.t_rea, [])
            return
        col = "#30d158" if r["ok"] else "#ff453a"
        h = "<h3 style='color:%s'>%s</h3>" % (col, "Hält - alle Nachweise erfüllt" if r["ok"] else "Hält nicht - siehe unten")
        h += "<table cellpadding='3'>"
        um = m.members[r["util_member"]]["name"] if r["util_member"] is not None else "-"
        saf = (m.gamma_m / r["util"]) if r["util"] > 1e-12 else float("inf")
        rows = [("Größte Auslastung", "%s %% in %s" % (de(r["util"] * 100, 1), um), r["util"] <= 1),
                ("Sicherheit gegen Fließen", "%s-fach (Streckgrenze / Vergleichsspannung)" % de(saf, 2), r["util"] <= 1),
                ("Laststeigerung bis zur Grenze", "Faktor %s auf alle Lasten dieses Lastfalls" % de(1 / r["util"], 2) if r["util"] > 1e-12 else "-", r["util"] <= 1),
                ("Knicken (Euler)", "%s %% in %s" % (de(r["buckle"] * 100, 1), m.members[r["buckle_member"]]["name"]) if r["buckle"] > 1e-4 else "kein Druckstab", r["buckle"] <= 1),
                ("Größte Verschiebung", "%s mm" % de(r["umax"], 2), True)]
        worst = min(r["members"].values(), key=lambda x: x["bow_ratio"], default=None)
        if worst and math.isfinite(worst["bow_ratio"]):
            wi = [i for i, x in r["members"].items() if x is worst][0]
            rows.append(("Größter Durchhang eines Stabs", "%s mm = L / %s in %s (Grenze L / %s)" % (de(worst["bow"], 2), de(worst["bow_ratio"], 0), m.members[wi]["name"],
                                                                                                  de(m.defl_limit, 0)), worst["bow_ratio"] >= m.defl_limit))
        gr = [x for x in r["reactions"] if x["ground"]]
        if gr:
            rows.append(("Stand auf dem Boden", "%d von %d Aufstandspunkten tragen" % (sum(1 for x in gr if not x["lifted"]), len(gr)), not r["lifted"]))
            rows.append(("Nötige Reibzahl", "%s (vorhanden %s)" % (de(r["mu_need"], 2), de(m.mu, 2)), not r["slides"]))
        rows.append(("Summe der Lasten", "%s N  (X %s, Y %s, Z %s)" % (de(np.linalg.norm(r["sumF"]), 0), de(r["sumF"][0], 0), de(r["sumF"][1], 0), de(r["sumF"][2], 0)), True))
        rows.append(("Summe der Lagerkräfte", "X %s, Y %s, Z %s N - Gleichgewicht %s" % (de(r["sumR"][0], 0), de(r["sumR"][1], 0), de(r["sumR"][2], 0),
                                                                                    "erfüllt" if np.allclose(r["sumR"], -r["sumF"], atol=1e-3 * max(1, np.abs(r["sumF"]).max())) else "prüfen"), True))
        for a, b, ok in rows:
            h += "<tr><td>%s</td><td style='color:%s'><b>%s</b></td></tr>" % (a, "#e5e5ea" if ok else "#ff453a", _html.escape(b))
        h += "</table>"
        if r["warn"]:
            h += "<p style='color:#ff9f0a'>" + "<br>".join(_html.escape(x) for x in r["warn"]) + "</p>"
        self.summary.setHtml(h + self._model_html())
        rows = []
        for i, x in sorted(r["members"].items(), key=lambda kv: -kv[1]["util"]):
            c = RED if x["util"] > 1 or x["buckle"] > 1 else (ORANGE if x["util"] > 0.8 else None)
            nn = x["Nmax"] if abs(x["Nmax"]) >= abs(x["Nmin"]) else x["Nmin"]
            rows.append([(m.members[i]["name"], m.members[i]["name"], c), (de(x["util"] * 100, 1), x["util"], c), de(x["sv"], 1), de(x["safety"], 2), kn(nn),
                         kn(x["Vmax"]), knm(x["Mmax"]), de(x["bow"], 2), de(x["bow_ratio"], 0) if math.isfinite(x["bow_ratio"]) else "-",
                         de(x["buckle"] * 100, 1) if x["buckle"] > 1e-4 else "-"])
        self._fill(self.t_res, rows, (1, 2, 3, 4, 5, 6, 7, 8, 9))
        self._fill(self.t_rea, [[x["name"], de(x["F"][0], 0), de(x["F"][1], 0), de(x["F"][2], 0), de(x["V"], 0), de(x["H"], 0),
                                 de(x["mu"], 2) if x["ground"] and not x["lifted"] else "-", "hebt ab" if x["lifted"] else "trägt"]
                                for x in r["reactions"]], (1, 2, 3, 4, 5, 6))

    def _model_html(self):
        m = self.model
        return ("<p style='color:#8e8e93'>Modell: %d Stäbe, %d Verbindungen, %d Lager, Masse %s kg, Schwerpunkt X %s / Y %s / Z %s mm. "
                "Lineare Stabstatik (Theorie 1. Ordnung); Auslastung = Vergleichsspannung × γM / Streckgrenze mit γM = %s.</p>"
                % (len(m.used()), len(m.connections), len(m.supports), de(m.total_mass(), 1), de(m.cog()[0], 0), de(m.cog()[1], 0), de(m.cog()[2], 0),
                   de(m.gamma_m, 2)))

    def _res_selected(self):
        r = self.t_res.currentRow()
        if r < 0 or self.t_res.item(r, 0) is None:
            return
        name = self.t_res.item(r, 0).text()
        for i, mb in enumerate(self.model.members):
            if mb["name"] == name:
                self.view.sel_member = i
                k = self.c_dm.findData(i)
                if k >= 0:
                    self.c_dm.setCurrentIndex(k)
                self.view.update()
                break

    def _chart_key(self):
        t = self.c_dq.currentText()
        for k, n, u in F.RESULTS:
            if n == t:
                return k, n, u
        return "bow", "Durchbiegung", "mm"

    def chart_data(self, member=None, key=None, all_cases=None):
        i = self.c_dm.currentData() if member is None else member
        k, n, u = self._chart_key() if key is None else next(((a, b, c) for a, b, c in F.RESULTS if a == key), ("bow", "Durchbiegung", "mm"))
        cases = [c["name"] for c in self.model.cases] if (self.cb_allc.isChecked() if all_cases is None else all_cases) else [self.case()["name"]]
        out = []
        for cn in cases:
            r = self.results.get(cn)
            if not r or "error" in r or i not in r["members"]:
                continue
            mr = r["members"][i]
            if k == "bow":
                g = self.model.g_dir()
                out.append((cn, mr["sl"], mr["disp"] @ g * -1.0))
            else:
                y = mr["diag"][k] * (100.0 if k == "util" else 1.0)
                out.append((cn, mr["diag"]["s"], y))
        return out, k, n, u

    def _chart(self, *_):
        ser, k, n, u = self.chart_data()
        self.chart.polar = None
        self.chart.series = ser
        i = self.c_dm.currentData()
        self.chart.title = "%s - %s" % (n, self.model.members[i]["name"]) if i is not None and i < len(self.model.members) else n
        self.chart.ylab = "%s [%s]%s" % (n, u, " (nach oben positiv)" if k == "bow" else "")
        self.chart.xlab = "Lage auf dem Stab [mm]"
        self.chart.update()

    # ---- tests
    def _solved(self):
        if not self.results or self.case()["name"] not in self.results:
            self.run()
        r = self.results.get(self.case()["name"])
        if not r or "error" in r:
            QMessageBox.warning(self, APP, "Der Lastfall lässt sich nicht berechnen:\n\n%s" % (r or {}).get("error", ""))
            return None
        return r

    def test_directions(self, force=None, kind=None):
        pts = self._need_points("die Prüfkraft")
        if not pts or self._solved() is None:
            return None
        if force is None:
            force, ok = QInputDialog.getDouble(self, "Richtungstest", "Prüfkraft in N (wirkt nacheinander aus jeder Richtung, zusätzlich zum Lastfall '%s'):"
                                               % self.case()["name"], 1000, 0.001, 1e9, 1)
            if not ok:
                return None
            kind, ok = QInputDialog.getItem(self, "Richtungstest", "Richtungen:", ["26 Richtungen im Raum", "6 Achsrichtungen", "Ring 12 x 30° in der Bodenebene",
                                                                                 "Ring 24 x 15° in der Bodenebene"], 0, False)
            if not ok:
                return None
        kt = str(kind)
        kd = kt if kt in ("6", "26", "ring12", "ring24") else ("ring24" if kt.startswith("Ring 24") else "ring12" if kt.startswith("Ring") else
                                                                "6" if kt.startswith("6") else "26")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            rows = self.model.direction_test(self.case(), pts[0][2], float(force), kd)
        finally:
            QApplication.restoreOverrideCursor()
        self.tests["dir"] = {"rows": rows, "force": float(force), "pos": pts[0][2], "kind": kd, "case": self.case()["name"]}
        fin = [x for x in rows if math.isfinite(x["util"])]
        worst = max(rows, key=lambda x: x["util"])
        h = "<h3>Richtungstest: %s an %s</h3><p>Zusätzlich zum Lastfall <b>%s</b>. Ungünstigste Richtung: <b>%s</b> (%s).</p>" % (
            kn(force), _html.escape(self._pos_text(pts[0][2])), _html.escape(self.case()["name"]), worst["dir"],
            ("Auslastung %s %%" % de(worst["util"] * 100, 1)) if math.isfinite(worst["util"]) else worst.get("error", "kippt"))
        h += "<table cellpadding='3' border='0'><tr><th align='left'>Richtung</th><th>Auslastung %</th><th>schwächster Stab</th><th>Verschiebung mm</th><th>Ergebnis</th></tr>"
        for x in sorted(rows, key=lambda x: -x["util"] if math.isfinite(x["util"]) else -1e99):
            ok = x["ok"]
            h += "<tr><td>%s</td><td align='right'>%s</td><td>%s</td><td align='right'>%s</td><td style='color:%s'>%s</td></tr>" % (
                x["dir"], de(x["util"] * 100, 1) if math.isfinite(x["util"]) else "-", _html.escape(self.model.members[x["member"]]["name"]) if x["member"] is not None else "-",
                de(x["umax"], 2) if math.isfinite(x["umax"]) else "-", "#30d158" if ok else "#ff453a",
                "hält" if ok else (x.get("error") or ("hebt ab" if x["lifted"] else "hält nicht")))
        h += "</table>"
        self.t_test.setHtml(h)
        self.tabs_r.setCurrentWidget(self.t_test)
        if kd.startswith("ring"):
            self.chart.polar = [(x["dir"], x["util"] * 100 if math.isfinite(x["util"]) else float("inf")) for x in rows]
            self.chart.limit = 100.0
            self.chart.title = "Richtungstest %s - Auslastung in %% je Richtung" % kn(force)
            self.chart.ylab = "rot gestrichelt = 100 %"
            self.chart.update()
        return rows

    def test_capacity(self, vec=None):
        pts = self._need_points("die Kraft")
        if not pts or self._solved() is None:
            return None
        if vec is None:
            dlg = LoadDialog(self, self.model, "F", "Richtung der Kraft wählen - die Größe wird gesucht. Ort: %s" % self._pos_text(pts[0][2]))
            dlg.val.setValue(1)
            dlg.val.setEnabled(False)
            if dlg.exec() != QDialog.Accepted:
                return None
            vec = dlg.vector()
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            cap = self.model.capacity(self.case(), pts[0][2], vec)
        finally:
            QApplication.restoreOverrideCursor()
        self.tests["cap"] = dict(cap, pos=pts[0][2], vec=np.array(vec, float), case=self.case()["name"])
        f = cap["F"]
        h = "<h3>Tragfähigkeit an %s</h3><p>Richtung %s, zusätzlich zum Lastfall <b>%s</b>.</p>" % (_html.escape(self._pos_text(pts[0][2])),
                                                                                               self._dir_text(np.array(vec, float)), _html.escape(self.case()["name"]))
        if math.isfinite(f) and f > 0:
            h += "<p style='font-size:14pt'>Größte Kraft: <b>%s</b> (entspricht %s kg)</p><p>Begrenzt durch: <b>%s</b>.</p>" % (kn(f), de(f / F.G_ACC, 0), _html.escape(cap["limit"]))
            h += "<p style='color:#8e8e93'>Bei dieser Kraft sind Spannung (mit γM = %s), Knicken, Abheben oder Rutschen gerade an der Grenze.</p>" % de(self.model.gamma_m, 2)
        else:
            h += "<p><b>%s</b></p>" % _html.escape(cap["limit"])
        self.t_test.setHtml(h)
        self.tabs_r.setCurrentWidget(self.t_test)
        return cap

    def test_tipping(self):
        tp = self.model.tipping(16)
        if not tp:
            QMessageBox.information(self, APP, "Der Kippwinkel braucht Aufstandspunkte mit der Bodenart 'aufliegend' (Boden festlegen).")
            return None
        self.tests["tip"] = tp
        worst = min(tp, key=lambda x: x[1])
        h = "<h3>Kippwinkel unter Eigengewicht</h3><p>So weit darf der Boden geneigt sein, bis das Gestell über die Kante kippt (starr gerechnet, Schwerpunkt %s mm über dem Boden).</p>" % de(
            float(self.model.cog() @ -self.model.g_dir()) - float(np.mean([np.array(s["pos"]) @ -self.model.g_dir() for s in self.model.supports if s.get("ground")])), 0)
        h += "<p style='font-size:14pt'>Kleinster Kippwinkel: <b>%s°</b> in Richtung %s</p>" % (de(worst[1], 1), self._dir_text(worst[2]))
        h += "<table cellpadding='3'><tr><th>Richtung</th><th>Kippwinkel</th><th>entspricht Querkraft</th></tr>"
        for az, ang, d in tp:
            h += "<tr><td>%s° %s</td><td align='right'>%s°</td><td align='right'>%s g</td></tr>" % (de(az, 0), self._dir_text(d), de(ang, 1), de(math.tan(math.radians(min(ang, 89.9))), 2))
        h += "</table>"
        self.t_test.setHtml(h)
        self.tabs_r.setCurrentWidget(self.t_test)
        self.chart.series = []
        self.chart.polar = [("%d°" % round(az), ang) for az, ang, d in tp]
        self.chart.limit = None
        self.chart.title = "Kippwinkel in Grad je Richtung"
        self.chart.ylab = "0° = %s" % self._dir_text(tp[0][2])
        self.chart.update()
        return tp

    def test_modal(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            fr = self.model.modal(6)
        except F.FeaError as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, APP, str(e))
            return None
        finally:
            QApplication.restoreOverrideCursor()
        self.tests["modal"] = fr
        h = "<h3>Eigenfrequenzen</h3><p>Mit Eigengewicht und den Zusatzmassen des ersten Lastfalls. Klick auf eine Zeile im Protokoll ist nicht nötig - die erste Schwingform wird gezeigt.</p><table cellpadding='3'>"
        for k, (f, _) in enumerate(fr):
            h += "<tr><td>%d. Eigenfrequenz</td><td align='right'><b>%s Hz</b></td><td>%s Schwingungen je Minute</td></tr>" % (k + 1, de(f, 2), de(f * 60, 0))
        h += "</table><p style='color:#8e8e93'>Liegt eine Anregung (Motor, Schritte, Fahrbahn) nahe an einer dieser Frequenzen, schaukelt sich das Gestell auf.</p>"
        self.t_test.setHtml(h)
        self.tabs_r.setCurrentWidget(self.t_test)
        if fr:
            self.view.shape = fr[0][1]
            self._shape_title = "1. Schwingform bei %s Hz" % de(fr[0][0], 2)
            self._show()
        return fr

    def test_compare(self):
        if not self.results:
            self.run()
        h = "<h3>Alle Lastfälle</h3><table cellpadding='3'><tr><th align='left'>Lastfall</th><th>Auslastung %</th><th>schwächster Stab</th><th>Knicken %</th><th>Verschiebung mm</th><th>Reibzahl</th><th>Ergebnis</th></tr>"
        for c in self.model.cases:
            r = self.results.get(c["name"], {})
            if "error" in r or not r:
                h += "<tr><td>%s</td><td colspan='5'>%s</td><td style='color:#ff453a'>nicht berechenbar</td></tr>" % (_html.escape(c["name"]), _html.escape(r.get("error", "")))
                continue
            h += "<tr><td>%s</td><td align='right'>%s</td><td>%s</td><td align='right'>%s</td><td align='right'>%s</td><td align='right'>%s</td><td style='color:%s'>%s</td></tr>" % (
                _html.escape(c["name"]), de(r["util"] * 100, 1), _html.escape(self.model.members[r["util_member"]]["name"]), de(r["buckle"] * 100, 1), de(r["umax"], 2),
                de(r["mu_need"], 2), "#30d158" if r["ok"] else "#ff453a", "hält" if r["ok"] else "hält nicht")
        h += "</table>"
        self.t_test.setHtml(h)
        self.tabs_r.setCurrentWidget(self.t_test)
        return h

    # ---- output
    def save_image(self, path=None, chart=False):
        if not path:
            path, _ = QFileDialog.getSaveFileName(self, "Bild speichern", os.path.join(os.path.expanduser("~"), "Documents", "Analyse.png"), "PNG (*.png)")
        if not path:
            return None
        (self.chart.image() if chart else self.view.image()).save(path)
        return path

    def export_chart(self, path=None):
        ser, k, n, u = self.chart_data()
        if not ser:
            QMessageBox.information(self, APP, "Kein Diagramm - erst berechnen und einen Stab wählen.")
            return None
        if not path:
            path, _ = QFileDialog.getSaveFileName(self, "Werte speichern", os.path.join(os.path.expanduser("~"), "Documents", "Diagramm.csv"), "CSV (*.csv)")
        if not path:
            return None
        with open(path, "w", encoding="utf-8-sig") as fh:
            fh.write("Lastfall;Lage mm;%s [%s]\n" % (n, u))
            for lab, x, y in ser:
                for a, b in zip(x, y):
                    fh.write("%s;%s;%s\n" % (lab, ("%.3f" % a).replace(".", ","), ("%.6g" % b).replace(".", ",")))
        return path

    def tables(self):
        """all tables as lists (for Excel and the report)"""
        m = self.model
        out = [("Stäbe", ["Stab", "im Modell", "Werkstoff", "Länge mm", "A mm²", "Iy mm⁴", "Iz mm⁴", "J mm⁴", "Art", "Masse kg", "E N/mm²", "Streckgrenze N/mm²", "Hinweis"],
                [[mb["name"], "ja" if mb["include"] else "nein", mb["material"], round(mb["L"], 1), round(mb["sec"]["A"], 1), round(mb["sec"]["Iy"]), round(mb["sec"]["Iz"]),
                  round(mb["sec"]["J"]), mb["sec"]["kind"], round(mb["mass"], 3), mb["E"], mb["fy"], "; ".join(mb["warn"])] for mb in m.members]),
               ("Verbindungen", ["Stab A", "Stab B", "Abstand mm", "Art"], [[m.members[c["i"]]["name"], m.members[c["j"]]["name"], round(c["dist"], 3), c["kind"]] for c in m.connections]),
               ("Lager", ["Lager", "X", "Y", "Z", "gehalten", "Art"],
                [[s.get("name", ""), round(s["pos"][0], 1), round(s["pos"][1], 1), round(s["pos"][2], 1), " ".join(n for n, f in zip(["X", "Y", "Z", "RX", "RY", "RZ"], s["fix"]) if f),
                  s.get("kind", "") + (" (kann abheben)" if s.get("ground") else "")] for s in m.supports])]
        for ci, c in enumerate(m.cases):
            old = self.cur
            self.cur = ci
            self._refresh_loads()
            rows = [[self.t_load.item(r, k).text() for k in range(4)] for r in range(self.t_load.rowCount())]
            self.cur = old
            out.append(("Lasten - " + c["name"], ["Typ", "Ort", "Wert", "Richtung"], rows))
            r = self.results.get(c["name"])
            if r and "error" not in r:
                out.append(("Ergebnis je Stab - " + c["name"], ["Stab", "Auslastung %", "Vergleichsspannung N/mm²", "Sicherheit", "N max N", "N min N", "V max N", "M max Nmm", "T max Nmm",
                                                               "Durchhang mm", "L / x", "Knicken %", "größte Verschiebung mm"],
                            [[m.members[i]["name"], round(x["util"] * 100, 2), round(x["sv"], 2), round(x["safety"], 3) if math.isfinite(x["safety"]) else "", round(x["Nmax"], 1),
                              round(x["Nmin"], 1), round(x["Vmax"], 1), round(x["Mmax"]), round(x["Tmax"]), round(x["bow"], 3),
                              round(x["bow_ratio"]) if math.isfinite(x["bow_ratio"]) else "", round(x["buckle"] * 100, 2), round(x["umax"], 3)]
                             for i, x in sorted(r["members"].items(), key=lambda kv: -kv[1]["util"])]))
                out.append(("Lagerkräfte - " + c["name"], ["Lager", "Fx N", "Fy N", "Fz N", "Mx Nmm", "My Nmm", "Mz Nmm", "senkrecht N", "waagerecht N", "Zustand"],
                            [[x["name"], round(x["F"][0], 1), round(x["F"][1], 1), round(x["F"][2], 1), round(x["M"][0]), round(x["M"][1]), round(x["M"][2]), round(x["V"], 1),
                              round(x["H"], 1), "hebt ab" if x["lifted"] else "trägt"] for x in r["reactions"]]))
        self._refresh_loads()
        return out

    def export_tables(self, path=None):
        if not self.results:
            self.run()
        if not path:
            path, _ = QFileDialog.getSaveFileName(self, "Tabellen speichern", os.path.join(os.path.expanduser("~"), "Documents", "Analyse.xlsx"), "Excel (*.xlsx)")
        if not path:
            return None
        import pacad_mat as MAT
        table = [["Analyse", self.title]]
        for name, head, rows in self.tables():
            table += [[], [name], head] + rows
        MAT.xlsx_write(path, table, (34, 18, 24, 14, 14, 14, 14, 14, 16, 14, 14, 16, 30))
        self.statusBar().showMessage("Gespeichert: %s" % path, 8000)
        return path

    def report(self, path=None):
        if not self.results:
            self.run()
        if not path:
            path, _ = QFileDialog.getSaveFileName(self, "Bericht speichern", os.path.join(os.path.expanduser("~"), "Documents", "Analyse_Bericht.pdf"), "PDF (*.pdf)")
        if not path:
            return None
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            import time
            doc = QTextDocument()
            imgs = []

            def pic(img, wpx=640):
                name = "img%d" % len(imgs)
                doc.addResource(QTextDocument.ImageResource, QUrl(name), img)
                imgs.append(name)
                return "<p><img src='%s' width='%d'></p>" % (name, wpx)

            def tab(head, rows, right=()):
                h = "<table width='100%%' cellspacing='0' cellpadding='3' style='border-collapse:collapse'><tr>"
                h += "".join("<th style='background:#3C4860;color:white;font-size:8pt' align='left'>%s</th>" % _html.escape(str(x)) for x in head) + "</tr>"
                for k, row in enumerate(rows):
                    h += "<tr style='background:%s'>" % ("#F2F2F7" if k % 2 else "#ffffff")
                    h += "".join("<td style='font-size:8pt'%s>%s</td>" % (" align='right'" if c in right else "", _html.escape(str(x))) for c, x in enumerate(row)) + "</tr>"
                return h + "</table>"
            m = self.model
            H = "<h1 style='color:#3C4860'>Analyse-Bericht</h1><p style='font-size:13pt'><b>%s</b></p>" % _html.escape(self.title or "Gestell")
            H += "<p>Erstellt mit PA CAD am %s &nbsp;·&nbsp; T. Pfeiffer</p>" % time.strftime("%d.%m.%Y %H:%M")
            anyres = [r for r in self.results.values() if "error" not in r]
            allok = bool(anyres) and all(r.get("ok") for r in self.results.values() if "error" not in r) and len(anyres) == len(self.results)
            H += "<h2 style='color:%s'>Gesamtergebnis: %s</h2>" % ("#1e8e3e" if allok else "#d93025", "alle Lastfälle halten" if allok else "nicht alle Lastfälle halten")
            H += tab(["Lastfall", "Auslastung %", "schwächster Stab", "Knicken %", "Verschiebung mm", "Ergebnis"],
                     [[c["name"]] + ([de(r["util"] * 100, 1), m.members[r["util_member"]]["name"], de(r["buckle"] * 100, 1), de(r["umax"], 2), "hält" if r["ok"] else "hält nicht"]
                                     if "error" not in r else ["-", "-", "-", "-", "nicht berechenbar"])
                      for c in m.cases for r in [self.results.get(c["name"], {"error": ""})]], (1, 3, 4))
            old = (self.view.res, self.view.case, self.view.mode, self.view.title, self.view.shape, self.view.sel)
            self.view.sel, self.view.shape = [], None
            self.view.res, self.view.case, self.view.title = None, None, "Modell: Stäbe, Verbindungen und Lager"
            H += "<h2>1 Modell</h2>" + pic(self.view.image())
            H += ("<p>%d Körper, davon %d als Stäbe im Modell, %d Verbindungen, %d Lager. Gesamtmasse %s kg, Schwerpunkt X %s / Y %s / Z %s mm. "
                  "Schwerkraft wirkt nach %s.</p>" % (len(m.members), len(m.used()), len(m.connections), len(m.supports), de(m.total_mass(), 1), de(m.cog()[0], 0),
                                                      de(m.cog()[1], 0), de(m.cog()[2], 0), m.down))
            T = self.tables()
            H += "<h3>Stäbe</h3>" + tab(["Stab", "Werkstoff", "Länge mm", "A mm²", "Iy cm⁴", "Iz cm⁴", "Art", "Masse kg"],
                                        [[mb["name"] + ("" if mb["include"] else " (nur Gewicht)"), mb["material"], de(mb["L"], 0), de(mb["sec"]["A"], 0), de(mb["sec"]["Iy"] / 1e4, 2),
                                          de(mb["sec"]["Iz"] / 1e4, 2), mb["sec"]["kind"], de(mb["mass"], 2)] for mb in m.members], (2, 3, 4, 5, 7))
            warn = [(mb["name"], w_) for mb in m.members for w_ in mb["warn"]]
            if warn:
                H += "<h3>Hinweise zum Modell</h3>" + tab(["Stab", "Hinweis"], warn)
            H += "<h3>Lager</h3>" + tab(T[2][1], [[de(x, 1) if isinstance(x, float) else x for x in row] for row in T[2][2]], (1, 2, 3))
            H += ("<h3>Annahmen</h3><p>Lineare Stabstatik im Raum (Theorie 1. Ordnung, Bernoulli-Balken, sechs Freiheitsgrade je Knoten). Stabachse und Querschnittswerte stammen "
                  "aus dem wirklichen Körper (Schnitt quer zur Hauptachse). Verbindungen zwischen sich berührenden Körpern sind starr, wenn nicht anders angegeben. "
                  "Das Eigengewicht jedes Körpers wirkt mit seiner wirklichen Masse. Auslastung = Vergleichsspannung (von Mises) × γM / Streckgrenze, γM = %s. "
                  "Knicken nach Euler mit der Stablänge als Knicklänge. Aufliegende Lager tragen nur Druck; nötige Reibzahl wird mit %s verglichen. "
                  "Nicht erfasst: örtliche Spannungen an Anschlüssen, Schweißnähten, Schrauben und Bohrungen, Beulen, Kippen von Trägern, Ermüdung.</p>" % (de(m.gamma_m, 2), de(m.mu, 2)))
            k = 2
            for c in m.cases:
                r = self.results.get(c["name"])
                H += "<h2>%d Lastfall: %s</h2>" % (k, _html.escape(c["name"]))
                k += 1
                if c.get("note"):
                    H += "<p>%s</p>" % _html.escape(c["note"])
                lt = next(t for t in T if t[0] == "Lasten - " + c["name"])
                H += "<h3>Lasten</h3>" + tab(lt[1], lt[2])
                if not r or "error" in r:
                    H += "<p style='color:#d93025'><b>Nicht berechenbar:</b> %s</p>" % _html.escape((r or {}).get("error", ""))
                    continue
                H += "<p style='color:%s;font-size:12pt'><b>%s</b></p>" % ("#1e8e3e" if r["ok"] else "#d93025", _html.escape(self.verdict(r)))
                self.view.res, self.view.case = r, c
                bk = "My" if max(float(np.max(np.abs(x["diag"]["My"]))) for x in r["members"].values()) >= \
                    max(float(np.max(np.abs(x["diag"]["Mz"]))) for x in r["members"].values()) else "Mz"
                for mode, text in (("util", "Auslastung in % (verformt dargestellt)"), (bk, "Biegemomente %s" % bk), ("N", "Normalkräfte (Zug positiv)")):
                    self.view.mode = mode
                    self.view.title = "%s - %s" % (c["name"], text)
                    H += pic(self.view.image())
                rt = next(t for t in T if t[0] == "Ergebnis je Stab - " + c["name"])
                H += "<h3>Ergebnis je Stab</h3>" + tab(["Stab", "Auslastung %", "σv N/mm²", "Sicherheit", "N max", "N min", "V max", "M max", "Durchhang mm", "L / x", "Knicken %"],
                                                     [[row[0], de(row[1], 1), de(row[2], 1), de(row[3], 2) if row[3] != "" else "-", kn(row[4]), kn(row[5]), kn(row[6]), knm(row[7]),
                                                       de(row[9], 2), de(row[10], 0) if row[10] != "" else "-", de(row[11], 1)] for row in rt[2]], tuple(range(1, 11)))
                H += "<h3>Lagerkräfte</h3>" + tab(["Lager", "Fx N", "Fy N", "Fz N", "senkrecht N", "waagerecht N", "Zustand"],
                                                 [[x["name"], de(x["F"][0], 0), de(x["F"][1], 0), de(x["F"][2], 0), de(x["V"], 0), de(x["H"], 0), "hebt ab" if x["lifted"] else "trägt"]
                                                  for x in r["reactions"]], (1, 2, 3, 4, 5))
                H += "<p>Summe der Lasten: X %s, Y %s, Z %s N. Summe der Lagerkräfte: X %s, Y %s, Z %s N.</p>" % tuple(de(x, 0) for x in list(r["sumF"]) + list(r["sumR"]))
                wi = r["util_member"]
                if wi is not None:
                    ch = Chart()
                    dg = r["members"][wi]["diag"]
                    wk = "My" if float(np.max(np.abs(dg["My"]))) >= float(np.max(np.abs(dg["Mz"]))) else "Mz"
                    ch.series, ch.title, ch.ylab = [(c["name"], dg["s"], dg[wk])], "Biegemoment %s - %s (höchste Auslastung)" % (wk, m.members[wi]["name"]), "%s [Nmm]" % wk
                    H += pic(ch.image(), 600)
            if self.tests:
                H += "<h2>%d Tests</h2>" % k
                if "dir" in self.tests:
                    t = self.tests["dir"]
                    H += "<h3>Richtungstest %s an %s (zusätzlich zu '%s')</h3>" % (kn(t["force"]), _html.escape(self._pos_text(t["pos"])), _html.escape(t["case"]))
                    H += tab(["Richtung", "Auslastung %", "schwächster Stab", "Verschiebung mm", "Ergebnis"],
                             [[x["dir"], de(x["util"] * 100, 1) if math.isfinite(x["util"]) else "-", m.members[x["member"]]["name"] if x["member"] is not None else "-",
                               de(x["umax"], 2) if math.isfinite(x["umax"]) else "-", "hält" if x["ok"] else (x.get("error") or "hält nicht")] for x in t["rows"]], (1, 3))
                    if t["kind"].startswith("ring"):
                        ch = Chart()
                        ch.polar = [(x["dir"], x["util"] * 100 if math.isfinite(x["util"]) else float("inf")) for x in t["rows"]]
                        ch.limit, ch.title, ch.ylab = 100.0, "Auslastung in % je Richtung", "rot gestrichelt = 100 %"
                        H += pic(ch.image(900, 760), 420)
                if "cap" in self.tests:
                    t = self.tests["cap"]
                    H += "<h3>Tragfähigkeit</h3><p>An %s in Richtung %s (zusätzlich zu '%s'): größte Kraft <b>%s</b> (%s kg), begrenzt durch %s.</p>" % (
                        _html.escape(self._pos_text(t["pos"])), self._dir_text(t["vec"]), _html.escape(t["case"]), kn(t["F"]) if math.isfinite(t["F"]) else "-",
                        de(t["F"] / F.G_ACC, 0) if math.isfinite(t["F"]) else "-", _html.escape(t["limit"]))
                if "tip" in self.tests:
                    t = self.tests["tip"]
                    H += "<h3>Kippwinkel unter Eigengewicht</h3>" + tab(["Richtung", "Kippwinkel °", "entspricht Querkraft g"],
                                                                      [["%s° %s" % (de(a, 0), self._dir_text(d)), de(b, 1), de(math.tan(math.radians(min(b, 89.9))), 2)] for a, b, d in t], (1, 2))
                    ch = Chart()
                    ch.polar, ch.title = [("%d°" % round(a), b) for a, b, d in t], "Kippwinkel in Grad je Richtung"
                    H += pic(ch.image(900, 760), 420)
                if "modal" in self.tests:
                    H += "<h3>Eigenfrequenzen</h3>" + tab(["Nr", "Frequenz Hz", "je Minute"], [[i + 1, de(f, 2), de(f * 60, 0)] for i, (f, _) in enumerate(self.tests["modal"])], (1, 2))
            self.view.res, self.view.case, self.view.mode, self.view.title, self.view.shape, self.view.sel = old
            doc.setDefaultFont(QFont("Arial", 9))
            doc.setHtml(H)
            pw = QPdfWriter(path)
            pw.setResolution(96)
            pw.setTitle("Analyse-Bericht %s" % self.title)
            pw.setCreator(APP)
            pw.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(15, 15, 15, 15)))
            doc.setPageSize(QSizeF(pw.width(), pw.height()))
            doc.print_(pw)
            self.report_html = H
        finally:
            QApplication.restoreOverrideCursor()
        self._show()
        self.statusBar().showMessage("Bericht gespeichert: %s" % path, 8000)
        return path


def bodies_of_assembly(asm):
    """[(name, solid, material, component id)] of all visible components (sub-assemblies body by body)"""
    out = []
    for c, shape, err in asm.parts():
        if shape is None or not c.get("visible", True) or c.get("bom") == "ref":
            continue
        try:
            mat = str(asm.part(c["file"]).get("material", "")).replace(" (angenommen)", "")
        except Exception:
            mat = ""
        sol = shape.Solids()
        for k, s in enumerate(sol):
            out.append((c["name"] if len(sol) == 1 else "%s / %d" % (c["name"], k + 1), s, mat, c["id"]))
    return out


def bodies_of_part(shape, name, material):
    sol = shape.Solids()
    return [((name if len(sol) == 1 else "%s / Körper %d" % (name, k + 1)), s, material, None) for k, s in enumerate(sol)]
