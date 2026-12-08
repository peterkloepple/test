# ==========================================================================
# PA CAD - pacad_plan.py
# Version : 5.9.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Zweck   : Plan-Betrachter fuer beliebige DWG- und DXF-Dateien (Plaene, Grundrisse, Schemata):
#           vollstaendige Darstellung mit Bloecken, Texten, Massen, Schraffuren, Layern und
#           Layouts; Zoomen, Messen, Layer schalten, PDF / Bild speichern, als Skizze uebernehmen
# ==========================================================================
import os
import math

from PySide6.QtCore import Qt, QRectF, QPointF, Signal, QSizeF, QMarginsF
from PySide6.QtGui import QColor, QPainter, QPen, QImage, QPageSize, QPageLayout, QPdfWriter, QAction, QBrush, QTransform
from PySide6.QtWidgets import (QMainWindow, QGraphicsView, QGraphicsScene, QDockWidget, QListWidget, QListWidgetItem, QWidget,
                               QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QToolBar, QFileDialog, QMessageBox, QApplication,
                               QGraphicsLineItem, QGraphicsPathItem, QComboBox)

VERSION = "5.9.0"
APP = "PA CAD"
BG_DARK, BG_LIGHT = "#1c2430", "#ffffff"
UNITS = {0: "", 1: "Zoll", 2: "Fuß", 4: "mm", 5: "cm", 6: "m", 7: "km"}


def layer_names(ddoc):
    """all layers that carry something (layer table + layers only used by entities)"""
    names = {ly.dxf.name for ly in ddoc.layers}
    for lay in ddoc.layouts:
        for e in lay:
            try:
                names.add(e.dxf.layer)
            except Exception:
                pass
    return sorted(names, key=lambda n: n.lower())


def layer_color(ddoc, name):
    try:
        from ezdxf import colors
        ly = ddoc.layers.get(name)
        if ly.rgb is not None:
            return QColor(*ly.rgb)
        r, g, b = colors.aci2rgb(abs(ly.dxf.color) if 0 < abs(ly.dxf.color) < 256 else 7)
        return QColor(r, g, b)
    except Exception:
        return QColor("#c8c8c8")


def layer_off(ddoc, name):
    """switched off or frozen in the file"""
    try:
        ly = ddoc.layers.get(name)
        return ly.is_off() or ly.is_frozen()
    except Exception:
        return False


def flat_entities(layout, off=(), depth=0):
    """geometry of a layout with blocks, dimensions and polylines taken apart - for the sketch"""
    for e in layout:
        yield from _flat(e, off, depth)


def _flat(e, off, depth, layer=None):
    t = e.dxftype()
    lay = e.dxf.get("layer", "0")
    if lay == "0" and layer:
        lay = layer                              # block content on layer 0 lives on the layer of the insert
    if lay in off:
        return
    if t in ("LINE", "CIRCLE", "ARC", "SPLINE", "ELLIPSE"):
        yield e
    elif t in ("LWPOLYLINE", "POLYLINE", "INSERT", "DIMENSION", "LEADER", "MLINE", "MULTILEADER", "ARC_DIMENSION") and depth < 8:
        try:
            for v in e.virtual_entities():
                yield from _flat(v, off, depth + 1, lay)
        except Exception:
            return


def plan_rect(scene, skip=()):
    """Extent of the plan without stray far-away elements (construction lines, lost points far from the
    drawing would otherwise shrink the plan to a dot). Uses the box of the middle 98 % of all elements
    when the full extent is much larger."""
    full = scene.itemsBoundingRect()
    rs = [it.sceneBoundingRect() for it in scene.items() if it not in skip]
    if len(rs) < 12 or full.isEmpty():
        return full
    xs = sorted(r.center().x() for r in rs)
    ys = sorted(r.center().y() for r in rs)
    k = max(1, int(len(rs) * 0.01))
    x1, x2, y1, y2 = xs[k], xs[-k - 1], ys[k], ys[-k - 1]
    w, h = max(x2 - x1, 1e-9), max(y2 - y1, 1e-9)
    core = QRectF(x1 - 0.6 * w, y1 - 0.6 * h, 2.2 * w, 2.2 * h)
    if full.width() < 3 * core.width() and full.height() < 3 * core.height():
        return full
    out = QRectF()
    for r in rs:                                 # everything that lies inside the core area, complete
        if core.contains(r):
            out = out.united(r)
    return out if not out.isEmpty() else full


