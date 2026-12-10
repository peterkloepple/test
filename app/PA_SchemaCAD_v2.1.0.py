# -*- coding: utf-8 -*-
# PA SchemaCAD - PA_SchemaCAD_v2.1.0.py
# Version : 2.1.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : ONE program from PA CAD and PA Schematic. Both run complete in one window:
#             Konstruktion  - everything of PA CAD (part, assembly, sketch, drawing, DWG, analysis, ...)
#             Schaltplan    - everything of PA Schematic (block diagram, rack, electrical plan, Q-SYS, lists, ...)
#           One start picture, one licence (PY-SCHEMACAD), one project choice, one update, one setup.
#           Connected: a plan becomes a drawing with one click (all sheets and racks, single elements, measurable),
#           a drawing / ground plan goes into the plan as a picture, files open in the right workspace,
#           the project folder holds both.
#           The Schematic part (schematic\PA_Schematic_vX.Y.Z.py) can be renewed on its own: Schaltplan > Hilfe >
#           Update with a PA-Schematic update file (*.psupdate) or program file - the newest one is used.
#           v1.0.0: first version (PA CAD 7.6.0 + PA Schematic core)
#           v1.1.0: Schaltplan-Teil = PA Schematic 4.16.2 (newest, complete: Stardraw, JSON/EasySchematic, Media Flow,
#                   Elektroplan, Einstellungen ...); library dock 'Bibliothek' in the Konstruktion area like in PA Schematic
#                   (same device library + CAD library: Normprofile, Werkstoffe, AV-Stempel, own parts)
#           v1.1.1: bug check: closing asks both parts first (Cancel in the plan left a closed Konstruktion behind),
#                   favourites follow renamed/deleted parts, AV-Stempel from the library sets the tool correctly,
#                   DWG import: layer of old POLYLINE without layer, licence hint names the right menu
#           v2.0.0: real Windows program - the setup installs PA_SchemaCAD.exe with everything inside,
#                   no Python and no other software needed on the PC; project lists with the group
#                   "Media Flow-Projekte" (schemacad_mf.py): open a Media Flow project and work in it
#           v2.0.1: crash protection: after a crash (and after a normal end, if wanted) the program asks whether to
#                   continue at the same place, with the unsaved changes (schemacad_session.py); window layouts are
#                   restored with a crash marker (Konstruktion) and the Schaltplan part keeps its own layout in
#                   PA SchemaCAD (no longer the one of the single PA Schematic); native crashes go to absturz.log
#           v2.0.2: code signing: PA_SchemaCAD.exe, setup and uninstaller can carry a valid signature (Entwicklung\
#                   PA_Signieren), the product key survives the signature, own PyInstaller bootloader
#                   (fewer false alarms of virus scanners such as Panda)
#           v2.1.0: Schaltplan part = PA Schematic 4.16.10 (PDF import, Feedback ...); printing (schemacad_print.py):
#                   Datei > Drucken, print window with everything of the project, drawings (also from PDF) print
#                   from their window, every export can be printed; Feedback button everywhere
#                   (schemacad_feedback.py): bar on top, every larger window, Strg+F12
# Start   : PA_SchemaCAD.exe [file]   (development: python PA_SchemaCAD_Start.py [file])
import os
import re
import sys
import glob
import json
import shutil
import zipfile
import tempfile
import importlib.util

VERSION = "2.1.0"
APP = "PA SchemaCAD"
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("PA_CAD_VERSION", VERSION)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_pl = os.path.join(HERE, "pylib")                  # pdf reader, openpyxl, pypdf
if os.path.isdir(_pl) and _pl not in sys.path:
    sys.path.append(_pl)

from PySide6.QtCore import Qt, QTimer, QRectF, QSettings
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont, QIcon, QAction, QKeySequence
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                               QSplashScreen, QMessageBox, QFileDialog, QDialog, QFrame, QSizePolicy)

SCHEM_EXT = (".paschem", ".s07", ".s01", ".s05", ".sdp", ".pabib")
SCHEM_UPD = (".psupdate",)
_SPLASH = None


