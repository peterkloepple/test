# -*- coding: utf-8 -*-
# PA SchemaCAD - Bibliothek wie in PA Schematic (ab 1.1.0, Stand 1.1.1)
# Autor: T. Pfeiffer
#
# One library dock in the Konstruktion area, built like the library of PA Schematic:
#   tab "Geraete & Module" = THE library panel of the Schematic part itself (same widget, same data:
#                            search, categories with counts, favourites, recently used, own modules,
#                            Media Flow, online and electrical library, context menu, drag & drop)
#   tab "Konstruktion"     = the CAD libraries in the same layout: search, category tree with counts,
#                            favourites, own parts (folder Dokumente\PA SchemaCAD\Bibliothek), Normprofile,
#                            Werkstoffe, AV-Stempel, "+ Eigenes Bauteil anlegen"
# The dock is movable, floatable, splittable, tabbable; its place is saved with the window layout.

import os
import json
import re
import shutil

from PySide6.QtCore import Qt, QMimeData, QUrl, QSettings
from PySide6.QtGui import QDrag, QFont, QBrush, QColor
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QTreeWidget, QTreeWidgetItem, QPushButton,
                               QDockWidget, QTabWidget, QMenu, QMessageBox, QInputDialog, QApplication, QLabel)

VERSION = "2.0.2"
ROLE_KIND = Qt.UserRole + 1          # "prof", "mat", "stamp", "part", "section"
ROLE_DATA = Qt.UserRole + 2


def _bold(size=None):
    f = QFont()
    f.setBold(True)
    if size:
        f.setPointSizeF(size)
    return f


def data_dir():
    import pacad_update as U
    return os.path.dirname(U.home_dir())             # Dokumente\PA SchemaCAD


def part_dir(base):
    d = os.path.join(base, "Bibliothek")
    os.makedirs(d, exist_ok=True)
    return d


class CadTree(QTreeWidget):
    """tree of the CAD library: own parts can be dragged as files (onto the 3D view, into an assembly, the explorer)"""

    def startDrag(self, actions):
        it = self.currentItem()
        if it is None or it.data(0, ROLE_KIND) != "part":
            return
        md = QMimeData()
        md.setUrls([QUrl.fromLocalFile(it.data(0, ROLE_DATA))])
        dr = QDrag(self)
        dr.setMimeData(md)
        dr.exec(Qt.CopyAction)


