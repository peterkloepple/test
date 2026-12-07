# -*- coding: utf-8 -*-
# ============================================================================
# PA Schematic - Starter
# Version : 1.0.8
# Autor   : T. Pfeiffer
# Diese Datei wird zur EXE (PA_Schematic.exe). Sie startet das eigentliche
# Programm - entweder die in der EXE eingebaute Version oder eine neuere
# Version, die per Update-Datei (*.psupdate) eingespielt wurde und unter
# Dokumente\PA Schematic\Programm liegt.
# Ab 1.0.6 auch unter Linux (Start ueber pa-schematic.sh bzw. das gebaute
# Programm dist/PA_Schematic). So muss die EXE nur einmal gebaut
# werden. Startet ein Update nicht, schaltet der Starter selbst auf die
# vorherige Version zurueck.
# 1.0.8: Selbsttest der EXE (--selbsttest <datei>): prueft, ob alle Module des Programms
#        und Qt (Fenster, PDF) in der EXE stecken - fuer den Setup-Bau.
# ============================================================================
LAUNCHER_VERSION = "1.0.8"
import sys, os, json, re, time, runpy, traceback, subprocess, datetime
# alles, was das Programm und kuenftige Updates brauchen koennen, muss in der EXE stecken:
import math, uuid, csv, copy, shutil, heapq, ipaddress, sqlite3, base64, hashlib, zipfile, ast, webbrowser  # noqa
import urllib.request, urllib.parse, urllib.error, importlib.util, http.client, http.server, ssl, socket, threading, queue  # noqa
import collections, itertools, functools, tempfile, glob, io, struct, decimal, fractions, statistics, random  # noqa
import xml.etree.ElementTree, html, html.parser, email, mimetypes, gzip, textwrap, string, locale, logging  # noqa
import platform, getpass, configparser, difflib, calendar, typing, dataclasses, enum, pathlib, fnmatch  # noqa
try:
    from PySide6 import QtCore, QtGui, QtWidgets, QtSvg, QtPrintSupport, QtNetwork  # noqa
except Exception:
    pass
try:
    import openpyxl, openpyxl.styles, openpyxl.utils  # noqa
except Exception:
    pass


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:4])


def documents_dir():
    if sys.platform.startswith("win"):
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(260)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and os.path.isdir(buf.value):
                return buf.value
        except Exception:
            pass
    home = os.path.expanduser("~")
    if sys.platform.startswith("linux"):                        # XDG: z.B. ~/Dokumente auf deutschem System
        try:
            r = subprocess.run(["xdg-user-dir", "DOCUMENTS"], capture_output=True, timeout=5)
            d = r.stdout.decode("utf-8", "replace").strip()
            if r.returncode == 0 and d and d != home and os.path.isdir(d):
                return d
        except Exception:
            pass
    for name in ("Documents", "Dokumente"):
        if os.path.isdir(os.path.join(home, name)):
            return os.path.join(home, name)
    return home


def read_json(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def write_json(p, data):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    os.replace(tmp, p)


def core_version(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(r'^VERSION\s*=\s*"([^"]+)"', f.read(200000), re.M)
        return m.group(1) if m else ""
    except Exception:
        return ""


def builtin_core():
    """das in der EXE eingebaute Programm (hoechste Version PA_Schematic_v*.py neben dem Starter)"""
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))
    best = None
    for n in os.listdir(base):
        if re.fullmatch(r"PA_Schematic_v\d+(\.\d+){1,3}\.py", n):
            v = core_version(os.path.join(base, n))
            if v and (best is None or vtuple(v) > vtuple(best[0])):
                best = (v, os.path.join(base, n))
    return best if best else ("", "")


def installed(app_dir, ver):
    d = os.path.join(app_dir, "v" + ver)
    man = read_json(os.path.join(d, "update.json"))
    fp = os.path.join(d, str((man or {}).get("main") or ""))
    return fp if man and os.path.isfile(fp) else ""


def fatal(msg):
    try:
        sys.stderr.write(msg + "\n")
    except Exception:
        pass
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, msg, "PA Schematic", 0x10)
        except Exception:
            pass
    elif sys.platform.startswith("linux") and os.environ.get("DISPLAY", os.environ.get("WAYLAND_DISPLAY")):
        lx_box(msg, True)
    sys.exit(2)


LOGF = None


