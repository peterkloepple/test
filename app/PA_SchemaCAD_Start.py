# -*- coding: utf-8 -*-
# ==========================================================================
# PA SchemaCAD - Starter
# Version : 2.1.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Diese Datei wird zur EXE (PA_SchemaCAD.exe, PA_SchemaCAD_EXE_bauen.bat) und wird auch
# von PA_SchemaCAD_starten.bat benutzt. Sie startet das eigentliche Programm:
#   - die eingebaute Version (in der EXE bzw. im Ordner dieser Datei) oder
#   - eine neuere Version, die per Update-Datei (*.pscupdate) eingespielt
#     wurde und unter Dokumente\PA SchemaCAD\Programm\vX.Y.Z liegt.
# So wird die EXE nur einmal gebaut. Startet eine eingespielte Version nicht,
# sperrt der Starter sie und startet die vorherige.
# v2.0.0: PA SchemaCAD 2.0.0 is a real Windows program: the setup installs PA_SchemaCAD.exe (this starter,
#         frozen with everything inside) - no Python and no other software needed on the PC.
#         - the product key pacad_key.py next to the EXE counts (written by the setup / Produktkey tool)
#         - "PA_SchemaCAD.exe some_script.py args" runs a script inside the EXE (helper processes of the
#           program, e.g. reading Inventor files in a separate process; automatic tests)
# v2.0.1: hard crashes (Qt, VTK, OpenCascade) are written to Dokumente\PA SchemaCAD\Programm\absturz.log
# ==========================================================================
import os
import sys
import re
import json
import time
import traceback
import importlib.abc
import importlib.util

STARTER_VERSION = "2.1.0"

if False:  # noqa - only for PyInstaller: collect everything the program needs
    import pacad_model, pacad_sketch, pacad_sketch_ui, pacad_drawing, pacad_drawing_ui  # noqa
    import pacad_io, pacad_link, pacad_asm, pacad_asm_ui, pacad_inventor, pacad_profiles, pacad_update, pacad_sheet, pacad_project  # noqa
    import PySide6.QtWidgets, PySide6.QtGui, PySide6.QtCore, PySide6.QtPrintSupport  # noqa
    import vtkmodules.qt.QVTKRenderWindowInteractor, vtkmodules.vtkRenderingOpenGL2  # noqa
    import vtkmodules.vtkInteractionStyle, vtkmodules.vtkRenderingAnnotation, vtkmodules.vtkInteractionWidgets  # noqa
    import vtkmodules.vtkFiltersSources, vtkmodules.vtkFiltersCore, vtkmodules.vtkIOImage  # noqa
    import matplotlib.backends.backend_qtagg, matplotlib.backends.backend_agg, matplotlib.backends.backend_pdf  # noqa
    import cadquery, OCP, ezdxf, qrcode, numpy  # noqa
    import pacad_bom, pacad_measure, pacad_dienst, pacad_ipt, pacad_main  # noqa
    import PySide6.QtSvg, openpyxl, pypdf, sqlite3, ipaddress, heapq, html, urllib.request, webbrowser, queue, ssl  # noqa - Schaltplan-Teil
    import zstandard, uuid, logging, string, struct, zlib, codecs, hashlib, subprocess, types, datetime  # noqa
    import csv, zipfile, base64, tempfile, shutil, threading, http.server, xml.sax.saxutils  # noqa
    import PySide6.QtPdf, ast, bisect, gc, socket, concurrent.futures, xml.etree.ElementTree, importlib.util  # noqa - Schaltplan-Teil 4.16


def builtin_dir():
    if getattr(sys, "frozen", False):
        return os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(sys.executable)), "programm")
    return os.path.dirname(os.path.abspath(__file__))


def vtuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0,)


def main_file(folder):
    """Highest PA_SchemaCAD_vX.Y.Z.py in folder -> (version, path) or None."""
    best = None
    try:
        names = os.listdir(folder)
    except OSError:
        return None
    for n in names:
        m = re.fullmatch(r"PA_SchemaCAD_v(\d+\.\d+\.\d+)\.py", n)
        if m and (best is None or vtuple(m.group(1)) > vtuple(best[0])):
            best = (m.group(1), os.path.join(folder, n))
    return best


def exe_dir():
    return os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))


def key_armed(path):
    """True if pacad_key.py at path carries a real product key (not the zero placeholder)"""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
    except OSError:
        return False
    parts = re.findall(r'"([0-9a-fA-F]{8,})"', src[src.find("KEY_PARTS"):] if "KEY_PARTS" in src else src)
    return bool(parts) and any(set(p) != {"0"} for p in parts)


