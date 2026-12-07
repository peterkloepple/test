# -*- coding: utf-8 -*-
# PA CAD - pacad_schematic.py
# Version : 7.6.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : plans of PA Schematic in the drawing of PA CAD (v7.6.0). Everything PA Schematic opens - its own plans
#           (*.paschem), EasySchematic / project JSON, Stardraw (*.s07, *.s01, *.sdp, *.s05), Q-SYS designs (*.qsys) -
#           is drawn by PA Schematic itself (all sheets plus rack views, exactly as PA Schematic shows them) into a
#           PDF, which PA CAD then reads in single elements (pacad_pdfvec). The installed PA Schematic is used, so
#           PA CAD always shows the plans the way the current PA Schematic does.
#           Without PA Schematic on the computer: own drawing of *.paschem / EasySchematic (devices, ports,
#           connections, rooms, texts) - simpler, but complete in content.
import os
import re
import sys
import json
import glob
import math
import subprocess

SCHEM_EXT = (".paschem", ".s07", ".s01", ".s05", ".sdp", ".qsys")
CACHE = os.path.join(os.path.expanduser("~"), ".pa_cad", "schematic")


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def is_schematic_json(path):
    """JSON of PA Schematic (project) or EasySchematic (export)"""
    try:
        with open(path, encoding="utf-8") as f:
            head = f.read(400000)
        d = json.loads(head)
    except Exception:
        return False
    if not isinstance(d, dict):
        return False
    if d.get("app") == "PA Schematic" or "sheets" in d:
        return True
    return any(k in d for k in ("nodes", "edges")) or ("devices" in d and ("connections" in d or "wires" in d))


def _roots():
    out = []
    if os.name == "nt":
        try:
            import winreg
            for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                try:
                    with winreg.OpenKey(hive, r"Software\PA Schematic Setup") as k:
                        for name in ("Programm", "Daten"):
                            try:
                                out.append(winreg.QueryValueEx(k, name)[0])
                            except OSError:
                                pass
                except OSError:
                    pass
        except Exception:
            pass
    for base in (os.environ.get("LOCALAPPDATA"), os.environ.get("ProgramFiles"), os.path.join(os.path.expanduser("~"), "Documents"),
                 os.path.expanduser("~")):
        if base:
            out.append(os.path.join(base, "Programs", "PA Schematic") if base == os.environ.get("LOCALAPPDATA") else os.path.join(base, "PA Schematic"))
    extra = os.environ.get("PA_SCHEMATIC_DIR")
    if extra:
        out.insert(0, extra)
    seen, res = set(), []
    for r in out:
        r = os.path.normpath(r)
        if r not in seen and os.path.isdir(r):
            seen.add(r)
            res.append(r)
    return res


def find_schematic():
    """installed PA Schematic -> (program file, python) of the newest version, or (None, None)"""
    best = None
    pythons = []
    for r in _roots():
        cands = glob.glob(os.path.join(r, "PA_Schematic_v*.py")) + glob.glob(os.path.join(r, "Programm", "v*", "PA_Schematic_v*.py")) \
            + glob.glob(os.path.join(r, "versionen", "*", "PA_Schematic*.py"))
        for c in cands:
            m = re.search(r"PA_Schematic_v(\d+(?:\.\d+)+)\.py$", c)
            if m and (best is None or vtuple(m.group(1)) > vtuple(best[0])):
                best = (m.group(1), c)
        for py in (os.path.join(r, "python", "python.exe"), os.path.join(r, "python", "bin", "python3")):
            if os.path.isfile(py):
                pythons.append(py)
    if best is None:
        return None, None
    py = pythons[0] if pythons else (None if getattr(sys, "frozen", False) else sys.executable)
    return best[1], py


