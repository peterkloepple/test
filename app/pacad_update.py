# -*- coding: utf-8 -*-
# ==========================================================================
# PA SchemaCAD - pacad_update.py
# Version : 5.0.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Updates einspielen wie bei PA Schematic / PA Rechnung.
#           Die EXE (Starter PA_CAD_Start.py) wird nur einmal gebaut. Neue
#           Versionen kommen als Update-Datei PA_SchemaCAD_vX.Y.Z.pcupdate (ZIP mit
#           update.json, Programm, Modulen und Handbuch). Sie werden nach
#           Dokumente\PA SchemaCAD\Programm\vX.Y.Z entpackt; der Starter startet
#           immer die aktive Version und faellt bei einem Fehlstart auf die
#           vorherige zurueck.
# ==========================================================================
import os
import sys
import json
import time
import shutil
import zipfile
import hashlib
import subprocess
import importlib.util

FORMAT = "PA-SchemaCAD-Update"
EXT = ".pscupdate"
KEEP = 3                      # newest versions kept besides active + previous


# ---------------------------------------------------------------- paths
def documents():
    home = os.path.expanduser("~")
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)   # CSIDL_PERSONAL
            if buf.value:
                return buf.value
        except Exception:
            pass
    d = os.path.join(home, "Documents")
    return d if os.path.isdir(d) else home


def home_dir(create=True):
    """Dokumente\\PA SchemaCAD\\Programm - installed versions, start.json, start log."""
    base = os.environ.get("PA_CAD_DATEN") or os.path.join(documents(), "PA SchemaCAD")   # setup: chosen data folder
    p = os.path.join(base, "Programm")
    if create:
        os.makedirs(p, exist_ok=True)
    return p


def state_path():
    return os.path.join(home_dir(), "start.json")


def load_state():
    try:
        with open(state_path(), encoding="utf-8") as f:
            st = json.load(f)
            if isinstance(st, dict):
                return st
    except Exception:
        pass
    return {"active": "eingebaut", "pinned": False, "defekt": [], "pending": None, "previous": "eingebaut"}


def save_state(st):
    tmp = state_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, state_path())


# ---------------------------------------------------------------- versions
def vtuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0,)


def running_version():
    return os.environ.get("PA_CAD_VERSION", "")


def starter_version():
    return os.environ.get("PA_CAD_STARTER_VER", "")


def origin():
    return os.environ.get("PA_CAD_HERKUNFT", "ohne Starter")


def installed_versions():
    """[(version, folder, state)] of all versions in the program folder, newest first."""
    st = load_state()
    out = []
    h = home_dir()
    for n in os.listdir(h):
        p = os.path.join(h, n)
        if n.startswith("v") and os.path.isdir(p) and os.path.isfile(os.path.join(p, "update.json")):
            ver = n[1:]
            state = "gesperrt" if ver in st.get("defekt", []) else ("aktiv" if st.get("active") == ver else "vorhanden")
            out.append((ver, p, state))
    out.sort(key=lambda t: vtuple(t[0]), reverse=True)
    return out


# ---------------------------------------------------------------- find update files
def search_dirs():
    home = os.path.expanduser("~")
    dirs = [os.path.join(home, "Downloads"), os.path.join(home, "Desktop"), os.path.join(home, "OneDrive", "Desktop")]
    sp = os.environ.get("PA_CAD_STARTER_PFAD", "")
    if sp:
        dirs.append(os.path.dirname(sp))
    dirs.append(os.path.dirname(os.path.abspath(__file__)))
    seen, out = set(), []
    for d in dirs:
        d = os.path.normcase(os.path.abspath(d))
        if d not in seen and os.path.isdir(d):
            seen.add(d)
            out.append(d)
    return out


def read_info(path):
    """update.json of an update file or None."""
    try:
        with zipfile.ZipFile(path) as z:
            info = json.loads(z.read("update.json").decode("utf-8"))
        return info if info.get("format") == FORMAT else None
    except Exception:
        return None


def find_updates(newer_than=None):
    """[(version, path, info)] of update files newer than the running version, newest first."""
    cur = vtuple(newer_than or running_version() or "0")
    out = {}
    for d in search_dirs():
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if not n.lower().endswith(EXT):
                continue
            p = os.path.join(d, n)
            info = read_info(p)
            if info and vtuple(info.get("version")) > cur:
                v = info["version"]
                if v not in out or os.path.getmtime(p) > os.path.getmtime(out[v][1]):
                    out[v] = (v, p, info)
    return sorted(out.values(), key=lambda t: vtuple(t[0]), reverse=True)


# ---------------------------------------------------------------- check + install
class UpdateError(Exception):
    pass


