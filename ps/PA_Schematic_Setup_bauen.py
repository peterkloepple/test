# -*- coding: utf-8 -*-
# ============================================================================
# PA Schematic - Werkzeug: Setup.exe bauen
# Version : 2.0.1
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
# Baut aus dem Programm in diesem Ordner (hoechste PA_Schematic_v<Version>.py - auch mit
# eingetragenem Produkt-Key) zuerst eine echte Windows-EXE (PyInstaller, Ordner
# PA_Schematic.exe + _internal) und daraus PA_Schematic_Setup_v<Version>.exe samt ZIP.
# Das installierte Programm braucht KEIN Python.
# 2.0.1: QtPdf aus PySide6-Pdf; Python 3.10 bis 3.14 (nicht free-threaded); --log <datei> schreibt alles mit.
# 2.0.0: Setup installiert die EXE statt Python + Skript; Bau-Python in eigener Umgebung
#        (Setup_bauen\venv); Selbsttest der EXE vor dem Setup-Bau.
# 1.0.0: Setup mit mitgeliefertem Python.
# Braucht zum BAUEN: Python 3.10 bis 3.14 (oder Internet fuer ein eigenes Python 3.12) und
# NSIS 3 (fehlt NSIS, wird es per winget installiert).
# Aufruf: PA_Schematic_Setup_bauen.bat   (oder: python PA_Schematic_Setup_bauen.py)
#         --python-hier  : das aufrufende Python direkt benutzen (ohne venv), z. B. auf GitHub
#         --nur-exe      : nur die EXE bauen, kein Setup
# ============================================================================
import os, re, sys, shutil, subprocess, zipfile, tarfile, urllib.request, tempfile, ast, json

VERSION = "2.0.1"
PYURL = ("https://github.com/astral-sh/python-build-standalone/releases/download/20260718/"
         "cpython-3.12.13%2B20260718-x86_64-pc-windows-msvc-install_only_stripped.tar.gz")
PIP_PAKETE = ["PySide6-Essentials", "PySide6-Pdf", "openpyxl", "pypdf", "pyinstaller"]   # QtPdf ist ein eigenes Paket
APP_DATEIEN = ["LIZENZ.txt", "Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf", "PA_Schematic_Handbuch.pdf", "aenderungen.txt"]
APP_ORDNER = ["Beispiel", "Q-SYS_Test", "iPhone-App", "vorlagen_qsys"]
EXCLUDE = ["PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick", "PySide6.QtQml",
           "PySide6.QtQuick", "PySide6.QtQuick3D", "PySide6.Qt3DCore", "PySide6.Qt3DRender", "PySide6.QtMultimedia",
           "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtGraphs", "PySide6.QtDesigner",
           "PySide6.QtBluetooth", "PySide6.QtLocation", "PySide6.QtPositioning", "PySide6.QtSensors",
           "PySide6.QtSerialPort", "PySide6.QtSpatialAudio", "PySide6.QtTextToSpeech", "PySide6.QtWebSockets",
           "tkinter", "unittest", "pydoc_data"]
NUR_POSIX = {"fcntl", "termios", "pwd", "grp", "posix", "resource", "AppKit", "objc", "Foundation", "readline"}


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def fehler(txt):
    print("\nFEHLER: " + txt)
    return 1


class Tee:
    # Ausgabe gleichzeitig ins Fenster und ins Protokoll
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")
        self.o = sys.stdout

    def write(self, t):
        try:
            self.o.write(t)
            self.o.flush()
        except Exception:
            pass
        self.f.write(t)
        self.f.flush()

    def flush(self):
        self.f.flush()


def run(cmd, **kw):
    print("  > " + " ".join('"%s"' % c if " " in c else c for c in cmd[:6]) + (" ..." if len(cmd) > 6 else ""))
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kw)
    for line in iter(p.stdout.readline, b""):
        sys.stdout.write("    " + line.decode("utf-8", "replace").rstrip() + "\n")
    return p.wait()


