# -*- coding: utf-8 -*-
# PA SchemaCAD - schemacad_print.py
# Version : 2.1.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : printing in PA SchemaCAD (v2.1.0)
#           - Datei > Drucken / Druckvorschau / Projekt drucken in the Konstruktion, Projekt drucken in the Schaltplan
#           - print window: what is open (3D view, part as drawing, plan) and EVERYTHING of the project
#             (drawings, DWG / DXF with all sheets, PDF, pictures, parts and assemblies as drawing with the
#             standard views, plans with all sheets and racks) - tick what is wanted, all / nothing per group
#           - a drawing (also one made from a PDF) prints from its window: Drucken (Strg+P), all sheets or one
#           - project view (tab Projekt): printer button and right click > Drucken
#           - EVERYTHING that can be exported can be printed: every export that asks for a file name (PDF, Excel,
#             CSV, picture, SVG - lists, reports, labels, analysis report, plan viewer ... in both parts and in
#             all their windows) first offers "Als Datei speichern / Drucken / Druckvorschau"; the lists and
#             exports of the open part and plan also stand in the print window
#           Way: every job becomes a PDF (the exports the program has anyway), the pages are drawn on the
#           printer with the PDF reader (pypdfium2), sharp at the resolution of the printer, fitted to the
#           paper, portrait / landscape per page. The same pages can be saved as ONE PDF.
import os
import re
import shutil
import tempfile

from PySide6.QtCore import Qt, QRectF, QSizeF, QMarginsF, QTimer, QSettings
from PySide6.QtGui import (QImage, QPainter, QPageLayout, QPageSize, QPdfWriter, QKeySequence, QAction, QColor, QBrush,
                           QTextDocument, QDesktopServices)
from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem, QPushButton,
                               QLabel, QCheckBox, QMessageBox, QFileDialog, QProgressDialog, QToolButton, QMenu)
from PySide6.QtPrintSupport import QPrinter, QPrintDialog, QPrintPreviewDialog

VERSION = "2.1.0"
APP = "PA SchemaCAD"
IMG_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tif", ".tiff")
D2_EXT = (".dwg", ".dxf")
D3_EXT = (".pacad", ".step", ".stp", ".iges", ".igs", ".stl", ".brep", ".ipt")
PLAN_EXT = (".paschem",)
MAX_PIXELS = 36e6                                   # one page as picture for the printer (A0 at 300 dpi would be 140 MP)
TEST = {}                                           # tests: "printer" -> QPrinter (no dialog)


def tmp_dir():
    d = os.path.join(tempfile.gettempdir(), "PA_SchemaCAD_Druck")
    os.makedirs(d, exist_ok=True)
    return d


def tmp_pdf(name):
    base = re.sub(r"[^\w.-]+", "_", os.path.splitext(os.path.basename(name))[0])[:60] or "Seite"
    d = tmp_dir()
    i = 0
    while True:
        p = os.path.join(d, "%s%s.pdf" % (base, ("_%d" % i) if i else ""))
        if not os.path.exists(p):
            return p
        i += 1


def clean_tmp():
    shutil.rmtree(tmp_dir(), ignore_errors=True)


def printable(path):
    e = os.path.splitext(path)[1].lower()
    return e in IMG_EXT + D2_EXT + D3_EXT + PLAN_EXT + (".pdf", ".svg", ".pacadzng", ".pacadasm")


def kind_text(path):
    e = os.path.splitext(path)[1].lower()
    if e == ".pdf":
        return "PDF, alle Seiten"
    if e in IMG_EXT or e == ".svg":
        return "Bild"
    if e == ".pacadzng":
        return "Zeichnung, alle Blätter"
    if e in D2_EXT:
        return "%s, alle Blätter" % e[1:].upper()
    if e in D3_EXT or e == ".pacadasm":
        return "als Zeichnung mit Standardansichten"
    if e in PLAN_EXT:
        return "Plan, alle Blätter und Racks"
    return "nicht druckbar"


# ------------------------------------------------------------------ everything -> PDF
def image_to_pdf(src, out, title=""):
    img = src if isinstance(src, QImage) else QImage(src)
    if img.isNull():
        raise ValueError("Das Bild ließ sich nicht lesen.")
    w = QPdfWriter(out)
    w.setResolution(300)
    land = img.width() >= img.height()
    w.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Landscape if land else QPageLayout.Portrait,
                                QMarginsF(8, 8, 8, 8), QPageLayout.Millimeter))
    p = QPainter()
    if not p.begin(w):
        raise OSError(out)
    W, H = w.width(), w.height()
    top = 0
    if title:
        f = p.font()
        f.setPointSizeF(9)
        p.setFont(f)
        top = int(p.fontMetrics().height() * 1.5)
        p.drawText(QRectF(0, 0, W, top), Qt.AlignLeft | Qt.AlignVCenter, title)
    k = min(W / img.width(), (H - top) / img.height())
    tw, th = img.width() * k, img.height() * k
    p.setRenderHint(QPainter.SmoothPixmapTransform, True)
    p.drawImage(QRectF((W - tw) / 2, top + (H - top - th) / 2, tw, th), img)
    p.end()
    return out


def svg_to_pdf(src, out):
    from PySide6.QtSvg import QSvgRenderer
    r = QSvgRenderer(src)
    if not r.isValid():
        raise ValueError("Die SVG-Datei ließ sich nicht lesen.")
    s = r.defaultSize()
    w = QPdfWriter(out)
    w.setResolution(300)
    w.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Landscape if s.width() >= s.height() else QPageLayout.Portrait,
                                QMarginsF(8, 8, 8, 8), QPageLayout.Millimeter))
    p = QPainter()
    if not p.begin(w):
        raise OSError(out)
    k = min(w.width() / max(1, s.width()), w.height() / max(1, s.height()))
    tw, th = s.width() * k, s.height() * k
    r.render(p, QRectF((w.width() - tw) / 2, (w.height() - th) / 2, tw, th))
    p.end()
    return out