HELPER = r'''# -*- coding: utf-8 -*-
# PA CAD -> PA Schematic: draw a plan of PA Schematic into a PDF (all sheets and racks). Author: T. Pfeiffer
import os, sys, importlib.util, inspect, traceback
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["PA_SCHEMATIC_AUTOQUIT"] = "0"
schem, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.dirname(schem))
spec = importlib.util.spec_from_file_location("pa_schematic_bruecke", schem)
M = importlib.util.module_from_spec(spec)
sys.argv = [schem]
spec.loader.exec_module(M)
from PySide6.QtWidgets import QApplication, QMessageBox, QDialog, QFileDialog, QInputDialog
app = QApplication.instance() or QApplication([schem])
msgs = []
for fn in ("information", "warning", "critical"):
    setattr(QMessageBox, fn, staticmethod(lambda *a, **k: (msgs.append(str(a[2] if len(a) > 2 else a)[:300]), QMessageBox.Ok)[1]))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.No)
QMessageBox.exec = lambda self: QMessageBox.No
QDialog.exec = lambda self: 0
QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: ("", ""))
try:
    win = M.Main()
    win.ask_save = lambda *a, **k: True
    ext = os.path.splitext(src)[1].lower()
    done = False
    names = [n for n in dir(win) if callable(getattr(win, n, None))]
    def call(pred):
        for n in names:
            if pred(n.lower()):
                f = getattr(win, n)
                try:
                    ps = [p for p in inspect.signature(f).parameters.values() if p.default is inspect.Parameter.empty]
                except (TypeError, ValueError):
                    ps = []
                if len(ps) <= 1:
                    f(src)
                    return True
        return False
    if ext in (".s07", ".s01", ".s05", ".sdp"):
        done = call(lambda n: "stardraw" in n and ("import" in n or "open" in n or "load" in n))
    elif ext == ".qsys":
        done = call(lambda n: "qsys" in n and ("plan" in n or "import" in n or "read" in n or "einlesen" in n) and "export" not in n)
    if not done:
        win.file_open(src)
    QApplication.processEvents()
    n = len(getattr(win, "sheets", []) or [])
    win.export_pdf(out, lists=False)
    print("PACAD_OK %d" % n)
    for m in msgs:
        print("PACAD_MSG " + m.replace("\n", " "))
except SystemExit:
    print("PACAD_FEHLER PA Schematic hat sich beendet (Lizenz oder Startabfrage?)")
except Exception:
    print("PACAD_FEHLER " + traceback.format_exc().replace("\n", " | ")[-1500:])
sys.stdout.flush()
os._exit(0)
'''


def via_schematic(path, timeout=240):
    """plan -> PDF drawn by the installed PA Schematic -> (pdf path, message) or (None, reason)"""
    prog, py = find_schematic()
    if not prog or not py:
        return None, "PA Schematic ist auf diesem Rechner nicht gefunden worden."
    os.makedirs(CACHE, exist_ok=True)
    helper = os.path.join(CACHE, "pacad_schematic_bruecke.py")
    with open(helper, "w", encoding="utf-8") as f:
        f.write(HELPER)
    out = os.path.join(CACHE, os.path.splitext(os.path.basename(path))[0] + ".pdf")
    if os.path.exists(out):
        try:
            os.remove(out)
        except OSError:
            pass
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYTHONIOENCODING="utf-8")
    flags = 0x08000000 if os.name == "nt" else 0                 # CREATE_NO_WINDOW
    try:
        r = subprocess.run([py, "-X", "utf8", helper, prog, path, out], capture_output=True, timeout=timeout, env=env,
                           cwd=os.path.dirname(prog), creationflags=flags)
    except subprocess.TimeoutExpired:
        return None, "PA Schematic hat nicht rechtzeitig geantwortet."
    except OSError as e:
        return None, "PA Schematic ließ sich nicht starten: %s" % e
    txt = (r.stdout or b"").decode("utf-8", "replace")
    if "PACAD_OK" in txt and os.path.isfile(out) and os.path.getsize(out) > 500:
        ver = re.search(r"PA_Schematic_v([\d.]+)\.py$", prog)
        return out, "gezeichnet von PA Schematic %s" % (ver.group(1) if ver else "")
    m = re.search(r"PACAD_FEHLER (.*)", txt)
    return None, (m.group(1)[:400] if m else (txt + (r.stderr or b"").decode("utf-8", "replace"))[-400:] or "unbekannter Fehler")