# ---------------------------------------------------------------- NSIS
def find_makensis():
    p = shutil.which("makensis") or shutil.which("makensis.exe")
    if p:
        return p
    for env in ("ProgramFiles(x86)", "ProgramFiles", "ProgramW6432"):
        base = os.environ.get(env)
        if base and os.path.isfile(os.path.join(base, "NSIS", "makensis.exe")):
            return os.path.join(base, "NSIS", "makensis.exe")
    return None


def get_makensis():
    p = find_makensis()
    if p or os.name != "nt":
        return p
    print("NSIS (makensis) fehlt - wird mit winget installiert ...")
    try:
        subprocess.call(["winget", "install", "-e", "--id", "NSIS.NSIS", "--accept-source-agreements",
                         "--accept-package-agreements"])
    except OSError:
        print("winget nicht gefunden.")
    return find_makensis()


# ---------------------------------------------------------------- Python zum Bauen
def py_info(cmd):
    try:
        out = subprocess.run(cmd + ["-c", "import sys,sysconfig;print(sys.version_info[0],sys.version_info[1],"
                                          "sysconfig.get_config_var('Py_GIL_DISABLED') or 0)"],
                             capture_output=True, text=True, timeout=60).stdout.split()
        return int(out[0]), int(out[1]), int(out[2])
    except Exception:
        return None