def table_pdf(tables, out, title=""):
    """[(name, rows)] -> PDF with one table each (lists from Excel / CSV)"""
    import html
    parts = ["<html><body style='font-family:Arial; font-size:8pt;'>"]
    for name, rows in tables:
        rows = [r for r in rows if any(str(c or "").strip() for c in r)]
        if not rows:
            continue
        parts.append("<h3>%s</h3>" % html.escape(" - ".join(x for x in (title, name) if x)))
        parts.append("<table border='0.5' cellspacing='0' cellpadding='2' width='100%'>")
        for i, r in enumerate(rows):
            tag = "th" if i == 0 else "td"
            bg = " bgcolor='#3C4860'" if i == 0 else (" bgcolor='#F2F2F7'" if i % 2 == 0 else "")
            col = " style='color:white;'" if i == 0 else ""
            parts.append("<tr%s>%s</tr>" % (bg, "".join("<%s%s>%s</%s>" % (tag, col, html.escape("" if c is None else str(c)), tag) for c in r)))
        parts.append("</table><br>")
    parts.append("</body></html>")
    if len(parts) == 2:
        raise ValueError("die Liste ist leer")
    w = QPdfWriter(out)
    w.setResolution(150)
    wide = max((len(r) for _n, rows in tables for r in rows), default=0) > 5
    w.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Landscape if wide else QPageLayout.Portrait,
                                QMarginsF(12, 12, 12, 12), QPageLayout.Millimeter))
    doc = QTextDocument()
    doc.setHtml("".join(parts))
    doc.setPageSize(QSizeF(w.width(), w.height()))
    doc.print_(w)
    return out


def csv_rows(path):
    import csv
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    head = txt.split("\n", 1)[0]
    delim = ";" if head.count(";") >= head.count(",") and ";" in head else ("\t" if "\t" in head else ",")
    return list(csv.reader(txt.splitlines(), delimiter=delim))


def any_to_pdf(path, maker=None):
    """an exported file -> PDF for the printer (PDF, picture, SVG, CSV, Excel; drawings with maker)"""
    e = os.path.splitext(path)[1].lower()
    name = os.path.splitext(os.path.basename(path))[0]
    if e == ".pdf":
        return path
    if e in IMG_EXT:
        return image_to_pdf(path, tmp_pdf(path))
    if e == ".svg":
        return svg_to_pdf(path, tmp_pdf(path))
    if e == ".csv":
        return table_pdf([("", csv_rows(path))], tmp_pdf(path), name)
    if e == ".xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(path, data_only=True)
        return table_pdf([(ws.title, [list(r) for r in ws.iter_rows(values_only=True)]) for ws in wb.worksheets], tmp_pdf(path), name)
    if maker is not None and e in D2_EXT:
        return maker.file(path)
    raise ValueError("das Format %s lässt sich nicht drucken" % (e or "?"))


# ------------------------------------------------------------------ every export can be printed
EXPORT_EXT = (".pdf", ".xlsx", ".csv", ".png", ".jpg", ".jpeg", ".svg")
HOOK = {"orig": None, "capture": None, "pending": [], "info": None, "url": None, "win": None, "ask": None}


def _filter_exts(flt):
    return [x.lower() for x in re.findall(r"\*(\.\w+)", flt or "")]


def _export_ext(start, flt):
    """extension of the export if it is a printable export format and the first choice of the dialog, else None"""
    e = os.path.splitext(start or "")[1].lower()
    exts = _filter_exts(flt)
    if not e and exts:
        e = exts[0]
    if e in EXPORT_EXT:
        return e
    return None


def ask_enabled():
    return str(QSettings("PA_SchemaCAD", "Drucken").value("export_fragen", "1")) == "1"


def set_ask(on):
    QSettings("PA_SchemaCAD", "Drucken").setValue("export_fragen", "1" if on else "0")


def _ask(parent, caption):
    if HOOK["ask"] is not None:                         # tests
        return HOOK["ask"]
    mb = QMessageBox(parent)
    mb.setWindowTitle("Exportieren oder drucken")
    mb.setIcon(QMessageBox.Question)
    mb.setText("%s\n\nAls Datei speichern oder gleich drucken?" % (caption or "Export"))
    b_file = mb.addButton("Als Datei speichern ...", QMessageBox.AcceptRole)
    b_print = mb.addButton("Drucken ...", QMessageBox.ActionRole)
    b_prev = mb.addButton("Druckvorschau ...", QMessageBox.ActionRole)
    mb.addButton("Abbrechen", QMessageBox.RejectRole)
    mb.setDefaultButton(b_file)
    cb = QCheckBox("Nicht mehr fragen - immer als Datei speichern (wieder einschalten: Datei > Drucken)")
    mb.setCheckBox(cb)
    mb.exec()
    c = mb.clickedButton()
    if cb.isChecked() and c is b_file:
        set_ask(False)
    return "file" if c is b_file else "print" if c is b_print else "preview" if c is b_prev else None


def _tmp_export(start, e):
    base = re.sub(r"[^\w.-]+", "_", os.path.splitext(os.path.basename(start or ""))[0])[:60] or "Export"
    d = os.path.join(tmp_dir(), "export")
    os.makedirs(d, exist_ok=True)
    i = 0
    while True:
        p = os.path.join(d, "%s%s%s" % (base, ("_%d" % i) if i else "", e))
        if not os.path.exists(p):
            return p
        i += 1