def plog(msg):
    # Startprotokoll: jeder Schritt mit Uhrzeit, damit ein stiller Abbruch nachvollziehbar ist
    try:
        with open(LOGF, "a", encoding="utf-8") as f:
            f.write("%s  [%d] %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), os.getpid(), msg))
    except Exception:
        pass


def lx_box(msg, error):
    # Linux: Meldungsfenster ueber zenity oder kdialog, wenn vorhanden (sonst bleibt es bei der Konsole)
    import shutil
    try:
        if shutil.which("zenity"):
            subprocess.run(["zenity", "--error" if error else "--info", "--title=PA Schematic", "--no-markup",
                            "--text=" + msg], timeout=600)
        elif shutil.which("kdialog"):
            subprocess.run(["kdialog", "--title", "PA Schematic", "--error" if error else "--msgbox", msg], timeout=600)
    except Exception:
        pass


def py_ok(cmd, need_qt):
    # passt dieses Python (3.10 oder neuer, nicht free-threaded) und hat es PySide6?
    code = ("import sys,sysconfig\nok=sys.version_info[:2]>=(3,10) and not sysconfig.get_config_var('Py_GIL_DISABLED')\n"
            + ("import PySide6\n" if need_qt else "") + "sys.exit(0 if ok else 1)")
    try:
        r = subprocess.run(cmd + ["-c", code], capture_output=True, timeout=90,
                           creationflags=0x08000000 if sys.platform.startswith("win") else 0)
        return r.returncode == 0
    except Exception:
        return False


def note(msg):
    # Hinweis ohne Abbruch (Windows: Meldungsfenster, sonst Konsole)
    print(msg)
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, msg, "PA Schematic", 0x40)
        except Exception:
            pass
    elif sys.platform.startswith("linux") and os.environ.get("DISPLAY", os.environ.get("WAYLAND_DISPLAY")):
        lx_box(msg, False)


def ensure_qt():
    """Fehlt PySide6 im Python, mit dem der Starter laeuft: ein anderes Python mit PySide6 nehmen,
    sonst PySide6 einmalig installieren und neu starten. Die EXE bringt PySide6 selbst mit."""
    if getattr(sys, "frozen", False):
        return
    if importlib.util.find_spec("PySide6") is not None:
        plog("PySide6 gefunden: %s" % importlib.util.find_spec("PySide6").origin)
        return
    plog("PySide6 fehlt in diesem Python")
    if os.environ.get("PA_SCHEMATIC_QTFIX") == "1":
        fatal("PA Schematic: Auch nach dem Neustart fehlt PySide6.\n\nPython: %s\nProtokoll: %s" % (sys.executable, LOGF))
    me = os.path.abspath(__file__)
    env = dict(os.environ, PA_SCHEMATIC_QTFIX="1")
    cands = [[sys.executable]]
    if sys.platform.startswith("win"):
        cands += [["py", v] for v in ("-3.13", "-3.12", "-3.11", "-3.10", "-3.14")]
    for c in cands[1:]:                                         # 1. anderes Python, das PySide6 schon hat
        if py_ok(c, True):
            plog("starte neu mit %s (hat PySide6)" % " ".join(c))
            subprocess.Popen(c + [me] + sys.argv[1:], close_fds=True, env=env)
            sys.exit(0)
    good = next((c for c in cands if py_ok(c, False)), None)    # 2. passendes Python: PySide6 installieren
    plog("passendes Python zum Installieren: %s" % (" ".join(good) if good else "keines"))
    if good is None:
        fatal("PA Schematic: Es fehlt ein passendes Python mit PySide6.\n\nGefunden wurde nur die free-threaded-Variante "
              "(Python314t) oder ein zu altes Python. So geht es:\n1. Python 3.13 von python.org installieren, "
              "\"Add python.exe to PATH\" anhaken, free-threaded NICHT anhaken.\n2. PA Schematic noch einmal starten.")
    note("PA Schematic: Für dieses Python fehlt das Paket PySide6 (Qt).\n\nEs wird jetzt einmalig aus dem Internet "
         "installiert, das dauert ein bis drei Minuten. Danach startet das Programm von selbst.\n\nPython: %s"
         % " ".join(good))
    log = os.path.join(os.path.dirname(me), "pyside_install.log")
    ok = False
    if sys.platform.startswith("linux") and sys.prefix == getattr(sys, "base_prefix", sys.prefix):
        fatal("PA Schematic: Für dieses Python fehlt PySide6.\n\nUnter Linux bitte über pa-schematic.sh starten - "
              "das legt eine eigene Python-Umgebung (.venv) an und installiert alles Nötige.\n\nPython: %s" % " ".join(good))
    for extra in ([], ["--user"]):
        try:
            with open(log, "a", encoding="utf-8") as f:
                subprocess.run(good + ["-m", "ensurepip", "--upgrade"], stdout=f, stderr=f, timeout=600,
                               creationflags=0x08000000 if sys.platform.startswith("win") else 0)
                r = subprocess.run(good + ["-m", "pip", "install", "--upgrade"] + extra + ["PySide6", "openpyxl"],
                                   stdout=f, stderr=f, timeout=1800,
                                   creationflags=0x08000000 if sys.platform.startswith("win") else 0)
            if r.returncode == 0 and py_ok(good, True):
                ok = True
                break
        except Exception:
            pass
    if not ok:
        fatal("PA Schematic: PySide6 konnte nicht installiert werden (Internet? Rechte?).\n\nEinzelheiten: %s\n\n"
              "Von Hand: Eingabeaufforderung öffnen und eingeben:\n%s -m pip install PySide6 openpyxl"
              % (log, " ".join(good)))
    plog("PySide6 installiert, starte neu mit %s" % " ".join(good))
    subprocess.Popen(good + [me] + sys.argv[1:], close_fds=True, env=env)
    sys.exit(0)


