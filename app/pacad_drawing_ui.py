# ==========================================================================
# PA CAD - pacad_drawing_ui.py
# Version : 5.7.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Zeichnungseditor - Ansichten verschieben, Masse setzen/aendern/
#           loeschen, Texte, Linien, Schriftfeld, Export DWG/DXF/PDF/SVG/PNG
# ==========================================================================
import os
import math
import copy

from PySide6.QtCore import Qt, QPointF, QRectF, QSize
from PySide6.QtGui import (QImage, QIcon, QPixmap, QPainter, QPen, QColor, QFont, QPolygonF, QAction,
                           QActionGroup, QKeySequence, QTransform)
from PySide6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, QToolBar,
                               QLabel, QPushButton, QComboBox, QCheckBox, QGroupBox,
                               QFormLayout, QLineEdit, QFileDialog, QMessageBox,
                               QInputDialog, QDialogButtonBox, QDoubleSpinBox, QScrollArea,
                               QMenu, QApplication, QToolButton, QGridLayout, QRadioButton, QWidgetAction, QAbstractItemView, QPlainTextEdit, QTableWidget, QTableWidgetItem, QListWidget, QListWidgetItem, QSpinBox, QProgressDialog)

import pacad_drawing as DR
import pacad_drawing_x as DX
import pacad_io as IO
import pacad_inventor as INV
import pacad_measure as MEAS
import pacad_project as PJ

C_CANVAS, C_SHADOW = QColor("#1b202b"), QColor("#0d1016")


def apply_theme():
    global C_CANVAS, C_SHADOW
    C_CANVAS, C_SHADOW = QColor(INV.T["canvas"]), QColor(INV.T["canvas_shadow"])

VERSION = "5.7.0"

MODEL_INFO = None        # v7.1.0: fn(path) -> {"name", "material", "mass"} of a model file (set by the main program)

TOOLS = [
    ("select", "Auswahl / Verschieben", "Ansichten, Schriftfeld, Maße und Texte anklicken und ziehen (Umschalt = Ansicht frei, ohne Ausrichtung). "
               "Pfeiltasten verschieben um 1 mm (Umschalt 10 mm). Doppelklick bearbeitet, Rechtsklick = Markierungsmenü, Entf löscht."),
    ("dim", "Maß", "Zwei Punkte einer Ansicht anklicken (oder einen Kreis), dann das Maß platzieren."),
    ("balloon", "Pos.-Nr.", "Stelle am Teil anklicken, dann die Positionsnummer ablegen."),
    ("text", "Text", "Position anklicken, Text eingeben."),
    ("line", "Linie", "Zwei Punkte anklicken (dünne Volllinie)."),
    ("cline", "Mittellinie", "Zwei Punkte anklicken (Strichpunktlinie)."),
    ("detail", "Detailansicht", "Mittelpunkt des Details in einer Ansicht anklicken, dann den Radius, dann die Lage der "
               "Detailansicht auf dem Blatt (Maßstab und Buchstabe danach per Doppelklick änderbar)."),
    ("angle", "Winkel", "Winkelmaß: Scheitelpunkt anklicken, dann je einen Punkt auf beiden Schenkeln, dann das Maß ablegen "
              "(auf der anderen Seite abgelegt = Ergänzungswinkel zu 360°)."),
    ("rad", "Radius", "Radiusmaß: Bogen oder Kreis anklicken, dann das Maß ablegen."),
    ("leader", "Hinweis", "Hinweistext mit Pfeil: Stelle am Teil anklicken, dann die Lage des Textes, Text eingeben (mehrzeilig möglich)."),
    ("surf", "Oberfläche", "Oberflächenzeichen (ISO 1302): Stelle an der Fläche anklicken, dann die Lage des Zeichens, Rauheit eingeben."),
    ("weld", "Schweißnaht", "Schweißsymbol (ISO 2553): Nahtstelle anklicken, dann die Lage der Bezugslinie, Nahtart, a-Maß, Länge und Verfahren eingeben."),
    ("holes", "Bohrungstabelle", "Bohrungstabelle: eine Ansicht anklicken, dann die Lage der Tabelle. Alle Bohrungen der Ansicht mit X, Y und Ø, "
              "Nullpunkt unten links."),
    ("fcf", "Toleranz", "Form- und Lagetoleranz (ISO 1101): Stelle am Teil anklicken, dann die Lage des Toleranzrahmens, Symbol, Wert und Bezüge eingeben."),
    ("datum", "Bezug", "Bezugssymbol: Stelle an der Bezugsfläche anklicken, dann die Lage des Buchstabenfelds."),
    ("brk", "Unterbrechen", "Unterbrochene Ansicht: in einer Ansicht Anfang und Ende des Stücks anklicken, das herausgenommen wird "
            "(waagerecht oder senkrecht, je nach Lage der zwei Punkte). Maße zeigen weiter die wahre Länge."),
    ("crop", "Zuschnitt", "Zuschnitt: zwei gegenüberliegende Ecken eines Rechtecks in einer Ansicht anklicken - nur dieser Ausschnitt bleibt."),
    ("bo", "Ausbruch", "Ausbruch (Teilschnitt): Mittelpunkt in der Vorder- oder linken Seitenansicht anklicken, dann den Radius - dort wird "
           "das Teil aufgeschnitten und schraffiert gezeigt (Schnitttiefe per Doppelklick auf die Ansicht)."),
    ("measure", "Messen", "Kanten, Kreise oder Eckpunkte einer Ansicht anklicken - gemessen wird in Bauteil-mm (Maßstab herausgerechnet). "
                "Strg+Klick = Kette. Esc beendet."),
    ("hline", "Linienzug", "Von Hand zeichnen: Punkte nacheinander anklicken - jeder Klick setzt die nächste Linie an. Umschalt = waagerecht / senkrecht, "
              "Eingabetaste = Länge und Winkel eintippen, Rechtsklick oder Esc beendet den Zug. Linienart rechts daneben."),
    ("rect", "Rechteck", "Von Hand: zwei gegenüberliegende Ecken anklicken (Eingabetaste nach der ersten Ecke = Breite und Höhe eintippen)."),
    ("circ", "Kreis", "Von Hand: Mittelpunkt anklicken, dann einen Punkt auf dem Kreis (Eingabetaste = Durchmesser eintippen)."),
    ("stamp", "AV-Stempel", "AV-Stempel (Lautsprecher, Mikrofon, Display, Kamera, Rack ...) aufs Blatt setzen: Stempel wählen, dann klicken - "
              "jeder Klick setzt einen weiteren, Esc beendet. Doppelklick auf einen Stempel ändert Größe, Farbe und Drehung."),
    ("bdim", "Basismaß", "Basismaß: Bezugspunkt anklicken, dann alle weiteren Punkte; zum Ablegen neben die Punkte klicken. "
             "Alle Maße gehen von derselben Basis aus, gestaffelt im Abstand aus dem Maßstil."),
    ("cdim", "Kettenmaß", "Kettenmaß: Punkte der Reihe nach anklicken; zum Ablegen neben die Punkte klicken. Die Maße schließen aneinander an."),
    ("odim", "Koordinatenmaß", "Koordinatenmaß (Ordinate): Nullpunkt anklicken, dann alle Punkte; zum Ablegen über / unter (x-Werte) "
             "oder links / rechts (y-Werte) klicken."),
    ("alen", "Bogenlänge", "Bogenlänge: Bogen anklicken (auf der Seite, die bemaßt wird), dann Anfangs- und Endpunkt, dann ablegen."),
    ("chamf", "Fasenbemaßung", "Fasenbemaßung: beide Enden der Fasenkante anklicken, dann ablegen (z. B. 2 x 45°)."),
    ("hnote", "Bohrungs-/Gewindebeschriftung", "Bohrung oder Gewinde (Kreis) anklicken, dann ablegen - Anzahl, Ø, Tiefe, Gewinde, Senkung werden vorgeschlagen."),
    ("cmark", "Mittelpunktmarkierung", "Kreis oder Bogen anklicken - Mittellinienkreuz. Jeder Klick eine Markierung, Esc beendet."),
    ("cbis", "Symmetrielinie", "Mittellinie zwischen zwei Kanten: beide Enden der ersten Kante, dann beide Enden der zweiten Kante anklicken."),
    ("pcirc", "Lochkreis", "Zentriertes Muster: Mittelpunkt des Lochkreises anklicken, dann eine Bohrung des Musters - Teilkreis und Mittellinien aller Bohrungen."),
    ("dtarget", "Bezugsstelle", "Bezugsstelle (ISO 5459): Punkt am Teil anklicken, dann Lage des Kreises - Bezeichnung (z. B. A1) und Größe."),
    ("fid", "Kennzeichnung", "Kennzeichnung (Feature Identifier): Punkt am Teil anklicken, dann Lage des Rahmens - Buchstabe oder Text."),
    ("cater", "Schweißraupe", "Schweißraupe: Anfang und Ende der Naht anklicken - Raupe auf der Seite links der Richtung (Doppelklick: Seite, Größe)."),
    ("endfill", "Nahtende", "Nahtende (gefüllter Nahtquerschnitt): drei Ecken anklicken."),
    ("sym", "Symbol", "Eigenes Symbol aus der Bibliothek setzen: Symbol wählen, dann klicken. Neue Symbole: Skizze erstellen und als Symbol speichern."),
    ("gtab", "Tabelle", "Allgemeine Tabelle: Linke obere Ecke anklicken, dann Zeilen und Spalten ausfüllen."),
    ("secview", "Schnittansicht", "Schnittansicht: Anfang und Ende der Schnittlinie in einer Ansicht anklicken, dann die neue Ansicht ablegen. "
                "Geschaut wird von der Seite, auf der die Ansicht abgelegt wird."),
    ("auxview", "Hilfsansicht", "Hilfsansicht: Anfang und Ende einer schrägen Kante in einer Ansicht anklicken, dann ablegen - Blick senkrecht auf die Fläche."),
    ("fdim", "Maß frei", "Maß zwischen zwei frei gewählten Punkten (rastet an von Hand gezeichneten Linien) oder an einem von Hand gezeichneten Kreis, dann ablegen. "
             "Der Wert ist die Länge auf dem Blatt geteilt durch den Blattmaßstab - bei 1:10 gezeichnete 50 mm ergeben 500."),
]


_IMG_CACHE = {}                                  # v7.4.3: pictures of DWG drawings, by file


XTOOLS = ("bdim", "cdim", "odim", "alen", "chamf", "hnote", "cmark", "cbis", "pcirc", "dtarget", "fid", "cater", "endfill", "sym", "gtab",
          "secview", "auxview")
DIM_TYPES = ("dim", "dia", "angle", "fdim", "bdim", "cdim", "odim", "alen")
FITS = ["H7", "H6", "H8", "H9", "H11", "G7", "F7", "F8", "E9", "D10", "JS7", "K7", "M7", "N7", "P7", "R7", "S7",
        "h6", "h7", "h8", "h9", "h11", "g6", "f7", "e8", "d9", "js6", "k6", "m6", "n6", "p6", "r6", "s6",
        "H7/g6", "H7/h6", "H7/k6", "H7/n6", "H7/p6", "H7/r6", "H7/s6", "H8/f7", "H8/h9", "H11/c11", "G7/h6", "F8/h9"]