class PlanView(QGraphicsView):
    moved = Signal(float, float)
    clicked = Signal(float, float)

    def __init__(self, scene):
        super().__init__(scene)
        self.setRenderHint(QPainter.Antialiasing, True)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorViewCenter)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setMouseTracking(True)
        self.scale(1, -1)                        # DXF: y up
        self.pick = False
        self._press = None

    def wheelEvent(self, ev):
        f = 1.25 if ev.angleDelta().y() > 0 else 0.8
        self.scale(f, f)

    def fit(self):
        r = plan_rect(self.scene())
        if r.isEmpty():
            return
        m = max(r.width(), r.height()) * 0.03
        self.setSceneRect(r.adjusted(-50 * m, -50 * m, 50 * m, 50 * m))      # room to pan
        self.fitInView(r.adjusted(-m, -m, m, m), Qt.KeepAspectRatio)

    def mouseMoveEvent(self, ev):
        p = self.mapToScene(ev.position().toPoint())
        self.moved.emit(p.x(), p.y())
        super().mouseMoveEvent(ev)

    def mousePressEvent(self, ev):
        self._press = ev.position().toPoint()
        super().mousePressEvent(ev)

    def mouseReleaseEvent(self, ev):
        super().mouseReleaseEvent(ev)
        q = ev.position().toPoint()
        if self.pick and ev.button() == Qt.LeftButton and self._press is not None and (q - self._press).manhattanLength() < 5:
            p = self.mapToScene(q)
            self.clicked.emit(p.x(), p.y())

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Home:
            self.fit()
        else:
            super().keyPressEvent(ev)