class CadLibrary(QWidget):
    """tab 'Konstruktion' of the library dock"""

    def __init__(self, shell):
        super().__init__()
        self.shell = shell
        self.st = QSettings("PA_SchemaCAD", "Bibliothek")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Profil, Werkstoff, Stempel, Bauteil suchen ...")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.fill)
        self.tree = CadTree()
        self.tree.setHeaderHidden(True)
        self.tree.setDragEnabled(True)
        self.tree.itemDoubleClicked.connect(self.use)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.menu)
        b = QPushButton("+ Eigenes Bauteil anlegen")
        b.setObjectName("primary")
        b.setToolTip("Das aktuelle Bauteil (oder eine Datei) in die eigene Bauteil-Bibliothek aufnehmen")
        b.clicked.connect(self.new_part)
        lay.addWidget(self.search)
        lay.addWidget(self.tree)
        lay.addWidget(b)
        self.fill()

    # ---- marks (favourites / recently used), like PA Schematic
    def marks(self, which):
        try:
            v = json.loads(self.st.value(which, "[]") or "[]")
            return [x for x in v if isinstance(x, str)]
        except (ValueError, TypeError):
            return []

    def set_marks(self, which, v):
        self.st.setValue(which, json.dumps(v))

    def remember(self, key):
        v = [k for k in self.marks("zuletzt") if k != key]
        self.set_marks("zuletzt", ([key] + v)[:15])

    # ---- entries: (section, category, label, kind, data, tip)
    def entries(self):
        C = self.shell.C
        out = []
        pd = part_dir(data_dir())
        for root, _dirs, files in os.walk(pd):
            cat = os.path.relpath(root, pd)
            cat = "Allgemein" if cat == "." else cat.replace(os.sep, " / ")
            for f in sorted(files):
                if f.lower().endswith((".pacad", ".pacadasm", ".step", ".stp", ".ipt", ".iam", ".dxf", ".dwg")):
                    out.append(("Meine Bauteile", cat, os.path.splitext(f)[0], "part", os.path.join(root, f),
                                os.path.join(root, f)))
        try:
            for ftype, series in C.PROF.PRESETS.items():
                for sname, sizes in series.items():
                    for name, p in sizes.items():
                        out.append(("Normprofile", "%s / %s" % (ftype, sname.split(" (")[0]), name, "prof",
                                    json.dumps([ftype, sname, name]), "%s, %s" % (ftype, sname)))
        except Exception:
            pass
        try:
            for n, r in C.M.MATERIALS.items():
                if n.startswith("-") or n.startswith("("):
                    continue
                tip = ", ".join(x for x in (("Dichte %g kg/dm³" % r["rho"]) if r.get("rho") else "",
                                            ("E %g N/mm²" % r["E"]) if r.get("E") else "") if x)
                out.append(("Werkstoffe", r.get("cat", "") or "Sonstige", n, "mat", n, tip or n))
        except Exception:
            pass
        try:
            for nr, nm, base in C.DR.stamp_list():
                cat = re.sub(r"\d+$", "", nr).strip() or "Stempel"
                out.append(("AV-Stempel (Zeichnung)", "AV-Stempel", "%s %s" % (nr, nm), "stamp", base,
                            "Doppelklick: neue Zeichnung mit diesem Stempel - jeder Klick aufs Blatt setzt einen"))
        except Exception:
            pass
        return out

    def fill(self):
        q = self.search.text().lower().strip()
        open_ = set()
        for a in range(self.tree.topLevelItemCount()):
            top = self.tree.topLevelItem(a)
            if top.isExpanded():
                open_.add((top.data(0, ROLE_DATA),))
            for b in range(top.childCount()):
                if top.child(b).isExpanded():
                    open_.add((top.data(0, ROLE_DATA), top.child(b).data(0, ROLE_DATA)))
        self.tree.clear()
        allent = self.entries()
        keyed = {"%s|%s" % (e[3], e[4]): e for e in allent}
        if not q:
            for which, title in (("favoriten", "Favoriten"), ("zuletzt", "Zuletzt verwendet")):
                hits = [keyed[k] for k in self.marks(which) if k in keyed]
                if hits:
                    root = QTreeWidgetItem(self.tree, ["%s  (%d)" % (title, len(hits))])
                    root.setFont(0, _bold())
                    root.setForeground(0, QBrush(QColor("#FF9F0A" if which == "favoriten" else "#0A84FF")))
                    root.setData(0, ROLE_DATA, title)
                    for e in hits:
                        self._item(root, e)
                    root.setExpanded((title,) in open_ or which == "favoriten")
        secs = {}
        for e in allent:
            sec, cat, label = e[0], e[1], e[2]
            if q and not all(w in ("%s %s %s %s" % (sec, cat, label, e[5])).lower() for w in q.split()):
                continue
            if sec not in secs:
                r = QTreeWidgetItem(self.tree, [sec])
                r.setFont(0, _bold())
                if sec == "Meine Bauteile":
                    r.setForeground(0, QBrush(QColor("#30A14E")))
                r.setData(0, ROLE_DATA, sec)
                secs[sec] = [r, {}, 0]
            r, cats, _n = secs[sec]
            if cat not in cats:
                c = QTreeWidgetItem(r, [cat])
                c.setFont(0, _bold())
                c.setData(0, ROLE_DATA, cat)
                cats[cat] = [c, 0]
            cats[cat][1] += 1
            secs[sec][2] += 1
            self._item(cats[cat][0], e)
        for sec, (r, cats, n) in secs.items():
            r.setText(0, "%s  (%d)" % (sec, n))
            r.setExpanded(bool(q) or (sec,) in open_)
            for cat, (c, k) in cats.items():
                c.setText(0, "%s  (%d)" % (cat, k))
                c.setExpanded((bool(q) and n < 60) or (sec, cat) in open_)
        if not secs and not q:
            QTreeWidgetItem(self.tree, ["(Bibliothek leer)"])

    def _item(self, parent, e):
        it = QTreeWidgetItem(parent, [e[2]])
        it.setData(0, ROLE_KIND, e[3])
        it.setData(0, ROLE_DATA, e[4])
        it.setToolTip(0, e[5])
        return it

    # ---- use an entry
    def use(self, it, _col=0):
        kind, data = it.data(0, ROLE_KIND), it.data(0, ROLE_DATA)
        if not kind:
            return
        cad = self.shell.cad
        self.remember("%s|%s" % (kind, data))
        self.shell.show_mode("cad")
        if kind == "prof":
            ftype, sname, name = json.loads(data)
            p = dict(self.shell.C.PROF.PRESETS[ftype][sname][name])
            cad.add_feature(ftype, preset=p)
        elif kind == "mat":
            cad._fill_materials(cad.doc.meta.get("werkstoff"))
            cad.c_mat.setCurrentText(data)
            if cad.doc.meta.get("werkstoff") != data:
                cad._meta_changed()
            cad.statusBar().showMessage("Werkstoff: %s" % data, 6000)
        elif kind == "part":
            cad.open_path(data)
        elif kind == "stamp":
            self.stamp(data)
        self.fill()

    def drawing_dialog(self):
        DRU = self.shell.C.DRU
        for w in QApplication.topLevelWidgets():
            if isinstance(w, DRU.DrawingDialog) and w.isVisible():
                return w
        return None

    def stamp(self, base):
        """v1.1.1: the drawing window is modal - a stamp from the library opens the drawing with the stamp tool ready
        (open drawing in front = set it there; otherwise a new drawing with an empty sheet)"""
        d = self.drawing_dialog()
        new = d is None
        if new:
            d = self.shell.cad.new_drawing(run=False)
            if d is None:
                return
        old = d.stamp_cur
        d.stamp_cur = (base, old[1] if old else "Schwarz", old[2] if old else 10.0, old[3] if old else 0.0)
        keep = d.pick_stamp
        d.pick_stamp = lambda: True                   # stamp already chosen here - no extra selection window
        try:
            d.canvas.set_tool("stamp")
            d.acts["stamp"].setChecked(True)
        finally:
            d.pick_stamp = keep
        try:
            d.hint("Stempel gewählt - auf das Blatt klicken, jeder Klick setzt einen weiteren, Esc beendet.")
        except Exception:
            pass
        if new:
            d.exec()
        else:
            d.raise_()
            d.activateWindow()

    # ---- context menu
    def menu(self, pos):
        it = self.tree.itemAt(pos)
        m = QMenu(self)
        if it is not None and it.data(0, ROLE_KIND):
            kind, data = it.data(0, ROLE_KIND), it.data(0, ROLE_DATA)
            key = "%s|%s" % (kind, data)
            m.addAction({"prof": "Als Profil einfügen", "mat": "Als Werkstoff setzen", "part": "Öffnen",
                         "stamp": "Neue Zeichnung mit diesem Stempel"}[kind], lambda: self.use(it))
            if kind == "part":
                m.addAction("In die Baugruppe einfügen", lambda: self.to_asm(data))
                m.addAction("Umbenennen ...", lambda: self.rename(data))
                m.addAction("Aus der Bibliothek löschen", lambda: self.delete(data))
                m.addAction("Ordner im Explorer zeigen", lambda: self.explore(os.path.dirname(data)))
            fav = self.marks("favoriten")
            m.addAction("Aus den Favoriten entfernen" if key in fav else "Zu den Favoriten", lambda: self.fav(key))
            m.addSeparator()
        m.addAction("+ Eigenes Bauteil anlegen ...", self.new_part)
        m.addAction("Bauteil-Datei in die Bibliothek ...", self.add_file)
        m.addAction("Werkstoff-Bibliothek ...", self.shell.cad.material_library)
        m.addAction("Bibliotheksordner öffnen", lambda: self.explore(part_dir(data_dir())))
        m.addSeparator()
        m.addAction("Alles aufklappen", self.tree.expandAll)
        m.addAction("Alles zuklappen", self.tree.collapseAll)
        m.exec(self.tree.viewport().mapToGlobal(pos))

    def fav(self, key):
        v = self.marks("favoriten")
        v.remove(key) if key in v else v.append(key)
        self.set_marks("favoriten", v)
        self.fill()

    def explore(self, d):
        from PySide6.QtGui import QDesktopServices
        QDesktopServices.openUrl(QUrl.fromLocalFile(d))

    def to_asm(self, path):
        cad = self.shell.cad
        if getattr(cad, "asm_win", None) is None:
            cad.open_assembly()
        cad.asm_win.add_file(path)

    def _ask_cat(self):
        pd = part_dir(data_dir())
        cats = sorted({os.path.relpath(r, pd) for r, _d, _f in os.walk(pd)} - {"."}) or ["Allgemein"]
        c, ok = QInputDialog.getItem(self, "Bibliothek", "Kategorie (neu eintippen = neue Kategorie):", cats, 0, True)
        if not ok:
            return None
        c = re.sub(r'[<>:"|?*]', "_", c.strip()) or "Allgemein"
        d = os.path.join(pd, c)
        os.makedirs(d, exist_ok=True)
        return d

    def new_part(self):
        cad = self.shell.cad
        if not getattr(cad.doc, "features", None):
            return self.add_file()
        name = cad.doc.meta.get("benennung") or (os.path.splitext(os.path.basename(cad.doc.path))[0]
                                                if getattr(cad.doc, "path", None) else "Bauteil")
        name, ok = QInputDialog.getText(self, "Eigenes Bauteil", "Name in der Bibliothek:", text=name)
        if not ok or not name.strip():
            return
        d = self._ask_cat()
        if not d:
            return
        path = os.path.join(d, re.sub(r'[\\/<>:"|?*]', "_", name.strip()) + ".pacad")
        if os.path.exists(path) and QMessageBox.question(self, "Bibliothek", "'%s' gibt es schon - ersetzen?" % name) != QMessageBox.Yes:
            return
        keep = getattr(cad.doc, "path", None)
        cad.doc.save(path)
        try:
            cad.doc.path = keep                       # the open part stays where it was
        except Exception:
            pass
        self.fill()
        cad.statusBar().showMessage("In der Bibliothek: %s" % path, 8000)

    def add_file(self):
        from PySide6.QtWidgets import QFileDialog
        fs, _ = QFileDialog.getOpenFileNames(self, "Bauteile in die Bibliothek", os.path.expanduser("~"),
                                             "CAD (*.pacad *.pacadasm *.step *.stp *.ipt *.iam *.dxf *.dwg);;Alle Dateien (*)")
        if not fs:
            return
        d = self._ask_cat()
        if not d:
            return
        for f in fs:
            shutil.copy2(f, os.path.join(d, os.path.basename(f)))
        self.fill()

    def _move_marks(self, old, new=None):
        """favourites / recently used follow a renamed part, a deleted one leaves them"""
        for which in ("favoriten", "zuletzt"):
            v = []
            for k in self.marks(which):
                if k == "part|" + old:
                    if new:
                        v.append("part|" + new)
                else:
                    v.append(k)
            self.set_marks(which, v)

    def rename(self, path):
        n, ok = QInputDialog.getText(self, "Umbenennen", "Neuer Name:", text=os.path.splitext(os.path.basename(path))[0])
        if ok and n.strip():
            new = os.path.join(os.path.dirname(path), re.sub(r'[\\/<>:"|?*]', "_", n.strip()) + os.path.splitext(path)[1])
            if os.path.exists(new) and os.path.normcase(new) != os.path.normcase(path):
                QMessageBox.warning(self, "Bibliothek", "'%s' gibt es in dieser Kategorie schon." % os.path.basename(new))
                return
            os.replace(path, new)
            self._move_marks(path, new)
            self.fill()

    def delete(self, path):
        if QMessageBox.question(self, "Bibliothek", "'%s' aus der Bibliothek löschen?" % os.path.basename(path)) == QMessageBox.Yes:
            os.remove(path)
            self._move_marks(path)
            self.fill()