def choose(app_dir):
    """welches Programm startet: (Pfad, Version, Quelle, Hinweis)"""
    bi_ver, bi = builtin_core()
    act = read_json(os.path.join(app_dir, "aktiv.json"), {}) or {}
    st = read_json(os.path.join(app_dir, "start.json"), {}) or {}
    blocked = set(act.get("gesperrt") or [])
    ver = str(act.get("version") or "")
    hint, core = "", ""
    if ver and ver != "eingebaut":
        if st.get("version") == ver and st.get("ok") is False:
            # der letzte Start dieser Version ist nicht bis zum Fenster gekommen -> sperren, zurueck
            blocked.add(ver)
            prev = str(act.get("prev") or "")
            back = prev if prev and prev != "eingebaut" and prev not in blocked and installed(app_dir, prev) else ""
            hint = ("Version %s ist beim letzten Start nicht hochgekommen und wurde gesperrt.\n"
                    "Es läuft wieder %s. Einzelheiten: Programmordner, Datei start_fehler.log." % (
                        ver, ("Version " + back) if back else "die eingebaute Version"))
            ver = back
        if ver and ver not in blocked:
            core = installed(app_dir, ver)
        if core and bi_ver and vtuple(bi_ver) > vtuple(ver):
            core = ""          # neue EXE ist neuer als das eingespielte Update
    if core:
        source = "update"
    else:
        core, ver, source = bi, bi_ver, "eingebaut"
    act["version"] = ver if source == "update" else "eingebaut"
    act["gesperrt"] = sorted(blocked)
    try:
        write_json(os.path.join(app_dir, "aktiv.json"), act)
    except Exception:
        pass
    return core, ver, source, hint, bi_ver