# ------------------------------------------------------------------ start picture
def start_pixmap():
    pm = QPixmap(520, 240)
    pm.fill(QColor("#1b202b"))
    qp = QPainter(pm)
    qp.setRenderHint(QPainter.Antialiasing)
    qp.fillRect(0, 0, 520, 6, QColor("#0a84ff"))
    f0 = QFont("Segoe UI", 15)
    f0.setBold(True)
    f0.setLetterSpacing(QFont.AbsoluteSpacing, 1.5)
    qp.setFont(f0)
    qp.setPen(QColor("#0a84ff"))
    qp.drawText(30, 50, "Pfeiffer Audio")
    qp.setPen(QColor("#2c3444"))
    qp.drawLine(30, 64, 490, 64)
    f = QFont("Segoe UI", 28)
    f.setBold(True)
    qp.setFont(f)
    qp.setPen(QColor("#ffffff"))
    qp.drawText(28, 118, "PA SchemaCAD")
    f2 = QFont("Segoe UI", 10)
    qp.setFont(f2)
    qp.setPen(QColor("#9aa4b5"))
    qp.drawText(30, 146, "3D-Konstruktion, Zeichnung, Blockschaltbild, Rack, Elektroplan, Q-SYS")
    qp.setPen(QColor("#6cb6ff"))
    qp.drawText(30, 176, "wird gestartet ...")
    qp.setPen(QColor("#5b6578"))
    qp.setFont(QFont("Segoe UI", 8))
    qp.drawText(30, 204, "© 2026 T. Pfeiffer · Alle Rechte vorbehalten")
    qp.setPen(QColor("#ff9f0a"))
    qp.drawText(30, 222, "Lizenzpflichtige Software · Nutzung nur mit Lizenz von T. Pfeiffer")
    qp.setFont(f2)
    qp.setPen(QColor("#5b6578"))
    qp.drawText(QRectF(340, 196, 150, 20), Qt.AlignRight | Qt.AlignVCenter, "Version %s" % VERSION)
    qp.end()
    return pm


# ------------------------------------------------------------------ the Schematic part
def data_dir():
    import pacad_update as U
    return os.path.dirname(U.home_dir())             # Dokumente\PA SchemaCAD


def kern_dir():
    d = os.path.join(data_dir(), "Schematic-Kern")
    os.makedirs(d, exist_ok=True)
    return d


def _vt(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def kern_files():
    """all PA Schematic program files that can be the Schematic part: delivered + loaded later -> [(version, path)]"""
    out = []
    for d in (os.path.join(HERE, "schematic"), kern_dir()):
        for p in glob.glob(os.path.join(d, "PA_Schematic_v*.py")):
            m = re.search(r"PA_Schematic_v(\d+(?:\.\d+)+)\.py$", p)
            if m:
                out.append((m.group(1), p))
    out.sort(key=lambda x: _vt(x[0]))
    return out


def kern_import(path, parent=None):
    """a PA Schematic update file (*.psupdate, ZIP) or program file -> Schematic part of PA SchemaCAD. -> version or raises"""
    dst = kern_dir()
    if path.lower().endswith(".py"):
        m = re.search(r"PA_Schematic_v(\d+(?:\.\d+)+)\.py$", os.path.basename(path))
        if not m:
            raise ValueError("Das ist keine Programmdatei von PA Schematic (PA_Schematic_vX.Y.Z.py).")
        shutil.copy2(path, os.path.join(dst, os.path.basename(path)))
        return m.group(1)
    if not zipfile.is_zipfile(path):
        raise ValueError("Weder Update-Datei (ZIP) noch Programmdatei von PA Schematic.")
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if re.search(r"(^|/)PA_Schematic_v\d+(\.\d+)+\.py$", n)]
        if not names:
            raise ValueError("In der Datei steht kein PA_Schematic_vX.Y.Z.py.")
        n = max(names, key=lambda n: _vt(re.search(r"v(\d+(?:\.\d+)+)\.py$", n).group(1)))
        ver = re.search(r"v(\d+(?:\.\d+)+)\.py$", n).group(1)
        with open(os.path.join(dst, "PA_Schematic_v%s.py" % ver), "wb") as f:
            f.write(z.read(n))
        for extra in z.namelist():                        # folders the part needs (Q-SYS templates, examples)
            if re.match(r"(^|.*/)vorlagen_qsys/[^/]+\.qsys$", extra):
                os.makedirs(os.path.join(dst, "vorlagen_qsys"), exist_ok=True)
                with open(os.path.join(dst, "vorlagen_qsys", os.path.basename(extra)), "wb") as f:
                    f.write(z.read(extra))
    return ver