class KeyFinder(importlib.abc.MetaPathFinder):
    """pacad_key: the key of the version folder if it has a real key, else the one next to the EXE
    (written by the setup and by Entwicklung\\Produktkey_eintragen)"""

    def __init__(self, folder):
        self.folder = folder

    def find_spec(self, name, path=None, target=None):
        if name != "pacad_key":
            return None
        own = os.path.join(self.folder, "pacad_key.py")
        inst = os.path.join(exe_dir(), "pacad_key.py")
        if os.path.isfile(own) and key_armed(own):
            p = own
        elif os.path.isfile(inst):
            p = inst
        elif os.path.isfile(own):
            p = own
        else:
            return None
        return importlib.util.spec_from_file_location(name, p)


class FolderFinder(importlib.abc.MetaPathFinder):
    """Loads pacad_*.py from the chosen version folder before anything else
    (also before modules frozen into the EXE)."""

    def __init__(self, folder):
        self.folder = folder

    def find_spec(self, name, path=None, target=None):
        if "." in name:
            return None
        p = os.path.join(self.folder, name + ".py")
        if os.path.isfile(p):
            return importlib.util.spec_from_file_location(name, p)
        return None


def setup_dirs():
    """Folders chosen in the setup (installation.json next to the starter) -> environment,
    read by pacad_update (data/updates) and pacad_project (projects)."""
    base = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
    try:
        with open(os.path.join(base, "installation.json"), "r", encoding="utf-8") as fh:
            inst = json.load(fh) or {}
    except Exception:
        return {}
    for key, env in (("daten", "PA_CAD_DATEN"), ("projekte", "PA_CAD_PROJEKTE")):
        v = str(inst.get(key) or "").strip()
        if v and not os.environ.get(env):
            os.environ[env] = v
    return inst


def home_dir():
    sys.path.insert(0, builtin_dir())
    import pacad_update as U        # same helper the program uses
    sys.path.pop(0)
    sys.modules.pop("pacad_update", None)
    return U.home_dir(), U


def log(msg):
    try:
        h, _U = home_dir()
        with open(os.path.join(h, "start_fehler.log"), "a", encoding="utf-8") as f:
            f.write("%s  %s\n" % (time.strftime("%d.%m.%Y %H:%M:%S"), msg))
    except Exception:
        pass


def choose():
    """(version, folder, origin, note)"""
    h, U = home_dir()
    st = U.load_state()
    b = main_file(builtin_dir())
    bver = b[0] if b else "0"
    note = ""
    act = st.get("active", "eingebaut")
    pend = st.get("pending")
    if act != "eingebaut":
        folder = os.path.join(h, "v" + act)
        ok = main_file(folder) is not None and act not in st.get("defekt", [])
        if ok and pend and pend.get("version") == act:
            pend["tries"] = int(pend.get("tries", 0)) + 1
            if pend["tries"] > 2:
                ok = False
                note = ("Version %s ist zweimal nicht bis zum Fenster gestartet und wurde gesperrt. "
                        "Es läuft die vorherige Version." % act)
            st["pending"] = pend
        if not ok:
            if act not in st.get("defekt", []) and main_file(folder) is not None:
                st.setdefault("defekt", []).append(act)
            if not note:
                note = "Version %s fehlt oder ist gesperrt - es läuft die vorherige Version." % act
            prev = st.get("previous", "eingebaut")
            st["active"] = prev if prev != act else "eingebaut"
            st["pending"] = None
            U.save_state(st)
            return choose_after(st, h, bver, note)
        if not st.get("pinned") and vtuple(bver) > vtuple(act):
            # the EXE was rebuilt with a newer version
            st["active"], st["pending"] = "eingebaut", None
            U.save_state(st)
            return bver, builtin_dir(), "eingebaut", ""
        U.save_state(st)
        return act, folder, "per Update eingespielt", note
    return bver, builtin_dir(), "eingebaut", note


def choose_after(st, h, bver, note):
    act = st.get("active", "eingebaut")
    if act != "eingebaut" and act not in st.get("defekt", []):
        folder = os.path.join(h, "v" + act)
        if main_file(folder):
            return act, folder, "per Update eingespielt", note
    return bver, builtin_dir(), "eingebaut", note


