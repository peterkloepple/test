# ==========================================================================
# PA CAD - pacad_sketch_ui.py
# Version : 5.0.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Interaktiver 2D-Skizzen-Editor (Zeichnen, Fangen, Bemassen,
#           Abhaengigkeiten, Ziehen) - Farbschema aus pacad_inventor
# ==========================================================================
import math
import copy
import json

from PySide6.QtCore import Qt, QPointF, QRectF, Signal
from PySide6.QtGui import (QPainter, QPen, QColor, QBrush, QFont, QPolygonF,
                           QAction, QActionGroup, QFontMetricsF, QKeySequence, QShortcut)
from PySide6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, QToolBar,
                               QLabel, QDialogButtonBox, QInputDialog, QMessageBox,
                               QFileDialog, QCheckBox, QApplication)

import pacad_sketch as S
import pacad_inventor as INV
import pacad_measure as MEAS

VERSION = "5.0.0"

C_BG = QColor("#1b202b")
C_GRID = QColor("#262d3b")
C_GRID2 = QColor("#323b4d")
C_GEO = QColor("#6cb6ff")
C_FULL = QColor("#eef2f8")
C_SEL = QColor("#ff9f0a")
C_CONS = QColor("#d8a657")
C_REF = QColor("#b48ead")
C_DIM = QColor("#30d158")
C_DRV = QColor("#8e8e93")
C_AXX = QColor("#ff453a")
C_AXY = QColor("#30d158")
C_TXT = QColor("#c7ccd6")
C_GLB, C_GLF = QColor("#3c4860"), QColor("#55607a")


def apply_theme():
    """Take the sketch colours from the active colour scheme (pacad_inventor)."""
    global C_BG, C_GRID, C_GRID2, C_GEO, C_FULL, C_SEL, C_CONS, C_REF, C_DIM, C_DRV, C_TXT, C_GLB, C_GLF
    T = INV.T
    C_BG, C_GRID, C_GRID2 = QColor(T["sk_bg"]), QColor(T["sk_grid"]), QColor(T["sk_grid2"])
    C_GEO, C_FULL, C_SEL = QColor(T["sk_geo"]), QColor(T["sk_full"]), QColor(T["sk_sel"])
    C_CONS, C_REF, C_DIM = QColor(T["sk_cons"]), QColor(T["sk_ref"]), QColor(T["sk_dim"])
    C_DRV, C_TXT = QColor(T["sk_drv"]), QColor(T["sk_txt"])
    C_GLB, C_GLF = QColor(T["sk_glyph_bg"]), QColor(T["sk_glyph_fg"])

TOOLS = [
    ("select", "Auswahl", "Auswählen, Punkte/Maße ziehen. Entf löscht. Doppelklick auf Maß ändert den Wert."),
    ("line", "Linie", "Klick-Klick: Linienzug. Rechtsklick/Esc beendet. Fängt Punkte, erkennt horizontal/vertikal."),
    ("rect", "Rechteck", "Zwei Ecken klicken."),
    ("circle", "Kreis", "Mittelpunkt, dann Radius klicken."),
    ("arc", "Bogen", "Mittelpunkt, Startpunkt, Endpunkt (gegen den Uhrzeigersinn)."),
    ("point", "Punkt", "Punkt setzen (z.B. Bohrungsmitte)."),
    ("poly", "Vieleck", "Mittelpunkt, dann eine Ecke klicken; Eckenzahl eingeben."),
    ("slot", "Langloch", "Erste Mitte, zweite Mitte, dann die Breite klicken."),
    ("fillet", "Rundung", "Ecke (gemeinsamer Punkt zweier Linien) anklicken, Radius eingeben."),
    ("trim", "Stutzen", "Teilstück einer Linie, eines Kreises oder Bogens anklicken - es wird bis zum nächsten Schnittpunkt entfernt."),
    ("extend", "Dehnen", "Linie nahe dem Ende anklicken, das verlängert werden soll - bis zur nächsten Geometrie."),
    ("offset", "Versatz", "Linie/Bogen/Kreis anklicken (der ganze verbundene Zug wird gewählt), dann zur Seite klicken und Abstand eingeben."),
    ("mirror", "Spiegeln", "Geometrie vorher wählen (Auswahl), dann die Spiegelachse (Linie) anklicken. Esc beendet."),
    ("dim", "Bemaßung", "Linie / Kreis / zwei Punkte / Punkt+Linie / zwei parallele Linien (Abstand in mm) / zwei schräge Linien (Winkel) anklicken, dann Maß platzieren."),
    ("measure", "Messen", "Linien, Kreise, Bögen oder Punkte anklicken: Länge, Abstand, Winkel, Ø. Strg+Klick = Kette (Summe). Esc beendet."),
]
CONS_BTN = [
    ("concentric", "Konzentrisch", "2 Kreise/Bögen"),
    ("collinear", "Kollinear", "2 Linien"),
    ("symmetric", "Symmetrisch", "2 Punkte (oder 2 Linien) + Symmetrielinie (zuletzt)"),
    ("coincident", "Koinzident", "2 Punkte oder Punkt + Linie/Kreis"),
    ("horizontal", "Horizontal", "Linien oder 2 Punkte"),
    ("vertical", "Vertikal", "Linien oder 2 Punkte"),
    ("parallel", "Parallel", "2 Linien"),
    ("perpendicular", "Senkrecht", "2 Linien"),
    ("equal", "Gleich", "2 Linien oder 2 Kreise/Bögen"),
    ("tangent", "Tangential", "Linie + Kreis/Bogen oder 2 Kreise"),
    ("midpoint", "Mittelpunkt", "Punkt + Linie"),
    ("fix", "Fixieren", "Punkte festlegen"),
]


