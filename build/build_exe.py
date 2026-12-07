# PA SchemaCAD - baut PA_SchemaCAD.exe (PyInstaller, Ordner-Variante) auf dem Windows-Rechner. Autor: T. Pfeiffer
# Aufruf: <python mit allen Paketen> build_exe.py <app-ordner> <ausgabe-ordner>
# Ergebnis: <ausgabe>\PA_SchemaCAD\PA_SchemaCAD.exe + _internal (Python, Qt, VTK, OpenCascade ... alles drin)
import os, sys, shutil, glob, pkgutil, importlib, subprocess, re

APP, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
WORK = os.path.join(OUT, "_work")
PROG = os.path.join(WORK, "_programm")
shutil.rmtree(WORK, ignore_errors=True)
os.makedirs(PROG)

# 1. program files + data that the program finds next to itself (folder "programm" in the EXE)
for pat in ("PA_SchemaCAD_v*.py", "pacad_*.py", "schemacad_*.py", "PA_SchemaCAD.ico", "LIZENZ.txt"):
    for f in glob.glob(os.path.join(APP, pat)):
        shutil.copy2(f, PROG)
for d in ("dwg", "ivl", "stempel", "schematic", "pylib"):
    if os.path.isdir(os.path.join(APP, d)):
        shutil.copytree(os.path.join(APP, d), os.path.join(PROG, d), ignore=shutil.ignore_patterns("__pycache__"))
ver = re.search(r"PA_SchemaCAD_v(\d+\.\d+\.\d+)\.py", " ".join(os.listdir(PROG))).group(1)
print("Programmversion", ver)

# 2. hidden imports: the whole standard library (updates may use any module), Qt modules, own modules
SKIP = {"tkinter", "turtle", "turtledemo", "idlelib", "test", "lib2to3", "ensurepip", "venv", "pydoc_data", "distutils",
        "this", "antigravity", "__phello__", "__hello__", "_tkinter", "msilib", "nis", "spwd", "crypt", "ossaudiodev",
        "grp", "pwd", "termios", "tty", "pty", "curses", "readline", "resource", "fcntl", "posix", "syslog", "_curses"}
hidden = set()
for name in sorted(sys.stdlib_module_names):
    if name in SKIP or name.startswith("_"):
        continue
    try:
        m = importlib.import_module(name)
    except Exception:
        continue
    hidden.add(name)
    if hasattr(m, "__path__"):
        for info in pkgutil.walk_packages(m.__path__, name + "."):
            if any(part in SKIP or part == "tests" or part == "test" for part in info.name.split(".")):
                continue
            hidden.add(info.name)
for q in ("QtCore", "QtGui", "QtWidgets", "QtPdf", "QtPdfWidgets", "QtPrintSupport", "QtSvg", "QtSvgWidgets", "QtNetwork",
          "QtOpenGL", "QtOpenGLWidgets", "QtXml", "QtConcurrent"):
    try:
        importlib.import_module("PySide6." + q)
        hidden.add("PySide6." + q)
    except Exception:
        print("Qt-Modul nicht vorhanden:", q)
for f in glob.glob(os.path.join(PROG, "*.py")):
    n = os.path.splitext(os.path.basename(f))[0]
    if not n.startswith("PA_SchemaCAD_v"):
        hidden.add(n)
for extra in ("numpy", "matplotlib.backends.backend_qtagg", "matplotlib.backends.backend_agg", "matplotlib.backends.backend_pdf",
              "matplotlib.backends.backend_svg", "PIL.Image", "qrcode", "ezdxf", "cadquery", "OCP"):
    hidden.add(extra)
print(len(hidden), "Module fest eingebaut")

# 3. version info of the EXE
vt = tuple(int(x) for x in ver.split(".")) + (0,)
vfile = os.path.join(WORK, "version.txt")
with open(vfile, "w", encoding="utf-8") as fh:
    fh.write('''VSVersionInfo(ffi=FixedFileInfo(filevers=%r, prodvers=%r, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
kids=[StringFileInfo([StringTable(u'040704B0', [StringStruct(u'CompanyName', u'T. Pfeiffer'), StringStruct(u'FileDescription', u'PA SchemaCAD'),
StringStruct(u'FileVersion', u'%s'), StringStruct(u'InternalName', u'PA_SchemaCAD'), StringStruct(u'LegalCopyright', u'(c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.'),
StringStruct(u'OriginalFilename', u'PA_SchemaCAD.exe'), StringStruct(u'ProductName', u'PA SchemaCAD'), StringStruct(u'ProductVersion', u'%s')])]),
VarFileInfo([VarStruct(u'Translation', [1031, 1200])])])''' % (vt, vt, ver, ver))

args = ["--noconfirm", "--clean", "--windowed", "--name", "PA_SchemaCAD", "--icon", os.path.join(APP, "PA_SchemaCAD.ico"),
        "--version-file", vfile, "--distpath", OUT, "--workpath", os.path.join(WORK, "build"), "--specpath", WORK,
        "--paths", APP, "--add-data", PROG + os.pathsep + "programm",
        "--log-level", "WARN"]
# DLL folders of the wheels (vtk.libs, cadquery_ocp.libs, numpy.libs ...): OCP calls os.add_dll_directory on them
import site
for sp in [p for p in sys.path if p.lower().endswith("site-packages")] + site.getsitepackages():
    if os.path.isdir(sp):
        for n in os.listdir(sp):
            if n.endswith(".libs") and os.path.isdir(os.path.join(sp, n)):
                args += ["--add-binary", os.path.join(sp, n) + os.pathsep + n]
                print("DLL-Ordner:", n)
for p in ("OCP", "cadquery", "vtkmodules", "casadi", "ezdxf", "qrcode", "nlopt", "multimethod", "runtype", "PIL"):
    args += ["--collect-all", p]
args += ["--collect-submodules", "matplotlib.backends"]
for x in ("tkinter", "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtQuick", "PySide6.QtQml",
          "PySide6.Qt3DCore", "PySide6.QtMultimedia", "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtQuick3D"):
    args += ["--exclude-module", x]
for h in sorted(hidden):
    args += ["--hidden-import", h]
args.append(os.path.join(APP, "PA_SchemaCAD_Start.py"))
with open(os.path.join(WORK, "args.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(args))
r = subprocess.run([sys.executable, "-m", "PyInstaller"] + args)
if r.returncode:
    sys.exit(r.returncode)
dist = os.path.join(OUT, "PA_SchemaCAD")
pys = [os.path.join(dp, f) for dp, _d, fs in os.walk(dist) for f in fs if f.lower() in ("python.exe", "pythonw.exe")]
print("python.exe im Ergebnis:", pys or "keine")
total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _d, fs in os.walk(dist) for f in fs)
print("Fertig: %s  (%.0f MB)" % (os.path.join(dist, "PA_SchemaCAD.exe"), total / 1e6))