class DrawCanvas(QWidget):
    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        self.sheet = None
        self.k = 2.0
        self.off = QPointF(20, 20)
        self.tool = "select"
        self.sel = None           # ("view", id) / ("anno", idx)
        self.drag = None
        self.pan = None
        self.pick = []            # picked snap points
        self.pick_circle = None
        self.mouse = (0.0, 0.0)
        self.hover = None
        self.auto_fit = True
        self.gesture = INV.GestureTracker(self, lambda: self.dlg.marking_menu(self.menu_owner))
        self.menu_owner = None
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumSize(640, 480)

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        if self.auto_fit and self.sheet:
            self._fit()

    # ---- transforms (paper mm <-> screen px)
    def p2s(self, x, y):
        return QPointF(self.off.x() + x * self.k, self.off.y() + (self.sheet.H - y) * self.k)

    def s2p(self, p):
        return ((p.x() - self.off.x()) / self.k, self.sheet.H - (p.y() - self.off.y()) / self.k)

    def fit(self):
        self.auto_fit = True
        self._fit()

    def _fit(self):
        if not self.sheet:
            return
        self.k = min((self.width() - 30) / self.sheet.W, (self.height() - 30) / self.sheet.H)
        self.off = QPointF((self.width() - self.sheet.W * self.k) / 2,
                           (self.height() - self.sheet.H * self.k) / 2)
        self.update()

    def set_sheet(self, sheet):
        first = self.sheet is None or (self.sheet.W != sheet.W)
        self.sheet = sheet
        if first:
            self.auto_fit = True
        if self.auto_fit:
            self._fit()
        self.update()

    def set_tool(self, t):
        if t == "dim" and self.sheet is not None and not self.sheet.views and self.sheet.free:
            t = "fdim"                              # v7.4.3: no view on the sheet (DWG in single elements): Mass works between free points
        if t == "stamp" and getattr(self, "dlg", None) is not None and not self.dlg.pick_stamp():
            t = "select"
            self.dlg.acts["select"].setChecked(True)
        if t != "balloon" and getattr(getattr(self, "dlg", None), "bal_queue", None):
            self.dlg.bal_queue = []                 # v7.4.4: leaving the tool ends 'Pos.-Nr. aus Stueckliste'
        if t != "measure" and getattr(self, "_meas", None) is not None:
            p, self._meas = self._meas, None
            p.on_close = None
            p.close()
            self.meas_hl = []
        if t == "measure" and getattr(self, "_meas", None) is None:
            self._meas = MEAS.MeasurePanel(self.window(), "Zeichnung", True, self._meas_closed)
            self._meas.on_change = self._meas_clear
            g = self.window().geometry()
            self._meas.move(g.x() + g.width() - self._meas.width() - 30, g.y() + 110)
            self._meas.show()
        self.tool = t
        self.pick = []
        self.pick_circle = None
        self.setCursor(Qt.ArrowCursor if t == "select" else Qt.CrossCursor)
        self.dlg.hint(dict((x[0], x[2]) for x in TOOLS).get(t, ""))
        self.update()

    # ---- measuring (model mm: paper coordinates / view scale)
    def _meas_closed(self):
        self._meas = None
        self.meas_hl = []
        self.dlg.acts["select"].setChecked(True)
        self.set_tool("select")

    def _meas_clear(self):
        if getattr(self, "_meas", None) is not None and not self._meas.items:
            self.meas_hl = []
        self.update()

    def _measure_click(self, sp):
        sh = self.sheet
        px, py = self.s2p(sp)
        hl = None
        it = None
        s0 = None
        bd0 = 5.0                       # corner points only when clicked closely (circles/edges win otherwise)
        for sn in sh.snaps:
            q = self.p2s(sn[0], sn[1])
            dd = math.hypot(q.x() - sp.x(), q.y() - sp.y())
            if dd < bd0:
                s0, bd0 = sn, dd
        if s0 is not None and len(s0) >= 5:
            it = MEAS.item_vertex((s0[3], s0[4], 0.0), "Punkt")
            hl = ("p", [(s0[0], s0[1])])
        ks = DR.scale_of(self.dlg.state) or 1.0       # v7.4.3: geometry without a view (drawn by hand, DWG in single elements) - true size by the sheet scale
        if it is None:
            f0, fd0 = None, 5.0
            for fp in sh.free:
                q = self.p2s(fp[0], fp[1])
                dd = math.hypot(q.x() - sp.x(), q.y() - sp.y())
                if dd < fd0:
                    f0, fd0 = fp, dd
            if f0 is not None:
                it = MEAS.item_vertex((f0[0] / ks, f0[1] / ks, 0.0), "Punkt")
                hl = ("p", [(f0[0], f0[1])])
        if it is None:
            for cx_, cy_, r_ in sh.fcircles:
                if abs(math.hypot(px - cx_, py - cy_) - r_) < 5.0 / self.k:
                    it = MEAS.item_edge(MEAS.circle_edge(cx_ / ks, cy_ / ks, r_ / ks), (cx_ / ks, cy_ / ks, 0.0), "Kreis")
                    hl = ("p", [(cx_, cy_)])
                    break
        if it is None:
            c = self.circle_at(sp)
            if c is not None:
                it = MEAS.item_edge(MEAS.circle_edge(c[4], c[5], c[6]), (c[4], c[5], 0.0), "Kreis")
                hl = ("c", c)
        if it is None:
            tol = 5.0 / self.k
            best, bd = None, tol
            annos_ = self.dlg.state["annos"]
            for pts, kind, o in sh.lines:
                if o is None:
                    continue
                if o[0] == "anno":
                    if not (0 <= o[1] < len(annos_)) or annos_[o[1]]["t"] not in ("line", "pl", "geo") or annos_[o[1]].get("v") is not None:
                        continue
                elif o[0] != "view":
                    continue
                for i in range(len(pts) - 1):
                    (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                    dx, dy = x2 - x1, y2 - y1
                    L2 = dx * dx + dy * dy
                    t = 0 if L2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L2))
                    d = math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))
                    if kind == "hidden":
                        d += tol * 0.4          # visible edge wins where both lie on top of each other
                    if d < bd:
                        best, bd = (pts if o[0] == "view" else [pts[i], pts[i + 1]], o[1] if o[0] == "view" else None, kind), d
            if best is None:
                return
            pts, vid, kind = best
            if vid is None:
                it = MEAS.item_edge(MEAS.edge_from_points([(x / ks, y / ks) for x, y in pts]), (px / ks, py / ks, 0.0), "Linie")
                hl = ("l", pts)
                v = None
            else:
                v, sc, _g = sh.views[vid]
            if v is not None:
                mpts = [((x - v["ox"]) / sc, (y - v["oy"]) / sc) for x, y in pts]
                nm = "Kante" if kind != "hidden" else "verdeckte Kante"
                if "iso" in str(v.get("kind", "")).lower():
                    nm += " (Iso-Ansicht: projiziert, nicht wahre Länge)"
                it = MEAS.item_edge(MEAS.edge_from_points(mpts), ((px - v["ox"]) / sc, (py - v["oy"]) / sc, 0.0), nm)
                hl = ("l", pts)
        chain_mode = bool(QApplication.keyboardModifiers() & Qt.ControlModifier)
        if not chain_mode and len(self._meas.items) >= 2:
            self.meas_hl = []
        self.meas_hl = getattr(self, "meas_hl", []) + [hl]
        self._meas.add(it, chain_mode)
        self.update()

    # ---- hit tests
    def snap(self, sp):
        best, bd = None, 9.0
        for s in self.sheet.snaps:
            q = self.p2s(s[0], s[1])
            d = math.hypot(q.x() - sp.x(), q.y() - sp.y())
            if d < bd:
                best, bd = s, d
        return best

    def circle_at(self, sp):
        px, py = self.s2p(sp)
        best, bd = None, 6.0 / self.k
        for c in self.sheet.circles:
            d = abs(math.hypot(px - c[0], py - c[1]) - c[2])
            if d < bd:
                best, bd = c, d
        return best

    def owner_at(self, sp):
        px, py = self.s2p(sp)
        tol = 5.0 / self.k
        best, bd = None, tol
        for x, y, s, h, ha, va, rot, o in self.sheet.texts:
            if o is None or o[0] != "anno":
                continue
            w = len(s) * h * 0.62
            x0 = x - (w / 2 if ha == "center" else (w if ha == "right" else 0))
            if abs(rot) < 1 and x0 - 1 <= px <= x0 + w + 1 and y - 1 <= py <= y + h + 1.5:
                return o
            if abs(rot - 90) < 1 and x - h - 1.5 <= px <= x + 1 and y - w / 2 - 1 <= py <= y + w / 2 + 1:
                return o
        # annotations first, then views
        for prio in ("anno", "view"):
            for pts, kind, o in self.sheet.lines:
                if o is None or o[0] != prio:
                    continue
                for i in range(len(pts) - 1):
                    (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                    dx, dy = x2 - x1, y2 - y1
                    L2 = dx * dx + dy * dy
                    t = 0 if L2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L2))
                    d = math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))
                    if d < bd:
                        best, bd = o, d
            if best:
                return best
        for cs, fn, o in reversed(getattr(self.sheet, "images", [])):     # v7.4.4: pictures and stamps
            if o is None or o[0] != "anno":
                continue
            xs, ys = [q[0] for q in cs], [q[1] for q in cs]
            if min(xs) <= px <= max(xs) and min(ys) <= py <= max(ys):
                return o
        # parts list
        br = getattr(self.sheet, "bom_rect", None)
        if br and br[0] <= px <= br[0] + br[2] and br[1] <= py <= br[1] + br[3]:
            return ("bom", 0)
        # title block
        tr = getattr(self.sheet, "tb_rect", None)
        if tr and tr[0] <= px <= tr[0] + tr[2] and tr[1] <= py <= tr[1] + tr[3]:
            return ("tb", 0)
        # inside a view bounding box
        for vid, (v, s, g) in self.sheet.views.items():
            x1, y1 = v["ox"] + g.bbox[0] * s, v["oy"] + g.bbox[1] * s
            x2, y2 = v["ox"] + g.bbox[2] * s, v["oy"] + g.bbox[3] * s
            if x1 <= px <= x2 and y1 <= py <= y2:
                return ("view", vid)
        return None

    # ---- events
    def wheelEvent(self, ev):
        f = INV.zoom_factor(ev.angleDelta().y())
        p = ev.position()
        px, py = self.s2p(p)
        self.auto_fit = False
        self.k = max(0.3, min(60, self.k * f))
        self.off = QPointF(p.x() - px * self.k, p.y() - (self.sheet.H - py) * self.k)
        self.update()

    def mousePressEvent(self, ev):
        sp = ev.position()
        if ev.button() == Qt.RightButton:
            if self.pick or self.pick_circle:
                self.pick = []
                self.pick_circle = None
                self.update()
            self.menu_owner = self.owner_at(sp) if self.sheet else None
            if self.menu_owner and self.tool == "select":
                self.sel = self.menu_owner
                self.update()
            self.gesture.press(sp)
            return
        if ev.button() == Qt.MiddleButton:
            self.pan = (sp, QPointF(self.off))
            self.auto_fit = False
            return
        if ev.button() != Qt.LeftButton or not self.sheet:
            return
        st = self.dlg.state
        px, py = self.s2p(sp)
        if self.tool == "select":
            self.sel = self.owner_at(sp)
            if self.sel:
                self.drag = (self.sel, (px, py), copy.deepcopy(st), bool(ev.modifiers() & Qt.ShiftModifier))
        elif self.tool == "measure":
            if getattr(self, "_meas", None) is not None:
                self._measure_click(sp)
        elif self.tool == "dim":
            self.click_dim(sp)
        elif self.tool == "detail":
            self.click_detail(sp)
        elif self.tool == "balloon":
            if not self.pick:
                o = self.owner_at(sp)
                s0 = self.snap(sp)
                vid = s0[2] if s0 else None
                if vid is None and o and o[0] == "view":
                    vid = o[1]
                if vid is None or vid not in self.sheet.views:       # v7.4.4: no view (drawn by hand, DWG in single elements) - free on the sheet
                    self.pick = [(px, py, None, px, py)]
                    return
                v, sc, g = self.sheet.views[vid]
                self.pick = [(px, py, vid, (px - v["ox"]) / sc, (py - v["oy"]) / sc)]
                return
            a = self.pick[0]
            q = self.dlg.bal_queue
            if q:                                                    # v7.4.4: numbers come row by row from the parts list
                n, ok = q[0], True
            else:
                n, ok = self.dlg.ask_balloon_no()
            if ok:
                self.dlg.push_undo()
                if a[2] is None:
                    st["annos"].append({"t": "balloon", "v": None, "p": [a[3], a[4]], "n": str(n), "pos": [px, py]})
                else:
                    v, sc, g = self.sheet.views[a[2]]
                    st["annos"].append({"t": "balloon", "v": a[2], "p": [a[3], a[4]], "n": str(n),
                                        "pos": [(px - v["ox"]) / sc, (py - v["oy"]) / sc]})
                if q:
                    q.pop(0)
            self.pick = []
            self.dlg.rebuild()
            if ok:
                self.dlg.balloon_queue_step()
        elif self.tool == "stamp":                               # v7.4.4: every click sets one more
            cur = self.dlg.stamp_cur
            if cur:
                self.dlg.push_undo()
                st["annos"].append(DR.stamp_anno(cur[0], cur[1], px, py, cur[2], cur[3]))
                self.dlg.rebuild()
        elif self.tool in XTOOLS:
            self.click_x(sp)
        elif self.tool in ("angle", "rad", "leader", "surf", "weld", "holes", "fcf", "datum"):
            self.click_more(sp)
        elif self.tool in ("brk", "crop", "bo"):
            self.click_cut(sp)
        elif self.tool == "tbfield":
            self.dlg.tb_place_field(px, py)
        elif self.tool == "text":
            txt, ok = QInputDialog.getText(self, "Text", "Text:")
            if ok and txt.strip():
                self.dlg.push_undo()
                st["annos"].append({"t": "text", "x": px, "y": py, "s": txt.strip(), "h": 3.5})
                self.dlg.rebuild()
        elif self.tool in ("hline", "rect", "circ", "fdim"):
            self.click_hand(sp, bool(ev.modifiers() & Qt.ShiftModifier))
        elif self.tool in ("line", "cline"):
            s = self.snap(sp)
            pt = (s[0], s[1]) if s else self.fsnap(sp)
            self.pick.append(pt)
            if len(self.pick) == 2:
                self.dlg.push_undo()
                st["annos"].append({"t": "line", "p1": list(self.pick[0]), "p2": list(self.pick[1]),
                                    "kind": "center" if self.tool == "cline" else "thin"})
                self.pick = []
                self.dlg.rebuild()
        self.update()

    # ---- v7.1.0: drawing by hand on the sheet
    def fsnap(self, sp, ortho=False):
        """point for free geometry: snaps to hand-drawn points and view points, Shift = horizontal / vertical to the last point"""
        best, bd = None, 9.0
        if self.sheet:
            for q in list(self.sheet.free) + [(x[0], x[1]) for x in self.sheet.snaps]:
                w = self.p2s(q[0], q[1])
                d = math.hypot(w.x() - sp.x(), w.y() - sp.y())
                if d < bd:
                    best, bd = (q[0], q[1]), d
        pt = best or self.s2p(sp)
        if ortho and self.pick:
            x0, y0 = self.pick[-1][0], self.pick[-1][1]
            pt = (pt[0], y0) if abs(pt[0] - x0) >= abs(pt[1] - y0) else (x0, pt[1])
        return (round(pt[0], 3), round(pt[1], 3))

    def hand_add(self, a):
        self.dlg.push_undo()
        self.dlg.state["annos"].append(a)
        self.dlg.rebuild()

    def click_hand(self, sp, ortho=False):
        st = self.dlg.state
        kind = self.dlg.line_kind()
        t = self.tool
        if t == "fdim":
            if not self.pick:
                px, py = self.s2p(sp)
                for cx, cy, r in self.sheet.fcircles:
                    if abs(math.hypot(px - cx, py - cy) - r) < 6.0 / self.k:
                        self.pick = [(cx, cy, "c", r)]
                        self.dlg.hint("Maß frei: Lage des Durchmessermaßes anklicken.")
                        return
            if self.pick and len(self.pick[0]) == 4:
                cx, cy, _c, r = self.pick[0]
                px, py = self.s2p(sp)
                self.pick = []
                self.hand_add({"t": "fdim", "g": "dia", "p1": [cx, cy], "p2": [cx, cy], "r": r, "pos": [px, py], "mode": "a", "sc": DR.scale_of(st)})
                return
            if len(self.pick) < 2:
                self.pick.append(self.fsnap(sp))
                if len(self.pick) == 2:
                    self.dlg.hint("Maß frei: Lage der Maßlinie anklicken (seitlich = senkrechtes, darüber / darunter = waagerechtes Maß).")
                return
            a, b = self.pick
            px, py = self.s2p(sp)
            inx = min(a[0], b[0]) <= px <= max(a[0], b[0])
            iny = min(a[1], b[1]) <= py <= max(a[1], b[1])
            mode = "v" if abs(a[0] - b[0]) < 1e-6 else "h" if abs(a[1] - b[1]) < 1e-6 else "h" if (inx and not iny) else "v" if (iny and not inx) else "a"
            self.pick = []
            self.hand_add({"t": "fdim", "p1": list(a), "p2": list(b), "pos": [px, py], "mode": mode, "sc": DR.scale_of(st)})
            return
        pt = self.fsnap(sp, ortho)
        if not self.pick:
            self.pick = [pt]
            return
        p0 = self.pick[0]
        if math.hypot(pt[0] - p0[0], pt[1] - p0[1]) < 1e-6:
            return
        if t == "hline":
            self.hand_add({"t": "line", "p1": list(p0), "p2": list(pt), "kind": kind})
            self.pick = [pt]                     # the next line starts where this one ends
        elif t == "rect":
            self.pick = []
            self.hand_add({"t": "geo", "g": "rect", "p1": list(p0), "p2": list(pt), "kind": kind})
        elif t == "circ":
            self.pick = []
            self.hand_add({"t": "geo", "g": "circ", "c": list(p0), "r": math.hypot(pt[0] - p0[0], pt[1] - p0[1]), "kind": kind})

    def hand_typed(self, text=None):
        """Enter while drawing by hand: exact true values instead of the second click (paper = true size x sheet scale)"""
        if self.tool not in ("hline", "rect", "circ") or len(self.pick) != 1:
            return False
        sc = DR.scale_of(self.dlg.state)
        p0 = self.pick[0]
        ask = {"hline": ("Linie", "Länge ; Winkel in Grad  (z.B. 250;0  oder  120;45) - wahre Länge, Maßstab %s:"),
               "rect": ("Rechteck", "Breite ; Höhe  (z.B. 400;250) - wahre Maße, Maßstab %s:"),
               "circ": ("Kreis", "Durchmesser (z.B. 80) - wahres Maß, Maßstab %s:")}[self.tool]
        if text is None:
            text, ok = QInputDialog.getText(self, ask[0], ask[1] % DR.fmt_scale(self.dlg.state.get("scale_used", [1, 1])))
            if not ok:
                return True
        try:
            vals = [float(x.strip().replace(",", ".")) for x in str(text).replace("x", ";").split(";") if x.strip()]
            kind = self.dlg.line_kind()
            if self.tool == "hline":
                L, ang = vals[0] * sc, math.radians(vals[1] if len(vals) > 1 else 0.0)
                pt = (round(p0[0] + L * math.cos(ang), 3), round(p0[1] + L * math.sin(ang), 3))
                self.hand_add({"t": "line", "p1": list(p0), "p2": list(pt), "kind": kind})
                self.pick = [pt]
            elif self.tool == "rect":
                self.pick = []
                self.hand_add({"t": "geo", "g": "rect", "p1": list(p0), "p2": [p0[0] + vals[0] * sc, p0[1] + vals[1] * sc], "kind": kind})
            else:
                self.pick = []
                self.hand_add({"t": "geo", "g": "circ", "c": list(p0), "r": vals[0] * sc / 2, "kind": kind})
        except (ValueError, IndexError):
            QMessageBox.warning(self, ask[0], "Bitte Zahlen eingeben, getrennt mit Strichpunkt.")
        self.update()
        return True

    # ---- v5.6.0: angle, radius, leader text, surface symbol, welding symbol, hole table
    def _view_pt(self, sp):
        """(vid, view x, view y) of a click on a view - snapped to a corner if there is one"""
        px, py = self.s2p(sp)
        s0 = self.snap(sp)
        if s0:
            return s0[2], s0[3], s0[4]
        o = self.owner_at(sp)
        vid = o[1] if o and o[0] == "view" else None
        if vid is None:                              # click inside the box of a view counts as well
            for k, (v, sc, g) in self.sheet.views.items():
                if v["ox"] + g.bbox[0] * sc - 2 <= px <= v["ox"] + g.bbox[2] * sc + 2 and \
                        v["oy"] + g.bbox[1] * sc - 2 <= py <= v["oy"] + g.bbox[3] * sc + 2:
                    vid = k
                    break
        if vid is None or vid not in self.sheet.views:
            return None
        v, sc, g = self.sheet.views[vid]
        return vid, (px - v["ox"]) / sc, (py - v["oy"]) / sc

    def arc_at(self, sp):
        px, py = self.s2p(sp)
        best, bd = None, 6.0 / self.k
        for c in list(self.sheet.circles) + list(getattr(self.sheet, "arcs", [])):
            d = abs(math.hypot(px - c[0], py - c[1]) - c[2])
            if d < bd:
                best, bd = c, d
        return best

    def click_cut(self, sp):
        """v5.7.0: broken view, crop, break-out - two clicks in one view"""
        st = self.dlg.state
        t = self.tool
        hit = self._view_pt(sp)
        if hit is None or (self.pick and hit[0] != self.pick[0][0]):
            self.dlg.hint("Bitte in %s Ansicht klicken." % ("dieselbe" if self.pick else "eine"))
            return
        vid, x, y = hit
        v = [q for q in st["views"] if q["id"] == vid][0]
        if t == "bo" and v["kind"] not in DR.BO_KINDS:
            self.dlg.hint("Ausbruch geht in der Vorderansicht und in der Seitenansicht von links.")
            return
        if v["kind"] in (DR.DETAIL, DR.SECTION):
            self.dlg.hint("Geht nicht in Detail- und Schnittansichten.")
            return
        if not self.pick:
            self.pick = [(vid, x, y)]
            self.dlg.hint({"brk": "Unterbrechen: Ende des herausgenommenen Stücks anklicken.", "crop": "Zuschnitt: gegenüberliegende Ecke anklicken.",
                           "bo": "Ausbruch: Radius anklicken."}[t])
            return
        _vid, x0, y0 = self.pick[0]
        self.pick = []
        if abs(x - x0) + abs(y - y0) < 1e-6:
            return
        self.dlg.push_undo()
        if t == "brk":
            ax = 0 if abs(x - x0) >= abs(y - y0) else 1
            v["brk"] = {"ax": ax, "a": min((x0, y0)[ax], (x, y)[ax]), "b": max((x0, y0)[ax], (x, y)[ax])}
        elif t == "crop":
            v["crop"] = [min(x0, x), min(y0, y), max(x0, x), max(y0, y)]
        else:
            v["bo"] = {"c": [x0, y0], "r": math.hypot(x - x0, y - y0), "pct": 50}
        self.dlg.rebuild()
        self.dlg.select_tool()
        self.dlg.hint("Fertig. Aufheben oder ändern: Doppelklick auf die Ansicht.")

    # ---- v7.5.0: Inventor tools
    def _vp(self, vid, px, py):
        v, s_, _g = self.sheet.views[vid]
        return [(px - v["ox"]) / s_, (py - v["oy"]) / s_]

    def _xadd(self, a, keep_tool=False):
        self.dlg.push_undo()
        self.dlg.state["annos"].append(a)
        self.pick = []
        self.pick_circle = None
        self.dlg.rebuild()
        return a

    def _mode_for(self, pts, px, py):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        inx = min(xs) - 2 <= px <= max(xs) + 2
        iny = min(ys) - 2 <= py <= max(ys) + 2
        if inx and not iny:
            return "h"
        if iny and not inx:
            return "v"
        return "h" if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else "v"

    def click_x(self, sp):
        t = self.tool
        st = self.dlg.state
        px, py = self.s2p(sp)
        H = self.dlg.hint
        if t in ("bdim", "cdim", "odim", "chamf", "cbis", "cater", "endfill", "secview", "auxview"):
            s0 = self.snap(sp)
            if t in ("secview", "auxview") and (s0 is None or (self.pick and s0[2] != self.pick[0][2])) and len(self.pick) < 2:
                s0 = None
                hit = self._view_pt(sp)                    # the cutting line may also start / end beside the part
                if hit is None and not self.pick:          # up to 20 mm beside a view: nearest view
                    best = None
                    for k_, (v_, sc_, g_) in self.sheet.views.items():
                        dx_ = max(v_["ox"] + g_.bbox[0] * sc_ - px, 0, px - v_["ox"] - g_.bbox[2] * sc_)
                        dy_ = max(v_["oy"] + g_.bbox[1] * sc_ - py, 0, py - v_["oy"] - g_.bbox[3] * sc_)
                        dd_ = math.hypot(dx_, dy_)
                        if dd_ < 20 and (best is None or dd_ < best[0]):
                            best = (dd_, k_)
                    if best:
                        hit = (best[1],) + tuple(self._vp(best[1], px, py))
                if hit is not None and (not self.pick or hit[0] == self.pick[0][2]):
                    s0 = (px, py) + hit
                elif self.pick:
                    s0 = (px, py, self.pick[0][2]) + tuple(self._vp(self.pick[0][2], px, py))
            need = {"chamf": 2, "cbis": 4, "cater": 2, "endfill": 3, "secview": 2, "auxview": 2}.get(t)
            if s0 is not None and (not self.pick or s0[2] == self.pick[0][2]) and (need is None or len(self.pick) < need):
                if s0 not in self.pick:
                    self.pick.append(s0)
                n = len(self.pick)
                if t in ("cbis", "cater", "endfill") and n == need:
                    vid = self.pick[0][2]
                    P = [[q[3], q[4]] for q in self.pick]
                    if t == "cbis":
                        d1 = math.hypot(P[0][0] - P[2][0], P[0][1] - P[2][1]) + math.hypot(P[1][0] - P[3][0], P[1][1] - P[3][1])
                        d2 = math.hypot(P[0][0] - P[3][0], P[0][1] - P[3][1]) + math.hypot(P[1][0] - P[2][0], P[1][1] - P[2][1])
                        if d2 < d1:
                            P = [P[0], P[1], P[3], P[2]]
                        self._xadd({"t": "cbis", "v": vid, "p": P})
                    elif t == "cater":
                        self._xadd({"t": "cater", "v": vid, "p1": P[0], "p2": P[1], "side": 1, "w": 2.0, "step": 1.5})
                    else:
                        self._xadd({"t": "endfill", "v": vid, "pts": P})
                    H("Fertig - nächstes Element anklicken oder Esc.")
                    return
                H({"bdim": "Basismaß: %d Punkt(e) - weitere Punkte anklicken, zum Ablegen neben die Punkte klicken.",
                   "cdim": "Kettenmaß: %d Punkt(e) - weitere Punkte anklicken, zum Ablegen neben die Punkte klicken.",
                   "odim": "Koordinatenmaß: %d Punkt(e) (der erste ist der Nullpunkt) - weitere anklicken, zum Ablegen daneben klicken.",
                   "chamf": "Fase: %d von 2 Enden - danach ablegen.", "cbis": "Symmetrielinie: %d von 4 Punkten.",
                   "cater": "Schweißraupe: %d von 2 Punkten.", "endfill": "Nahtende: %d von 3 Ecken.",
                   "secview": "Schnittlinie: %d von 2 Punkten - danach die Schnittansicht ablegen.",
                   "auxview": "Kante: %d von 2 Punkten - danach die Hilfsansicht ablegen."}[t] % n)
                return
            if not self.pick:
                H("Bitte zuerst einen Punkt in einer Ansicht anklicken.")
                return
            vid = self.pick[0][2]
            if t in ("bdim", "cdim", "odim") and len(self.pick) < 2:
                H("Mindestens zwei Punkte anklicken.")
                return
            if t in ("chamf", "secview", "auxview") and len(self.pick) < 2:
                return
            pos = self._vp(vid, px, py)
            P = [[q[3], q[4]] for q in self.pick]
            if t in ("bdim", "cdim", "odim"):
                mode = self._mode_for([(q[0], q[1]) for q in self.pick], px, py)
                if t == "bdim":
                    a = {"t": "bdim", "v": vid, "mode": mode, "p0": P[0], "pts": P[1:], "pos": pos}
                elif t == "cdim":
                    a = {"t": "cdim", "v": vid, "mode": mode, "pts": P, "pos": pos}
                else:
                    a = {"t": "odim", "v": vid, "mode": mode, "o": P[0], "pts": P[1:], "pos": pos}
                self._xadd(a)
                H("Maß gesetzt - nächstes Maß: wieder den ersten Punkt anklicken.")
                return
            if t == "chamf":
                self._xadd({"t": "chamf", "v": vid, "p1": P[0], "p2": P[1], "pos": pos, "pre": ""})
                return
            if t in ("secview", "auxview"):
                self.dlg.make_view_from_line(t, vid, P[0], P[1], pos, px, py)
                self.pick = []
                return
        if t == "alen":
            if self.pick_circle is None:
                c = self.arc_at(sp)
                if c is None:
                    H("Bogenlänge: Bogen anklicken.")
                    return
                self.pick_circle = c
                self._alen_m = self._vp(c[3], px, py)
                H("Bogenlänge: Anfangspunkt des Bogens anklicken.")
                return
            c = self.pick_circle
            if len(self.pick) < 2:
                s0 = self.snap(sp)
                if s0 is None or s0[2] != c[3]:
                    H("Bogenlänge: Endpunkt des Bogens anklicken (Fangpunkt).")
                    return
                self.pick.append(s0)
                H("Bogenlänge: Endpunkt anklicken." if len(self.pick) == 1 else "Bogenlänge: Maß ablegen.")
                return
            self._xadd({"t": "alen", "v": c[3], "c": [c[4], c[5]], "r": c[6], "p1": [self.pick[0][3], self.pick[0][4]],
                        "p2": [self.pick[1][3], self.pick[1][4]], "m": self._alen_m, "pos": self._vp(c[3], px, py)})
            return
        if t in ("cmark", "hnote"):
            if self.pick_circle is None:
                c = self.circle_at(sp) or self.arc_at(sp)
                if c is None:
                    H("Kreis oder Bogen anklicken.")
                    return
                if t == "cmark":
                    self._xadd({"t": "cmark", "v": c[3], "c": [c[4], c[5]], "r": c[6]})
                    H("Mittelpunktmarkierung gesetzt - nächsten Kreis anklicken oder Esc.")
                    return
                self.pick_circle = c
                H("Bohrungsbeschriftung: Lage des Textes anklicken.")
                return
            c = self.pick_circle
            cfg = self.dlg.hole_cfg(c)
            d = HoleNoteDialog(self, cfg)
            self.pick_circle = None
            if d.exec() != QDialog.Accepted:
                self.update()
                return
            cfg = d.cfg()
            self._xadd({"t": "hnote", "v": c[3], "c": [c[4], c[5]], "r": c[6], "pos": self._vp(c[3], px, py), "cfg": cfg,
                        "lines": DX.hole_note(cfg)})
            return
        if t == "pcirc":
            if not self.pick:
                s0 = self.snap(sp)
                if s0 is None:
                    H("Lochkreis: Mittelpunkt des Lochkreises anklicken (Fangpunkt).")
                    return
                self.pick = [s0]
                H("Lochkreis: eine Bohrung des Musters anklicken.")
                return
            c = self.circle_at(sp)
            if c is None or c[3] != self.pick[0][2]:
                H("Lochkreis: eine Bohrung (Kreis) in derselben Ansicht anklicken.")
                return
            cx, cy = self.pick[0][3], self.pick[0][4]
            R = math.hypot(c[4] - cx, c[5] - cy)
            holes, seen = [], set()
            for q in self.sheet.circles:
                if q[3] == c[3] and abs(q[6] - c[6]) < 0.01 and abs(math.hypot(q[4] - cx, q[5] - cy) - R) < max(0.02, R * 0.002):
                    k_ = (round(q[4], 2), round(q[5], 2))
                    if k_ not in seen:
                        seen.add(k_)
                        holes.append([q[4], q[5]])
            self._xadd({"t": "pcirc", "v": c[3], "c": [cx, cy], "R": R, "rh": c[6], "holes": holes})
            H("Lochkreis mit %d Bohrungen." % len(holes))
            return
        if t in ("dtarget", "fid"):
            if not self.pick:
                hit = self._view_pt(sp)
                if hit is None:
                    H("Bitte in eine Ansicht klicken.")
                    return
                self.pick = [(px, py) + hit]
                H("Lage des Symbols anklicken.")
                return
            _x, _y, vid, vx, vy = self.pick[0]
            self.pick = []
            if t == "dtarget":
                used = [q.get("label", "") for q in st["annos"] if q["t"] == "dtarget"]
                lab, ok = QInputDialog.getText(self, "Bezugsstelle", "Bezeichnung (z. B. A1):", text="A%d" % (len(used) + 1))
                if not ok:
                    return
                size, ok = QInputDialog.getText(self, "Bezugsstelle", "Größe der Bezugsstelle (leer = Punkt, z. B. Ø4):", text="")
                self._xadd({"t": "dtarget", "v": vid, "p": [vx, vy], "pos": self._vp(vid, px, py), "label": lab.strip() or "A1", "size": size.strip()})
            else:
                txt, ok = QInputDialog.getText(self, "Kennzeichnung", "Text der Kennzeichnung:", text="A")
                if ok and txt.strip():
                    self._xadd({"t": "fid", "v": vid, "p": [vx, vy], "pos": self._vp(vid, px, py), "s": txt.strip()})
            return
        if t == "sym":
            r = self.dlg.pick_symbol()
            if r:
                self._xadd({"t": "sym", "name": r[0], "x": px, "y": py, "scale": r[1], "rot": r[2], "v": None})
            return
        if t == "gtab":
            d = TableDialog(self, {"title": "", "rows": [["", ""], ["", ""]]})
            if d.exec() == QDialog.Accepted:
                a = d.result_anno()
                a.update({"x": px, "y": py})
                self._xadd(a)
            return

    def click_more(self, sp):
        st = self.dlg.state
        px, py = self.s2p(sp)
        t = self.tool
        if t == "rad":
            if self.pick_circle is None:
                c = self.arc_at(sp)
                if c is None:
                    self.dlg.hint("Radius: einen Bogen oder Kreis anklicken.")
                    return
                self.pick_circle = c
                self.dlg.hint("Radius: Lage des Maßes anklicken.")
                return
            c = self.pick_circle
            v, s, g = self.sheet.views[c[3]]
            self.dlg.push_undo()
            st["annos"].append({"t": "dia", "rad": True, "v": c[3], "c": [c[4], c[5]], "r": c[6],
                                "pos": [(px - v["ox"]) / s, (py - v["oy"]) / s]})
            self.pick_circle = None
            self.dlg.rebuild()
            return
        if t == "angle":
            if len(self.pick) < 3:
                s0 = self.snap(sp)
                if s0 is None:
                    self.dlg.hint("Winkel: Eckpunkte anklicken (Scheitel, dann je ein Punkt auf beiden Schenkeln).")
                    return
                if self.pick and (self.pick[0][2] != s0[2] or s0 in self.pick):
                    return
                self.pick.append(s0)
                self.dlg.hint(["", "Winkel: Punkt auf dem ersten Schenkel anklicken.", "Winkel: Punkt auf dem zweiten Schenkel anklicken.",
                               "Winkel: Maß ablegen."][len(self.pick)])
                return
            c, p1, p2 = self.pick
            v, s, g = self.sheet.views[c[2]]
            pos = [(px - v["ox"]) / s, (py - v["oy"]) / s]
            a = {"t": "angle", "v": c[2], "c": [c[3], c[4]], "p1": [p1[3], p1[4]], "p2": [p2[3], p2[4]], "pos": pos}
            if DR.angle_value(a)[0] > 180.0:           # always start with the smaller angle between the legs
                a["p1"], a["p2"] = a["p2"], a["p1"]
            self.dlg.push_undo()
            st["annos"].append(a)
            self.pick = []
            self.dlg.rebuild()
            return
        if not self.pick:
            hit = self._view_pt(sp)
            if hit is None:
                self.dlg.hint("Bitte zuerst in eine Ansicht klicken.")
                return
            self.pick = [(px, py) + hit]
            self.dlg.hint({"fcf": "Toleranz: Lage des Toleranzrahmens anklicken.", "datum": "Bezug: Lage des Buchstabenfelds anklicken.",
                           "leader": "Hinweis: Lage des Textes anklicken.", "surf": "Oberfläche: Lage des Zeichens anklicken.",
                           "weld": "Schweißnaht: Lage der Bezugslinie anklicken.", "holes": "Bohrungstabelle: Lage der Tabelle (linke obere Ecke) anklicken."}[t])
            return
        _x, _y, vid, vx, vy = self.pick[0]
        v, s, g = self.sheet.views[vid]
        pos = [(px - v["ox"]) / s, (py - v["oy"]) / s]
        self.pick = []
        if t == "holes":
            a = {"t": "holes", "v": vid, "x": px, "y": py}
        else:
            a = {"t": t, "v": vid, "p": [vx, vy], "pos": pos}
            if t == "leader":
                a["s"] = ""
            elif t == "fcf":
                a.update({"sym": "Position", "tol": "0,1", "d1": "", "d2": "", "d3": ""})
            elif t == "datum":
                used = {q.get("letter") for q in st["annos"] if q["t"] == "datum"}
                a["letter"] = next((c for c in "ABCDEFGHJKLMN" if c not in used), "A")
            elif t == "surf":
                a.update({"s": "Ra 3,2", "kind": DR.SURF_KINDS[0], "proc": ""})
            else:
                a.update({"kind": "Kehlnaht", "a": "a3", "l": "", "tail": "", "other": False, "around": False, "field": False})
            d = SymbolDialog(self, a)
            if d.exec() != QDialog.Accepted:
                self.update()
                return
            d.apply()
            if t == "leader" and not a["s"].strip():
                return
        self.dlg.push_undo()
        st["annos"].append(a)
        self.dlg.rebuild()

    def _detail_scale(self, ps):
        """next standard scale at least twice the parent scale"""
        for n, d in reversed(DR.SCALE_LIST):
            if n / d >= 2 * ps - 1e-9:
                return [n, d]
        return [2, 1]

    def click_detail(self, sp):
        st = self.dlg.state
        px, py = self.s2p(sp)
        if not self.pick:
            s0 = self.snap(sp)
            o = self.owner_at(sp)
            vid = s0[2] if s0 else (o[1] if o and o[0] == "view" else None)
            if vid is None or vid not in self.sheet.views:
                self.dlg.hint("Detailansicht: in eine Ansicht klicken (Mittelpunkt des Details).")
                return
            v, sc, g = self.sheet.views[vid]
            if v["kind"] == DR.DETAIL or DR.is_iso(v["kind"]):
                self.dlg.hint("Detailansicht geht aus Vorder-, Drauf-, Seitenansicht und Schnitt.")
                return
            if s0:
                px, py = s0[0], s0[1]
            self.pick = [(px, py, vid, (px - v["ox"]) / sc, (py - v["oy"]) / sc)]
            self.dlg.hint("Detailansicht: Radius anklicken.")
            return
        if len(self.pick) == 1:
            a = self.pick[0]
            r = math.hypot(px - a[0], py - a[1])
            if r < 1.0:
                return
            self.pick.append((px, py, a[2], r))
            self.dlg.hint("Detailansicht: Lage auf dem Blatt anklicken.")
            return
        a, b = self.pick[0], self.pick[1]
        pv, ps, _g = self.sheet.views[a[2]]
        sc = self._detail_scale(ps)
        sd = sc[0] / sc[1]
        mx, my = a[3], a[4]
        ids = {v["id"] for v in st["views"]}
        n = 1
        while "D%d" % n in ids:
            n += 1
        self.dlg.push_undo()
        st["views"].append({"id": "D%d" % n, "kind": DR.DETAIL, "parent": a[2], "c": [mx, my], "r": b[3] / ps,
                            "letter": DR.next_detail_letter(st), "s": sc, "free": True,
                            "ox": px - mx * sd, "oy": py - my * sd})
        if pv.get("model"):                          # v7.1.0: the detail shows the same model file as its view
            st["views"][-1]["model"] = pv["model"]
        self.pick = []
        self.dlg.rebuild()
        self.dlg.select_tool()

    def click_dim(self, sp):
        st = self.dlg.state
        px, py = self.s2p(sp)
        if self.pick_circle is not None:
            c = self.pick_circle
            v, s, g = self.sheet.views[c[3]]
            self.dlg.push_undo()
            st["annos"].append({"t": "dia", "v": c[3], "c": [c[4], c[5]], "r": c[6],
                                "pos": [(px - v["ox"]) / s, (py - v["oy"]) / s]})
            self.pick_circle = None
            self.dlg.rebuild()
            return
        if len(self.pick) < 2:
            s = self.snap(sp)
            if s is None:
                if not self.pick:
                    c = self.circle_at(sp)
                    if c:
                        self.pick_circle = c
                return
            if self.pick and self.pick[0][2] != s[2]:
                QMessageBox.information(self, "Maß", "Beide Punkte müssen in derselben Ansicht liegen.")
                return
            if self.pick and self.pick[0] == s:
                return
            self.pick.append(s)
            return
        a, b = self.pick
        v, s, g = self.sheet.views[a[2]]
        inx = min(a[0], b[0]) <= px <= max(a[0], b[0])
        iny = min(a[1], b[1]) <= py <= max(a[1], b[1])
        if abs(a[0] - b[0]) < 1e-6:
            mode = "v"
        elif abs(a[1] - b[1]) < 1e-6:
            mode = "h"
        elif inx and not iny:
            mode = "h"
        elif iny and not inx:
            mode = "v"
        else:
            mode = "a"
        self.dlg.push_undo()
        st["annos"].append({"t": "dim", "v": a[2], "mode": mode, "p1": [a[3], a[4]], "p2": [b[3], b[4]],
                            "pos": [(px - v["ox"]) / s, (py - v["oy"]) / s]})
        self.pick = []
        self.dlg.rebuild()

    def mouseMoveEvent(self, ev):
        sp = ev.position()
        if self.pan:
            p0, o0 = self.pan
            self.off = QPointF(o0.x() + sp.x() - p0.x(), o0.y() + sp.y() - p0.y())
            self.update()
            return
        if not self.sheet:
            return
        self.mouse = self.s2p(sp)
        self.hover = self.snap(sp) if self.tool != "select" else None
        if self.tool in ("hline", "rect", "circ", "fdim"):
            q = self.fsnap(sp, bool(ev.modifiers() & Qt.ShiftModifier))
            self.hover = (q[0], q[1])
            self.mouse = q
            if self.pick and len(self.pick[-1]) == 2 and self.tool != "fdim":
                sc = DR.scale_of(self.dlg.state)
                dx, dy = q[0] - self.pick[-1][0], q[1] - self.pick[-1][1]
                self.dlg.hint("Länge %s mm (wahr), Winkel %s°   -   Δx %s  Δy %s   -   Eingabetaste = Werte eintippen, Rechtsklick / Esc = fertig"
                              % (DR.fmt(math.hypot(dx, dy) / sc), DR.fmt(math.degrees(math.atan2(dy, dx))), DR.fmt(dx / sc), DR.fmt(dy / sc)))
        if self.drag:
            self.do_drag()
        self.update()

    def do_drag(self):
        owner, start, backup, free = self.drag
        dx, dy = self.mouse[0] - start[0], self.mouse[1] - start[1]
        self.move_owner(owner, backup, dx, dy, free)
        self.dlg.rebuild(light=True)

    def move_owner(self, owner, backup, dx, dy, free=False):
        """Move a view / annotation / the title block by (dx, dy) mm relative to backup.
        Projected views stay aligned to the front view (like Inventor) unless
        'free' (Shift held) or the view's alignment was broken."""
        st = self.dlg.state
        if owner[0] == "bom":                        # parts list: drag = position 'frei'
            br = getattr(self, "_bom_start", None)
            if br is None or br[0] is not backup:
                n = len(DR._bom_tab(self.dlg.bom)["rows"])
                self._bom_start = br = (backup, DR.bom_rect(backup, n))
            x0, y0, w, _rh, _t = br[1]
            c = DR.bom_cfg(st)
            if c["pos"] != "frei":
                c["w"] = max(60.0, min(400.0, w))
            c["pos"] = "frei"
            c["x"], c["y"] = x0 + dx, y0 + dy
            self.dlg.sync_bom_controls()
            return
        if owner[0] == "tb":
            x0, y0, w, h = DR.tb_rect(backup)
            c = DR.tb_cfg(st)
            c["pos"] = "frei"
            c["x"], c["y"] = x0 + dx, y0 + dy
            self.dlg.sync_tb_controls()
            return
        if owner[0] == "view":
            bv = {v["id"]: v for v in backup["views"]}
            cur = {v["id"]: v for v in st["views"]}
            me = bv[owner[1]]
            kind = me["kind"]
            has_front = any(v["kind"] == "Vorderansicht" for v in backup["views"])
            locked = has_front and not free and not me.get("free")
            if me.get("added"):                      # v5.6.0: views added by hand are always free
                cur[owner[1]]["ox"], cur[owner[1]]["oy"] = me["ox"] + dx, me["oy"] + dy
            elif kind == "Vorderansicht" and not free:
                for vid, v in bv.items():
                    if not DR.is_iso(v["kind"]) and not v.get("added") and (vid == owner[1] or not v.get("free")):
                        cur[vid]["ox"], cur[vid]["oy"] = v["ox"] + dx, v["oy"] + dy
            elif kind == "Draufsicht" and locked:
                cur[owner[1]]["oy"] = me["oy"] + dy
            elif kind in ("Seitenansicht von links", DR.SECTION) and locked:
                cur[owner[1]]["ox"] = me["ox"] + dx
            else:
                cur[owner[1]]["ox"], cur[owner[1]]["oy"] = me["ox"] + dx, me["oy"] + dy
        else:
            i = owner[1]
            a, b = st["annos"][i], backup["annos"][i]
            if a["t"] in ("text", "line") and a.get("v") is not None:      # v7.2.0: bound to a view - stored in view mm
                vs_ = next((DR.view_scale(st, x) for x in st["views"] if x["id"] == a["v"]), 1.0)
                dx, dy = dx / vs_, dy / vs_
            if a["t"] in ("text", "holes"):
                a["x"], a["y"] = b["x"] + dx, b["y"] + dy
            elif a["t"] in ("pl", "fill", "img"):
                a["pts"] = [[q[0] + dx, q[1] + dy] for q in b["pts"]]
            elif a["t"] == "line" or (a["t"] == "geo" and a["g"] == "rect"):
                a["p1"] = [b["p1"][0] + dx, b["p1"][1] + dy]
                a["p2"] = [b["p2"][0] + dx, b["p2"][1] + dy]
            elif a["t"] == "geo":
                a["c"] = [b["c"][0] + dx, b["c"][1] + dy]
            elif a["t"] == "fdim":
                a["pos"] = [b["pos"][0] + dx, b["pos"][1] + dy]
            elif a["t"] in ("sym", "gtab"):                          # v7.5.0
                a["x"], a["y"] = b["x"] + dx, b["y"] + dy
            elif a["t"] == "sk":
                bp = {q["id"]: q for q in b["sketch"]["pts"]}
                for q in a["sketch"]["pts"]:
                    if not q.get("ref") and q["id"] in bp:
                        q["x"], q["y"] = bp[q["id"]]["x"] + dx, bp[q["id"]]["y"] + dy
                for e in a["sketch"]["ents"]:
                    pass
            elif "pos" not in a:                                     # bound to the geometry (centre marks, beads ...)
                return
            else:
                s = self.sheet.views[a["v"]][1] if a.get("v") is not None else 1.0
                a["pos"] = [b["pos"][0] + dx / s, b["pos"][1] + dy / s]
                a.pop("auto", None)

    def mouseReleaseEvent(self, ev):
        if ev.button() == Qt.RightButton:
            self.gesture.release(ev.position(), ev.globalPosition())
            return
        if self.pan and ev.button() == Qt.MiddleButton:
            self.pan = None
            return
        if self.drag:
            owner, start, backup, _free = self.drag
            if backup != self.dlg.state:
                self.dlg.undo.append(backup)
            self.drag = None

    def mouseDoubleClickEvent(self, ev):
        if ev.button() != Qt.LeftButton:
            return
        o = self.owner_at(ev.position())
        self.drag = None
        if o and o[0] == "anno":
            self.dlg.edit_anno(o[1])
        elif o and o[0] == "view":
            self.dlg.edit_view(o[1])
        elif o and o[0] == "tb":
            self.dlg.edit_tb()
        elif o and o[0] == "bom" and self.dlg.bom_edit is not None:
            self.dlg._edit_bom()

    def keyPressEvent(self, ev):
        if ev.key() in (Qt.Key_Return, Qt.Key_Enter) and self.hand_typed():
            return
        if ev.key() in (Qt.Key_Delete, Qt.Key_Backspace) and self.sel:
            self.dlg.delete(self.sel)
            self.sel = None
        elif ev.key() == Qt.Key_Escape:
            if self.pick or self.pick_circle or self.tool != "select":
                self.pick = []
                self.pick_circle = None
                self.dlg.select_tool()
            else:
                self.sel = None
            self.update()
        elif ev.key() in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down) and self.sel:
            step = 10.0 if ev.modifiers() & Qt.ShiftModifier else (0.2 if ev.modifiers() & Qt.ControlModifier else 1.0)
            dx = {Qt.Key_Left: -step, Qt.Key_Right: step}.get(ev.key(), 0.0)
            dy = {Qt.Key_Down: -step, Qt.Key_Up: step}.get(ev.key(), 0.0)
            self.dlg.push_undo()
            self.move_owner(self.sel, copy.deepcopy(self.dlg.state), dx, dy,
                            bool(ev.modifiers() & Qt.AltModifier))
            self.dlg.rebuild(light=True)
        else:
            super().keyPressEvent(ev)

    # ---- painting
    def paintEvent(self, _ev):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.Antialiasing)
        qp.fillRect(self.rect(), C_CANVAS)
        sh = self.sheet
        if not sh:
            return
        tl = self.p2s(0, sh.H)
        qp.fillRect(QRectF(tl.x() + 4, tl.y() + 4, sh.W * self.k, sh.H * self.k), C_SHADOW)
        qp.fillRect(QRectF(tl.x(), tl.y(), sh.W * self.k, sh.H * self.k), QColor("#ffffff"))
        dash = {"hidden": (3.0, 1.2), "center": (10.0, 1.5, 1.0, 1.5)}
        selc = QColor("#0a84ff")
        for cs, fn, o in getattr(sh, "images", []):       # v7.4.3: pictures first, the lines lie on top
            if str(fn).startswith(DR.STAMP):                 # v7.4.4: stamps lie on top of the drawing
                continue
            try:
                im = _IMG_CACHE.get(fn)
                if im is None:
                    im = QImage(DR.img_path(fn))
                    if len(_IMG_CACHE) > 60:
                        _IMG_CACHE.clear()
                    _IMG_CACHE[fn] = im
                if not im.isNull():
                    a_, b_, l_ = self.p2s(*cs[0]), self.p2s(*cs[1]), self.p2s(*cs[3])     # upper left, upper right, lower left
                    qp.setRenderHint(QPainter.SmoothPixmapTransform)
                    w_, h_ = float(im.width()), float(im.height())
                    qp.save()                                  # v7.4.4: by the corners - turned views turn their pictures
                    qp.setTransform(QTransform((b_.x() - a_.x()) / w_, (b_.y() - a_.y()) / w_, (l_.x() - a_.x()) / h_, (l_.y() - a_.y()) / h_,
                                               a_.x(), a_.y()), True)
                    qp.drawImage(0, 0, im)
                    qp.restore()
                    if o is not None and o == self.sel:
                        qp.setPen(QPen(QColor(INV.T.get("accent", "#0a84ff")), 1.6, Qt.DashLine))
                        qp.setBrush(Qt.NoBrush)
                        qp.drawPolygon(QPolygonF([self.p2s(*q) for q in cs]))
            except Exception:
                pass
        lcol, fcol, tcol = getattr(sh, "lcol", {}), getattr(sh, "fcol", {}), getattr(sh, "tcol", {})
        under, lwid = getattr(sh, "under", set()), getattr(sh, "lwid", {})
        if under:                                         # v7.6.0: areas of PDF drawings / plans under the lines
            qp.setPen(Qt.NoPen)
            for i_ in sorted(under):
                poly, o = sh.fills[i_]
                qp.setBrush(selc if (o is not None and o == self.sel) else QColor(fcol.get(i_, "#000000")))
                qp.drawPolygon(QPolygonF([self.p2s(*p) for p in poly]))
        for i_, (pts, kind, o) in enumerate(sh.lines):
            lw = max(1.0 if i_ not in lwid else 0.6, (lwid[i_] if i_ in lwid else DR.LW.get(kind, 0.25)) * self.k)
            col = selc if (o is not None and o == self.sel) else QColor(lcol.get(i_, "#000000"))
            pen = QPen(col, lw)
            pen.setCapStyle(Qt.RoundCap)
            if kind in dash:
                pen.setCapStyle(Qt.FlatCap)
                pen.setDashPattern([x * self.k / lw for x in dash[kind]])
            qp.setPen(pen)
            qp.drawPolyline(QPolygonF([self.p2s(*p) for p in pts]))
        qp.setPen(Qt.NoPen)
        for i_, (poly, o) in enumerate(sh.fills):
            if i_ in under:
                continue
            qp.setBrush(selc if (o is not None and o == self.sel) else QColor(fcol.get(i_, "#000000")))
            qp.drawPolygon(QPolygonF([self.p2s(*p) for p in poly]))
        for cs, fn, o in getattr(sh, "images", []):       # v7.4.4: stamps on top of the lines
            if not str(fn).startswith(DR.STAMP):
                continue
            try:
                im = _IMG_CACHE.get(fn)
                if im is None:
                    im = QImage(DR.img_path(fn))
                    if len(_IMG_CACHE) > 60:
                        _IMG_CACHE.clear()
                    _IMG_CACHE[fn] = im
                if not im.isNull():
                    a_, b_, l_ = self.p2s(*cs[0]), self.p2s(*cs[1]), self.p2s(*cs[3])     # upper left, upper right, lower left
                    qp.setRenderHint(QPainter.SmoothPixmapTransform)
                    w_, h_ = float(im.width()), float(im.height())
                    qp.save()                                  # v7.4.4: by the corners - turned views turn their pictures
                    qp.setTransform(QTransform((b_.x() - a_.x()) / w_, (b_.y() - a_.y()) / w_, (l_.x() - a_.x()) / h_, (l_.y() - a_.y()) / h_,
                                               a_.x(), a_.y()), True)
                    qp.drawImage(0, 0, im)
                    qp.restore()
                    if o is not None and o == self.sel:
                        qp.setPen(QPen(QColor(INV.T.get("accent", "#0a84ff")), 1.6, Qt.DashLine))
                        qp.setBrush(Qt.NoBrush)
                        qp.drawPolygon(QPolygonF([self.p2s(*q) for q in cs]))
            except Exception:
                pass
        for i_, (x, y, s, h, ha, va, rot, o) in enumerate(sh.texts):
            f = QFont("Arial")
            f.setPixelSize(max(4, int(round(h * self.k * 1.42))))
            qp.setFont(f)
            qp.setPen(selc if (o is not None and o == self.sel) else QColor(tcol.get(i_, "#000000")))
            fm = qp.fontMetrics()
            w = fm.horizontalAdvance(s)
            p = self.p2s(x, y)
            qp.save()
            qp.translate(p)
            qp.rotate(-rot)
            dx = -w / 2 if ha == "center" else (-w if ha == "right" else 0)
            dy = (h * self.k) / 2 if va == "center" else 0
            qp.drawText(QPointF(dx, dy), s)
            qp.restore()
        # measured elements (orange)
        qp.setBrush(Qt.NoBrush)
        for hl in getattr(self, "meas_hl", []):
            if not hl:
                continue
            qp.setPen(QPen(QColor("#ff9f0a"), 3))
            if hl[0] == "l":
                qp.drawPolyline(QPolygonF([self.p2s(*p) for p in hl[1]]))
            elif hl[0] == "c":
                q = self.p2s(hl[1][0], hl[1][1])
                qp.drawEllipse(q, hl[1][2] * self.k, hl[1][2] * self.k)
            else:
                q = self.p2s(*hl[1][0])
                qp.drawEllipse(q, 6, 6)
        # tool feedback
        qp.setBrush(Qt.NoBrush)
        qp.setPen(QPen(QColor("#ff9f0a"), 2))
        for pk in self.pick:
            q = self.p2s(pk[0], pk[1])
            qp.drawEllipse(q, 5, 5)
        if self.hover:
            q = self.p2s(self.hover[0], self.hover[1])
            qp.drawRect(QRectF(q.x() - 6, q.y() - 6, 12, 12))
        if self.pick_circle:
            c = self.pick_circle
            q = self.p2s(c[0], c[1])
            qp.drawEllipse(q, c[2] * self.k, c[2] * self.k)
        if self.tool == "detail" and self.pick:
            qp.setPen(QPen(QColor("#ff9f0a"), 1.5, Qt.DashLine))
            a = self.pick[0]
            if len(self.pick) == 1:
                r = math.hypot(self.mouse[0] - a[0], self.mouse[1] - a[1])
                qp.drawEllipse(self.p2s(a[0], a[1]), r * self.k, r * self.k)
            else:
                r = self.pick[1][3]
                qp.drawEllipse(self.p2s(a[0], a[1]), r * self.k, r * self.k)
                pv, ps, _g = self.sheet.views[a[2]]
                sc = self._detail_scale(ps)
                rd = r / ps * sc[0] / sc[1]
                qp.drawEllipse(self.p2s(*self.mouse), rd * self.k, rd * self.k)
        if self.tool in ("line", "cline", "balloon") and len(self.pick) == 1:
            qp.setPen(QPen(QColor("#ff9f0a"), 1, Qt.DashLine))
            qp.drawLine(self.p2s(*self.pick[0][:2]), self.p2s(*self.mouse))
        if self.tool in ("hline", "rect", "circ") and len(self.pick) == 1:           # v7.1.0: preview while drawing by hand
            qp.setPen(QPen(QColor("#ff9f0a"), 1.5, Qt.DashLine))
            qp.setBrush(Qt.NoBrush)
            a, b = self.p2s(*self.pick[0][:2]), self.p2s(*self.mouse)
            if self.tool == "hline":
                qp.drawLine(a, b)
            elif self.tool == "rect":
                qp.drawRect(QRectF(a, b).normalized())
            else:
                r = math.hypot(b.x() - a.x(), b.y() - a.y())
                qp.drawEllipse(a, r, r)
        if self.tool == "fdim" and len(self.pick) == 2:
            qp.setPen(QPen(QColor("#ff9f0a"), 1, Qt.DashLine))
            for pk in self.pick:
                qp.drawLine(self.p2s(pk[0], pk[1]), self.p2s(*self.mouse))
        if self.tool == "dim" and len(self.pick) == 2:
            qp.setPen(QPen(QColor("#ff9f0a"), 1, Qt.DashLine))
            m = self.p2s(*self.mouse)
            for pk in self.pick:
                qp.drawLine(self.p2s(pk[0], pk[1]), m)
        qp.end()