# ------------------------------------------------------------------ own drawing (without PA Schematic)
HEAD, ROW = 40, 20
SIG_COL = {"Audio": "#2E7D32", "Analog": "#2E7D32", "Mic": "#2E7D32", "Line": "#2E7D32", "Dante": "#C62828", "AES67": "#C62828",
           "Netzwerk": "#1565C0", "LAN": "#1565C0", "PoE": "#1565C0", "Ethernet": "#1565C0", "HDMI": "#6A1B9A", "Video": "#6A1B9A",
           "HDBaseT": "#AD1457", "USB": "#EF6C00", "Steuerung": "#5D4037", "RS232": "#5D4037", "Strom": "#000000", "230V": "#000000"}


def _easy_to_doc(d):
    """EasySchematic export -> PA Schematic like document (devices, ports, wires)"""
    devs, wires, rooms = [], [], []
    nodes = d.get("nodes") or d.get("devices") or []
    for i, n in enumerate(nodes):
        dd = n.get("data", n)
        pos = n.get("position") or {"x": n.get("x", 200 * i), "y": n.get("y", 0)}
        if n.get("type") == "room":
            st_ = n.get("style") or {}
            rooms.append({"name": dd.get("label", ""), "x": float(pos.get("x", 0)), "y": float(pos.get("y", 0)),
                          "w": float(n.get("width") or st_.get("width") or 200), "h": float(n.get("height") or st_.get("height") or 100)})
            continue
        ports = []
        for j, p in enumerate(dd.get("ports") or dd.get("connectors") or []):
            nm = p.get("label") or p.get("name") or ("Port %d" % (j + 1))
            dr = str(p.get("direction") or p.get("dir") or p.get("type") or "").lower()
            side = "L" if dr.startswith(("in", "input", "target", "bi")) else "R"
            ports.append({"id": str(p.get("id", "p%d" % j)), "name": nm, "side": side, "sig": p.get("signalType") or p.get("signal") or ""})
        devs.append({"id": str(n.get("id", i)), "name": dd.get("label") or dd.get("name") or ("Gerät %d" % (i + 1)),
                     "mfr": dd.get("manufacturer") or "", "model": dd.get("model") or dd.get("deviceType") or "",
                     "x": float(pos.get("x", 0)), "y": float(pos.get("y", 0)), "ports": ports})
    for e in d.get("edges") or d.get("connections") or []:
        a = (str(e.get("source")), str(e.get("sourceHandle") or ""))
        b = (str(e.get("target")), str(e.get("targetHandle") or ""))
        wires.append({"a": list(a), "b": list(b), "sig": (e.get("data") or {}).get("signalType", "")})
    return {"project": {"title": d.get("name") or "EasySchematic"}, "sheets": [{"name": "Blatt 1", "devices": devs, "wires": wires,
                                                                                  "rooms": rooms, "texts": []}]}