class LibraryDock(QDockWidget):
    """the library of PA SchemaCAD in the Konstruktion area"""

    def __init__(self, shell):
        super().__init__("Bibliothek", shell.cad)
        self.shell = shell
        self.setObjectName("dock_lib")
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.holder = QWidget()                       # takes the library panel of the Schematic part
        QVBoxLayout(self.holder).setContentsMargins(0, 0, 0, 0)
        self.hint = QLabel("Geräte und Module: Doppelklick setzt das Gerät in den Schaltplan.")
        self.hint.setWordWrap(True)
        self.hint.setStyleSheet("color:#8e8e93; padding:2px 6px;")
        self.holder.layout().addWidget(self.hint)
        self.cadlib = CadLibrary(shell)
        self.tabs.addTab(self.holder, "Geräte && Module")
        self.tabs.addTab(self.cadlib, "Konstruktion")
        self.setWidget(self.tabs)
        self.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetClosable)
        self.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.setMinimumWidth(110)
        self.panel = None
        try:
            self.tabs.setCurrentIndex(int(self.cadlib.st.value("tab", 1)))
        except (TypeError, ValueError):
            pass
        self.tabs.currentChanged.connect(lambda i: self.cadlib.st.setValue("tab", i))

    def take_panel(self):
        """the very library panel of the Schematic part comes over (when the Konstruktion area is shown)"""
        sch = self.shell.sch
        d = getattr(sch, "d_lib", None)
        if d is None or self.panel is not None:
            return
        w = d.widget()
        if w is None:
            return
        self.panel = w
        d.setWidget(QWidget())
        self.holder.layout().addWidget(w)
        w.show()

    def give_back(self):
        sch = self.shell.sch
        if self.panel is None or getattr(sch, "d_lib", None) is None:
            return
        self.holder.layout().removeWidget(self.panel)
        old = sch.d_lib.widget()
        sch.d_lib.setWidget(self.panel)
        self.panel.show()
        self.panel = None
        if old is not None:
            old.deleteLater()