def load_schematic():
    """import the newest Schematic part as module 'paschem' -> (module, version, path)"""
    errs = []
    for ver, path in reversed(kern_files()):
        try:
            d = os.path.dirname(path)
            if d not in sys.path:
                sys.path.insert(0, d)
            spec = importlib.util.spec_from_file_location("paschem", path)
            mod = importlib.util.module_from_spec(spec)
            sys.modules["paschem"] = mod
            argv = sys.argv
            sys.argv = [path]
            try:
                spec.loader.exec_module(mod)
            finally:
                sys.argv = argv
            return mod, ver, path
        except Exception as e:                            # a broken newer part: take the one before
            errs.append("%s: %s" % (ver, e))
            sys.modules.pop("paschem", None)
    raise RuntimeError("Der Schaltplan-Teil ließ sich nicht laden:\n" + "\n".join(errs))


class KernUpdate(QDialog):
    """replaces the update window of PA Schematic inside PA SchemaCAD: renews the Schematic part"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Schaltplan-Teil aktualisieren - %s" % APP)

    def exec(self):
        path, _ = QFileDialog.getOpenFileName(self.parent(), "PA-Schematic-Update für PA SchemaCAD",
                                              os.path.join(os.path.expanduser("~"), "Downloads"),
                                              "PA Schematic (*.psupdate *.py *.zip);;Alle Dateien (*)")
        if path:
            self.install(path)
        return 0

    def install(self, path):
        try:
            ver = kern_import(path)
        except Exception as e:
            QMessageBox.warning(self.parent(), APP, "Der Schaltplan-Teil wurde nicht erneuert:\n%s" % e)
            return False
        QMessageBox.information(self.parent(), APP, "PA Schematic %s ist jetzt der Schaltplan-Teil von PA SchemaCAD.\n\n"
                                "Er gilt ab dem nächsten Start. Die bisherigen Fassungen bleiben erhalten - startet die neue "
                                "nicht, nimmt PA SchemaCAD automatisch die vorige." % ver)
        return True


class _SchSettings(QSettings):
    """settings of the Schaltplan part: everything shared with PA Schematic (Media Flow, library, options),
    but the window layout of its own - the layout of the single PA Schematic (a window of its own) does not fit
    into PA SchemaCAD, and Qt aborts hard on Windows when a layout does not fit (2.0.1)"""
    PRE = ("layout/", "layouts/", "geometry", "state", "windowState")

    def _k(self, key):
        key = str(key)
        return "schemacad_" + key if key.startswith(self.PRE) else key

    def value(self, key, *a, **k):
        return super().value(self._k(key), *a, **k)

    def setValue(self, key, val):
        return super().setValue(self._k(key), val)

    def remove(self, key):
        return super().remove(self._k(key))

    def contains(self, key):
        return super().contains(self._k(key))


def prepare_schematic(M):
    """PA Schematic inside PA SchemaCAD: one update, one licence, one start picture"""
    M.QSettings = _SchSettings
    M.UpdateDialog = KernUpdate
    M.Main.manual = lambda self: open_handbook(self)
    for n in ("upd_appdir",):
        if hasattr(M, n):
            setattr(M, n, lambda *a, **k: "")
    for n in dir(M):                                  # licence of the Schematic part: PA SchemaCAD checks its own key
        low = n.lower()
        if any(k in low for k in ("lizenz", "license", "licence")) and callable(getattr(M, n)) and not isinstance(getattr(M, n), type):
            if any(k in low for k in ("ok", "valid", "gate", "check", "pruef")):
                setattr(M, n, lambda *a, **k: True)
    # PA Schematic 4.9 and newer: lic_* functions - the key of PA SchemaCAD (PY-SCHEMACAD) counts for both parts
    for n, f in (("lic_gate", lambda *a, **k: True), ("lic_valid", lambda *a, **k: True), ("lic_recheck", lambda *a, **k: True),
                 ("lic_armed", lambda *a, **k: True), ("lic_warn", lambda *a, **k: False), ("lic_watch", lambda *a, **k: None),
                 ("lic_text", lambda *a, **k: "Lizenz über PA SchemaCAD (Konstruktion > Hilfe > Lizenzschlüssel)")):
        if hasattr(M, n):
            setattr(M, n, f)
    if hasattr(M, "lic_dialog"):
        def _lic_dialog(parent=None, must=False):
            QMessageBox.information(parent, APP, "Der Schaltplan-Teil läuft mit der Lizenz von PA SchemaCAD.\n"
                                    "Lizenzschlüssel: Konstruktion > Hilfe > Lizenzschlüssel.")
            return True
        M.lic_dialog = _lic_dialog


def open_handbook(parent=None):
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtCore import QUrl
    bases = [HERE, os.path.dirname(os.environ.get("PA_CAD_STARTER_PFAD", "") or HERE)]
    for b in bases:
        for p in [os.path.join(b, "PA_SchemaCAD_Handbuch.pdf")] + sorted(glob.glob(os.path.join(b, "PA_SchemaCAD_v*_Handbuch.pdf")), reverse=True):
            if os.path.isfile(p):
                QDesktopServices.openUrl(QUrl.fromLocalFile(p))
                return
    QMessageBox.information(parent, APP, "Handbuch nicht gefunden (PA_SchemaCAD_Handbuch.pdf neben dem Programm).")


# ------------------------------------------------------------------ the window
class WorkspaceButton(QPushButton):
    def __init__(self, text, tip):
        super().__init__(text)
        self.setCheckable(True)
        self.setToolTip(tip)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(30)


class SchemaCAD(QMainWindow):
    """the one window: switch bar on top, PA CAD and PA Schematic below (each complete with its menus and tool bars)"""

    def __init__(self, cad_mod, schem_mod, kern_ver):
        super().__init__()
        self.C, self.S, self.kern_ver = cad_mod, schem_mod, kern_ver
        self.setWindowTitle(APP)
        self.mode = None
        root = QWidget()
        lay = QVBoxLayout(root)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self.bar = QFrame()
        self.bar.setObjectName("scbar")
        hb = QHBoxLayout(self.bar)
        hb.setContentsMargins(10, 4, 10, 4)
        hb.setSpacing(6)
        self.logo = QLabel("<b>PA SchemaCAD</b>")
        hb.addWidget(self.logo)
        hb.addSpacing(14)
        self.b_cad = WorkspaceButton("Konstruktion", "Bauteil, Baugruppe, Skizze, Zeichnung, DWG, Analyse - alles aus PA CAD  (Strg+1)")
        self.b_sch = WorkspaceButton("Schaltplan", "Blockschaltbild, Rack, Elektroplan, Q-SYS, Listen, Dokumentation - alles aus PA Schematic  (Strg+2)")
        self.b_cad.clicked.connect(lambda: self.show_mode("cad"))
        self.b_sch.clicked.connect(lambda: self.show_mode("sch"))
        hb.addWidget(self.b_cad)
        hb.addWidget(self.b_sch)
        hb.addSpacing(14)
        self.b_p2z = QPushButton("Plan als Zeichnung")
        self.b_p2z.setToolTip("Den Plan aus dem Schaltplan (alle Blätter und Racks) als Zeichnung in die Konstruktion: jedes Gerät, jede "
                              "Leitung, jeder Text einzeln - ändern, messen, mit Maßen ergänzen")
        self.b_p2z.clicked.connect(self.plan_to_drawing)
        self.b_z2p = QPushButton("Zeichnung in den Plan")
        self.b_z2p.setToolTip("Eine Zeichnung, einen Grundriss (DWG, DXF, PDF, PA-CAD-Zeichnung) oder die aktuelle 3D-Ansicht als Bild "
                              "in den Schaltplan legen - z. B. als Grundriss unter die Geräte")
        self.b_z2p.clicked.connect(self.drawing_to_plan)
        hb.addWidget(self.b_p2z)
        hb.addWidget(self.b_z2p)
        hb.addStretch(1)
        self.l_prj = QLabel("")
        hb.addWidget(self.l_prj)
        lay.addWidget(self.bar)
        self.stack = QStackedWidget()
        lay.addWidget(self.stack, 1)
        self.setCentralWidget(root)
        # the two programs, complete
        self.cad = cad_mod.MainWindow()
        self.cad.setWindowFlags(Qt.Widget)
        self.sch = schem_mod.Main()
        self.sch.setWindowFlags(Qt.Widget)
        self.stack.addWidget(self.cad)
        self.stack.addWidget(self.sch)
        self.cad.windowTitleChanged.connect(lambda *_: self._title())
        self.sch.windowTitleChanged.connect(lambda *_: self._title())
        for key, m in (("Ctrl+1", "cad"), ("Ctrl+2", "sch")):
            a = QAction(self)
            a.setShortcut(QKeySequence(key))
            a.setShortcutContext(Qt.ApplicationShortcut)
            a.triggered.connect(lambda _=False, m=m: self.show_mode(m))
            self.addAction(a)
        self.setAcceptDrops(True)
        self.lib = None
        self.show_mode("cad")
        import schemacad_lib as LIB                   # v1.1.0: library like in PA Schematic
        self.lib = LIB.install(self)
        self.lib.take_panel()
        import schemacad_mf as MFP                    # v2.0.0: Media Flow-Projekte in the project lists
        self.mfp = MFP.install(self)
        import schemacad_session as SES               # v2.0.1: continue at the same place after a crash
        self.session = SES.Session(self)
        try:
            import schemacad_print as SPR             # v2.1.0: Drucken (Datei menus, project view, drawing, every export)
            self.printing = SPR.install(self)
        except Exception as e:
            self.printing = None
            print("Drucken:", e)
        try:
            import schemacad_feedback as FBK          # v2.1.0: Feedback button everywhere
            self.feedback = FBK.install(self)
        except Exception as e:
            self.feedback = None
            print("Feedback:", e)
        self.resize(1500, 950)

    # ---- workspaces
    def _theme(self):
        app = QApplication.instance()
        try:
            if self.mode == "sch":
                self.sch.apply_theme()                    # PA Schematic sets its own colours and styles
            else:
                self.C.INV.apply_theme(app)
                self.C.SKU.apply_theme()
                self.C.DRU.apply_theme()
        except Exception as e:
            print("Farben:", e)
        dark = True
        self.bar.setStyleSheet("#scbar{background:%s;border-bottom:1px solid #0a84ff;} QLabel{color:#e8ecf3;font-size:13px;}"
                               "QPushButton{background:#2a3140;color:#e8ecf3;border:1px solid #3a4356;border-radius:6px;padding:4px 14px;"
                               "font-size:13px;} QPushButton:checked{background:#0a84ff;border-color:#0a84ff;color:white;font-weight:bold;}"
                               "QPushButton:hover{border-color:#0a84ff;}" % ("#151a23" if dark else "#e9edf3"))

    def show_mode(self, m):
        if m == self.mode:
            return
        self.mode = m
        if getattr(self, "session", None) is not None:
            QTimer.singleShot(500, self.session.save)
        if self.lib is not None:                      # the library panel of the Schematic part goes along
            self.lib.take_panel() if m == "cad" else self.lib.give_back()
            if m == "cad":
                self.lib.cadlib.fill()
        self.b_cad.setChecked(m == "cad")
        self.b_sch.setChecked(m == "sch")
        self.stack.setCurrentWidget(self.cad if m == "cad" else self.sch)
        self._theme()
        self._title()

    def _title(self):
        w = self.cad if self.mode == "cad" else self.sch
        t = w.windowTitle() or ""
        t = re.sub(r"^\s*(PA SchemaCAD|PA CAD|PA Schematic)( v?\d+(\.\d+)*)?\s*(-\s*)?", "", t).strip()
        t = re.sub(r"\s*-\s*(PA SchemaCAD|PA CAD|PA Schematic)( v?\d+(\.\d+)*)?\s*$", "", t).strip()
        self.setWindowTitle("%s %s - %s%s" % (APP, VERSION, "Konstruktion" if self.mode == "cad" else "Schaltplan", (" - " + t) if t else ""))
        try:
            self.l_prj.setText("Projekt: <b>%s</b> &nbsp; Schaltplan-Teil: PA Schematic %s" % (self.C.PRJ.name(), self.kern_ver))
        except Exception:
            pass

    # ---- files: the right workspace
    def open_any(self, path):
        e = os.path.splitext(path)[1].lower()
        if e in SCHEM_UPD:
            return KernUpdate(self).install(path)
        if e == ".pscupdate":
            return self.C.UPD.make_dialog(self.cad).install(path)
        if e in SCHEM_EXT or (e == ".json" and self._is_plan_json(path)):
            self.show_mode("sch")
            if e == ".json":
                self.sch.json_import(path, "open") if "mode" in self.sch.json_import.__code__.co_varnames else self.sch.json_import(path)
            elif e in (".s07", ".s01", ".s05", ".sdp"):
                fn = getattr(self.sch, "sd_import", None) or next((getattr(self.sch, n) for n in dir(self.sch)
                                                                   if "stardraw" in n.lower() and "import" in n.lower()
                                                                   and callable(getattr(self.sch, n))), None)
                if fn is None:
                    QMessageBox.information(self, APP, "Stardraw liest der Schaltplan-Teil ab PA Schematic 4.7. Den Schaltplan-Teil "
                                            "über Schaltplan > Hilfe > Update erneuern.")
                    return
                fn(path)
            elif e == ".pabib":
                fn = next((getattr(self.sch, n) for n in ("lib_restore", "lib_import", "bib_import") if hasattr(self.sch, n)), None)
                fn(path) if fn else self.sch.file_open(path)
            else:
                self.sch.file_open(path)
            return
        self.show_mode("cad")
        self.cad.open_path(path)

    def _is_plan_json(self, path):
        try:
            import pacad_schematic as SCH
            return SCH.is_schematic_json(path)
        except Exception:
            return False

    def dragEnterEvent(self, ev):
        if ev.mimeData().hasUrls():
            ev.acceptProposedAction()

    def dropEvent(self, ev):
        for u in ev.mimeData().urls():
            p = u.toLocalFile()
            if p and os.path.isfile(p):
                QTimer.singleShot(0, lambda p=p: self.open_any(p))
                break
        ev.acceptProposedAction()

    # ---- connections between the two
    def plan_to_drawing(self):
        """the plan of the Schematic part -> drawing in single elements (all sheets and racks)"""
        if not getattr(self.sch, "sheets", None):
            QMessageBox.information(self, APP, "Im Schaltplan ist noch kein Plan offen.")
            return
        tmp = os.path.join(tempfile.gettempdir(), "PA_SchemaCAD_Plan.pdf")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.sch.export_pdf(tmp, lists=False)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, APP, "Der Plan ließ sich nicht ausgeben:\n%s" % e)
            return
        QApplication.restoreOverrideCursor()
        name = os.path.splitext(os.path.basename(self.sch.path))[0] if getattr(self.sch, "path", None) else "Plan"
        self.show_mode("cad")
        d = self.cad.new_drawing(run=False)
        if d is None:
            return
        n = d.open_pdf_vector(tmp)
        try:
            d.tb["benennung"].setText(name)
        except Exception:
            pass
        d.hint("Plan '%s' aus dem Schaltplan: %d Blätter in einzelnen Elementen - ändern, messen, mit Maßen ergänzen." % (name, n))
        d.exec()

    def drawing_to_plan(self):
        """a drawing / ground plan (or the current 3D view) as a picture into the plan"""
        path, _ = QFileDialog.getOpenFileName(self, "Zeichnung oder Grundriss in den Plan", self.C.PRJ.active().ws(),
                                              "Zeichnungen (*.pacadzng *.dwg *.dxf *.pdf *.png *.jpg);;Alle Dateien (*)")
        png = None
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            if path:
                png = self._to_png(path)
            elif self.mode == "cad":
                png = os.path.join(tempfile.gettempdir(), "PA_SchemaCAD_Ansicht.png")
                try:
                    import schemacad_print as SPR
                    SPR.view_image(self.cad.viewer).save(png)
                except Exception:
                    self.cad.viewer.grab().save(png)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, APP, "Die Zeichnung ließ sich nicht umwandeln:\n%s" % e)
            return
        QApplication.restoreOverrideCursor()
        if not png:
            return
        self.show_mode("sch")
        self.sch.add_image(png)                           # picture on the plan (under everything else, like a ground plan)
        self.sch.statusBar().showMessage("Zeichnung als Bild im Plan - verschieben, Größe ändern, nach hinten legen (Grundriss).", 9000)

    def _to_png(self, path):
        """drawing file -> PNG (first sheet / page)"""
        e = os.path.splitext(path)[1].lower()
        out = os.path.join(tempfile.gettempdir(), "PA_SchemaCAD_%s.png" % re.sub(r"\W+", "_", os.path.splitext(os.path.basename(path))[0]))
        if e in (".png", ".jpg", ".jpeg", ".bmp"):
            return path
        DR = self.C.DR
        if e == ".pdf":
            import pacad_io as IO
            return IO.pdf_pages(path, 200, [0])[0][0]
        if e == self.C.DRU.ZNG_EXT:
            zd = self.C.DRU.DrawingDoc.load(path)
            d = self.C.DRU.DrawingDialog(self.cad, None, zd, None, self.C.P.num if hasattr(self.C, "P") else None, self.cad.dsettings(), [])
            sheet = d.canvas.sheet
            d.reject()
        else:
            g_state = DR.new_state()
            g_state["fmt"] = "A3"
            DR.tb_cfg(g_state)["mode"] = "none"
            d = self.C.DRU.DrawingDialog(self.cad, None, None, None, None, self.cad.dsettings(), [])
            d.insert_plan(path)
            sheet = d.canvas.sheet
            d.reject()
        pdf = out[:-4] + ".pdf"
        DR.export_pdf(sheet, pdf)
        import pacad_io as IO
        return IO.pdf_pages(pdf, 200, [0])[0][0]

    # ---- close: both may ask to save
    def closeEvent(self, ev):
        # v1.1.1: first ask BOTH parts (unsaved part / plan), only then close them - a 'Cancel' in the second part
        # no longer leaves a closed first part behind
        cad, sch = self.cad, self.sch
        aw = getattr(cad, "asm_win", None)
        try:
            if aw is not None and aw.isVisible() and not aw.close():
                ev.ignore()
                return
        except RuntimeError:
            pass
        if getattr(cad, "dirty", False):
            self.show_mode("cad")
        if not cad.maybe_save():
            ev.ignore()
            return
        try:
            sch_mod = sch.modified()
        except Exception:
            sch_mod = False
        if sch_mod:
            self.show_mode("sch")
        if not sch.ask_save():
            ev.ignore()
            return
        if self.lib is not None:
            self.lib.give_back()                      # the Schematic part saves its layout with its own library
        sch.ask_save = lambda: True                   # already answered above
        cad.close()
        sch.close()
        if getattr(self, "session", None) is not None:
            self.session.end()
        try:
            cad.settings.setValue("schemacad/geo", self.saveGeometry())
        except Exception:
            pass
        super().closeEvent(ev)


def main():
    global _SPLASH
    print("INIT %s v%s gestartet" % (APP, VERSION))
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(APP)
    auto = os.environ.get("PA_CAD_AUTOQUIT", "").isdigit()
    if not auto:
        _SPLASH = QSplashScreen(start_pixmap(), Qt.WindowStaysOnTopHint)
        _SPLASH.show()
        app.processEvents()
    for ico in (os.path.join(HERE, "PA_SchemaCAD.ico"), os.path.join(os.path.dirname(os.environ.get("PA_CAD_STARTER_PFAD", "") or HERE), "PA_SchemaCAD.ico")):
        if os.path.isfile(ico):
            app.setWindowIcon(QIcon(ico))
            break
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PfeifferAudio.PASchemaCAD")
    except Exception:
        pass
    import pacad_main as C                            # all of PA CAD
    C.APP, C.VERSION = APP, VERSION
    C._SPLASH = _SPLASH
    try:
        from PySide6.QtCore import QTranslator, QLibraryInfo, QLocale
        tr = QTranslator(app)
        if tr.load(QLocale("de_DE"), "qtbase", "_", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
            app.installTranslator(tr)
    except Exception:
        pass
    C.INV.apply_theme(app)
    C.SKU.apply_theme()
    C.DRU.apply_theme()
    C.BOM.install_global(app)
    print(C.LIZ.COPYRIGHT + " Nutzung nur mit Lizenz von T. Pfeiffer.")
    C.LIZ.write_text(HERE)
    if not C.LIZ.accepted() and not auto:
        if _SPLASH is not None:
            _SPLASH.hide()
        if not C.LIZ.dialog(None, ask=True):
            sys.exit(0)
        if _SPLASH is not None:
            _SPLASH.show()
            app.processEvents()
    if not C.KEY.gate(_SPLASH):                       # licence key PY-SCHEMACAD
        sys.exit(0)
    S, kver, kpath = load_schematic()                 # all of PA Schematic
    prepare_schematic(S)
    os.environ["PA_SCHEMATIC_DIR"] = os.path.dirname(kpath)     # PDF bridge of the drawing uses the same part
    w = SchemaCAD(C, S, kver)
    w.show()
    try:
        g = w.cad.settings.value("schemacad/geo")
        if g:
            w.restoreGeometry(g)
    except Exception:
        pass
    try:
        C.INV.install_ui_zoom(app, lambda m_: w.cad.statusBar().showMessage(m_, 4000))
    except Exception:
        pass
    C.KEY.watch(w.cad, w.cad._key_status)
    w.cad.viewer.start()
    if _SPLASH is not None:
        _SPLASH.finish(w)
    QTimer.singleShot(3000, C.UPD.mark_ok)
    for t, fn in ((5000, "mf_auto"), (9000, "care_daily")):          # Media Flow and library care of the Schematic part
        if hasattr(w.sch, fn):
            QTimer.singleShot(t, getattr(w.sch, fn))
    with_file = len(sys.argv) > 1 and os.path.isfile(sys.argv[1])

    def ask_project():
        try:
            resumed = False
            if not with_file and not auto:
                resumed = w.session.ask()             # 2.0.1: continue at the same place?
            else:
                w.session.ready = True
            if not resumed and not with_file and not auto and C.PRJ.ask_at_start():
                if C.PJ.StartProjectDialog(w.cad).exec() == QDialog.Accepted:
                    w.cad.statusBar().showMessage("Projekt: %s" % C.PRJ.name(), 8000)
                w.cad.update_title()
                w.cad.pbrowser.refresh()
            try:                                          # plans of the Schematic part go into the project, too
                d = os.path.join(C.PRJ.active().ws(), "Schaltpläne")
                os.makedirs(d, exist_ok=True)
                w.sch.set.setValue("dir", d)
            except Exception:
                pass
            w._title()
        except Exception as e:
            print("Projektauswahl:", e)
        QTimer.singleShot(1200, lambda: C.UPD.startup_check(w.cad))
    QTimer.singleShot(250, ask_project)
    if auto:
        QTimer.singleShot(int(os.environ["PA_CAD_AUTOQUIT"]), lambda: (w.cad.mark_dirty(False), app.quit()))
    d = C.M.Document()
    d.params = []
    w.cad._set_doc(d)
    if with_file:
        QTimer.singleShot(300, lambda: w.open_any(sys.argv[1]))
    rc = app.exec()
    # 2.0.1: everything is saved now (closeEvent) - end the process without unloading Qt / VTK / OpenCascade one by
    # one: their DLLs can fault while being unloaded at the very end, which Windows reports as a crash
    try:
        QSettings("PA_SchemaCAD", "Sitzung").sync()
        w.cad.settings.sync()
        w.sch.set.sync()
    except Exception:
        pass
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass
    if os.name == "nt" and not os.environ.get("PA_SC_NORMAL_EXIT"):
        try:
            import ctypes
            ctypes.windll.kernel32.TerminateProcess(ctypes.windll.kernel32.GetCurrentProcess(), int(rc) & 0xFFFFFFFF)
        except Exception:
            pass
    sys.exit(rc)


if __name__ == "__main__":
    main()