class SymbolDialog(QDialog):
    """v5.6.0: leader text, surface texture symbol (ISO 1302), welding symbol (ISO 2553)"""

    def __init__(self, parent, a):
        super().__init__(parent)
        self.a = a
        t = a["t"]
        self.setWindowTitle({"leader": "Hinweistext", "surf": "Oberflächenzeichen", "weld": "Schweißsymbol (ISO 2553)",
                             "fcf": "Form- und Lagetoleranz (ISO 1101)", "datum": "Bezug"}[t])
        f = QFormLayout(self)
        self.w = {}
        if t == "fcf":
            k = QComboBox()
            k.addItems(DR.GDT)
            k.setCurrentText(a.get("sym", "Position"))
            tol = QLineEdit(a.get("tol", "0,1"))
            tol.setPlaceholderText("z.B. 0,1 oder Ø0,05")
            f.addRow("Toleranzart", k)
            f.addRow("Toleranzwert", tol)
            self.w.update(sym=k, tol=tol)
            for i, key in enumerate(("d1", "d2", "d3"), 1):
                e = QLineEdit(a.get(key, ""))
                e.setMaxLength(4)
                f.addRow("Bezug %d (leer = keiner)" % i, e)
                self.w[key] = e
        elif t == "datum":
            e = QLineEdit(a.get("letter", "A"))
            e.setMaxLength(2)
            f.addRow("Bezugsbuchstabe", e)
            self.w["letter"] = e
        elif t == "leader":
            e = QPlainTextEdit(a.get("s", ""))
            e.setMinimumSize(320, 90)
            f.addRow("Text (mehrere Zeilen möglich)", e)
            self.w["s"] = e
        elif t == "surf":
            k = QComboBox()
            k.addItems(DR.SURF_KINDS)
            k.setCurrentText(a.get("kind", DR.SURF_KINDS[0]))
            s = QComboBox()
            s.setEditable(True)
            s.addItems(["Ra 0,8", "Ra 1,6", "Ra 3,2", "Ra 6,3", "Ra 12,5", "Ra 25", "Rz 6,3", "Rz 16", "Rz 25", "Rz 63", "Rz 100"])
            s.setCurrentText(a.get("s", "Ra 3,2"))
            pr = QLineEdit(a.get("proc", ""))
            pr.setPlaceholderText("z.B. geschliffen, gefräst, gestrahlt Sa 2½")
            f.addRow("Art", k)
            f.addRow("Rauheit (frei eintragbar)", s)
            f.addRow("Fertigungsverfahren / Zusatz", pr)
            self.w.update(kind=k, s=s, proc=pr)
        else:
            k = QComboBox()
            k.addItems(DR.WELD_TYPES)
            k.setCurrentText(a.get("kind", "Kehlnaht"))
            sz = QLineEdit(a.get("a", ""))
            sz.setPlaceholderText("z.B. a3, z5, s4")
            ln = QLineEdit(a.get("l", ""))
            ln.setPlaceholderText("z.B. 250 oder 5 x 40 (60)")
            tl = QComboBox()
            tl.setEditable(True)
            tl.addItems(["", "135", "135 / ISO 5817-C", "141", "141 / ISO 5817-B", "111", "131", "136", "21", "311"])
            tl.setCurrentText(a.get("tail", ""))
            tl.setToolTip("Gabel am Ende der Bezugslinie: Schweißprozess nach ISO 4063 (135 = MAG, 141 = WIG, 111 = E-Hand, 131 = MIG, "
                          "136 = MAG Fülldraht, 21 = Punktschweißen), Bewertungsgruppe, Zusatzwerkstoff")
            ot = QCheckBox("Naht auf der Gegenseite (Symbol an der Strichlinie)")
            ot.setChecked(bool(a.get("other")))
            ar = QCheckBox("Ringsum-Naht (Kreis)")
            ar.setChecked(bool(a.get("around")))
            fl = QCheckBox("Baustellennaht (Fahne)")
            fl.setChecked(bool(a.get("field")))
            f.addRow("Nahtart", k)
            f.addRow("Nahtdicke / Maß", sz)
            f.addRow("Nahtlänge", ln)
            f.addRow("Prozess / Angaben in der Gabel", tl)
            for c in (ot, ar, fl):
                f.addRow("", c)
            self.w.update(kind=k, a=sz, l=ln, tail=tl, other=ot, around=ar, field=fl)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def apply(self):
        for k, w in self.w.items():
            if isinstance(w, QCheckBox):
                self.a[k] = w.isChecked()
            elif isinstance(w, QComboBox):
                self.a[k] = w.currentText().strip()
            elif isinstance(w, QPlainTextEdit):
                self.a[k] = w.toPlainText().strip()
            else:
                self.a[k] = w.text().strip()


class AnnoDialog(QDialog):
    def __init__(self, parent, a):
        super().__init__(parent)
        self.setWindowTitle("Maß / Text bearbeiten")
        self.a = a
        f = QFormLayout(self)
        if a["t"] == "angle":
            f.addRow("Gemessener Winkel", QLabel(DR.fmt(round(DR.angle_value(a)[0], 2)) + "°"))
            self.pre = QLineEdit(a.get("pre", ""))
            self.tol = QLineEdit(a.get("tol", ""))
            self.txt = QLineEdit(a.get("txt", ""))
            f.addRow("Präfix", self.pre)
            f.addRow("Zusatz / Toleranz (z.B.  ±0,5°)", self.tol)
            f.addRow("Text ersetzen (leer = Wert)", self.txt)
        elif a["t"] == "text":
            self.s = QLineEdit(a["s"])
            self.h = QDoubleSpinBox()
            self.h.setRange(1.8, 20)
            self.h.setValue(a.get("h", 3.5))
            self.h.setSuffix(" mm")
            f.addRow("Text", self.s)
            f.addRow("Schrifthöhe", self.h)
        else:
            val = DR.fmt(DR.anno_value(a))
            f.addRow("Gemessener Wert", QLabel(val))
            self.pre = QLineEdit(a.get("pre", ""))
            self.tol = QLineEdit(a.get("tol", ""))
            self.txt = QLineEdit(a.get("txt", ""))
            f.addRow("Präfix (z.B. 4x )", self.pre)
            f.addRow("Zusatz / Toleranz (z.B.  H7,  ±0,1)", self.tol)
            f.addRow("Text ersetzen (leer = Wert)", self.txt)
            if a["t"] == "dia":
                self.rad = QCheckBox("als Radius (R) angeben")
                self.rad.setChecked(bool(a.get("rad")))
                f.addRow("", self.rad)
            if a["t"] == "dim":
                self.mode = QComboBox()
                self.mode.addItems(["horizontal", "vertikal", "ausgerichtet"])
                self.mode.setCurrentIndex({"h": 0, "v": 1, "a": 2}[a["mode"]])
                f.addRow("Art", self.mode)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def apply(self):
        a = self.a
        if a["t"] == "text":
            a["s"] = self.s.text()
            a["h"] = self.h.value()
            return
        a["pre"], a["tol"], a["txt"] = self.pre.text(), self.tol.text(), self.txt.text()
        if a["t"] == "dia":
            a["rad"] = self.rad.isChecked()
        if a["t"] == "dim":
            a["mode"] = "hva"[self.mode.currentIndex()]
        a.pop("auto", None)


LINE_KINDS = [("thick", "Körperkante (breit)"), ("thin", "dünne Linie"), ("hidden", "verdeckte Kante (Strich)"), ("center", "Mittellinie (Strichpunkt)")]
ZNG_EXT = ".pacadzng"


class DrawingDoc:
    """v7.1.0: a drawing of its own (no part or assembly open) - sheet, title block, views of model files, hand-drawn geometry"""
    standalone = True

    def __init__(self):
        self.meta = {"benennung": "", "zeichnungsnr": "Z-0001", "werkstoff": "", "bemerkung": ""}
        self.drawing = None
        self.path = None
        self.missing = []

    def save(self, path):
        import json
        d = copy.deepcopy(self.drawing) if self.drawing else {}
        base = os.path.dirname(os.path.abspath(path))
        for st in [d] + list(d.get("more", []) or []):
            for v in (st or {}).get("views", []):
                for key in ("model", "dwg"):
                    if v.get(key):
                        try:
                            v[key + "_rel"] = os.path.relpath(v[key], base)
                        except ValueError:
                            v[key + "_rel"] = os.path.basename(v[key])
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"format": "PA_CAD_Zeichnung", "version": "7.1.0", "meta": self.meta, "drawing": d}, fh, indent=1, ensure_ascii=False)
        self.path = path

    @classmethod
    def load(cls, path):
        import json
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except (ValueError, UnicodeDecodeError):
            raise ValueError("Die Datei ist keine lesbare PA-CAD-Zeichnung (beschädigt oder falsches Format).")
        if not isinstance(d, dict) or d.get("format") != "PA_CAD_Zeichnung":
            raise ValueError("Die Datei ist keine PA-CAD-Zeichnung.")
        doc = cls()
        doc.meta.update(d.get("meta", {}))
        doc.drawing = d.get("drawing") or None
        doc.path = path
        base = os.path.dirname(os.path.abspath(path))
        st0 = doc.drawing or {}
        for st in [st0] + list(st0.get("more", []) or []):
            for v in st.get("views", []):
                for key in ("model", "dwg"):
                    if v.get(key) and not os.path.exists(v[key]):
                        cands = [os.path.join(base, v[key + "_rel"])] if v.get(key + "_rel") else []
                        cands.append(os.path.join(base, os.path.basename(v[key].replace("\\", "/"))))
                        hit = next((c for c in cands if os.path.isfile(c)), None)
                        if hit:
                            v[key] = os.path.normpath(hit)
                        elif v[key] not in doc.missing:
                            doc.missing.append(v[key])
        return doc


