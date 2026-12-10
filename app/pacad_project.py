# -*- coding: utf-8 -*-
# PA CAD - pacad_project.py  v5.5.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Projekte wie Inventor (*.ipj): Projektdatei *.pacadprj (JSON),
#           Arbeitsbereich, Bibliotheken, haeufig verwendete Unterordner,
#           explizit zugeordnete Dateien (Bauteile, Baugruppen, Zeichnungen,
#           Skizzen), aktives Projekt, Projekte-Dialog, Projekt-Browser,
#           Projekt packen (Pack and Go als ZIP).
#           v5.5.0: Projektauswahl beim Programmstart (StartProjectDialog)

import os
import json
import time
import zipfile
import datetime

from PySide6.QtCore import Qt, QSettings, QUrl
from PySide6.QtGui import QDesktopServices, QColor, QBrush, QFont
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
                               QPushButton, QLabel, QLineEdit, QFileDialog, QMessageBox, QFormLayout,
                               QDialogButtonBox, QWidget, QMenu, QInputDialog, QComboBox, QHeaderView,
                               QToolButton, QAbstractItemView, QCheckBox)

EXT = ".pacadprj"
FORMAT = "PA-CAD-Projekt"

# categories like the Inventor project/file view
CATS = [("teil", "Bauteile"), ("bg", "Baugruppen"), ("zng", "Zeichnungen"), ("skz", "Skizzen"), ("plan", "Schaltpläne"),
        ("sonst", "Sonstige")]
CAT_NAME = dict(CATS)
SUBDIRS_DEFAULT = ["Bauteile", "Baugruppen", "Zeichnungen", "Skizzen"]
KIND_DIR = {"teil": "Bauteile", "bg": "Baugruppen", "zng": "Zeichnungen", "skz": "Skizzen", "plan": "Schaltpläne"}

# PA SchemaCAD 2.0.0: Media Flow projects in the project lists. The program sets MEDIAFLOW to an object with
#   logged_in() -> bool, login(parent) -> bool, projects(parent) -> [{"id","nr","name","n","info"}] (raises on errors),
#   open(entry, parent) -> path of the local project file (created on first use) or None
MEDIAFLOW = None
# PA SchemaCAD 2.1.0: printing. The program sets PRINT to a callable (parent, paths=None): paths = these files are
# ticked in the print window, None = everything of the active project
PRINT = None
MF_TITLE = "Media Flow-Projekte"


def mf_of(path):
    """Media Flow id of a local project file (or '')"""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return str((json.load(fh).get("meta") or {}).get("mediaflow_id") or "")
    except Exception:
        return ""


def _group(tree, title, color=None):
    g = QTreeWidgetItem([""] * tree.columnCount())
    g.setText(1, title)
    f = g.font(1)
    f.setBold(True)
    g.setFont(1, f)
    if color:
        g.setForeground(1, QBrush(QColor(color)))
    g.setFlags(g.flags() & ~Qt.ItemIsSelectable | Qt.ItemIsEnabled)
    g.setFirstColumnSpanned(False)
    g.setData(0, Qt.UserRole + 3, "group")
    tree.addTopLevelItem(g)
    return g


def mf_fill(tree, group, cols, local_ids, parent, force=False):
    """Media Flow projects below 'group' (those already opened as local project are listed by the caller).
    cols(entry) -> list of column texts. Not logged in -> an entry that logs in."""
    for i in reversed(range(group.childCount())):
        if group.child(i).data(0, Qt.UserRole + 2) is not None:
            group.removeChild(group.child(i))
    if MEDIAFLOW is None:
        return
    if not MEDIAFLOW.logged_in():
        it = QTreeWidgetItem(group, cols({"name": "Bei Media Flow anmelden ... (Doppelklick)", "nr": "", "n": 0, "info": ""}))
        it.setData(0, Qt.UserRole + 2, ("login",))
        it.setForeground(1, QBrush(QColor("#0a84ff")))
        return
    if not force and not getattr(MEDIAFLOW, "cache", None):
        it = QTreeWidgetItem(group, cols({"name": "Media Flow-Projekte laden ... (Doppelklick)", "nr": "", "n": 0, "info": ""}))
        it.setData(0, Qt.UserRole + 2, ("load",))
        it.setForeground(1, QBrush(QColor("#0a84ff")))
        return
    try:
        lst = MEDIAFLOW.projects(parent)
    except Exception as e:
        it = QTreeWidgetItem(group, cols({"name": "Media Flow nicht erreichbar - Doppelklick: neu laden", "nr": "", "n": 0, "info": str(e)}))
        it.setData(0, Qt.UserRole + 2, ("load",))
        it.setForeground(1, QBrush(QColor("#ff453a")))
        it.setToolTip(1, str(e))
        return
    for e in lst:
        if str(e.get("id")) in local_ids:
            continue
        it = QTreeWidgetItem(group, cols(e))
        it.setData(0, Qt.UserRole + 2, ("mf", e))
        it.setForeground(1, QBrush(QColor("#ff9f0a")))
        it.setToolTip(1, "Media Flow %s %s\n%s\nDoppelklick: als Projekt anlegen und darin arbeiten" % (e.get("nr", ""), e.get("name", ""),
                                                                                                    e.get("info", "")))
    group.setText(1, "%s  (%d)" % (MF_TITLE, group.childCount()))


def mf_item_action(tree, it, parent, refill):
    """double click / OK on a Media Flow entry: log in, load or open -> local project path (or None)"""
    d = it.data(0, Qt.UserRole + 2) if it is not None else None
    if not d:
        return None
    if d[0] == "login":
        if MEDIAFLOW.login(parent):
            refill(True)
        return None
    if d[0] == "load":
        refill(True)
        return None
    path = MEDIAFLOW.open(d[1], parent)
    if path:
        PRJ.register(path)
    return path


def docs_root():
    if os.environ.get("PA_CAD_PROJEKTE"):                  # chosen in the setup
        return os.environ["PA_CAD_PROJEKTE"]
    base = os.path.join(os.path.expanduser("~"), "Documents")
    if not os.path.isdir(base):
        base = os.path.expanduser("~")
    return os.path.join(base, "PA SchemaCAD", "Projekte")


def _norm(p):
    return os.path.normcase(os.path.abspath(p))