def _save_name(parent=None, caption="", dir="", filter="", selectedFilter="", *a, **k):
    caption = k.pop("caption", caption)
    start = k.pop("dir", dir)
    flt = k.pop("filter", filter)
    sel = k.pop("selectedFilter", selectedFilter)
    e = _export_ext(start, flt)
    first = next((f for f in (flt or "").split(";;") if e and e in f.lower()), sel or (flt or "").split(";;")[0])
    if HOOK["capture"] is not None:                      # the print window runs an export: file into the temp folder
        if e is None:
            return ("", "")
        p = _tmp_export(start, e)
        HOOK["capture"].append(p)
        return (p, first)
    if e is not None and ask_enabled():
        r = _ask(parent, caption)
        if r is None:
            return ("", "")
        if r != "file":
            p = _tmp_export(start, e)
            HOOK["pending"].append({"path": p, "how": r, "parent": parent, "title": caption or "Export", "n": 0, "size": -1})
            QTimer.singleShot(150, _flush)
            return (p, first)
    return HOOK["orig"](parent, caption, start, flt, sel, *a, **k)


def _flush():
    """the export has written its file: print it"""
    if not HOOK["pending"]:
        return
    job = HOOK["pending"][0]
    p = job["path"]
    job["n"] += 1
    size = os.path.getsize(p) if os.path.isfile(p) else -1
    done = size > 0 and size == job["size"]
    if done and p.lower().endswith(".pdf"):              # a PDF is complete when its end mark is written
        try:
            with open(p, "rb") as fh:
                fh.seek(max(0, size - 1024))
                done = b"%%EOF" in fh.read()
        except Exception:
            done = False
    if not done:                                         # not there yet or still growing
        job["size"] = size
        if job["n"] > 400:                               # two minutes: the export was cancelled or failed
            HOOK["pending"].pop(0)
        if HOOK["pending"]:
            QTimer.singleShot(300, _flush)
        return
    HOOK["pending"].pop(0)
    parent = job["parent"]
    try:
        parent.isVisible()
    except Exception:
        parent = None
    parent = parent or QApplication.activeWindow() or HOOK["win"]
    try:
        maker = Maker(HOOK["win"]) if HOOK["win"] is not None else None
        pdf = any_to_pdf(p, maker)
    except Exception as ex:
        HOOK["info"](parent, APP, "Das ließ sich nicht drucken:\n%s" % ex)
        pdf = None
    if pdf:
        print_pdfs(parent, [pdf], re.sub(r"\s*\.\.\.\s*$", "", job["title"]), preview=(job["how"] == "preview"))
    if HOOK["pending"]:
        QTimer.singleShot(150, _flush)


def _quiet():
    return HOOK["capture"] is not None or bool(HOOK["pending"])


def _information(*a, **k):
    if _quiet():                                         # "Gespeichert: <temp file>" makes no sense when printing
        return QMessageBox.Ok
    return HOOK["info"](*a, **k)


def _open_url(*a, **k):
    if _quiet():                                         # do not open the temp file in the PDF viewer
        return True
    return HOOK["url"](*a, **k)


def install_export_hook(win=None):
    if HOOK["orig"] is None:
        HOOK["orig"] = QFileDialog.getSaveFileName
        HOOK["info"] = QMessageBox.information
        HOOK["url"] = QDesktopServices.openUrl
        QFileDialog.getSaveFileName = staticmethod(_save_name)
        QMessageBox.information = staticmethod(_information)
        QDesktopServices.openUrl = staticmethod(_open_url)
    HOOK["win"] = win


def capture(fn):
    """run an export function; its files go to the temp folder -> list of written files"""
    HOOK["capture"] = got = []
    try:
        fn()
    finally:
        HOOK["capture"] = None
    return [p for p in got if os.path.isfile(p) and os.path.getsize(p) > 0]