def run(ver, folder, origin, note):
    mf = main_file(folder)
    if mf is None:
        raise RuntimeError("Kein Programm PA_SchemaCAD_v*.py in %s" % folder)
    os.environ["PA_CAD_STARTER_VER"] = STARTER_VERSION
    os.environ["PA_CAD_STARTER_PFAD"] = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
    os.environ["PA_CAD_VERSION"] = mf[0]
    os.environ["PA_CAD_HERKUNFT"] = origin
    if note:
        os.environ["PA_CAD_HINWEIS"] = note
    print("PA SchemaCAD Starter %s - starte Version %s (%s)" % (STARTER_VERSION, mf[0], origin))
    sys.meta_path.insert(0, FolderFinder(folder))
    sys.meta_path.insert(0, KeyFinder(folder))
    sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location("schemacad_main", mf[1])
    mod = importlib.util.module_from_spec(spec)
    sys.modules["schemacad_main"] = mod
    spec.loader.exec_module(mod)
    mod.main()


def std_streams():
    """windowed EXE: give print() the handles of the caller (pipe of a parent process), if there are any"""
    if not getattr(sys, "frozen", False) or os.name != "nt":
        return
    try:
        import ctypes
        import msvcrt
        for nr, attr, mode in ((-11, "stdout", "w"), (-12, "stderr", "w")):
            if getattr(sys, attr) is not None:
                continue
            h = ctypes.windll.kernel32.GetStdHandle(nr)
            if h in (0, -1, None):
                continue
            fd = msvcrt.open_osfhandle(h, 0)
            setattr(sys, attr, open(fd, mode, encoding="utf-8", errors="replace", buffering=1, closefd=False))
    except Exception:
        pass


def run_script(argv):
    """PA_SchemaCAD.exe [-X opt] [-u] script.py args - run a Python script inside the EXE"""
    a = list(argv)
    while a and a[0] in ("-X", "-u", "-B", "-E", "-I"):
        a = a[2:] if a[0] == "-X" else a[1:]
    script = os.path.abspath(a[0])
    ver, folder, origin, note = choose()
    sys.meta_path.insert(0, FolderFinder(folder))
    sys.meta_path.insert(0, KeyFinder(folder))
    for p in (os.path.dirname(script), folder):
        if p not in sys.path:
            sys.path.insert(0, p)
    os.environ["PA_CAD_STARTER_VER"] = STARTER_VERSION
    os.environ["PA_CAD_STARTER_PFAD"] = sys.executable
    sys.argv = [script] + a[1:]
    import runpy
    runpy.run_path(script, run_name="__main__")


_CRASH_FH = None


def crash_log():
    """write hard crashes (access violation in Qt / VTK / OpenCascade ...) with the Python stack to absturz.log"""
    global _CRASH_FH
    try:
        import faulthandler
        h, _U = home_dir()
        p = os.path.join(h, "absturz.log")
        if os.path.isfile(p) and os.path.getsize(p) > 2000000:
            os.replace(p, p + ".alt")
        _CRASH_FH = open(p, "a", encoding="utf-8")
        _CRASH_FH.write("\n==== Start %s  Starter %s ====\n" % (time.strftime("%d.%m.%Y %H:%M:%S"), STARTER_VERSION))
        _CRASH_FH.flush()
        faulthandler.enable(file=_CRASH_FH, all_threads=True)
    except Exception:
        pass


def main():
    std_streams()
    setup_dirs()
    crash_log()
    rest = [x for x in sys.argv[1:]]
    while rest and rest[0] in ("-u", "-B", "-E", "-I"):
        rest = rest[1:]
    if rest and rest[0] == "-X" and len(rest) > 2:
        rest = rest[2:]
    if rest and rest[0].lower().endswith(".py") and os.path.isfile(rest[0]):
        try:
            run_script(sys.argv[1:])
        except SystemExit:
            raise
        except BaseException:                    # helper process: report on stderr and end - never a dialog
            try:
                traceback.print_exc()
            except Exception:
                pass
            log("Hilfsskript %s:\n%s" % (rest[0], traceback.format_exc()))
            os._exit(1)
        return
    ver, folder, origin, note = choose()
    try:
        run(ver, folder, origin, note)
    except SystemExit:
        raise
    except Exception:
        tb = traceback.format_exc()
        log("Version %s (%s) startet nicht:\n%s" % (ver, origin, tb))
        if origin != "eingebaut":
            h, U = home_dir()
            st = U.load_state()
            st.setdefault("defekt", []).append(ver)
            prev = st.get("previous", "eingebaut")
            st["active"] = prev if prev != ver else "eingebaut"
            st["pending"] = None
            U.save_state(st)
            env = dict(os.environ)
            env["PA_CAD_HINWEIS"] = ("Version %s startete nicht und wurde gesperrt. Es läuft die vorherige Version.\n"
                                     "Grund siehe Dokumente\\PA SchemaCAD\\Programm\\start_fehler.log" % ver)
            env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
            import subprocess
            cmd = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(__file__)]
            subprocess.Popen(cmd, env=env, close_fds=True)
            sys.exit(1)
        raise


if __name__ == "__main__":
    main()