class PlanWindow(QMainWindow):
    """viewer for a DWG / DXF plan"""

    def __init__(self, parent, path, ddoc, to_sketch=None, notes=None, off=None):
        super().__init__(parent)
        self.path, self.ddoc, self.to_sketch = path, ddoc, to_sketch
        self.notes = list(notes or [])
        self.setWindowTitle("%s - Plan - %s" % (APP, os.path.basename(path)))
        self.resize(1400, 900)
        if parent is not None:                     # v5.9.2: over the main window, same size
            import pacad_win
            pacad_win.over_main(self, parent)
        self.dark = True
        self.mono = False                        # light background: all lines black (like a plot)
        self.off = set(off) if off is not None else {n for n in layer_names(ddoc) if layer_off(ddoc, n)}
        self.scene = QGraphicsScene(self)
        self.view = PlanView(self.scene)
        self.setCentralWidget(self.view)
        self.view.moved.connect(self._moved)
        self.view.clicked.connect(self._clicked)
        self.meas = []                           # picked points of the measure tool
        self.meas_items = []
        self.count = 0

        tb = QToolBar("Plan")
        tb.setObjectName("tb_plan")
        self.addToolBar(tb)
        self.acts = {}
        for key, txt, tip, fn in (
                ("fit", "Alles zoomen", "Den ganzen Plan zeigen (Pos1). Mausrad zoomt, Ziehen mit der Maus verschiebt.", self.view.fit),
                ("bg", "Hintergrund hell", "Zwischen dunklem und hellem Hintergrund umschalten", self.toggle_bg),
                ("meas", "Messen", "Abstand messen: zwei Punkte anklicken (rastet an Endpunkten ein). Esc beendet.", self.toggle_measure),
                ("pdf", "Als PDF speichern ...", "Den gezeigten Bereich mit den eingeschalteten Layern als PDF speichern (heller Hintergrund)", lambda: self.export("pdf")),
                ("png", "Als Bild speichern ...", "Als PNG-Bild speichern", lambda: self.export("png")),
                ("save", "Speichern als PA-CAD-Plan ...", "Den ganzen Plan in das eigene Format *.pacadplan umwandeln: vollständig, mit allen Layern "
                                                        "und Layouts, öffnet später ohne DWG-Umwandlung. Die Layer-Haken werden mitgespeichert.", self.save_plan),
                ("sk", "Als Skizze übernehmen", "Die Geometrie der eingeschalteten Layer als Skizze in ein neues Bauteil übernehmen - "
                                              "zum Weiterkonstruieren (Blöcke und Polylinien werden aufgelöst, Texte und Schraffuren nicht übernommen)", self.take_sketch),
                ("zng", "In Zeichnung öffnen", "Das gezeigte Blatt in den Zeichnungseditor holen: als Ansicht auf einem Blatt mit Schriftfeld - "
                                               "dort verschieben, bemaßen, beschriften, weitere Ansichten und Modelle dazu, als *.pacadzng speichern",
                 self.take_drawing),
                ("info", "Info", "Angaben zur Datei", self.info)):
            a = QAction(txt, self)
            a.setToolTip(tip)
            a.triggered.connect(fn)
            tb.addAction(a)
            self.acts[key] = a
        self.acts["meas"].setCheckable(True)
        if to_sketch is None:
            self.acts["sk"].setEnabled(False)

        w = QWidget()
        v = QVBoxLayout(w)
        v.addWidget(QLabel("Bereich"))
        self.cb_lay = QComboBox()
        names = ["Model"] + [l.name for l in ddoc.layouts if l.name != "Model"]
        for n in names:
            self.cb_lay.addItem("Modell" if n == "Model" else n, n)
        self.cb_lay.setToolTip("Modellbereich oder ein Layout (Papierbereich, Planblatt) der Datei")
        self.cb_lay.activated.connect(lambda _i: self.render(fit=True))
        v.addWidget(self.cb_lay)
        v.addWidget(QLabel("Layer (Haken = sichtbar)"))
        self.lst = QListWidget()
        from PySide6.QtGui import QPixmap, QIcon
        for n in layer_names(ddoc):
            it = QListWidgetItem(n)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Unchecked if n in self.off else Qt.Checked)
            pm = QPixmap(12, 12)
            pm.fill(layer_color(ddoc, n))
            it.setIcon(QIcon(pm))
            self.lst.addItem(it)
        self.lst.itemChanged.connect(self._layer_changed)
        v.addWidget(self.lst, 1)
        h = QHBoxLayout()
        for txt, on in (("Alle an", True), ("Alle aus", False)):
            b = QPushButton(txt)
            b.clicked.connect(lambda _=False, on=on: self.all_layers(on))
            h.addWidget(b)
        v.addLayout(h)
        d = QDockWidget("Bereich und Layer", self)
        d.setObjectName("plan_layers")
        d.setWidget(w)
        self.addDockWidget(Qt.LeftDockWidgetArea, d)
        self.lab = QLabel("")
        self.statusBar().addPermanentWidget(self.lab)
        # v5.9.2: drawings exported from Inventor keep the sheet in the first layout - show that sheet first
        start = getattr(ddoc, "pacad_start", None)
        if start:
            i = self.cb_lay.findData(start)
            if i >= 0:
                self.cb_lay.setCurrentIndex(i)
        self.render(fit=True)
        if self.scene.itemsBoundingRect().isEmpty():
            # nothing in the model: show the first layout that has something
            for i in range(1, self.cb_lay.count()):
                lay = ddoc.layouts.get(self.cb_lay.itemData(i))
                if any(e.dxftype() != "VIEWPORT" for e in lay):
                    self.cb_lay.setCurrentIndex(i)
                    self.render(fit=True)
                    break
        if self.notes and not self.scene.itemsBoundingRect().isEmpty():
            self.statusBar().showMessage("  ".join(self.notes), 20000)
        if self.scene.itemsBoundingRect().isEmpty():
            kinds = {e.dxftype() for e in ddoc.modelspace()}
            if kinds & {"3DSOLID", "BODY", "SURFACE", "REGION"}:
                self.note = ("Diese Datei enthält 3D-Volumenkörper (ACIS) statt eines gezeichneten Plans - die lassen sich hier nicht "
                             "darstellen. Als STEP oder SAT aus dem Ursprungsprogramm exportieren und in PA CAD als 3D-Modell öffnen.")
            else:
                self.note = "Die Datei enthält keine darstellbaren Elemente."
            self.statusBar().showMessage(self.note)
            self.lab.setText(self.note[:90] + " ...")

    # ---- drawing
    def layout(self):
        return self.ddoc.layouts.get(self.cb_lay.currentData() or "Model")

    def unit(self):
        return UNITS.get(getattr(self.ddoc, "units", 0) or 0, "")

    def render(self, fit=False):
        from ezdxf.addons.drawing import Frontend, RenderContext
        from ezdxf.addons.drawing.pyqt import PyQtBackend
        from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self._clear_measure()
            self.scene.clear()
            bg = BG_DARK if self.dark else BG_LIGHT
            self.scene.setBackgroundBrush(QBrush(QColor(bg)))
            lay = self.layout()
            ctx = RenderContext(self.ddoc)
            ctx.set_current_layout(lay)
            from ezdxf.addons.drawing.config import ColorPolicy
            from ezdxf.addons.drawing.config import ImagePolicy
            cfg = Configuration(background_policy=BackgroundPolicy.CUSTOM, custom_bg_color=bg,
                                image_policy=ImagePolicy.RECT,        # frame only - never go looking for image files on servers
                                color_policy=ColorPolicy.BLACK if (self.mono and not self.dark) else ColorPolicy.COLOR)
            off = set(self.off)
            n = [0]

            def keep(e):
                n[0] += 1
                return e.dxf.get("layer", "0") not in off
            fe = Frontend(ctx, PyQtBackend(self.scene), config=cfg)
            try:
                fe.draw_layout(lay, finalize=True, filter_func=keep)
            except Exception as ex:
                self.statusBar().showMessage("Ein Teil des Plans ließ sich nicht darstellen: %s" % str(ex)[:120], 10000)
            self.count = n[0]
            self._pts = None
            if fit:
                self.view.fit()
            r = plan_rect(self.scene)
            self.lab.setText("%d Elemente   %s x %s %s   %d von %d Layern" % (
                self.count, _num(r.width()), _num(r.height()), self.unit(),
                self.lst.count() - len(self.off), self.lst.count()))
        finally:
            QApplication.restoreOverrideCursor()

    def _layer_changed(self, it):
        if it.checkState() == Qt.Checked:
            self.off.discard(it.text())
        else:
            self.off.add(it.text())
        self.render()

    def all_layers(self, on):
        self.lst.blockSignals(True)
        for i in range(self.lst.count()):
            self.lst.item(i).setCheckState(Qt.Checked if on else Qt.Unchecked)
        self.lst.blockSignals(False)
        self.off = set() if on else {self.lst.item(i).text() for i in range(self.lst.count())}
        self.render()

    def toggle_bg(self):
        """dark with colours -> light with colours -> light with black lines (plot) -> dark ..."""
        if self.dark:
            self.dark, self.mono = False, False
        elif not self.mono:
            self.mono = True
        else:
            self.dark, self.mono = True, False
        self.acts["bg"].setText("Hintergrund hell" if self.dark else ("Linien schwarz" if not self.mono else "Hintergrund dunkel"))
        self.render()

    # ---- measuring
    def _moved(self, x, y):
        self.statusBar().showMessage("X %s   Y %s %s" % (_num(x), _num(y), self.unit()))

    def toggle_measure(self):
        on = self.acts["meas"].isChecked()
        self.view.pick = on
        self.view.setDragMode(QGraphicsView.ScrollHandDrag)
        self.view.viewport().setCursor(Qt.CrossCursor if on else Qt.OpenHandCursor)
        self.meas = []
        if not on:
            self._clear_measure()
        self.statusBar().showMessage("Messen: ersten Punkt anklicken." if on else "")

    def _clear_measure(self):
        for it in self.meas_items:
            try:
                self.scene.removeItem(it)
            except Exception:
                pass
        self.meas_items = []

    def snap(self, x, y):
        """nearest end / corner point of the drawn geometry within 10 screen pixels"""
        tol = 10.0 / max(1e-12, abs(self.view.transform().m11()))
        best, bd = None, tol
        for it in self.scene.items(QRectF(x - tol, y - tol, 2 * tol, 2 * tol)):
            if it in self.meas_items:
                continue
            pts = []
            if isinstance(it, QGraphicsLineItem):
                ln = it.line()
                pts = [ln.p1(), ln.p2()]
            elif isinstance(it, QGraphicsPathItem):
                pa = it.path()
                k = pa.elementCount()
                if k > 4000:
                    continue
                pts = [QPointF(pa.elementAt(i).x, pa.elementAt(i).y) for i in range(k)]
            for p in pts:
                q = it.mapToScene(p)
                d = math.hypot(q.x() - x, q.y() - y)
                if d < bd:
                    best, bd = (q.x(), q.y()), d
        return best or (x, y)

    def _clicked(self, x, y):
        x, y = self.snap(x, y)
        if len(self.meas) >= 2:
            self.meas = []
            self._clear_measure()
        self.meas.append((x, y))
        if len(self.meas) == 1:
            self.statusBar().showMessage("Messen: zweiten Punkt anklicken.")
            return
        (x1, y1), (x2, y2) = self.meas
        pen = QPen(QColor("#ff9f0a"))
        pen.setCosmetic(True)
        pen.setWidth(2)
        self.meas_items.append(self.scene.addLine(x1, y1, x2, y2, pen))
        d = math.hypot(x2 - x1, y2 - y1)
        self.last_measure = d
        self.lab.setText("Abstand %s %s    dX %s   dY %s   Winkel %s°" % (
            _num(d), self.unit(), _num(abs(x2 - x1)), _num(abs(y2 - y1)), _num(math.degrees(math.atan2(y2 - y1, x2 - x1)), 2)))

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Escape and self.acts["meas"].isChecked():
            self.acts["meas"].setChecked(False)
            self.toggle_measure()
        else:
            super().keyPressEvent(ev)

    # ---- output
    def _paint(self, painter, w, h, r):
        painter.setRenderHint(QPainter.Antialiasing, True)
        k = min(w / r.width(), h / r.height())
        painter.translate((w - r.width() * k) / 2, (h + r.height() * k) / 2)
        painter.scale(k, -k)
        painter.translate(-r.left(), -r.top())
        self.scene.render(painter, QRectF(r), QRectF(r))

    def export(self, ext, path=None):
        if self.scene.itemsBoundingRect().isEmpty():
            QMessageBox.information(self, APP, "Es ist nichts zu sehen - Layer einschalten.")
            return None
        if path is None:
            path, _ = QFileDialog.getSaveFileName(self, "Plan speichern", os.path.splitext(self.path)[0] + "." + ext,
                                                  "%s (*.%s)" % (ext.upper(), ext))
        if not path:
            return None
        was = (self.dark, self.mono)
        if self.dark:                            # paper is white, lines black - unless the light colour view is shown
            self.dark, self.mono = False, True
            self.render()
        try:
            r = plan_rect(self.scene)
            m = max(r.width(), r.height()) * 0.02
            r = r.adjusted(-m, -m, m, m)
            if ext == "pdf":
                pw = QPdfWriter(path)
                land = r.width() >= r.height()
                # paper as large as the plan when it is drawn in mm and fits A0, else A3
                unit_mm = (getattr(self.ddoc, "units", 0) or 0) == 4
                if unit_mm and max(r.width(), r.height()) <= 1189 and min(r.width(), r.height()) <= 841:
                    pw.setPageSize(QPageSize(QSizeF(r.width(), r.height()), QPageSize.Millimeter))
                else:
                    pw.setPageSize(QPageSize(QPageSize.A3))
                    pw.setPageOrientation(QPageLayout.Landscape if land else QPageLayout.Portrait)
                pw.setPageMargins(QMarginsF(0, 0, 0, 0))
                pw.setResolution(600)
                p = QPainter(pw)
                self._paint(p, pw.width(), pw.height(), r)
                p.end()
            else:
                W = 5000
                H = max(1, int(W * r.height() / r.width()))
                if H > 8000:
                    W, H = int(8000 * r.width() / r.height()), 8000
                img = QImage(W, H, QImage.Format_RGB32)
                img.fill(QColor("#ffffff"))
                p = QPainter(img)
                self._paint(p, W, H, r)
                p.end()
                img.save(path)
        finally:
            if (self.dark, self.mono) != was:
                self.dark, self.mono = was
                self.render()
        self.statusBar().showMessage("Gespeichert: %s" % path, 8000)
        return path

    def save_plan(self, path=None):
        import pacad_io as IO
        if path is None:
            path, _ = QFileDialog.getSaveFileName(self, "Plan speichern", os.path.splitext(self.path)[0] + IO.PLAN_EXT,
                                                  "PA CAD Plan (*%s)" % IO.PLAN_EXT)
        if not path:
            return None
        if not path.lower().endswith(IO.PLAN_EXT):
            path += IO.PLAN_EXT
        try:
            IO.save_plan(self.ddoc, path, {"quelle": os.path.basename(self.path), "off": sorted(self.off)})
        except Exception as e:
            QMessageBox.warning(self, APP, "Der Plan ließ sich nicht speichern:\n%s" % e)
            return None
        try:
            import pacad_project as PJ
            PJ.PRJ.file_saved(path, "zng")
        except Exception:
            pass
        self.statusBar().showMessage("Gespeichert im eigenen Format: %s" % path, 10000)
        return path

    def take_sketch(self):
        if self.to_sketch is None:
            return
        ents = list(flat_entities(self.layout(), self.off))
        if not ents:
            QMessageBox.information(self, APP, "In den eingeschalteten Layern ist keine Geometrie (Linien, Bögen, Kreise), "
                                    "die sich als Skizze übernehmen lässt.")
            return
        if len(ents) > 4000:
            if QMessageBox.question(self, APP, "Der Plan hat %d Linien und Bögen. Eine so große Skizze wird träge.\n\n"
                                    "Tipp: vorher nur die Layer einschalten, die gebraucht werden.\n\nTrotzdem übernehmen?" % len(ents)) != QMessageBox.Yes:
                return
        self.to_sketch(self.path, ents)

    to_drawing = None

    def take_drawing(self):
        """v7.2.0: hand the current layout to the drawing editor"""
        if self.to_drawing is None:
            QMessageBox.information(self, "PA CAD", "Der Zeichnungseditor ist hier nicht verfügbar.")
            return None
        cur = self.cb_lay.currentData() or "Model"
        try:                                        # SchemaCAD 2.0.1: several sheets -> all of them or this one
            import pacad_drawing_ui as DRU
            sheets = DRU.DrawingDialog.plan_sheets(self.ddoc)
        except Exception:
            sheets = [cur]
        if len(sheets) > 1:
            mb = QMessageBox(self)
            mb.setWindowTitle("Als Zeichnung")
            mb.setText("Die Zeichnung hat %d Blätter. Alle Blätter übernehmen (jedes Blatt eine Seite) oder nur das angezeigte Blatt '%s'?"
                       % (len(sheets), cur))
            b_all = mb.addButton("Alle %d Blätter" % len(sheets), QMessageBox.AcceptRole)
            b_one = mb.addButton("Nur dieses Blatt", QMessageBox.ActionRole)
            mb.addButton("Abbrechen", QMessageBox.RejectRole)
            mb.setDefaultButton(b_all)
            mb.exec()
            if mb.clickedButton() is b_all:
                return self.to_drawing(self.path, "*")
            if mb.clickedButton() is not b_one:
                return None
        return self.to_drawing(self.path, cur)

    def info(self):
        d = self.ddoc
        r = plan_rect(self.scene)
        QMessageBox.information(self, "Plan", "%s\n\nDWG/DXF-Version: %s\nEinheit: %s\nBereiche: %s\nLayer: %d (%d ausgeschaltet)\n"
                                "Elemente im gezeigten Bereich: %d\nAusdehnung: %s x %s %s" % (
                                    self.path, getattr(d, "acad_release", "?"), self.unit() or "ohne Angabe",
                                    ", ".join(self.cb_lay.itemText(i) for i in range(self.cb_lay.count())),
                                    self.lst.count(), len(self.off), self.count, _num(r.width()), _num(r.height()), self.unit())
                                + ("\n\n" + "\n".join(self.notes) if self.notes else ""))


def _num(v, nd=1):
    s = ("%." + str(nd) + "f") % v
    return s.replace(".", ",")