def qt_prepare(app_dir):
    """In der EXE: pruefen, dass die Qt-Dateien entpackt sind, den Weg dorthin fest eintragen und den Befund mitschreiben"""
    if not getattr(sys, "frozen", False):
        return
    base = getattr(sys, "_MEIPASS", "") or ""
    plug = os.path.join(base, "PySide6", "plugins")
    if not os.path.isdir(plug) and os.path.isdir(os.path.join(base, "PySide6", "Qt", "plugins")):
        plug = os.path.join(base, "PySide6", "Qt", "plugins")
    plat = os.path.join(plug, "platforms")
    names = sorted(os.listdir(plat)) if os.path.isdir(plat) else []
    foreign = {k: v for k, v in os.environ.items() if k.upper().startswith("QT_")}
    try:
        import PySide6
        psv = getattr(PySide6, "__version__", "?")
    except Exception as ex:
        psv = "nicht ladbar: %s" % ex
    try:
        with open(os.path.join(app_dir, "start_diagnose.txt"), "w", encoding="utf-8") as f:
            f.write("Zeit: %s\nStarter: %s\nPython: %s\nPySide6: %s\nEXE: %s\nEntpackt nach: %s\nPlugin-Ordner: %s (%s)\n"
                    "platforms: %s\nQt-Variablen vor dem Start: %s\nPATH mit Qt: %s\n" % (
                        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), LAUNCHER_VERSION, sys.version.split()[0], psv,
                        sys.executable, base, plug, "vorhanden" if os.path.isdir(plug) else "FEHLT", ", ".join(names) or "LEER",
                        foreign or "-", [x for x in os.environ.get("PATH", "").split(os.pathsep) if "qt" in x.lower()][:8] or "-"))
    except Exception:
        pass
    win = sys.platform.startswith("win")
    if names:
        os.environ["QT_PLUGIN_PATH"] = plug
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = plat
        if win:
            os.environ.pop("QT_QPA_PLATFORM", None)         # fremde Vorgabe eines anderen Programms
            try:
                os.add_dll_directory(os.path.join(base, "PySide6"))
                os.add_dll_directory(base)
            except Exception:
                pass
    elif win:
        fatal("PA Schematic: In der EXE fehlen die Qt-Dateien (Ordner platforms).\n\nBitte die EXE mit der aktuellen "
              "PA_Schematic_EXE_bauen.bat neu bauen. Wenn die Meldung bleibt: der Virenscanner entfernt die Dateien beim "
              "Entpacken - dann den Ordner der EXE im Virenscanner ausnehmen.\n\nBefund: %s"
              % os.path.join(app_dir, "start_diagnose.txt"))


def start_ok(stf):
    # Programm ist ohne Fehler zu Ende gelaufen: die Version nicht als Fehlstart sperren (1.0.7)
    try:
        st = read_json(stf, {}) or {}
        st["ok"] = True
        write_json(stf, st)
    except Exception:
        pass