def install(shell):
    """add the library dock to the Konstruktion area; called once after the window is built"""
    cad, C = shell.cad, shell.C
    dock = LibraryDock(shell)
    cad.addDockWidget(Qt.LeftDockWidgetArea, dock)
    try:
        cad.tabifyDockWidget(cad.docks["browser"], dock)
        cad.docks["browser"].raise_()
    except Exception:
        pass
    cad.docks["lib"] = dock
    dock.setContextMenuPolicy(Qt.CustomContextMenu)
    dock.customContextMenuRequested.connect(lambda pos: cad._dock_menu("lib", pos))
    dock.setToolTip("Titelleiste ziehen = verschieben (links/rechts/oben/unten), Doppelklick = lösen/andocken,\n"
                    "Rand zwischen den Fenstern ziehen = Breite ändern, Rechtsklick Titelleiste = Menü")
    try:                                              # layout of the last session again, now with the library
        s = cad.settings.value("state")
        if s is not None and int(cad.settings.value("state_ver", 0) or 0) == C.STATE_VER:
            cad.settings.setValue("state_restoring", "1")     # 2.0.1: crash marker, see pacad_main
            cad.settings.sync()
            cad.restoreState(s, C.STATE_VER)
            cad.settings.setValue("state_restoring", "0")
            cad.settings.sync()
    except Exception:
        cad.settings.setValue("state_restoring", "0")
    # library panel: double click in the Konstruktion area -> device into the plan
    sch = shell.sch
    if getattr(sch, "tree", None) is not None:
        def dbl(it, col):
            if shell.mode == "cad" and it.data(0, Qt.UserRole) is not None:
                from PySide6.QtCore import QTimer
                QTimer.singleShot(0, lambda: shell.show_mode("sch"))
        sch.tree.itemDoubleClicked.connect(dbl)
    try:                                              # menu entry Ansicht > Bibliothek
        for a in cad.menuBar().actions():
            if a.menu() is not None and a.text().replace("&", "").startswith("Ansicht"):
                a.menu().addSeparator()
                act = dock.toggleViewAction()
                act.setText("Bibliothek")
                act.setShortcut("Ctrl+B") if not any(x.shortcut().toString() == "Ctrl+B" for x in cad.findChildren(type(act))) else None
                a.menu().addAction(act)
                break
    except Exception:
        pass
    return dock