def verify(path):
    """Check an update file completely; returns its info dict or raises UpdateError."""
    if not zipfile.is_zipfile(path):
        raise UpdateError("Keine Update-Datei für PA SchemaCAD (kein ZIP).")
    with zipfile.ZipFile(path) as z:
        try:
            info = json.loads(z.read("update.json").decode("utf-8"))
        except Exception:
            raise UpdateError("Keine Update-Datei für PA SchemaCAD (update.json fehlt).")
        if info.get("format") != FORMAT:
            raise UpdateError("Keine Update-Datei für PA SchemaCAD.")
        ver = info.get("version", "")
        cur = running_version()
        if cur and vtuple(ver) <= vtuple(cur):
            raise UpdateError("Version %s ist nicht neuer als die laufende Version %s." % (ver, cur))
        need = info.get("min_starter", "1.0.0")
        if starter_version() and vtuple(starter_version()) < vtuple(need):
            raise UpdateError("Dieses Update braucht den Starter %s (vorhanden: %s).\n"
                              "Bitte die EXE einmal neu bauen (PA_SchemaCAD_EXE_bauen.bat)." % (need, starter_version()))
        names = set(z.namelist())
        files = info.get("files", {})
        for n, sha in files.items():
            if n.startswith(("/", "\\")) or ".." in n.replace("\\", "/").split("/") or ":" in n:
                raise UpdateError("Update-Datei enthält ungültige Pfade.")
            if n not in names:
                raise UpdateError("Update-Datei unvollständig: %s fehlt." % n)
            data = z.read(n)
            if hashlib.sha256(data).hexdigest() != sha:
                raise UpdateError("Update-Datei ist beschädigt (%s)." % n)
            if n.endswith(".py"):
                try:
                    compile(data, n, "exec")
                except SyntaxError as e:
                    raise UpdateError("Update-Datei fehlerhaft (%s, Zeile %s) - nicht eingespielt." % (n, e.lineno))
        main = info.get("main", "")
        if main not in files:
            raise UpdateError("Update-Datei widersprüchlich: Hauptprogramm fehlt.")
        if ('VERSION = "%s"' % ver).encode() not in z.read(main):
            raise UpdateError("Update-Datei widersprüchlich: Versionsnummer im Programm passt nicht.")
    missing = []
    for mod in info.get("needs", []):
        try:
            if importlib.util.find_spec(mod) is None:
                missing.append(mod)
        except Exception:
            missing.append(mod)
    if missing:
        raise UpdateError("Dieses Update braucht Bibliotheken, die in deiner EXE fehlen: %s\n"
                          "Bitte die EXE einmal neu bauen (PA_SchemaCAD_EXE_bauen.bat)." % ", ".join(missing))
    return info