def _dark(img):
    """True if the picture is (nearly) all black - a 3D window grabbed the wrong way"""
    if img.isNull():
        return True
    w, h = img.width(), img.height()
    for i in range(1, 12):
        for k in range(1, 12):
            c = img.pixelColor(w * i // 12, h * k // 12)
            if c.red() + c.green() + c.blue() > 40:
                return False
    return True


def view_image(viewer):
    """the 3D view as picture, read from the 3D window itself (a plain widget grab is black on Windows)"""
    try:
        from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
        from vtkmodules.vtkIOImage import vtkPNGWriter
        rw = viewer.vtk.GetRenderWindow()
        rw.Render()
        f = vtkWindowToImageFilter()
        f.SetInput(rw)
        f.ReadFrontBufferOff()
        f.Update()
        p = os.path.join(tmp_dir(), "ansicht_3d.png")
        wr = vtkPNGWriter()
        wr.SetFileName(p)
        wr.SetInputConnection(f.GetOutputPort())
        wr.Write()
        img = QImage(p)
        if not _dark(img):
            return img
    except Exception as e:
        print("3D-Bild:", e)
    img = viewer.grab().toImage()
    if _dark(img):
        try:
            scr = viewer.screen()
            g = viewer.mapToGlobal(viewer.rect().topLeft())
            img2 = scr.grabWindow(0, g.x() - scr.geometry().x(), g.y() - scr.geometry().y(), viewer.width(), viewer.height()).toImage()
            if not _dark(img2):
                return img2
        except Exception:
            pass
    return img


class Maker:
    """turns a job into a PDF. win = the PA SchemaCAD window (cad, sch, C)"""

    def __init__(self, win):
        self.win = win
        self.C = win.C
        self.cad = win.cad
        self.sch = win.sch

    # ---- what is open
    def cad_view(self):
        return image_to_pdf(view_image(self.cad.viewer), tmp_pdf("Ansicht_3D"), "%s - 3D-Ansicht" % self.cad_name())

    def cad_name(self):
        d = self.cad.doc
        return (d.meta.get("benennung") or (os.path.splitext(os.path.basename(d.path))[0] if d.path else "") or "Unbenannt")

    def _info(self, meta, shape=None, rho=None):
        info = {k: str(meta.get(k, "") or "") for k in ("benennung", "zeichnungsnr", "werkstoff", "bemerkung")}
        info["masse"] = ""
        info["bom"] = []
        info["blatt"] = "1/1"
        return info

    def shape_pdf(self, shape, meta, name):
        if shape is None:
            raise ValueError("kein Körper (leeres Bauteil oder nur Skizzen)")
        DR = self.C.DR
        sheet, _sc = DR.make_drawing(shape, self._info(meta))
        out = tmp_pdf(name)
        DR.export_pdf(sheet, out)
        return out

    def cad_drawing(self):
        return self.shape_pdf(self.cad.shape, self.cad.doc.meta, self.cad_name())

    def _snap(self):
        try:
            return self.sch.snapshot()
        except Exception:
            return None

    def _keep_state(self, snap0):
        """drawing a plan lets the Schaltplan part note values it works out (connection keys ...) in the plan - that is
        no change by the user: the plan stays 'saved' / 'not changed' exactly as it was before printing"""
        sch = self.sch
        snap1 = self._snap()
        if snap0 is None or snap1 is None or snap1 == snap0:
            return
        try:
            if sch.undo and sch.undo[-1] == snap0:
                sch.undo[-1] = snap1
            if getattr(sch, "saved", None) == snap0:
                sch.saved = snap1
        except Exception:
            pass

    def plan_now(self, lists=False):
        out = tmp_pdf(os.path.basename(self.sch.path) if getattr(self.sch, "path", None) else "Plan")
        snap0 = self._snap()
        try:
            self.sch.export_pdf(out, lists=lists)
        finally:
            self._keep_state(snap0)
        return out

    def export(self, fn):
        """an export of the program (asks for a file name) -> PDF"""
        files = capture(fn)
        if not files:
            raise ValueError("der Export hat nichts geschrieben (leer oder abgebrochen)")
        pdfs = [any_to_pdf(p, self) for p in files]
        return pdfs[0] if len(pdfs) == 1 else merge_pdfs(pdfs, tmp_pdf("Export"))

    def exports(self):
        """[(group, text, function)] - the lists and exports of what is open"""
        out = []
        cad, sch = self.cad, self.sch
        if getattr(cad, "shape", None) is not None:
            g = "Listen der Konstruktion"
            out.append((g, "Stückliste", lambda: cad.export_bom("pdf")))
            out.append((g, "Parameter", lambda: cad.export_params("pdf")))
            out.append((g, "Physik (iProperties)", cad.export_phys))
        try:
            xm = None
            for a in sch.menuBar().actions():
                if a.menu() and a.text().replace("&", "") == "Datei":
                    xm = next((b.menu() for b in a.menu().actions() if b.menu() and b.text().replace("&", "") == "Exportieren"), None)
            for a in (xm.actions() if xm is not None else []):
                t = a.text().replace("&", "")
                if a.isSeparator() or a.menu() or "JSON" in t or t.startswith("DXF"):
                    continue
                out.append(("Listen und Exporte des Schaltplans", re.sub(r"\s*\.\.\.\s*$", "", t), a.trigger))
        except Exception as e:
            print("Drucken (Exporte):", e)
        return out

    # ---- files
    def file(self, path, lists=False):
        C = self.C
        e = os.path.splitext(path)[1].lower()
        if not os.path.isfile(path):
            raise ValueError("Datei nicht gefunden")
        if e == ".pdf":
            return path
        if e in IMG_EXT:
            return image_to_pdf(path, tmp_pdf(path), os.path.basename(path))
        if e == ".svg":
            return svg_to_pdf(path, tmp_pdf(path))
        if e == ".pacadzng":
            zd = C.DRU.DrawingDoc.load(path)
            d = C.DRU.DrawingDialog(self.cad, None, zd, None, C.num, self.cad.dsettings(), [])
            try:
                return drawing_pdf(d, name=path)
            finally:
                d.reject()
                d.deleteLater()
        if e in D2_EXT:
            d = C.DRU.DrawingDialog(self.cad, None, C.DRU.DrawingDoc(), None, C.num, self.cad.dsettings(), [])
            d.ASK_OWN = False                           # the sheet of the DWG with its own frame and title block, no question
            try:
                if not d.insert_plan_all(path):
                    raise ValueError("die Zeichnung ließ sich nicht lesen")
                return drawing_pdf(d, name=path)
            finally:
                d.reject()
                d.deleteLater()
        if e == ".pacad":
            doc = C.M.Document.load(path)
            shape = C.M.Builder(doc).rebuild()[0]
            meta = dict(doc.meta)
            meta.setdefault("benennung", os.path.splitext(os.path.basename(path))[0])
            return self.shape_pdf(shape, meta, path)
        if e == ".pacadasm":
            a = C.ASM.AsmDoc.load(path)
            return self.shape_pdf(a.compound(), {"benennung": os.path.splitext(os.path.basename(path))[0]}, path)
        if e == ".ipt":
            doc, _rep = C.IPT.part_document(path)
            return self.shape_pdf(C.M.Builder(doc).rebuild()[0], {"benennung": os.path.splitext(os.path.basename(path))[0]}, path)
        if e in D3_EXT:
            shape = C.IO.import_all_solids(path)
            return self.shape_pdf(shape, {"benennung": os.path.splitext(os.path.basename(path))[0]}, path)
        if e in PLAN_EXT:
            return self.plan_file(path, lists)
        raise ValueError("dieses Format lässt sich nicht drucken")

    def plan_file(self, path, lists=False):
        """a plan of the project that is not the open one: shown for a moment in the Schaltplan part, printed, the open
        plan comes back exactly as it was (content, undo, file name, saved state)"""
        import json
        sch, S = self.sch, self.win.S
        cur = getattr(sch, "path", None)
        if cur and os.path.normcase(os.path.abspath(cur)) == os.path.normcase(os.path.abspath(path)):
            return self.plan_now(lists)
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        if hasattr(S, "norm_doc"):
            doc = S.norm_doc(doc)
        keep = {k: getattr(sch, k) for k in ("path", "undo", "redo", "saved", "snaps", "snaps_dirty") if hasattr(sch, k)}
        for k in ("undo", "redo", "snaps"):             # copies: nothing that happens in between may reach the real lists
            if isinstance(keep.get(k), list):
                keep[k] = list(keep[k])
        was_loading = getattr(sch, "loading", False)
        snap0 = self._snap()
        mine = json.loads(json.dumps(sch.doc()))
        out = tmp_pdf(path)
        try:
            sch.loading = True                          # no undo steps while the other plan is shown
            sch.path = path
            sch.load_doc(doc)
            sch.export_pdf(out, lists=lists)
        finally:
            sch.load_doc(mine)
            QApplication.processEvents()
            sch.loading = was_loading
            for k, v in keep.items():
                setattr(sch, k, v)
            self._keep_state(snap0)
            try:
                sch.refresh_all()
            except Exception:
                pass
        return out


def drawing_pdf(dlg, only=None, name=None):
    """the sheets of an open drawing window as PDF (only = index of one sheet)"""
    DR = __import__("pacad_drawing")
    sheets = dlg.all_sheets()
    if only is not None:
        sheets = [sheets[only]]
    out = tmp_pdf(name or (dlg.tb["zeichnungsnr"].text() or "Zeichnung"))
    if len(sheets) == 1:
        DR.export_pdf(sheets[0], out)
    else:
        DR.export_pdf_multi(sheets, out)
    return out


# ------------------------------------------------------------------ PDF pages -> printer
def _pdfium():
    try:
        import pypdfium2 as pdfium
        return pdfium
    except Exception:
        raise RuntimeError("Zum Drucken fehlt der PDF-Leser (pypdfium2).")


def count_pages(pdfs):
    pdfium = _pdfium()
    n = 0
    for p in pdfs:
        d = pdfium.PdfDocument(p)
        n += len(d)
        d.close()
    return n


def paint(printer, pdfs, first=None, last=None, progress=None):
    """draw the pages of the PDFs on the printer (pages first..last, counted from 1 over all files)"""
    pdfium = _pdfium()
    pages = []
    docs = []
    for p in pdfs:
        d = pdfium.PdfDocument(p)
        docs.append(d)
        for i in range(len(d)):
            pages.append((d, i))
    if first:
        pages = pages[max(0, first - 1):(last or len(pages))]
    if not pages:
        return 0

    def orient(page):
        w, h = page.get_size()
        printer.setPageOrientation(QPageLayout.Landscape if w > h else QPageLayout.Portrait)
        return w, h

    painter = QPainter()
    orient(pages[0][0][pages[0][1]])
    if not painter.begin(printer):
        for d in docs:
            d.close()
        raise RuntimeError("Der Drucker nimmt den Auftrag nicht an.")
    done = 0
    try:
        for n, (d, i) in enumerate(pages):
            page = d[i]
            if n:
                orient(page)
                printer.newPage()
            w, h = page.get_size()
            vp = painter.viewport()
            k = min(vp.width() / w, vp.height() / h)        # device pixels per PDF point, page fitted to the paper
            dpi = min(k * 72.0, 300.0)
            sc = dpi / 72.0
            if w * sc * h * sc > MAX_PIXELS:
                sc *= (MAX_PIXELS / (w * sc * h * sc)) ** 0.5
            pil = page.render(scale=sc).to_pil().convert("RGB")
            data = pil.tobytes("raw", "RGB")
            img = QImage(data, pil.width, pil.height, pil.width * 3, QImage.Format_RGB888)
            tw, th = w * k, h * k
            painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
            painter.drawImage(QRectF(vp.x() + (vp.width() - tw) / 2, vp.y() + (vp.height() - th) / 2, tw, th), img)
            del img, data, pil
            done += 1
            if progress is not None and progress(n + 1, len(pages)) is False:
                break
    finally:
        painter.end()
        for d in docs:
            try:
                d.close()
            except Exception:
                pass
    return done


def print_pdfs(parent, pdfs, title="PA SchemaCAD", preview=False):
    """printer dialog (or preview) for the pages of the PDFs -> number of printed pages (0 = cancelled)"""
    pdfs = [p for p in pdfs if p and os.path.isfile(p)]
    total = count_pages(pdfs) if pdfs else 0
    if not total:
        QMessageBox.information(parent, APP, "Es gibt nichts zu drucken.")
        return 0
    printer = TEST.get("printer") or QPrinter(QPrinter.HighResolution)
    printer.setDocName(title)
    if preview and not TEST:
        dlg = QPrintPreviewDialog(printer, parent)
        dlg.setWindowTitle("Druckvorschau - %s (%d Seiten)" % (title, total))
        dlg.resize(1100, 800)
        dlg.paintRequested.connect(lambda pr: _paint_safe(parent, pr, pdfs))
        dlg.exec()
        return total
    if not TEST:
        dlg = QPrintDialog(printer, parent)
        dlg.setWindowTitle("Drucken - %s (%d Seiten)" % (title, total))
        dlg.setMinMax(1, total)
        dlg.setOption(QPrintDialog.PrintPageRange, True)
        if dlg.exec() != QDialog.Accepted:
            return 0
    first = last = None
    if printer.printRange() == QPrinter.PageRange and printer.fromPage() > 0:
        first, last = printer.fromPage(), printer.toPage() or total
    n = (last - first + 1) if first else total
    prog = None
    if n > 1 and not TEST:
        prog = QProgressDialog("Seite 1 von %d ..." % n, "Abbrechen", 0, n, parent)
        prog.setWindowTitle("Drucken")
        prog.setWindowModality(Qt.WindowModal)
        prog.setMinimumDuration(0)

    def step(i, m):
        if prog is None:
            return True
        prog.setValue(i)
        prog.setLabelText("Seite %d von %d ..." % (min(i + 1, m), m))
        QApplication.processEvents()
        return not prog.wasCanceled()
    QApplication.setOverrideCursor(Qt.WaitCursor)
    try:
        done = paint(printer, pdfs, first, last, step)
    except Exception as e:
        QApplication.restoreOverrideCursor()
        QMessageBox.warning(parent, APP, "Drucken ging nicht:\n%s" % e)
        return 0
    finally:
        if prog is not None:
            prog.close()
    QApplication.restoreOverrideCursor()
    return done


def _paint_safe(parent, printer, pdfs):
    try:
        paint(printer, pdfs)
    except Exception as e:
        QMessageBox.warning(parent, APP, "Die Vorschau ließ sich nicht zeichnen:\n%s" % e)


def merge_pdfs(pdfs, out):
    from pypdf import PdfWriter
    w = PdfWriter()
    for p in pdfs:
        w.append(p)
    with open(out, "wb") as fh:
        w.write(fh)
    w.close()
    return out


# ------------------------------------------------------------------ the drawing window
def install_drawing(dlg, box_layout):
    """button 'Drucken' with menu and Strg+P in a drawing window (called by pacad_drawing_ui)"""
    b = QToolButton()
    b.setText("Drucken ...  (Strg+P)")
    b.setToolTip("Die Zeichnung drucken - alle Blätter oder nur das gezeigte, mit Vorschau. Gilt für jede Zeichnung, auch für eine "
                 "aus PDF, DWG oder einem Plan.")
    b.setToolButtonStyle(Qt.ToolButtonTextOnly)
    b.setPopupMode(QToolButton.MenuButtonPopup)
    b.setSizePolicy(dlg.b_save.sizePolicy())
    b.setMinimumHeight(dlg.b_save.sizeHint().height())
    m = QMenu(b)
    m.addAction("Alle Blätter drucken ...", lambda: print_drawing(dlg))
    m.addAction("Nur dieses Blatt drucken ...", lambda: print_drawing(dlg, one=True))
    m.addSeparator()
    m.addAction("Druckvorschau ...", lambda: print_drawing(dlg, preview=True))
    b.setMenu(m)
    b.clicked.connect(lambda: print_drawing(dlg))
    box_layout.addWidget(b)
    a = QAction(dlg)
    a.setShortcut(QKeySequence.Print)
    a.triggered.connect(lambda: print_drawing(dlg))
    dlg.addAction(a)
    dlg.b_print = b
    return b


def print_drawing(dlg, one=False, preview=False):
    QApplication.setOverrideCursor(Qt.WaitCursor)
    try:
        pdf = drawing_pdf(dlg, only=dlg.cur if one else None)
    except Exception as e:
        QApplication.restoreOverrideCursor()
        QMessageBox.warning(dlg, APP, "Die Zeichnung ließ sich nicht für den Druck ausgeben:\n%s" % e)
        return 0
    QApplication.restoreOverrideCursor()
    name = dlg.tb["zeichnungsnr"].text() or dlg.tb["benennung"].text() or "Zeichnung"
    n = print_pdfs(dlg, [pdf], "Zeichnung %s" % name, preview)
    if n and not preview:
        dlg.hint("Gedruckt: %d Seite(n)." % n)
    return n


# ------------------------------------------------------------------ the print window
class PrintDialog(QDialog):
    """what shall be printed: the open things and everything of the project"""
    R_JOB = Qt.UserRole + 1

    def __init__(self, win, mode="current", paths=None, parent=None):
        super().__init__(parent or win)
        self.win = win
        self.maker = Maker(win)
        self.setWindowTitle("Drucken - %s" % APP)
        self.resize(760, 640)
        v = QVBoxLayout(self)
        pr = win.C.PRJ.active()
        lab = QLabel("Ankreuzen, was gedruckt wird. Projekt: <b>%s</b>. Ein Haken an der Gruppe wählt alles darunter." % pr.name)
        lab.setWordWrap(True)
        v.addWidget(lab)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Was", "Wie"])
        self.tree.setColumnWidth(0, 430)
        self.tree.itemChanged.connect(lambda *_: self._count())
        v.addWidget(self.tree, 1)
        hb = QHBoxLayout()
        for txt, fn in (("Alles", lambda: self._all(True)), ("Nichts", lambda: self._all(False))):
            b = QPushButton(txt)
            b.clicked.connect(fn)
            hb.addWidget(b)
        self.c_lists = QCheckBox("Schaltpläne mit Listen (Geräte, Kabel, Stückliste)")
        hb.addWidget(self.c_lists)
        self.c_ask = QCheckBox("Bei jedem Export 'Drucken' anbieten")
        self.c_ask.setToolTip("Jeder Export (PDF, Excel, CSV, Bild) in beiden Programmteilen fragt zuerst: als Datei speichern, drucken oder Vorschau")
        self.c_ask.setChecked(ask_enabled())
        self.c_ask.toggled.connect(set_ask)
        hb.addWidget(self.c_ask)
        hb.addStretch(1)
        self.l_n = QLabel("")
        hb.addWidget(self.l_n)
        v.addLayout(hb)
        hb2 = QHBoxLayout()
        self.b_prev = QPushButton("Druckvorschau ...")
        self.b_pdf = QPushButton("Als eine PDF speichern ...")
        self.b_print = QPushButton("Drucken ...")
        self.b_print.setDefault(True)
        self.b_print.setStyleSheet("background:#0a84ff; color:white; font-weight:bold; padding:5px 18px;")
        b_close = QPushButton("Schließen")
        self.b_prev.clicked.connect(lambda: self.go("preview"))
        self.b_pdf.clicked.connect(lambda: self.go("pdf"))
        self.b_print.clicked.connect(lambda: self.go("print"))
        b_close.clicked.connect(self.reject)
        hb2.addWidget(self.b_prev)
        hb2.addWidget(self.b_pdf)
        hb2.addStretch(1)
        hb2.addWidget(b_close)
        hb2.addWidget(self.b_print)
        v.addLayout(hb2)
        self.fill(mode, [os.path.normcase(os.path.abspath(p)) for p in (paths or [])])

    # ---- list
    def _group(self, title):
        g = QTreeWidgetItem([title, ""])
        f = g.font(0)
        f.setBold(True)
        g.setFont(0, f)
        g.setFlags(g.flags() | Qt.ItemIsUserCheckable | Qt.ItemIsAutoTristate)
        g.setCheckState(0, Qt.Unchecked)
        self.tree.addTopLevelItem(g)
        return g

    def _item(self, g, text, how, job, on, tip=""):
        it = QTreeWidgetItem(g, [text, how])
        it.setData(0, self.R_JOB, job)
        if job is None:
            it.setFlags(it.flags() & ~Qt.ItemIsUserCheckable & ~Qt.ItemIsEnabled)
            it.setForeground(0, QBrush(QColor("#8a93a6")))
        else:
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(0, Qt.Checked if on else Qt.Unchecked)
        if tip:
            it.setToolTip(0, tip)
        return it

    def fill(self, mode, paths):
        win, C = self.win, self.win.C
        self.tree.blockSignals(True)
        self.tree.clear()
        g = self._group("Gerade geöffnet")
        cad, sch = win.cad, win.sch
        cur_files = set()
        has_shape = getattr(cad, "shape", None) is not None
        nm = self.maker.cad_name()
        if has_shape:
            self._item(g, "Konstruktion: %s - 3D-Ansicht" % nm, "Bild, wie gerade zu sehen", ("cadview",), mode == "current" and win.mode == "cad")
            self._item(g, "Konstruktion: %s - als Zeichnung" % nm, "Standardansichten mit Maßen, A3", ("caddraw",), False)
        plan_has = any(sh.get("devices") or sh.get("texts") or sh.get("images") or sh.get("rooms") for sh in (getattr(sch, "sheets", None) or []))
        if plan_has:
            pn = os.path.basename(sch.path) if getattr(sch, "path", None) else "Plan (noch nicht gespeichert)"
            self._item(g, "Schaltplan: %s" % pn, "alle Blätter und Racks", ("plan",), mode == "current" and (win.mode == "sch" or not has_shape))
            if getattr(sch, "path", None):
                cur_files.add(os.path.normcase(os.path.abspath(sch.path)))
        if not g.childCount():
            self._item(g, "(nichts geöffnet, das sich drucken lässt)", "", None, False)
        g.setExpanded(True)
        self.exp_fns = []
        eg = {}
        for gname, text, fn in self.maker.exports():
            if gname.endswith("Schaltplans") and not plan_has:
                continue
            if gname not in eg:
                eg[gname] = self._group(gname)
            self.exp_fns.append(fn)
            self._item(eg[gname], text, "wie der Export, auf den Drucker", ("export", len(self.exp_fns) - 1), False)
        pr = C.PRJ.active()
        PJ = C.PJ
        groups = {k: self._group(n) for k, n in PJ.CATS}
        seen = set()
        files = sorted(pr.scan(), key=lambda f: os.path.basename(f["path"]).lower())
        for f in files:
            p = f["path"]
            key = os.path.normcase(os.path.abspath(p))
            if key in seen or not f.get("exists", True):
                continue
            seen.add(key)
            kind = f["kind"] if f["kind"] in groups else PJ.classify(p)
            gg = groups.get(kind, groups["sonst"])
            ok = printable(p)
            on = ok and ((mode == "project" and key not in cur_files) or key in paths)
            tip = p + ("\nIst gerade im Schaltplan offen - steht oben unter 'Gerade geöffnet'." if key in cur_files else "")
            self._item(gg, os.path.basename(p), kind_text(p), ("file", p) if ok else None, on, tip)
        for p in paths:                                  # chosen files that are not (yet) in the project list
            if p not in seen and os.path.isfile(p):
                gg = groups.get(PJ.classify(p), groups["sonst"])
                self._item(gg, os.path.basename(p), kind_text(p), ("file", p) if printable(p) else None, True, p)
        for k, n in PJ.CATS:
            gg = groups[k]
            if not gg.childCount():
                self.tree.takeTopLevelItem(self.tree.indexOfTopLevelItem(gg))
                continue
            gg.setText(0, "%s  (%d)" % (n, gg.childCount()))
            gg.setExpanded(True)
        self.tree.blockSignals(False)
        self._count()

    def _leaves(self):
        for i in range(self.tree.topLevelItemCount()):
            g = self.tree.topLevelItem(i)
            for k in range(g.childCount()):
                yield g.child(k)

    def _all(self, on):
        self.tree.blockSignals(True)
        for it in self._leaves():
            if it.data(0, self.R_JOB) is not None:
                it.setCheckState(0, Qt.Checked if on else Qt.Unchecked)
        self.tree.blockSignals(False)
        self._count()

    def jobs(self):
        return [(it.data(0, self.R_JOB), it.text(0)) for it in self._leaves()
                if it.data(0, self.R_JOB) is not None and it.checkState(0) == Qt.Checked]

    def _count(self):
        n = len(self.jobs())
        self.l_n.setText("%d gewählt" % n)
        for b in (self.b_prev, self.b_pdf, self.b_print):
            b.setEnabled(n > 0)

    # ---- make and print
    def make(self):
        """-> (pdf paths, [text of what failed])"""
        jobs = self.jobs()
        lists = self.c_lists.isChecked()
        pdfs, bad = [], []
        prog = None
        if len(jobs) > 1 and not TEST:
            prog = QProgressDialog("Wird vorbereitet ...", "Abbrechen", 0, len(jobs), self)
            prog.setWindowTitle("Drucken")
            prog.setWindowModality(Qt.WindowModal)
            prog.setMinimumDuration(0)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            for i, (job, text) in enumerate(jobs):
                if prog is not None:
                    prog.setValue(i)
                    prog.setLabelText("%d von %d: %s" % (i + 1, len(jobs), text))
                    QApplication.processEvents()
                    if prog.wasCanceled():
                        return None, bad
                try:
                    job = tuple(job)
                    if job[0] == "cadview":
                        pdfs.append(self.maker.cad_view())
                    elif job[0] == "caddraw":
                        pdfs.append(self.maker.cad_drawing())
                    elif job[0] == "plan":
                        pdfs.append(self.maker.plan_now(lists))
                    elif job[0] == "export":
                        QApplication.restoreOverrideCursor()           # the export may ask its own questions
                        try:
                            pdfs.append(self.maker.export(self.exp_fns[job[1]]))
                        finally:
                            QApplication.setOverrideCursor(Qt.WaitCursor)
                    else:
                        pdfs.append(self.maker.file(job[1], lists))
                except Exception as e:
                    bad.append("%s: %s" % (text, e))
        finally:
            QApplication.restoreOverrideCursor()
            if prog is not None:
                prog.close()
        return pdfs, bad

    def go(self, what):
        pdfs, bad = self.make()
        if pdfs is None:
            return
        if bad:
            QMessageBox.warning(self, APP, "Das ließ sich nicht für den Druck vorbereiten und fehlt im Ausdruck:\n\n" + "\n".join(bad[:15]))
        if not pdfs:
            return
        title = "Projekt %s" % self.win.C.PRJ.active().name
        if what == "pdf":
            pr = self.win.C.PRJ.active()
            path, _ = (HOOK["orig"] or QFileDialog.getSaveFileName)(self, "Als eine PDF speichern", os.path.join(pr.ws(), "%s_Druck.pdf" % re.sub(r"[^\w -]+", "_", pr.name)),
                                                  "PDF (*.pdf)")
            if not path:
                return
            if not path.lower().endswith(".pdf"):
                path += ".pdf"
            try:
                merge_pdfs(pdfs, path)
            except Exception as e:
                QMessageBox.warning(self, APP, "Die PDF ließ sich nicht schreiben:\n%s" % e)
                return
            QMessageBox.information(self, APP, "Gespeichert: %s\n%d Seiten." % (path, count_pages([path])))
            return
        n = print_pdfs(self, pdfs, title, preview=(what == "preview"))
        if n and what == "print":
            self.accept()


# ------------------------------------------------------------------ menus
def install(win):
    """Datei > Drucken in both parts, project view, drawing window"""
    cad, sch, C = win.cad, win.sch, win.C
    install_export_hook(win)

    def dialog(mode="current", paths=None, parent=None):
        clean_tmp()
        PrintDialog(win, mode, paths, parent).exec()
    win.print_dialog = dialog

    def quick(preview=False):
        """Datei > Drucken: straight to the printer when it is clear what is meant, else the print window"""
        dialog("current")
    # Konstruktion: Datei menu, in front of 'Einstellungen'
    try:
        m = next(a.menu() for a in cad.menuBar().actions() if a.menu() and a.text().replace("&", "") == "Datei")
        before = next((a for a in m.actions() if a.text().startswith("Einstellungen")), None)
        acts = []
        a1 = QAction("Drucken ...", cad)
        a1.setShortcut(QKeySequence.Print)
        a1.triggered.connect(lambda: quick())
        a2 = QAction("Projekt drucken ... (alle Zeichnungen, Pläne, Dateien - wählbar)", cad)
        a2.setShortcut(QKeySequence("Ctrl+Shift+P"))
        a2.triggered.connect(lambda: dialog("project"))
        acts = [a1, a2]
        if before is not None:
            m.insertActions(before, acts)
            m.insertSeparator(before)
        else:
            m.addActions(acts)
        cad.print_acts = acts
    except Exception as e:
        print("Drucken (Konstruktion):", e)
    # Schaltplan: Datei menu, behind its own 'Drucken ...'
    try:
        m = sch.menu_by_title("Datei") if hasattr(sch, "menu_by_title") else None
        if m is None:
            m = next(a.menu() for a in sch.menuBar().actions() if a.menu() and a.text().replace("&", "") == "Datei")
        own = next((a for a in m.actions() if a.text().replace("&", "").startswith("Drucken")), None)
        a3 = QAction("Projekt drucken ... (alle Pläne, Zeichnungen, Dateien - wählbar)", sch)
        a3.triggered.connect(lambda: dialog("project"))
        acts_ = m.actions()
        if own is not None and acts_.index(own) + 1 < len(acts_):
            m.insertAction(acts_[acts_.index(own) + 1], a3)
        else:
            m.addAction(a3)
        if own is not None:
            own.setText("Drucken ... (dieses Blatt und Racks)")
        sch.print_acts = [a3]
    except Exception as e:
        print("Drucken (Schaltplan):", e)
    C.PJ.PRINT = lambda parent, paths=None: dialog("files" if paths else "project", paths, None)
    try:
        cad.pbrowser.add_print()
    except Exception as e:
        print("Drucken (Projektansicht):", e)
    return dialog