def base_python(sb):
    # passendes Python 3.10 - 3.13 (nicht free-threaded), sonst ein eigenes Python 3.12 laden
    cands = [[sys.executable]]
    if os.name == "nt":
        cands = [["py", "-3.12"], ["py", "-3.13"], ["py", "-3.11"], ["py", "-3.14"], ["py", "-3.10"], [sys.executable]]
    for c in cands:
        i = py_info(c)
        if i and i[0] == 3 and 10 <= i[1] <= 14 and not i[2]:
            exe = subprocess.run(c + ["-c", "import sys;print(sys.executable)"], capture_output=True, text=True).stdout.strip()
            return exe
    own = os.path.join(sb, "py", "python", "python.exe")
    if os.path.isfile(own):
        return own
    if os.name != "nt":
        return None
    print("Kein passendes Python gefunden - Python 3.12 wird heruntergeladen (einmalig, ca. 22 MB) ...")
    tmp = tempfile.mkdtemp(prefix="pas_py_")
    try:
        arc = os.path.join(tmp, "python.tar.gz")
        urllib.request.urlretrieve(PYURL, arc)
        with tarfile.open(arc, "r:gz") as tf:
            tf.extractall(tmp)
        os.makedirs(os.path.join(sb, "py"), exist_ok=True)
        shutil.move(os.path.join(tmp, "python"), os.path.join(sb, "py", "python"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return own if os.path.isfile(own) else None


def build_python(sb, here_mode):
    if here_mode:
        py = sys.executable
    else:
        base = base_python(sb)
        if not base:
            return None
        venv = os.path.join(sb, "venv")
        py = os.path.join(venv, "Scripts", "python.exe") if os.name == "nt" else os.path.join(venv, "bin", "python")
        if not os.path.isfile(py):
            print("Bau-Umgebung wird angelegt: %s" % venv)
            if run([base, "-m", "venv", venv]) != 0:
                return None
    print("Pakete fuer den Bau: %s" % ", ".join(PIP_PAKETE))
    run([py, "-m", "pip", "install", "--disable-pip-version-check", "--quiet", "--upgrade", "pip"])
    if run([py, "-m", "pip", "install", "--disable-pip-version-check", "--quiet", "--upgrade"] + PIP_PAKETE) != 0:
        return None
    return py


# ---------------------------------------------------------------- EXE
def imports_of(paths):
    mods = set()
    for p in paths:
        tree = ast.parse(open(p, encoding="utf-8").read())
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods.update(a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                mods.add(n.module)
    return {m for m in mods if m.split(".")[0] not in NUR_POSIX}


def build_exe(py, here, sb, core):
    start = os.path.join(here, "PA_Schematic_Start.py")
    mods = sorted(imports_of([start, os.path.join(here, core)]) | {"PySide6.QtPdf", "PySide6.QtSvg", "PySide6.QtPrintSupport",
                                                                     "PySide6.QtNetwork", "encodings"})
    chk = subprocess.run([py, "-c", "import importlib.util,json,sys\nok=[]\nfor m in json.loads(sys.argv[1]):\n"
                                    "    try:\n        ok.append(m) if importlib.util.find_spec(m) else None\n"
                                    "    except Exception: pass\nprint(json.dumps(ok))", json.dumps(mods)],
                         capture_output=True, text=True)
    try:
        mods_ok = json.loads(chk.stdout.strip().splitlines()[-1])
    except Exception:
        mods_ok = mods
    fehlt = sorted(set(mods) - set(mods_ok))
    print("Module des Programms: %d, in der Bau-Umgebung vorhanden: %d%s" % (
        len(mods), len(mods_ok), (" (nicht vorhanden: %s)" % ", ".join(fehlt)) if fehlt else ""))
    dist, work = os.path.join(sb, "exe"), os.path.join(sb, "_pyi")
    shutil.rmtree(os.path.join(dist, "PA_Schematic"), ignore_errors=True)
    sep = ";" if os.name == "nt" else ":"
    cmd = [py, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--windowed", "--name", "PA_Schematic",
           "--distpath", dist, "--workpath", work, "--specpath", work,
           "--add-data", "%s%s." % (os.path.join(here, core), sep)]
    for f in APP_DATEIEN:
        if os.path.isfile(os.path.join(here, f)):
            cmd += ["--add-data", "%s%s." % (os.path.join(here, f), sep)]
    ico = os.path.join(sb, "res", "PA_Schematic.ico")
    if os.path.isfile(ico):
        cmd += ["--icon", ico]
    for m in mods_ok:
        cmd += ["--hidden-import", m]
    cmd += ["--collect-submodules", "openpyxl", "--collect-submodules", "pypdf"]
    for m in EXCLUDE:
        cmd += ["--exclude-module", m]
    cmd.append(start)
    print("EXE wird gebaut (dauert 2-5 Minuten) ...")
    if run(cmd) != 0:
        return None
    exe = os.path.join(dist, "PA_Schematic", "PA_Schematic.exe" if os.name == "nt" else "PA_Schematic")
    if not os.path.isfile(exe):
        return None
    shutil.rmtree(work, ignore_errors=True)
    # Selbsttest: startet die EXE unsichtbar und prueft Module, Qt-Fenster und PDF
    rep = os.path.join(sb, "selbsttest.txt")
    if os.path.exists(rep):
        os.remove(rep)
    print("Selbsttest der EXE ...")
    try:
        rc = subprocess.call([exe, "--selbsttest", rep], timeout=180)
    except subprocess.TimeoutExpired:
        rc = -1
    txt = open(rep, encoding="utf-8").read() if os.path.isfile(rep) else "kein Bericht"
    print("  " + txt.strip().replace("\n", "\n  "))
    if rc != 0:
        print("Selbsttest NICHT bestanden (Code %s)." % rc)
        return None
    return exe


# ---------------------------------------------------------------- Setup
def copy_items(here, sb, dst, files, dirs=()):
    os.makedirs(dst, exist_ok=True)
    for f in files:
        for base in (here, sb):
            p = os.path.join(base, f)
            if os.path.isfile(p):
                shutil.copy2(p, dst)
                break
    for d in dirs:
        p = os.path.join(here, d)
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(dst, d), ignore=shutil.ignore_patterns("__pycache__"))
        else:
            os.makedirs(os.path.join(dst, d), exist_ok=True)


def main():
    if "--log" in sys.argv and len(sys.argv) > sys.argv.index("--log") + 1:
        sys.stdout = Tee(sys.argv[sys.argv.index("--log") + 1])
    print("[INIT] PA_Schematic_Setup_bauen v%s" % VERSION)
    here_mode = "--python-hier" in sys.argv
    only_exe = "--nur-exe" in sys.argv
    here = os.path.dirname(os.path.abspath(__file__))
    sb = os.path.join(here, "Setup_bauen")
    nsi = os.path.join(sb, "PA_Schematic_Setup.nsi")
    if not os.path.isfile(nsi):
        return fehler("Setup_bauen\\PA_Schematic_Setup.nsi fehlt. Den ganzen Ordner aus der ZIP benutzen.")
    c = [n for n in os.listdir(here) if re.fullmatch(r"PA_Schematic_v\d+(\.\d+){1,3}\.py", n)]
    if not c or not os.path.isfile(os.path.join(here, "PA_Schematic_Start.py")):
        return fehler("PA_Schematic_v<Version>.py oder PA_Schematic_Start.py fehlt in diesem Ordner.")
    core = max(c, key=vtuple)
    ver = re.search(r"v(\d+(?:\.\d+){1,3})\.py$", core).group(1)
    code = open(os.path.join(here, core), encoding="utf-8").read()
    m = re.search(r"LIC_KEY_PARTS = \[\n((?:.*\n)*?)\]", code)
    scharf = bool(m) and bool(re.search(r'"[0-9a-f]*[1-9a-f][0-9a-f]*"', m.group(1)))
    print("Programm:  %s" % core)
    print("Lizenz:    %s" % ("Produkt-Key eingetragen - das Setup ist geschuetzt" if scharf else
                             "noch KEIN Produkt-Key eingetragen (zuerst PA_Schematic_Produktkey_eintragen.bat)"))
    mk = None
    if not only_exe:
        mk = get_makensis()
        if not mk:
            return fehler("NSIS (makensis.exe) nicht gefunden. Installieren: winget install NSIS.NSIS  oder  https://nsis.sourceforge.io")
        print("NSIS:      %s" % mk)
    py = build_python(sb, here_mode)
    if not py:
        return fehler("Kein Python zum Bauen (3.10 bis 3.14) und kein Download moeglich - Python 3.12 von python.org installieren.")
    exe = build_exe(py, here, sb, core)
    if not exe:
        return fehler("Die EXE konnte nicht gebaut werden (Meldungen oben).")
    print("EXE:       %s" % exe)
    if only_exe:
        return 0
    # Nutzlast zusammenstellen
    pay = os.path.join(sb, "payload")
    shutil.rmtree(pay, ignore_errors=True)
    app = os.path.join(pay, "app")
    copy_items(here, sb, app, APP_DATEIEN + ["LIZENZ_setup.txt"], APP_ORDNER)
    fehlt = [f for f in ("LIZENZ_setup.txt", "LIZENZ.txt", "Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf", "PA_Schematic_Handbuch.pdf")
             if not os.path.isfile(os.path.join(app, f))]
    if fehlt:
        return fehler("Diese Dateien fehlen im Ordner: %s" % ", ".join(fehlt))
    s = open(nsi, "rb").read()
    s = re.sub(rb'!define VER +"[^"]*"', b'!define VER      "' + ver.encode() + b'"', s, count=1)
    s = re.sub(rb'VIProductVersion +"[^"]*"', b'VIProductVersion "' + (ver + ".0" * (4 - len(vtuple(ver)))).encode() + b'"', s, count=1)
    tmpnsi = os.path.join(sb, "_bau.nsi")
    open(tmpnsi, "wb").write(s)
    os.makedirs(os.path.join(sb, "out"), exist_ok=True)
    print("Setup wird gebaut (dauert 1-3 Minuten) ...")
    rc = run([mk, "-V2", "_bau.nsi"], cwd=sb)
    os.remove(tmpnsi)
    shutil.rmtree(pay, ignore_errors=True)
    out_exe = os.path.join(sb, "out", "PA_Schematic_Setup_v%s.exe" % ver)
    if rc != 0 or not os.path.isfile(out_exe):
        return fehler("makensis meldet einen Fehler (siehe oben).")
    out = os.path.join(here, os.path.basename(out_exe))
    shutil.move(out_exe, out)
    zp = os.path.join(here, "PA_Schematic_Setup_v%s.zip" % ver)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(out, os.path.basename(out))
        for f in ("LIZENZ.txt", "Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf"):
            if os.path.isfile(os.path.join(here, f)):
                z.write(os.path.join(here, f), f)
    print("\nFertig:")
    print("  %s  (%d MB)" % (out, os.path.getsize(out) // 1048576))
    print("  %s" % zp)
    return 0


if __name__ == "__main__":
    rc = main()
    print("ENDE Code %s" % rc)
    sys.exit(rc)