def own_pdf(path):
    """simple drawing of a *.paschem / EasySchematic JSON -> PDF (one page per sheet)"""
    from PySide6.QtCore import QPointF, QRectF, QMarginsF, Qt
    from PySide6.QtGui import QPdfWriter, QPainter, QPen, QColor, QFont, QFontMetricsF, QPageSize, QPageLayout, QBrush
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if "sheets" not in d:
        d = _easy_to_doc(d)
    prj = d.get("project") or {}
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, os.path.splitext(os.path.basename(path))[0] + "_eigen.pdf")
    fmt = prj.get("format", "A3") if prj.get("format") in ("A4", "A3", "A2", "A1", "A0") else "A3"
    wr = QPdfWriter(out)
    wr.setResolution(600)
    wr.setPageLayout(QPageLayout(QPageSize(getattr(QPageSize, fmt)), QPageLayout.Landscape, QMarginsF(0, 0, 0, 0), QPageLayout.Millimeter))
    pa = QPainter(wr)
    k = 600 / 25.4
    first = True
    for sh in d.get("sheets", []):
        if not first:
            wr.newPage()
        first = False
        W, H = wr.width() / k, wr.height() / k
        devs = sh.get("devices", [])
        rooms = sh.get("rooms", [])
        texts = sh.get("texts", [])
        geo, ports = {}, {}
        f11, f12 = QFont("Arial"), QFont("Arial")
        f11.setPixelSize(11)
        f12.setPixelSize(12)
        f12.setBold(True)
        fm, fb = QFontMetricsF(f11), QFontMetricsF(f12)
        for dv in devs:
            L = [p for p in dv.get("ports", []) if p.get("side", "L") == "L"]
            R = [p for p in dv.get("ports", []) if p.get("side") == "R"]
            wl = max([fm.horizontalAdvance(p.get("name", "")) for p in L] + [0])
            wr_ = max([fm.horizontalAdvance(p.get("name", "")) for p in R] + [0])
            sub = " · ".join(x for x in (dv.get("tag"), dv.get("mfr"), dv.get("model")) if x)
            head = max(fb.horizontalAdvance(dv.get("name", "")), fm.horizontalAdvance(sub))
            w = math.ceil(max(140, head + 24, wl + wr_ + 52) / 20) * 20
            h = HEAD + max(len(L), len(R), 1) * ROW
            x, y = float(dv.get("x", 0)), float(dv.get("y", 0))
            geo[dv["id"]] = (x, y, w, h, L, R, sub)
            for i, p in enumerate(L):
                ports[(dv["id"], p["id"])] = (x, y + HEAD + i * ROW + ROW / 2, -1)
            for i, p in enumerate(R):
                ports[(dv["id"], p["id"])] = (x + w, y + HEAD + i * ROW + ROW / 2, 1)
        xs = [g[0] for g in geo.values()] + [g[0] + g[2] for g in geo.values()] + [r.get("x", 0) for r in rooms] + \
             [r.get("x", 0) + r.get("w", 0) for r in rooms]
        ys = [g[1] for g in geo.values()] + [g[1] + g[3] for g in geo.values()] + [r.get("y", 0) for r in rooms] + \
             [r.get("y", 0) + r.get("h", 0) for r in rooms]
        if not xs:
            continue
        x0, x1, y0, y1 = min(xs) - 40, max(xs) + 40, min(ys) - 40, max(ys) + 40
        frame = (15.0, 10.0, W - 10.0, H - 10.0)
        tb_h = 25.0
        aw, ah = frame[2] - frame[0] - 10, frame[3] - frame[1] - tb_h - 10
        s = min(aw / (x1 - x0), ah / (y1 - y0))                       # plan units -> mm, as large as possible, centred
        ox = frame[0] + 5 + (aw - (x1 - x0) * s) / 2 - x0 * s
        oy = frame[1] + 5 + (ah - (y1 - y0) * s) / 2 - y0 * s
        P = lambda x, y: QPointF((ox + x * s) * k, (oy + y * s) * k)
        pa.save()
        pen = QPen(QColor("black"))
        pen.setWidthF(0.5 * k)
        pa.setPen(pen)
        pa.setBrush(Qt.NoBrush)
        pa.drawRect(QRectF(frame[0] * k, frame[1] * k, (frame[2] - frame[0]) * k, (frame[3] - frame[1]) * k))
        pa.drawLine(QPointF(frame[0] * k, (frame[3] - tb_h) * k), QPointF(frame[2] * k, (frame[3] - tb_h) * k))
        ft = QFont("Arial")
        ft.setPixelSize(int(4.0 * k))
        pa.setFont(ft)
        pa.drawText(QPointF((frame[0] + 4) * k, (frame[3] - tb_h + 8) * k), "%s - %s" % (prj.get("title", ""), sh.get("name", "")))
        ft.setPixelSize(int(2.5 * k))
        pa.setFont(ft)
        pa.drawText(QPointF((frame[0] + 4) * k, (frame[3] - tb_h + 15) * k),
                    "  ".join(x for x in (prj.get("number"), prj.get("customer"), prj.get("drawing"), prj.get("author"), prj.get("date"),
                                          ("Rev. " + prj["rev"]) if prj.get("rev") else "") if x))
        ft.setPixelSize(int(2.2 * k))
        pa.setFont(ft)
        pa.drawText(QPointF((frame[2] - 70) * k, (frame[3] - 3) * k), "aus PA Schematic - %s" % os.path.basename(path))
        thin = QPen(QColor("#555555"))
        thin.setWidthF(0.25 * k)
        thin.setStyle(Qt.DashLine)
        for r in rooms:
            pa.setPen(thin)
            pa.drawRect(QRectF(P(r.get("x", 0), r.get("y", 0)), P(r.get("x", 0) + r.get("w", 0), r.get("y", 0) + r.get("h", 0))))
            ft.setPixelSize(int(max(2.0, 14 * s) * k))
            pa.setFont(ft)
            pa.drawText(P(r.get("x", 0) + 8, r.get("y", 0) + 20), r.get("name", ""))
        for wv in sh.get("wires", []):
            a, b = ports.get(tuple(wv.get("a", [None, None]))), ports.get(tuple(wv.get("b", [None, None])))
            if not a or not b:
                continue
            sig = wv.get("sig") or ""
            pw = QPen(QColor(next((c for kk, c in SIG_COL.items() if kk.lower() in sig.lower()), "#333333")))
            pw.setWidthF(0.3 * k)
            pa.setPen(pw)
            pts = [(a[0], a[1]), (a[0] + 20 * a[2], a[1])]
            if wv.get("pts"):
                pts += [tuple(q) for q in wv["pts"]]
            else:
                mx = (pts[-1][0] + b[0] + 20 * b[2]) / 2
                pts += [(mx, a[1]), (mx, b[1])]
            pts += [(b[0] + 20 * b[2], b[1]), (b[0], b[1])]
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                pa.drawLine(P(ax, ay), P(bx, by))
            if wv.get("label") or wv.get("nr"):
                ft.setPixelSize(int(max(1.8, 9 * s) * k))
                pa.setFont(ft)
                pa.drawText(P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 3), str(wv.get("label") or wv.get("nr")))
        for dv in devs:
            x, y, w, h, L, R, sub = geo[dv["id"]]
            pd = QPen(QColor("black"))
            pd.setWidthF(0.35 * k)
            pa.setPen(pd)
            pa.drawRect(QRectF(P(x, y), P(x + w, y + h)))
            pa.drawLine(P(x, y + HEAD - 4), P(x + w, y + HEAD - 4))
            ft.setPixelSize(int(max(1.8, 12 * s) * k))
            ft.setBold(True)
            pa.setFont(ft)
            pa.drawText(P(x + 6, y + 16), dv.get("name", ""))
            ft.setBold(False)
            ft.setPixelSize(int(max(1.5, 10 * s) * k))
            pa.setFont(ft)
            if sub:
                pa.drawText(P(x + 6, y + 31), sub)
            fmp = QFontMetricsF(ft)
            for i, p in enumerate(L):
                pa.drawText(P(x + 6, y + HEAD + i * ROW + 14), p.get("name", ""))
                pa.drawLine(P(x - 6, y + HEAD + i * ROW + ROW / 2), P(x, y + HEAD + i * ROW + ROW / 2))
            for i, p in enumerate(R):
                tw = fmp.horizontalAdvance(p.get("name", "")) / (s * k)
                pa.drawText(P(x + w - 6 - tw, y + HEAD + i * ROW + 14), p.get("name", ""))
                pa.drawLine(P(x + w, y + HEAD + i * ROW + ROW / 2), P(x + w + 6, y + HEAD + i * ROW + ROW / 2))
        for t in texts:
            ft.setPixelSize(int(max(1.8, float(t.get("size", 12)) * s) * k))
            pa.setFont(ft)
            pa.setPen(QPen(QColor("black")))
            pa.drawText(P(t.get("x", 0), t.get("y", 0) + 12), t.get("text", t.get("s", "")))
        pa.restore()
    pa.end()
    return out


def to_pdf(path):
    """any plan PA Schematic opens -> (pdf, note). PA Schematic draws it when installed, else the own drawing."""
    pdf, note = via_schematic(path)
    if pdf:
        return pdf, note
    ext = os.path.splitext(path)[1].lower()
    if ext == ".paschem" or (ext == ".json" and is_schematic_json(path)):
        return own_pdf(path), "eigene Darstellung von PA CAD (%s)" % note
    raise ValueError("Diesen Plan kann nur PA Schematic lesen - %s" % note)