def install(path):
    """Verify and unpack into the program folder, make it the active version. Returns the version."""
    info = verify(path)
    ver = info["version"]
    h = home_dir()
    dst = os.path.join(h, "v" + ver)
    tmp = dst + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    with zipfile.ZipFile(path) as z:
        for n in list(info["files"]) + ["update.json"]:
            target = os.path.join(tmp, *n.replace("\\", "/").split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as f:
                f.write(z.read(n))
    shutil.rmtree(dst, ignore_errors=True)
    os.replace(tmp, dst)
    st = load_state()
    if st.get("active") != ver:
        st["previous"] = st.get("active", "eingebaut")
    st["active"] = ver
    st["pinned"] = False
    st["pending"] = {"version": ver, "tries": 0}
    st["defekt"] = [v for v in st.get("defekt", []) if v != ver]
    save_state(st)
    _cleanup(st)
    return ver


def _cleanup(st):
    keep = {st.get("active"), st.get("previous")}
    vers = installed_versions()
    for i, (v, p, _s) in enumerate(vers):
        if v in keep or i < KEEP:
            continue
        shutil.rmtree(p, ignore_errors=True)


def activate(ver):
    """Switch to an installed version or 'eingebaut' (stays even if the EXE is newer)."""
    st = load_state()
    if st.get("active") != ver:
        st["previous"] = st.get("active", "eingebaut")
    st["active"] = ver
    st["pinned"] = True
    st["defekt"] = [v for v in st.get("defekt", []) if v != ver]
    st["pending"] = None if ver == "eingebaut" else {"version": ver, "tries": 0}
    save_state(st)


def mark_ok():
    """Called by the program a few seconds after the window is up: start was fine."""
    try:
        st = load_state()
        if st.get("pending"):
            st["pending"] = None
            save_state(st)
    except Exception:
        pass


def can_restart():
    return bool(os.environ.get("PA_CAD_STARTER_PFAD")) or getattr(sys, "frozen", False)


def restart():
    """Start the starter again (it picks the active version) - caller quits afterwards."""
    sp = os.environ.get("PA_CAD_STARTER_PFAD", "")
    if getattr(sys, "frozen", False):
        cmd = [sys.executable]
    elif sp:
        cmd = [sys.executable, sp]
    else:
        return False
    env = dict(os.environ)
    for k in ("PA_CAD_HINWEIS", "PA_CAD_VERSION", "PA_CAD_HERKUNFT", "_MEIPASS2", "_PYI_APPLICATION_HOME_DIR",
              "_PYI_ARCHIVE_FILE", "_PYI_PARENT_PROCESS_LEVEL"):
        env.pop(k, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"     # new EXE must unpack its own files (Qt plugins)
    kw = {"close_fds": True, "env": env, "cwd": os.path.dirname(sp) if sp and os.path.isfile(sp) else None}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200    # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    subprocess.Popen(cmd, **kw)
    return True


# ---------------------------------------------------------------- dialog (Qt)
def _qt():
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
                                   QTableWidgetItem, QHeaderView, QFileDialog, QMessageBox, QGroupBox)
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtCore import QUrl
    return locals()


def make_dialog(win):
    """Hilfe > Info und Update (F12). win must offer maybe_save() and close()."""
    Q = _qt()
    Qt, QDialog, QVBoxLayout, QHBoxLayout, QLabel = Q["Qt"], Q["QDialog"], Q["QVBoxLayout"], Q["QHBoxLayout"], Q["QLabel"]
    QPushButton, QTableWidget, QTableWidgetItem = Q["QPushButton"], Q["QTableWidget"], Q["QTableWidgetItem"]
    QHeaderView, QFileDialog, QMessageBox, QGroupBox = Q["QHeaderView"], Q["QFileDialog"], Q["QMessageBox"], Q["QGroupBox"]

    class UpdateDialog(QDialog):
        def __init__(self):
            super().__init__(win)
            self.setWindowTitle("Info und Update - PA SchemaCAD")
            self.resize(760, 600)
            v = QVBoxLayout(self)
            self.head = QLabel()
            self.head.setTextInteractionFlags(Qt.TextSelectableByMouse)
            self.head.setWordWrap(True)
            v.addWidget(self.head)
            g1 = QGroupBox("Gefundene Update-Dateien (Downloads, Desktop, Programmordner)")
            v1 = QVBoxLayout(g1)
            self.tf = QTableWidget(0, 3)
            self.tf.setHorizontalHeaderLabels(["Version", "Neu", "Datei"])
            self.tf.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
            self.tf.verticalHeader().setVisible(False)
            self.tf.setSelectionBehavior(QTableWidget.SelectRows)
            self.tf.setEditTriggers(QTableWidget.NoEditTriggers)
            v1.addWidget(self.tf)
            h1 = QHBoxLayout()
            self.b_inst = QPushButton("Markiertes Update jetzt einspielen")
            self.b_inst.setStyleSheet("background:#0a84ff; color:white; font-weight:bold;")
            self.b_inst.clicked.connect(self._inst_sel)
            self.b_pick = QPushButton("Update-Datei auswählen ...")
            self.b_pick.clicked.connect(self._pick)
            h1.addWidget(self.b_inst)
            h1.addWidget(self.b_pick)
            h1.addStretch(1)
            v1.addLayout(h1)
            v.addWidget(g1)
            g2 = QGroupBox("Versionen auf diesem Rechner")
            v2 = QVBoxLayout(g2)
            self.tv = QTableWidget(0, 3)
            self.tv.setHorizontalHeaderLabels(["Version", "Eingespielt", "Zustand"])
            self.tv.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
            self.tv.setColumnWidth(0, 170)
            self.tv.verticalHeader().setVisible(False)
            self.tv.setSelectionBehavior(QTableWidget.SelectRows)
            self.tv.setEditTriggers(QTableWidget.NoEditTriggers)
            v2.addWidget(self.tv)
            h2 = QHBoxLayout()
            self.b_act = QPushButton("Markierte Version aktivieren")
            self.b_act.clicked.connect(self._act)
            self.b_dir = QPushButton("Programmordner öffnen")
            self.b_dir.clicked.connect(lambda: Q["QDesktopServices"].openUrl(Q["QUrl"].fromLocalFile(home_dir())))
            h2.addWidget(self.b_act)
            h2.addWidget(self.b_dir)
            h2.addStretch(1)
            v2.addLayout(h2)
            v.addWidget(g2)
            hb = QHBoxLayout()
            hb.addStretch(1)
            self.b_close = QPushButton("Schließen")
            self.b_close.clicked.connect(self.accept)
            hb.addWidget(self.b_close)
            v.addLayout(hb)
            self.refresh()

        def refresh(self):
            st = load_state()
            self.head.setText(
                "<b>PA SchemaCAD %s</b> &nbsp; Autor: T. Pfeiffer<br>"
                "Läuft als: %s &nbsp;|&nbsp; Starter: %s<br>"
                "Programmordner: %s<br>"
                "<span style='color:#8e96a6'>Update-Dateien <i>PA_SchemaCAD_vX.Y.Z%s</i> in Downloads oder auf den Desktop legen "
                "oder auf das Programmfenster ziehen. Deine Bauteile, Baugruppen und Einstellungen bleiben unberührt.</span>"
                % (running_version() or "?", origin(), starter_version() or "nicht vorhanden",
                   home_dir(), EXT))
            self.found = find_updates()
            self.tf.setRowCount(len(self.found))
            for r, (ver, p, info) in enumerate(self.found):
                for c, t in enumerate((ver, "; ".join(info.get("neu", []))[:200], p)):
                    it = QTableWidgetItem(t)
                    it.setToolTip(t)
                    self.tf.setItem(r, c, it)
            if self.found:
                self.tf.selectRow(0)
            self.b_inst.setEnabled(bool(self.found))
            vers = [("eingebaut", "", "aktiv" if st.get("active", "eingebaut") == "eingebaut" else "vorhanden")]
            vers += [(v, time.strftime("%d.%m.%Y %H:%M", time.localtime(os.path.getmtime(p))), s)
                     for v, p, s in installed_versions()]
            self.vers = vers
            self.tv.setRowCount(len(vers))
            for r, (v, d, s) in enumerate(vers):
                for c, t in enumerate(("Eingebaut in der EXE" if v == "eingebaut" else v, d, s)):
                    self.tv.setItem(r, c, QTableWidgetItem(t))

        def _inst_sel(self):
            r = self.tf.currentRow()
            if 0 <= r < len(self.found):
                self.install(self.found[r][1])

        def _pick(self):
            p, _ = QFileDialog.getOpenFileName(self, "Update-Datei wählen", os.path.join(os.path.expanduser("~"), "Downloads"),
                                               "PA SchemaCAD Update (*%s)" % EXT)
            if p:
                self.install(p)

        def install(self, path):
            try:
                info = verify(path)
            except UpdateError as e:
                QMessageBox.warning(self, "Update", str(e))
                return
            neu = "\n".join("- " + x for x in info.get("neu", [])[:12])
            if QMessageBox.question(self, "Update einspielen",
                                    "PA SchemaCAD %s einspielen?\n\n%s\n\nDanach startet das Programm neu."
                                    % (info["version"], neu)) != QMessageBox.Yes:
                return
            if hasattr(win, "maybe_save") and not win.maybe_save():
                return
            try:
                ver = install(path)
            except (UpdateError, OSError) as e:
                QMessageBox.warning(self, "Update", "Nicht eingespielt:\n%s" % e)
                return
            self._restart("Version %s ist eingespielt." % ver)

        def _act(self):
            r = self.tv.currentRow()
            if not 0 <= r < len(self.vers):
                return
            v = self.vers[r][0]
            if QMessageBox.question(self, "Version aktivieren", "%s aktivieren und neu starten?"
                                    % ("Die eingebaute Version" if v == "eingebaut" else "Version " + v)) != QMessageBox.Yes:
                return
            if hasattr(win, "maybe_save") and not win.maybe_save():
                return
            activate(v)
            self._restart("Aktiviert.")

        def _restart(self, msg):
            if restart():
                if hasattr(win, "mark_dirty"):
                    win.mark_dirty(False)
                self.accept()
                from PySide6.QtWidgets import QApplication
                QApplication.quit()
            else:
                QMessageBox.information(self, "Update", msg + "\nBitte PA SchemaCAD neu starten (PA_SchemaCAD.exe, Startmenü oder Desktop-Symbol).")
                self.refresh()

    return UpdateDialog()


def startup_check(win):
    """After start: show the starter's note, offer a found update file."""
    from PySide6.QtWidgets import QMessageBox
    hint = os.environ.pop("PA_CAD_HINWEIS", "")
    if hint:
        QMessageBox.warning(win, "Update", hint)
    try:
        f = find_updates()
    except Exception:
        f = []
    if not f:
        return
    ver, path, info = f[0]
    st = load_state()
    if ver in st.get("defekt", []) or ver in st.get("abgelehnt", []):
        return
    r = QMessageBox.question(win, "Update gefunden",
                             "Update-Datei für PA SchemaCAD %s gefunden:\n%s\n\nJetzt einspielen?" % (ver, path),
                             QMessageBox.Yes | QMessageBox.No)
    if r == QMessageBox.Yes:
        make_dialog(win).install(path)
    else:
        st.setdefault("abgelehnt", []).append(ver)
        save_state(st)