def fmt(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return (s if s not in ("-0", "") else "0").replace(".", ",")


class SketchCanvas(QWidget):
    _dimdone = None

    def hideEvent(self, ev):
        # sketch window closed while the value box waits -> end its event loop (no hang)
        if self._dimdone is not None:
            self._dimdone(False)
        super().hideEvent(ev)
    status = Signal(str)

    def __init__(self, sketch, host, parent=None):
        super().__init__(parent)
        self.d = sketch
        self.sk = S.Sk(sketch)
        self.host = host
        self.scale = 3.0
        self.off = QPointF(300, 300)
        self.tool = "select"
        self.sel = []
        self.undo_stack = []
        self.redo_stack = []
        self._pre = None
        self.cons_mode = False
        self.grid_snap = True
        self.show_glyphs = True
        self.gesture = INV.GestureTracker(self, self.marking_menu)
        self.ok, self.dof = True, 0
        self.mouse_w = (0.0, 0.0)
        self.snap_pid = None
        self.last = None
        self.chain0 = None
        self.tmp = []
        self.dim_sel = []
        self.drag = None
        self.pan = None
        self.labels = []
        self._dimbox = None
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumSize(700, 500)
        self.resolve(silent=True)

    # ---- transforms
    def w2s(self, x, y):
        return QPointF(self.off.x() + x * self.scale, self.off.y() - y * self.scale)

    def s2w(self, p):
        return ((p.x() - self.off.x()) / self.scale, (self.off.y() - p.y()) / self.scale)

    def grid_major(self):
        for g in (1, 5, 10, 50, 100, 500, 1000, 5000):
            if g * self.scale >= 45:
                return g
        return 10000

    def fit(self):
        xs, ys = [0.0], [0.0]
        for e in self.d["ents"]:
            for x, y in S.sample_entity(self.sk, e, 12):
                xs.append(x)
                ys.append(y)
        for p in self.d["pts"]:
            xs.append(p["x"])
            ys.append(p["y"])
        w = max(max(xs) - min(xs), 20.0)
        h = max(max(ys) - min(ys), 20.0)
        self.scale = min(self.width() / (w * 1.4), self.height() / (h * 1.4))
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        self.off = QPointF(self.width() / 2 - cx * self.scale, self.height() / 2 + cy * self.scale)
        self.update()

    # ---- solving
    def resolve(self, silent=False):
        try:
            self.ok, self.dof = S.solve_sketch(self.d, self.host.env(), self.host.evaluate)
        except Exception:
            self.ok = False
        if not silent:
            self.emit_status()
        self.update()
        return self.ok

    def emit_status(self):
        hint = dict((t[0], t[2]) for t in TOOLS)[self.tool]
        if not self.ok:
            st = "NICHT LÖSBAR - Abhängigkeiten widersprechen sich"
        elif self.dof == 0:
            st = "Voll bestimmt"
        else:
            st = "%d Freiheitsgrad(e) offen" % self.dof
        self.status.emit("%s   |   %s   |   X %s  Y %s mm" % (st, hint, fmt(self.mouse_w[0]), fmt(self.mouse_w[1])))

    # ---- hit testing
    def hit_point(self, sp, skip=()):
        best, bd = None, 9.0
        for p in self.d["pts"]:
            if p["id"] in skip:
                continue
            q = self.w2s(p["x"], p["y"])
            dd = math.hypot(q.x() - sp.x(), q.y() - sp.y())
            if dd < bd:
                best, bd = p["id"], dd
        return best

    def hit_entity(self, sp):
        wx, wy = self.s2w(sp)
        tol = 6.0 / self.scale
        best, bd = None, tol
        for e in self.d["ents"]:
            if e["t"] == "line":
                (x1, y1), (x2, y2) = self.sk.xy(e["p1"]), self.sk.xy(e["p2"])
                dx, dy = x2 - x1, y2 - y1
                L2 = dx * dx + dy * dy
                t = 0 if L2 == 0 else max(0, min(1, ((wx - x1) * dx + (wy - y1) * dy) / L2))
                dd = math.hypot(wx - (x1 + t * dx), wy - (y1 + t * dy))
            else:
                cx, cy = self.sk.xy(e["c"])
                r = self.sk.radius(e)
                dd = abs(math.hypot(wx - cx, wy - cy) - r)
                if e["t"] == "arc":
                    _, _, a1, a2, _ = S.arc_mid(self.sk, e)
                    a = math.atan2(wy - cy, wx - cx)
                    while a < a1:
                        a += 2 * math.pi
                    if a > a2:
                        dd = 1e9
            if dd < bd:
                best, bd = e["id"], dd
        return best

    # ---- Inventor-like value box: while it is open, clicking an existing dimension
    #      inserts its value as number (Ctrl+click: its parameter name, linked)
    def ask_dim(self, title, text, anchor=None, exclude=None):
        from PySide6.QtCore import QEventLoop
        from PySide6.QtWidgets import QFrame, QLineEdit, QToolButton
        box = QFrame(self)
        box.setObjectName("dimbox")
        box.setStyleSheet("#dimbox { background:#2b3242; border:1px solid #0a84ff; border-radius:5px; }"
                          "QLabel { color:#8e96a6; font-size:11px; }")
        v = QVBoxLayout(box)
        v.setContentsMargins(6, 4, 6, 4)
        v.setSpacing(2)
        cap = QLabel(title)
        cap.setStyleSheet("color:#e5e5ea; font-weight:bold;")
        v.addWidget(cap)
        h = QHBoxLayout()
        h.setSpacing(3)
        le = QLineEdit(text)
        le.setMinimumWidth(170)
        bok, bno = QToolButton(), QToolButton()
        bok.setText("✔")
        bok.setToolTip("Übernehmen (Enter)")
        bno.setText("✕")
        bno.setToolTip("Abbrechen (Esc)")
        h.addWidget(le, 1)
        h.addWidget(bok)
        h.addWidget(bno)
        v.addLayout(h)
        v.addWidget(QLabel("Maß anklicken = Wert einfügen  ·  Strg+Klick = als Parameter (verknüpft)"))
        box.adjustSize()
        pt = anchor if anchor is not None else QPointF(self.width() / 2, self.height() / 2)
        bw, bh = box.width(), box.height()
        # place the box next to the new dimension, but never over another dimension
        # (they must stay clickable)
        self.repaint()
        labs = [r.adjusted(-6, -6, 6, 6) for r, i in self.labels]
        cands = [(pt.x() + 24, pt.y() + 24), (pt.x() + 24, pt.y() - bh - 24), (pt.x() - bw - 24, pt.y() + 24),
                 (pt.x() - bw - 24, pt.y() - bh - 24), (pt.x() - bw / 2, pt.y() + 60), (pt.x() - bw / 2, pt.y() - bh - 60),
                 (8, 8), (self.width() - bw - 8, 8), (8, self.height() - bh - 8), (self.width() - bw - 8, self.height() - bh - 8)]
        x, y = cands[0]
        for cx, cy in cands:
            cx = min(max(4, cx), self.width() - bw - 4)
            cy = min(max(4, cy), self.height() - bh - 4)
            if not any(QRectF(cx, cy, bw, bh).intersects(r) for r in labs):
                x, y = cx, cy
                break
        else:
            x = min(max(4, x), self.width() - bw - 4)
            y = min(max(4, y), self.height() - bh - 4)
        box.move(int(x), int(y))
        box.show()
        le.setFocus()
        le.selectAll()
        loop = QEventLoop()
        res = {"ok": False}

        def done(ok):
            res["ok"] = ok
            loop.quit()
        self._dimdone = done
        bok.clicked.connect(lambda: done(True))
        bno.clicked.connect(lambda: done(False))
        from PySide6.QtCore import QObject, QEvent

        class _Keys(QObject):
            # Enter/Esc belong to the value box - never to the sketch dialog (would close it)
            def eventFilter(self_, obj, e):
                if e.type() == QEvent.ShortcutOverride and e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Escape):
                    e.accept()
                    return True
                if e.type() == QEvent.KeyPress and e.key() in (Qt.Key_Return, Qt.Key_Enter):
                    done(True)
                    return True
                if e.type() == QEvent.KeyPress and e.key() == Qt.Key_Escape:
                    done(False)
                    return True
                return False
        keys = _Keys(box)
        le.installEventFilter(keys)
        self._dimbox = (le, exclude)
        self.update()
        loop.exec()
        self._dimbox = None
        self._dimdone = None
        txt = le.text()
        box.hide()
        box.deleteLater()
        self.setFocus()
        self.update()
        return txt, res["ok"]

    def _dimbox_click(self, sp, ctrl):
        """Click while the value box is open: dimension label -> insert value / name."""
        le, exclude = self._dimbox
        idx = self.hit_label(sp)
        if idx is None or idx == exclude:
            return
        c = self.d["cons"][idx]
        if c["t"] not in S.DIM_TYPES:
            return
        if ctrl and c.get("val") and not c.get("driven"):
            ins = c["val"]
        else:
            ins = fmt(self.sk.measure(c))
        le.insert(ins)
        le.setFocus()

    def hit_label(self, sp):
        for rect, idx in self.labels:
            if rect.contains(sp):
                return idx
        return None

    # ---- helper
    def snap_world(self, sp, skip=()):
        pid = self.hit_point(sp, skip)
        if pid is not None:
            return self.sk.xy(pid) + (pid,)
        x, y = self.s2w(sp)
        if self.grid_snap:
            st = self.grid_major() / 10.0
            x, y = round(x / st) * st, round(y / st) * st
        return x, y, None

    def infer_hv(self, x, y):
        if self.last is None:
            return x, y, None
        lx, ly = self.sk.xy(self.last)
        dx, dy = x - lx, y - ly
        if abs(dx) > 1e-9 and abs(dy) <= abs(dx) * math.tan(math.radians(3)):
            return x, ly, "horizontal"
        if abs(dy) > 1e-9 and abs(dx) <= abs(dy) * math.tan(math.radians(3)):
            return lx, y, "vertical"
        return x, y, None

    def set_tool(self, t):
        if t != "measure" and getattr(self, "_meas", None) is not None:
            p, self._meas = self._meas, None
            p.on_close = None
            p.close()
        if t == "measure" and getattr(self, "_meas", None) is None:
            self._meas = MEAS.MeasurePanel(self.window(), "Skizze", True, self._meas_closed)
            self._meas.on_change = self._meas_hl
            g = self.window().geometry()
            self._meas.move(g.x() + g.width() - self._meas.width() - 30, g.y() + 110)
            self._meas.show()
        self.tool = t
        self.last = self.chain0 = None
        self.tmp = []
        self.dim_sel = []
        self.setCursor(Qt.ArrowCursor if t == "select" else Qt.CrossCursor)
        self.emit_status()
        self.update()

    # ---- events
    def wheelEvent(self, ev):
        f = INV.zoom_factor(ev.angleDelta().y())
        p = ev.position()
        wx, wy = self.s2w(p)
        self.scale = max(0.02, min(2000, self.scale * f))
        self.off = QPointF(p.x() - wx * self.scale, p.y() + wy * self.scale)
        self.update()

    def mousePressEvent(self, ev):
        sp = ev.position()
        if getattr(self, "_dimbox", None):
            if ev.button() == Qt.LeftButton:
                self._dimbox_click(sp, bool(ev.modifiers() & Qt.ControlModifier))
                return
            if ev.button() != Qt.MiddleButton:
                return
        if ev.button() == Qt.RightButton:
            # Inventor: right click ends the running chain and opens the marking menu
            if self.last is not None or self.tmp or self.dim_sel:
                self.last = self.chain0 = None
                self.tmp = []
                self.dim_sel = []
                self.update()
            self.gesture.press(sp)
            return
        if ev.button() == Qt.MiddleButton:
            self.pan = (sp, QPointF(self.off))
            return
        if ev.button() != Qt.LeftButton:
            return
        self.begin()
        if self.tool == "select":
            self.press_select(sp, bool(ev.modifiers() & (Qt.ShiftModifier | Qt.ControlModifier)))
            if self.drag:
                self._drag_pre = self._pre        # commit after the drag ends
                self._pre = None
        else:
            self.click_tool(sp)
        self.commit()
        self.update()

    def press_select(self, sp, add):
        hit = None
        li = self.hit_label(sp)
        if li is not None:
            hit = ("c", li)
            if self.d["cons"][li]["t"] in S.DIM_TYPES:
                self.drag = ("label", li)
        else:
            pid = self.hit_point(sp)
            if pid is not None:
                hit = ("p", pid)
                p = self.sk.pt(pid)
                if not p.get("ref") and not p.get("fix"):
                    self.drag = ("point", pid, copy.deepcopy(self.d))
            else:
                eid = self.hit_entity(sp)
                if eid is not None:
                    hit = ("e", eid)
                    e = self.sk.ent(eid)
                    if not e.get("ref"):
                        self.drag = ("ent", eid, self.s2w(sp), copy.deepcopy(self.d))
        if hit is None:
            if not add:
                self.sel = []
            return
        if add:
            if hit in self.sel:
                self.sel.remove(hit)
            else:
                self.sel.append(hit)
        else:
            self.sel = [hit]

    def mouseMoveEvent(self, ev):
        sp = ev.position()
        if self.pan:
            p0, o0 = self.pan
            self.off = QPointF(o0.x() + sp.x() - p0.x(), o0.y() + sp.y() - p0.y())
            self.update()
            return
        x, y, pid = self.snap_world(sp)
        self.snap_pid = pid
        if self.tool == "line" and pid is None:
            x, y, _ = self.infer_hv(x, y)
        self.mouse_w = (x, y)
        if self.drag:
            self.do_drag(sp)
        self.emit_status()
        self.update()

    def do_drag(self, sp):
        kind = self.drag[0]
        wx, wy = self.s2w(sp)
        if kind == "label":
            self.d["cons"][self.drag[1]]["pos"] = [wx, wy]
            return
        env, ev = self.host.env(), self.host.evaluate
        if kind == "point":
            pid, backup = self.drag[1], self.drag[2]
            ok, dof = S.solve_sketch(self.d, env, ev, {pid: (wx, wy)})
            if not ok:
                self._restore(backup)
            return
        eid, start, backup = self.drag[1], self.drag[2], self.drag[3]
        e = self.sk.ent(eid)
        bs = S.Sk(backup)
        dx, dy = wx - start[0], wy - start[1]
        if e["t"] == "circle":
            cx, cy = self.sk.xy(e["c"])
            old = e["r"]
            e["r"] = max(0.01, math.hypot(wx - cx, wy - cy))
            ok, dof = S.solve_sketch(self.d, env, ev)
            if not ok:
                e["r"] = old
            return
        dr = {}
        for k in ("p1", "p2"):
            p = bs.pt(e[k])
            if not p.get("ref") and not p.get("fix"):
                dr[e[k]] = (p["x"] + dx, p["y"] + dy)
        if dr:
            ok, dof = S.solve_sketch(self.d, env, ev, dr)
            if not ok:
                self._restore(backup)

    def _restore(self, backup):
        for k in ("pts", "ents", "cons", "next"):
            self.d[k] = copy.deepcopy(backup[k])

    def mouseReleaseEvent(self, ev):
        if ev.button() == Qt.RightButton:
            self.gesture.release(ev.position(), ev.globalPosition())
            return
        if self.pan and ev.button() == Qt.MiddleButton:
            self.pan = None
            return
        if self.drag:
            self.drag = None
            self.resolve()
            self._pre = getattr(self, "_drag_pre", None)
            self._drag_pre = None
            self.commit()

    def marking_menu(self):
        dlg = self.window()
        T = lambda k: (lambda: dlg._tool_from_canvas(k))
        slots = {"N": ("Linie", T("line")), "NO": ("Kreis", T("circle")), "O": ("Bogen", T("arc")),
                 "SO": ("Rechteck", T("rect")), "S": ("Skizze fertig stellen", dlg.accept),
                 "SW": ("Bemaßung", T("dim")), "W": ("Stutzen", T("trim")), "NW": ("OK", T("select"))}
        over = []
        lt = getattr(dlg, "last_tool", None)
        if lt and lt != "select":
            over += [("Wiederholen: " + dict((t[0], t[1]) for t in TOOLS)[lt], T(lt)), None]
        over += [("Abbrechen (Esc)", T("select"))]
        if self.sel:
            over += [("Löschen", self.delete_selection), ("Konstruktion ein/aus", dlg._cons)]
        over += [None, ("Messen (M)", T("measure")), ("Alles zoomen", self.fit),
                 ("Alle Abhängigkeiten anzeigen", lambda: dlg.show_cons(True)),
                 ("Alle Abhängigkeiten ausblenden", lambda: dlg.show_cons(False))]
        return slots, over

    def mouseDoubleClickEvent(self, ev):
        if getattr(self, "_dimbox", None):
            self._dimbox_click(ev.position(), bool(ev.modifiers() & Qt.ControlModifier))
            return
        li = self.hit_label(ev.position())
        if li is not None and self.d["cons"][li]["t"] in S.DIM_TYPES:
            self.edit_dim(li)
        elif self.tool == "line":
            self.last = self.chain0 = None
            self.update()

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Escape:
            if self.last is not None or self.tmp or self.dim_sel:
                self.last = self.chain0 = None
                self.tmp = []
                self.dim_sel = []
            else:
                self.host.tool_changed("select")
            self.update()
        elif ev.key() in (Qt.Key_Delete, Qt.Key_Backspace):
            self.begin()
            self.delete_selection()
            self.commit()
        else:
            super().keyPressEvent(ev)

    # ---- drawing tools
    def pid_at(self, sp):
        x, y, pid = self.snap_world(sp)
        if pid is None:
            pid = self.sk.add_point(x, y)
        return pid

    # ---- measuring
    def _meas_closed(self):
        self._meas = None
        self.dim_sel = []
        tc = getattr(self.host, "tool_changed", None)
        if tc:
            tc("select")
        else:
            self.set_tool("select")

    def _meas_hl(self):
        if getattr(self, "_meas", None) is not None and not self._meas.items:
            self.dim_sel = []
        self.update()

    def _measure_click(self, sp):
        sk = self.sk
        pid = self.hit_point(sp)
        it = None
        if pid is not None:
            x, y = sk.xy(pid)
            it = MEAS.item_vertex((x, y, 0.0), "Punkt")
            key = ("p", pid)
        else:
            eid = self.hit_entity(sp)
            if eid is None:
                return
            e = sk.ent(eid)
            wx, wy = self.s2w(sp)
            if e["t"] == "line":
                shape = MEAS.edge_from_points([sk.xy(e["p1"]), sk.xy(e["p2"])])
                name = "Linie"
            elif e["t"] == "circle":
                cx, cy = sk.xy(e["c"])
                shape = MEAS.circle_edge(cx, cy, sk.radius(e))
                name = "Kreis"
            else:
                mx, my, _a1, _a2, _r = S.arc_mid(sk, e)
                shape = MEAS.arc_edge(sk.xy(e["p1"]), (mx, my), sk.xy(e["p2"]))
                name = "Bogen"
            it = MEAS.item_edge(shape, (wx, wy, 0.0), name)
            key = ("e", eid)
        chain_mode = bool(QApplication.keyboardModifiers() & Qt.ControlModifier)
        if not chain_mode and len(self._meas.items) >= 2:
            self.dim_sel = []
        self.dim_sel.append(key)
        self._meas.add(it, chain_mode)
        self.update()

    def click_tool(self, sp):
        if self.tool == "measure":
            if getattr(self, "_meas", None) is not None:
                self._measure_click(sp)
            return
        t = self.tool
        if t == "line":
            x, y, pid = self.snap_world(sp)
            if self.last is None:
                self.last = pid if pid is not None else self.sk.add_point(x, y)
                self.chain0 = self.last
                return
            hv = None
            if pid is None:
                x, y, hv = self.infer_hv(x, y)
                pid = self.sk.add_point(x, y)
            if pid == self.last:
                return
            eid = self.sk.add_line(self.last, pid, cons=self.cons_mode)
            if hv:
                self.sk.add_cons(hv, e=[eid])
            self.last = None if pid == self.chain0 else pid
            if self.last is None:
                self.chain0 = None
            self.resolve()
        elif t == "rect":
            if not self.tmp:
                self.tmp = [self.pid_at(sp)]
                return
            p1 = self.tmp[0]
            p3 = self.pid_at(sp)
            x1, y1 = self.sk.xy(p1)
            x3, y3 = self.sk.xy(p3)
            if abs(x3 - x1) < 1e-9 or abs(y3 - y1) < 1e-9:
                return
            p2 = self.sk.add_point(x3, y1)
            p4 = self.sk.add_point(x1, y3)
            a = self.sk.add_line(p1, p2, cons=self.cons_mode)
            b = self.sk.add_line(p2, p3, cons=self.cons_mode)
            c = self.sk.add_line(p3, p4, cons=self.cons_mode)
            dd = self.sk.add_line(p4, p1, cons=self.cons_mode)
            self.sk.add_cons("horizontal", e=[a])
            self.sk.add_cons("vertical", e=[b])
            self.sk.add_cons("horizontal", e=[c])
            self.sk.add_cons("vertical", e=[dd])
            self.tmp = []
            self.resolve()
        elif t == "circle":
            if not self.tmp:
                self.tmp = [self.pid_at(sp)]
                return
            cx, cy = self.sk.xy(self.tmp[0])
            x, y, _ = self.snap_world(sp)
            r = math.hypot(x - cx, y - cy)
            if r > 1e-6:
                self.sk.add_circle(self.tmp[0], r, cons=self.cons_mode)
            self.tmp = []
            self.resolve()
        elif t == "arc":
            if len(self.tmp) < 2:
                self.tmp.append(self.pid_at(sp))
                return
            c, p1 = self.tmp
            cx, cy = self.sk.xy(c)
            x1, y1 = self.sk.xy(p1)
            r = math.hypot(x1 - cx, y1 - cy)
            x, y, pid = self.snap_world(sp)
            if pid is None:
                a = math.atan2(y - cy, x - cx)
                pid = self.sk.add_point(cx + r * math.cos(a), cy + r * math.sin(a))
            if pid != p1 and r > 1e-6:
                self.sk.add_arc(c, p1, pid, cons=self.cons_mode)
            self.tmp = []
            self.resolve()
        elif t == "point":
            x, y, pid = self.snap_world(sp)
            if pid is None:
                self.sk.add_point(x, y)
                # keep the point alive: fix-free marker entity is not needed,
                # points are kept while referenced by a dimension; add helper circle-free anchor
                self.d.setdefault("free", []).append(self.d["next"] - 1)
            self.update()
        elif t == "dim":
            self.click_dim(sp)
        elif t == "trim":
            eid = self.hit_entity(sp)
            if eid is not None:
                S.trim_entity(self.sk, eid, self.s2w(sp))
                self.resolve()
        elif t == "extend":
            eid = self.hit_entity(sp)
            if eid is not None:
                backup = copy.deepcopy(self.d)
                try:
                    S.extend_entity(self.sk, eid, self.s2w(sp))
                    if not self.resolve():
                        raise S.SketchError("Skizze nach dem Dehnen nicht lösbar")
                except S.SketchError as e:
                    self._restore(backup)
                    self.resolve()
                    self.status.emit("Dehnen: %s" % e)
        elif t == "offset":
            if not self.tmp:
                eid = self.hit_entity(sp)
                if eid is None or self.sk.ent(eid).get("ref"):
                    return
                chain = S.chain_of(self.sk, eid)
                self.tmp = [chain]
                self.sel = [("e", i) for i in chain]
                self.status.emit("Versatz: zur Seite klicken, auf die versetzt werden soll")
                return
            chain = self.tmp[0]
            side = self.s2w(sp)
            # proposed distance = distance of the click from the chain
            dd = min(self._dist_to(self.sk.ent(i), side) for i in chain)
            txt, ok = self.ask_dim("Versatz", "%g" % round(dd, 1), anchor=sp)
            self.tmp = []
            if not ok or not txt.strip():
                self.sel = []
                return
            backup = copy.deepcopy(self.d)
            try:
                dist = float(self.host.evaluate(txt, self.host.env()))
                new = S.offset_entities(self.sk, chain, abs(dist), side)
                if not self.resolve():
                    raise S.SketchError("nicht lösbar")
                self.sel = [("e", i) for i in new]
            except Exception as e:
                self._restore(backup)
                self.resolve()
                QMessageBox.warning(self, "Versatz", str(e))
        elif t == "mirror":
            # Inventor Spiegeln: geometry (selected before or Ctrl+click), then the axis line
            src = [x[1] for x in self.sel if x[0] == "e"]
            eid = self.hit_entity(sp)
            if eid is None:
                return
            mods = QApplication.keyboardModifiers()
            is_axis = self.sk.ent(eid)["t"] == "line" and (
                bool(mods & Qt.ShiftModifier) or (src and eid not in src and not (mods & Qt.ControlModifier)))
            if not is_axis:
                if ("e", eid) in self.sel:
                    self.sel.remove(("e", eid))
                else:
                    self.sel.append(("e", eid))
                self.status.emit("Spiegeln: %d Element(e) gewählt - jetzt die Spiegelachse (Linie) anklicken" %
                                 len([x for x in self.sel if x[0] == "e"]))
                return
            src = [i for i in src if i != eid]
            if not src:
                return
            backup = copy.deepcopy(self.d)
            try:
                new = S.mirror_entities(self.sk, src, eid)
                if not self.resolve():
                    raise S.SketchError("nicht lösbar")
                self.sel = [("e", i) for i in src + new]
            except Exception as e:
                self._restore(backup)
                self.resolve()
                QMessageBox.warning(self, "Spiegeln", str(e))
        elif t == "fillet":
            pid = self.hit_point(sp)
            if pid is None or len(S.corner_lines(self.sk, pid)) != 2:
                return
            txt, ok = QInputDialog.getText(self, "Rundung", "Radius in mm - Zahl oder Ausdruck:", text="5")
            if not ok or not txt.strip():
                return
            backup = copy.deepcopy(self.d)
            try:
                r = self.host.evaluate(txt, self.host.env())
                aid = S.fillet_corner(self.sk, pid, r)
                name = self.host.new_param(txt.strip())
                mx, my = S.arc_mid(self.sk, self.sk.ent(aid))[:2]
                cx, cy = self.sk.xy(self.sk.ent(aid)["c"])
                self.sk.add_cons("rad", e=[aid], val=name, pos=[cx + (mx - cx) * 2.2, cy + (my - cy) * 2.2])
                if not self.resolve():
                    raise S.SketchError("nicht lösbar")
            except Exception as e:
                self._restore(backup)
                self.resolve()
                QMessageBox.warning(self, "Rundung", str(e))
        elif t == "poly":
            if not self.tmp:
                self.tmp = [self.pid_at(sp)]
                return
            x, y, _ = self.snap_world(sp)
            n, ok = QInputDialog.getInt(self, "Vieleck", "Anzahl Ecken:", 6, 3, 60)
            if ok:
                S.add_polygon(self.sk, self.tmp[0], (x, y), n, cons=self.cons_mode)
            self.tmp = []
            self.resolve()
        elif t == "slot":
            if len(self.tmp) < 2:
                pid = self.pid_at(sp)
                if not self.tmp or pid != self.tmp[0]:
                    self.tmp.append(pid)
                return
            (x1, y1), (x2, y2) = self.sk.xy(self.tmp[0]), self.sk.xy(self.tmp[1])
            x, y = self.s2w(sp)
            L = math.hypot(x2 - x1, y2 - y1) or 1e-9
            h = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / L
            if self.grid_snap:
                st = self.grid_major() / 10.0
                h = max(st, round(h / st) * st)
            try:
                S.add_slot(self.sk, self.tmp[0], self.tmp[1], h, cons=self.cons_mode)
            except S.SketchError:
                pass
            self.tmp = []
            self.resolve()

    def click_dim(self, sp):
        pid = self.hit_point(sp)
        eid = self.hit_entity(sp) if pid is None else None
        hit = ("p", pid) if pid is not None else (("e", eid) if eid is not None else None)
        first_curve = (self.dim_sel and self.dim_sel[0][0] == "e"
                       and self.sk.ent(self.dim_sel[0][1])["t"] != "line")
        if hit and len(self.dim_sel) < 2 and not first_curve and hit not in self.dim_sel:
            if not self.dim_sel:
                self.dim_sel = [hit]
                return
            a = self.dim_sel[0]
            ok = (a[0] == "p" and hit[0] == "p") or \
                 (a[0] == "p" and hit[0] == "e" and self.sk.ent(hit[1])["t"] == "line") or \
                 (a[0] == "e" and hit[0] == "p") or \
                 (a[0] == "e" and hit[0] == "e" and self.sk.ent(hit[1])["t"] == "line")
            if ok:
                self.dim_sel.append(hit)
                return
        if not self.dim_sel:
            return
        self.create_dim(list(self.dim_sel), self.s2w(sp))
        self.dim_sel = []

    def create_dim(self, sel, pos):
        sk = self.sk
        kw = {"pos": [pos[0], pos[1]]}
        kinds = [s[0] for s in sel]
        if len(sel) == 1 and kinds[0] == "p":
            if sel[0][1] == 0:
                return
            sel = [("p", 0), sel[0]]
            kinds = ["p", "p"]
        t, ps, es = None, [], []
        if kinds == ["e"]:
            e = sk.ent(sel[0][1])
            if e["t"] == "circle":
                t, es = "dia", [e["id"]]
            elif e["t"] == "arc":
                t, es = "rad", [e["id"]]
            else:
                sel = [("p", e["p1"]), ("p", e["p2"])]
                kinds = ["p", "p"]
                line_id = e["id"]
        if kinds == ["p", "p"]:
            a, b = sel[0][1], sel[1][1]
            (x1, y1), (x2, y2) = sk.xy(a), sk.xy(b)
            inx = min(x1, x2) <= pos[0] <= max(x1, x2)
            iny = min(y1, y2) <= pos[1] <= max(y1, y2)
            if abs(x2 - x1) < 1e-9:
                t = "vdist"
            elif abs(y2 - y1) < 1e-9:
                t = "hdist"
            elif inx and not iny:
                t = "hdist"
            elif iny and not inx:
                t = "vdist"
            else:
                t = "dist"
            ps = [a, b]
            if t == "hdist":
                kw["sign"] = 1 if x2 >= x1 else -1
            elif t == "vdist":
                kw["sign"] = 1 if y2 >= y1 else -1
        elif kinds == ["e", "e"]:
            e1, e2 = sk.ent(sel[0][1]), sk.ent(sel[1][1])
            (x1, y1), (x2, y2) = sk.xy(e1["p1"]), sk.xy(e1["p2"])
            (x3, y3), (x4, y4) = sk.xy(e2["p1"]), sk.xy(e2["p2"])
            u = math.atan2(y2 - y1, x2 - x1)
            v = math.atan2(y4 - y3, x4 - x3)
            dif = abs(math.sin(u - v))
            if dif < math.sin(math.radians(1.0)):
                # parallel lines (Inventor): distance in mm between the two lines, not an angle.
                # Stored as point-line distance: endpoint of the 2nd line (the one whose foot
                # lies on the 1st line, else the nearer one) to the 1st line.
                L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1e-12

                def score(q):
                    qx, qy = sk.xy(q)
                    tt = ((qx - x1) * (x2 - x1) + (qy - y1) * (y2 - y1)) / L2
                    outside = max(0.0, -tt, tt - 1.0)
                    return (outside, math.hypot(qx - pos[0], qy - pos[1]))
                p = min((e2["p1"], e2["p2"]), key=score)
                px, py = sk.xy(p)
                t, ps, es = "pldist", [p], [e1["id"]]
                kw["sign"] = 1 if ((x2 - x1) * (y1 - py) - (x1 - px) * (y2 - y1)) >= 0 else -1
                kw["ll"] = e2["id"]          # remembered: dimension was made line to line
            else:
                t, es = "angle", [sel[0][1], sel[1][1]]
                kw["sign"] = 1 if sk._line_angle(es[0], es[1]) >= 0 else -1
        elif sorted(kinds) == ["e", "p"]:
            p = [s[1] for s in sel if s[0] == "p"][0]
            e = [s[1] for s in sel if s[0] == "e"][0]
            t, ps, es = "pldist", [p], [e]
            en = sk.ent(e)
            px, py = sk.xy(p)
            (x1, y1), (x2, y2) = sk.xy(en["p1"]), sk.xy(en["p2"])
            kw["sign"] = 1 if ((x2 - x1) * (y1 - py) - (x1 - px) * (y2 - y1)) >= 0 else -1
        if t is None:
            return
        c = sk.add_cons(t, p=ps, e=es, val="0", **kw)
        cur = sk.measure(c)
        self.update()
        txt, ok = self.ask_dim("Bemaßung - Zahl oder Ausdruck (mm / Grad)", fmt(cur), self.w2s(*pos),
                               exclude=len(self.d["cons"]) - 1)
        if not ok or not txt.strip():
            self.d["cons"].remove(c)
            return
        try:
            self.host.evaluate(txt, self.host.env())
        except Exception as e:
            self.d["cons"].remove(c)
            QMessageBox.warning(self, "Bemaßung", "Ausdruck ungültig:\n%s" % e)
            return
        name = self.host.new_param(txt.strip())
        c["val"] = name
        backup = copy.deepcopy(self.d)
        if S.overconstrained(self.d, self.host.env(), self.host.evaluate):
            r = QMessageBox.question(
                self, "Überbestimmt",
                "Dieses Maß würde die Skizze überbestimmen.\nAls getriebenes Maß (Referenz, in Klammern) einfügen?")
            self.host.del_param(name)
            if r == QMessageBox.Yes:
                c["driven"] = True
                c["val"] = ""
            else:
                self.d["cons"].remove(c)
            self.resolve()
            return
        if not self.resolve():
            self._restore(backup)
            self.d["cons"] = [k for k in self.d["cons"] if k.get("val") != name]
            self.host.del_param(name)
            self.resolve()
            QMessageBox.warning(self, "Bemaßung", "Mit diesem Wert ist die Skizze nicht lösbar.")

    def edit_dim(self, idx):
        c = self.d["cons"][idx]
        if c.get("driven"):
            return
        name = c["val"]
        old = self.host.param_expr(name)
        lab = [r for r, i in self.labels if i == idx]
        txt, ok = self.ask_dim("Maß ändern (%s)" % name, old, lab[0].center() if lab else None, exclude=idx)
        if not ok or not txt.strip():
            return
        backup = copy.deepcopy(self.d)
        try:
            self.host.evaluate(txt, self.host.env())
            self.host.set_param(name, txt.strip())
            if not self.resolve():
                raise ValueError("nicht lösbar")
        except Exception as e:
            self.host.set_param(name, old)
            self._restore(backup)
            self.resolve()
            QMessageBox.warning(self, "Maß ändern", "Wert nicht möglich:\n%s" % e)

    # ---- constraints from selection
    def _dist_to(self, e, p):
        if e["t"] == "line":
            (x1, y1), (x2, y2) = self.sk.xy(e["p1"]), self.sk.xy(e["p2"])
            dx, dy = x2 - x1, y2 - y1
            L2 = dx * dx + dy * dy or 1e-18
            t = max(0, min(1, ((p[0] - x1) * dx + (p[1] - y1) * dy) / L2))
            return math.hypot(p[0] - (x1 + t * dx), p[1] - (y1 + t * dy))
        cx, cy = self.sk.xy(e["c"])
        return abs(math.hypot(p[0] - cx, p[1] - cy) - self.sk.radius(e))

    # ---- undo / redo inside the sketch (Strg+Z / Strg+Y)
    def _state(self):
        return json.dumps({k: self.d.get(k) for k in ("pts", "ents", "cons", "next", "free")})

    def begin(self):
        self._pre = self._state()

    def commit(self):
        pre = getattr(self, "_pre", None)
        self._pre = None
        if pre is not None and pre != self._state():
            self.undo_stack.append(pre)
            del self.undo_stack[:-100]
            self.redo_stack.clear()

    def _set_state(self, st):
        d = json.loads(st)
        for k in ("pts", "ents", "cons", "next"):
            self.d[k] = d[k]
        if d.get("free") is not None:
            self.d["free"] = d["free"]
        else:
            self.d.pop("free", None)
        self.sel = []
        self.tmp = []
        self.last = self.chain0 = None
        self.resolve()

    def undo(self):
        if self.undo_stack:
            self.redo_stack.append(self._state())
            self._set_state(self.undo_stack.pop())

    def redo(self):
        if self.redo_stack:
            self.undo_stack.append(self._state())
            self._set_state(self.redo_stack.pop())

    # ---- patterns (Inventor Muster in der Skizze)
    def pattern(self, kind):
        ents = [s[1] for s in self.sel if s[0] == "e" and not self.sk.ent(s[1]).get("ref")]
        pts = [s[1] for s in self.sel if s[0] == "p"]
        if not ents:
            QMessageBox.information(self, "Anordnung", "Erst die Geometrie wählen (Strg+Klick für mehrere), "
                                    "dann Anordnung.\nRunde Anordnung: zusätzlich einen Punkt als Mittelpunkt wählen "
                                    "(sonst Ursprung).")
            return
        dlg = PatternDialog(self, kind, self.sk.xy(pts[0]) if pts else (0.0, 0.0), self.host)
        if dlg.exec() != QDialog.Accepted:
            return
        self.begin()
        backup = copy.deepcopy(self.d)
        try:
            v = dlg.values()
            if kind == "rect":
                new = S.pattern_rect(self.sk, ents, v["n1"], v["d1"], v["n2"], v["d2"], v["ang"])
            else:
                new = S.pattern_circ(self.sk, ents, (v["cx"], v["cy"]), v["n"], v["tot"])
            if not self.resolve():
                raise S.SketchError("nicht lösbar")
            self.sel = [("e", i) for i in ents + new]
        except Exception as e:
            self._restore(backup)
            self.resolve()
            QMessageBox.warning(self, "Anordnung", str(e))
        self.commit()
        self.update()

    def apply_cons(self, kind):
        sk = self.sk
        pts = [s[1] for s in self.sel if s[0] == "p"]
        ents = [sk.ent(s[1]) for s in self.sel if s[0] == "e"]
        lines = [e for e in ents if e["t"] == "line"]
        curves = [e for e in ents if e["t"] != "line"]
        n0 = len(self.d["cons"])
        if kind == "coincident":
            if len(pts) == 2:
                sk.add_cons("coincident", p=pts)
            elif len(pts) == 1 and len(ents) == 1:
                sk.add_cons("on", p=pts, e=[ents[0]["id"]])
        elif kind in ("horizontal", "vertical"):
            if lines:
                for l in lines:
                    sk.add_cons(kind, e=[l["id"]])
            elif len(pts) == 2:
                sk.add_cons(kind, p=pts)
        elif kind in ("parallel", "perpendicular"):
            if len(lines) == 2:
                sk.add_cons(kind, e=[lines[0]["id"], lines[1]["id"]])
        elif kind == "equal":
            if len(lines) == 2 and not curves:
                sk.add_cons("equal", e=[lines[0]["id"], lines[1]["id"]])
            elif len(curves) == 2 and not lines:
                sk.add_cons("equal", e=[curves[0]["id"], curves[1]["id"]])
        elif kind == "tangent":
            if len(lines) == 1 and len(curves) == 1:
                sk.add_cons("tangent", e=[lines[0]["id"], curves[0]["id"]])
            elif len(curves) == 2:
                (ax, ay), (bx, by) = sk.xy(curves[0]["c"]), sk.xy(curves[1]["c"])
                dcc = math.hypot(bx - ax, by - ay)
                inner = dcc < max(sk.radius(curves[0]), sk.radius(curves[1]))
                sk.add_cons("tangent", e=[curves[0]["id"], curves[1]["id"]], inner=inner)
        elif kind == "midpoint":
            if len(pts) == 1 and len(lines) == 1:
                sk.add_cons("midpoint", p=pts, e=[lines[0]["id"]])
        elif kind == "concentric":
            if len(curves) == 2:
                sk.add_cons("concentric", e=[curves[0]["id"], curves[1]["id"]])
        elif kind == "collinear":
            if len(lines) == 2:
                sk.add_cons("collinear", e=[lines[0]["id"], lines[1]["id"]])
        elif kind == "symmetric":
            # Inventor: two elements, then the symmetry line (the last selected line)
            ax = [sk.ent(s[1]) for s in self.sel if s[0] == "e" and sk.ent(s[1])["t"] == "line"]
            if ax:
                axis = ax[-1]
                others = [l for l in lines if l["id"] != axis["id"]]
                if len(pts) == 2:
                    sk.add_cons("symmetric", p=pts, e=[axis["id"]])
                elif len(others) == 2:
                    a, b = others
                    # pair the end points that are mirror images of each other (nearest after reflection)
                    A, B = sk.xy(axis["p1"]), sk.xy(axis["p2"])
                    r1 = S._reflect(sk.xy(a["p1"]), A, B)
                    d1 = math.hypot(r1[0] - sk.xy(b["p1"])[0], r1[1] - sk.xy(b["p1"])[1])
                    d2 = math.hypot(r1[0] - sk.xy(b["p2"])[0], r1[1] - sk.xy(b["p2"])[1])
                    q1, q2 = (b["p1"], b["p2"]) if d1 <= d2 else (b["p2"], b["p1"])
                    sk.add_cons("symmetric", p=[a["p1"], q1], e=[axis["id"]])
                    sk.add_cons("symmetric", p=[a["p2"], q2], e=[axis["id"]])
                elif len(curves) == 2:
                    sk.add_cons("symmetric", p=[curves[0]["c"], curves[1]["c"]], e=[axis["id"]])
                    sk.add_cons("equal", e=[curves[0]["id"], curves[1]["id"]])
        elif kind == "fix":
            allp = list(pts)
            for e in ents:
                allp += [e[k] for k in ("p1", "p2", "c") if k in e]
            for p in allp:
                x, y = sk.xy(p)
                sk.add_cons("fix", p=[p], x=x, y=y)
        if len(self.d["cons"]) == n0:
            QMessageBox.information(self, "Abhängigkeit",
                                    "Auswahl passt nicht.\nBenötigt: %s" %
                                    dict((c[0], c[2]) for c in CONS_BTN)[kind])
            return
        backup_cons = self.d["cons"][:n0]
        snapshot = copy.deepcopy(self.d)
        if not self.resolve():
            self._restore(snapshot)
            self.d["cons"] = self.d["cons"][:n0]
            self.resolve()
            QMessageBox.warning(self, "Abhängigkeit", "Abhängigkeit widerspricht den vorhandenen - nicht eingefügt.")

    def toggle_construction(self):
        ch = False
        for s in self.sel:
            if s[0] == "e":
                e = self.sk.ent(s[1])
                if not e.get("ref"):
                    e["cons"] = not e.get("cons")
                    ch = True
        if not ch:
            self.cons_mode = not self.cons_mode
        self.update()
        return self.cons_mode

    def delete_selection(self):
        cons = [self.d["cons"][s[1]] for s in self.sel if s[0] == "c" and s[1] < len(self.d["cons"])]
        for c in cons:
            if c in self.d["cons"]:
                self.d["cons"].remove(c)
                if c["t"] in S.DIM_TYPES and c.get("val"):
                    self.host.del_param(c["val"])
        for s in self.sel:
            if s[0] == "e":
                try:
                    if not self.sk.ent(s[1]).get("ref"):
                        self._del_dims_of(e=s[1])
                        self.sk.delete_entity(s[1])
                except S.SketchError:
                    pass
        for s in self.sel:
            if s[0] == "p":
                try:
                    if not self.sk.pt(s[1]).get("ref"):
                        self._del_dims_of(p=s[1])
                        self.sk.delete_point(s[1])
                except S.SketchError:
                    pass
        self.sel = []
        self.resolve()

    def _del_dims_of(self, e=None, p=None):
        for c in self.d["cons"]:
            if c["t"] in S.DIM_TYPES and c.get("val") and \
                    ((e is not None and e in c.get("e", [])) or (p is not None and p in c.get("p", []))):
                self.host.del_param(c["val"])

    # ---- painting
    def paintEvent(self, _ev):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.Antialiasing)
        qp.fillRect(self.rect(), C_BG)
        self._grid(qp)
        sk = self.sk
        selp = {s[1] for s in self.sel if s[0] == "p"}
        sele = {s[1] for s in self.sel if s[0] == "e"}
        selc = {s[1] for s in self.sel if s[0] == "c"}
        base = C_FULL if (self.ok and self.dof == 0) else C_GEO
        for e in self.d["ents"]:
            if e["id"] in sele or ("e", e["id"]) in self.dim_sel:
                pen = QPen(C_SEL, 2.6)
            elif e.get("ref"):
                pen = QPen(C_REF, 1.4)
            elif e.get("cons"):
                pen = QPen(C_CONS, 1.3, Qt.DashLine)
            else:
                pen = QPen(base if self.ok else C_AXX, 2.0)
            qp.setPen(pen)
            pts = [self.w2s(x, y) for x, y in S.sample_entity(sk, e, 96)]
            qp.drawPolyline(QPolygonF(pts))
        for p in self.d["pts"]:
            q = self.w2s(p["x"], p["y"])
            if p["id"] in selp or ("p", p["id"]) in self.dim_sel:
                qp.setPen(QPen(C_SEL, 2))
                qp.setBrush(C_SEL)
                qp.drawEllipse(q, 4.5, 4.5)
            else:
                col = C_REF if p.get("ref") else base
                qp.setPen(QPen(col, 1))
                qp.setBrush(col if (p.get("ref") or p.get("fix")) else C_BG)
                qp.drawRect(QRectF(q.x() - 2.5, q.y() - 2.5, 5, 5))
        self.labels = []
        self._glyphs(qp, selc)
        for i, c in enumerate(self.d["cons"]):
            if c["t"] in S.DIM_TYPES:
                try:
                    self._dim(qp, i, c, i in selc)
                except Exception:
                    pass
        self._rubber(qp)
        if self.snap_pid is not None and self.tool != "select":
            x, y = sk.xy(self.snap_pid)
            q = self.w2s(x, y)
            qp.setPen(QPen(C_SEL, 2))
            qp.setBrush(Qt.NoBrush)
            qp.drawEllipse(q, 8, 8)
        qp.setPen(C_TXT)
        qp.setFont(QFont("Segoe UI", 9))
        if self.cons_mode:
            qp.drawText(10, 20, "Konstruktionslinien-Modus EIN")
        qp.end()

    def _grid(self, qp):
        g = self.grid_major()
        x0, y1 = self.s2w(QPointF(0, 0))
        x1, y0 = self.s2w(QPointF(self.width(), self.height()))
        for step, col in ((g / 5.0, C_GRID), (g, C_GRID2)):
            if step * self.scale < 7:
                continue
            qp.setPen(QPen(col, 1))
            x = math.floor(x0 / step) * step
            while x <= x1:
                sx = self.w2s(x, 0).x()
                qp.drawLine(QPointF(sx, 0), QPointF(sx, self.height()))
                x += step
            y = math.floor(y0 / step) * step
            while y <= y1:
                sy = self.w2s(0, y).y()
                qp.drawLine(QPointF(0, sy), QPointF(self.width(), sy))
                y += step
        o = self.w2s(0, 0)
        qp.setPen(QPen(C_AXX, 1.2))
        qp.drawLine(QPointF(o.x(), o.y()), QPointF(self.width(), o.y()))
        qp.setPen(QPen(C_AXY, 1.2))
        qp.drawLine(QPointF(o.x(), o.y()), QPointF(o.x(), 0))

    def _glyphs(self, qp, selc):
        if not getattr(self, "show_glyphs", True):
            return
        sk = self.sk
        used = {}
        f = QFont("Segoe UI", 8, QFont.Bold)
        qp.setFont(f)
        for i, c in enumerate(self.d["cons"]):
            t = c["t"]
            if t in S.DIM_TYPES or t == "coincident":
                continue
            try:
                if c.get("e"):
                    e = sk.ent(c["e"][0])
                    if e["t"] == "line":
                        (x1, y1), (x2, y2) = sk.xy(e["p1"]), sk.xy(e["p2"])
                        ax, ay = (x1 + x2) / 2, (y1 + y2) / 2
                    else:
                        cx, cy = sk.xy(e["c"])
                        r = sk.radius(e)
                        if e["t"] == "arc":
                            ax, ay = S.arc_mid(sk, e)[:2]
                        else:
                            ax, ay = cx + r * 0.7071, cy + r * 0.7071
                    key = ("e", e["id"])
                else:
                    ax, ay = sk.xy(c["p"][0])
                    key = ("p", c["p"][0])
            except S.SketchError:
                continue
            n = used.get(key, 0)
            used[key] = n + 1
            q = self.w2s(ax, ay)
            r = QRectF(q.x() + 8 + n * 17, q.y() - 22, 15, 15)
            qp.setPen(QPen(C_SEL if i in selc else C_GLF, 1))
            qp.setBrush(C_GLB)
            qp.drawRoundedRect(r, 3, 3)
            qp.setPen(C_SEL if i in selc else C_FULL)
            qp.drawText(r, Qt.AlignCenter, S.CONS_LABEL.get(t, "?"))
            self.labels.append((r, i))

    def _arrow(self, qp, tip, ang):
        L, W = 9.0, 3.0
        ca, sa = math.cos(ang), math.sin(ang)
        b = QPointF(tip.x() - L * ca, tip.y() - L * sa)
        qp.drawPolygon(QPolygonF([tip, QPointF(b.x() - sa * W, b.y() + ca * W),
                                  QPointF(b.x() + sa * W, b.y() - ca * W)]))

    def _label(self, qp, pos, text, idx, sel):
        f = QFont("Segoe UI", 10)
        qp.setFont(f)
        fm = QFontMetricsF(f)
        w, h = fm.horizontalAdvance(text) + 8, fm.height() + 2
        r = QRectF(pos.x() - w / 2, pos.y() - h / 2, w, h)
        qp.setPen(Qt.NoPen)
        qp.setBrush(C_BG)
        qp.drawRect(r)
        qp.setPen(C_SEL if sel else (C_DRV if self.d["cons"][idx].get("driven") else C_DIM))
        qp.drawText(r, Qt.AlignCenter, text)
        self.labels.append((r, idx))

    def _dim_text(self, c):
        v = self.sk.measure(c)
        s = fmt(v)
        t = c["t"]
        if t == "dia":
            s = "Ø" + s
        elif t == "rad":
            s = "R" + s
        elif t == "angle":
            s += "°"
        if c.get("driven"):
            return "(" + s + ")"
        ex = self.host.param_expr(c.get("val", ""))
        try:
            float(str(ex).replace(",", "."))
        except Exception:
            s = "fx: " + s
        return s

    def _dim(self, qp, idx, c, sel):
        sk = self.sk
        col = C_SEL if sel else (C_DRV if c.get("driven") else C_DIM)
        qp.setPen(QPen(col, 1.1))
        qp.setBrush(col)
        t = c["t"]
        pos = c.get("pos") or [0, 0]
        text = self._dim_text(c)
        W = self.w2s
        if t == "pldist" and c.get("ll") is not None and any(e["id"] == c["ll"] for e in self.d["ents"]):
            # line to line distance (parallel lines): dimension line through the placement point,
            # extension lines only where the foot lies beside a line
            def foot(q, eid):
                e = sk.ent(eid)
                (x1, y1), (x2, y2) = sk.xy(e["p1"]), sk.xy(e["p2"])
                L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1e-12
                tt = ((q[0] - x1) * (x2 - x1) + (q[1] - y1) * (y2 - y1)) / L2
                F = (x1 + tt * (x2 - x1), y1 + tt * (y2 - y1))
                near = (x1, y1) if tt < 0 else ((x2, y2) if tt > 1 else None)
                return F, near
            A, na = foot(pos, c["ll"])
            B, nb = foot(A, c["e"][0])
            a, b = W(*A), W(*B)
            for F, nr in ((A, na), (B, nb)):
                if nr is not None:
                    qp.drawLine(W(*nr), W(*F))
            qp.drawLine(a, b)
            ang = math.atan2(b.y() - a.y(), b.x() - a.x())
            self._arrow(qp, b, ang)
            self._arrow(qp, a, ang + math.pi)
            self._label(qp, QPointF((a.x() + b.x()) / 2, (a.y() + b.y()) / 2), text, idx, sel)
        elif t in ("dist", "hdist", "vdist", "len", "pldist"):
            if t == "len":
                e = sk.ent(c["e"][0])
                P1, P2 = sk.xy(e["p1"]), sk.xy(e["p2"])
            elif t == "pldist":
                P1 = sk.xy(c["p"][0])
                e = sk.ent(c["e"][0])
                (x1, y1), (x2, y2) = sk.xy(e["p1"]), sk.xy(e["p2"])
                L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1e-12
                tt = ((P1[0] - x1) * (x2 - x1) + (P1[1] - y1) * (y2 - y1)) / L2
                P2 = (x1 + tt * (x2 - x1), y1 + tt * (y2 - y1))
            else:
                P1, P2 = sk.xy(c["p"][0]), sk.xy(c["p"][1])
            if t == "hdist":
                A, B = (P1[0], pos[1]), (P2[0], pos[1])
            elif t == "vdist":
                A, B = (pos[0], P1[1]), (pos[0], P2[1])
            else:
                dx, dy = P2[0] - P1[0], P2[1] - P1[1]
                L = math.hypot(dx, dy) or 1e-12
                nx, ny = -dy / L, dx / L
                off = (pos[0] - P1[0]) * nx + (pos[1] - P1[1]) * ny
                A, B = (P1[0] + nx * off, P1[1] + ny * off), (P2[0] + nx * off, P2[1] + ny * off)
            a, b = W(*A), W(*B)
            qp.drawLine(W(*P1), a)
            qp.drawLine(W(*P2), b)
            qp.drawLine(a, b)
            ang = math.atan2(b.y() - a.y(), b.x() - a.x())
            self._arrow(qp, b, ang)
            self._arrow(qp, a, ang + math.pi)
            self._label(qp, QPointF((a.x() + b.x()) / 2, (a.y() + b.y()) / 2), text, idx, sel)
        elif t in ("dia", "rad"):
            e = sk.ent(c["e"][0])
            C = sk.xy(e["c"])
            r = sk.radius(e)
            dx, dy = pos[0] - C[0], pos[1] - C[1]
            L = math.hypot(dx, dy)
            ux, uy = (dx / L, dy / L) if L > 1e-9 else (0.7071, 0.7071)
            p_on = W(C[0] + ux * r, C[1] + uy * r)
            start = W(C[0] - ux * r, C[1] - uy * r) if t == "dia" else W(*C)
            end = W(*pos)
            qp.drawLine(start, end if L > r else p_on)
            ang = math.atan2(p_on.y() - start.y(), p_on.x() - start.x())
            self._arrow(qp, p_on, ang if L > r else ang)
            if t == "dia":
                self._arrow(qp, start, ang + math.pi)
            self._label(qp, end, text, idx, sel)
        elif t == "angle":
            e1, e2 = sk.ent(c["e"][0]), sk.ent(c["e"][1])
            (x1, y1), (x2, y2) = sk.xy(e1["p1"]), sk.xy(e1["p2"])
            (x3, y3), (x4, y4) = sk.xy(e2["p1"]), sk.xy(e2["p2"])
            den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
            end = W(*pos)
            if abs(den) > 1e-9:
                ix = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
                iy = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
                R = max(math.hypot(pos[0] - ix, pos[1] - iy), 1e-6)

                def far(xa, ya, xb, yb):
                    da, db = math.hypot(xa - ix, ya - iy), math.hypot(xb - ix, yb - iy)
                    fx, fy = (xa, ya) if da > db else (xb, yb)
                    return math.atan2(fy - iy, fx - ix)
                a1, a2 = far(x1, y1, x2, y2), far(x3, y3, x4, y4)
                dlt = S._wrap(a2 - a1)
                n = 24
                poly = [W(ix + R * math.cos(a1 + dlt * k / n), iy + R * math.sin(a1 + dlt * k / n))
                        for k in range(n + 1)]
                qp.setBrush(Qt.NoBrush)
                qp.drawPolyline(QPolygonF(poly))
                qp.setBrush(col)
                mid = poly[n // 2]
                end = mid
            self._label(qp, end, text, idx, sel)

    def _rubber(self, qp):
        qp.setPen(QPen(C_SEL, 1.2, Qt.DashLine))
        qp.setBrush(Qt.NoBrush)
        m = self.w2s(*self.mouse_w)
        t = self.tool
        if t == "line" and self.last is not None:
            qp.drawLine(self.w2s(*self.sk.xy(self.last)), m)
            lx, ly = self.sk.xy(self.last)
            L = math.hypot(self.mouse_w[0] - lx, self.mouse_w[1] - ly)
            qp.setPen(C_TXT)
            qp.drawText(m + QPointF(12, -8), fmt(L))
        elif t == "rect" and self.tmp:
            a = self.w2s(*self.sk.xy(self.tmp[0]))
            qp.drawRect(QRectF(a, m).normalized())
            x1, y1 = self.sk.xy(self.tmp[0])
            qp.setPen(C_TXT)
            qp.drawText(m + QPointF(12, -8), "%s x %s" % (fmt(abs(self.mouse_w[0] - x1)), fmt(abs(self.mouse_w[1] - y1))))
        elif t == "circle" and self.tmp:
            c = self.w2s(*self.sk.xy(self.tmp[0]))
            r = math.hypot(m.x() - c.x(), m.y() - c.y())
            qp.drawEllipse(c, r, r)
            qp.setPen(C_TXT)
            qp.drawText(m + QPointF(12, -8), "R " + fmt(r / self.scale))
        elif t in ("poly", "slot") and self.tmp:
            for pid in self.tmp:
                qp.drawLine(self.w2s(*self.sk.xy(pid)), m)
        elif t == "arc" and self.tmp:
            c = self.w2s(*self.sk.xy(self.tmp[0]))
            if len(self.tmp) == 1:
                qp.drawLine(c, m)
            else:
                p1 = self.w2s(*self.sk.xy(self.tmp[1]))
                r = math.hypot(p1.x() - c.x(), p1.y() - c.y())
                qp.drawEllipse(c, r, r)
                qp.drawLine(c, m)


# --------------------------------------------------------------------------
# Dialog
# --------------------------------------------------------------------------
class PatternDialog(QDialog):
    """Rechteckige / Runde Anordnung in der Skizze (Inventor Muster)."""

    def __init__(self, parent, kind, center, host):
        super().__init__(parent)
        from PySide6.QtWidgets import QFormLayout, QDoubleSpinBox, QSpinBox, QDialogButtonBox
        self.kind = kind
        self.setWindowTitle("Rechteckige Anordnung" if kind == "rect" else "Runde Anordnung")
        f = QFormLayout(self)

        def dsp(v, lo, hi, suf=" mm", dec=2):
            w = QDoubleSpinBox()
            w.setRange(lo, hi)
            w.setDecimals(dec)
            w.setValue(v)
            w.setSuffix(suf)
            return w

        def isp(v, lo=1, hi=500):
            w = QSpinBox()
            w.setRange(lo, hi)
            w.setValue(v)
            return w
        if kind == "rect":
            self.n1, self.d1 = isp(3), dsp(20, -1e5, 1e5)
            self.ang = dsp(0, -360, 360, " °", 1)
            self.n2, self.d2 = isp(1), dsp(20, -1e5, 1e5)
            f.addRow("Richtung 1 - Anzahl", self.n1)
            f.addRow("Richtung 1 - Abstand", self.d1)
            f.addRow("Richtung 1 - Winkel", self.ang)
            f.addRow("Richtung 2 - Anzahl", self.n2)
            f.addRow("Richtung 2 - Abstand (90° zu Richtung 1)", self.d2)
        else:
            self.n = isp(6, 2)
            self.tot = dsp(360, -360, 360, " °", 1)
            self.cx, self.cy = dsp(center[0], -1e6, 1e6), dsp(center[1], -1e6, 1e6)
            f.addRow("Anzahl", self.n)
            f.addRow("Winkel gesamt", self.tot)
            f.addRow("Mittelpunkt X", self.cx)
            f.addRow("Mittelpunkt Y", self.cy)
        lab = QLabel("Abstand von Element zu Element (Mitte zu Mitte).  Negative Werte = Gegenrichtung."
                     if kind == "rect" else "360° = Vollkreis gleichmäßig verteilt, sonst vom ersten bis zum letzten Element.")
        lab.setWordWrap(True)
        f.addRow(lab)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def values(self):
        if self.kind == "rect":
            return {"n1": self.n1.value(), "d1": self.d1.value(), "ang": self.ang.value(),
                    "n2": self.n2.value(), "d2": self.d2.value()}
        return {"n": self.n.value(), "tot": self.tot.value(), "cx": self.cx.value(), "cy": self.cy.value()}


class SketchDialog(QDialog):
    """host must provide: env(), evaluate(expr, env), new_param(expr)->name,
    set_param(name, expr), param_expr(name)->str, del_param(name), read_2d(path)->ezdxf doc"""

    def __init__(self, parent, sketch, host, title="Skizze"):
        super().__init__(parent)
        self.setWindowTitle("Skizze bearbeiten - %s" % title)
        self.resize(1280, 860)
        if parent is not None:                     # v5.9.2: over the main window, same size
            import pacad_win
            pacad_win.over_main(self, parent)
        self.setWindowFlag(Qt.WindowMaximizeButtonHint, True)
        self.host = host
        host.tool_changed = self._tool_from_canvas
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        tb = QToolBar()
        tb2 = QToolBar()
        lay.addWidget(tb)
        lay.addWidget(tb2)
        self.canvas = SketchCanvas(sketch, host, self)
        lay.addWidget(self.canvas, 1)
        self.grp = QActionGroup(self)
        self.acts = {}
        cid = {"line": "sk_line", "rect": "sk_rect", "circle": "sk_circle", "arc": "sk_arc", "point": "sk_point",
               "dim": "sk_dim", "measure": "sk_measure", "poly": "sk_poly", "slot": "sk_slot", "fillet": "sk_fillet", "trim": "sk_trim",
               "extend": "sk_extend", "offset": "sk_offset", "mirror": "sk_mirror"}
        self.last_tool = None
        for key, name, tip in TOOLS:
            a = QAction(name, self, checkable=True)
            kt = INV.key_text(cid[key]) if key in cid else "Esc"
            a.setToolTip("%s%s\n%s" % (name, (" (%s)" % kt) if kt else "", tip))
            if key != "select" and INV.key(cid[key]):
                a.setShortcut(QKeySequence(INV.key(cid[key])))
            a.triggered.connect(lambda _=False, k=key: self._tool_from_canvas(k))
            self.grp.addAction(a)
            tb.addAction(a)
            self.acts[key] = a
        self.acts["select"].setChecked(True)
        tbm = QToolBar()
        lay.insertWidget(1, tbm)
        tb = tbm                                 # second row: modify / pattern / edit
        self.a_cons = QAction("Konstruktion", self, checkable=True)
        self.a_cons.setToolTip("Auswahl als Konstruktionslinie umschalten; ohne Auswahl: Zeichenmodus Konstruktion")
        self.a_cons.triggered.connect(self._cons)
        tb.addAction(self.a_cons)
        for txt, kind, cid2 in (("Rechteckige Anordnung", "rect", "sk_rpattern"), ("Runde Anordnung", "circ", "sk_cpattern")):
            a = QAction(txt, self)
            INV.bind(a, cid2)
            a.setToolTip("%s\nGeometrie vorher wählen; runde Anordnung: einen Punkt als Mittelpunkt dazu wählen" % txt)
            a.triggered.connect(lambda _=False, k=kind: self.canvas.pattern(k))
            tb.addAction(a)
        tb.addSeparator()
        a = QAction("Löschen", self)
        a.triggered.connect(lambda: self._edit(self.canvas.delete_selection))
        tb.addAction(a)
        self.a_undo = QAction("Rückgängig", self)
        self.a_undo.setShortcut(QKeySequence("Ctrl+Z"))
        self.a_undo.setToolTip("Rückgängig (Strg+Z)")
        self.a_undo.triggered.connect(self.canvas.undo)
        tb.addAction(self.a_undo)
        self.a_redo = QAction("Wiederherstellen", self)
        self.a_redo.setShortcuts([QKeySequence("Ctrl+Y"), QKeySequence("Ctrl+Shift+Z")])
        self.a_redo.setToolTip("Wiederherstellen (Strg+Y)")
        self.a_redo.triggered.connect(self.canvas.redo)
        tb.addAction(self.a_redo)
        a = QAction("Alles zoomen", self)
        INV.bind(a, "sk_fit")
        a.triggered.connect(self.canvas.fit)
        tb.addAction(a)
        for cid2, on in (("sk_show_cons", True), ("sk_hide_cons", False)):
            a = QAction(INV.name(cid2), self)
            INV.bind(a, cid2)
            a.triggered.connect(lambda _=False, o=on: self.show_cons(o))
            self.addAction(a)
        a = QAction("Skizze fertig stellen", self)
        INV.bind(a, "sk_finish")
        a.triggered.connect(self.accept)
        self.addAction(a)
        a = QAction("DXF/DWG importieren", self)
        a.triggered.connect(self._import)
        tb.addAction(a)
        cb = QCheckBox("Raster-Fang")
        cb.setChecked(True)
        cb.toggled.connect(lambda on: setattr(self.canvas, "grid_snap", on))
        tb.addWidget(cb)
        tb2.addWidget(QLabel(" Abhängigkeiten: "))
        for key, name, tip in CONS_BTN:
            a = QAction(name, self)
            a.setToolTip(tip)
            a.triggered.connect(lambda _=False, k=key: self._edit(lambda: self.canvas.apply_cons(k)))
            tb2.addAction(a)
        self.lbl = QLabel("")
        self.lbl.setStyleSheet("padding:4px; color:%s;" % INV.T["status"])
        lay.addWidget(self.lbl)
        self.canvas.status.connect(self.lbl.setText)
        bb = QDialogButtonBox()
        bb.addButton("Skizze fertig stellen", QDialogButtonBox.AcceptRole)
        bb.addButton("Abbrechen", QDialogButtonBox.RejectRole)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self.canvas.emit_status()

    def showEvent(self, ev):
        super().showEvent(ev)
        self.canvas.fit()
        self.canvas.setFocus()

    def keyPressEvent(self, ev):
        # keep Esc/Enter from closing the dialog while drawing
        if ev.key() in (Qt.Key_Escape, Qt.Key_Return, Qt.Key_Enter):
            self.canvas.keyPressEvent(ev)
            return
        super().keyPressEvent(ev)

    def _tool_from_canvas(self, key):
        self.acts[key].setChecked(True)
        self.canvas.set_tool(key)
        if key != "select":
            self.last_tool = key

    def _edit(self, fn):
        self.canvas.begin()
        try:
            fn()
        finally:
            self.canvas.commit()
            self.canvas.update()

    def show_cons(self, on):
        self.canvas.show_glyphs = on
        self.canvas.update()

    def _cons(self):
        self.canvas.begin()
        on = self.canvas.toggle_construction()
        self.canvas.commit()
        self.a_cons.setChecked(on)

    def _import(self):
        path, _ = QFileDialog.getOpenFileName(self, "DXF/DWG importieren", "",
                                              "Zeichnungen (*.dxf *.dwg)")
        if not path:
            return
        try:
            ddoc = self.host.read_2d(path)
            n = S.import_dxf_doc(self.canvas.d, ddoc)
            self.canvas.resolve()
            self.canvas.fit()
            QMessageBox.information(self, "Import", "%d Elemente importiert." % n)
        except Exception as e:
            QMessageBox.warning(self, "Import", "Import fehlgeschlagen:\n%s" % e)