def relaunch():
    cmd = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(__file__)]
    # der neue Prozess muss sich selbst neu entpacken, sonst fehlen ihm die Qt-Dateien des alten Prozesses
    env = dict(os.environ)
    for k in list(env):
        if k.startswith(("_PYI_", "_MEI")) or k in ("QT_PLUGIN_PATH", "QT_QPA_PLATFORM_PLUGIN_PATH"):
            env.pop(k, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    subprocess.Popen(cmd + sys.argv[1:], close_fds=True, env=env)


def setup_dirs():
    # vom Setup gewaehlter Datenordner steht in installation.json neben dem Starter
    base = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
    inst = read_json(os.path.join(base, "installation.json"), {}) or {}
    d = str(inst.get("daten") or "").strip()
    if d and not os.environ.get("PA_SCHEMATIC_HOME"):
        os.environ["PA_SCHEMATIC_HOME"] = d
    if inst.get("update_ordner") and not os.environ.get("PA_SCHEMATIC_UPDATE_ORDNER"):
        os.environ["PA_SCHEMATIC_UPDATE_ORDNER"] = str(inst["update_ordner"])
    return inst


def selbsttest(out):
    # prueft die gebaute EXE: alle Importe des Programms, Qt-Fenster und PDF (1.0.8)
    import ast, importlib
    lines, bad = [], []
    core = builtin_core()[1]
    lines.append("Starter %s, Python %s, %s" % (LAUNCHER_VERSION, sys.version.split()[0], "EXE" if getattr(sys, "frozen", False) else "Skript"))
    lines.append("Programm: %s" % (core or "FEHLT"))
    if not core:
        bad.append("Programm")
    else:
        tree = ast.parse(open(core, encoding="utf-8").read())
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods.update(a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                mods.add(n.module)
        for m in sorted(mods):
            try:
                importlib.import_module(m)
            except Exception as ex:
                if m.split(".")[0] in ("fcntl", "termios", "pwd", "grp", "posix", "AppKit", "objc", "Foundation"):
                    continue                                    # nur unter Linux / macOS
                bad.append(m)
                lines.append("FEHLT: %s (%s)" % (m, ex))
        lines.append("%d Module geprueft" % len(mods))
    try:
        qt_prepare(os.path.dirname(os.path.abspath(out)))
        os.environ["QT_QPA_PLATFORM"] = "offscreen"             # ohne sichtbares Fenster
        from PySide6.QtWidgets import QApplication, QWidget
        app = QApplication.instance() or QApplication([])
        w = QWidget()
        w.resize(200, 100)
        w.show()
        app.processEvents()
        lines.append("Qt-Fenster: ok (%s)" % app.platformName())
        try:
            from PySide6.QtPdf import QPdfDocument
            QPdfDocument(None)
            lines.append("Qt-PDF: ok")
        except Exception as ex:
            lines.append("Qt-PDF: fehlt (%s)" % ex)
            bad.append("QtPdf")
    except Exception as ex:
        bad.append("Qt")
        lines.append("Qt: FEHLER %s" % ex)
    lines.append("ERGEBNIS: %s" % ("OK" if not bad else "FEHLER: " + ", ".join(bad)))
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    sys.exit(0 if not bad else 1)


def main():
    global LOGF
    if "--selbsttest" in sys.argv:                              # nur fuer den Setup-Bau (1.0.8)
        i = sys.argv.index("--selbsttest")
        selbsttest(sys.argv[i + 1] if len(sys.argv) > i + 1 else "selbsttest.txt")
    inst = setup_dirs()
    home = os.environ.get("PA_SCHEMATIC_HOME") or os.path.join(documents_dir(), "PA Schematic")
    app_dir = os.path.join(home, "Programm")
    os.makedirs(app_dir, exist_ok=True)
    LOGF = os.path.join(app_dir, "start_protokoll.txt")
    try:
        if os.path.getsize(LOGF) > 300000:
            os.replace(LOGF, LOGF + ".alt")
    except OSError:
        pass
    plog("---- Starter %s, Python %s (%s), %s" % (LAUNCHER_VERSION, sys.version.split()[0], sys.executable,
                                                 "EXE" if getattr(sys, "frozen", False) else "Skript"))
    if inst:
        plog("installiert mit Setup %s, Daten: %s" % (inst.get("setup", "?"), home))
    try:
        import faulthandler                                     # harte Abstuerze (Qt) mit Stelle ins Protokoll
        global _FH
        _FH = open(os.path.join(app_dir, "absturz.log"), "a", encoding="utf-8")
        _FH.write("\n==== %s Start Python %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), sys.version.split()[0]))
        _FH.flush()
        faulthandler.enable(_FH, all_threads=True)
    except Exception as ex:
        plog("faulthandler: %s" % ex)
    ensure_qt()
    core, ver, source, hint, bi_ver = choose(app_dir)
    if not core:
        fatal("PA Schematic: Programm nicht gefunden (weder eingebaut noch als Update).")
    os.environ.update(PA_SCHEMATIC_STARTER=LAUNCHER_VERSION, PA_SCHEMATIC_QUELLE=source, PA_SCHEMATIC_APPDIR=app_dir,
                      PA_SCHEMATIC_HINWEIS=hint, PA_SCHEMATIC_EINGEBAUT=bi_ver,
                      PA_SCHEMATIC_STARTER_PFAD="" if getattr(sys, "frozen", False) else os.path.abspath(__file__))
    stf = os.path.join(app_dir, "start.json")
    write_json(stf, {"version": ver if source == "update" else "eingebaut", "ok": False,
                     "zeit": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    print("[INIT] PA Schematic Starter v%s -> Programm v%s (%s)" % (LAUNCHER_VERSION, ver, source))
    qt_prepare(app_dir)
    sys.argv[0] = core
    plog("starte Programm %s (%s) aus %s" % (ver, source, core))
    try:
        runpy.run_path(core, run_name="__main__")
        plog("Programm normal beendet")
        start_ok(stf)
    except SystemExit as ex:
        plog("Programm beendet mit Code %s" % ex.code)
        if ex.code in (0, None):                                # normal beendet (auch sehr frueh) = kein Fehlstart (1.0.7)
            start_ok(stf)
        raise
    except BaseException:
        err = traceback.format_exc()
        plog("FEHLER: " + err.strip().splitlines()[-1])
        try:
            with open(os.path.join(app_dir, "start_fehler.log"), "a", encoding="utf-8") as f:
                f.write("%s  Version %s (%s)\n%s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), ver, source, err))
        except Exception:
            pass
        if source == "update" and (read_json(stf, {}) or {}).get("ok") is False:
            relaunch()          # der naechste Start erkennt den Fehlstart und nimmt die vorherige Version
            sys.exit(1)
        fatal("PA Schematic konnte nicht starten:\n\n" + err[-1500:])


if __name__ == "__main__":
    main()
