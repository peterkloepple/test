# ==========================================================================
# PA CAD - pacad_asm_ui.py
# Version : 5.7.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Baugruppen-Fenster - Komponenten platzieren, verschieben,
#           drehen, Abhaengigkeiten im 3D waehlen, Freiheitsgrade,
#           Kollision, Stueckliste, Zeichnung, Bauteil oeffnen
# ==========================================================================
import os
import copy
import json
import math

import numpy as np

from PySide6.QtCore import Qt, QSize, QSettings, QItemSelectionModel
from PySide6.QtGui import QAction, QKeySequence, QColor, QBrush, QFont, QCursor
from PySide6.QtWidgets import (
    QMainWindow, QDockWidget, QTreeWidget, QTreeWidgetItem, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QDialog, QFormLayout, QLineEdit, QComboBox, QCheckBox, QLabel, QDialogButtonBox,
    QMessageBox, QFileDialog, QTableWidget, QTableWidgetItem, QHeaderView, QDoubleSpinBox,
    QToolBar, QMenu, QStatusBar, QApplication, QTabWidget, QGroupBox, QInputDialog, QAbstractItemView, QSlider, QToolButton)

import pacad_asm as A
import pacad_fast as FAST
import pacad_inventor as INV
import pacad_drawing_ui as DRU
import pacad_io as IO
import pacad_project as PJ
import pacad_measure as MEAS
import pacad_bom as BOM

VERSION = "5.7.0"
APP = "PA CAD - Baugruppe"


class PatternDialog(QDialog):
    """Inventor: Komponente anordnen - rechteckig oder rund, Mitglieder folgen der Quelle."""

    def __init__(self, win, comp, pt=None):
        super().__init__(win)
        self.setWindowTitle("Komponente anordnen - %s" % comp["name"])
        f = QFormLayout(self)
        pt = pt or {}
        self.kind = QComboBox()
        self.kind.addItems(["Rechteckig", "Rund"])
        self.kind.setCurrentIndex(1 if pt.get("kind") == "circ" else 0)
        f.addRow("Art", self.kind)

        def dsp(v, lo=-1e5, hi=1e5, suf=" mm"):
            w = QDoubleSpinBox()
            w.setRange(lo, hi)
            w.setDecimals(2)
            w.setSuffix(suf)
            w.setValue(float(v))
            return w

        def isp(v, lo=1):
            w = QDoubleSpinBox()
            w.setRange(lo, 500)
            w.setDecimals(0)
            w.setValue(float(v))
            return w

        def axc(v):
            w = QComboBox()
            w.addItems(["X", "Y", "Z"])
            w.setCurrentText(v)
            return w
        self.a1, self.n1, self.d1 = axc(pt.get("a1", "X")), isp(pt.get("n1", 3)), dsp(pt.get("d1", 100))
        self.a2, self.n2, self.d2 = axc(pt.get("a2", "Y")), isp(pt.get("n2", 1)), dsp(pt.get("d2", 100))
        self.ax, self.n, self.ang = axc(pt.get("axis", "Z")), isp(pt.get("n", 4), 2), dsp(pt.get("ang", 360), -360, 360, " °")
        c = pt.get("c", [0.0, 0.0, 0.0])
        self.cx, self.cy, self.cz = dsp(c[0]), dsp(c[1]), dsp(c[2])
        self.rows_r = [("Richtung 1 (Achse)", self.a1), ("Anzahl 1", self.n1), ("Abstand 1", self.d1),
                       ("Richtung 2 (Achse)", self.a2), ("Anzahl 2", self.n2), ("Abstand 2", self.d2)]
        self.rows_c = [("Drehachse (parallel zu)", self.ax), ("Anzahl", self.n), ("Winkel gesamt", self.ang),
                       ("Achse durch X", self.cx), ("Achse durch Y", self.cy), ("Achse durch Z", self.cz)]
        for lab, w in self.rows_r + self.rows_c:
            f.addRow(lab, w)
        self.f = f
        lab = QLabel("Die Kopien folgen der Quelle, wenn sie bewegt wird. Auflösen (Rechtsklick im Browser) macht sie zu "
                     "einzelnen freien Teilen.")
        lab.setWordWrap(True)
        f.addRow(lab)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)
        self.kind.currentIndexChanged.connect(self._vis)
        self._vis()

    def _vis(self):
        rect = self.kind.currentIndex() == 0
        for rows, on in ((self.rows_r, rect), (self.rows_c, not rect)):
            for _lab, w in rows:
                w.setVisible(on)
                lb = self.f.labelForField(w)
                if lb is not None:
                    lb.setVisible(on)

    def values(self):
        if self.kind.currentIndex() == 0:
            return "rect", {"a1": self.a1.currentText(), "n1": int(self.n1.value()), "d1": self.d1.value(),
                            "a2": self.a2.currentText(), "n2": int(self.n2.value()), "d2": self.d2.value()}
        return "circ", {"axis": self.ax.currentText(), "n": int(self.n.value()), "ang": self.ang.value(),
                        "c": [self.cx.value(), self.cy.value(), self.cz.value()]}


class DriveDialog(QDialog):
    """Inventor: Abhaengigkeit antreiben - Wert schrittweise von Start bis Ende, Bewegung im 3D."""

    def __init__(self, win, i):
        super().__init__(win)
        self.win, self.i = win, i
        self.k = win.asm.cons[i]
        self.orig = self.k["val"]
        unit = " °" if self.k["t"] == "Winkel" else " mm"
        self.setWindowTitle("Abhängigkeit antreiben - %s" % win.asm.describe(self.k))
        f = QFormLayout(self)
        self.s0, self.s1 = QDoubleSpinBox(), QDoubleSpinBox()
        for w, v in ((self.s0, self.orig), (self.s1, self.orig + (90 if unit == " °" else 100))):
            w.setRange(-1e5, 1e5)
            w.setDecimals(2)
            w.setSuffix(unit)
            w.setValue(v)
        self.steps = QDoubleSpinBox()
        self.steps.setRange(2, 1000)
        self.steps.setDecimals(0)
        self.steps.setValue(30)
        f.addRow("Start", self.s0)
        f.addRow("Ende", self.s1)
        f.addRow("Schritte", self.steps)
        self.cb_col = QCheckBox("Kollisionserkennung (anhalten, wenn Teile sich durchdringen)")
        f.addRow(self.cb_col)
        self.cb_keep = QCheckBox("Am Ende stehen lassen (sonst zurück auf den alten Wert)")
        f.addRow(self.cb_keep)
        self.lab = QLabel("")
        f.addRow(self.lab)
        row = QHBoxLayout()
        for txt, fn in (("◀ Rückwärts", lambda: self.run(-1)), ("Vorwärts ▶", lambda: self.run(1)),
                        ("■ Stopp", self.stop)):
            b = QPushButton(txt)
            b.clicked.connect(fn)
            row.addWidget(b)
        f.addRow(row)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.button(QDialogButtonBox.Close).setText("Schließen")
        bb.rejected.connect(self.reject)
        f.addRow(bb)
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self, d):
        import time
        a, b = (self.s0.value(), self.s1.value()) if d > 0 else (self.s1.value(), self.s0.value())
        n = int(self.steps.value())
        self._stop = False
        for j in range(n + 1):
            if self._stop:
                self.lab.setText("Angehalten bei %s" % ("%g" % self.k["val"]).replace(".", ","))
                return
            v = a + (b - a) * j / n
            self.k["val"] = v
            ok, _dof = self.win.asm.solve()
            if not ok:
                self.lab.setText("Bei %s nicht lösbar - angehalten." % ("%g" % v).replace(".", ","))
                return
            self.win.redraw()
            self.lab.setText("Wert %s" % ("%.2f" % v).replace(".", ","))
            QApplication.processEvents()
            if self.cb_col.isChecked():
                try:
                    hits = self.win.asm.interference()
                except Exception:
                    hits = []
                if hits:
                    self.lab.setText("Kollision bei %s: %s / %s" % (("%.2f" % v).replace(".", ","), hits[0][0], hits[0][1]))
                    return
            time.sleep(0.02)

    def done(self, r):
        if not self.cb_keep.isChecked():
            self.k["val"] = self.orig
        else:
            self.win.dirty = True
        try:
            self.win.asm.solve()
            self.win.redraw()
        except Exception:
            pass
        super().done(r)


class MoveDialog(QDialog):
    """Free move / rotate of one component (only free components)."""

    def __init__(self, win, comp):
        super().__init__(win)
        self.win, self.c = win, comp
        self.orig = list(comp["T"])
        self.setWindowTitle("Verschieben / Drehen - %s" % comp["name"])
        f = QFormLayout(self)
        self.sp = {}
        for k, lab, rng in (("x", "Verschieben X [mm]", 1e5), ("y", "Verschieben Y [mm]", 1e5), ("z", "Verschieben Z [mm]", 1e5),
                            ("rx", "Drehen um X [Grad]", 360), ("ry", "Drehen um Y [Grad]", 360), ("rz", "Drehen um Z [Grad]", 360)):
            s = QDoubleSpinBox()
            s.setRange(-rng, rng)
            s.setDecimals(2)
            s.valueChanged.connect(self.apply)
            f.addRow(lab, s)
            self.sp[k] = s
        info = QLabel("Wirkt relativ zur Lage beim Öffnen. Gedreht wird um die Mitte des Bauteils.\n"
                      "Danach werden die Abhängigkeiten neu gelöst.")
        info.setStyleSheet("color:#8e96a6")
        f.addRow(info)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def apply(self):
        T = list(self.orig)
        try:
            bb = FAST.bbox_fast(self.win.asm.part(self.c["file"])["shape"])
            M = A.mat(T)
            cen = M[:, :3] @ [bb.center.x, bb.center.y, bb.center.z] + M[:, 3]
        except Exception:
            cen = [T[3], T[7], T[11]]
        for k, ax in (("rx", (1, 0, 0)), ("ry", (0, 1, 0)), ("rz", (0, 0, 1))):
            if self.sp[k].value():
                T = A.rotate_T(T, cen, ax, self.sp[k].value())
        T[3] += self.sp["x"].value()
        T[7] += self.sp["y"].value()
        T[11] += self.sp["z"].value()
        self.c["T"] = T
        self.win.redraw()

    def reject(self):
        self.c["T"] = self.orig
        self.win.redraw()
        super().reject()