class DrawingDialog(QDialog):
    def __init__(self, parent, shape, doc, mp, num, settings=None, bom=None, bom_edit=None):
        super().__init__(parent)
        self.shape, self.doc, self.mp, self.num = shape, doc, mp, num
        self.settings = settings if settings is not None else {}
        self.bom = bom or []
        self.bom_edit = bom_edit          # callable -> new parts list table (or None = cancelled)
        self.setWindowTitle("Zeichnung - PA CAD")
        self.resize(1400, 880)
        if parent is not None:                     # v5.9.2: over the main window, same size
            import pacad_win
            pacad_win.over_main(self, parent)
        self.setWindowFlag(Qt.WindowMaximizeButtonHint, True)
        self.state = copy.deepcopy(doc.drawing) if doc.drawing else DR.new_state()
        self.sheets = [self.state] + list(self.state.pop("more", []) or [])      # v5.7.0: several sheets
        self.cur = 0
        self.state.setdefault("section", {"on": False, "mode": "Y", "pct": 50})
        if not doc.drawing:
            self.state["bom"] = len(DR._bom_tab(self.bom)["rows"]) > 1
        self.undo = []
        main = QHBoxLayout(self)
        left = QVBoxLayout()
        g1 = QGroupBox("Blatt")
        f1 = QFormLayout(g1)
        self.fmt = QComboBox()
        self.fmt.addItems(list(DR.SHEETS.keys()))
        self.fmt.setCurrentText(self.state.get("fmt", "A3"))
        self.scale = QComboBox()
        self.scale.setEditable(True)            # any scale can be typed, e.g. 1:7 or 1:12,5
        self.scale.setInsertPolicy(QComboBox.NoInsert)
        self.scale.addItem("Automatisch")
        self.scale.addItems([DR.fmt_scale(s) for s in DR.SCALE_LIST])
        self.scale.setToolTip("Maßstab wählen oder frei eintippen, z.B. 1:7, 1:12,5, 3:1 oder 2,5:1 - Enter übernimmt.")
        sc = self.state.get("scale", "auto")
        self.scale.setCurrentText("Automatisch" if sc == "auto" else DR.fmt_scale(sc))
        # list choice, Enter after typing, or leaving the field - never on every keystroke
        self.scale.activated.connect(lambda _i: self._scale_commit())
        self.scale.lineEdit().editingFinished.connect(self._scale_commit)
        f1.addRow("Format", self.fmt)
        f1.addRow("Maßstab", self.scale)
        left.addWidget(g1)
        g2 = QGroupBox("Ansichten (Projektionsmethode 1)")
        v2 = QVBoxLayout(g2)
        self.cb = {}
        for n in DR.ORTHO + ["Isometrie"]:
            c = QCheckBox(n)
            c.setChecked(n in self.state.get("want", []))
            v2.addWidget(c)
            self.cb[n] = c
        self.cb_hid = QCheckBox("Verdeckte Kanten")
        self.cb_hid.setChecked(self.state.get("hidden", True))
        self.cb_ctr = QCheckBox("Mittellinien an Kreisen")
        self.cb_ctr.setChecked(self.state.get("center", True))
        self.cb_dim = QCheckBox("Automatische Maße (Gesamtmaße, Ø)")
        self.cb_dim.setChecked(self.state.get("auto_dims", True))
        self.cb_bom = QCheckBox("Stückliste auf dem Blatt")
        self.cb_bom.setChecked(bool(self.state.get("bom")))
        for c in (self.cb_hid, self.cb_ctr, self.cb_dim, self.cb_bom):
            v2.addWidget(c)
        bc = DR.bom_cfg(self.state)
        self.bom_pos = QComboBox()
        self.bom_pos.addItems(DR.BOM_POS)
        self.bom_pos.setCurrentText(bc["pos"])
        self.bom_pos.setToolTip("Lage der Stückliste: neben dem Schriftfeld bis zum Blattrand, über bzw. unter dem Schriftfeld "
                                "(gleiche Breite) oder frei - dann mit der Maus ziehen und Breite wählen")
        self.bom_w = QDoubleSpinBox()
        self.bom_w.setRange(60, 400)
        self.bom_w.setDecimals(0)
        self.bom_w.setSuffix(" mm")
        self.bom_w.setValue(bc["w"])
        self.bom_w.setToolTip("Breite der Stückliste bei Lage 'frei'")
        self.bom_w.setEnabled(bc["pos"] == "frei")
        fb = QFormLayout()
        fb.addRow("Lage Stückliste", self.bom_pos)
        fb.addRow("Breite (frei)", self.bom_w)
        v2.addLayout(fb)
        self.bom_pos.currentTextChanged.connect(lambda _t: self._bom_changed())
        self.bom_w.valueChanged.connect(lambda _v: self._bom_changed())
        if self.bom_edit is not None:
            b = QPushButton("Stückliste bearbeiten ...")
            b.setToolTip("Stückliste frei ändern: Werte, eigene Zeilen und Spalten, Reihenfolge - Export Excel / PDF")
            b.clicked.connect(self._edit_bom)
            v2.addWidget(b)
        sec = self.state["section"]
        self.cb_sec = QCheckBox("Schnitt A-A")
        self.cb_sec.setChecked(bool(sec.get("on")))
        self.c_sec = QComboBox()
        self.c_sec.addItems(list(DR.SEC_MODES.keys()))
        self.c_sec.setCurrentIndex(0 if sec.get("mode", "Y") == "Y" else 1)
        self.s_sec = QDoubleSpinBox()
        self.s_sec.setRange(1, 99)
        self.s_sec.setDecimals(0)
        self.s_sec.setValue(float(sec.get("pct", 50)))
        self.s_sec.setSuffix(" % der Tiefe")
        v2.addWidget(self.cb_sec)
        v2.addWidget(self.c_sec)
        v2.addWidget(self.s_sec)
        b = QPushButton("Neu anordnen")
        b.setToolTip("Maßstab, Ansichten und automatische Maße neu berechnen.\nEigene Maße, Texte und Linien bleiben erhalten.")
        b.clicked.connect(self.relayout)
        v2.addWidget(b)
        left.addWidget(g2)
        g3 = QGroupBox("Schriftfeld")
        f3 = QFormLayout(g3)
        self.tb = {}
        tbs = self.state.setdefault("tb", {})
        for key, lab, default in (("benennung", "Benennung", doc.meta.get("benennung", "")),
                                  ("zeichnungsnr", "Zeichnungsnr.", doc.meta.get("zeichnungsnr", "")),
                                  ("werkstoff", "Werkstoff", doc.meta.get("werkstoff", "")),
                                  ("toleranz", "Allgemeintoleranz", "ISO 2768-mK"),
                                  ("oberflaeche", "Oberfläche", "ISO 1302"),
                                  ("gezeichnet", "Gezeichnet", "T. Pfeiffer"),
                                  ("bemerkung", "Bemerkung", doc.meta.get("bemerkung", "")),
                                  ("projekt", "Projekt", PJ.PRJ.name())):
            val = tbs.get(key, default) if key not in ("benennung", "zeichnungsnr", "werkstoff") else default
            if key == "projekt" and not str(val or "").strip():
                val = PJ.PRJ.name()                  # v7.5.0: always the current project unless typed otherwise
            e = QLineEdit(val)
            e.editingFinished.connect(lambda: self.rebuild())
            f3.addRow(lab, e)
            self.tb[key] = e
        left.addWidget(g3)
        g5 = QGroupBox("Schriftfeld - Lage und Größe")
        f5 = QFormLayout(g5)
        c = DR.tb_cfg(self.state)
        self.tb_pos = QComboBox()
        self.tb_pos.addItems(DR.TB_POS)
        self.tb_pos.setCurrentText(c["pos"])
        self.tb_w = QDoubleSpinBox()
        self.tb_w.setRange(150, 260)
        self.tb_w.setDecimals(0)
        self.tb_w.setSuffix(" mm")
        self.tb_w.setValue(c["w"])
        self.tb_bh = QDoubleSpinBox()
        self.tb_bh.setRange(12, 80)
        self.tb_bh.setDecimals(0)
        self.tb_bh.setSuffix(" mm")
        self.tb_bh.setValue(c["bem_h"])
        self.tb_bh.setToolTip("Höhe des Bemerkungsfeldes - Platz für handschriftliche Eintragungen")
        self.tb_tpl = QComboBox()                       # v7.3.0: which title block
        self.tb_tpl.setToolTip("Standard-Schriftfeld, keines (die eingefügte DWG bringt ihr eigenes mit) oder eines, das aus einer DWG / DXF "
                               "übernommen wurde. Felder mit Attributen (Benennung, Nummer, Maßstab ...) werden aus den Einträgen oben gefüllt.")
        self.tb_txt = QCheckBox("Feste Texte der Vorlage zeigen")
        self.tb_txt.setChecked(c.get("tpl_texts", True))
        self.tb_frame = QCheckBox("Blattrahmen zeichnen")
        self.tb_frame.setChecked(c.get("frame", True))
        f5.addRow("Schriftfeld", self.tb_tpl)
        f5.addRow(self.tb_txt)
        f5.addRow(self.tb_frame)
        self._fill_tb_tpl()
        self.tb_tpl.activated.connect(lambda _i: self._tb_tpl_chosen())
        self.tb_txt.toggled.connect(lambda _on: self._tb_opts())
        self.tb_frame.toggled.connect(lambda _on: self._tb_opts())
        self.tb_fld = QPushButton("Feld in Vorlage setzen ...")
        self.tb_fld.setToolTip("Danach in das Schriftfeld klicken: an dieser Stelle steht künftig Benennung, Nummer, Werkstoff ... - oder ein "
                               "alter Eintrag der Vorlage wird entfernt. Die Vorlage wird geändert und gilt so für alle Zeichnungen.")
        self.tb_fld.clicked.connect(self.tb_field_tool)
        f5.addRow(self.tb_fld)
        self.tb_fld.setEnabled(DR.tb_mode(self.state) == "tpl")
        f5.addRow("Position", self.tb_pos)
        f5.addRow("Breite", self.tb_w)
        f5.addRow("Höhe Bemerkung", self.tb_bh)
        hint = QLabel("Schriftfeld auch mit der Maus ziehen (dann Position 'frei').")
        hint.setWordWrap(True)
        hint.setStyleSheet("color:%s" % INV.T["muted"])
        f5.addRow(hint)
        self.tb_pos.currentTextChanged.connect(lambda _t: self._tb_changed())
        self.tb_w.valueChanged.connect(lambda _v: self._tb_changed())
        self.tb_bh.valueChanged.connect(lambda _v: self._tb_changed())
        left.addWidget(g5)
        g4 = QGroupBox("Speichern / Export")
        v4 = QVBoxLayout(g4)
        self.b_save = QPushButton("Speichern unter ...  (Strg+S)")
        self.b_save.setToolTip("Format wählen - Standard ist immer DWG")
        self.b_save.setStyleSheet("background:#0a84ff; color:white; font-weight:bold;")
        self.b_save.clicked.connect(lambda: self.export(None))
        v4.addWidget(self.b_save)
        a_s = QAction(self)
        a_s.setShortcut(QKeySequence.Save)
        a_s.triggered.connect(lambda: self.export(None))
        self.addAction(a_s)
        hb4 = QHBoxLayout()
        for ext in ("dwg", "dxf", "pdf", "svg", "png"):
            bt = QPushButton(ext.upper())
            bt.setToolTip("Direkt als %s speichern" % ext.upper())
            bt.clicked.connect(lambda _=False, e=ext: self.export(e))
            hb4.addWidget(bt)
        v4.addLayout(hb4)
        try:                                           # PA SchemaCAD 2.1.0: print the drawing (all sheets / this sheet / preview)
            import schemacad_print as _SP
            _SP.install_drawing(self, v4)
        except ImportError:
            pass
        left.addWidget(g4)
        left.addStretch(1)
        ok = QPushButton("Speichern und schließen" if getattr(self.doc, "standalone", False) else "Übernehmen und schließen")
        ok.clicked.connect(self.accept)
        left.addWidget(ok)
        lw = QWidget()
        lw.setLayout(left)
        sa = QScrollArea()
        sa.setWidget(lw)
        sa.setWidgetResizable(True)
        sa.setFixedWidth(330)
        main.addWidget(sa)
        right = QVBoxLayout()
        # v7.4.4: one slim tool row - the tools sit in a few menus by what they do (was four rows of buttons)
        tb = QToolBar()
        tb.setMovable(False)
        tb.setStyleSheet(
            "QToolBar{spacing:3px; padding:4px 6px; border:0; border-bottom:1px solid %(border)s;}"
            "QToolButton{padding:5px 11px; border:0; border-radius:7px;}"
            "QToolButton:hover{background:rgba(127,127,127,0.22);}"
            "QToolButton:checked{background:%(accent)s; color:white;}"
            "QToolButton::menu-indicator{image:none;}"
            "QToolBar QLabel{padding:0 2px 0 6px;}" % {"border": INV.T.get("border", "#46506a"), "accent": INV.T.get("accent", "#0a84ff")})
        self.grp = QActionGroup(self)
        self.acts = {}
        self.menu_btns = {}
        cids = {"select": None, "dim": "dr_dim", "balloon": "dr_balloon", "text": "dr_text",
                "line": "dr_line", "cline": "dr_cline", "measure": "dr_measure", "detail": "dr_detail"}
        for key, name, tip in TOOLS:
            a = QAction(name, self, checkable=True)
            a.setToolTip(tip)
            if cids.get(key):
                INV.bind(a, cids[key], name + " - " + tip)
            a.triggered.connect(lambda _=False, k=key: self.canvas.set_tool(k))
            self.grp.addAction(a)
            self.acts[key] = a
        self.acts["select"].setChecked(True)

        def plain(name, fn, tip=None):
            a_ = QAction(name, self)
            if tip:
                a_.setToolTip(tip)
            a_.triggered.connect(fn)
            return a_

        def group(title, items, tip):
            b = QToolButton()
            b.setText(title + "  \u25be")
            b.setToolTip(tip)
            b.setPopupMode(QToolButton.InstantPopup)
            b.setCheckable(True)
            m = QMenu(b)
            m.setToolTipsVisible(True)
            keys = []
            for it in items:
                if it is None:
                    m.addSeparator()
                elif isinstance(it, str):
                    m.addAction(self.acts[it])
                    keys.append(it)
                else:
                    m.addAction(it)
            b.setMenu(m)

            def sync(_on=False, b=b, title=title, keys=keys):
                act = next((self.acts[k] for k in keys if self.acts[k].isChecked()), None)
                b.setChecked(act is not None)
                b.setText((title + ": " + act.text() if act is not None else title) + "  \u25be")
            for k in keys:
                self.acts[k].toggled.connect(sync)
            b.clicked.connect(sync)
            tb.addWidget(b)
            self.menu_btns[title] = b
            return b
        tb.addAction(self.acts["select"])
        self.acts["select"].setText("Auswahl")
        self.act_holes_dummy = None
        group("Maß", ["dim", "fdim", "bdim", "cdim", "odim", None, "angle", "rad", "alen", None, "chamf", "hnote", "holes", None,
                      plain("Anordnen", self.arrange_dims, "Parallele Maße der gewählten Ansicht (sonst aller Ansichten) in gleichen Abständen "
                                                         "anordnen - kurze Maße innen, lange außen"),
                      plain("Maßstil ...", self.style_dialog, "Genauigkeit, Maßbegrenzung (Pfeil, Punkt, Schrägstrich), Schrifthöhe, "
                                                               "Abstand der Basismaße, Form der Positionsnummern")],
              "Maße: allgemein, frei, Basis-, Ketten-, Koordinatenmaß, Winkel, Radius, Bogenlänge, Fase, Bohrung / Gewinde, Bohrungstabelle, Anordnen, Maßstil")
        self.act_balq = plain("Pos.-Nr. aus Stückliste ...", self.balloons_from_bom,
                              "Positionsnummern von Hand verteilen, Zeile für Zeile aus der Stückliste: Zeilen wählen, dann für jede "
                              "Nummer die Stelle am Teil anklicken und die Nummer ablegen")
        self.act_autob = plain("Pos.-Nr. automatisch", self.auto_balloons,
                               "Positionsnummern für alle Zeilen der Stückliste auf einmal setzen (Baugruppenzeichnung)")
        self.act_pic = plain("Bild / PDF einfügen ...", lambda: self.insert_picture(),
                             "Ein Bild (PNG, JPG, BMP, TIF ...) oder eine PDF-Seite aufs Blatt setzen - danach verschieben, "
                             "Doppelklick ändert die Größe")
        group("Beschriften", ["balloon", self.act_balq, self.act_autob,
                              plain("Positionsnummern neu nummerieren", self.renumber_balloons,
                                    "Positionsnummern fortlaufend 1, 2, 3 ... von oben links - die Stückliste der Zeichnung folgt"),
                              plain("Positionsnummern ausrichten ...", lambda: self.align_balloons(),
                                    "Positionsnummern der gewählten Ansicht waagerecht / senkrecht in eine Reihe, auf Wunsch mit gleichen Abständen"),
                              plain("Stückliste bearbeiten ...", self._edit_bom,
                                    "Stückliste: Spalten, Reihenfolge, Sortieren, Neu nummerieren, eigene Zeilen, Zeilen ausblenden"),
                              None, "text", "leader", "gtab", None, self.act_pic, None,
                              plain("Änderungen ...", self.edit_rev,
                                    "Revisionstabelle: Änderungsindex, Text, Datum und Name - steht in der Blattecke gegenüber dem Schriftfeld")],
              "Positionsnummern, Stückliste, Texte, Hinweise, allgemeine Tabelle, Bilder, Revisionstabelle")
        group("Symbole", ["surf", "weld", "cater", "endfill", None, "fcf", "datum", "dtarget", "fid", None, "sym"],
              "Oberfläche, Schweißnaht, Schweißraupe, Nahtende, Form- und Lagetoleranz, Bezug, Bezugsstelle, Kennzeichnung, eigene Symbole")
        group("Mittellinien", ["cmark", "cline", "cbis", "pcirc", None,
                               plain("Automatische Mittellinien", self.auto_centerlines,
                                     "Mittelpunktmarkierung an allen Kreisen der gewählten Ansicht (sonst aller Ansichten)")],
              "Mittelpunktmarkierung, Mittellinie, Symmetrielinie, Lochkreis, automatische Mittellinien")
        self.cb_lt = QComboBox()
        self.cb_lt.addItems([n for _k, n in LINE_KINDS])
        self.cb_lt.setToolTip("Linienart für Linienzug, Rechteck und Kreis. Doppelklick auf eine gezeichnete Linie ändert sie nachträglich.")
        ltw = QWidget()
        lth = QHBoxLayout(ltw)
        lth.setContentsMargins(10, 4, 10, 4)
        lth.addWidget(QLabel("Linienart"))
        lth.addWidget(self.cb_lt, 1)
        wa = QWidgetAction(self)
        wa.setDefaultWidget(ltw)
        group("Skizze", [plain("Skizze erstellen (mit Abhängigkeiten) ...", self.sketch_new,
                               "Skizze auf dem Blatt wie in Inventor: Linien, Bögen, Kreise mit allen Abhängigkeiten (parallel, senkrecht, "
                               "tangential, gleich, symmetrisch, fest ...) und Skizzenmaßen. Die Kanten der Ansichten stehen als Bezug zur Verfügung."),
                         None, "hline", "rect", "circ", None, "line", wa],
              "Skizze mit Abhängigkeiten; von Hand zeichnen: Linienzug, Rechteck, Kreis, Linie - mit Linienart")
        a = plain("Ansicht hinzufügen ...", self.add_view,
                  "Weitere Ansicht aus beliebiger Richtung aufs Blatt setzen (auch Rück-, Unter-, rechte Seitenansicht, "
                  "Isometrien und die aktuelle Blickrichtung des 3D-Fensters) - mit eigenem Maßstab")
        self.act_model = plain("Modell einfügen ...", lambda: self.insert_model(),
                               "Ansichten eines 3D-Modells aus einer Datei aufs Blatt setzen (PA CAD Bauteil und Baugruppe, Inventor, STEP ...) - "
                               "mehrere Modelle auf einem Blatt sind möglich")
        rot_acts = [plain("Ansicht drehen 90° links", lambda: self.rotate_view(90.0), "Gewählte Ansicht um 90° gegen den Uhrzeigersinn drehen - "
                          "Maße, Texte und Positionsnummern der Ansicht drehen mit"),
                    plain("Ansicht drehen 90° rechts", lambda: self.rotate_view(-90.0), "Gewählte Ansicht um 90° im Uhrzeigersinn drehen"),
                    plain("Ansicht drehen 180°", lambda: self.rotate_view(180.0), "Gewählte Ansicht auf den Kopf stellen"),
                    plain("Ansicht drehen um Winkel ...", lambda: self.rotate_view(None), "Gewählte Ansicht um einen frei eingegebenen Winkel drehen")]
        align_acts = [plain("Ausrichtung lösen", lambda: self._align_sel(True), "Gewählte Ansicht von der Vorderansicht lösen - frei verschiebbar"),
                      plain("Ausrichtung wiederherstellen", lambda: self._align_sel(False), "Gewählte Ansicht wieder an der Vorderansicht ausrichten")]
        group("Ansichten", [a, self.act_model, None, "secview", "auxview", "detail", None] + rot_acts + [None] + align_acts + [None, "brk", "crop", "bo"],
              "Ansichten hinzufügen, Detail, Unterbrechung, Zuschnitt, Ausbruch, Modell aus Datei")
        self.act_plan_all = plain("DWG / DXF mit allen Blättern öffnen ...", lambda: self.insert_plan_all(),
                                  "Jedes Blatt (Layout) der DWG wird ein Blatt dieser Zeichnung - auch 20, 30 Blätter")
        self.act_plan = plain("DWG / DXF einfügen ...", lambda: self.insert_plan(),
                              "Eine DWG- oder DXF-Zeichnung als Ansicht aufs Blatt holen - verschieben, Maßstab ändern, mit Maß und Text ergänzen")
        group("DWG", [self.act_plan_all, self.act_plan,
                      plain("Plan aus PA Schematic einfügen ...", self.insert_schematic,
                            "Blockschaltbild, Rack, Elektroplan aus PA Schematic (auch EasySchematic, Stardraw, Q-SYS) - so wie PA Schematic "
                            "ihn zeigt, in einzelnen Elementen: ändern, verschieben, messen"),
                      plain("PDF-Zeichnung einfügen ...", self.insert_pdf_vector,
                            "Eine PDF-Zeichnung in einzelnen Elementen aufs Blatt holen: Linien, Kreise, Bögen, Flächen und Texte - "
                            "änderbar und messbar (nicht als Bild)"),
                      plain("DWG auflösen", lambda: self.explode_plan(),
                            "Die eingefügte DWG / DXF in einzelne Elemente zerlegen: jede Linie, jede Fläche und jeder Text lässt sich danach "
                            "einzeln anklicken, verschieben und löschen. Gewählte DWG-Ansicht, sonst alle.")],
              "DWG / DXF / PDF einfügen und in einzelne Elemente auflösen")
        tb.addAction(self.acts["measure"])
        tb.addAction(self.acts["stamp"])
        tb.addSeparator()
        tb.addWidget(QLabel("Blatt"))
        self.cb_sheet = QComboBox()
        self.cb_sheet.setToolTip("Blatt der Zeichnung wählen - jedes Blatt hat eigenes Format, eigene Ansichten und Maße")
        self.cb_sheet.activated.connect(self.goto_sheet)
        tb.addWidget(self.cb_sheet)
        tb.addAction(plain("+", self.add_sheet, "Neues leeres Blatt anhängen - Ansichten mit 'Ansicht hinzufügen' oder den Ankreuzfeldern links"))
        tb.addAction(plain("\u2212", self.del_sheet, "Dieses Blatt löschen (das letzte Blatt bleibt)"))
        tb.addSeparator()
        for name, fn, key in (("Löschen", self._del_sel, None), ("Rückgängig", self.do_undo, "undo"),
                              ("Alles zoomen", lambda: self.canvas.fit(), "dr_fit")):
            a = QAction(name, self)
            if key:
                INV.bind(a, key)
            a.triggered.connect(fn)
            tb.addAction(a)
        if getattr(self.doc, "standalone", False):
            tb.addSeparator()
            group("Speichern", [plain("Zeichnung speichern", lambda: self.save_zng(),
                                      "Als PA-CAD-Zeichnung (*.pacadzng) speichern - bleibt mit Ansichten, Maßen und Handzeichnung bearbeitbar"),
                                plain("Speichern unter ...", lambda: self.save_zng(ask=True))], "Zeichnung speichern")
        right.addWidget(tb)
        self.comp_names = None           # set by the assembly window: [(id, name)] - parts can be hidden per view
        self.bom_points = None           # set by the assembly window: [{"file", "name", "p"}]
        self.bal_queue = []              # v7.4.4: numbers still to set with 'Pos.-Nr. aus Stueckliste'
        self.stamp_cur = None            # v7.4.4: (base, colour, size mm, rotation) of the stamp that is being set
        self.canvas = DrawCanvas(self)
        right.addWidget(self.canvas, 1)
        self.lbl = QLabel(TOOLS[0][2])
        self.lbl.setStyleSheet("padding:4px; color:%s;" % INV.T["status"])
        right.addWidget(self.lbl)
        rw = QWidget()
        rw.setLayout(right)
        main.addWidget(rw, 1)
        self.fmt.currentTextChanged.connect(lambda _t: self.relayout())
        for c in list(self.cb.values()) + [self.cb_dim]:
            c.toggled.connect(lambda _on: self.relayout())
        self.cb_hid.toggled.connect(lambda _on: self.relayout())
        self.cb_ctr.toggled.connect(lambda _on: self._flags())
        self.cb_bom.toggled.connect(lambda _on: self._flags())
        self.cb_sec.toggled.connect(lambda _on: self.relayout())
        self.c_sec.currentIndexChanged.connect(lambda _i: self.relayout())
        self.s_sec.editingFinished.connect(lambda: self.cb_sec.isChecked() and self.relayout())
        self._fill_sheets()
        if self.shape is None:                   # v7.1.0: no open model - the automatic views of the open part do not apply
            for c in list(self.cb.values()) + [self.cb_dim, self.cb_sec]:
                c.blockSignals(True)
                c.setChecked(False)
                c.setEnabled(False)
                c.setToolTip("Ohne geöffnetes Modell: Ansichten mit 'Modell einfügen ...' aufs Blatt setzen")
                c.blockSignals(False)
            for st_ in self.sheets:
                st_["manual"] = True
                st_["want"] = []
                st_["auto_dims"] = False
        if not self.state.get("views"):
            self.relayout(push=False)
        else:
            self.rebuild()

    # ---- helpers
    def hint(self, text):
        self.lbl.setText(text)

    def select_tool(self):
        self.acts["select"].setChecked(True)
        self.canvas.set_tool("select")

    # ---- v7.1.0: drawing without an open model, models from files, own drawing file
    def line_kind(self):
        return LINE_KINDS[self.cb_lt.currentIndex()][0]

    def models(self):
        out = []
        states = list(self.sheets)
        if 0 <= self.cur < len(states):
            states[self.cur] = self.state            # the sheet being edited (undo and relayout replace the object)
        for st in states:
            for v in st.get("views", []):
                if v.get("model") and v["model"] not in out:
                    out.append(v["model"])
        return out

    def insert_model(self, path=None, kinds=None, scale=None):
        """views of a model file on the sheet: front, top, side, isometric - arranged like the automatic drawing"""
        flt = "3D-Modelle (*.pacad *.pacadasm *.ipt *.iam *.step *.stp *.iges *.igs *.stl *.brep *.brp *.3ds *.obj *.skp *.gsm);;Alle Dateien (*)"
        if not path:
            path, _ = QFileDialog.getOpenFileName(self, "Modell einfügen", PJ.PRJ.start_dir("3d"), flt)
        if not path:
            return None
        path = os.path.normpath(os.path.abspath(path))
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            shape = DR.model_shape(path)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Modell einfügen", "Das Modell ließ sich nicht laden:\n%s" % e)
            return None
        QApplication.restoreOverrideCursor()
        names = ["Vorderansicht", "Draufsicht", "Seitenansicht von links", "Isometrie"]
        if kinds is None:
            d = QDialog(self)
            d.setWindowTitle("Modell einfügen - %s" % os.path.basename(path))
            f = QFormLayout(d)
            cbs = {}
            for n in names:
                cbs[n] = QCheckBox(n)
                cbs[n].setChecked(True)
                f.addRow(cbs[n])
            sc = QComboBox()
            sc.setEditable(True)
            sc.addItem("passend zum Blatt")
            sc.addItems([DR.fmt_scale(x) for x in DR.SCALE_LIST])
            f.addRow("Maßstab", sc)
            f.addRow(QLabel("Weitere Ansichten desselben Modells: 'Ansicht hinzufügen ...'.\n"
                            "Jede Ansicht lässt sich danach frei verschieben, Doppelklick ändert Maßstab und Kanten."))
            bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            bb.accepted.connect(d.accept)
            bb.rejected.connect(d.reject)
            f.addRow(bb)
            self._model_dlg = d
            d.w = {"views": cbs, "scale": sc}
            if d.exec() != QDialog.Accepted:
                return None
            kinds = [n for n in names if cbs[n].isChecked()]
            scale = None if sc.currentText().startswith("passend") else DR.parse_scale(sc.currentText())
        if not kinds:
            return None
        st = self.state
        hid = st.get("hidden", True)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            geo = {k: DR.project(shape, k, hid if k != "Isometrie" else False) for k in kinds}
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Modell einfügen", "Die Ansichten ließen sich nicht berechnen:\n%s" % e)
            return None
        QApplication.restoreOverrideCursor()
        left, right, bottom, top = DR._frame(st["fmt"])
        res_b, res_t = DR.tb_reserved(st)
        gap = 18.0
        aw, ah = right - left - 30, top - bottom - res_b - res_t - 30
        fv, tv, sv, iv = (geo.get(n) for n in names)

        def need(s):
            w = sum(g.w * s for g in (fv, sv) if g) + (gap if (fv and sv) else 0)
            if iv:
                w += (gap if (fv or sv) else 0) + iv.w * s
            h = max([g.h * s for g in (fv, sv, iv) if g] or [0])
            if tv:
                h += (gap if h else 0) + tv.h * s
                w = max(w, tv.w * s)
            return w, h
        if scale is None:
            scale = DR.SCALES[-1]
            for n_, d_ in DR.SCALES:
                w_, h_ = need(n_ / d_)
                if w_ <= aw and h_ <= ah:
                    scale = (n_, d_)
                    break
        s = scale[0] / scale[1]
        w_, h_ = need(s)
        x = left + 15 + max(0.0, (aw - w_) / 2)
        ytop = top - res_t - 15 - max(0.0, (ah - h_) / 2)
        rowh = max([g.h * s for g in (fv, sv, iv) if g] or [0])
        ids = {x_["id"] for x_ in st["views"]}
        self.push_undo()
        made = []
        stem = os.path.splitext(os.path.basename(path))[0]
        other = self.shape is not None or any(m_ != path for m_ in self.models())     # several models: the label names the file

        def put(kind, g, px, py):
            n = 1
            while "M%d" % n in ids:
                n += 1
            ids.add("M%d" % n)
            v = {"kind": kind, "added": True, "free": True, "id": "M%d" % n, "model": path, "s": [scale[0], scale[1]],
                 "label": ("%s - %s" % (stem, kind)) if other else kind, "ox": px - g.bbox[0] * s, "oy": py - g.bbox[1] * s}
            st["views"].append(v)
            made.append(v)
        if fv:
            put("Vorderansicht", fv, x, ytop - rowh)
        if tv:
            put("Draufsicht", tv, x, ytop - rowh - (gap if rowh else 0) - tv.h * s)
        if fv:
            x += fv.w * s + gap
        if sv:
            put("Seitenansicht von links", sv, x, ytop - rowh)
            x += sv.w * s + gap
        if iv:
            put("Isometrie", iv, x, ytop - rowh)
        st["manual"] = True
        if self.shape is None and len(self.models()) == 1:
            st["scale"] = [scale[0], scale[1]]                           # the first model sets the scale in the title block
            st["scale_used"] = [scale[0], scale[1]]
            self.scale.blockSignals(True)
            self.scale.setCurrentText(DR.fmt_scale(scale))
            self.scale.blockSignals(False)
        try:                                                              # title block from the model, where still empty
            inf = MODEL_INFO(path) if MODEL_INFO else {}
            for key, val in (("benennung", inf.get("name") or stem), ("werkstoff", inf.get("material"))):
                if val and key in self.tb and not self.tb[key].text().strip():
                    self.tb[key].setText(str(val))
            if self.mp is None and inf.get("mass"):
                self.mp = {"mass_kg": float(inf["mass"])}
        except Exception:
            pass
        self.rebuild()
        self.select_tool()
        self.hint("%d Ansichten von '%s' eingefügt (Maßstab %s) - mit der Maus verschieben, Doppelklick bearbeitet." % (len(made), stem, DR.fmt_scale(scale)))
        return made

    EXPLODE_MAX = 25000

    EXPLODE_AUTO = 8000
    ASK_OWN = True

    def explode_plan(self, vid=None, quiet=False, limit=None):
        """v7.4.3: break a DWG view up into single elements (lines, areas, texts) that are selected, moved and deleted one by one"""
        st = self.state
        sel = getattr(self.canvas, "sel", None)
        if vid is None and isinstance(sel, tuple) and sel and sel[0] == "view":
            vid = sel[1]
        views = [v for v in st["views"] if v["kind"] == "Plan" and (vid is None or v["id"] == vid)]
        if not views:
            if not quiet:
                QMessageBox.information(self, "DWG auflösen", "Auf diesem Blatt liegt keine eingefügte DWG / DXF.")
            return 0
        total = 0
        todo = []
        for v in views:
            try:
                g = DR.plan_geom(v["dwg"], v.get("layout"))
            except Exception as e:
                if not quiet:
                    QMessageBox.warning(self, "DWG auflösen", str(e))
                continue
            n = len(g.visible) + len(g.thin) + len(g.fills) + len(g.texts)
            total += n
            todo.append((v, g))
        if total > (self.EXPLODE_MAX if limit is None else limit):
            if not quiet:
                QMessageBox.information(self, "DWG auflösen", "Die Zeichnung hat %d Elemente - mehr als %d lassen sich als Einzelelemente nicht "
                                        "flüssig bearbeiten. Sie bleibt als eine Ansicht." % (total, self.EXPLODE_MAX))
            return 0
        if not todo:
            return 0
        self.push_undo()
        for v, g in todo:
            s_ = DR.view_scale(st, v)
            ox, oy = v["ox"], v["oy"]
            q = lambda p: [round(ox + p[0] * s_, 4), round(oy + p[1] * s_, 4)]
            for cs, fn in getattr(g, "images", []):
                st["annos"].append({"t": "img", "pts": [q(p) for p in cs], "file": fn})
            for pl in g.fills:
                st["annos"].append({"t": "fill", "pts": [q(p) for p in pl]})
            for kind, lst in (("thick", g.visible), ("thin", g.thin)):
                for pl in lst:
                    if len(pl) == 2:
                        st["annos"].append({"t": "line", "p1": q(pl[0]), "p2": q(pl[1]), "kind": kind})
                    else:
                        st["annos"].append({"t": "pl", "pts": [q(p) for p in pl], "kind": kind})
            for x, y, txt, h, ha, rot in g.texts:
                if h * s_ >= 0.6:
                    st["annos"].append({"t": "text", "x": round(ox + x * s_, 4), "y": round(oy + y * s_, 4), "s": txt, "h": round(h * s_, 3),
                                        "ha": ha, "rot": rot})
            st["views"] = [x for x in st["views"] if x["id"] != v["id"]]
        self.canvas.sel = None
        self.rebuild()
        self.select_tool()
        self.hint("DWG in %d einzelne Elemente aufgelöst - jede Linie, Fläche und jeder Text lässt sich anklicken, verschieben und mit Entf "
                  "löschen. Rückgängig stellt die Ansicht wieder her." % total)
        return total

    def insert_plan(self, path=None, layout=None):
        """v7.2.0: a DWG / DXF drawing (one of its sheets) as a view on this sheet"""
        if not path:
            path, _ = QFileDialog.getOpenFileName(self, "DWG / DXF einfügen", PJ.PRJ.start_dir("zng"),
                                                  "Zeichnungen (*.dwg *.dxf *.pacadplan);;Alle Dateien (*)")
        if not path:
            return None
        path = os.path.normpath(os.path.abspath(path))
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            ddoc = DR.PLAN_LOADER(path)
            lays = [x for x in DR.plan_layouts(ddoc) if x[1] > 0]
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "DWG / DXF einfügen", "Die Zeichnung ließ sich nicht lesen:\n%s" % e)
            return None
        QApplication.restoreOverrideCursor()
        if layout is None:
            papers = [n for n, c in lays if n != "Model" and c > 1]
            if len(lays) > 1 and papers:
                names = papers + (["Model"] if any(n == "Model" for n, _c in lays) else [])
                layout, ok = QInputDialog.getItem(self, "DWG / DXF einfügen", "Blatt der Zeichnung:", names, 0, False)
                if not ok:
                    return None
            else:
                layout = lays[0][0] if lays else "Model"
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            g = DR.plan_geom(path, layout)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "DWG / DXF einfügen", str(e))
            return None
        QApplication.restoreOverrideCursor()
        st = self.state
        left, right, bottom, top = DR._frame(st["fmt"])
        res_b, res_t = DR.tb_reserved(st)
        aw, ah = right - left - 16, top - bottom - res_b - res_t - 16
        scale = DR.SCALE_LIST[-1]
        for n_, d_ in ([(1, 1)] if layout != "Model" else []) + list(DR.SCALE_LIST):
            if g.w * n_ / d_ <= aw and g.h * n_ / d_ <= ah:
                scale = (n_, d_)
                break
        own = layout != "Model" and self.shape is None and not st["views"] and st.get("fmt")     # v7.3.0: sheet with its own title block
        ms_sheet = bool(not own and layout == "Model" and self.shape is None and not st["views"] and DR.plan_is_sheet(g) and DR.plan_sheet_fit(g))
        own_all = getattr(self, "_own_all", None)  # SchemaCAD 2.0.1: one answer for all sheets of a DWG
        if (own or ms_sheet) and own_all is False:
            own, ms_sheet = False, False
        elif (own or ms_sheet) and self.ASK_OWN and own_all is None:      # v7.4.3: ask before the title block of the drawing replaces the one of PA CAD
            r = QMessageBox.question(self, "DWG in Zeichnung öffnen",
                                     "Die Zeichnung '%s' bringt ihr eigenes Blatt mit Rahmen und Schriftfeld mit.\n\n"
                                     "Soll das Schriftfeld der Zeichnung das Schriftfeld von PA CAD ersetzen?\n\n"
                                     "Ja: Die Zeichnung wird komplett übernommen - ihr Blatt, ihr Rahmen, ihr Schriftfeld, in einzelnen Elementen.\n"
                                     "Nein: Die Zeichnung kommt als Ansicht auf ein Blatt mit dem Schriftfeld von PA CAD." % os.path.splitext(os.path.basename(path))[0],
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
            if getattr(self, "_multi", False):
                self._own_all = r == QMessageBox.Yes
            if r != QMessageBox.Yes:
                own, ms_sheet = False, False
        if own:
            inpl = g.bbox[0] >= -1 and g.bbox[1] >= -1          # drawn in sheet coordinates: keep them, the margins stay as they were
            ex, ey = (g.bbox[2], g.bbox[3]) if inpl else (g.w, g.h)
            fit = [f_ for f_ in ("A4", "A3", "A2", "A1", "A0") if DR.SHEETS[f_][0] >= ex - 1 and DR.SHEETS[f_][1] >= ey - 1]
            if fit and inpl and ex < 0.8 * DR.SHEETS[fit[0]][0] and ey < 0.8 * DR.SHEETS[fit[0]][1]:
                inpl = False
            if fit:
                st["fmt"] = fit[0]
                scale = (1, 1)
                self.fmt.blockSignals(True)
                self.fmt.setCurrentText(fit[0])
                self.fmt.blockSignals(False)
            c_ = DR.tb_cfg(st)
            c_["mode"], c_["frame"] = "none", False
            left, right, bottom, top = 0.0, DR.SHEETS[st["fmt"]][0], 0.0, DR.SHEETS[st["fmt"]][1]
            res_b = res_t = 0.0
            aw, ah = right - left, top - bottom
            if not fit:
                scale = next(((n_, d_) for n_, d_ in DR.SCALE_LIST if g.w * n_ / d_ <= aw and g.h * n_ / d_ <= ah), DR.SCALE_LIST[-1])
        own_ms = False                              # v7.4.3: a whole sheet drawn in the model space (frame + title block)
        if ms_sheet:
            fs = DR.plan_sheet_fit(g)
            if fs:
                own = own_ms = True
                fit = [fs[0]]
                inpl = False
                st["fmt"], scale = fs[0], fs[1]
                self.fmt.blockSignals(True)
                self.fmt.setCurrentText(fs[0])
                self.fmt.blockSignals(False)
                c_ = DR.tb_cfg(st)
                c_["mode"], c_["frame"] = "none", False
                left, right, bottom, top = 0.0, DR.SHEETS[st["fmt"]][0], 0.0, DR.SHEETS[st["fmt"]][1]
                res_b = res_t = 0.0
                aw, ah = right - left, top - bottom
        s = scale[0] / scale[1]
        ids = {x["id"] for x in st["views"]}
        n = 1
        while "P%d" % n in ids:
            n += 1
        self.push_undo()
        stem = os.path.splitext(os.path.basename(path))[0]
        v = {"kind": "Plan", "added": True, "free": True, "id": "P%d" % n, "dwg": path, "layout": layout, "s": [scale[0], scale[1]],
             "label": stem + ("" if layout == "Model" else " - " + layout), "hidden": False,
             "ox": left + 8 + max(0.0, (aw - g.w * s) / 2) - g.bbox[0] * s, "oy": bottom + res_b + 8 + max(0.0, (ah - g.h * s) / 2) - g.bbox[1] * s}
        if own:
            v["ox"], v["oy"] = (aw - g.w * s) / 2 - g.bbox[0] * s, (ah - g.h * s) / 2 - g.bbox[1] * s
            if fit and inpl:
                v["ox"] = v["oy"] = 0.0
            v["label"] = ""
        st["views"].append(v)
        st["manual"] = True
        if self.shape is None and len(st["views"]) == 1:
            st["scale"] = [scale[0], scale[1]]
            st["scale_used"] = [scale[0], scale[1]]
            self.scale.blockSignals(True)
            self.scale.setCurrentText(DR.fmt_scale(scale))
            self.scale.blockSignals(False)
            if "benennung" in self.tb and not self.tb["benennung"].text().strip():
                self.tb["benennung"].setText(stem)
        if own:                                     # entries of the old title block into the fields on the left
            try:
                ddoc = DR.PLAN_LOADER(path)
                cs = sorted(DR.tb_candidates(ddoc, layout), key=lambda c_: -c_[4])
                if cs:
                    for t_ in DR.tb_from_plan(ddoc, layout, cs[0][0])["texts"]:
                        key = DR.tb_field(t_[6]) if t_[6] else None
                        if key in self.tb and t_[2].strip():
                            self.tb[key].setText(t_[2].strip())
            except Exception:
                pass
        self._fill_tb_tpl()
        self.rebuild()
        self.select_tool()
        if own:
            n_el = self.explode_plan(v["id"], quiet=True, limit=self.EXPLODE_AUTO)     # v7.4.3: as single elements
            self.hint("Blatt '%s' der Zeichnung '%s' geöffnet (%s, Maßstab %s) - mit seinem eigenen Rahmen und Schriftfeld; das Standard-Schriftfeld "
                      "ist ausgeschaltet (links unter Schriftfeld wieder einschaltbar). %s"
                      % (layout, stem, st["fmt"], DR.fmt_scale(scale),
                         ("Die Zeichnung liegt in %d einzelnen Elementen vor: anklicken, verschieben, Entf löscht." % n_el) if n_el else
                         "Die Zeichnung ist eine Ansicht (zu viele Elemente für Einzelteile) - 'DWG auflösen' zerlegt sie trotzdem."))
        else:
            self.hint("Zeichnung '%s' (%s) als Ansicht eingefügt, Maßstab %s - verschieben mit der Maus, Maße mit dem Werkzeug Maß."
                      % (stem, layout, DR.fmt_scale(scale)))
        return v

    @staticmethod
    def plan_sheets(ddoc):
        """sheets (paper space layouts) of a DWG / DXF in tab order that carry a drawing; none -> the model space"""
        try:
            names = list(ddoc.layouts.names_in_taborder())
        except Exception:
            names = [l.name for l in ddoc.layouts]
        cnt = dict(DR.plan_layouts(ddoc))
        out = [n for n in names if n != "Model" and cnt.get(n, 0) > 1]
        return out or ["Model"]

    def insert_plan_all(self, path=None):
        """SchemaCAD 2.0.1: a DWG / DXF with ALL its sheets - every layout becomes a sheet of this drawing"""
        if not path:
            path, _ = QFileDialog.getOpenFileName(self, "DWG / DXF mit allen Blättern öffnen", PJ.PRJ.start_dir("zng"),
                                                  "Zeichnungen (*.dwg *.dxf *.pacadplan);;Alle Dateien (*)")
        if not path:
            return 0
        path = os.path.normpath(os.path.abspath(path))
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            ddoc = DR.PLAN_LOADER(path)
            lays = self.plan_sheets(ddoc)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "DWG / DXF", "Die Zeichnung ließ sich nicht lesen:\n%s" % e)
            return 0
        QApplication.restoreOverrideCursor()
        if self.state.get("views") or self.shape is not None:      # sheet in use: the DWG starts on a new sheet
            self.add_sheet()
        first = self.cur
        prog = QProgressDialog("Blätter werden übernommen ...", "Abbrechen", 0, len(lays), self) if len(lays) > 2 else None
        if prog is not None:
            prog.setWindowTitle("DWG mit %d Blättern" % len(lays))
            prog.setWindowModality(Qt.WindowModal)
            prog.setMinimumDuration(0)
        self._multi, self._own_all = True, None
        done, bad = 0, []
        try:
            for i, L in enumerate(lays):
                if prog is not None:
                    prog.setValue(i)
                    prog.setLabelText("Blatt %d von %d: %s" % (i + 1, len(lays), L))
                    QApplication.processEvents()
                    if prog.wasCanceled():
                        break
                if done:
                    self.add_sheet()
                self.state["name"] = "" if L == "Model" else L
                try:
                    v = self.insert_plan(path, L)
                except Exception as e:
                    v = None
                    bad.append("%s: %s" % (L, e))
                if v is None and L not in [b.split(":")[0] for b in bad]:
                    bad.append(L)
                done += 1
        finally:
            self._multi, self._own_all = False, None
            if prog is not None:
                prog.setValue(len(lays))
        self._fill_sheets()
        self.goto_sheet(first)
        stem = os.path.splitext(os.path.basename(path))[0]
        self.hint("'%s': %d Blätter übernommen - Blatt wechseln mit der Auswahl 'Blatt' links (Name des Blatts aus der DWG steht dabei)." % (stem, done)
                  + ((" Nicht übernommen: " + ", ".join(bad)) if bad else ""))
        return done

    def save_zng(self, ask=False, path=None):
        """save the drawing as its own file (*.pacadzng)"""
        self._to_doc()
        path = path or (None if ask else self.doc.path)
        if not path:
            base = (self.tb["zeichnungsnr"].text() or "Zeichnung").replace(" ", "_")
            path, _ = QFileDialog.getSaveFileName(self, "Zeichnung speichern  [Projekt: %s]" % PJ.PRJ.name(),
                                                  os.path.join(PJ.PRJ.start_dir("zng"), base + ZNG_EXT), "PA-CAD-Zeichnung (*%s)" % ZNG_EXT)
            if not path:
                return None
            if not path.lower().endswith(ZNG_EXT):
                path += ZNG_EXT
        try:
            self.doc.save(path)
        except Exception as e:
            QMessageBox.critical(self, "Zeichnung", "Speichern fehlgeschlagen:\n%s" % e)
            return None
        self.hint("Gespeichert: %s" % path)
        return path

    def _to_doc(self):
        self.info()
        self.sheets[self.cur] = self.state
        d0 = copy.deepcopy(self.sheets[0])
        if len(self.sheets) > 1:
            d0["more"] = copy.deepcopy(self.sheets[1:])
        self.doc.drawing = d0
        self.doc.meta["benennung"] = self.tb["benennung"].text()
        self.doc.meta["zeichnungsnr"] = self.tb["zeichnungsnr"].text()
        self.doc.meta["bemerkung"] = self.tb["bemerkung"].text()
        if "werkstoff" in self.tb:
            self.doc.meta["werkstoff"] = self.tb["werkstoff"].text()

    # ---- helpers
    def info(self):
        info = {k: e.text() for k, e in self.tb.items()}
        info["masse"] = (self.num(self.mp["mass_kg"], 2) + " kg") if self.mp else ""
        self.state["tb"] = dict(info)
        info["bom"] = self.bom
        info["bom"] = self._bom_mapped()
        info["blatt"] = "%d/%d" % (self.cur + 1, len(self.sheets))
        return info

    # ---- v5.7.0: several sheets
    def _fill_sheets(self):
        self.cb_sheet.blockSignals(True)
        self.cb_sheet.clear()
        for i, st in enumerate(self.sheets):
            nm = st.get("name") or ""                # SchemaCAD 2.0.1: name of the sheet (e.g. layout of a DWG)
            self.cb_sheet.addItem("%d / %d  %s(%s)" % (i + 1, len(self.sheets), (nm + "  ") if nm else "", st.get("fmt", "")))
        self.cb_sheet.setCurrentIndex(self.cur)
        self.cb_sheet.blockSignals(False)

    def _sync_controls(self):
        """controls on the left show the state of the current sheet"""
        st = self.state
        ws = [self.fmt, self.scale, self.cb_hid, self.cb_ctr, self.cb_dim, self.cb_bom, self.cb_sec] + list(self.cb.values())
        for w in ws:
            w.blockSignals(True)
        self.fmt.setCurrentText(st.get("fmt", "A3"))
        sc = st.get("scale", "auto")
        self.scale.setCurrentText("Automatisch" if sc == "auto" else DR.fmt_scale(sc))
        for n, c in self.cb.items():
            c.setChecked(n in st.get("want", []))
        self.cb_hid.setChecked(st.get("hidden", True))
        self.cb_ctr.setChecked(st.get("center", True))
        self.cb_dim.setChecked(st.get("auto_dims", True))
        self.cb_bom.setChecked(bool(st.get("bom")))
        self.cb_sec.setChecked(bool((st.get("section") or {}).get("on")))
        for w in ws:
            w.blockSignals(False)
        for fn in (self.sync_bom_controls, self.sync_tb_controls):
            try:
                fn()
            except Exception:
                pass

    def goto_sheet(self, i):
        if not (0 <= i < len(self.sheets)):
            return
        self.sheets[self.cur] = self.state
        self.cur = i
        self.state = self.sheets[i]
        self.undo = []
        self.canvas.sel = None
        self.canvas.pick = []
        self._sync_controls()
        self._fill_sheets()
        self.rebuild()
        self.canvas.fit()

    def add_sheet(self):
        st = DR.new_state()
        st["fmt"] = self.state.get("fmt", "A3")
        st["want"] = []
        st["manual"] = True
        st["auto_dims"] = False
        st["tbl"] = copy.deepcopy(self.state.get("tbl", st["tbl"]))
        st["tb"] = dict(self.state.get("tb", {}))
        self.sheets[self.cur] = self.state
        self.sheets.append(st)
        self.goto_sheet(len(self.sheets) - 1)
        self.hint("Blatt %d angelegt - Ansichten mit 'Ansicht hinzufügen ...' oder den Ankreuzfeldern links aufs Blatt setzen." % len(self.sheets))

    def del_sheet(self):
        if len(self.sheets) < 2:
            QMessageBox.information(self, "Blatt", "Das letzte Blatt kann nicht gelöscht werden.")
            return
        if QMessageBox.question(self, "Blatt löschen", "Blatt %d mit allen Ansichten und Maßen löschen?" % (self.cur + 1)) != QMessageBox.Yes:
            return
        del self.sheets[self.cur]
        self.cur = min(self.cur, len(self.sheets) - 1)
        self.state = self.sheets[self.cur]
        self.goto_sheet(self.cur)

    def all_sheets(self):
        """rendered sheets of the whole drawing (for the PDF with all pages)"""
        out = []
        keep = (self.cur, self.state)
        self.sheets[self.cur] = self.state
        try:
            for i, st in enumerate(self.sheets):
                self.cur, self.state = i, st
                out.append(DR.build_sheet(self.shape, st, self.info()))
        finally:
            self.cur, self.state = keep
            self.info()
        return out

    # ---- v5.7.0: revision table
    def edit_rev(self):
        d = QDialog(self)
        d.setWindowTitle("Änderungen (Revisionstabelle)")
        d.resize(620, 320)
        v = QVBoxLayout(d)
        t = QTableWidget(8, 4)
        t.setHorizontalHeaderLabels(["Index", "Änderung", "Datum", "Name"])
        t.setColumnWidth(0, 60)
        t.setColumnWidth(1, 300)
        rows = self.state.get("rev") or []
        for i, r in enumerate(rows[:8]):
            for j in range(4):
                t.setItem(i, j, QTableWidgetItem(str(r[j]) if j < len(r) else ""))
        v.addWidget(t)
        lab = QLabel("Leere Zeilen werden nicht gezeigt. Die Tabelle steht in der Blattecke gegenüber dem Schriftfeld und gilt für dieses Blatt.")
        lab.setStyleSheet("color:#8e8e93;")
        lab.setWordWrap(True)
        v.addWidget(lab)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        v.addWidget(bb)
        d.table = t
        self._rev_dlg = d
        if d.exec() != QDialog.Accepted:
            return
        new = []
        for i in range(t.rowCount()):
            r = [(t.item(i, j).text().strip() if t.item(i, j) else "") for j in range(4)]
            if any(r):
                new.append(r)
        self.push_undo()
        self.state["rev"] = new
        self.rebuild()

    def push_undo(self):
        self.undo.append(copy.deepcopy(self.state))
        self.undo = self.undo[-60:]

    def do_undo(self):
        if self.undo:
            self.state = self.undo.pop()
            self.rebuild()

    def _edit_bom(self):
        new = self.bom_edit(self)
        if new is not None:
            self.bom = new
            if not self.cb_bom.isChecked():
                self.cb_bom.setChecked(True)
            else:
                self._flags()

    def _flags(self):
        self.state["center"] = self.cb_ctr.isChecked()
        self.state["bom"] = self.cb_bom.isChecked()
        self.rebuild()

    def _scale_commit(self):
        txt = self.scale.currentText().strip()
        cur = self.state.get("scale", "auto")
        new = "auto" if (not txt or txt.lower().startswith("auto")) else DR.parse_scale(txt)
        if new is not None and new == cur:
            return
        self.relayout()

    def relayout(self, push=True):
        if push:
            self.push_undo()
        st = self.state
        st["fmt"] = self.fmt.currentText()
        sc = self.scale.currentText().strip()
        if not sc or sc.lower().startswith("auto"):
            st["scale"] = "auto"
        else:
            val = DR.parse_scale(sc)
            if val is None:
                QMessageBox.warning(self, "Maßstab", "\"%s\" ist kein Maßstab.\nBeispiele: 1:7   1:12,5   3:1   2,5:1" % sc)
                return
            st["scale"] = val
            self.scale.setCurrentText(DR.fmt_scale(val))
        st["want"] = [n for n, c in self.cb.items() if c.isChecked()]
        st["hidden"] = self.cb_hid.isChecked()
        st["center"] = self.cb_ctr.isChecked()
        st["auto_dims"] = self.cb_dim.isChecked()
        st["bom"] = self.cb_bom.isChecked()
        st["section"] = {"on": self.cb_sec.isChecked(), "pct": self.s_sec.value(),
                         "mode": DR.SEC_MODES[self.c_sec.currentText()]}
        try:
            DR.auto_layout(self.shape, st)
        except Exception as e:
            QMessageBox.critical(self, "Zeichnung", "Ableitung fehlgeschlagen:\n%s" % e)
            return
        self.rebuild()

    def rebuild(self, light=False):
        try:
            sheet = DR.build_sheet(self.shape, self.state, self.info())
        except Exception as e:
            if not light:
                QMessageBox.critical(self, "Zeichnung", str(e))
            return
        self.canvas.set_sheet(sheet)
        self.setWindowTitle("Zeichnung - %s - Maßstab %s" % (
            self.tb["zeichnungsnr"].text(), DR.fmt_scale(self.state.get("scale_used", [1, 1]))))

    def delete(self, owner):
        if owner[0] == "tb":
            return
        if owner[0] == "bom":                        # Entf on the parts list = take it off the sheet
            self.cb_bom.setChecked(False)
            return
        self.push_undo()
        st = self.state
        if owner[0] == "anno":
            if 0 <= owner[1] < len(st["annos"]):
                del st["annos"][owner[1]]
        else:
            vid = owner[1]
            kind = [v["kind"] for v in st["views"] if v["id"] == vid]
            added = any(v.get("added") for v in st["views"] if v["id"] == vid)
            st["views"] = [v for v in st["views"] if v["id"] != vid]
            st["annos"] = [a for a in st["annos"] if a.get("v") != vid]
            # details of a deleted view go with it
            st["views"] = [v for v in st["views"] if v.get("parent") != vid]
            if (kind and kind[0] == DR.DETAIL) or added or (kind and kind[0] not in self.cb and kind[0] != DR.SECTION):
                pass                                 # views added by hand have no check box
            elif kind and kind[0] == DR.SECTION:
                self.cb_sec.blockSignals(True)
                self.cb_sec.setChecked(False)
                self.cb_sec.blockSignals(False)
                st["section"]["on"] = False
            elif kind:
                self.cb[kind[0]].blockSignals(True)
                self.cb[kind[0]].setChecked(False)
                self.cb[kind[0]].blockSignals(False)
                st["want"] = [w for w in st.get("want", []) if w != kind[0]]
        self.rebuild()

    # ---- parts list layout
    def _bom_changed(self):
        if getattr(self, "_bom_sync", False):
            return
        self.push_undo()
        c = DR.bom_cfg(self.state)
        new = self.bom_pos.currentText()
        if new == "frei" and c["pos"] != "frei":      # start where the list is now
            x0, y0, w, _rh, _t = DR.bom_rect(self.state, len(DR._bom_tab(self.bom)["rows"]))
            c["x"], c["y"], c["w"] = x0, y0, max(60.0, min(400.0, w))
            self._bom_sync = True
            self.bom_w.setValue(c["w"])
            self._bom_sync = False
        else:
            c["w"] = self.bom_w.value()
        c["pos"] = new
        self.bom_w.setEnabled(new == "frei")
        self.rebuild(light=True)

    def sync_bom_controls(self):
        c = DR.bom_cfg(self.state)
        self._bom_sync = True
        self.bom_pos.setCurrentText(c["pos"])
        self.bom_w.setValue(c["w"])
        self.bom_w.setEnabled(c["pos"] == "frei")
        self._bom_sync = False

    # ---- title block layout
    # ---- v7.3.0: title blocks taken from DWG / DXF drawings
    def _fill_tb_tpl(self):
        cb = self.tb_tpl
        cb.blockSignals(True)
        cb.clear()
        cb.addItem("Standard (PA CAD)", "std|")
        cb.addItem("ohne Schriftfeld", "none|")
        for n in DR.tb_templates():
            cb.addItem(n, "tpl|" + n)
        cb.insertSeparator(cb.count())
        cb.addItem("Aus DWG / DXF übernehmen ...", "add|")
        cb.addItem("Vorlage löschen ...", "del|")
        m = DR.tb_mode(self.state)
        i = cb.findData(m + "|" + (self.state["tbl"].get("tpl", "") if m == "tpl" else ""))
        cb.setCurrentIndex(max(0, i))
        cb.blockSignals(False)
        std = m == "std"
        self.tb_w.setEnabled(std)
        self.tb_bh.setEnabled(std)
        self.tb_pos.setEnabled(m != "none")
        self.tb_txt.setEnabled(m == "tpl")
        if hasattr(self, "tb_fld"):
            self.tb_fld.setEnabled(m == "tpl")
        for b_, v_ in ((self.tb_txt, self.state["tbl"].get("tpl_texts", True)), (self.tb_frame, self.state["tbl"].get("frame", True))):
            b_.blockSignals(True)
            b_.setChecked(bool(v_))
            b_.blockSignals(False)

    def set_tb(self, mode, name=""):
        self.push_undo()
        c = DR.tb_cfg(self.state)
        c["mode"], c["tpl"] = mode, name
        self._fill_tb_tpl()
        self.rebuild()

    def _tb_opts(self):
        self.push_undo()
        c = DR.tb_cfg(self.state)
        c["tpl_texts"], c["frame"] = self.tb_txt.isChecked(), self.tb_frame.isChecked()
        self.rebuild()

    def _tb_tpl_chosen(self):
        kind, name = (self.tb_tpl.currentData() or "std|").split("|", 1)
        if kind == "add":
            n = self.tb_from_file()
            if n is None:
                self._fill_tb_tpl()
            return
        if kind == "del":
            names = DR.tb_templates()
            self._fill_tb_tpl()
            if not names:
                QMessageBox.information(self, "Schriftfeld", "Es gibt noch keine übernommenen Schriftfelder.")
                return
            n, ok = QInputDialog.getItem(self, "Vorlage löschen", "Schriftfeld-Vorlage löschen:", names, 0, False)
            if ok and QMessageBox.question(self, "Vorlage löschen", "'%s' löschen? Zeichnungen, die sie verwenden, zeigen dann das "
                                           "Standard-Schriftfeld." % n) == QMessageBox.Yes:
                DR.tb_delete(n)
                self._fill_tb_tpl()
                self.rebuild()
            return
        self.set_tb(kind, name)

    def tb_from_file(self, path=None, layout=None, what=None, name=None):
        """take a title block out of a DWG / DXF: a placed block, a region at the lower right corner or the whole sheet.
        what: None = ask, int = index of the block, (w, h) = region, "all" = whole sheet"""
        if not path:
            path, _ = QFileDialog.getOpenFileName(self, "Schriftfeld aus DWG / DXF übernehmen", PJ.PRJ.start_dir("zng"),
                                                  "Zeichnungen (*.dwg *.dxf *.pacadplan);;Alle Dateien (*)")
        if not path:
            return None
        path = os.path.normpath(os.path.abspath(path))
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            ddoc = DR.PLAN_LOADER(path)
            lays = [x for x in DR.plan_layouts(ddoc) if x[1] > 0]
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Schriftfeld", "Die Zeichnung ließ sich nicht lesen:\n%s" % e)
            return None
        QApplication.restoreOverrideCursor()
        if layout is None:
            names = [n for n, c_ in lays if n != "Model"] + [n for n, c_ in lays if n == "Model"]
            layout = names[0] if names else "Model"
            if len(names) > 1:
                layout, ok = QInputDialog.getItem(self, "Schriftfeld übernehmen", "Blatt, auf dem das Schriftfeld liegt:", names, 0, False)
                if not ok:
                    return None
        if what is None:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                cands = sorted(DR.tb_candidates(ddoc, layout), key=lambda c_: -c_[4])[:25]
            finally:
                QApplication.restoreOverrideCursor()
            items = ["Block '%s'  -  %s x %s mm, %d Texte" % (c_[1], DR.fmt(c_[2][2] - c_[2][0]), DR.fmt(c_[2][3] - c_[2][1]), c_[3]) for c_ in cands]
            items += ["Bereich unten rechts (Breite und Höhe angeben) ...", "Ganzes Blatt (Rahmen und Schriftfeld mit allem, was darauf liegt)"]
            it, ok = QInputDialog.getItem(self, "Schriftfeld übernehmen", "Was ist das Schriftfeld? (der wahrscheinlichste Block steht oben)", items, 0, False)
            if not ok:
                return None
            k = items.index(it)
            if k < len(cands):
                what = cands[k][0]
                name = name or cands[k][1]
            elif k == len(cands):
                txt, ok = QInputDialog.getText(self, "Bereich unten rechts", "Breite ; Höhe des Schriftfelds in Zeichnungseinheiten (z.B. 180;55):", text="180;55")
                if not ok:
                    return None
                try:
                    a_, b_ = [float(x.strip().replace(",", ".")) for x in txt.replace("x", ";").split(";")[:2]]
                    what = (a_, b_)
                except Exception:
                    QMessageBox.warning(self, "Schriftfeld", "Bitte zwei Zahlen eingeben, getrennt mit Strichpunkt.")
                    return None
            else:
                what = "all"
        try:
            tpl = DR.tb_from_plan(ddoc, layout, what if isinstance(what, int) else None, what if isinstance(what, tuple) else None)
        except Exception as e:
            QMessageBox.warning(self, "Schriftfeld", str(e))
            return None
        stem = os.path.splitext(os.path.basename(path))[0]
        if name is None:
            name, ok = QInputDialog.getText(self, "Schriftfeld übernehmen", "Name der Vorlage:", text=stem)
            if not ok or not name.strip():
                return None
        elif isinstance(what, int) and not getattr(self, "_tb_silent", False):
            name, ok = QInputDialog.getText(self, "Schriftfeld übernehmen", "Name der Vorlage:", text="%s - %s" % (stem, name))
            if not ok or not name.strip():
                return None
        tpl["source"] = os.path.basename(path)
        name = DR.tb_save(name.strip(), tpl)
        self.set_tb("tpl", name)
        nf = sum(1 for t in tpl["texts"] if t[6] and DR.tb_field(t[6]))
        self.hint("Schriftfeld '%s' übernommen (%s x %s mm, %d Texte, davon %d Felder, die aus den Einträgen links gefüllt werden)."
                  % (name, DR.fmt(tpl["w"]), DR.fmt(tpl["h"]), len(tpl["texts"]), nf))
        return name

    TB_NAMES = [("benennung", "Benennung"), ("zeichnungsnr", "Zeichnungsnr."), ("werkstoff", "Werkstoff"), ("massstab", "Maßstab"),
                ("masse", "Masse"), ("datum", "Datum"), ("gezeichnet", "Gezeichnet"), ("blatt", "Blatt"), ("toleranz", "Allgemeintoleranz"),
                ("oberflaeche", "Oberfläche"), ("bemerkung", "Bemerkung"), ("projekt", "Projekt")]

    def tb_field_tool(self):
        if DR.tb_mode(self.state) != "tpl":
            return
        self.canvas.set_tool("tbfield")
        self.hint("In das Schriftfeld klicken, wo das Feld stehen soll (linke untere Ecke des Textes) - oder auf einen alten Eintrag, "
                  "der weg soll. Rechtsklick oder Auswahl / Verschieben beendet.")

    def tb_place_field(self, px, py, what=None, h=None):
        """a click into the template title block: put a field there or remove the text standing there. what: field key, 'del' or None = ask"""
        name = DR.tb_cfg(self.state).get("tpl", "")
        tpl = DR.tb_template(name)
        if tpl is None:
            return False
        x0, y0 = DR.tb_origin(self.state)
        x, y = px - x0, py - y0
        if not (-2 <= x <= tpl["w"] + 2 and -2 <= y <= tpl["h"] + 2):
            self.hint("Der Klick liegt nicht im Schriftfeld.")
            return False
        hit = [t for t in tpl["texts"] if t[2].strip() or t[6]]
        near = min(hit, key=lambda t: (t[0] + max(1, len(t[2])) * t[3] * 0.3 - x) ** 2 + (t[1] + t[3] * 0.5 - y) ** 2) if hit else None
        if near is not None and ((near[0] + max(1, len(near[2])) * near[3] * 0.3 - x) ** 2 + (near[1] + near[3] * 0.5 - y) ** 2) ** 0.5 > max(6.0, len(near[2]) * near[3] * 0.4):
            near = None
        if what is None:
            items = [lab for _k, lab in self.TB_NAMES]
            if near is not None:
                shown = near[2].strip() or "(Feld %s)" % near[6]
                items = ["Eintrag '%s' aus der Vorlage entfernen" % shown[:40], "Eintrag '%s' wird zum Feld ..." % shown[:40]] + items
            it, ok = QInputDialog.getItem(self, "Feld in Vorlage setzen", "Was soll an dieser Stelle stehen?", items, 0, False)
            if not ok:
                return False
            k = items.index(it)
            if near is not None and k == 0:
                what = "del"
            elif near is not None and k == 1:
                it, ok = QInputDialog.getItem(self, "Feld in Vorlage setzen", "Der Eintrag wird ersetzt durch:", [lab for _k, lab in self.TB_NAMES], 0, False)
                if not ok:
                    return False
                what = "use:" + next(k_ for k_, lab in self.TB_NAMES if lab == it)
            else:
                what = next(k_ for k_, lab in self.TB_NAMES if lab == it)
                if h is None:
                    h, ok = QInputDialog.getDouble(self, "Feld in Vorlage setzen", "Schrifthöhe in mm:", 3.5, 1.0, 20.0, 1)
                    if not ok:
                        return False
        if what == "del":
            if near is None:
                return False
            tpl["texts"].remove(near)
        elif what.startswith("use:"):
            if near is None:
                return False
            tag = what[4:].upper()
            for t in tpl["texts"]:
                if t is not near and DR.tb_field(t[6]) == what[4:]:
                    t[6] = ""
                    if not t[2].strip():
                        t[2] = "\x00"
            tpl["texts"][:] = [t for t in tpl["texts"] if t[2] != "\x00"]
            near[6] = tag
        else:
            tpl["texts"][:] = [t for t in tpl["texts"] if DR.tb_field(t[6]) != what or t[2].strip()]
            for t in tpl["texts"]:
                if DR.tb_field(t[6]) == what:
                    t[6] = ""
            tpl["texts"].append([round(x, 3), round(y, 3), "", float(h or 3.5), "left", 0.0, what.upper()])
        DR.tb_save(name, tpl)
        DR._TB.clear()
        self.rebuild()
        self.hint("Vorlage '%s' geändert und gespeichert." % name)
        return True

    def _tb_changed(self):
        if getattr(self, "_tb_sync", False):
            return
        self.push_undo()
        c = DR.tb_cfg(self.state)
        if self.tb_pos.currentText() == "frei" and c["pos"] != "frei":
            x0, y0, w, h = DR.tb_rect(self.state)
            c["x"], c["y"] = x0, y0
        c["pos"] = self.tb_pos.currentText()
        c["w"] = self.tb_w.value()
        c["bem_h"] = self.tb_bh.value()
        self.rebuild(light=True)

    def sync_tb_controls(self):
        c = DR.tb_cfg(self.state)
        self._tb_sync = True
        self.tb_pos.setCurrentText(c["pos"])
        self.tb_w.setValue(c["w"])
        self.tb_bh.setValue(c["bem_h"])
        self._tb_sync = False
        if hasattr(self, "tb_tpl"):
            self._fill_tb_tpl()

    def edit_tb(self):
        self.tb["benennung"].setFocus()
        self.tb["benennung"].selectAll()
        self.hint("Schriftfeld: Texte links eintragen, Lage und Größe unter 'Schriftfeld - Lage und Größe'.")

    # ---- views (Inventor: Doppelklick = Zeichnungsansicht bearbeiten)
    def view_dialog(self, vid):
        sh = self.canvas.sheet
        if not sh or vid not in sh.views:
            return None
        v, s, g = sh.views[vid]
        d = QDialog(self)
        d.setWindowTitle("Zeichnungsansicht bearbeiten - %s" % v["kind"])
        f = QFormLayout(d)
        sc = QComboBox()
        sc.setEditable(True)
        sc.setInsertPolicy(QComboBox.NoInsert)
        sc.addItem("Vom Blatt (%s)" % DR.fmt_scale(self.state.get("scale_used", [1, 1])))
        sc.addItems([DR.fmt_scale(x) for x in DR.SCALE_LIST])
        sc.setToolTip("Eigener Maßstab dieser Ansicht - wählen oder frei eintippen (z.B. 1:7, 1:12,5, 3:1)")
        if v.get("s"):
            sc.setCurrentText(DR.fmt_scale(v["s"]))
        f.addRow("Maßstab", sc)
        x0, y0 = v["ox"] + g.bbox[0] * s, v["oy"] + g.bbox[1] * s
        ex, ey = QDoubleSpinBox(), QDoubleSpinBox()
        for e, val in ((ex, x0), (ey, y0)):
            e.setRange(-2000, 2000)
            e.setDecimals(1)
            e.setSuffix(" mm")
            e.setValue(val)
        f.addRow("Position X (links)", ex)
        f.addRow("Position Y (unten)", ey)
        hl = QComboBox()
        hl.addItems(["wie Blatt", "anzeigen", "ausblenden"])
        hl.setCurrentIndex(0 if v.get("hidden") is None else (1 if v["hidden"] else 2))
        if v["kind"] not in (DR.DETAIL, DR.SECTION) and not DR.is_iso(v["kind"]):
            f.addRow("Verdeckte Kanten", hl)
        lab = QLineEdit(v.get("label", v["kind"]))
        if v.get("added"):
            f.addRow("Beschriftung (leer = keine)", lab)
        cuts = {}
        for key, txt in (("brk", "Unterbrechung"), ("crop", "Zuschnitt"), ("bo", "Ausbruch")):
            if v.get(key):
                c = QCheckBox("%s beibehalten" % txt)
                c.setChecked(True)
                f.addRow("", c)
                cuts[key] = c
        bo_pct = None
        if v.get("bo"):
            bo_pct = QDoubleSpinBox()
            bo_pct.setRange(1, 99)
            bo_pct.setDecimals(0)
            bo_pct.setSuffix(" % der Tiefe")
            bo_pct.setValue(float(v["bo"].get("pct", 50)))
            f.addRow("Schnitttiefe des Ausbruchs", bo_pct)
        hide_btn = None
        hide_ids = list(v.get("hide", []))
        if self.comp_names and v["kind"] != DR.DETAIL:
            hide_btn = QPushButton("Bauteile in dieser Ansicht ... (%d ausgeblendet)" % len(hide_ids))

            def pick_hide():
                dd = QDialog(d)
                dd.setWindowTitle("Bauteile in dieser Ansicht")
                vv = QVBoxLayout(dd)
                vv.addWidget(QLabel("Haken = in dieser Ansicht sichtbar"))
                lw = QListWidget()
                for cid, name in self.comp_names:
                    it = QListWidgetItem(name)
                    it.setData(Qt.UserRole, cid)
                    it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
                    it.setCheckState(Qt.Unchecked if cid in hide_ids else Qt.Checked)
                    lw.addItem(it)
                vv.addWidget(lw)
                b2 = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
                b2.button(QDialogButtonBox.Cancel).setText("Abbrechen")
                b2.accepted.connect(dd.accept)
                b2.rejected.connect(dd.reject)
                vv.addWidget(b2)
                dd.lw = lw
                d.hide_dlg = dd
                if dd.exec() == QDialog.Accepted:
                    hide_ids[:] = [lw.item(i).data(Qt.UserRole) for i in range(lw.count()) if lw.item(i).checkState() != Qt.Checked]
                    if len(hide_ids) >= lw.count():
                        hide_ids[:] = hide_ids[:-1]      # at least one part stays
                    hide_btn.setText("Bauteile in dieser Ansicht ... (%d ausgeblendet)" % len(hide_ids))
            hide_btn.clicked.connect(pick_hide)
            d.pick_hide = pick_hide
            f.addRow("", hide_btn)
        fr = QCheckBox("Ausrichtung aufheben (frei verschiebbar)")
        fr.setChecked(bool(v.get("free")))
        if v["kind"] in ("Draufsicht", "Seitenansicht von links", DR.SECTION):
            f.addRow("", fr)
        let = rad = None
        if v["kind"] == DR.DETAIL:
            let = QLineEdit(v.get("letter", "Z"))
            let.setMaxLength(3)
            f.addRow("Buchstabe (Einzelheit)", let)
            rad = QDoubleSpinBox()
            rad.setRange(0.5, 100000)
            rad.setDecimals(1)
            rad.setSuffix(" mm (am Bauteil)")
            rad.setValue(v["r"])
            f.addRow("Radius des Details", rad)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        d.w = {"scale": sc, "x": ex, "y": ey, "free": fr}

        def apply():
            cur0 = [x for x in self.state["views"] if x["id"] == vid][0]
            old = (cur0.get("hidden"), cur0.get("label"))
            self._apply_view(vid, v, s, g, sc, ex, ey, fr, x0, y0)
            cur0 = [x for x in self.state["views"] if x["id"] == vid][0]
            if hl.currentIndex() == 0:
                cur0.pop("hidden", None)
            else:
                cur0["hidden"] = hl.currentIndex() == 1
            if v.get("added"):
                cur0["label"] = lab.text().strip()
            ch = (cur0.get("hidden"), cur0.get("label")) != old
            for key, c in cuts.items():
                if not c.isChecked():
                    cur0.pop(key, None)
                    ch = True
            if bo_pct is not None and cur0.get("bo") and abs(cur0["bo"].get("pct", 50) - bo_pct.value()) > 1e-9:
                cur0["bo"]["pct"] = bo_pct.value()
                ch = True
            if hide_btn is not None and sorted(hide_ids) != sorted(cur0.get("hide", [])):
                if hide_ids:
                    cur0["hide"] = list(hide_ids)
                else:
                    cur0.pop("hide", None)
                ch = True
            if ch:
                self.rebuild()
            if let is not None:
                cur = [x for x in self.state["views"] if x["id"] == vid][0]
                cur["letter"] = let.text().strip().upper() or cur.get("letter", "Z")
                cur["r"] = rad.value()
                self.rebuild()
        return d, apply

    # ---- v5.6.0: add any view / automatic balloons
    def add_view(self):
        d = QDialog(self)
        d.setWindowTitle("Ansicht hinzufügen")
        f = QFormLayout(d)
        kd = QComboBox()
        kd.addItems(DR.FREE_KINDS)
        cam = None
        try:
            cam = self.parent().viewer.camera_frame()
        except Exception:
            cam = None
        if cam is not None:
            kd.addItem("Aktuelle Blickrichtung des 3D-Fensters")
        kd.setCurrentText("Seitenansicht von rechts")
        md = QComboBox()                              # v7.1.0: which model the view shows
        if self.shape is not None:
            md.addItem("geöffnetes Modell", None)
        for mp_ in self.models():
            md.addItem(os.path.basename(mp_), mp_)
        md.addItem("Datei wählen ...", "?")
        sel_v = next((x for x in self.state["views"] if self.canvas.sel == ("view", x["id"])), None)
        if sel_v is not None and sel_v.get("model"):
            md.setCurrentIndex(max(0, md.findData(sel_v["model"])))
        f.addRow("Modell", md)
        f.addRow("Blickrichtung", kd)
        sc = QComboBox()
        sc.setEditable(True)
        sc.setInsertPolicy(QComboBox.NoInsert)
        sc.addItem("Vom Blatt (%s)" % DR.fmt_scale(self.state.get("scale_used", [1, 1])))
        sc.addItems([DR.fmt_scale(x) for x in DR.SCALE_LIST])
        f.addRow("Maßstab", sc)
        hl = QComboBox()
        hl.addItems(["wie Blatt", "anzeigen", "ausblenden"])
        f.addRow("Verdeckte Kanten", hl)
        lab = QLineEdit()
        lab.setPlaceholderText("leer = Name der Ansicht")
        f.addRow("Beschriftung", lab)
        note = QLabel("Die Ansicht erscheint in der Blattmitte und lässt sich frei verschieben.\n"
                      "Doppelklick auf die Ansicht ändert Maßstab, Kanten und Beschriftung, Entf löscht sie.")
        note.setStyleSheet("color:#8e8e93;")
        f.addRow(note)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        d.w = {"kind": kd, "scale": sc, "hidden": hl, "label": lab, "model": md}
        self._add_view_dlg = d
        if d.exec() != QDialog.Accepted:
            return
        custom = cam is not None and kd.currentIndex() == kd.count() - 1
        kind = DR.CUSTOM if custom else kd.currentText()
        v = {"kind": kind, "added": True, "free": True, "ox": 0.0, "oy": 0.0}
        mpath = md.currentData()
        if mpath == "?":
            mpath, _ = QFileDialog.getOpenFileName(self, "Modell wählen", "", "3D-Modelle (*.pacad *.pacadasm *.ipt *.iam *.step *.stp *.iges *.igs *.stl *.brep *.brp *.3ds *.obj *.skp *.gsm);;Alle Dateien (*)")
            if not mpath:
                return
            mpath = os.path.normpath(os.path.abspath(mpath))
        if mpath:
            v["model"] = mpath
        if custom:
            v["dir"] = [list(cam[0]), list(cam[1])]
        txt = sc.currentText().strip()
        if txt and not txt.startswith("Vom Blatt"):
            val = DR.parse_scale(txt)
            if val is None:
                QMessageBox.warning(self, "Maßstab", "\"%s\" ist kein Maßstab." % txt)
                return
            v["s"] = val
        if hl.currentIndex():
            v["hidden"] = hl.currentIndex() == 1
        v["label"] = lab.text().strip() or ("Ansicht aus 3D" if custom else kind)
        if mpath and not lab.text().strip():
            v["label"] = "%s - %s" % (os.path.splitext(os.path.basename(mpath))[0], v["label"])
        ids = {x["id"] for x in self.state["views"]}
        n = 1
        while "A%d" % n in ids:
            n += 1
        v["id"] = "A%d" % n
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            s = DR.view_scale(self.state, v)
            g = DR.view_geom(self.shape, self.state, kind, s, v)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Ansicht", "Die Ansicht ließ sich nicht berechnen:\n%s" % e)
            return
        QApplication.restoreOverrideCursor()
        W, H = DR.SHEETS[self.state["fmt"]]
        v["ox"] = W / 2 - (g.bbox[0] + g.bbox[2]) / 2 * s
        v["oy"] = H / 2 - (g.bbox[1] + g.bbox[3]) / 2 * s
        self.push_undo()
        self.state["views"].append(v)
        self.rebuild()
        self.select_tool()
        self.canvas.sel = ("view", v["id"])
        self.hint("Ansicht '%s' eingefügt - mit der Maus an ihren Platz ziehen." % v["label"])

    # ---- v7.5.0: Inventor drawing functions
    def _val_txt(self, a):
        try:
            if a["t"] in ("dim", "dia"):
                return DR.fmt(DR.anno_value(a))
            if a["t"] == "angle":
                return DR.fmt(round(DR.angle_value(a)[0], 2)) + "°"
            if a["t"] == "fdim":
                return DR.fmt(math.hypot(a["p2"][0] - a["p1"][0], a["p2"][1] - a["p1"][1]) / a.get("sc", 1.0)) if a.get("g") != "dia" else DR.fmt(2 * a["r"] / a.get("sc", 1.0))
            if a["t"] == "alen":
                return "Bogenlänge"
        except Exception:
            pass
        return "mehrere Werte (%s)" % {"bdim": "Basismaß", "cdim": "Kettenmaß", "odim": "Koordinatenmaß"}.get(a["t"], a["t"])

    def edit_anno_x(self, idx, a):
        t = a["t"]
        if t in DIM_TYPES:
            d = DimDialog(self, copy.deepcopy(a), self._val_txt(a))
            try:
                d._val = DR.anno_value(a) if t in ("dim", "dia") else (DR.angle_value(a)[0] if t == "angle" else 20.0)
                d._upd()
            except Exception:
                pass
            if d.exec() == QDialog.Accepted:
                self.push_undo()
                self.state["annos"][idx] = d.collect()
                self.rebuild()
            return True
        if t == "chamf":
            pre, ok = QInputDialog.getText(self, "Fasenbemaßung", "Präfix (z. B. 4x ), leer = keins:", text=a.get("pre", ""))
            if not ok:
                return True
            form, ok = QInputDialog.getItem(self, "Fasenbemaßung", "Schreibweise:", ["Länge x 45°", "Länge x Länge", "Länge x Winkel"],
                                            {"45": 0, "ll": 1, "ang": 2}.get(a.get("form", "45"), 0), False)
            if ok:
                self.push_undo()
                a["pre"] = pre
                a["form"] = {"Länge x 45°": "45", "Länge x Länge": "ll", "Länge x Winkel": "ang"}[form]
                self.rebuild()
            return True
        if t == "hnote":
            d = HoleNoteDialog(self, a.get("cfg") or {"d": 2 * a["r"]})
            if d.exec() == QDialog.Accepted:
                self.push_undo()
                a["cfg"] = d.cfg()
                a["lines"] = DX.hole_note(a["cfg"])
                self.rebuild()
            return True
        if t in ("cmark", "cbis"):
            val, ok = QInputDialog.getDouble(self, "Mittellinie", "Überstand über die Kante (mm auf dem Blatt):", float(a.get("ext", 2.0)), 0.0, 30.0, 1)
            if ok:
                self.push_undo()
                a["ext"] = val
                self.rebuild()
            return True
        if t == "dtarget":
            lab, ok = QInputDialog.getText(self, "Bezugsstelle", "Bezeichnung:", text=a.get("label", "A1"))
            if not ok:
                return True
            size, ok2 = QInputDialog.getText(self, "Bezugsstelle", "Größe (leer = Punkt):", text=a.get("size", ""))
            self.push_undo()
            a["label"] = lab.strip() or a.get("label", "A1")
            if ok2:
                a["size"] = size.strip()
            self.rebuild()
            return True
        if t == "fid":
            txt, ok = QInputDialog.getText(self, "Kennzeichnung", "Text:", text=a.get("s", "A"))
            if ok and txt.strip():
                self.push_undo()
                a["s"] = txt.strip()
                self.rebuild()
            return True
        if t == "cater":
            it, ok = QInputDialog.getItem(self, "Schweißraupe", "Ändern:", ["Seite wechseln", "Breite ...", "Teilung ..."], 0, False)
            if not ok:
                return True
            self.push_undo()
            if it.startswith("Seite"):
                a["side"] = -int(a.get("side", 1))
            elif it.startswith("Breite"):
                v, ok = QInputDialog.getDouble(self, "Schweißraupe", "Breite (mm auf dem Blatt):", float(a.get("w", 2.0)), 0.5, 20, 1)
                if ok:
                    a["w"] = v
            else:
                v, ok = QInputDialog.getDouble(self, "Schweißraupe", "Teilung (mm auf dem Blatt):", float(a.get("step", 1.5)), 0.5, 20, 1)
                if ok:
                    a["step"] = v
            self.rebuild()
            return True
        if t == "sym":
            r = self.pick_symbol(a)
            if r:
                self.push_undo()
                a["name"], a["scale"], a["rot"] = r
                self.rebuild()
            return True
        if t == "gtab":
            d = TableDialog(self, a)
            if d.exec() == QDialog.Accepted:
                self.push_undo()
                self.state["annos"][idx] = d.result_anno()
                self.rebuild()
            return True
        if t == "sk":
            self.sketch_edit(idx)
            return True
        if t in ("pcirc", "endfill"):
            QMessageBox.information(self, "Element", "Dieses Element hat keine Einstellungen - löschen und neu setzen, um es zu ändern.")
            return True
        return False

    def hole_cfg(self, c):
        """proposal for a hole note from the clicked circle: count, thread, counterbore / countersink (concentric circle)"""
        _px, _py, _pr, vid, cx, cy, r = c
        d = 2 * r
        same, conc = set(), []
        for q in self.canvas.sheet.circles:
            if q[3] != vid:
                continue
            if abs(q[6] - r) < 0.01:
                same.add((round(q[4], 2), round(q[5], 2)))
            elif abs(q[4] - cx) < 0.01 and abs(q[5] - cy) < 0.01 and q[6] > r + 0.01:
                conc.append(2 * q[6])
        cfg = {"n": max(1, len(same)), "kind": "Bohrung", "d": round(d, 2), "depth": "DURCH"}
        th = DX.thread_guess(d)
        if th:
            cfg.update({"kind": "Gewinde", "thread": th[0], "tolcls": "6H"})
            if abs((th[1] - th[2]) - d) < 0.06:
                cfg["core"] = round(d, 2)
        if conc:
            D = min(conc)
            if D <= 2.2 * d:
                cfg.update({"kind": "Ansenkung" if cfg["kind"] == "Bohrung" else cfg["kind"], "cb_d": round(D, 2)})
        return cfg

    def _bom_mapped(self):
        """parts list as shown in the drawing: positions renumbered in the drawing (pos_map) applied"""
        pm = self.state.get("pos_map") or {}
        if not pm or not self.bom:
            return self.bom
        try:
            tab = copy.deepcopy(DR._bom_tab(self.bom))
            titles = [str(c[0]).lower() for c in tab["cols"]]
            cp = next((i for i, t in enumerate(titles) if t.startswith(("pos", "item"))), None)
            if cp is not None:
                for r in tab["rows"]:
                    r[cp] = pm.get(str(r[cp]).strip(), r[cp])
                tab["rows"].sort(key=lambda r: (int(r[cp]) if str(r[cp]).strip().isdigit() else 10 ** 6, str(r[cp])))
            return tab
        except Exception:
            return self.bom

    def bom_qty(self, n):
        try:
            tab = DR._bom_tab(self._bom_mapped())
            titles = [str(c[0]).lower() for c in tab["cols"]]
            cp = next((i for i, t in enumerate(titles) if t.startswith(("pos", "item"))), None)
            cq_ = next((i for i, t in enumerate(titles) if t.startswith(("stk", "menge", "qty", "anz"))), None)
            if cp is None or cq_ is None:
                return ""
            for r in tab["rows"]:
                if str(r[cp]).strip() == str(n).strip():
                    return str(r[cq_]).strip()
        except Exception:
            pass
        return ""

    def style_dialog(self):
        d = StyleDialog(self, DX.style(self.state))
        if d.exec() == QDialog.Accepted:
            self.push_undo()
            self.state["dimstyle"] = d.result()
            self.rebuild()

    def _target_views(self):
        sel = self.canvas.sel
        if sel and sel[0] == "view":
            return [sel[1]]
        return [v["id"] for v in self.state["views"] if v["id"] in self.canvas.sheet.views and not DR.is_iso(v["kind"])]

    def auto_centerlines(self):
        """Automatische Mittellinien: centre marks on every circle (one per centre) and centre lines on symmetric pairs"""
        st = self.state
        have = {(q.get("v"), round(q["c"][0], 2), round(q["c"][1], 2)) for q in st["annos"] if q["t"] == "cmark"}
        add = []
        for vid in self._target_views():
            best = {}
            for q in self.canvas.sheet.circles:
                if q[3] != vid:
                    continue
                k_ = (round(q[4], 2), round(q[5], 2))
                if k_ not in best or q[6] > best[k_]:
                    best[k_] = q[6]
            for (cx, cy), r in best.items():
                if (vid, cx, cy) not in have:
                    add.append({"t": "cmark", "v": vid, "c": [cx, cy], "r": r})
        if not add:
            self.hint("Keine neuen Kreise ohne Mittelpunktmarkierung gefunden.")
            return
        self.push_undo()
        st["annos"].extend(add)
        self.rebuild()
        self.hint("%d Mittelpunktmarkierungen gesetzt (gewählte Ansicht, sonst alle Ansichten außer Isometrie)." % len(add))

    def arrange_dims(self):
        """Anordnen: parallel dimensions of a view get even distances, short ones inside"""
        st = self.state
        gap = float(DX.style(st).get("gap", 8.0))
        n = 0
        self.push_undo()
        for vid in self._target_views():
            v, s, g = self.canvas.sheet.views[vid]
            x0, y0, x1, y1 = g.bbox
            groups = {"o": [], "u": [], "l": [], "r": []}
            for q in st["annos"]:
                if q.get("v") != vid or q["t"] not in ("dim", "bdim", "cdim") or q.get("mode") not in ("h", "v"):
                    continue
                if q["mode"] == "h":
                    groups["o" if q["pos"][1] >= (y0 + y1) / 2 else "u"].append(q)
                else:
                    groups["r" if q["pos"][0] >= (x0 + x1) / 2 else "l"].append(q)

            def span(q):
                pts = [q["p1"], q["p2"]] if q["t"] == "dim" else ([q["p0"]] + q["pts"] if q["t"] == "bdim" else q["pts"])
                ax = 0 if q["mode"] == "h" else 1
                return max(p[ax] for p in pts) - min(p[ax] for p in pts)
            for side, lst in groups.items():
                lst.sort(key=span)
                k = 0
                for q in lst:
                    off = (10.0 + gap * k) / s
                    if side == "o":
                        q["pos"][1] = y1 + off
                    elif side == "u":
                        q["pos"][1] = y0 - off
                    elif side == "r":
                        q["pos"][0] = x1 + off
                    else:
                        q["pos"][0] = x0 - off
                    k += (len(q["pts"]) if q["t"] == "bdim" else 1)
                    n += 1
        self.rebuild()
        self.hint("%d Maße angeordnet (Abstand %s mm, kurze Maße innen)." % (n, DR.fmt(gap)))

    def renumber_balloons(self):
        """Neu nummerieren: positions 1, 2, 3 ... in reading order of the balloons on the sheet;
        the parts list of the drawing follows (Pos column and order)"""
        st = self.state
        bals = [q for q in st["annos"] if q["t"] == "balloon"]
        if not bals:
            QMessageBox.information(self, "Positionsnummern", "In dieser Zeichnung gibt es noch keine Positionsnummern.")
            return
        sh = self.canvas.sheet

        def place(q):
            if q.get("v") is None or q["v"] not in sh.views:
                return (q["pos"][0], q["pos"][1])
            v, s_, _g = sh.views[q["v"]]
            return (v["ox"] + q["pos"][0] * s_, v["oy"] + q["pos"][1] * s_)
        order = sorted(bals, key=lambda q: (-round(place(q)[1] / 15.0), place(q)[0]))
        mapping, k = {}, 1
        for q in order:
            for num in [str(q.get("n", ""))] + [str(x) for x in (q.get("more") or [])]:
                if num and num not in mapping:
                    mapping[num] = str(k)
                    k += 1
        if all(a_ == b_ for a_, b_ in mapping.items()):
            self.hint("Die Positionsnummern sind schon fortlaufend.")
            return
        self.push_undo()
        for q in bals:
            q["n"] = mapping.get(str(q.get("n", "")), q.get("n"))
            if q.get("more"):
                q["more"] = [mapping.get(str(x), x) for x in q["more"]]
        pm = st.setdefault("pos_map", {})
        inv = {v_: k_ for k_, v_ in pm.items()}
        new = {}
        for orig in set(list(pm.keys()) + list(mapping.keys())):
            cur = pm.get(orig, orig)
            new[orig] = mapping.get(cur, cur)
        st["pos_map"] = {k_: v_ for k_, v_ in new.items() if k_ != v_}
        self.rebuild()
        self.hint("Positionsnummern neu nummeriert (1 bis %d, oben links beginnend); die Stückliste ist angepasst." % (k - 1))

    def align_balloons(self, how=None):
        """Ausrichten: balloons of the selected view (or all) in one row, one column or evenly spaced"""
        st = self.state
        sel = self.canvas.sel
        vids = [sel[1]] if sel and sel[0] == "view" else None
        if sel and sel[0] == "anno" and st["annos"][sel[1]]["t"] == "balloon":
            vids = [st["annos"][sel[1]].get("v")]
        bals = [q for q in st["annos"] if q["t"] == "balloon" and (vids is None or q.get("v") in vids)]
        if len(bals) < 2:
            QMessageBox.information(self, "Positionsnummern ausrichten", "Bitte eine Ansicht mit mindestens zwei Positionsnummern wählen.")
            return
        if how is None:
            how, ok = QInputDialog.getItem(self, "Positionsnummern ausrichten", "Wie?",
                                           ["Waagerecht (gleiche Höhe)", "Senkrecht (gleiche Spalte)", "Waagerecht, gleiche Abstände",
                                            "Senkrecht, gleiche Abstände"], 0, False)
            if not ok:
                return
        sh = self.canvas.sheet

        def P(q):
            v, s_, _g = sh.views[q["v"]] if q.get("v") in sh.views else ({"ox": 0, "oy": 0}, 1.0, None)
            return v, s_
        self.push_undo()
        pts = []
        for q in bals:
            v, s_ = P(q)
            pts.append((q, v["ox"] + q["pos"][0] * s_, v["oy"] + q["pos"][1] * s_, v, s_))
        if how.startswith("Waagerecht"):
            y = sum(p[2] for p in pts) / len(pts)
            pts.sort(key=lambda p: p[1])
            xs = [p[1] for p in pts]
            for i, (q, x, _y, v, s_) in enumerate(pts):
                if "Abstände" in how:
                    x = xs[0] + (xs[-1] - xs[0]) * i / (len(pts) - 1)
                q["pos"] = [(x - v["ox"]) / s_, (y - v["oy"]) / s_]
        else:
            x = sum(p[1] for p in pts) / len(pts)
            pts.sort(key=lambda p: p[2])
            ys = [p[2] for p in pts]
            for i, (q, _x, y, v, s_) in enumerate(pts):
                if "Abstände" in how:
                    y = ys[0] + (ys[-1] - ys[0]) * i / (len(pts) - 1)
                q["pos"] = [(x - v["ox"]) / s_, (y - v["oy"]) / s_]
        self.rebuild()
        self.hint("%d Positionsnummern ausgerichtet." % len(pts))

    def pick_symbol(self, a=None):
        DX.make_default_symbols()
        names = DX.symbol_names()
        if not names:
            QMessageBox.information(self, "Symbol", "Noch keine Symbole. Skizze erstellen und über Rechtsklick > Als Symbol speichern anlegen.")
            return None
        d = QDialog(self)
        d.setWindowTitle("Symbol setzen")
        f = QFormLayout(d)
        lst = QComboBox()
        lst.addItems(names)
        if a and a.get("name") in names:
            lst.setCurrentText(a["name"])
        f.addRow("Symbol", lst)
        sc = QDoubleSpinBox()
        sc.setRange(0.05, 50)
        sc.setValue(float((a or {}).get("scale", 1.0)))
        f.addRow("Größe (Faktor)", sc)
        ro = QDoubleSpinBox()
        ro.setRange(-360, 360)
        ro.setSuffix(" °")
        ro.setValue(float((a or {}).get("rot", 0.0)))
        f.addRow("Drehung", ro)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        self._sym_dlg = (d, lst, sc, ro)
        if d.exec() != QDialog.Accepted:
            return None
        return lst.currentText(), sc.value(), ro.value()

    def make_view_from_line(self, t, vid, p1, p2, pos, px, py):
        """Schnittansicht / Hilfsansicht from a line in view vid (view coordinates), placed at (px, py) on the paper"""
        st = self.state
        v = next((x for x in st["views"] if x["id"] == vid), None)
        if v is None:
            return
        if v["kind"] == DR.DETAIL or v.get("dwg"):
            QMessageBox.information(self, "Ansicht", "Bitte eine Modellansicht wählen (keine Detailansicht, keine DWG).")
            return
        if t == "secview":
            cut = DX.section_from_line(v, p1, p2, pos)
            if cut is None:
                QMessageBox.information(self, "Schnittansicht", "In dieser Ansicht lässt sich keine Schnittlinie setzen.")
                return
            used = {x.get("letter") for x in st["views"] if x["kind"] == DX.SECTION2} | {"A"} if any(x["kind"] == DR.SECTION for x in st["views"]) else \
                {x.get("letter") for x in st["views"] if x["kind"] == DX.SECTION2}
            letter = next((c for c in "ABCDEFGHJKLMNPRSTUVWXYZ" if c not in used), "Z")
            nv = {"kind": DX.SECTION2, "added": True, "free": True, "cut": cut, "letter": letter}
        else:
            dirs = DX.aux_dirs(v, p1, p2, pos)
            if dirs is None:
                QMessageBox.information(self, "Hilfsansicht", "In dieser Ansicht lässt sich keine Hilfsansicht ableiten.")
                return
            nv = {"kind": DR.CUSTOM, "added": True, "free": True, "dir": dirs, "label": "Hilfsansicht"}
        if v.get("model"):
            nv["model"] = v["model"]
        nv["s"] = list(v["s"]) if v.get("s") else list(st.get("scale_used") or [1, 1])
        ids = {x["id"] for x in st["views"]}
        n = 1
        while "A%d" % n in ids:
            n += 1
        nv["id"] = "A%d" % n
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            s_ = DR.view_scale(st, nv)
            g = DR.view_geom(self.shape, st, nv["kind"], s_, nv)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Ansicht", "Die Ansicht ließ sich nicht berechnen:\n%s" % e)
            return
        QApplication.restoreOverrideCursor()
        nv["ox"] = px - (g.bbox[0] + g.bbox[2]) / 2 * s_
        nv["oy"] = py - (g.bbox[1] + g.bbox[3]) / 2 * s_
        self.push_undo()
        st["views"].append(nv)
        self.rebuild()
        self.select_tool()
        self.hint(("Schnittansicht %s-%s erstellt." % (nv["letter"], nv["letter"])) if t == "secview" else "Hilfsansicht erstellt.")

    def _align_sel(self, free):
        sel = self.canvas.sel
        if not sel or sel[0] != "view":
            QMessageBox.information(self, "Ausrichtung", "Bitte zuerst eine Ansicht anklicken.")
            return
        v = next((x for x in self.state["views"] if x["id"] == sel[1]), None)
        if v is None:
            return
        if v["kind"] not in ("Draufsicht", "Seitenansicht von links", DR.SECTION):
            QMessageBox.information(self, "Ausrichtung", "Nur Draufsicht, Seitenansicht und Schnitt sind an der Vorderansicht ausgerichtet; "
                                    "alle anderen Ansichten sind ohnehin frei verschiebbar.")
            return
        if bool(v.get("free")) != bool(free):
            self.toggle_align(sel[1])

    def view_align(self, vid, free):
        v = next((x for x in self.state["views"] if x["id"] == vid), None)
        if v is None:
            return
        self.push_undo()
        if free:
            v["free"] = True
        else:
            v.pop("free", None)
            if not v.get("added"):
                self.state.setdefault("_realign", True)
        self.rebuild()
        self.hint("Ausrichtung gelöst - die Ansicht lässt sich frei verschieben." if free else
                  "Ausrichtung wiederhergestellt - die Ansicht folgt wieder der Vorderansicht.")

    # ---- sketch on the sheet (Inventor: Skizze erstellen in der Zeichnung) with all constraints
    def _sheet_refs_doc(self):
        """view edges and circles of the sheet as an ezdxf document - projected into the sketch as reference geometry"""
        import ezdxf
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()
        sh = self.canvas.sheet
        for pts, kind, o in sh.lines:
            if o is None or o[0] != "view" or kind not in ("thick", "thin", "hidden"):
                continue
            if len(pts) == 2 or len(pts) < 40:
                for i in range(len(pts) - 1):
                    if math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) > 1e-6:
                        msp.add_line(pts[i], pts[i + 1])
        for c in sh.circles:
            msp.add_circle((c[0], c[1]), c[2])
        return doc

    def sketch_new(self):
        import pacad_sketch as SK
        sk = SK.new_sketch()
        sk["params"] = []
        self._sketch_run(sk, None)

    def sketch_edit(self, idx):
        a = self.state["annos"][idx]
        self._sketch_run(copy.deepcopy(a["sketch"]), idx)

    def _sketch_run(self, sk, idx):
        import pacad_sketch as SK
        import pacad_sketch_ui as SKU
        if idx is None:                              # new sketch: the view edges are projected in as fixed reference geometry
            try:
                SK.import_dxf_doc(sk, self._sheet_refs_doc(), as_ref=True)
            except Exception:
                pass
        host = DrawSketchHost(sk, self)
        dlg = SKU.SketchDialog(self, sk, host, "Zeichnung - Blatt %d" % (self.cur + 1))
        if dlg.exec() != QDialog.Accepted:
            return
        sk2 = getattr(dlg.canvas, "d", None)
        if not isinstance(sk2, dict):
            sk2 = sk
        if not [e for e in sk2.get("ents", []) if not e.get("ref")]:
            if idx is not None:
                self.push_undo()
                self.state["annos"].pop(idx)
                self.rebuild()
            return
        self.push_undo()
        if idx is None:
            self.state["annos"].append({"t": "sk", "v": None, "sketch": sk2})
        else:
            self.state["annos"][idx]["sketch"] = sk2
        self.rebuild()
        self.hint("Skizze übernommen - Doppelklick auf eine Skizzenlinie öffnet sie wieder mit allen Abhängigkeiten.")

    def save_symbol_from(self, idx):
        a = self.state["annos"][idx]
        if a["t"] != "sk":
            return
        name, ok = QInputDialog.getText(self, "Als Symbol speichern", "Name des Symbols:")
        if not ok or not name.strip():
            return
        pls = DX.sketch_polylines(a["sketch"])
        if not pls:
            return
        x0 = min(p[0] for pl, _k in pls for p in pl)
        y0 = min(p[1] for pl, _k in pls for p in pl)
        lines = [[[[p[0] - x0, p[1] - y0] for p in pl], k] for pl, k in pls]
        DX.save_symbol(name.strip(), lines, [])
        self.hint("Symbol '%s' gespeichert - setzen mit Beschriften > Symbol." % name.strip())

    # ---- v7.4.5: pictures and PDF pages on the sheet
    def open_pictures(self, path):
        """v7.4.5: a picture or every page of a PDF as its own sheet, as large as possible, without title block"""
        e = os.path.splitext(path)[1].lower()
        if e == ".pdf":
            pages = IO.pdf_pages(path, 150)
        else:
            im = QImage(path)
            if im.isNull():
                raise IOError("Das Bild ließ sich nicht lesen.")
            pages = [(path, float(im.width()), float(im.height()))]
        for i, (fn, wmm, hmm) in enumerate(pages):
            if i:
                self.add_sheet()
            big, small = max(wmm, hmm), min(wmm, hmm)
            fmt = next((f_ for f_ in ("A4", "A3", "A2", "A1", "A0") if DR.SHEETS[f_][0] >= big - 2 and DR.SHEETS[f_][1] >= small - 2), "A3") \
                if e == ".pdf" else "A3"
            self.state["fmt"] = fmt
            self.fmt.blockSignals(True)
            self.fmt.setCurrentText(fmt)
            self.fmt.blockSignals(False)
            DR.tb_cfg(self.state)["mode"] = "none"
            self.state["bom"] = False
            self.rebuild()
            self.insert_picture(path if e != ".pdf" else path, page=i if e == ".pdf" else None, fill=True)
        if len(self.sheets) > 1:
            self.goto_sheet(0)
        try:
            self.tb["benennung"].setText(os.path.splitext(os.path.basename(path))[0])
        except Exception:
            pass
        self.hint("%s geöffnet: %d %s. Bild anklicken und verschieben, mit Maß, Text und Linien ergänzen." %
                  (os.path.basename(path), len(pages), "Seite" if len(pages) == 1 else "Seiten (je ein Blatt)"))
        return len(pages)

    def open_pdf_vector(self, path, pages=None, insert=False):
        """v7.6.0: PDF drawing as a drawing in single elements - lines, circles, arcs, areas, texts - each one can be
        selected, moved, changed and deleted; measuring gives true size (scale of the drawing read from the title block).
        insert=True: onto the current sheet (from the menu), else one sheet per page with the sheet of the PDF."""
        import pacad_pdfvec as PV
        n = PV.page_count(path)
        if pages is None:
            pages = list(range(n))
            if insert and n > 1:
                val, ok = QInputDialog.getInt(self, "PDF als Zeichnung", "Welche Seite (1 bis %d)?" % n, 1, 1, n)
                if not ok:
                    return 0
                pages = [val - 1]
        done, notes = 0, []
        for k, i in enumerate(pages):
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                P = PV.read_page(path, i)
            except Exception as e:
                QApplication.restoreOverrideCursor()
                QMessageBox.warning(self, "PDF als Zeichnung", "Seite %d ließ sich nicht lesen:\n%s" % (i + 1, e))
                continue
            QApplication.restoreOverrideCursor()
            if not insert and P.count() <= 3 and not P.lines and not P.fills and not P.images and P.texts and \
                    all("leerseite" in t[2].lower() for t in P.texts):
                continue                                      # empty page for double-sided printing (plans of PA Schematic)
            if P.count() == 0:
                notes.append("Seite %d enthält keine Linien oder Texte (eingescannt?) - sie kommt als Bild." % (i + 1))
                if done and not insert:
                    self.add_sheet()
                self.insert_picture(path, page=i, fill=not insert)
                done += 1
                continue
            if done and not insert:
                self.add_sheet()
            st = self.state
            ox = oy = 0.0
            if not insert:
                big, small = max(P.w, P.h), min(P.w, P.h)
                fmt = next((f_ for f_ in ("A4", "A3", "A2", "A1", "A0") if DR.SHEETS[f_][0] >= big - 2 and DR.SHEETS[f_][1] >= small - 2), "A0")
                if P.h > P.w + 1:
                    fmt += " hoch"                            # page in portrait format
                st["fmt"] = fmt
                self.fmt.blockSignals(True)
                self.fmt.setCurrentText(fmt)
                self.fmt.blockSignals(False)
                c_ = DR.tb_cfg(st)
                c_["mode"], c_["frame"] = "none", False      # the PDF brings its own frame and title block
                st["bom"] = False
                W, H = DR.SHEETS[fmt]
                ox, oy = (W - P.w) / 2 if P.w < W - 2 else 0.0, (H - P.h) / 2 if P.h < H - 2 else 0.0
                if P.scale:
                    st["scale"] = [P.scale[0], P.scale[1]]
                    st["scale_used"] = [P.scale[0], P.scale[1]]
                    self.scale.blockSignals(True)
                    self.scale.setCurrentText(DR.fmt_scale(P.scale))
                    self.scale.blockSignals(False)
            else:
                left, right, bottom, top = DR._frame(st["fmt"])
                ox, oy = left + 5, bottom + 5
            if P.count() > self.EXPLODE_MAX:                  # very large: as one view (still measurable)
                dxf = PV.to_dxf(P, os.path.join(os.path.expanduser("~"), ".pa_cad", "pdf_vektor",
                                                "%s_Seite%d.dxf" % (os.path.splitext(os.path.basename(path))[0], i + 1)))
                self.push_undo()
                ids = {x["id"] for x in st["views"]}
                m_ = 1
                while "P%d" % m_ in ids:
                    m_ += 1
                st["views"].append({"kind": "Plan", "added": True, "free": True, "id": "P%d" % m_, "dwg": dxf, "layout": "Model",
                                    "s": [1, 1], "label": os.path.splitext(os.path.basename(path))[0], "hidden": False,
                                    "ox": ox, "oy": oy})
                notes.append("Seite %d hat %d Elemente - sie steht als eine Ansicht auf dem Blatt (messen geht, 'DWG auflösen' zerlegt sie)." %
                             (i + 1, P.count()))
            else:
                self.push_undo()
                st["annos"].extend(PV.to_annos(P, ox, oy))
            self.rebuild()
            done += 1
            if not insert:
                try:
                    if not self.tb["benennung"].text().strip():
                        self.tb["benennung"].setText(os.path.splitext(os.path.basename(path))[0])
                except Exception:
                    pass
        if len(self.sheets) > 1 and not insert:
            self.goto_sheet(0)
        sc = self.state.get("scale_used") or [1, 1]
        self.hint("%s als Zeichnung geöffnet: %d %s in einzelnen Elementen - anklicken, verschieben, Doppelklick ändert, Entf löscht. "
                  "Messen rechnet mit dem Maßstab %s.%s" % (os.path.basename(path), done, "Seite" if done == 1 else "Seiten", DR.fmt_scale(sc),
                                                          (" " + " ".join(notes)) if notes else ""))
        return done

    def open_schematic(self, path, insert=False):
        """v7.6.0: a plan of PA Schematic (paschem, EasySchematic / project JSON, Stardraw, Q-SYS) - drawn by the installed
        PA Schematic exactly as it shows it (all sheets and racks), then in single elements: change, move, measure, add"""
        import pacad_schematic as SCH
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            pdf, note = SCH.to_pdf(path)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Plan aus PA Schematic", "Der Plan ließ sich nicht öffnen:\n%s" % e)
            return 0
        QApplication.restoreOverrideCursor()
        n = self.open_pdf_vector(pdf, insert=insert)
        if n and not insert:
            try:
                self.tb["benennung"].setText(os.path.splitext(os.path.basename(path))[0])
            except Exception:
                pass
        self.hint("%s geöffnet (%s): %d %s in einzelnen Elementen - Geräte, Leitungen, Texte und Bilder anklicken, verschieben, "
                  "ändern, messen und mit Maßen ergänzen." % (os.path.basename(path), note, n, "Blatt" if n == 1 else "Blätter"))
        return n

    def insert_schematic(self):
        path, _ = QFileDialog.getOpenFileName(self, "Plan aus PA Schematic einfügen", PJ.PRJ.start_dir("zng"),
                                              "PA Schematic, EasySchematic, Stardraw, Q-SYS (*.paschem *.json *.s07 *.s01 *.s05 *.sdp *.qsys);;Alle Dateien (*)")
        if path:
            self.open_schematic(path, insert=True)

    def insert_pdf_vector(self):
        path, _ = QFileDialog.getOpenFileName(self, "PDF-Zeichnung einfügen", PJ.PRJ.start_dir("zng"), "PDF-Zeichnungen (*.pdf);;Alle Dateien (*)")
        if path:
            self.open_pdf_vector(path, insert=True)

    def insert_picture(self, path=None, page=None, fill=False):
        """picture file or PDF page -> picture element. fill: as large as the sheet inside the frame (for opening a picture / PDF)"""
        if path is None:
            path, _ = QFileDialog.getOpenFileName(self, "Bild oder PDF einfügen", "",
                                                  "Bilder und PDF (*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff *.webp *.pdf);;Alle Dateien (*)")
            if not path:
                return None
        e = os.path.splitext(path)[1].lower()
        try:
            if e == ".pdf":
                n = IO.pdf_count(path)
                if page is None:
                    page = 0
                    if n > 1:
                        val, ok = QInputDialog.getInt(self, "PDF-Seite", "Welche Seite (1 bis %d)?" % n, 1, 1, n)
                        if not ok:
                            return None
                        page = val - 1
                fn, wmm, hmm = IO.pdf_pages(path, 150, [page])[0]
            else:
                fn = path
                im = QImage(fn)
                if im.isNull():
                    raise IOError("Das Bild ließ sich nicht lesen.")
                dpi = im.dotsPerMeterX() / 1000.0 or 0
                wmm, hmm = (im.width() / dpi, im.height() / dpi) if dpi > 0.5 else (im.width() * 0.2, im.height() * 0.2)
        except Exception as ex:
            QMessageBox.warning(self, "Bild einfügen", str(ex))
            return None
        sh = self.canvas.sheet
        W, H = (sh.W, sh.H) if sh is not None else DR.SHEETS.get(self.state.get("fmt", "A3"), (420.0, 297.0))
        if fill:
            m = 10.0
            k = min((W - 2 * m) / wmm, (H - 2 * m) / hmm)
        else:
            k = min(1.0, (W * 0.5) / wmm, (H * 0.5) / hmm)
        w, h = wmm * k, hmm * k
        cx, cy = W / 2.0, H / 2.0
        a = {"t": "img", "pts": [[cx - w / 2, cy + h / 2], [cx + w / 2, cy + h / 2], [cx + w / 2, cy - h / 2], [cx - w / 2, cy - h / 2]],
             "file": fn}
        self.push_undo()
        self.state["annos"].append(a)
        self.rebuild()
        self.hint("Bild eingefügt - mit der Maus verschieben, Doppelklick ändert die Größe.")
        return a

    # ---- v7.4.4: AV stamps
    def stamp_dialog(self, cur=None, edit=False):
        """choose stamp, colour, size and rotation -> (base, colour, size, rot) or None"""
        lst = DR.stamp_list()
        if not lst:
            QMessageBox.information(self, "AV-Stempel", "Der Ordner 'stempel' mit den Stempelbildern fehlt neben dem Programm.")
            return None
        cur = cur or self.stamp_cur or (lst[0][2], "Schwarz", 10.0, 0.0)
        d = QDialog(self)
        d.setWindowTitle("AV-Stempel")
        lay = QVBoxLayout(d)
        top = QHBoxLayout()
        rb_s, rb_w = QRadioButton("Schwarz (dunkles Feld, helles Zeichen)"), QRadioButton("Weiß (helles Feld, dunkles Zeichen)")
        (rb_w if cur[1] == "Weiss" else rb_s).setChecked(True)
        top.addWidget(rb_s)
        top.addWidget(rb_w)
        top.addStretch(1)
        top.addWidget(QLabel("Größe"))
        sz = QDoubleSpinBox()
        sz.setRange(2.0, 300.0)
        sz.setDecimals(1)
        sz.setSuffix(" mm")
        sz.setValue(float(cur[2]))
        sz.setToolTip("Kantenlänge des Stempels auf dem Blatt")
        top.addWidget(sz)
        top.addWidget(QLabel("Drehung"))
        ro = QComboBox()
        ro.addItems(["0°", "90°", "180°", "270°"])
        ro.setCurrentIndex(int(round(float(cur[3]) / 90.0)) % 4)
        top.addWidget(ro)
        lay.addLayout(top)
        d.setStyleSheet("QToolButton{border:2px solid transparent; border-radius:8px; padding:2px;}"
                        "QToolButton:hover{background:rgba(127,127,127,0.22);}"
                        "QToolButton:checked{border:2px solid %s; background:rgba(10,132,255,0.18);}" % INV.T.get("accent", "#0a84ff"))
        grid = QGridLayout()
        grid.setSpacing(6)
        btns = {}
        chosen = [cur[0]]

        def icons():
            col = "Weiss" if rb_w.isChecked() else "Schwarz"
            for b_, bt in btns.items():
                bt.setIcon(QIcon(QPixmap(DR.img_path("%s%s_%s.png" % (DR.STAMP, b_, col)))))

        def take(b_):
            chosen[0] = b_
            for k_, bt in btns.items():
                bt.setChecked(k_ == b_)
        for i, (nr, nm, base) in enumerate(lst):
            bt = QToolButton()
            bt.setCheckable(True)
            bt.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            bt.setIconSize(QSize(64, 64))
            bt.setText(nm)
            bt.setFixedSize(104, 100)
            bt.setToolTip("%s %s" % (nr, nm))
            bt.clicked.connect(lambda _=False, b_=base: take(b_))
            bt.setChecked(base == cur[0])
            grid.addWidget(bt, i // 6, i % 6)
            btns[base] = bt
        rb_s.toggled.connect(lambda _on: icons())
        icons()
        lay.addLayout(grid)
        if not edit:
            lb = QLabel("Nach OK: auf das Blatt klicken - jeder Klick setzt einen weiteren Stempel, Esc beendet.")
            lb.setStyleSheet("color:%s" % INV.T["muted"])
            lay.addWidget(lb)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        lay.addWidget(bb)
        self._stamp_dlg = (d, btns, rb_w, sz, ro)      # for tests
        if d.exec() != QDialog.Accepted:
            return None
        return (chosen[0], "Weiss" if rb_w.isChecked() else "Schwarz", float(sz.value()), ro.currentIndex() * 90.0)

    def pick_stamp(self):
        r = self.stamp_dialog()
        if not r:
            return False
        self.stamp_cur = r
        return True

    # ---- v7.4.4: balloons by the parts list
    def bom_numbers(self):
        """rows of the parts list: [(number, text of the row)]"""
        return DR.bom_numbers(self._bom_mapped())

    def balloons_set(self):
        return {str(a.get("n")) for a in self.state["annos"] if a["t"] == "balloon"}

    def pick_bom_rows(self, title, multi, preset=None, text=None):
        """choose rows of the parts list -> list of numbers (None = cancelled)"""
        rows = self.bom_numbers()
        have = self.balloons_set()
        d = QDialog(self)
        d.setWindowTitle(title)
        d.resize(560, 460)
        lay = QVBoxLayout(d)
        if text:
            lb = QLabel(text)
            lb.setWordWrap(True)
            lay.addWidget(lb)
        tw = QTableWidget(len(rows), 3)
        tw.setHorizontalHeaderLabels(["Pos.", "Stücklistenzeile", "in der Zeichnung"])
        tw.verticalHeader().setVisible(False)
        tw.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tw.setSelectionBehavior(QAbstractItemView.SelectRows)
        tw.setSelectionMode(QAbstractItemView.ExtendedSelection if multi else QAbstractItemView.SingleSelection)
        for i, (n, txt) in enumerate(rows):
            tw.setItem(i, 0, QTableWidgetItem(n))
            tw.setItem(i, 1, QTableWidgetItem(txt))
            tw.setItem(i, 2, QTableWidgetItem("gesetzt" if n in have else "fehlt"))
        tw.setColumnWidth(0, 60)
        tw.setColumnWidth(1, 340)
        tw.horizontalHeader().setStretchLastSection(True)
        if preset is None:
            preset = [n for n, _t in rows if n not in have]
            if not multi:
                preset = preset[:1]
        first = None
        for i, (n, _t) in enumerate(rows):
            if n in preset:
                for c in range(3):
                    tw.item(i, c).setSelected(True)
                first = i if first is None else first
        if first is not None:
            tw.scrollToItem(tw.item(first, 0))
        lay.addWidget(tw, 1)
        ed = None
        if not multi:
            hb = QHBoxLayout()
            hb.addWidget(QLabel("oder andere Nummer:"))
            ed = QLineEdit()
            ed.setMaximumWidth(90)
            hb.addWidget(ed)
            hb.addStretch(1)
            lay.addLayout(hb)
            tw.itemDoubleClicked.connect(lambda _i: d.accept())
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        lay.addWidget(bb)
        self._bal_dlg = (d, tw, ed)                # for tests
        if d.exec() != QDialog.Accepted:
            return None
        if ed is not None and ed.text().strip():
            return [ed.text().strip()]
        return [rows[i][0] for i in sorted({ix.row() for ix in tw.selectedIndexes()})]

    def ask_balloon_no(self, cur=None):
        """number for one balloon: from the parts list when there is one, else typed"""
        rows = self.bom_numbers()
        if not rows:
            nxt = int(cur) if cur and str(cur).isdigit() else 1 + sum(1 for x in self.state["annos"] if x["t"] == "balloon")
            n, ok = QInputDialog.getInt(self, "Positionsnummer", "Nummer:", nxt, 1, 999)
            return str(n), ok
        r = self.pick_bom_rows("Positionsnummer", False, [str(cur)] if cur else None,
                               "Zeile der Stückliste wählen - die Positionsnummer kommt aus der Stückliste.")
        if not r:
            return "", False
        return r[0], True

    def balloons_from_bom(self):
        """by hand, row by row: choose the rows, then click part and place for every number"""
        rows = self.bom_numbers()
        if not rows:
            QMessageBox.information(self, "Positionsnummern", "Diese Zeichnung hat keine Stückliste (Stückliste gibt es in der Zeichnung "
                                    "einer Baugruppe). Einzelne Nummern setzt das Werkzeug Pos.-Nr. - die Nummer tippst du dann ein.")
            return
        r = self.pick_bom_rows("Positionsnummern aus der Stückliste", True, None,
                               "Zeilen wählen, deren Positionsnummer du setzen willst (vorgewählt: alle, die in der Zeichnung noch fehlen). "
                               "Danach für jede Nummer: Stelle am Teil anklicken, dann die Nummer ablegen. Esc bricht ab.")
        if not r:
            return
        self.bal_queue = list(r)
        self.acts["balloon"].setChecked(True)
        self.canvas.set_tool("balloon")
        self.balloon_queue_step(start=True)

    def balloon_queue_step(self, start=False):
        q = self.bal_queue
        if q:
            txt = dict(self.bom_numbers()).get(q[0], "")
            self.hint("Pos. %s%s: Stelle am Teil anklicken, dann die Nummer ablegen  (noch %d, Esc bricht ab)" %
                      (q[0], " - " + txt if txt else "", len(q)))
        elif not start and getattr(self, "_bal_was_queue", False):
            self.hint("Alle gewählten Positionsnummern sind gesetzt.")
            self.acts["select"].setChecked(True)
            self.canvas.set_tool("select")
        self._bal_was_queue = bool(q)

    def auto_balloons(self):
        pts = self.bom_points
        tab = DR._bom_tab(self._bom_mapped())
        if not pts or not tab["rows"]:
            QMessageBox.information(self, "Positionsnummern", "Automatische Positionsnummern gibt es in der Zeichnung einer Baugruppe "
                                    "(mit Stückliste). Einzelne Nummern setzt das Werkzeug Pos.-Nr.")
            return
        titles = [str(c[0]) for c in tab["cols"]]
        ci_pos = next((i for i, t in enumerate(titles) if t.lower().startswith(("pos", "p."))), None)
        ci_file = next((i for i, t in enumerate(titles) if t.lower().startswith("datei")), None)
        ci_name = next((i for i, t in enumerate(titles) if t.lower().startswith("benennung")), None)
        out, used = [], set()
        for ri, row in enumerate(tab["rows"]):
            num = str(row[ci_pos]).strip() if ci_pos is not None and ci_pos < len(row) else str(ri + 1)
            hit = None
            rf = str(row[ci_file]).strip() if ci_file is not None and ci_file < len(row) else None
            rn = str(row[ci_name]).strip() if ci_name is not None and ci_name < len(row) else None
            for strict in (True, False):             # file and name first, then one of them
                for j, q in enumerate(pts):
                    if j in used:
                        continue
                    mf, mn = rf == q["file"], rn == q["name"]
                    if (mf and mn) or (not strict and (mf or mn)) or (strict and ((rf is None and mn) or (rn is None and mf))):
                        hit = j
                        break
                if hit is not None:
                    break
            if hit is None and ci_file is None and ci_name is None and ri < len(pts) and ri not in used:
                hit = ri
            if hit is not None and num:
                used.add(hit)
                out.append((num, pts[hit]["p"]))
        sel = self.canvas.sel
        vid = sel[1] if sel and sel[0] == "view" else None
        self.push_undo()
        n = DR.auto_balloons(self.state, self.canvas.sheet, out, vid)
        self.rebuild()
        got = {num for num, _p in out}
        miss = [nm for nm, _t in self.bom_numbers() if nm not in got and nm not in self.balloons_set()]
        self.hint("%d Positionsnummern gesetzt%s - einzeln mit der Maus verschiebbar.%s" %
                  (n, "" if n else " (alle schon vorhanden oder keine Zuordnung möglich)",
                   (" Ohne Zuordnung zu einem Bauteil: Pos. %s - über Beschriften > Pos.-Nr. aus Stückliste von Hand setzen." % ", ".join(miss[:12]))
                   if miss else ""))

    def rotate_view(self, deg=None, vid=None):
        """v7.4.4: turn a view on the sheet (deg counter-clockwise; None = ask)"""
        if vid is None:
            sel = self.canvas.sel
            vid = sel[1] if sel and sel[0] == "view" else None
            if vid is None:
                vs = [x for x in self.state["views"] if x["kind"] != DR.DETAIL]
                if len(vs) == 1:
                    vid = vs[0]["id"]
        if vid is None:
            QMessageBox.information(self, "Ansicht drehen", "Bitte erst die Ansicht anklicken, die gedreht werden soll.")
            return
        if deg is None:
            cur = next((float(x.get("rot", 0.0)) for x in self.state["views"] if x["id"] == vid), 0.0)
            val, ok = QInputDialog.getDouble(self, "Ansicht drehen", "Drehung der Ansicht in Grad (gegen den Uhrzeigersinn, 0 = nicht gedreht):",
                                             cur, -360.0, 360.0, 1)
            if not ok:
                return
            deg = val - cur
        self.push_undo()
        why = DR.rotate_view(self.state, self.canvas.sheet, vid, float(deg))
        if why:
            QMessageBox.information(self, "Ansicht drehen", why)
            return
        self.rebuild()
        self.hint("Ansicht gedreht - Maße, Texte und Positionsnummern der Ansicht sind mitgedreht. Die Ansicht ist jetzt frei verschiebbar.")

    def edit_view(self, vid):
        r = self.view_dialog(vid)
        if r and r[0].exec() == QDialog.Accepted:
            r[1]()

    def _apply_view(self, vid, v, s, g, sc, ex, ey, fr, x0, y0):
        self.push_undo()
        cur = [x for x in self.state["views"] if x["id"] == vid][0]
        txt = sc.currentText().strip()
        if not txt or txt.startswith("Vom Blatt"):
            cur.pop("s", None)
        else:
            val = DR.parse_scale(txt)
            if val is None:
                QMessageBox.warning(self, "Maßstab", "\"%s\" ist kein Maßstab.\nBeispiele: 1:7   1:12,5   3:1   2,5:1" % txt)
                return
            cur["s"] = val
        if fr.isChecked():
            cur["free"] = True
        else:
            cur.pop("free", None)
        ns = DR.view_scale(self.state, cur)
        cur["ox"] = ex.value() - g.bbox[0] * ns
        cur["oy"] = ey.value() - g.bbox[1] * ns
        if abs(ns - s) > 1e-9 or abs(ex.value() - x0) > 1e-6 or abs(ey.value() - y0) > 1e-6:
            if v["kind"] in ("Draufsicht", "Seitenansicht von links", DR.SECTION):
                cur["free"] = True
        self.rebuild()

    def toggle_align(self, vid):
        self.push_undo()
        cur = [x for x in self.state["views"] if x["id"] == vid][0]
        if cur.get("free"):
            cur.pop("free")
            front = [x for x in self.state["views"] if x["kind"] == "Vorderansicht"]
            if front:
                if cur["kind"] == "Draufsicht":
                    cur["ox"] = front[0]["ox"]
                elif cur["kind"] == "Seitenansicht von links":
                    cur["oy"] = front[0]["oy"]
        else:
            cur["free"] = True
        self.rebuild()

    def marking_menu(self, owner):
        cv = self.canvas
        T = lambda k: (lambda: (self.acts[k].setChecked(True), cv.set_tool(k)))
        slots = {"N": ("Bemaßung", T("dim")), "NO": ("Positionsnummer", T("balloon")), "O": ("Text", T("text")),
                 "SO": ("Linie", T("line")), "S": ("OK", T("select")), "SW": ("Mittellinie", T("cline")),
                 "NW": ("Rückgängig", self.do_undo)}
        over = [("Messen (M)", T("measure")), None]
        if owner and owner[0] == "view":
            vid = owner[1]
            v = [x for x in self.state["views"] if x["id"] == vid]
            slots["W"] = ("Ansicht bearbeiten", lambda: self.edit_view(vid))
            over += [("Drehen 90° links", lambda: self.rotate_view(90.0, vid)), ("Drehen 90° rechts", lambda: self.rotate_view(-90.0, vid)),
                     ("Drehen 180°", lambda: self.rotate_view(180.0, vid)), ("Drehen um Winkel ...", lambda: self.rotate_view(None, vid)), None]
            if v and v[0]["kind"] in ("Draufsicht", "Seitenansicht von links", DR.SECTION):
                over.append(("Ausrichtung wiederherstellen" if v[0].get("free") else "Ausrichtung aufheben",
                             lambda: self.toggle_align(vid)))
            over += [("Ansicht löschen", lambda: self.delete(owner)), None]
        elif owner and owner[0] == "anno":
            i = owner[1]
            over += [("Bearbeiten", lambda: self.edit_anno(i)), ("Löschen", lambda: self.delete(owner)), None]
            if self.state["annos"][i]["t"] == "sk":
                over += [("Skizze als Symbol speichern ...", lambda: self.save_symbol_from(i)), None]
        elif owner and owner[0] == "bom":
            for pos in DR.BOM_POS:
                over.append(("Stückliste " + pos, lambda p=pos: self.bom_pos.setCurrentText(p)))
            if self.bom_edit is not None:
                over.append(("Stückliste bearbeiten ...", self._edit_bom))
            over.append(None)
        elif owner and owner[0] == "tb":
            for pos in DR.TB_POS[:4]:
                over.append(("Schriftfeld " + pos, lambda p=pos: self.tb_pos.setCurrentText(p)))
            over.append(None)
        over += [("Neu anordnen", self.relayout), ("Alles zoomen", cv.fit)]
        return slots, over

    def _del_sel(self):
        if self.canvas.sel:
            self.delete(self.canvas.sel)
            self.canvas.sel = None

    def edit_anno(self, idx):
        a = self.state["annos"][idx]
        if self.edit_anno_x(idx, a):                     # v7.5.0
            return
        if a["t"] == "img":                              # v7.4.4: stamp - choose again; other picture - size
            xs, ys = [q[0] for q in a["pts"]], [q[1] for q in a["pts"]]
            cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
            if a.get("stamp"):
                r = self.stamp_dialog((a["stamp"], a.get("col", "Schwarz"), a.get("size", 10.0), a.get("rot", 0.0)), edit=True)
                if r:
                    self.push_undo()
                    self.state["annos"][idx] = DR.stamp_anno(r[0], r[1], cx, cy, r[2], r[3])
                    self.rebuild()
                return
            w0 = max(xs) - min(xs)
            val, ok = QInputDialog.getDouble(self, "Bild", "Breite des Bildes auf dem Blatt (mm) - die Höhe folgt im gleichen Verhältnis:",
                                             w0, 1.0, 5000.0, 1)
            if ok and w0 > 1e-9:
                self.push_undo()
                f_ = val / w0
                a["pts"] = [[cx + (q[0] - cx) * f_, cy + (q[1] - cy) * f_] for q in a["pts"]]
                self.rebuild()
            return
        if a["t"] == "geo" and a.get("g") in ("circ", "arc"):          # v7.6.0: size of circles and arcs (also from PDF drawings)
            ks = DR.scale_of(self.state) or 1.0
            what = "Durchmesser" if a["g"] == "circ" else "Radius"
            it, ok = QInputDialog.getItem(self, "Kreis" if a["g"] == "circ" else "Bogen", "Ändern:", [what + " ...", "Linienart ..."], 0, False)
            if not ok:
                return
            if it.startswith(what):
                cur = (2 * a["r"] if a["g"] == "circ" else a["r"]) / ks
                val, ok = QInputDialog.getDouble(self, what, "%s in mm (Maßstab %s:%s herausgerechnet):" % ((what,) + tuple(DR.fmt(x) for x in (self.state.get("scale_used") or [1, 1]))),
                                                 round(cur, 3), 0.001, 1e6, 3)
                if ok and val > 0:
                    self.push_undo()
                    a["r"] = (val / 2 if a["g"] == "circ" else val) * ks
                    self.rebuild()
                return
        if a["t"] in ("line", "holes", "geo"):
            if a["t"] != "holes":                    # v7.1.0: double click on hand-drawn geometry = line type
                kinds = [k for k, _n in LINE_KINDS]
                names = [n for _k, n in LINE_KINDS]
                cur = kinds.index(a.get("kind", "thin")) if a.get("kind", "thin") in kinds else 1
                n, ok = QInputDialog.getItem(self, "Linienart", "Linienart:", names, cur, False)
                if ok:
                    self.push_undo()
                    a["kind"] = kinds[names.index(n)]
                    self.rebuild()
            return
        if a["t"] == "fdim":
            txt, ok = QInputDialog.getText(self, "Maß frei", "Maßtext (leer = gemessener Wert):", text=a.get("txt", ""))
            if ok:
                self.push_undo()
                a["txt"] = txt.strip()
                self.rebuild()
            return
        if a["t"] in ("leader", "surf", "weld", "fcf", "datum"):
            b = copy.deepcopy(a)
            d = SymbolDialog(self, b)
            if d.exec() == QDialog.Accepted:
                d.apply()
                self.push_undo()
                self.state["annos"][idx] = b
                self.rebuild()
            return
        if a["t"] == "balloon":                          # v7.5.0: number, shape, quantity, attached numbers
            d = BalloonDialog(self, a, self)
            if d.exec() == QDialog.Accepted:
                self.push_undo()
                self.state["annos"][idx] = d.result()
                self.rebuild()
            return
        d = AnnoDialog(self, copy.deepcopy(a))
        if d.exec() == QDialog.Accepted:
            self.push_undo()
            d.apply()
            self.state["annos"][idx] = d.a
            self.rebuild()

    FMTS = [("dwg", "AutoCAD DWG (*.dwg)"), ("dxf", "DXF (*.dxf)"), ("pdf", "PDF (*.pdf)"),
            ("svg", "SVG (*.svg)"), ("png", "PNG (*.png)")]

    def export(self, ext=None):
        """ext None = dialog with format choice, DWG preselected."""
        sheet = self.canvas.sheet
        if not sheet:
            return
        base = (self.tb["zeichnungsnr"].text() or "Zeichnung").replace(" ", "_")
        if ext is None:
            flt = ";;".join(t for _k, t in self.FMTS)
            path, sel = QFileDialog.getSaveFileName(self, "Zeichnung speichern - Format wählen  [Projekt: %s]" % PJ.PRJ.name(),
                                                    os.path.join(PJ.PRJ.start_dir("zng"), base + ".dwg"),
                                                    flt, self.FMTS[0][1])
            if not path:
                return
            ext = next((k for k, t in self.FMTS if t == sel), "dwg")
            e2 = os.path.splitext(path)[1].lower().lstrip(".")
            if e2 in [k for k, _t in self.FMTS]:
                ext = e2
            else:
                path += "." + ext
        else:
            path, _ = QFileDialog.getSaveFileName(self, "Zeichnung speichern", os.path.join(PJ.PRJ.start_dir("zng"), base + "." + ext),
                                                  "%s (*.%s)" % (ext.upper(), ext))
        if not path:
            return
        try:
            if ext == "dwg":
                DR.export_dwg(sheet, path, self.settings.get("dwg_version", "R2018"),
                              self.settings.get("oda_path"))
            else:
                if ext == "pdf" and len(self.sheets) > 1:
                    DR.export_pdf_multi(self.all_sheets(), path)          # all sheets in one PDF
                else:
                    {"dxf": DR.export_dxf, "pdf": DR.export_pdf, "svg": DR.export_svg,
                     "png": DR.export_png}[ext](sheet, path)
            if len(self.sheets) > 1 and ext != "pdf":
                self.hint("Gespeichert wurde Blatt %d. Alle Blätter in einer Datei gibt es als PDF." % (self.cur + 1))
            PJ.PRJ.file_saved(path, "zng", getattr(self.doc, "path", "") or "")
            QMessageBox.information(self, "Gespeichert", "%s\n\nIm Projekt '%s' unter Zeichnungen." % (path, PJ.PRJ.name()))
        except IO.IOError2 as e:
            if ext == "dwg":
                alt = os.path.splitext(path)[0] + ".dxf"
                try:
                    DR.export_dxf(sheet, alt)
                    PJ.PRJ.file_saved(alt, "zng", getattr(self.doc, "path", "") or "")
                    QMessageBox.warning(self, "DWG", "%s\n\nStatt DWG wurde %s gespeichert (gleicher Inhalt)." % (e, os.path.basename(alt)))
                except Exception as e2:
                    QMessageBox.critical(self, "Export", str(e2))
            else:
                QMessageBox.warning(self, "Export", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Export", str(e))

    def accept(self):
        if getattr(self.doc, "standalone", False):
            if self.save_zng() is None:              # v7.1.0: a drawing of its own is saved to its file
                return
            super().accept()
            return
        wk = self.doc.meta.get("werkstoff")
        self._to_doc()
        self.doc.meta["werkstoff"] = wk
        super().accept()



# ==========================================================================
# v7.5.0: dialogs for the Inventor drawing tools
# ==========================================================================
class DimDialog(QDialog):
    """every dimension: value, prefix / suffix, precision, tolerance (incl. ISO 286 fits), basic / reference /
    inspection, arrows, extension lines, text position"""

    def __init__(self, parent, a, value_txt):
        super().__init__(parent)
        self.setWindowTitle("Maß bearbeiten")
        self.a = a
        lay = QVBoxLayout(self)
        f = QFormLayout()
        lay.addLayout(f)
        f.addRow("Gemessener Wert", QLabel(value_txt))
        self.pre = QLineEdit(a.get("pre", ""))
        self.suf = QLineEdit(a.get("suf", ""))
        self.txt = QLineEdit(a.get("txt", ""))
        f.addRow("Präfix (z. B. 4x  oder  Ø)", self.pre)
        f.addRow("Suffix (z. B.  tief)", self.suf)
        f.addRow("Text ersetzen (leer = Wert)", self.txt)
        self.prec = QComboBox()
        self.prec.addItems(["wie Maßstil", "0", "0,0", "0,00", "0,000", "0,0000"])
        self.prec.setCurrentIndex(0 if a.get("prec") is None else int(a["prec"]) + 1)
        f.addRow("Genauigkeit", self.prec)
        self.tolk = QComboBox()
        for k, nm in DX.TOL_KINDS:
            self.tolk.addItem(nm, k)
        self.tolk.setCurrentIndex(max(0, self.tolk.findData(a.get("tolk", ""))))
        f.addRow("Toleranz / Art", self.tolk)
        self.tp = QDoubleSpinBox()
        self.tm = QDoubleSpinBox()
        for w, k, d in ((self.tp, "tp", 0.1), (self.tm, "tm", 0.1)):
            w.setRange(-100, 100)
            w.setDecimals(4)
            w.setSingleStep(0.01)
            w.setValue(float(a.get(k, d) if a.get(k) is not None else d))
        f.addRow("Oberes Abmaß (+)", self.tp)
        f.addRow("Unteres Abmaß (-)", self.tm)
        self.fit = QComboBox()
        self.fit.setEditable(True)
        self.fit.addItems(FITS)
        self.fit.setCurrentText(a.get("fit", "H7"))
        f.addRow("Passung (Bohrung / Welle, z. B. H7 oder H7/g6)", self.fit)
        self.fshow = QComboBox()
        for k, nm in DX.FIT_SHOW:
            self.fshow.addItem(nm, k)
        self.fshow.setCurrentIndex(max(0, self.fshow.findData(a.get("fshow", "code"))))
        f.addRow("Passung anzeigen", self.fshow)
        self.rate = QLineEdit(str(a.get("rate", "100%")))
        f.addRow("Prüfhäufigkeit (Prüfmaß)", self.rate)
        self.arrow = QComboBox()
        self.arrow.addItem("wie Maßstil", "")
        for k, nm in DX.ARROWS:
            self.arrow.addItem(nm, k)
        self.arrow.setCurrentIndex(max(0, self.arrow.findData(a.get("arrow", "") or "")))
        f.addRow("Maßbegrenzung", self.arrow)
        self.e1 = QCheckBox("Hilfslinie 1")
        self.e2 = QCheckBox("Hilfslinie 2")
        self.e1.setChecked(a.get("ext1") is not False)
        self.e2.setChecked(a.get("ext2") is not False)
        hb = QHBoxLayout()
        hb.addWidget(self.e1)
        hb.addWidget(self.e2)
        hb.addStretch(1)
        if a["t"] in ("dim", "fdim", "bdim", "cdim"):
            f.addRow("Hilfslinien anzeigen", hb)
        self.tx = QDoubleSpinBox()
        self.tx.setRange(-500, 500)
        self.tx.setSuffix(" mm")
        self.tx.setValue(float(a.get("tx", 0.0) or 0.0))
        if a["t"] in ("dim", "fdim", "bdim", "cdim"):
            f.addRow("Text verschieben (entlang der Maßlinie)", self.tx)
        self.mode = None
        if a["t"] in ("dim", "fdim", "bdim", "cdim", "odim") and a.get("mode") is not None and a.get("g") != "dia":
            self.mode = QComboBox()
            items = [("h", "waagerecht"), ("v", "senkrecht")] + ([("a", "ausgerichtet")] if a["t"] in ("dim", "fdim") else [])
            for k, nm in items:
                self.mode.addItem(nm, k)
            self.mode.setCurrentIndex(max(0, self.mode.findData(a.get("mode", "h"))))
            f.addRow("Richtung", self.mode)
        self.rad = None
        if a["t"] == "dia":
            self.rad = QCheckBox("als Radius (R) angeben")
            self.rad.setChecked(bool(a.get("rad")))
            f.addRow("", self.rad)
        self.gap = None
        if a["t"] == "bdim":
            self.gap = QDoubleSpinBox()
            self.gap.setRange(3, 40)
            self.gap.setSuffix(" mm")
            self.gap.setValue(float(a.get("gap") or DX.S(None, "gap")))
            f.addRow("Abstand der Maßlinien", self.gap)
        self.prev = QLabel()
        self.prev.setStyleSheet("font-size:12pt; padding:6px;")
        lay.addWidget(self.prev)
        for w in (self.pre, self.suf, self.txt, self.rate):
            w.textChanged.connect(self._upd)
        for w in (self.prec, self.tolk, self.fshow, self.fit):
            w.currentIndexChanged.connect(self._upd)
        self.fit.editTextChanged.connect(self._upd)
        for w in (self.tp, self.tm):
            w.valueChanged.connect(self._upd)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self.value = None
        self._upd()

    def collect(self):
        a = dict(self.a)
        a["pre"], a["suf"], a["txt"] = self.pre.text(), self.suf.text(), self.txt.text()
        a["prec"] = None if self.prec.currentIndex() == 0 else self.prec.currentIndex() - 1
        a["tolk"] = self.tolk.currentData()
        a["tp"], a["tm"] = self.tp.value(), self.tm.value()
        a["fit"], a["fshow"] = self.fit.currentText().strip(), self.fshow.currentData()
        a["rate"] = self.rate.text()
        a["arrow"] = self.arrow.currentData() or None
        a["ext1"] = None if self.e1.isChecked() else False
        a["ext2"] = None if self.e2.isChecked() else False
        a["tx"] = self.tx.value()
        if self.mode is not None:
            a["mode"] = self.mode.currentData()
        if self.rad is not None:
            a["rad"] = self.rad.isChecked()
        if self.gap is not None:
            a["gap"] = self.gap.value()
        for k in [k for k, v in a.items() if v is None]:
            a.pop(k)
        a.pop("auto", None)
        if "tol" in a and a.get("tolk"):
            a["tol"] = ""
        return a

    def _upd(self, *_):
        tk = self.tolk.currentData()
        for w, on in ((self.tp, tk in ("sym", "dev", "lim", "liml")), (self.tm, tk in ("dev", "lim", "liml")),
                      (self.fit, tk == "fit"), (self.fshow, tk == "fit"), (self.rate, tk == "insp")):
            w.setEnabled(on)
        try:
            a = self.collect()
            v = self.value if self.value is not None else 20.0
            kind = {"dia": "rad" if a.get("rad") else "dia", "angle": "ang"}.get(a["t"], "lin")
            c = DX.compose(a, getattr(self, "_val", v), kind)
            t = DX.plain(c)
            if c.get("box"):
                t = "[ %s ]" % t
            if c.get("insp"):
                t = "( %s | %s )" % (t, c.get("rate", ""))
            self.prev.setText("Vorschau:  " + t)
        except Exception as e:
            self.prev.setText("Vorschau: -  (%s)" % e)


class HoleNoteDialog(QDialog):
    KINDS = ["Bohrung", "Gewinde", "Senkung", "Ansenkung"]

    def __init__(self, parent, cfg):
        super().__init__(parent)
        self.setWindowTitle("Bohrungs- / Gewindebeschriftung")
        self.c = dict(cfg)
        f = QFormLayout(self)
        self.n = QSpinBox()
        self.n.setRange(1, 999)
        self.n.setValue(int(cfg.get("n", 1)))
        f.addRow("Anzahl (gleiche Bohrungen)", self.n)
        self.kind = QComboBox()
        self.kind.addItems(self.KINDS)
        self.kind.setCurrentText(cfg.get("kind", "Bohrung"))
        f.addRow("Art", self.kind)
        self.d = QDoubleSpinBox()
        self.d.setRange(0.1, 5000)
        self.d.setDecimals(2)
        self.d.setValue(float(cfg.get("d", 10)))
        f.addRow("Bohrung Ø", self.d)
        self.fit = QLineEdit(cfg.get("fit", ""))
        f.addRow("Passung (z. B. H7)", self.fit)
        self.depth = QComboBox()
        self.depth.setEditable(True)
        self.depth.addItems(["DURCH", ""])
        self.depth.setCurrentText(str(cfg.get("depth", "DURCH")))
        f.addRow("Tiefe (DURCH oder Wert)", self.depth)
        self.thread = QComboBox()
        self.thread.addItems([t[0] for t in DX.THREADS])
        self.thread.setCurrentText(cfg.get("thread", "M8"))
        f.addRow("Gewinde", self.thread)
        self.tolcls = QLineEdit(cfg.get("tolcls", "6H"))
        f.addRow("Toleranzklasse", self.tolcls)
        self.core = QLineEdit(str(cfg.get("core", "")))
        f.addRow("Kernloch Ø (leer = ohne)", self.core)
        self.cdepth = QLineEdit(str(cfg.get("cdepth", "")))
        f.addRow("Kernloch-Tiefe", self.cdepth)
        self.csk_d = QLineEdit(str(cfg.get("csk_d", "")))
        self.csk_a = QLineEdit(str(cfg.get("csk_a", "90")))
        f.addRow("Senkung Ø (leer = ohne)", self.csk_d)
        f.addRow("Senkwinkel °", self.csk_a)
        self.cb_d = QLineEdit(str(cfg.get("cb_d", "")))
        self.cb_t = QLineEdit(str(cfg.get("cb_t", "")))
        f.addRow("Ansenkung Ø (leer = ohne)", self.cb_d)
        f.addRow("Ansenktiefe", self.cb_t)
        self.prev = QLabel()
        self.prev.setStyleSheet("font-size:12pt; padding:6px;")
        f.addRow(self.prev)
        for w in (self.fit, self.tolcls, self.core, self.cdepth, self.csk_d, self.csk_a, self.cb_d, self.cb_t):
            w.textChanged.connect(self._upd)
        for w in (self.kind, self.thread):
            w.currentIndexChanged.connect(self._upd)
        self.depth.editTextChanged.connect(self._upd)
        self.n.valueChanged.connect(self._upd)
        self.d.valueChanged.connect(self._upd)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)
        self._upd()

    def cfg(self):
        c = {"n": self.n.value(), "kind": self.kind.currentText(), "d": self.d.value(), "fit": self.fit.text().strip(),
             "depth": self.depth.currentText().strip(), "thread": self.thread.currentText(), "tolcls": self.tolcls.text().strip(),
             "core": self.core.text().strip().replace(",", "."), "cdepth": self.cdepth.text().strip(),
             "csk_d": self.csk_d.text().strip().replace(",", "."), "csk_a": self.csk_a.text().strip().replace(",", ".") or "90",
             "cb_d": self.cb_d.text().strip().replace(",", "."), "cb_t": self.cb_t.text().strip()}
        for k in ("core", "csk_d", "cb_d"):
            try:
                float(c[k]) if c[k] else None
            except ValueError:
                c[k] = ""
        return c

    def _upd(self, *_):
        try:
            self.prev.setText("Vorschau:\n" + "\n".join(DX.hole_note(self.cfg())))
        except Exception as e:
            self.prev.setText(str(e))


class TableDialog(QDialog):
    """general table (allgemeine Tabelle) - title, rows and columns free"""

    def __init__(self, parent, a):
        super().__init__(parent)
        self.setWindowTitle("Allgemeine Tabelle")
        self.resize(640, 420)
        self.a = a
        lay = QVBoxLayout(self)
        hb = QHBoxLayout()
        self.title = QLineEdit(a.get("title", ""))
        hb.addWidget(QLabel("Titel"))
        hb.addWidget(self.title, 1)
        rows = a.get("rows") or [[""]]
        self.nr = QSpinBox()
        self.nr.setRange(1, 200)
        self.nr.setValue(len(rows))
        self.nc = QSpinBox()
        self.nc.setRange(1, 30)
        self.nc.setValue(max(len(r) for r in rows))
        hb.addWidget(QLabel("Zeilen"))
        hb.addWidget(self.nr)
        hb.addWidget(QLabel("Spalten"))
        hb.addWidget(self.nc)
        lay.addLayout(hb)
        self.tw = QTableWidget(len(rows), self.nc.value())
        for i, r in enumerate(rows):
            for j, v in enumerate(r):
                self.tw.setItem(i, j, QTableWidgetItem(str(v)))
        lay.addWidget(self.tw, 1)
        self.nr.valueChanged.connect(lambda n: self.tw.setRowCount(n))
        self.nc.valueChanged.connect(lambda n: self.tw.setColumnCount(n))
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def result_anno(self):
        rows = []
        for i in range(self.tw.rowCount()):
            rows.append([(self.tw.item(i, j).text() if self.tw.item(i, j) else "") for j in range(self.tw.columnCount())])
        a = dict(self.a)
        a.update({"t": "gtab", "title": self.title.text(), "rows": rows, "v": None})
        return a


class StyleDialog(QDialog):
    """dimension style of the drawing (Inventor: Stil- und Normen-Editor, Bemaßung)"""

    def __init__(self, parent, st):
        super().__init__(parent)
        self.setWindowTitle("Maßstil der Zeichnung")
        self.st = dict(st)
        f = QFormLayout(self)
        self.prec = QComboBox()
        self.prec.addItems(["so viele wie nötig (bis 0,00)", "0", "0,0", "0,00", "0,000"])
        self.prec.setCurrentIndex(0 if st.get("prec") is None else int(st["prec"]) + 1)
        f.addRow("Genauigkeit Längen", self.prec)
        self.aprec = QComboBox()
        self.aprec.addItems(["so viele wie nötig", "0°", "0,0°", "0,00°"])
        self.aprec.setCurrentIndex(0 if st.get("aprec") is None else int(st["aprec"]) + 1)
        f.addRow("Genauigkeit Winkel", self.aprec)
        self.arrow = QComboBox()
        for k, nm in DX.ARROWS:
            self.arrow.addItem(nm, k)
        self.arrow.setCurrentIndex(max(0, self.arrow.findData(st.get("arrow", "pfeil"))))
        f.addRow("Maßbegrenzung", self.arrow)
        self.h = QDoubleSpinBox()
        self.h.setRange(1.8, 10)
        self.h.setSuffix(" mm")
        self.h.setValue(float(st.get("h", 3.5)))
        f.addRow("Schrifthöhe Maßzahl", self.h)
        self.gap = QDoubleSpinBox()
        self.gap.setRange(3, 40)
        self.gap.setSuffix(" mm")
        self.gap.setValue(float(st.get("gap", 8.0)))
        f.addRow("Abstand Basismaße / Anordnen", self.gap)
        self.bshape = QComboBox()
        for k, nm in DX.BAL_SHAPES:
            self.bshape.addItem(nm, k)
        self.bshape.setCurrentIndex(max(0, self.bshape.findData(st.get("bal_shape", "kreis"))))
        f.addRow("Positionsnummer Form", self.bshape)
        self.br = QDoubleSpinBox()
        self.br.setRange(2.5, 15)
        self.br.setSuffix(" mm")
        self.br.setValue(float(st.get("bal_r", 5.0)))
        f.addRow("Positionsnummer Radius", self.br)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def result(self):
        return {"prec": None if self.prec.currentIndex() == 0 else self.prec.currentIndex() - 1,
                "aprec": None if self.aprec.currentIndex() == 0 else self.aprec.currentIndex() - 1,
                "arrow": self.arrow.currentData(), "h": self.h.value(), "gap": self.gap.value(),
                "bal_shape": self.bshape.currentData(), "bal_r": self.br.value()}


class BalloonDialog(QDialog):
    """position number: number (from the parts list), shape, size, end of the leader, quantity (split balloon),
    attached numbers (stacked balloons)"""

    def __init__(self, parent, a, dlg):
        super().__init__(parent)
        self.setWindowTitle("Positionsnummer")
        self.a, self.dlg = dict(a), dlg
        f = QFormLayout(self)
        hb = QHBoxLayout()
        self.n = QLineEdit(str(a.get("n", "")))
        hb.addWidget(self.n, 1)
        b = QPushButton("aus Stückliste ...")
        b.clicked.connect(self._pick)
        hb.addWidget(b)
        f.addRow("Nummer", hb)
        self.shape = QComboBox()
        self.shape.addItem("wie Maßstil", "")
        for k, nm in DX.BAL_SHAPES:
            self.shape.addItem(nm, k)
        self.shape.setCurrentIndex(max(0, self.shape.findData(a.get("shape", "") or "")))
        f.addRow("Form", self.shape)
        self.r = QDoubleSpinBox()
        self.r.setRange(0, 15)
        self.r.setSpecialValueText("wie Maßstil")
        self.r.setSuffix(" mm")
        self.r.setValue(float(a.get("r", 0) or 0))
        f.addRow("Radius", self.r)
        self.end = QComboBox()
        for k, nm in (("punkt", "Punkt"), ("pfeil", "Pfeil"), ("keine", "ohne")):
            self.end.addItem(nm, k)
        self.end.setCurrentIndex(max(0, self.end.findData(a.get("end", "punkt"))))
        f.addRow("Ende der Hinweislinie", self.end)
        self.qty = QLineEdit(str(a.get("qty", "") or dlg.bom_qty(a.get("n", ""))))
        f.addRow("Menge (geteilte Positionsnummer)", self.qty)
        self.more = QLineEdit(", ".join(str(x) for x in (a.get("more") or [])))
        f.addRow("Angehängte Nummern (z. B. 7, 8)", self.more)
        self.sdir = QComboBox()
        for k, nm in (("r", "rechts"), ("l", "links"), ("o", "oben"), ("u", "unten")):
            self.sdir.addItem(nm, k)
        self.sdir.setCurrentIndex(max(0, self.sdir.findData(a.get("stack_dir", "r"))))
        f.addRow("Angehängte stapeln nach", self.sdir)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def _pick(self):
        r = self.dlg.pick_bom_rows("Positionsnummer", False, [self.n.text()], "Zeile der Stückliste wählen.")
        if r:
            self.n.setText(r[0])
            q = self.dlg.bom_qty(r[0])
            if q:
                self.qty.setText(q)

    def result(self):
        a = dict(self.a)
        a["n"] = self.n.text().strip()
        a["shape"] = self.shape.currentData() or None
        a["r"] = self.r.value() or None
        a["end"] = self.end.currentData()
        a["qty"] = self.qty.text().strip()
        a["more"] = [x.strip() for x in self.more.text().replace(";", ",").split(",") if x.strip()]
        a["stack_dir"] = self.sdir.currentData()
        for k in [k for k, v in a.items() if v is None]:
            a.pop(k)
        return a


class DrawSketchHost:
    """host for a sketch on the drawing sheet: parameters live in the sketch itself"""

    def __init__(self, sk, dlg):
        self.sk, self.dlg = sk, dlg
        self.sk.setdefault("params", [])
        self.tool_changed = lambda k: None

    def evaluate(self, expr, env):
        import pacad_model as M
        return M.evaluate(expr, env)

    def env(self):
        import pacad_model as M
        e = {}
        for p in self.sk["params"]:
            try:
                e[p["name"]] = M.evaluate(p["expr"], e)
            except Exception:
                e[p["name"]] = 0.0
        return e

    def new_param(self, expr):
        names = {p["name"] for p in self.sk["params"]}
        n = 0
        while "s%d" % n in names:
            n += 1
        self.sk["params"].append({"name": "s%d" % n, "expr": expr})
        return "s%d" % n

    def set_param(self, name, expr):
        for p in self.sk["params"]:
            if p["name"] == name:
                p["expr"] = expr

    def param_expr(self, name):
        for p in self.sk["params"]:
            if p["name"] == name:
                return p["expr"]
        return str(name)

    def del_param(self, name):
        self.sk["params"] = [p for p in self.sk["params"] if p["name"] != name]

    def read_2d(self, path):
        return IO.read_2d(path)