def classify(path):
    """Category of a file by extension (and content for *.pacad)."""
    e = os.path.splitext(path)[1].lower()
    if e == ".pacadasm":
        return "bg"
    if e == ".pacad":
        try:
            with open(path, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            feats = [f for f in d.get("features", []) if not f.get("suppressed")]
            if feats and all(f.get("type") == "Skizze" for f in feats):
                return "skz"
        except Exception:
            pass
        return "teil"
    if e in (".pdf", ".svg", ".png"):
        return "zng"
    if e in (".dwg", ".dxf", ".pacadzng"):
        return "zng"
    if e in (".step", ".stp", ".iges", ".igs", ".stl", ".brep", ".3mf", ".amf", ".wrl"):
        return "teil"
    if e == ".ipt":
        return "teil"
    if e in (".iam", ".ipn"):
        return "bg"
    if e == ".idw":
        return "zng"
    if e in (".paschem", ".s07"):
        return "plan"
    return "sonst"


SCAN_EXT = (".pacad", ".pacadasm", ".dwg", ".dxf", ".pdf", ".step", ".stp", ".iges", ".igs", ".stl", ".ipt", ".iam", ".idw", ".ipn",
            ".paschem", ".pacadzng")


class Project:
    def __init__(self, path=None, name="Projekt"):
        self.path = path
        self.name = name
        self.typ = "Einzelbenutzer"
        self.workspace = "."
        self.libraries = []          # [{"name":..,"path":..}]
        self.subdirs = list(SUBDIRS_DEFAULT)
        self.files = []              # [{"path": rel/abs, "kind": cat, "src": part path or "", "added": iso}]
        self.options = {"autoadd": True, "subdir_by_kind": True, "unique_names": True}
        self.meta = {"autor": "T. Pfeiffer", "angelegt": datetime.date.today().isoformat(), "beschreibung": ""}

    # ---- paths
    @property
    def folder(self):
        return os.path.dirname(os.path.abspath(self.path)) if self.path else docs_root()

    def ws(self):
        w = self.workspace or "."
        return os.path.normpath(w if os.path.isabs(w) else os.path.join(self.folder, w))

    def abs(self, p):
        return os.path.normpath(p if os.path.isabs(p) else os.path.join(self.folder, p))

    def rel(self, p):
        try:
            r = os.path.relpath(p, self.folder)
            if not r.startswith(".."):
                return r
        except ValueError:
            pass
        return os.path.abspath(p)

    def save_dir(self, kind=None):
        d = self.ws()
        if kind and self.options.get("subdir_by_kind", True):
            sub = KIND_DIR.get(kind)
            if sub and sub in self.subdirs:
                d = os.path.join(d, sub)
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            d = self.ws()
        return d

    def in_workspace(self, p):
        a, w = _norm(p), _norm(self.ws())
        return a == w or a.startswith(w + os.sep)

    def in_library(self, p):
        a = _norm(p)
        for lib in self.libraries:
            w = _norm(self.abs(lib.get("path", "")))
            if a.startswith(w + os.sep):
                return lib.get("name") or "Bibliothek"
        return None

    def contains(self, p):
        return self.in_workspace(p) or any(_norm(self.abs(f["path"])) == _norm(p) for f in self.files)

    # ---- file assignment
    def add_file(self, p, kind=None, src=""):
        a = os.path.abspath(p)
        for f in self.files:
            if _norm(self.abs(f["path"])) == _norm(a):
                if kind:
                    f["kind"] = kind
                if src:
                    f["src"] = self.rel(src)
                return False
        self.files.append({"path": self.rel(a), "kind": kind or classify(a), "src": self.rel(src) if src else "",
                           "added": datetime.datetime.now().isoformat(timespec="seconds")})
        return True

    def remove_file(self, p):
        n = len(self.files)
        self.files = [f for f in self.files if _norm(self.abs(f["path"])) != _norm(p)]
        return len(self.files) != n

    def scan(self):
        """All project files: assigned ones + everything found in the workspace."""
        out, seen = [], set()
        for f in self.files:
            a = self.abs(f["path"])
            seen.add(_norm(a))
            out.append({"path": a, "kind": f.get("kind") or classify(a), "src": self.abs(f["src"]) if f.get("src") else "",
                        "assigned": True, "exists": os.path.exists(a)})
        w = self.ws()
        if os.path.isdir(w):
            for root, dirs, files in os.walk(w):
                dirs[:] = [d for d in dirs if not d.startswith((".", "_", "OldVersions"))]
                if root.count(os.sep) - w.count(os.sep) > 4:
                    dirs[:] = []
                for fn in files:
                    if fn.lower().endswith(SCAN_EXT) and not fn.startswith("~"):
                        a = os.path.join(root, fn)
                        if _norm(a) in seen:
                            continue
                        seen.add(_norm(a))
                        k = classify(a)
                        src = ""
                        stem, e = os.path.splitext(a)
                        if e.lower() not in (".pacad", ".pacadasm"):
                            # 3D export written next to its PA CAD file (Speichern unter DWG) -> child of that file
                            for ne in (".pacad", ".pacadasm"):
                                if os.path.exists(stem + ne):
                                    k, src = "exp", stem + ne
                        out.append({"path": a, "kind": k, "src": src, "assigned": False, "exists": True})
        return out

    # ---- io
    def to_dict(self):
        return {"format": FORMAT, "version": 1, "name": self.name, "typ": self.typ, "workspace": self.workspace,
                "libraries": self.libraries, "subdirs": self.subdirs, "files": self.files,
                "options": self.options, "meta": self.meta}

    def save(self, path=None):
        if path:
            self.path = path
        os.makedirs(self.folder, exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)
        for s in self.subdirs:
            try:
                os.makedirs(os.path.join(self.ws(), s), exist_ok=True)
            except Exception:
                pass

    @classmethod
    def load(cls, path):
        with open(path, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        if d.get("format") != FORMAT:
            raise ValueError("Keine PA-CAD-Projektdatei: %s" % os.path.basename(path))
        p = cls(path, d.get("name") or os.path.splitext(os.path.basename(path))[0])
        p.typ = d.get("typ", p.typ)
        p.workspace = d.get("workspace", ".")
        p.libraries = d.get("libraries", [])
        p.subdirs = d.get("subdirs", list(SUBDIRS_DEFAULT))
        p.files = d.get("files", [])
        p.options.update(d.get("options", {}))
        p.meta.update(d.get("meta", {}))
        return p

    def pack(self, zpath, with_libs=False):
        """Pack and Go: project file + all project files (+ libraries) into one ZIP."""
        files = [f["path"] for f in self.scan() if f["exists"]]
        if with_libs:
            for lib in self.libraries:
                lp = self.abs(lib.get("path", ""))
                for root, _d, fs in os.walk(lp):
                    files += [os.path.join(root, fn) for fn in fs]
        n = 0
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            if self.path and os.path.exists(self.path):
                z.write(self.path, os.path.basename(self.path))
            done = set()
            for a in files:
                if _norm(a) in done or _norm(a) == _norm(zpath):
                    continue
                done.add(_norm(a))
                r = self.rel(a)
                if os.path.isabs(r):
                    r = os.path.join("_Extern", os.path.basename(a))
                z.write(a, r)
                n += 1
        return n


# ----------------------------------------------------------------------------- manager
class Manager:
    """Project list + active project (persisted in QSettings like Inventor's project list)."""

    def __init__(self):
        self.st = QSettings("PA", "PA SchemaCAD")
        self.listeners = []
        self._active = None

    def paths(self):
        v = self.st.value("projects", []) or []
        if isinstance(v, str):
            v = [v]
        return [p for p in v if p]

    def set_paths(self, lst):
        out = []
        for p in lst:
            if _norm(p) not in [_norm(x) for x in out]:
                out.append(p)
        self.st.setValue("projects", out)

    def register(self, path):
        self.set_paths(self.paths() + [path])

    def unregister(self, path):
        self.set_paths([p for p in self.paths() if _norm(p) != _norm(path)])

    def default_project(self):
        p = os.path.join(docs_root(), "Standard", "Standard" + EXT)
        if not os.path.exists(p):
            pr = Project(p, "Standard")
            pr.meta["beschreibung"] = "Standardprojekt (wie 'Default' bei Inventor)"
            try:
                pr.save()
            except Exception:
                return None
        self.register(p)
        return p

    def active(self):
        if self._active is not None:
            return self._active
        p = self.st.value("active_project", "") or ""
        if not p or not os.path.exists(p):
            p = self.default_project()
        try:
            self._active = Project.load(p) if p else Project(None, "Standard")
        except Exception:
            self._active = Project(None, "Standard")
        return self._active

    def activate(self, path):
        pr = Project.load(path)
        self._active = pr
        self.register(path)
        self.st.setValue("active_project", path)
        self.notify()
        return pr

    def reload(self):
        self._active = None
        self.active()
        self.notify()

    def notify(self):
        for cb in list(self.listeners):
            try:
                cb()
            except Exception:
                pass

    def save_active(self):
        pr = self.active()
        if pr.path:
            pr.save()
        self.notify()

    # ---- helpers used by all windows
    def start_dir(self, kind=None):
        try:
            return self.active().save_dir(kind)
        except Exception:
            return os.path.expanduser("~")

    def suggest(self, filename, kind=None, current_path=None):
        """Default path for a save dialog: next to the current file, else the project folder."""
        if current_path:
            return os.path.join(os.path.dirname(current_path), filename)
        return os.path.join(self.start_dir(kind), filename)

    def file_saved(self, path, kind=None, src=""):
        """Called after every save/export - assigns the file to the active project (Inventor: workspace)."""
        pr = self.active()
        if not pr.path or not pr.options.get("autoadd", True):
            return
        if pr.in_workspace(path) and not src:
            self.notify()
            return
        pr.add_file(path, kind or classify(path), src)
        try:
            pr.save()
        except Exception:
            pass
        self.notify()

    def name(self):
        return self.active().name

    # ---- v5.5.0: ask for the project at program start
    def ask_at_start(self):
        return str(self.st.value("ask_project", True)).lower() not in ("false", "0")

    def set_ask_at_start(self, on):
        self.st.setValue("ask_project", bool(on))


PRJ = Manager()


# ----------------------------------------------------------------------------- dialogs
class NewProjectDialog(QDialog):
    """Inventor 'Projekt-Assistent': name, project folder, workspace."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Projekt-Assistent - Neues Projekt")
        self.resize(560, 220)
        f = QFormLayout(self)
        self.e_name = QLineEdit("Neues Projekt")
        self.e_dir = QLineEdit()
        self.e_desc = QLineEdit()
        b = QToolButton()
        b.setText("...")
        b.clicked.connect(self._pick)
        h = QHBoxLayout()
        h.addWidget(self.e_dir)
        h.addWidget(b)
        self.l_file = QLabel()
        self.l_file.setStyleSheet("color:#8e8e93;")
        self.cb_sub = QCheckBox("Unterordner Bauteile / Baugruppen / Zeichnungen / Skizzen anlegen")
        self.cb_sub.setChecked(True)
        f.addRow("Name", self.e_name)
        f.addRow("Projektordner (Arbeitsbereich)", h)
        f.addRow("Beschreibung", self.e_desc)
        f.addRow("", self.cb_sub)
        f.addRow("Projektdatei", self.l_file)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.button(QDialogButtonBox.Ok).setText("Fertig stellen")
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)
        self.e_name.textChanged.connect(self._upd)
        self.e_dir.textChanged.connect(self._upd)
        self._auto = True
        self.e_dir.textEdited.connect(lambda _t: setattr(self, "_auto", False))
        self._upd()

    def _pick(self):
        d = QFileDialog.getExistingDirectory(self, "Projektordner", self.e_dir.text() or docs_root())
        if d:
            self._auto = False
            self.e_dir.setText(d)

    def _upd(self):
        n = self.e_name.text().strip() or "Projekt"
        if self._auto:
            self.e_dir.blockSignals(True)
            self.e_dir.setText(os.path.join(docs_root(), n))
            self.e_dir.blockSignals(False)
        self.l_file.setText(os.path.join(self.e_dir.text(), n + EXT))

    def project(self):
        n = self.e_name.text().strip() or "Projekt"
        pr = Project(os.path.join(self.e_dir.text().strip() or os.path.join(docs_root(), n), n + EXT), n)
        pr.meta["beschreibung"] = self.e_desc.text().strip()
        if not self.cb_sub.isChecked():
            pr.subdirs = []
        return pr


class StartProjectDialog(QDialog):
    """v5.5.0: shown at program start - in which project do I work today?
    List of all known projects (last used one preselected), new project, browse for a project file."""

    NEW_KINDS = [("part", "3D-Modell (Bauteil)", "Leeres Bauteil: mit einer Skizze beginnen und daraus den Körper machen"),
                 ("drawing", "Zeichnung", "Leeres Blatt mit Schriftfeld: Modelle einfügen oder von Hand zeichnen"),
                 ("sketch", "Skizze (2D)", "Skizzendatei: nur 2D-Geometrie, direkt in der Skizze auf der XY-Ebene"),
                 ("asm", "Baugruppe", "Leere Baugruppe: Bauteile platzieren und abhängig machen")]

    def __init__(self, parent=None, new=False):
        super().__init__(parent)
        self.new_mode = bool(new)                # v7.4.3: opened by Datei > Neu - also asks what to create
        self.kind = None
        self.setWindowTitle("Pfeiffer Audio - PA SchemaCAD - Neu: was und in welchem Projekt?" if new
                            else "Pfeiffer Audio - PA SchemaCAD - In welchem Projekt arbeiten?")
        self.resize(820, 560 if new else 460)
        v = QVBoxLayout(self)
        brand = QLabel("<span style='font-size:22pt; font-weight:600; color:#0a84ff;'>Pfeiffer Audio</span>"
                       "<span style='font-size:13pt; color:#8e8e93;'>&nbsp;&nbsp;&nbsp;PA SchemaCAD</span>")   # v7.0.0: greeting at program start
        brand.setObjectName("brand")
        v.addWidget(brand)
        self.brand = brand
        t = QLabel("In welchem Projekt soll das Neue liegen?" if new else "In welchem Projekt willst du arbeiten?")
        f = t.font()
        f.setPointSize(f.pointSize() + 4)
        f.setBold(True)
        t.setFont(f)
        v.addWidget(t)
        hint = QLabel("Projekt in der Liste wählen (das aktuelle ist vorgewählt), dann unten anklicken, was neu angelegt wird. "
                      "Doppelklick oder Eingabetaste legt ein 3D-Modell an." if new else
                      "Doppelklick oder Eingabetaste öffnet das Projekt. Neue Dateien werden dort gespeichert und zugeordnet.")
        hint.setStyleSheet("color:#8e8e93;")
        hint.setWordWrap(True)
        v.addWidget(hint)
        self.lst = QTreeWidget()
        self.lst.setHeaderLabels(["", "Projekt", "Dateien", "Zuletzt geändert", "Ordner"])
        self.lst.setRootIsDecorated(True)
        self.lst.setIndentation(14)
        self.lst.setColumnWidth(0, 44)
        self.lst.setColumnWidth(1, 210)
        self.lst.setColumnWidth(2, 70)
        self.lst.setColumnWidth(3, 130)
        self.lst.header().setSectionResizeMode(4, QHeaderView.Stretch)
        self.lst.itemDoubleClicked.connect(lambda *_: self.choose())
        self.lst.currentItemChanged.connect(lambda *_: self._upd())
        self.lst.itemExpanded.connect(self._expanded)
        v.addWidget(self.lst, 1)
        self.info = QLabel("")
        self.info.setStyleSheet("color:#8e8e93;")
        self.info.setWordWrap(True)
        v.addWidget(self.info)
        self.kind_btns = {}
        if new:
            tk = QLabel("Was willst du neu anlegen?")
            tk.setFont(f)
            v.addWidget(tk)
            hk = QHBoxLayout()
            for key, lab, tip in self.NEW_KINDS:
                b = QPushButton(lab)
                b.setMinimumHeight(54)
                b.setToolTip(tip)
                b.setStyleSheet("QPushButton { font-size:12pt; font-weight:600; } QPushButton:hover { border:1px solid #0a84ff; }")
                b.clicked.connect(lambda _=False, k=key: self.choose(k))
                hk.addWidget(b, 1)
                self.kind_btns[key] = b
            v.addLayout(hk)
        self.cb = QCheckBox("Beim Programmstart immer fragen")
        self.cb.setChecked(PRJ.ask_at_start())
        self.cb.setToolTip("Abschalten: PA SchemaCAD startet dann gleich im zuletzt benutzten Projekt.\n"
                           "Wieder einschalten: Extras > Anwendungsoptionen oder Datei > Projekte.")
        v.addWidget(self.cb)
        h = QHBoxLayout()
        bn = QPushButton("Neues Projekt ...")
        bn.clicked.connect(self.new)
        bb = QPushButton("Durchsuchen ...")
        bb.setToolTip("Eine Projektdatei (*%s) suchen, die noch nicht in der Liste steht" % EXT)
        bb.clicked.connect(self.browse)
        h.addWidget(bn)
        h.addWidget(bb)
        h.addStretch(1)
        self.b_ok = QPushButton("In diesem Projekt arbeiten")
        self.b_ok.setDefault(True)
        self.b_ok.clicked.connect(self.choose)
        bc = QPushButton("Abbrechen")
        bc.setToolTip("Im zuletzt benutzten Projekt weiterarbeiten")
        bc.clicked.connect(self.reject)
        if new:
            self.b_ok.setText("Nur das Projekt wechseln")
            self.b_ok.setDefault(False)
            self.b_ok.setAutoDefault(False)
            self.b_ok.setToolTip("In das gewählte Projekt wechseln, ohne etwas neu anzulegen")
            self.b_ok.clicked.disconnect()
            self.b_ok.clicked.connect(lambda: self.choose("none"))
            bc.setToolTip("Nichts anlegen, das Projekt bleibt wie es ist")
            self.kind_btns["part"].setDefault(True)
            self.cb.hide()
        h.addWidget(self.b_ok)
        h.addWidget(bc)
        v.addLayout(h)
        self.chosen = None
        self.fill()

    def fill(self, select=None, mf_force=False):
        self._filling = True
        try:
            self._fill(select, mf_force)
        finally:
            self._filling = False
        g = getattr(self, "g_mf", None)
        if g is not None and g.isExpanded() and not mf_force:
            QTimer.singleShot(0, lambda: self._expanded(self.g_mf) if getattr(self, "g_mf", None) is not None else None)

    def _fill(self, select=None, mf_force=False):
        open_mf = getattr(self, "g_mf", None) is not None and self.g_mf.isExpanded()
        self.lst.clear()
        act = PRJ.active()                       # creates the standard project if there is none yet
        sel = None
        is_last = lambda p: bool(act.path and _norm(p) == _norm(act.path))
        self.g_own = _group(self.lst, "Eigene Projekte")
        self.g_mf = _group(self.lst, MF_TITLE, "#ff9f0a") if MEDIAFLOW is not None else None
        local_mf = set()
        n_own = 0
        # last used project on top, then by name
        for p in sorted(PRJ.paths(), key=lambda p: (not is_last(p), os.path.basename(p).lower())):
            last = is_last(p)
            mid = mf_of(p)
            try:
                pr = Project.load(p)
                n = sum(1 for x in pr.scan() if x["kind"] != "exp")
                when = time.strftime("%d.%m.%Y %H:%M", time.localtime(os.path.getmtime(p)))
                it = QTreeWidgetItem(["●" if last else "", pr.name, str(n), when, pr.folder])
                it.setToolTip(1, pr.meta.get("beschreibung", "") or pr.name)
            except Exception:
                it = QTreeWidgetItem(["", os.path.splitext(os.path.basename(p))[0] + "  (fehlt)", "", "", os.path.dirname(p)])
                it.setForeground(1, QBrush(QColor("#ff453a")))
                it.setData(0, Qt.UserRole + 1, True)
            it.setData(0, Qt.UserRole, p)
            it.setTextAlignment(2, Qt.AlignRight | Qt.AlignVCenter)
            if last:
                f = it.font(1)
                f.setBold(True)
                it.setFont(1, f)
                it.setForeground(0, QBrush(QColor("#0a84ff")))
                it.setToolTip(0, "zuletzt benutzt")
            if mid and self.g_mf is not None:
                local_mf.add(mid)
                self.g_mf.addChild(it)
            else:
                self.g_own.addChild(it)
                n_own += 1
            if (select and _norm(p) == _norm(select)) or (not select and last):
                sel = it
        self.g_own.setText(1, "Eigene Projekte  (%d)" % n_own)
        self.g_own.setExpanded(True)
        if self.g_mf is not None:
            self._local_mf = local_mf
            mf_fill(self.lst, self.g_mf, lambda e: ["", ("%s  %s" % (e.get("nr", ""), e.get("name", ""))).strip(),
                                                    ("%d Pos." % e["n"]) if e.get("n") else "", "", e.get("info", "")], local_mf, self, mf_force)
            if not mf_force:
                self.g_mf.setText(1, "%s  (%d)" % (MF_TITLE, len(local_mf)) if local_mf else MF_TITLE)
            self.g_mf.setExpanded(open_mf or mf_force or bool(sel is not None and sel.parent() is self.g_mf))
        if sel is None and self.g_own.childCount():
            sel = self.g_own.child(0)
        if sel is not None:
            self.lst.setCurrentItem(sel)
        self.lst.setFocus()
        self._upd()

    def _expanded(self, it):
        if getattr(self, "_filling", False):
            return
        if it is getattr(self, "g_mf", None) and MEDIAFLOW is not None and MEDIAFLOW.logged_in() and getattr(MEDIAFLOW, "cache", None) is None \
                and getattr(self, "_auto_mf", True):
            self._auto_mf = False                # load once when the group is opened
            self.fill(self.sel_path(), True)

    def sel_path(self):
        it = self.lst.currentItem()
        return it.data(0, Qt.UserRole) if it else None

    def _upd(self):
        it = self.lst.currentItem()
        missing = bool(it and it.data(0, Qt.UserRole + 1))
        mfe = it.data(0, Qt.UserRole + 2) if it is not None else None
        ok = bool(it) and not missing and (bool(it.data(0, Qt.UserRole)) or mfe is not None)
        self.b_ok.setEnabled(ok)
        for b_ in getattr(self, "kind_btns", {}).values():
            b_.setEnabled(ok and mfe is None or bool(mfe and mfe[0] == "mf"))
        if not it or it.data(0, Qt.UserRole + 3) == "group":
            self.info.setText("Media Flow-Projekte: Gruppe aufklappen, Projekt doppelklicken - es wird als Projekt angelegt, "
                              "das reservierte Material kommt als Plan hinein." if it is not None and it is getattr(self, "g_mf", None) else "")
        elif mfe is not None:
            self.info.setText({"login": "Anmelden bei Media Flow (wie Schaltplan > Bibliothek > Media Flow).",
                               "load": "Projektliste aus Media Flow holen."}.get(mfe[0], "Media Flow-Projekt: wird beim Öffnen als "
                               "Projekt angelegt (Ordner Projekte\\Media Flow), das reservierte Material kommt als Plan hinein."))
        elif missing:
            self.info.setText("Die Projektdatei ist nicht mehr da (verschoben, gelöscht oder Laufwerk nicht verbunden): %s"
                              % it.data(0, Qt.UserRole))
        else:
            self.info.setText("%s%s" % ("● zuletzt benutzt   " if it.text(0) else "", it.toolTip(1)))

    def new(self):
        d = NewProjectDialog(self)
        if d.exec() != QDialog.Accepted:
            return
        pr = d.project()
        if os.path.exists(pr.path):
            QMessageBox.warning(self, "Projekt", "Die Projektdatei gibt es schon:\n%s\n\nSie steht jetzt in der Liste." % pr.path)
        else:
            try:
                pr.save()
            except Exception as e:
                QMessageBox.warning(self, "Projekt", str(e))
                return
        PRJ.register(pr.path)
        self.fill(pr.path)

    def browse(self):
        p, _ = QFileDialog.getOpenFileName(self, "Projektdatei", docs_root(), "PA CAD Projekt (*%s)" % EXT)
        if not p:
            return
        try:
            Project.load(p)
        except Exception as e:
            QMessageBox.warning(self, "Projekt", str(e))
            return
        PRJ.register(p)
        self.fill(p)

    def choose(self, kind=None):
        it = self.lst.currentItem()
        if it is not None and it.data(0, Qt.UserRole + 2) is not None:      # Media Flow entry
            p = mf_item_action(self.lst, it, self, lambda force: self.fill(None, force))
            if not p:
                return
            self.fill(p)
        p = self.sel_path()
        if not p or not self.b_ok.isEnabled():
            return
        if self.new_mode:
            self.kind = kind if isinstance(kind, str) else "part"
        try:
            if not (PRJ.active().path and _norm(p) == _norm(PRJ.active().path)):
                PRJ.activate(p)
        except Exception as e:
            QMessageBox.warning(self, "Projekt", str(e))
            return
        self.chosen = p
        self.accept()

    def done(self, r):
        if not self.new_mode:
            PRJ.set_ask_at_start(self.cb.isChecked())
        super().done(r)


class ProjectsDialog(QDialog):
    """Inventor 'Projekte' dialog: project list on top (active one checked),
    project properties below, buttons Neu / Durchsuchen / Speichern / Fertig."""

    def __init__(self, parent, can_switch=None):
        super().__init__(parent)
        self.setWindowTitle("Projekte")
        self.resize(820, 640)
        self.can_switch = can_switch or (lambda: True)
        v = QVBoxLayout(self)
        self.lst = QTreeWidget()
        self.lst.setHeaderLabels(["", "Projektname", "Projektpfad"])
        self.lst.setRootIsDecorated(True)
        self.lst.setIndentation(14)
        self.lst.header().setSectionResizeMode(2, QHeaderView.Stretch)
        self.lst.setColumnWidth(0, 44)
        self.lst.setColumnWidth(1, 200)
        self.lst.itemDoubleClicked.connect(lambda *_: self.activate())
        self.lst.currentItemChanged.connect(lambda *_: self.show_props())
        self.g_mf = None
        self.lst.itemExpanded.connect(self._mf_expand)
        self.lst.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lst.customContextMenuRequested.connect(self._lst_menu)
        v.addWidget(QLabel("Doppelklick = Projekt aktivieren (Häkchen = aktives Projekt)"))
        v.addWidget(self.lst, 2)
        self.props = QTreeWidget()
        self.props.setHeaderLabels(["Eigenschaft", "Wert"])
        self.props.header().setSectionResizeMode(1, QHeaderView.Stretch)
        self.props.setColumnWidth(0, 260)
        self.props.itemDoubleClicked.connect(self._edit_prop)
        self.props.setContextMenuPolicy(Qt.CustomContextMenu)
        self.props.customContextMenuRequested.connect(self._props_menu)
        v.addWidget(self.props, 3)
        h = QHBoxLayout()
        for txt, fn in (("Neu ...", self.new), ("Durchsuchen ...", self.browse), ("Aktivieren", self.activate),
                        ("Aus Liste entfernen", self.remove), ("Projekt packen ...", self.pack)):
            b = QPushButton(txt)
            b.clicked.connect(fn)
            h.addWidget(b)
        if PRINT is not None:                           # PA SchemaCAD 2.1.0
            b = QPushButton("Aktives Projekt drucken ...")
            b.setToolTip("Alles im aktiven Projekt drucken - im Druckfenster einzeln wählbar")
            b.clicked.connect(lambda: PRINT(self, None))
            h.addWidget(b)
        h.addStretch(1)
        self.cb_ask = QCheckBox("Beim Start fragen")
        self.cb_ask.setToolTip("Beim Programmstart fragen, in welchem Projekt gearbeitet wird (v5.5.0)")
        self.cb_ask.setChecked(PRJ.ask_at_start())
        self.cb_ask.toggled.connect(PRJ.set_ask_at_start)
        h.addWidget(self.cb_ask)
        bs = QPushButton("Speichern")
        bs.clicked.connect(self.save)
        bf = QPushButton("Fertig")
        bf.setDefault(True)
        bf.clicked.connect(self.accept)
        h.addWidget(bs)
        h.addWidget(bf)
        v.addLayout(h)
        self.cur = None
        self.fill()

    # ---- list (2.0.0: groups Eigene Projekte / Media Flow-Projekte)
    def fill(self, select=None, mf_force=False):
        self._filling = True
        try:
            self._fill(select, mf_force)
        finally:
            self._filling = False

    def _fill(self, select=None, mf_force=False):
        self.lst.clear()
        act = PRJ.active()
        sel_item = None
        g_own = _group(self.lst, "Eigene Projekte")
        g_mf = _group(self.lst, MF_TITLE, "#ff9f0a") if MEDIAFLOW is not None else None
        local_mf = set()
        for p in PRJ.paths():
            try:
                pr = Project.load(p)
                name = pr.name
            except Exception:
                name = os.path.splitext(os.path.basename(p))[0] + "  (fehlt)"
            it = QTreeWidgetItem(["✔" if act.path and _norm(p) == _norm(act.path) else "", name, p])
            it.setData(0, Qt.UserRole, p)
            if act.path and _norm(p) == _norm(act.path):
                f = it.font(1)
                f.setBold(True)
                it.setFont(1, f)
                it.setForeground(0, QBrush(QColor("#30d158")))
            mid = mf_of(p)
            if mid and g_mf is not None:
                local_mf.add(mid)
                g_mf.addChild(it)
            else:
                g_own.addChild(it)
            if (select and _norm(p) == _norm(select)) or (not select and act.path and _norm(p) == _norm(act.path)):
                sel_item = it
        g_own.setText(1, "Eigene Projekte  (%d)" % g_own.childCount())
        g_own.setExpanded(True)
        if g_mf is not None:
            mf_fill(self.lst, g_mf, lambda e: ["", ("%s  %s" % (e.get("nr", ""), e.get("name", ""))).strip(), e.get("info", "")],
                    local_mf, self, mf_force)
            if not mf_force:
                g_mf.setText(1, "%s  (%d)" % (MF_TITLE, len(local_mf)) if local_mf else MF_TITLE)
            g_mf.setExpanded(mf_force or bool(sel_item is not None and sel_item.parent() is g_mf))
        self.g_mf = g_mf
        if sel_item:
            self.lst.setCurrentItem(sel_item)
        self.show_props()

    def _mf_expand(self, it):
        if getattr(self, "_filling", False):
            return
        if it is self.g_mf and MEDIAFLOW is not None and MEDIAFLOW.logged_in() and getattr(MEDIAFLOW, "cache", None) is None:
            self.fill(self.sel_path(), True)

    def sel_path(self):
        it = self.lst.currentItem()
        return it.data(0, Qt.UserRole) if it else None

    def show_props(self):
        self.props.clear()
        p = self.sel_path()
        self.cur = None
        if not p:
            return
        try:
            self.cur = Project.load(p)
        except Exception as e:
            QTreeWidgetItem(self.props, ["Fehler", str(e)])
            return
        pr = self.cur

        def add(parent, k, v, key=None):
            it = QTreeWidgetItem(parent, [k, v])
            it.setData(0, Qt.UserRole, key)
            return it
        add(self.props, "Name", pr.name, "name")
        add(self.props, "Typ", pr.typ)
        add(self.props, "Speicherort", pr.folder)
        add(self.props, "Beschreibung", pr.meta.get("beschreibung", ""), "desc")
        add(self.props, "Arbeitsbereich", pr.ws(), "ws")
        lb = add(self.props, "Bibliotheken", "%d" % len(pr.libraries), "libs")
        for i, lib in enumerate(pr.libraries):
            add(lb, lib.get("name", "Bibliothek"), pr.abs(lib.get("path", "")), ("lib", i))
        sd = add(self.props, "Häufig verwendete Unterordner", "%d" % len(pr.subdirs), "subs")
        for i, s in enumerate(pr.subdirs):
            add(sd, s, os.path.join(pr.ws(), s), ("sub", i))
        cnt = {}
        for f in pr.scan():
            cnt[f["kind"]] = cnt.get(f["kind"], 0) + 1
        fz = add(self.props, "Zugeordnete Dateien", "%d explizit, %d gesamt" % (len(pr.files), sum(cnt.values())))
        for k, n in CATS:
            add(fz, n, str(cnt.get(k, 0)))
        if cnt.get("exp"):
            add(fz, "Exporte (DWG/STEP ... neben dem Modell)", str(cnt["exp"]))
        op = add(self.props, "Optionen", "")
        add(op, "Gespeicherte Dateien automatisch zuordnen", "Ja" if pr.options.get("autoadd", True) else "Nein", ("opt", "autoadd"))
        add(op, "Nach Dateityp in Unterordner speichern", "Ja" if pr.options.get("subdir_by_kind", True) else "Nein",
            ("opt", "subdir_by_kind"))
        add(op, "Eindeutige Dateinamen prüfen", "Ja" if pr.options.get("unique_names", True) else "Nein", ("opt", "unique_names"))
        self.props.expandAll()

    def _lst_menu(self, pos):
        m = QMenu(self)
        m.addAction("Aktivieren", self.activate)
        m.addAction("Ordner öffnen", lambda: self.cur and QDesktopServices.openUrl(QUrl.fromLocalFile(self.cur.folder)))
        m.addAction("Aus Liste entfernen", self.remove)
        m.exec(self.lst.viewport().mapToGlobal(pos))

    def _props_menu(self, pos):
        it = self.props.itemAt(pos)
        if not it or not self.cur:
            return
        key = it.data(0, Qt.UserRole)
        m = QMenu(self)
        if key in ("libs",) or (isinstance(key, tuple) and key[0] == "lib"):
            m.addAction("Bibliothek hinzufügen ...", self.add_lib)
        if isinstance(key, tuple) and key[0] == "lib":
            m.addAction("Bibliothek entfernen", lambda: self._del("libraries", key[1]))
        if key in ("subs",) or (isinstance(key, tuple) and key[0] == "sub"):
            m.addAction("Unterordner hinzufügen ...", self.add_sub)
        if isinstance(key, tuple) and key[0] == "sub":
            m.addAction("Unterordner entfernen", lambda: self._del("subdirs", key[1]))
        if key in ("name", "desc", "ws") or (isinstance(key, tuple) and key[0] == "opt"):
            m.addAction("Bearbeiten ...", lambda: self._edit_prop(it, 1))
        if not m.isEmpty():
            m.exec(self.props.viewport().mapToGlobal(pos))

    def _del(self, attr, i):
        lst = getattr(self.cur, attr)
        if 0 <= i < len(lst):
            del lst[i]
        self._store()

    def _store(self):
        try:
            self.cur.save()
        except Exception as e:
            QMessageBox.warning(self, "Projekt", str(e))
        if PRJ.active().path and _norm(PRJ.active().path) == _norm(self.cur.path):
            PRJ.reload()
        self.fill(self.cur.path)

    def _edit_prop(self, it, _col=0):
        if not self.cur:
            return
        key = it.data(0, Qt.UserRole)
        pr = self.cur
        if key == "name":
            t, ok = QInputDialog.getText(self, "Projekt", "Name:", text=pr.name)
            if ok and t.strip():
                pr.name = t.strip()
        elif key == "desc":
            t, ok = QInputDialog.getText(self, "Projekt", "Beschreibung:", text=pr.meta.get("beschreibung", ""))
            if ok:
                pr.meta["beschreibung"] = t
        elif key == "ws":
            d = QFileDialog.getExistingDirectory(self, "Arbeitsbereich", pr.ws())
            if not d:
                return
            pr.workspace = pr.rel(d)
        elif isinstance(key, tuple) and key[0] == "opt":
            pr.options[key[1]] = not pr.options.get(key[1], True)
        elif key == "libs" or (isinstance(key, tuple) and key[0] == "lib"):
            return self.add_lib()
        elif key == "subs" or (isinstance(key, tuple) and key[0] == "sub"):
            return self.add_sub()
        else:
            return
        self._store()

    def add_lib(self):
        if not self.cur:
            return
        d = QFileDialog.getExistingDirectory(self, "Bibliotheksordner (z.B. Normteile)", self.cur.folder)
        if not d:
            return
        n, ok = QInputDialog.getText(self, "Bibliothek", "Name:", text=os.path.basename(d))
        if ok:
            self.cur.libraries.append({"name": n or os.path.basename(d), "path": self.cur.rel(d)})
            self._store()

    def add_sub(self):
        if not self.cur:
            return
        n, ok = QInputDialog.getText(self, "Unterordner", "Name (im Arbeitsbereich):")
        if ok and n.strip():
            self.cur.subdirs.append(n.strip())
            self._store()

    # ---- buttons
    def new(self):
        d = NewProjectDialog(self)
        if d.exec() != QDialog.Accepted:
            return
        pr = d.project()
        if os.path.exists(pr.path):
            QMessageBox.warning(self, "Projekt", "Die Projektdatei gibt es schon:\n%s\n\nMit 'Durchsuchen' hinzufügen." % pr.path)
            return
        try:
            pr.save()
        except Exception as e:
            QMessageBox.warning(self, "Projekt", str(e))
            return
        PRJ.register(pr.path)
        self.fill(pr.path)
        self.activate()

    def browse(self):
        p, _ = QFileDialog.getOpenFileName(self, "Projektdatei", docs_root(), "PA CAD Projekt (*%s)" % EXT)
        if p:
            try:
                Project.load(p)
            except Exception as e:
                QMessageBox.warning(self, "Projekt", str(e))
                return
            PRJ.register(p)
            self.fill(p)

    def activate(self):
        it = self.lst.currentItem()
        if it is not None and it.data(0, Qt.UserRole + 2) is not None:      # Media Flow entry
            p = mf_item_action(self.lst, it, self, lambda force: self.fill(None, force))
            if not p:
                return
            if not self.can_switch():
                self.fill(p)
                return
            try:
                PRJ.activate(p)
            except Exception as e:
                QMessageBox.warning(self, "Projekt", str(e))
            self.fill(p)
            return
        p = self.sel_path()
        if not p:
            return
        if PRJ.active().path and _norm(p) == _norm(PRJ.active().path):
            return
        if not self.can_switch():
            return
        try:
            PRJ.activate(p)
        except Exception as e:
            QMessageBox.warning(self, "Projekt", str(e))
        self.fill(p)

    def remove(self):
        p = self.sel_path()
        if not p:
            return
        if PRJ.active().path and _norm(p) == _norm(PRJ.active().path):
            QMessageBox.information(self, "Projekt", "Das aktive Projekt kann nicht entfernt werden - erst ein anderes aktivieren.")
            return
        PRJ.unregister(p)
        self.fill()

    def save(self):
        if self.cur:
            self._store()

    def pack(self):
        if not self.cur:
            return
        pack_dialog(self, self.cur)


def pack_dialog(parent, pr):
    z, _ = QFileDialog.getSaveFileName(parent, "Projekt packen (Pack and Go)",
                                       os.path.join(os.path.dirname(pr.folder), pr.name + "_%s.zip" % time.strftime("%Y%m%d")),
                                       "ZIP (*.zip)")
    if not z:
        return
    libs = bool(pr.libraries) and QMessageBox.question(parent, "Projekt packen", "Bibliotheken mit einpacken?") == QMessageBox.Yes
    try:
        n = pr.pack(z, libs)
        QMessageBox.information(parent, "Projekt packen", "%d Dateien gepackt:\n%s" % (n, z))
    except Exception as e:
        QMessageBox.warning(parent, "Projekt packen", str(e))


class AssignDialog(QDialog):
    """Assign a file to a project (any project from the list) and a category."""

    def __init__(self, parent, path):
        super().__init__(parent)
        self.setWindowTitle("Datei einem Projekt zuordnen")
        self.path = path
        f = QFormLayout(self)
        f.addRow("Datei", QLabel(os.path.basename(path)))
        self.c_prj = QComboBox()
        act = PRJ.active().path
        for p in PRJ.paths():
            try:
                n = Project.load(p).name
            except Exception:
                continue
            self.c_prj.addItem(n, p)
            if act and _norm(p) == _norm(act):
                self.c_prj.setCurrentIndex(self.c_prj.count() - 1)
        self.c_kind = QComboBox()
        for k, n in CATS:
            self.c_kind.addItem(n, k)
        self.c_kind.setCurrentIndex([k for k, _n in CATS].index(classify(path)))
        f.addRow("Projekt", self.c_prj)
        f.addRow("Kategorie", self.c_kind)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.button(QDialogButtonBox.Ok).setText("Zuordnen")
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def apply(self):
        p = self.c_prj.currentData()
        if not p:
            return None
        pr = Project.load(p)
        pr.add_file(self.path, self.c_kind.currentData())
        pr.save()
        if PRJ.active().path and _norm(PRJ.active().path) == _norm(p):
            PRJ.reload()
        return pr


# ----------------------------------------------------------------------------- browser
class ProjectBrowser(QWidget):
    """Project file view (Inventor browser 'Dateiansicht' / Vault-like): files by category.
    Double-click opens; parts show their sketches as children (double-click = edit sketch)."""

    def __init__(self, host):
        super().__init__()
        self.host = host
        v = QVBoxLayout(self)
        v.setContentsMargins(2, 2, 2, 2)
        h = QHBoxLayout()
        h.setSpacing(2)
        self.l_name = QLabel()
        self.l_name.setStyleSheet("font-weight:bold;")
        self.l_name.setMinimumWidth(20)
        h.addWidget(self.l_name, 1)
        for txt, tip, fn in (("☰", "Projekte ... (Projekt wechseln, neu, Eigenschaften)", self.host.projects_dialog),
                             ("+", "Datei dem Projekt zuordnen ...", self.add_files),
                             ("⟳", "Neu einlesen", self.refresh)):
            b = QToolButton()
            b.setText(txt)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            h.addWidget(b)
        self.head = h
        v.addLayout(h)
        self.e_find = QLineEdit()
        self.e_find.setPlaceholderText("Suchen ...")
        self.e_find.setClearButtonEnabled(True)
        self.e_find.textChanged.connect(lambda _t: self.refresh())
        v.addWidget(self.e_find)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setMinimumWidth(60)
        self.tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.tree.itemDoubleClicked.connect(self._dbl)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._menu)
        v.addWidget(self.tree)
        PRJ.listeners.append(self.refresh)
        self.refresh()

    def refresh(self):
        pr = PRJ.active()
        self.l_name.setText("Projekt: %s" % pr.name)
        self.l_name.setToolTip(pr.path or "")
        flt = self.e_find.text().strip().lower()
        expanded = {self.tree.topLevelItem(i).text(0).split("  (")[0] for i in range(self.tree.topLevelItemCount())
                    if self.tree.topLevelItem(i).isExpanded()}
        first = self.tree.topLevelItemCount() == 0
        self.tree.clear()
        groups = {}
        for k, n in CATS:
            g = QTreeWidgetItem([n])
            f = g.font(0)
            f.setBold(True)
            g.setFont(0, f)
            g.setData(0, Qt.UserRole, ("cat", k))
            groups[k] = g
        files = pr.scan()
        items, exports = {}, []
        cur = _norm(self.host.doc.path) if getattr(self.host, "doc", None) is not None and self.host.doc.path else None
        for f in sorted(files, key=lambda x: os.path.basename(x["path"]).lower()):
            name = os.path.basename(f["path"])
            if flt and flt not in name.lower():
                continue
            sub = os.path.relpath(os.path.dirname(f["path"]), pr.ws()) if pr.in_workspace(f["path"]) else ""
            label = name
            it = QTreeWidgetItem([label])
            tip = f["path"]
            if f["src"]:
                tip += "\nAbgeleitet von: %s" % os.path.basename(f["src"])
            if not f["assigned"]:
                tip += "\n(im Arbeitsbereich gefunden)"
            if sub and sub != ".":
                tip += "\nOrdner: %s" % sub
            it.setToolTip(0, tip)
            it.setData(0, Qt.UserRole, ("file", f["path"]))
            if not f["exists"]:
                it.setForeground(0, QBrush(QColor("#ff453a")))
                it.setText(0, name + "  (fehlt)")
            elif cur and _norm(f["path"]) == cur:
                fo = it.font(0)
                fo.setBold(True)
                it.setFont(0, fo)
                it.setForeground(0, QBrush(QColor("#0a84ff")))
            if f["exists"] and f["path"].lower().endswith(".pacad"):
                for sk in self._sketches(f["path"]):
                    c = QTreeWidgetItem(it, ["✎ " + sk])
                    c.setData(0, Qt.UserRole, ("sketch", f["path"], sk))
                    c.setToolTip(0, "Doppelklick = Skizze bearbeiten")
            if f["kind"] == "exp":
                exports.append((f, it))
                continue
            items[_norm(f["path"])] = it
            groups.get(f["kind"], groups["sonst"]).addChild(it)
        for f, it in exports:
            par = items.get(_norm(f["src"]))
            it.setText(0, "↳ " + it.text(0))
            (par or groups["sonst"]).addChild(it)
        for k, n in CATS:
            g = groups[k]
            g.setText(0, "%s  (%d)" % (n, g.childCount()))
            if g.childCount() or k != "sonst":
                self.tree.addTopLevelItem(g)
                g.setExpanded(first or n in expanded)
        if pr.libraries:
            lg = QTreeWidgetItem(["Bibliotheken  (%d)" % len(pr.libraries)])
            for lib in pr.libraries:
                c = QTreeWidgetItem(lg, [lib.get("name", "Bibliothek")])
                c.setData(0, Qt.UserRole, ("dir", pr.abs(lib.get("path", ""))))
                c.setToolTip(0, pr.abs(lib.get("path", "")))
            self.tree.addTopLevelItem(lg)

    def add_print(self):
        """PA SchemaCAD 2.1.0: printer button in the head of the project view"""
        if getattr(self, "b_print", None) is not None or PRINT is None:
            return
        b = QToolButton()
        b.setText("Drucken")
        b.setToolTip("Drucken: markierte Dateien - ohne Markierung alles im Projekt (Zeichnungen, Pläne, PDF, Bauteile ...), "
                     "im Druckfenster einzeln wählbar")
        b.clicked.connect(self.print_sel)
        self.head.addWidget(b)
        self.b_print = b

    def print_sel(self, all_=False):
        if PRINT is None:
            return
        sel = [] if all_ is True else self._sel_files()
        PRINT(self, sel or None)

    @staticmethod
    def _sketches(path):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            return [f.get("name", "Skizze") for f in d.get("features", []) if f.get("type") == "Skizze"]
        except Exception:
            return []

    def _sel_files(self):
        out = []
        for it in self.tree.selectedItems():
            d = it.data(0, Qt.UserRole)
            if d and d[0] == "file":
                out.append(d[1])
        return out

    def _dbl(self, it, _col):
        d = it.data(0, Qt.UserRole)
        if not d:
            return
        if d[0] == "file":
            self.host.open_project_file(d[1])
        elif d[0] == "sketch":
            self.host.open_project_sketch(d[1], d[2])
        elif d[0] == "dir":
            QDesktopServices.openUrl(QUrl.fromLocalFile(d[1]))

    def _menu(self, pos):
        it = self.tree.itemAt(pos)
        d = it.data(0, Qt.UserRole) if it else None
        m = QMenu(self)
        if d and d[0] == "file":
            p = d[1]
            m.addAction("Öffnen", lambda: self.host.open_project_file(p))
            if p.lower().endswith(".pacad"):
                m.addAction("Zeichnung ableiten ...", lambda: self.host.open_project_file(p, drawing=True))
            m.addAction("Im Ordner anzeigen", lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(p))))
            if PRINT is not None:
                n_ = len(self._sel_files())
                m.addAction("Drucken ..." if n_ < 2 else "Drucken ... (%d markierte Dateien)" % n_, self.print_sel)
            m.addSeparator()
            m.addAction("Kategorie ändern / anderem Projekt zuordnen ...", lambda: self.assign(p))
            m.addAction("Aus Projekt entfernen", self.remove_sel)
        elif d and d[0] == "sketch":
            m.addAction("Skizze bearbeiten", lambda: self.host.open_project_sketch(d[1], d[2]))
        m.addSeparator()
        m.addAction("Dateien zuordnen ...", self.add_files)
        m.addAction("Aktuelle Datei zuordnen", self.host.assign_current)
        m.addAction("Neu einlesen", self.refresh)
        m.addAction("Projekte ...", self.host.projects_dialog)
        m.addAction("Projekt packen (ZIP) ...", lambda: pack_dialog(self, PRJ.active()))
        if PRINT is not None:
            m.addAction("Alles im Projekt drucken ...", lambda: self.print_sel(True))
        m.addAction("Arbeitsbereich öffnen", lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(PRJ.active().ws())))
        m.exec(self.tree.viewport().mapToGlobal(pos))

    def assign(self, p):
        d = AssignDialog(self, p)
        if d.exec() == QDialog.Accepted:
            d.apply()
            self.refresh()

    def add_files(self):
        pr = PRJ.active()
        lst, _ = QFileDialog.getOpenFileNames(self, "Dateien dem Projekt '%s' zuordnen" % pr.name, pr.ws(),
                                              "PA CAD und CAD-Dateien (*.pacad *.pacadasm *.dwg *.dxf *.pdf *.step *.stp "
                                              "*.iges *.igs *.stl);;Alle Dateien (*)")
        if not lst:
            return
        for p in lst:
            pr.add_file(p)
        PRJ.save_active()

    def remove_sel(self):
        pr = PRJ.active()
        lst = self._sel_files()
        n = 0
        for p in lst:
            if pr.remove_file(p):
                n += 1
        if lst and n < len(lst):
            QMessageBox.information(self, "Projekt", "Dateien im Arbeitsbereich gehören immer zum Projekt "
                                    "(wie bei Inventor). Zum Entfernen die Datei aus dem Arbeitsbereich verschieben.")
        PRJ.save_active()