class AsmWindow(QMainWindow):
    def __init__(self, main, viewer_cls, num, ui):
        super().__init__(main)
        self.setWindowFlag(Qt.Window, True)
        self.main, self.num, self.ui = main, num, ui
        self.asm = A.AsmDoc()
        self.undo_stack = []
        self.pick = None          # (kind, first reference) during constraint creation
        self.sel = None           # selected component id (the last one clicked)
        self.sels = set()         # all selected component ids (Ctrl / Shift + click)
        self._started = False
        self.resize(1400, 860)
        if main is not None:                     # v5.9.2: over the main window, same size
            import pacad_win
            pacad_win.over_main(self, main)
        self.viewer = viewer_cls(self)
        self.viewer.dbl_cb = self._dbl
        self.viewer.sel_cb = self._view_sel
        self.viewer.drag_cb = self._drag
        self._dg = None
        self.setCentralWidget(self.viewer)
        self._build()
        self.update_title()

    def constraint_menu(self):
        m = QMenu(self)
        m.addSection("Abhängigkeit platzieren")
        for kind in A.CONS_TYPES:
            m.addAction(kind.replace("ue", "ü"), lambda k=kind: self.start_constraint(k))
        m.exec(QCursor.pos())

    def marking_menu(self):
        slots = {"N": ("Platzieren", self.place), "NO": ("Abhängig machen", self.constraint_menu),
                 "O": ("Verschieben / Drehen", self.move_dialog), "SO": ("Fixieren", self.toggle_fixed),
                 "S": ("Bearbeiten", self.edit_part), "SW": ("Kollisionsanalyse", self.check_collision),
                 "W": ("Zeichnung erstellen", self.drawing), "NW": ("Rückgängig", self.undo)}
        over = [("Messen", self.measure), ("Erstellen (neues Bauteil)", self.new_part), ("Ersetzen", self.replace)]
        if self.sel is not None:
            over.append(("Abhängigkeiten dieses Teils löschen", lambda c=self.sel: self.delete_cons_of(c)))
            over.append(("Abwicklung erstellen (Zeichnung mit Maßen)", self.flat_sel))
        over += [None,
                ("Ausgangsansicht (Home)", self.viewer.home), ("Alles zoomen", self.viewer.fit),
                ("Vorherige Ansicht", self.viewer.prev_view)]
        return slots, over

    def start(self):
        if not self._started:
            self.viewer.start()
            self._started = True
            self.redraw(fit=True)

    # ---- ui
    def _build(self):
        mb = self.menuBar()
        m = mb.addMenu("&Datei")
        for t, fn, k in (("Neue Baugruppe", self.new, "new"), ("Öffnen ...", self.open, "open"),
                         ("Speichern", self.save, "save"), ("Speichern unter ...", self.save_as, "saveas"),
                         ("Export 3D (STEP, STL ...) ...", self.export_3d, None)):
            a = QAction(t, self)
            a.triggered.connect(fn)
            if k:
                INV.bind(a, k)
            m.addAction(a)
        tb = QToolBar("Baugruppe")
        tb.setObjectName("tb_asm")
        tb.setIconSize(QSize(16, 16))
        self.addToolBar(tb)
        self.tb = tb

        def btn(text, fn, tip="", cid=None):
            a = QAction(text, self)
            a.setToolTip(tip or text)
            a.triggered.connect(fn)
            if cid:
                INV.bind(a, cid, tip or text)
            tb.addAction(a)
            return a
        btn("Platzieren", self.place, "Bauteil oder Unterbaugruppe aus Datei einfügen (*.pacad, *.pacadasm, Inventor *.ipt und *.iam, STEP ...) - auch ganze Baugruppen als Unterbaugruppe", "as_place")
        btn("Erstellen", self.new_part, "Neues Bauteil anlegen, speichern und in der Konstruktion öffnen", "as_create")
        a = QAction("Abhängig machen", self)
        INV.bind(a, "as_constrain", "Abhängigkeit hinzufügen - Art wählen")
        a.triggered.connect(self.constraint_menu)
        tb.addAction(a)
        tb.addSeparator()
        self.cons_btns = {}
        for kind, tip in A.CONS_TYPES.items():
            self.cons_btns[kind] = btn(kind.replace("ue", "ü"), lambda _=False, k=kind: self.start_constraint(k), tip.replace("ae", "ä").replace("ue", "ü").replace("oe", "ö"))
        tb.addSeparator()
        btn("Verschieben", self.move_dialog, "Komponente frei verschieben", "as_move")
        a = QAction("Drehen", self)
        INV.bind(a, "as_rotate", "Komponente frei drehen")
        a.triggered.connect(self.move_dialog)
        self.addAction(a)
        btn("Fixieren", self.toggle_fixed, "Komponente fixieren / lösen", "as_ground")
        btn("Bearbeiten", self.edit_part, "Bauteil in der Konstruktion öffnen (Doppelklick im 3D geht auch)", "as_edit")
        btn("Ersetzen", self.replace, "Bauteil durch eine andere Datei ersetzen (Abhängigkeiten werden gelöscht)")
        btn("Muster", self.pattern_dialog, "Komponente anordnen: rechteckig oder rund - Kopien folgen der Quelle", "as_pattern")
        btn("Antreiben", self.drive_dialog, "Abhängigkeit antreiben: Wert schrittweise ändern, Bewegung ansehen, "
            "Kollision erkennen", "as_drive")
        tb.addSeparator()
        btn("Messen", self.measure, "Messen: Flächen, Kanten, Ecken anklicken - Abstand, Winkel, Länge, Fläche (M)", "as_measure")
        btn("Kollision", self.check_collision, "Kollisionsanalyse: prüfen, ob sich Teile durchdringen", "as_interf")
        btn("Zeichnung", self.drawing, "Zeichnung der Baugruppe mit Stückliste", "as_drawing")
        btn("Analyse", self.analysis, "Gestellanalyse: Kräfte, Schwerkraft, Boden, Lastfälle, Kraftdiagramme, Tests und Bericht")
        btn("Home", self.viewer.home, "Ausgangsansicht", "home_view")
        btn("Alles", self.viewer.fit, "Alles zoomen", "zoom_all")
        for cid, fn in (("prev_view", self.viewer.prev_view), ("next_view", self.viewer.next_view),
                        ("zoom_sel", self.viewer.zoom_selected)):
            a = QAction(INV.name(cid), self)
            INV.bind(a, cid)
            a.triggered.connect(fn)
            self.addAction(a)
        self.viewer.menu_cb = self.marking_menu
        a = QAction("Rückgängig", self)
        INV.bind(a, "undo")
        a.triggered.connect(self.undo)
        self.addAction(a)
        a = QAction("Löschen", self)
        INV.bind(a, "delete")
        a.triggered.connect(self.delete_sel)
        self.addAction(a)

        # ---- v5.6.0: second row - arrange, representations, section, explosion
        self.addToolBarBreak()
        t2 = QToolBar("Anordnen und Darstellung")
        t2.setObjectName("tb_asm2")
        self.addToolBar(t2)
        self.tb2 = t2

        def btn2(text, fn, tip):
            a = QAction(text, self)
            a.setToolTip(tip)
            a.triggered.connect(fn)
            t2.addAction(a)
            return a
        btn2("Spiegeln", self.mirror_dialog, "Komponenten spiegeln: Kopie als Spiegelbild (linkes / rechtes Teil) an einer Ebene")
        btn2("Kopieren", self.copy_sel, "Gewählte Komponenten kopieren - die Kopien sind frei beweglich")
        tb_rot = QToolButton()
        tb_rot.setText("Drehen 90° ▾")
        tb_rot.setToolTip("Gewählte Komponenten um 90° um eine Achse drehen (um die Mitte der Auswahl)")
        tb_rot.setPopupMode(QToolButton.InstantPopup)
        mr = QMenu(tb_rot)
        for ax in "XYZ":
            for deg in (90, -90):
                mr.addAction("um %s  %+d°" % (ax, deg), lambda ax=ax, deg=deg: self.rotate_sel(ax, deg))
        mr.addAction("180° um Z", lambda: self.rotate_sel("Z", 180))
        tb_rot.setMenu(mr)
        t2.addWidget(tb_rot)
        btn2("Zusammenfassen", self.demote_sel, "Gewählte Komponenten zu einer Unterbaugruppe zusammenfassen (Inventor: Herabstufen)")
        tb_j = QToolButton()
        tb_j.setText("Gelenk ▾")
        tb_j.setToolTip("Gelenke wie in Inventor: Starr, Drehung, Zylindrisch, Planar")
        tb_j.setPopupMode(QToolButton.InstantPopup)
        mj = QMenu(tb_j)
        mj.addAction("Starr - gewählte Teile fest mit dem zuerst gewählten verbinden", self.joint_rigid)
        mj.addAction("Starr lösen", self.joint_free)
        mj.addSeparator()
        mj.addAction("Drehung - Kreiskante auf Kreiskante (dreht um die Achse)", lambda: self.start_constraint("Einfuegen"))
        mj.addAction("Zylindrisch - Achse auf Achse (dreht und schiebt)", lambda: self.joint_hint("Passend", "zwei Zylinderflächen oder Kreiskanten anklicken"))
        mj.addAction("Planar - Fläche auf Fläche (gleitet in der Ebene)", lambda: self.joint_hint("Passend", "zwei ebene Flächen anklicken"))
        tb_j.setMenu(mj)
        t2.addWidget(tb_j)
        tb_w = QToolButton()
        tb_w.setText("Naht ▾")
        tb_w.setToolTip("Schweißnaht als Körper: Raupe entlang einer Kante - mit Länge und Masse in der Stückliste")
        tb_w.setPopupMode(QToolButton.InstantPopup)
        mw = QMenu(tb_w)
        mw.addAction("Schweißnaht an Kante ...", self.weld_start)
        mw.addAction("Letzte Naht entfernen", self.weld_undo)
        mw.addAction("Alle Nähte entfernen", self.weld_clear)
        tb_w.setMenu(mw)
        t2.addWidget(tb_w)
        btn2("Auflösen", self.promote_sel, "Unterbaugruppe auflösen - ihre Teile gehören danach direkt zu dieser Baugruppe (Inventor: Heraufstufen)")
        t2.addSeparator()
        t2.addWidget(QLabel(" Darstellung "))
        self.cb_rep = QComboBox()
        self.cb_rep.setMinimumWidth(130)
        self.cb_rep.setToolTip("Ansichtsdarstellung: gespeicherte Sichtbarkeit der Bauteile (z.B. 'ohne Verkleidung')")
        self.cb_rep.activated.connect(self._rep_chosen)
        t2.addWidget(self.cb_rep)
        btn2("Merken", self.rep_save, "Aktuelle Sichtbarkeit als Ansichtsdarstellung speichern")
        btn2("Entf.", self.rep_delete, "Gewählte Ansichtsdarstellung löschen")
        t2.addSeparator()
        t2.addWidget(QLabel(" Schnitt "))
        self.cb_cut = QComboBox()
        self.cb_cut.addItems(["aus", "X (YZ-Ebene)", "Y (XZ-Ebene)", "Z (XY-Ebene)"])
        self.cb_cut.setToolTip("Schnittdarstellung: schneidet die Anzeige an einer Ebene auf - das Modell bleibt unverändert")
        self.cb_cut.currentIndexChanged.connect(self._cut_changed)
        t2.addWidget(self.cb_cut)
        self.sl_cut = QSlider(Qt.Horizontal)
        self.sl_cut.setRange(0, 100)
        self.sl_cut.setValue(50)
        self.sl_cut.setFixedWidth(110)
        self.sl_cut.setToolTip("Lage der Schnittebene")
        self.sl_cut.valueChanged.connect(self._cut_changed)
        t2.addWidget(self.sl_cut)
        self.ck_cut = QCheckBox("andere Seite")
        self.ck_cut.toggled.connect(self._cut_changed)
        t2.addWidget(self.ck_cut)
        t2.addSeparator()
        t2.addWidget(QLabel(" Explosion "))
        self.sl_exp = QSlider(Qt.Horizontal)
        self.sl_exp.setRange(0, 200)
        self.sl_exp.setFixedWidth(110)
        self.sl_exp.setToolTip("Explosionsdarstellung: zieht die Bauteile auseinander (nur Anzeige und Zeichnung, "
                               "Lage und Abhängigkeiten bleiben). Ganz links = zusammengebaut.")
        self.sl_exp.valueChanged.connect(self._explode_changed)
        t2.addWidget(self.sl_exp)

        d1 = QDockWidget("Baugruppen-Browser", self)
        d1.setObjectName("asm_browser")
        w = QWidget()
        v = QVBoxLayout(w)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Element", "Info"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.tree.itemClicked.connect(self._tree_click)
        self.tree.itemDoubleClicked.connect(self._tree_dbl)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._tree_menu)
        v.addWidget(self.tree)
        hb = QHBoxLayout()
        tips = {"Sichtbar": "Gewählte Bauteile aus- bzw. wieder einblenden (Alt+V). Mehrere wählen: Strg oder Umschalt + Klick "
                            "im Browser oder im 3D-Fenster",
                "Isolieren": "Nur die gewählten Bauteile zeigen, alle anderen ausblenden",
                "Alle zeigen": "Alle ausgeblendeten Bauteile wieder einblenden",
                "Löschen": "Gewählte Bauteile oder Abhängigkeiten löschen (Entf)", "Neu lösen": "Abhängigkeiten neu berechnen"}
        for row in ((("Löschen", self.delete_sel), ("Sichtbar", self.toggle_visible), ("Neu lösen", self.resolve)),
                    (("Isolieren", self.isolate), ("Alle zeigen", self.show_all))):
            hb = QHBoxLayout()
            for t, fn in row:
                b = QPushButton(t)
                b.setToolTip(tips[t])
                b.clicked.connect(lambda _=False, f=fn: f())
                hb.addWidget(b)
            v.addLayout(hb)
        from PySide6.QtGui import QShortcut, QKeySequence
        QShortcut(QKeySequence("Alt+V"), self, activated=self.toggle_visible)
        d1.setWidget(w)
        self.addDockWidget(Qt.LeftDockWidgetArea, d1)
        d2 = QDockWidget("Eigenschaften / Stückliste", self)
        d2.setObjectName("asm_props")
        w2 = QWidget()
        v2 = QVBoxLayout(w2)
        f = QFormLayout()
        self.e_ben = QLineEdit()
        self.e_znr = QLineEdit()
        self.e_ben.editingFinished.connect(self._meta)
        self.e_znr.editingFinished.connect(self._meta)
        f.addRow("Benennung", self.e_ben)
        f.addRow("Zeichnungsnr.", self.e_znr)
        v2.addLayout(f)
        self.l_info = QLabel()
        self.l_info.setWordWrap(True)
        v2.addWidget(self.l_info)
        hb = QHBoxLayout()
        for txt, fn, tip in (("Stückliste bearbeiten ...", self.edit_bom, "Werte ändern, eigene Zeilen und Spalten, "
                                                                          "Reihenfolge, ausblenden (Doppelklick)"),
                             ("Excel", lambda: self.export_bom("xlsx"), "Stückliste als Excel (.xlsx)"),
                             ("PDF", lambda: self.export_bom("pdf"), "Stückliste als PDF")):
            b = QPushButton(txt)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            hb.addWidget(b)
        v2.addLayout(hb)
        self.bom = QTableWidget(0, 5)
        self.bom.setHorizontalHeaderLabels(["Pos", "Stk", "Benennung", "Datei", "kg"])
        self.bom.verticalHeader().setVisible(False)
        self.bom.setEditTriggers(QTableWidget.NoEditTriggers)
        self.bom.setToolTip("Doppelklick: Stückliste bearbeiten  ·  Rechtsklick: Export Excel / PDF")
        self.bom.doubleClicked.connect(lambda _i: self.edit_bom())
        self.bom.extra_menu = lambda m: (m.addAction("Stückliste bearbeiten ...", self.edit_bom),
                                         m.addAction("Stückliste als Excel ...", lambda: self.export_bom("xlsx")),
                                         m.addAction("Stückliste als PDF ...", lambda: self.export_bom("pdf")))
        v2.addWidget(self.bom)
        d2.setWidget(w2)
        d2.setMinimumWidth(330)
        self.addDockWidget(Qt.RightDockWidgetArea, d2)
        self.b_cancel = QPushButton("Auswahl abbrechen")
        self.b_cancel.clicked.connect(self.cancel_pick)
        self.b_cancel.hide()
        self.statusBar().addPermanentWidget(self.b_cancel)

    # ---- state
    def maybe_save(self):
        if not getattr(self, "dirty", False) or not self.asm.comps:
            return True
        r = QMessageBox.question(self, APP, "Die Baugruppe wurde geändert.\nÄnderungen speichern?",
                                 QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel, QMessageBox.Save)
        if r == QMessageBox.Cancel:
            return False
        if r == QMessageBox.Save:
            self.save()
            return not self.dirty
        self.dirty = False
        return True

    def snapshot(self):
        self.dirty = True
        self.update_title()
        self.undo_stack.append(json.dumps({"c": self.asm.comps, "k": self.asm.cons, "p": self.asm.patterns, "w": self.asm.welds}))
        self.undo_stack = self.undo_stack[-60:]

    def undo(self):
        if self.undo_stack:
            d = json.loads(self.undo_stack.pop())
            self.asm.comps, self.asm.cons = d["c"], d["k"]
            self.asm.patterns = d.get("p", [])
            self.asm.welds = d.get("w", self.asm.welds)
            self.refresh()

    def update_title(self):
        n = os.path.basename(self.asm.path) if self.asm.path else "Unbenannt"
        self.setWindowTitle("%s %s  -  Baugruppe  [Projekt: %s]  %s%s" % (APP, VERSION, PJ.PRJ.name(), n,
                                                                          " *" if getattr(self, "dirty", False) else ""))

    def refresh(self):
        """Reload changed part files, solve, redraw."""
        try:
            ok, dof = self.asm.solve()
        except Exception:
            ok, dof = False, 0
        self.redraw()
        self._msg(ok, dof)

    def _msg(self, ok, dof):
        if not self.asm.comps:
            self.statusBar().showMessage("Leere Baugruppe - \"Platzieren\" fügt Bauteile ein.")
        elif not ok:
            self.statusBar().showMessage("Abhängigkeiten nicht erfüllbar - letzte Abhängigkeit prüfen.")
        else:
            self.statusBar().showMessage("%d Komponenten, %d Abhängigkeiten, %d Freiheitsgrade offen" %
                                         (len(self.asm.comps), len(self.asm.cons), dof))

    def selected_ids(self):
        """all selected components; self.sel is always one of them"""
        if self.sel is None:
            self.sels = set()
        elif self.sel not in self.sels:
            self.sels = {self.sel}
        ids = {c["id"] for c in self.asm.comps}
        self.sels &= ids
        return [c["id"] for c in self.asm.comps if c["id"] in self.sels]

    def redraw(self, fit=False, sel_only=False):
        """sel_only: nothing but the selection changed - repaint the colours, keep scene, browser and list."""
        parts, sig = [], []
        marked = set(self.selected_ids())
        for c, s, err in self.asm.parts():
            if s is None or not c.get("visible", True):
                continue
            col = A.COLORS[c.get("color", 0) % len(A.COLORS)]
            cm = self.asm.colors_of(c)                       # colours given to the part itself
            if cm and cm.get("body"):
                col = cm["body"]
            if c["id"] in marked:
                col, cm = (1.0, 0.62, 0.04), None
            parts.append((s, col, c["id"], cm))
            sig.append((c["id"], id(self.asm._cache.get(c["file"], {}).get("shape")), tuple(c["T"]),
                        bool(c.get("mirror")), self.asm.explode))
        for i, b in self.asm.weld_shapes():                 # v5.7.0: weld beads
            parts.append((b, (0.93, 0.47, 0.13), None, None))
            sig.append(("w", i, self.asm.welds[i]["a"]))
        if sel_only and not fit and sig == getattr(self, "_scene_sig", None) and \
                self.viewer.recolor({p[2]: (p[1], p[3]) for p in parts}):
            self._sync_tree_sel()
            return
        self._scene_sig = sig
        if fit:
            self.viewer._first = True
        self.viewer.set_shape(None, None, (), parts or None) if parts else self.viewer.set_shape(None)
        self._fill()

    def _sync_tree_sel(self):
        root = self.tree.topLevelItem(0)
        if root is None:
            return
        self.tree.blockSignals(True)
        cur = None
        for i in range(root.childCount()):
            it = root.child(i)
            d = it.data(0, Qt.UserRole)
            on = bool(d and d[0] == "c" and d[1] in self.sels)
            if it.isSelected() != on:
                it.setSelected(on)
            if on and d[1] == self.sel:
                cur = it
        if cur is not None:
            self.tree.setCurrentItem(cur, 0, QItemSelectionModel.NoUpdate)
        self.tree.blockSignals(False)

    def _fill(self):
        if hasattr(self, "cb_rep"):
            self._fill_reps()
            if abs(self.sl_exp.value() / 100.0 - self.asm.explode) > 1e-9:
                self.sl_exp.blockSignals(True)
                self.sl_exp.setValue(int(round(self.asm.explode * 100)))
                self.sl_exp.blockSignals(False)
        self.e_ben.setText(self.asm.meta.get("benennung", ""))
        self.e_znr.setText(self.asm.meta.get("zeichnungsnr", ""))
        self.tree.clear()
        root = QTreeWidgetItem([self.asm.meta.get("benennung", "Baugruppe"), "Baugruppe"])
        root.setData(0, Qt.UserRole, ("root", None))
        f = QFont()
        f.setBold(True)
        root.setFont(0, f)
        self.tree.addTopLevelItem(root)
        errs = {c["id"]: e for c, s, e in self.asm.parts()}
        picked = []
        self.selected_ids()
        for c in self.asm.comps:
            info = ("Muster %d" % c["pat"]) if c.get("pat") else ("fixiert" if c.get("fixed") else "")
            info += " gespiegelt" if c.get("mirror") else ""
            info += " starr" if c.get("rigid") else ""
            info += " Referenz" if c.get("bom") == "ref" else ""
            info += "" if c.get("visible", True) else " ausgeblendet"
            it = QTreeWidgetItem([c["name"], info.strip() or os.path.basename(c["file"])])
            it.setData(0, Qt.UserRole, ("c", c["id"]))
            it.setToolTip(0, c["file"])
            col = A.COLORS[c.get("color", 0) % len(A.COLORS)]
            it.setForeground(0, QBrush(QColor.fromRgbF(*col)))
            if errs.get(c["id"]):
                it.setForeground(1, QBrush(QColor("#ff453a")))
                it.setText(1, "FEHLT")
            root.addChild(it)
            for i, k in enumerate(self.asm.cons):
                if c["id"] in (k["a"]["c"], k["b"]["c"]):
                    dsc = self.asm.describe(k)
                    ki = QTreeWidgetItem([dsc.split(":")[0], (dsc.split(": ", 1)[1] if ": " in dsc else "") +
                                          ("  (unterdrückt)" if k.get("off") else "")])
                    ki.setData(0, Qt.UserRole, ("k", i))
                    ki.setForeground(0, QBrush(QColor("#6e6e73" if k.get("off") else "#6cb6ff")))
                    ki.setToolTip(0, "Rechtsklick: Löschen, Unterdrücken, Wert ändern - Entf löscht")
                    it.addChild(ki)
            if c["id"] in self.sels:
                picked.append(it)
        self.tree.blockSignals(True)
        for it in picked:
            it.setSelected(True)
            if it.data(0, Qt.UserRole)[1] == self.sel:
                self.tree.setCurrentItem(it, 0, QItemSelectionModel.NoUpdate)
        self.tree.blockSignals(False)
        for pt in self.asm.patterns:
            try:
                sn = self.asm.comp(pt["src"])["name"]
            except Exception:
                sn = "?"
            dsc = ("%dx%d" % (pt.get("n1", 1), pt.get("n2", 1))) if pt["kind"] == "rect" else ("%d rund" % pt.get("n", 0))
            pi = QTreeWidgetItem(["Muster %d" % pt["id"], "%s  %s" % (sn, dsc)])
            pi.setData(0, Qt.UserRole, ("p", pt["id"]))
            pi.setForeground(0, QBrush(QColor("#ffb340")))
            pi.setToolTip(0, "Rechtsklick: bearbeiten, auflösen, löschen")
            root.addChild(pi)
        root.setExpanded(True)
        BOM.fill_widget(self.bom, self.asm.bom(), self.asm.meta.get("bom_edit"), "asm", self.num)
        com = self.asm.center_of_mass()
        self.l_info.setText("<b>Masse gesamt: %s kg</b>%s" % (
            self.num(self.asm.mass(), 3),
            "" if com is None else "<br>Schwerpunkt X %s / Y %s / Z %s mm" % tuple(self.num(v, 1) for v in com)))

    def _meta(self):
        if (self.asm.meta.get("benennung"), self.asm.meta.get("zeichnungsnr")) != (self.e_ben.text(), self.e_znr.text()):
            self.dirty = True
            self.update_title()
        self.asm.meta["benennung"] = self.e_ben.text()
        self.asm.meta["zeichnungsnr"] = self.e_znr.text()
        self._fill()

    # ---- files
    def new(self):
        if not self.maybe_save():
            return
        self.dirty = False
        self.asm = A.AsmDoc()
        self.undo_stack.clear()
        self.sel = None
        self.redraw(fit=True)
        self.update_title()

    def open(self):
        if not self.maybe_save():
            return
        p, _ = QFileDialog.getOpenFileName(self, "Baugruppe öffnen", PJ.PRJ.active().ws(),
                                           "Baugruppen (*.pacadasm *.iam);;PA CAD Baugruppe (*.pacadasm);;Inventor-Baugruppe (*.iam)")
        if p:
            self.open_path(p)

    def open_path(self, p):
        if p.lower().endswith(".iam"):               # Autodesk Inventor: convert, then open the result
            return self.main.open_inventor_assembly(p)
        try:
            self.asm = A.AsmDoc.load(p)
        except Exception as e:
            QMessageBox.warning(self, APP, str(e))
            return
        self.undo_stack.clear()
        self.dirty = False
        self.sel = None
        missing = [c["file"] for c, s, e in self.asm.parts() if s is None]
        self.redraw(fit=True)
        self.refresh()
        self.update_title()
        if missing:
            QMessageBox.warning(self, APP, "Diese Dateien fehlen:\n" + "\n".join(missing))

    def save(self):
        if not self.asm.path:
            return self.save_as()
        self.asm.save(self.asm.path)
        PJ.PRJ.file_saved(self.asm.path, "bg")
        self.dirty = False
        self.statusBar().showMessage("Gespeichert: %s" % self.asm.path, 4000)
        self.update_title()

    FMTS = [("dwg", "AutoCAD DWG - 3D-Modell (*.dwg)"), ("pacadasm", "PA CAD Baugruppe (*.pacadasm)"),
            ("step", "STEP (*.step *.stp)"), ("iges", "IGES (*.iges *.igs)"), ("stl", "STL (*.stl)"),
            ("dxf", "DXF - 3D-Modell (*.dxf)"), ("brep", "BREP (*.brep)"), ("3mf", "3MF (*.3mf)")]

    def _dwg_settings(self):
        st = QSettings("PA", "PA CAD")
        return st.value("dwg_version", "R2018"), st.value("oda_path", "") or None

    def save_as(self):
        """Format choice like Inventor - DWG preselected; the editable *.pacadasm is always written too."""
        stem = os.path.splitext(os.path.basename(self.asm.path))[0] if self.asm.path else \
            (self.asm.meta.get("zeichnungsnr") or "Baugruppe")
        folder = os.path.dirname(self.asm.path) if self.asm.path else PJ.PRJ.start_dir("bg")
        p, sel = QFileDialog.getSaveFileName(self, "Baugruppe speichern - Format wählen", os.path.join(folder, stem + ".dwg"),
                                             ";;".join(t for _k, t in self.FMTS), self.FMTS[0][1])
        if not p:
            return
        key = next((k for k, t in self.FMTS if t == sel), "dwg")
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        if ext not in [k for k, _t in self.FMTS] + ["stp", "igs"]:
            p += "." + key
            ext = key
        native = os.path.splitext(p)[0] + A.EXT
        if ext != "pacadasm":
            sh = self.asm.compound()
            if sh is not None:
                try:
                    IO.write_3d(sh, p, *self._dwg_settings())
                except IO.IOError2 as e:
                    if ext != "dwg":
                        QMessageBox.warning(self, APP, str(e))
                        return
                    alt = os.path.splitext(p)[0] + ".dxf"
                    IO.write_3d(sh, alt)
                    QMessageBox.warning(self, "DWG", "%s\n\nStatt DWG wurde %s gespeichert." % (e, os.path.basename(alt)))
                except Exception as e:
                    QMessageBox.warning(self, APP, str(e))
                    return
        self.asm.save(native)
        PJ.PRJ.file_saved(native, "bg")
        self.dirty = False
        self.statusBar().showMessage("Gespeichert: %s%s" % (os.path.basename(p), "" if ext == "pacadasm" else
                                     "  (dazu %s zum Weiterbearbeiten)" % os.path.basename(native)), 8000)
        self.update_title()

    def export_3d(self):
        sh = self.asm.compound()
        if sh is None:
            return
        flt = ";;".join(t for k, t in self.FMTS if k != "pacadasm")
        p, _ = QFileDialog.getSaveFileName(self, "Export", (self.asm.meta.get("zeichnungsnr") or "Baugruppe") + ".dwg",
                                           flt, self.FMTS[0][1])
        if p:
            try:
                IO.write_3d(sh, p, *self._dwg_settings())
                self.statusBar().showMessage("Exportiert: %s" % p, 4000)
            except Exception as e:
                QMessageBox.warning(self, APP, str(e))

    # ---- components
    def add_file(self, path):
        self.snapshot()
        try:
            c = self.asm.add(path)
        except Exception as e:
            self.undo_stack.pop()
            QMessageBox.warning(self, APP, str(e))
            return
        self.sel = c["id"]
        self.redraw(fit=len(self.asm.comps) == 1)
        self.statusBar().showMessage("%s eingefügt - frei beweglich: anklicken und ziehen (Umschalt = drehen), "
                                     "dann mit Abhängigkeiten verbinden." % c["name"], 8000)

    def place(self):
        p, _ = QFileDialog.getOpenFileName(self, "Komponente platzieren  [Projekt: %s]" % PJ.PRJ.name(), PJ.PRJ.active().ws(),
                                           "Bauteile und Baugruppen (*.pacad *.pacadasm *.ipt *.iam *.step *.stp *.iges *.igs *.stl *.brep *.3ds *.obj *.skp *.gsm);;"
                                           "Baugruppen (*.pacadasm *.iam);;Bauteile (*.pacad *.ipt *.step *.stp *.iges *.igs *.stl *.brep *.3ds *.obj *.skp *.gsm)")
        if p:
            self.place_file(p)

    def place_file(self, p):
        """Place a part or a whole assembly (sub-assembly). An Inventor assembly (*.iam) is converted first."""
        rep = None
        if p.lower().endswith(".iam"):
            res = self.main.convert_inventor_assembly(p, self, "einbauen")
            if not res:
                return
            p, rep = res
        if IO.ext_of(p) == A.EXT:
            if self.asm.path and os.path.abspath(p) == os.path.abspath(self.asm.path):
                QMessageBox.information(self, APP, "Eine Baugruppe kann sich nicht selbst enthalten.")
                return
            if self.asm.path and A.contains(p, self.asm.path):
                QMessageBox.information(self, APP, "Diese Baugruppe enthält die geöffnete Baugruppe schon selbst - "
                                        "ein Einbau im Kreis ist nicht möglich.")
                return
        self.add_file(p)
        if rep is not None:
            QMessageBox.information(self, APP, "Als Unterbaugruppe eingebaut.\n\n" + self.main.IPT_report(rep))

    def new_part(self):
        name, ok = QInputDialog.getText(self, "Neues Bauteil", "Benennung:", text="Bauteil")
        if not ok:
            return
        p, _ = QFileDialog.getSaveFileName(self, "Neues Bauteil speichern unter", os.path.join(PJ.PRJ.start_dir("teil"), name + ".pacad"),
                                           "PA CAD Bauteil (*.pacad)")
        if not p:
            return
        import pacad_model as M
        d = M.Document()
        d.params = []
        d.meta["benennung"] = name
        d.save(p)
        PJ.PRJ.file_saved(p, "teil")
        self.main.open_path(p)
        self.main.raise_()
        self.main.activateWindow()
        self.main.statusBar().showMessage("Neues Bauteil - Skizze anlegen, speichern, dann \"Einbauen\" (Reiter Auswerten).", 10000)

    def _sel_comp(self):
        if self.sel is None:
            QMessageBox.information(self, APP, "Bitte zuerst eine Komponente im Browser oder per Klick wählen.")
            return None
        return self.asm.comp(self.sel)

    def move_dialog(self):
        c = self._sel_comp()
        if c is None:
            return
        if c.get("fixed"):
            QMessageBox.information(self, APP, "Die Komponente ist fixiert. Erst \"Fixieren\" lösen.")
            return
        self.snapshot()
        if MoveDialog(self, c).exec() != QDialog.Accepted:
            self.undo_stack.pop()
            return
        self.refresh()

    def toggle_fixed(self):
        """Fix / release all selected components (several: all get the same state)."""
        ids = self.selected_ids()
        if not ids:
            self._sel_comp()
            return
        comps = [self.asm.comp(i) for i in ids]
        fix = not all(c.get("fixed") for c in comps)
        self.snapshot()
        for c in comps:
            c["fixed"] = fix
        self.refresh()

    def toggle_visible(self):
        """Hide / show all selected components at once (Ctrl / Shift + click selects several)."""
        ids = self.selected_ids()
        if not ids:
            QMessageBox.information(self, APP, "Bitte zuerst ein oder mehrere Bauteile wählen "
                                    "(Strg oder Umschalt + Klick im Browser oder im 3D-Fenster).")
            return
        comps = [self.asm.comp(i) for i in ids]
        hide = any(c.get("visible", True) for c in comps)       # anything visible -> hide all, else show all
        self.snapshot()
        for c in comps:
            c["visible"] = not hide
        if hide:
            self.sel, self.sels = None, set()
        self.dirty = True
        self.update_title()
        self.redraw()
        self.statusBar().showMessage("%d Bauteil%s %s.%s" % (len(comps), "" if len(comps) == 1 else "e",
                                     "ausgeblendet" if hide else "eingeblendet",
                                     "  Wieder zeigen: im Browser wählen und Sichtbar, oder Alle zeigen." if hide else ""), 8000)

    def show_all(self):
        hidden = [c for c in self.asm.comps if not c.get("visible", True)]
        if not hidden:
            self.statusBar().showMessage("Es ist nichts ausgeblendet.", 4000)
            return
        self.snapshot()
        for c in hidden:
            c["visible"] = True
        self.dirty = True
        self.update_title()
        self.redraw()
        self.statusBar().showMessage("%d Bauteil%s wieder eingeblendet." % (len(hidden), "" if len(hidden) == 1 else "e"), 6000)

    def isolate(self):
        """Inventor 'Isolieren': show only the selected components."""
        ids = set(self.selected_ids())
        if not ids:
            QMessageBox.information(self, APP, "Bitte zuerst die Bauteile wählen, die sichtbar bleiben sollen.")
            return
        self.snapshot()
        n = 0
        for c in self.asm.comps:
            vis = c["id"] in ids
            n += 0 if vis or not c.get("visible", True) else 1
            c["visible"] = vis
        self.dirty = True
        self.update_title()
        self.redraw()
        self.statusBar().showMessage("Isoliert: %d Bauteil%s sichtbar, %d ausgeblendet. Zurück mit Alle zeigen." %
                                     (len(ids), "" if len(ids) == 1 else "e", n), 8000)

    def edit_part(self):
        c = self._sel_comp()
        if c is None:
            return
        if IO.ext_of(c["file"]) == A.EXT:
            QMessageBox.information(self, APP, "Unterbaugruppen bitte über Datei > Öffnen bearbeiten.")
            return
        if IO.ext_of(c["file"]) != ".pacad":
            QMessageBox.information(self, APP, "Fremdformat - zum Bearbeiten im Hauptfenster öffnen und als *.pacad speichern, dann \"Ersetzen\".")
            return
        self.main.open_path(c["file"])
        self.main.raise_()
        self.main.activateWindow()
        self.main.statusBar().showMessage("Bauteil aus der Baugruppe - nach dem Speichern (Strg+S) aktualisiert sich die Baugruppe.", 10000)

    def replace(self):
        c = self._sel_comp()
        if c is None:
            return
        p, _ = QFileDialog.getOpenFileName(self, "Ersetzen durch", os.path.dirname(c["file"]),
                                           "Bauteile und Baugruppen (*.pacad *.pacadasm *.ipt *.iam *.step *.stp *.iges *.igs *.stl *.brep *.3ds *.obj *.skp *.gsm)")
        if not p:
            return
        if p.lower().endswith(".iam"):
            res = self.main.convert_inventor_assembly(p, self, "einbauen")
            if not res:
                return
            p = res[0]
        if IO.ext_of(p) == A.EXT and self.asm.path and (os.path.abspath(p) == os.path.abspath(self.asm.path)
                                                     or A.contains(p, self.asm.path)):
            QMessageBox.information(self, APP, "Eine Baugruppe kann sich nicht selbst enthalten.")
            return
        self.snapshot()
        c["file"] = p
        self.asm.cons = [k for k in self.asm.cons if c["id"] not in (k["a"]["c"], k["b"]["c"])]
        self.refresh()

    # ---- v5.6.0: arrange
    def _need_sel(self):
        ids = self.selected_ids()
        if not ids:
            QMessageBox.information(self, APP, "Bitte zuerst ein oder mehrere Bauteile wählen "
                                    "(Strg oder Umschalt + Klick im Browser oder im 3D-Fenster).")
        return ids

    def _assembled(self):
        """constraints, dragging and analysis work on the assembled state"""
        if self.asm.explode > 0:
            self.sl_exp.setValue(0)

    def mirror_dialog(self):
        ids = self._need_sel()
        if not ids:
            return
        self._assembled()
        d = QDialog(self)
        d.setWindowTitle("Komponenten spiegeln")
        f = QFormLayout(d)
        cb = QComboBox()
        cb.addItems(["YZ-Ebene (links / rechts, quer zu X)", "XZ-Ebene (vorne / hinten, quer zu Y)", "XY-Ebene (oben / unten, quer zu Z)"])
        f.addRow("Spiegelebene", cb)
        sp = QDoubleSpinBox()
        sp.setRange(-1e6, 1e6)
        sp.setDecimals(2)
        sp.setSuffix(" mm")
        f.addRow("Lage der Ebene", sp)
        bm = QPushButton("Mitte der ganzen Baugruppe")
        f.addRow("", bm)

        def mid():
            sh = self.asm.compound()
            if sh is not None:
                bb = FAST.bbox_fast(sh)
                a = "xyz"[cb.currentIndex()]
                sp.setValue((getattr(bb, a + "min") + getattr(bb, a + "max")) / 2)
        bm.clicked.connect(mid)
        keep = QCheckBox("Original behalten (Kopie spiegeln)")
        keep.setChecked(True)
        f.addRow("", keep)
        lab = QLabel("Die gespiegelte Komponente zeigt das Spiegelbild des Bauteils (linkes / rechtes Teil)\n"
                     "und steht als eigene Position '(gespiegelt)' in der Stückliste.")
        lab.setStyleSheet("color:#8e8e93;")
        f.addRow(lab)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        self._mirror_dlg = (d, cb, sp, keep)
        if d.exec() != QDialog.Accepted:
            return
        self.snapshot()
        new = self.asm.mirror_comps(ids, "XYZ"[cb.currentIndex()], sp.value(), keep.isChecked())
        self.sel, self.sels = (new[0] if new else None), set(new)
        self.refresh()
        self.statusBar().showMessage("%d Komponente(n) gespiegelt." % len(new), 5000)

    def copy_sel(self):
        ids = self._need_sel()
        if not ids:
            return
        self._assembled()
        boxes = [FAST.bbox_fast(self.asm.shape_of(self.asm.comp(i))) for i in ids]
        dx = max(b.xmax for b in boxes) - min(b.xmin for b in boxes)
        self.snapshot()
        new = self.asm.copy_comps(ids, (dx + max(20.0, 0.1 * dx), 0.0, 0.0))
        self.sel, self.sels = new[0], set(new)
        self.refresh()
        self.statusBar().showMessage("%d Kopie(n) rechts daneben abgelegt - mit der Maus an die Stelle ziehen." % len(new), 6000)

    def rotate_sel(self, axis, deg):
        ids = self._need_sel()
        if not ids:
            return
        self._assembled()
        if any(self.asm.comp(i).get("pat") for i in ids):
            QMessageBox.information(self, APP, "Musterkopien folgen ihrer Quelle - die Quelle drehen.")
            return
        self.snapshot()
        self.asm.rotate_comps(ids, axis, deg)
        self.refresh()

    def demote_sel(self):
        ids = self._need_sel()
        if not ids:
            return
        self._assembled()
        name, ok = QInputDialog.getText(self, "Zu Unterbaugruppe zusammenfassen", "Name der Unterbaugruppe:",
                                        text="Unterbaugruppe %d" % (1 + sum(1 for c in self.asm.comps if IO.ext_of(c["file"]) == A.EXT)))
        if not ok or not name.strip():
            return
        name = name.strip()
        start = os.path.join(os.path.dirname(self.asm.path) if self.asm.path else PJ.PRJ.start_dir("bg"), name + A.EXT)
        p, _ = QFileDialog.getSaveFileName(self, "Unterbaugruppe speichern", start, "PA CAD Baugruppe (*%s)" % A.EXT)
        if not p:
            return
        if not p.lower().endswith(A.EXT):
            p += A.EXT
        if self.asm.path and os.path.abspath(p) == os.path.abspath(self.asm.path):
            QMessageBox.information(self, APP, "Eine Baugruppe kann sich nicht selbst enthalten.")
            return
        self.snapshot()
        try:
            c = self.asm.demote(ids, p, name)
        except Exception as e:
            self.undo()
            QMessageBox.warning(self, APP, str(e))
            return
        PJ.PRJ.file_saved(p, "bg")
        self.sel, self.sels = c["id"], {c["id"]}
        self.refresh()
        self.statusBar().showMessage("%d Komponenten zu '%s' zusammengefasst." % (len(ids), name), 6000)

    def promote_sel(self):
        c = self._sel_comp()
        if c is None:
            return
        self._assembled()
        self.snapshot()
        try:
            new = self.asm.promote(c["id"])
        except Exception as e:
            self.undo_stack.pop()
            QMessageBox.information(self, APP, str(e))
            return
        self.sel, self.sels = (new[0] if new else None), set(new)
        self.refresh()
        self.statusBar().showMessage("Unterbaugruppe aufgelöst: %d Komponenten." % len(new), 6000)

    def save_copy_replace(self):
        """Inventor: Kopie speichern und ersetzen - this occurrence gets its own file"""
        c = self._sel_comp()
        if c is None:
            return
        stem, ext = os.path.splitext(c["file"])
        p, _ = QFileDialog.getSaveFileName(self, "Eigenständige Kopie speichern", stem + "_Kopie" + ext, "*" + ext)
        if not p:
            return
        if not p.lower().endswith(ext.lower()):
            p += ext
        try:
            import shutil
            shutil.copyfile(c["file"], p)
        except Exception as e:
            QMessageBox.warning(self, APP, str(e))
            return
        self.snapshot()
        c["file"] = p
        c["name"] = "%s:1" % os.path.splitext(os.path.basename(p))[0]
        PJ.PRJ.file_saved(p)
        self.refresh()
        self.statusBar().showMessage("Diese Komponente verweist jetzt auf %s - Änderungen betreffen nur sie." % os.path.basename(p), 8000)

    def toggle_ref(self):
        ids = self._need_sel()
        if not ids:
            return
        comps = [self.asm.comp(i) for i in ids]
        on = not all(c.get("bom") == "ref" for c in comps)
        self.snapshot()
        for c in comps:
            if on:
                c["bom"] = "ref"
            else:
                c.pop("bom", None)
        self.refresh()
        self.statusBar().showMessage("Referenz: %s - Referenzbauteile zählen nicht in Stückliste und Masse." % ("ein" if on else "aus"), 6000)

    # ---- v5.7.0: joints and weld beads
    def joint_rigid(self):
        ids = self.selected_ids()
        if len(ids) < 2 or self.sel is None:
            QMessageBox.information(self, APP, "Bitte mindestens zwei Bauteile wählen (Strg + Klick). Das zuletzt angeklickte ist die Basis - "
                                    "die anderen behalten ihre Lage zu ihm.")
            return
        self._assembled()
        self.snapshot()
        try:
            self.asm.set_rigid(self.sel, [i for i in ids if i != self.sel])
        except Exception as e:
            self.undo_stack.pop()
            QMessageBox.information(self, APP, str(e))
            return
        self.refresh()
        self.statusBar().showMessage("%d Bauteil(e) starr mit %s verbunden - sie folgen ihm bei jeder Bewegung." %
                                     (len(ids) - 1, self.asm.comp(self.sel)["name"]), 7000)

    def joint_free(self):
        ids = self._need_sel()
        if not ids:
            return
        self.snapshot()
        n = 0
        for i in ids:
            if self.asm.comp(i).pop("rigid", None):
                n += 1
        self.refresh()
        self.statusBar().showMessage("%d starre Verbindung(en) gelöst." % n, 5000)

    def joint_hint(self, kind, txt):
        self.start_constraint(kind)
        if self.pick:
            self.statusBar().showMessage("Gelenk: %s." % txt)

    def weld_start(self):
        self._assembled()
        m = getattr(self, "_meas", None)
        if m is not None and m.active():
            m.stop()
        if self.pick:
            self.cancel_pick()
        a, ok = QInputDialog.getDouble(self, "Schweißnaht", "Nahtdicke a [mm]:", float(getattr(self, "_weld_a", 4.0)), 1.0, 30.0, 1)
        if not ok:
            return
        self._weld_a = a
        self.pick = ("Naht", None)
        self.b_cancel.show()
        self.viewer.start_pick_any(self._weld_pick)
        self.statusBar().showMessage("Schweißnaht a%g: Kanten anklicken, an denen geschweißt wird - Esc beendet." % a)

    def _weld_pick(self, hit):
        typ, idx, pos = hit
        V = self.viewer
        if typ != "e" or V.edge_owner[idx] is None:
            self.statusBar().showMessage("Schweißnaht: bitte eine Kante eines Bauteils anklicken (keine Fläche).", 4000)
            return
        try:
            c = self.asm.comp(V.edge_owner[idx])
            self.snapshot()
            self.asm.add_weld(c, V.edge_list[idx][0], self._weld_a)
        except Exception as e:
            if self.undo_stack:
                self.undo_stack.pop()
            self.statusBar().showMessage(self.ui(str(e)), 5000)
            return
        self.redraw()
        n, L, m = self.asm.weld_info()
        self.viewer.start_pick_any(self._weld_pick)
        self.statusBar().showMessage("%d Nähte, %s mm, %s kg - weitere Kante anklicken oder Esc." % (n, self.num(L, 0), self.num(m, 3)))

    def weld_undo(self):
        if self.asm.welds:
            self.snapshot()
            self.asm.welds.pop()
            self.redraw()

    def weld_clear(self):
        if self.asm.welds:
            self.snapshot()
            self.asm.welds = []
            self.redraw()

    # ---- v5.6.0: view representations
    def _fill_reps(self):
        cur = self.cb_rep.currentText()
        self.cb_rep.blockSignals(True)
        self.cb_rep.clear()
        self.cb_rep.addItem("(alle sichtbar)")
        for n in sorted(self.asm.reps()):
            self.cb_rep.addItem(n)
        i = self.cb_rep.findText(cur)
        self.cb_rep.setCurrentIndex(i if i >= 0 else 0)
        self.cb_rep.blockSignals(False)

    def _rep_chosen(self, i):
        self.snapshot()
        if i == 0:
            for c in self.asm.comps:
                c["visible"] = True
        else:
            self.asm.apply_rep(self.cb_rep.currentText())
        self.sel, self.sels = None, set()
        self.redraw()

    def rep_save(self):
        cur = self.cb_rep.currentText() if self.cb_rep.currentIndex() > 0 else ""
        name, ok = QInputDialog.getText(self, "Ansichtsdarstellung merken", "Name (vorhandener Name wird überschrieben):", text=cur or "Darstellung %d" % (len(self.asm.reps()) + 1))
        if not ok or not name.strip():
            return
        self.asm.save_rep(name.strip())
        self.dirty = True
        self.update_title()
        self._fill_reps()
        self.cb_rep.setCurrentText(name.strip())
        n = len(self.asm.reps()[name.strip()])
        self.statusBar().showMessage("Darstellung '%s' gemerkt (%d Bauteile ausgeblendet)." % (name.strip(), n), 6000)

    def rep_delete(self):
        if self.cb_rep.currentIndex() <= 0:
            return
        self.asm.reps().pop(self.cb_rep.currentText(), None)
        self.dirty = True
        self.update_title()
        self._fill_reps()

    # ---- v5.6.0: section display and explosion
    def _cut_changed(self, *_a):
        i = self.cb_cut.currentIndex()
        sh = self.asm.compound() if i else None
        if not i or sh is None:
            self.viewer.set_clip(None)
            return
        bb = FAST.bbox_fast(sh)
        a = "xyz"[i - 1]
        lo, hi = getattr(bb, a + "min"), getattr(bb, a + "max")
        o = [0.0, 0.0, 0.0]
        o[i - 1] = lo + (hi - lo) * self.sl_cut.value() / 100.0
        n = [0.0, 0.0, 0.0]
        n[i - 1] = 1.0 if self.ck_cut.isChecked() else -1.0
        self.viewer.set_clip(o, n)
        self.statusBar().showMessage("Schnittdarstellung %s bei %s mm" % (a.upper(), self.num(o[i - 1], 1)), 4000)

    def _explode_changed(self, v):
        self.asm.explode = v / 100.0
        m = getattr(self, "_meas", None)
        if m is not None and m.active():
            m.stop()
        self.redraw()
        if v:
            self.statusBar().showMessage("Explosion %d %% - nur Anzeige und Zeichnung. Ziehen, Abhängigkeiten und Kollision "
                                         "arbeiten im zusammengebauten Zustand (Regler springt zurück)." % v, 6000)

    def delete_sel(self):
        """Entf / Loeschen: selected constraints (several at once) or the selected component."""
        items = self.tree.selectedItems() or ([self.tree.currentItem()] if self.tree.currentItem() else [])
        datas = [it.data(0, Qt.UserRole) for it in items if it is not None and it.data(0, Qt.UserRole)]
        cons = sorted({d[1] for d in datas if d[0] == "k"}, reverse=True)
        comps = [d[1] for d in datas if d[0] == "c"]
        if not cons and not comps and self.sel is not None:
            comps = [self.sel]
        if not cons and not comps:
            return
        self.snapshot()
        if cons:
            for i in cons:
                del self.asm.cons[i]
            self.statusBar().showMessage("%d Abhängigkeit(en) gelöscht - Strg+Z holt sie zurück." % len(cons), 6000)
        else:
            for cid in comps:
                self.asm.remove(cid)
            self.sel = None
        self.refresh()

    # ---- Komponentenmuster / Antreiben
    def pattern_dialog(self, pt=None):
        pt = pt if isinstance(pt, dict) else None
        cid = pt["src"] if pt else self.sel
        if cid is None:
            QMessageBox.information(self, APP, "Erst die Komponente wählen (im Browser oder 3D anklicken), dann Muster.")
            return
        c = self.asm.comp(cid)
        if c.get("pat"):
            QMessageBox.information(self, APP, "%s ist selbst ein Musterelement - bitte die Quelle wählen." % c["name"])
            return
        d = PatternDialog(self, c, pt)
        if d.exec() != QDialog.Accepted:
            return
        kind, par = d.values()
        self.snapshot()
        try:
            if pt:
                pt["kind"] = kind
                pt.update(par)
                self.asm.update_patterns()
            else:
                self.asm.add_pattern(cid, kind, **par)
        except Exception as e:
            QMessageBox.warning(self, APP, str(e))
        self.refresh()

    def drive_dialog(self, i=None):
        if isinstance(i, bool) or (i is not None and not (0 <= i < len(self.asm.cons))):
            i = None                      # toolbar button passes "checked"
        if i is None:
            items = self.tree.selectedItems()
            ks = [it.data(0, Qt.UserRole)[1] for it in items if it.data(0, Qt.UserRole) and it.data(0, Qt.UserRole)[0] == "k"]
            if ks:
                i = ks[0]
            elif self.asm.cons:
                names = [self.asm.describe(k) for k in self.asm.cons]
                t, ok = QInputDialog.getItem(self, "Abhängigkeit antreiben", "Abhängigkeit:", names, 0, False)
                if not ok:
                    return
                i = names.index(t)
            else:
                QMessageBox.information(self, APP, "Es gibt noch keine Abhängigkeit zum Antreiben.")
                return
        self.snapshot()
        DriveDialog(self, i).exec()
        self.refresh()

    def _pattern_menu(self, m, pid):
        pt = next((p for p in self.asm.patterns if p["id"] == pid), None)
        if pt is None:
            return
        m.addAction("Muster bearbeiten ...", lambda: self.pattern_dialog(pt))
        m.addAction("Muster auflösen (Kopien werden freie Teile)", lambda: self._dissolve(pid))
        m.addAction("Muster löschen (Kopien entfernen)", lambda: self._del_pattern(pid))

    def _dissolve(self, pid):
        self.snapshot()
        self.asm.dissolve_pattern(pid)
        self.refresh()

    def _del_pattern(self, pid):
        self.snapshot()
        pt = next((p for p in self.asm.patterns if p["id"] == pid), None)
        if pt:
            for cid in list(pt["members"]):
                self.asm.remove_member(pt, cid)
            self.asm.patterns.remove(pt)
        self.refresh()

    def delete_cons_of(self, cid):
        """All constraints of one component (Inventor: Abhaengigkeiten des Teils loeschen)."""
        n = sum(1 for k in self.asm.cons if cid in (k["a"]["c"], k["b"]["c"]))
        if not n:
            self.statusBar().showMessage("Das Teil hat keine Abhängigkeiten.", 4000)
            return
        self.snapshot()
        self.asm.cons = [k for k in self.asm.cons if cid not in (k["a"]["c"], k["b"]["c"])]
        self.statusBar().showMessage("%d Abhängigkeit(en) gelöscht - das Teil ist frei (Strg+Z holt sie zurück)." % n, 6000)
        self.refresh()

    def delete_all_cons(self):
        if not self.asm.cons:
            return
        if QMessageBox.question(self, APP, "Alle %d Abhängigkeiten der Baugruppe löschen?\n(Strg+Z holt sie zurück.)"
                                % len(self.asm.cons)) != QMessageBox.Yes:
            return
        self.snapshot()
        self.asm.cons = []
        self.refresh()

    def toggle_cons(self, i):
        self.snapshot()
        k = self.asm.cons[i]
        k["off"] = not k.get("off")
        self.refresh()

    def resolve(self):
        self.refresh()

    # ---- browser
    def _tree_click(self, it, _col):
        data = it.data(0, Qt.UserRole)
        if data and data[0] == "c":
            ids = [x.data(0, Qt.UserRole)[1] for x in self.tree.selectedItems()
                   if x.data(0, Qt.UserRole) and x.data(0, Qt.UserRole)[0] == "c"]
            self.sels = set(ids) or {data[1]}
            self.sel = data[1] if data[1] in self.sels else (ids[-1] if ids else data[1])
            self.redraw(sel_only=True)
            if len(self.sels) > 1:
                self.statusBar().showMessage("%d Bauteile gewählt - Sichtbar blendet alle aus, Entf löscht alle." % len(self.sels), 6000)
        elif data and data[0] == "k":
            k = self.asm.cons[data[1]]
            self.statusBar().showMessage(self.asm.describe(k), 5000)

    def _tree_dbl(self, it, _col):
        data = it.data(0, Qt.UserRole)
        if not data:
            return
        if data[0] == "c":
            self.sel = data[1]
            self.edit_part()
        else:
            self.edit_constraint(data[1])

    def _tree_menu(self, pos):
        it = self.tree.itemAt(pos)
        if not it or not it.data(0, Qt.UserRole):
            return
        data = it.data(0, Qt.UserRole)
        m = QMenu(self)
        if data[0] == "c":
            if data[1] not in self.selected_ids():     # right click outside the selection: select this one
                self.sel, self.sels = data[1], {data[1]}
            else:
                self.sel = data[1]
            cid = data[1]
            many = len(self.sels) > 1
            n = sum(1 for k in self.asm.cons if cid in (k["a"]["c"], k["b"]["c"]))
            pt0 = self.asm.pattern_of(cid)
            if pt0 is not None:
                self._pattern_menu(m, pt0["id"])
                m.addSeparator()
            else:
                m.addAction("Komponente anordnen (Muster) ...", self.pattern_dialog)
            for ent in (("Bauteil bearbeiten", self.edit_part), ("Verschieben / Drehen", self.move_dialog),
                          ("Fixieren ein/aus", self.toggle_fixed),
                          ("Sichtbar ein/aus (%d Bauteile)" % len(self.sels) if many else "Sichtbar ein/aus", self.toggle_visible),
                          ("Isolieren (nur Auswahl zeigen)", self.isolate), ("Alle zeigen", self.show_all),
                          ("Ersetzen ...", self.replace), None,
                          ("Spiegeln ...", self.mirror_dialog), ("Kopieren", self.copy_sel),
                          ("Zu Unterbaugruppe zusammenfassen ...", self.demote_sel),
                          ("Unterbaugruppe auflösen", self.promote_sel),
                          ("Eigenständige Kopie (Kopie speichern und ersetzen) ...", self.save_copy_replace),
                          ("Referenz - nicht in Stückliste (ein/aus)", self.toggle_ref), None,
                          ("Abwicklung erstellen (Zeichnung mit Maßen)", self.flat_sel), None,
                          ("Abhängigkeiten dieses Teils löschen (%d)" % n, lambda: self.delete_cons_of(cid)),
                          None, ("Bauteil aus Baugruppe löschen", self.delete_sel)):
                if ent is None:
                    m.addSeparator()
                    continue
                t, fn = ent
                a = m.addAction(t)
                a.triggered.connect(fn)
                if t.startswith("Abhängigkeiten dieses Teils") and not n:
                    a.setEnabled(False)
        elif data[0] == "p":
            self._pattern_menu(m, data[1])
        elif data[0] == "root":
            a = m.addAction("Alle Abhängigkeiten löschen")
            a.triggered.connect(self.delete_all_cons)
        else:
            a = m.addAction("Wert ändern")
            a.triggered.connect(lambda: self.edit_constraint(data[1]))
            a = m.addAction("Richtung umkehren")
            a.triggered.connect(lambda: self.flip_constraint(data[1]))
            a = m.addAction("Antreiben ...")
            a.triggered.connect(lambda: self.drive_dialog(data[1]))
            a = m.addAction("Aktivieren" if self.asm.cons[data[1]].get("off") else "Unterdrücken (vorübergehend aus)")
            a.triggered.connect(lambda: self.toggle_cons(data[1]))
            m.addSeparator()
            sel_k = [it.data(0, Qt.UserRole) for it in self.tree.selectedItems()]
            nk = sum(1 for d in sel_k if d and d[0] == "k")
            a = m.addAction("Löschen (Entf)" if nk <= 1 else "%d Abhängigkeiten löschen (Entf)" % nk)
            a.triggered.connect(self.delete_sel)
        m.exec(self.tree.viewport().mapToGlobal(pos))

    def edit_constraint(self, i):
        k = self.asm.cons[i]
        unit = "Grad" if k["t"] == "Winkel" else "mm"
        v, ok = QInputDialog.getDouble(self, k["t"], "Wert / Abstand [%s]:" % unit, k["val"], -1e5, 1e5, 2)
        if not ok:
            return
        self.snapshot()
        old = k["val"]
        k["val"] = v
        ok2, dof = self.asm.solve()
        if not ok2:
            k["val"] = old
            self.asm.solve()
            QMessageBox.warning(self, APP, "Mit diesem Wert nicht lösbar.")
        self.refresh()

    def flip_constraint(self, i):
        k = self.asm.cons[i]
        self.snapshot()
        if k["t"] in ("Einfuegen", "Tangential"):
            k["s"] = -k.get("s", 1)
        elif k["t"] in ("Passend", "Fluchtend") and k.get("m") != "aa":
            k["t"] = "Fluchtend" if k["t"] == "Passend" else "Passend"
        c = self.asm.comp(k["b"]["c"])
        if not c.get("fixed"):
            p, d = self.asm.world(k["b"])
            perp = [d[1] - d[2], d[2] - d[0], d[0] - d[1]]
            c["T"] = A.rotate_T(c["T"], p, perp, 180.0)
        self.refresh()

    # ---- constraint creation
    def measure(self):
        """Measure panel like in the part window (also between different parts)."""
        m = getattr(self, "_meas", None)
        if m is not None and m.active():
            m.panel.raise_()
            return
        if self.pick:
            self.cancel_pick()
        self._meas = MEAS.Measure3D(self, self.viewer, "Baugruppe")
        self._meas.start()

    def start_constraint(self, kind):
        m = getattr(self, "_meas", None)
        if m is not None and m.active():
            m.stop()
        if len(self.asm.comps) < 2:
            QMessageBox.information(self, APP, "Dafür werden mindestens zwei Komponenten gebraucht.")
            return
        self._assembled()
        self.pick = (kind, None)
        need = "Kreiskante" if kind == "Einfuegen" else "Fläche"
        self.statusBar().showMessage("%s: erste %s anklicken (Esc bricht ab)" % (kind.replace("ue", "ü"), need))
        self.b_cancel.show()
        self._arm()

    def _arm(self):
        # faces and edges are both accepted (Inventor): a cylinder face works for Einfuegen,
        # a circular edge works as axis for Passend
        self.viewer.start_pick_any(self._any_pick)

    def _any_pick(self, hit):
        kind = self.pick[0]
        typ, idx, pos = hit
        V = self.viewer
        try:
            if typ == "f":
                c = self.asm.comp(V.face_owner[idx])
                face = V.faces[idx]
                if kind == "Einfuegen":
                    edge = self._circle_edge_of(face, pos)
                    if edge is None:
                        raise A.AsmError("Einfuegen: Kreiskante oder Zylinderflaeche anklicken")
                    ref = self.asm.ref_from_edge(c, edge)
                else:
                    ref = self.asm.ref_from_face(c, face)
                V.show_selection([("f", idx, pos)])
            else:
                c = self.asm.comp(V.edge_owner[idx])
                edge = V.edge_list[idx][0]
                ref = self.asm.ref_from_edge(c, edge)
                if kind != "Einfuegen":
                    ref = dict(ref, kind="axis")     # circle edge = its axis (Passend achse-achse)
                V.show_selection([("e", idx, pos)])
        except Exception as e:
            self.statusBar().showMessage(self.ui(str(e)), 6000)
            return
        self._got(ref)

    @staticmethod
    def _circle_edge_of(face, pos):
        best = None
        for e in face.Edges():
            if e.geomType() != "CIRCLE":
                continue
            ce = e.Center()
            dd = (ce.x - pos[0]) ** 2 + (ce.y - pos[1]) ** 2 + (ce.z - pos[2]) ** 2
            if best is None or dd < best[0]:
                best = (dd, e)
        return best[1] if best else None

    def cancel_pick(self):
        self.pick = None
        self.viewer.stop_pick()
        self.viewer.show_selection([])
        self.b_cancel.hide()
        self.statusBar().clearMessage()

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Escape and self.pick:
            self.cancel_pick()
        else:
            super().keyPressEvent(ev)

    def _face_pick(self, idx, pos=None):
        try:
            owner = self.viewer.face_owner[idx]
            ref = self.asm.ref_from_face(self.asm.comp(owner), self.viewer.faces[idx])
        except Exception as e:
            self.statusBar().showMessage(self.ui(str(e)), 5000)
            self.viewer.start_pick(self._face_pick)
            return
        self._got(ref)

    def _edge_pick(self, i):
        try:
            owner = self.viewer.edge_owner[i]
            ref = self.asm.ref_from_edge(self.asm.comp(owner), self.viewer.edge_list[i][0])
        except Exception as e:
            self.statusBar().showMessage(self.ui(str(e)), 5000)
            return
        self.viewer.highlight_edges([i])
        self._got(ref)

    def _got(self, ref):
        kind, first = self.pick
        if first is None:
            self.pick = (kind, ref)
            self.sel = ref["c"]
            self.statusBar().showMessage("%s: erstes Element gewählt (blau) - jetzt das zweite Element an einem "
                                         "anderen Teil anklicken. Dieses Teil bewegt sich." % kind.replace("ue", "ü"))
            return
        if ref["c"] == first["c"]:
            self.statusBar().showMessage("Das zweite Element muss zu einem anderen Teil gehören.")
            return
        self.cancel_pick()
        val = 0.0
        if kind == "Winkel":
            val, ok = QInputDialog.getDouble(self, "Winkel", "Winkel [Grad]:", 90.0, 0, 180, 2)
            if not ok:
                return
        elif kind in ("Passend", "Fluchtend", "Einfuegen", "Tangential"):
            val, ok = QInputDialog.getDouble(self, kind.replace("ue", "ü"), "Abstand / Versatz [mm] (0 = anliegend):", 0.0, -1e5, 1e5, 2)
            if not ok:
                return
        self.snapshot()
        try:
            self.asm.add_constraint(kind, first, ref, val)
        except A.AsmError as e:
            self.undo_stack.pop()
            QMessageBox.warning(self, APP, self.ui(str(e)))
        self.sel = ref["c"]
        self.refresh()

    # ---- click and drag in 3D (Inventor: click selects, drag moves the part freely,
    #      Shift+drag rotates it; constrained parts follow their remaining freedom)
    def _owner(self, hit):
        if hit is None:
            return None
        typ, idx, _pos = hit
        try:
            return (self.viewer.face_owner if typ == "f" else self.viewer.edge_owner)[idx]
        except Exception:
            return None

    def _view_sel(self, hit, add=False):
        if self.pick:
            return
        cid = self._owner(hit)
        if add and cid is not None:                    # Ctrl / Shift + click: add to or take from the selection
            cur = set(self.selected_ids())
            if cid in cur and len(cur) > 1:
                cur.discard(cid)
                self.sels, self.sel = cur, next(iter(cur))
            else:
                cur.add(cid)
                self.sels, self.sel = cur, cid
            self.redraw(sel_only=True)
            self.statusBar().showMessage("%d Bauteil%s gewählt - Sichtbar blendet sie aus, Isolieren zeigt nur sie." %
                                         (len(self.sels), "" if len(self.sels) == 1 else "e"), 6000)
            return
        if add and cid is None:
            return                                     # Ctrl + click into empty space keeps the selection
        if cid != self.sel or len(self.sels) > 1:
            self.sel = cid
            self.sels = {cid} if cid is not None else set()
            self.redraw(sel_only=True)
        if cid is not None:
            c = self.asm.comp(cid)
            self.statusBar().showMessage("%s gewählt%s - ziehen = verschieben, Umschalt+ziehen = drehen, "
                                         "Doppelklick = bearbeiten" % (c["name"], " (fixiert)" if c.get("fixed") else ""), 6000)

    def _drag(self, phase, x, y, shift):
        V = self.viewer
        if phase == "start":
            hit = V.pick_at(x, y)
            cid = self._owner(hit)
            if cid is None:
                return False                      # empty space: orbit as usual
            if self.asm.explode > 0:
                self.statusBar().showMessage("Explosionsdarstellung aktiv - zum Bewegen den Regler Explosion nach links schieben.", 5000)
                return False
            c = self.asm.comp(cid)
            if c.get("pat"):
                self.statusBar().showMessage("%s gehört zu Muster %d - die Quelle bewegen oder das Muster auflösen." %
                                             (c["name"], c["pat"]), 5000)
                return False
            if c.get("fixed"):
                self.statusBar().showMessage("%s ist fixiert - zum Bewegen erst \"Fixieren\" lösen." % c["name"], 5000)
                return False
            try:
                shape = self.asm.shape_of(c)
            except Exception:
                return False
            bb = FAST.bbox_fast(shape)
            self._dg = {"c": c, "T0": A.mat(c["T"]), "p0": tuple(hit[2]), "x0": x, "y0": y, "rot": shift,
                        "cen": np.array([bb.center.x, bb.center.y, bb.center.z]), "D": None, "actor": None,
                        "shape": shape}
            return True
        dg = self._dg
        if dg is None:
            return False
        if phase == "move":
            if dg["actor"] is None:
                if abs(x - dg["x0"]) + abs(y - dg["y0"]) <= 4:
                    return True
                # first real movement: show the part as a separate actor, the rest without it
                self.sel = dg["c"]["id"]
                self._redraw_without(dg["c"]["id"])
                dg["actor"] = V.temp_actor(dg["shape"], (1.0, 0.62, 0.04))
            D = np.zeros((3, 4))
            if dg["rot"]:
                cam = V.ren.GetActiveCamera()
                up = np.array(cam.GetViewUp(), dtype=float)
                dop = np.array(cam.GetDirectionOfProjection(), dtype=float)
                right = np.cross(dop, up)
                R = A.rodrigues(up * math.radians(0.5 * (x - dg["x0"]))) @ \
                    A.rodrigues(right * math.radians(-0.5 * (y - dg["y0"])))
                D[:, :3] = R
                D[:, 3] = dg["cen"] - R @ dg["cen"]
            else:
                w = np.array(V.display_to_world(x, y, dg["p0"]))
                D[:, :3] = np.eye(3)
                D[:, 3] = w - np.array(dg["p0"])
            dg["D"] = D
            V.set_actor_T(dg["actor"], D)
            V.render()
            return True
        # end
        self._dg = None
        if dg["D"] is None:
            return True                            # only a click: selection is done by the viewer
        c, T0, D = dg["c"], dg["T0"], dg["D"]
        self.snapshot()
        B = np.zeros((3, 4))
        B[:, :3] = D[:, :3] @ T0[:, :3]
        B[:, 3] = D[:, :3] @ T0[:, 3] + D[:, 3]
        c["T"] = [float(v) for v in B.reshape(-1)]
        ok, dof = True, 0
        if self.asm.cons:
            # constraints win: first only this part moves back into its remaining freedom,
            # if that is not enough the parts connected to it follow
            ok, dof = self.asm.solve(lock=[k["id"] for k in self.asm.comps if k["id"] != c["id"]])
            if not ok:
                ok, dof = self.asm.solve()
            if not ok:
                c["T"] = [float(v) for v in T0.reshape(-1)]
                self.asm.solve()
                self.statusBar().showMessage("So nicht möglich - die Abhängigkeiten von %s erlauben diese Bewegung nicht."
                                             % c["name"], 6000)
        self.redraw()
        if ok:
            self._msg(True, dof)
        return True

    def _redraw_without(self, cid):
        parts = []
        for c, s, err in self.asm.parts():
            if s is None or not c.get("visible", True) or c["id"] == cid:
                continue
            parts.append((s, A.COLORS[c.get("color", 0) % len(A.COLORS)], c["id"]))
        self.viewer.set_shape(None, None, (), parts or None) if parts else self.viewer.set_shape(None)

    def _dbl(self, idx, pos=None):
        try:
            self.sel = self.viewer.face_owner[idx]
            self.edit_part()
        except Exception:
            pass

    # ---- checks and drawing
    def check_collision(self):
        self._assembled()
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            res = self.asm.interference()
        finally:
            QApplication.restoreOverrideCursor()
        if not res:
            QMessageBox.information(self, APP, "Keine Kollision gefunden.")
        else:
            QMessageBox.warning(self, APP, "Kollisionen:\n" + "\n".join("%s  <->  %s :  %s cm³" % (a, b, self.num(v / 1000, 2))
                                                                       for a, b, v in res))

    def flat_sel(self, run=True):
        """v7.2.0: flat pattern of the selected component - straight onto a drawing"""
        if self.sel is None:
            QMessageBox.information(self, "PA CAD", "Zuerst ein Bauteil anklicken.")
            return None
        c = self.asm.comp(self.sel)
        try:
            shape = self.asm.shape_of(c)
            info = self.asm.part(c["file"])
        except Exception as e:
            QMessageBox.warning(self, "Abwicklung", str(e))
            return None
        sols = shape.Solids()
        if not sols:
            QMessageBox.information(self, "Abwicklung", "Die Komponente hat keinen Volumenkörper.")
            return None
        return self.main.flat_of_body(max(sols, key=lambda x: x.Volume()), c["name"], str(info.get("material", "")).replace(" (angenommen)", ""),
                                      c["file"] if len(sols) == 1 else None, run)

    def analysis(self):
        """v7.0.0: analysis environment for this assembly"""
        import pacad_fea_ui as FEU
        import pacad_model as M
        bodies = FEU.bodies_of_assembly(self.asm)
        if not bodies:
            QMessageBox.information(self, "PA CAD", "Die Baugruppe enthält keine sichtbaren Körper.")
            return None

        def keep(d):
            self.asm.meta["analyse"] = d
        self.fea_win = FEU.AnalysisWindow(self, bodies, M.MATERIALS, M.DEFAULT_MATERIAL, self.asm.meta.get("benennung") or "Baugruppe",
                                          self.asm.meta.get("analyse"), keep)
        self.fea_win.show()
        return self.fea_win

    def drawing(self):
        sh = self.asm.compound()
        if sh is None:
            return

        class _Doc:
            pass
        d = _Doc()
        d.meta = dict(self.asm.meta)
        d.meta["werkstoff"] = "siehe Stückliste"
        d.drawing = self.asm.drawing
        mp = {"mass_kg": self.asm.mass()}
        dlg = DRU.DrawingDialog(self, sh, d, mp, self.num, self.main.dsettings(), self.bom_table(),
                                bom_edit=lambda par: self.edit_bom(par))
        dlg.state["bom"] = True
        dlg.cb_bom.setChecked(True)
        dlg.bom_points = self.bom_points()
        dlg.comp_names = [(c["id"], c["name"]) for c in self.asm.comps if c.get("visible", True)]
        cache = {}

        def hook(hidden):
            if hidden not in cache:
                keep = {}
                for c in self.asm.comps:
                    if c["id"] in hidden and c.get("visible", True):
                        keep[c["id"]] = True
                        c["visible"] = False
                try:
                    cache[hidden] = self.asm.compound()
                finally:
                    for c in self.asm.comps:
                        if c["id"] in keep:
                            c["visible"] = True
            return cache[hidden]
        DRU.DR.SHAPE_HOOK = hook
        ok = dlg.exec() == QDialog.Accepted
        if not dlg.isVisible():                  # (a test keeps the dialog open)
            DRU.DR.SHAPE_HOOK = None
        if ok:
            self.dirty = True
            self.update_title()
            self.asm.drawing = d.drawing
            self.asm.meta.update({k: d.meta[k] for k in ("benennung", "zeichnungsnr", "bemerkung")})
            self._fill()

    def bom_points(self):
        """one model point per parts list row (centre of the first visible part) - for automatic balloons"""
        out, seen = [], set()
        for c in self.asm.comps:
            if c.get("bom") == "ref":
                continue
            key = c["file"] + ("|M" if c.get("mirror") else "")
            if key in seen or not c.get("visible", True):
                continue
            try:
                info = self.asm.part(c["file"])
                bb = FAST.bbox_fast(self.asm.shape_of(c))
            except Exception:
                continue
            seen.add(key)
            out.append({"file": os.path.basename(c["file"]),
                        "name": (info["name"] or c["name"].rsplit(":", 1)[0]) + (" (gespiegelt)" if c.get("mirror") else ""),
                        "p": ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)})
        return out

    # ---- Stueckliste
    def bom_table(self):
        return BOM.drawing_table(self.asm.bom(), self.asm.meta.get("bom_edit"), "asm", self.num)

    def _bom_info(self):
        m = self.asm.meta
        out = [("Benennung", m.get("benennung", "")), ("Zeichnungsnr.", m.get("zeichnungsnr", ""))]
        if self.asm.path:
            out.append(("Datei", os.path.basename(self.asm.path)))
        out.append(("Projekt", PJ.PRJ.name()))
        out.append(("Masse gesamt", "%s kg" % self.num(self.asm.mass(), 2)))
        return [x for x in out if x[1]]

    def _bom_folder(self):
        return os.path.dirname(self.asm.path) if self.asm.path else ""

    def _bom_title(self):
        return ("Stückliste %s" % (self.asm.meta.get("zeichnungsnr") or self.asm.meta.get("benennung") or "")).strip()

    def edit_bom(self, parent=None):
        dlg = BOM.BomEditor(parent or self, self.asm.bom(), self.asm.meta.get("bom_edit"), "asm", self._bom_title(),
                            self._bom_info(), self.num, self._bom_folder())
        if dlg.exec() != QDialog.Accepted:
            return None
        self.asm.meta["bom_edit"] = dlg.result()
        self.dirty = True
        self.update_title()
        self._fill()
        return self.bom_table()

    def export_bom(self, fmt):
        BOM.export_bom(self, fmt, self.asm.bom(), self.asm.meta.get("bom_edit"), "asm", self._bom_title(),
                       self._bom_info(), self.num, self._bom_folder())

    def closeEvent(self, ev):
        if not self.maybe_save():
            ev.ignore()
            return
        # Closing finalizes the VTK render window (QVTKRenderWindowInteractor.closeEvent) - it can
        # never be shown again (crash on the 2nd assembly). So the window is thrown away and the
        # main window builds a fresh one next time.
        m = getattr(self, "_meas", None)
        if m is not None:
            try:
                m.stop()
            except Exception:
                pass
        self._closing = True
        if getattr(self.main, "asm_win", None) is self:
            self.main.asm_win = None
        try:
            self.viewer.stop_pick()
        except Exception:
            pass
        super().closeEvent(ev)
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.deleteLater()
