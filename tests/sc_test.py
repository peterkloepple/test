# PA SchemaCAD - Test des installierten Programms unter Windows (laeuft mit dem mitgelieferten Python). Autor: T. Pfeiffer
import sys, os, glob, time, json, zipfile, shutil, platform, traceback, faulthandler, importlib.util
faulthandler.dump_traceback_later(1200, exit=True)
INST = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "PA SchemaCAD")
PROG = os.path.join(INST, "_internal", "programm")      # 2.0.0: program inside the EXE folder
OUT = os.path.abspath("out"); os.makedirs(OUT, exist_ok=True)
D = os.path.join(OUT, "daten"); os.makedirs(D, exist_ok=True)
sys.path.insert(0, PROG); os.chdir(INST)
print("Windows:", platform.platform(), "| Python im EXE", sys.version.split()[0], "| frozen", getattr(sys, "frozen", False), flush=True)
print("Installiert:", sorted(os.listdir(INST)), flush=True)
print("Schaltplan-Teil:", os.listdir(os.path.join(PROG, "schematic")), flush=True)
BAD, MSGS = [], []
def check(name, cond, info=""):
    print(("ok   " if cond else "FAIL ") + name, info, flush=True)
    if not cond: BAD.append(name)
pyexe = [os.path.join(dp, f) for dp, _d, fs in os.walk(INST) for f in fs if f.lower() in ("python.exe", "pythonw.exe")]
check("echtes Windows-Programm: PA_SchemaCAD.exe, kein python.exe, keine BAT", os.path.isfile(os.path.join(INST, "PA_SchemaCAD.exe"))
      and not pyexe and not glob.glob(os.path.join(INST, "*.bat")) and not glob.glob(os.path.join(INST, "PA_SchemaCAD_v*.py")), pyexe[:3])
check("laeuft in der EXE (kein installiertes Python)", getattr(sys, "frozen", False) and os.path.basename(sys.executable).lower() == "pa_schemacad.exe", sys.executable)
import subprocess as _sp
_t = os.path.join(OUT, "hallo.py"); open(_t, "w").write("import sys, OCP, vtkmodules\nprint('HALLO', sys.argv[1:])\n")
_r = _sp.run([sys.executable, "-X", "utf8", _t, "a1"], capture_output=True, timeout=240)
check("Hilfsprozess in der EXE (z. B. Inventor-Leser) mit Ausgabe", b"HALLO ['a1']" in _r.stdout, (_r.returncode, _r.stdout[-200:], _r.stderr[-300:]))
main = sorted(glob.glob(os.path.join(PROG, "PA_SchemaCAD_v*.py")))[-1]
sys.argv = [main]
spec = importlib.util.spec_from_file_location("scmain", main); SC = importlib.util.module_from_spec(spec); spec.loader.exec_module(SC)
from PySide6.QtWidgets import QApplication, QMessageBox, QDialog
from PySide6.QtCore import QTimer
from PySide6.QtGui import QImage, QColor
for fn in ("information", "warning", "critical"):
    setattr(QMessageBox, fn, staticmethod(lambda *a, **k: (MSGS.append(str(a[2] if len(a) > 2 else a)[:300]), QMessageBox.Ok)[1]))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.No)
app = QApplication(sys.argv)
import pacad_main as C
check("Lizenzprodukt PY-SCHEMACAD, Pruefung ohne Produkt-Key offen", C.KEY.PRODUKT_ID == "PY-SCHEMACAD" and not C.KEY.armed(), C.KEY.PRODUKT_ID)
C.LIZ.accepted = lambda: True
C.PRJ.ask_at_start = lambda: False
def pump(n=10):
    for _ in range(n):
        app.processEvents(); time.sleep(0.05)
def go():
    try:
        w = [x for x in app.topLevelWidgets() if isinstance(x, SC.SchemaCAD)][0]
        w.resize(1600, 950); pump(30)
        check("ein Fenster mit Konstruktion und Schaltplan", w.stack.count() == 2 and w.mode == "cad" and w.kern_ver, (w.stack.count(), w.mode, w.kern_ver))
        check("Titel PA SchemaCAD", w.windowTitle().startswith("PA SchemaCAD 2."), w.windowTitle())
        w.grab().save(os.path.join(OUT, "01_konstruktion.png"))
        from PySide6.QtCore import Qt as _Qt
        check("Schaltplan-Teil ist PA Schematic 4.16.10 (Stardraw, JSON, PDF-Import, Feedback, Media Flow-Projekte)", w.kern_ver == "4.16.10" and hasattr(w.sch, "pdf_import") and hasattr(w.sch, "sd_import")
              and hasattr(w.sch, "json_import") and any("Einstellungen" in a_.text() for a_ in w.sch.menuBar().actions()), w.kern_ver)
        L = w.lib
        check("Bibliothek in der Konstruktion: zwei Reiter, Schematic-Bibliothek darin", L is not None and L.tabs.count() == 2 and L.panel is not None
              and L.panel.isAncestorOf(w.sch.tree) and w.sch.tree.topLevelItemCount() > 0, (L.tabs.count() if L else None))
        tops = [L.cadlib.tree.topLevelItem(i).text(0) for i in range(L.cadlib.tree.topLevelItemCount())]
        check("Bibliothek Konstruktion: Normprofile, Werkstoffe, AV-Stempel", any(t.startswith("Normprofile") for t in tops)
              and any(t.startswith("Werkstoffe") for t in tops) and any(t.startswith("AV-Stempel") for t in tops), tops)
        L.raise_(); L.tabs.setCurrentIndex(1); pump(5)
        w.grab().save(os.path.join(OUT, "01b_bibliothek.png"))
        C.MainWindow._run_dialog = lambda self_, d_: True
        n0 = len(w.cad.doc.features)
        L.cadlib.search.setText("HEA 200"); pump(5)
        it = L.cadlib.tree.topLevelItem(0).child(0).child(0)
        L.cadlib.use(it); pump(20)
        f_ = w.cad.doc.features[-1] if w.cad.doc.features else {}
        check("Normprofil aus der Bibliothek (HEA 200)", len(w.cad.doc.features) == n0 + 1 and f_.get("type") == "I-Profil" and f_["p"].get("h") == "190", f_.get("p"))
        L.cadlib.search.setText("S355J2"); pump(5)
        L.cadlib.use(L.cadlib.tree.topLevelItem(0).child(0).child(0)); pump(10)
        check("Werkstoff aus der Bibliothek", w.cad.doc.meta.get("werkstoff", "").startswith("Stahl S355"), w.cad.doc.meta.get("werkstoff"))
        L.cadlib.search.setText(""); pump(5)
        d_ = C.PJ.StartProjectDialog(w.cad); pump(3)
        tops_ = [d_.lst.topLevelItem(i).text(1) for i in range(d_.lst.topLevelItemCount())]
        check("Projekte: Gruppen Eigene Projekte und Media Flow-Projekte", C.PJ.MEDIAFLOW is not None and tops_[0].startswith("Eigene Projekte")
              and tops_[1].startswith("Media Flow-Projekte"), tops_)
        d_.deleteLater()
        sd_ = w.S.ProjectsDialog(w.sch, False)
        check("Schaltplan-Teil: Projekte mit Gruppe Media Flow-Projekte", sd_.g_mf is not None and sd_.tree.topLevelItem(1).text(0).startswith("Media Flow-Projekte"),
              [sd_.tree.topLevelItem(i).text(0) for i in range(sd_.tree.topLevelItemCount())])
        sd_.deleteLater()
        w.show_mode("sch"); pump(10)
        check("Schaltplan hat seine Bibliothek zurueck", w.sch.d_lib.widget().isAncestorOf(w.sch.tree), "")
        w.show_mode("cad"); pump(10)
        check("Konstruktion hat sie wieder", L.panel.isAncestorOf(w.sch.tree), "")
        qss_cad = app.styleSheet()
        w.show_mode("sch"); pump(20)
        check("Umschalten auf Schaltplan (eigene Farben, eigene Menues)", w.stack.currentWidget() is w.sch and app.styleSheet() != qss_cad and w.sch.menuBar().actions(), len(w.sch.menuBar().actions()))
        plan = {"app": "PA Schematic", "version": "4.6.2", "project": {"title": "Testraum", "number": "T-001", "format": "A3", "author": "T. Pfeiffer"},
                "sheets": [{"name": "Blatt 1", "devices": [
                    {"id": "d1", "name": "Mischpult", "mfr": "Test", "model": "M1", "x": 0, "y": 0,
                     "ports": [{"id": "o1", "name": "Out 1", "side": "R", "sig": "Audio"}, {"id": "o2", "name": "Out 2", "side": "R", "sig": "Audio"}]},
                    {"id": "d2", "name": "Endstufe", "mfr": "Test", "model": "E2", "x": 400, "y": 60,
                     "ports": [{"id": "i1", "name": "In A", "side": "L", "sig": "Audio"}, {"id": "i2", "name": "In B", "side": "L", "sig": "Audio"}]}],
                    "wires": [{"a": ["d1", "o1"], "b": ["d2", "i1"], "sig": "Audio", "nr": "K001"}],
                    "rooms": [{"name": "Technik", "x": -40, "y": -60, "w": 640, "h": 260}], "texts": [{"text": "Hinweis", "x": 0, "y": 160}]}]}
        pp = os.path.join(D, "Testplan.paschem"); json.dump(plan, open(pp, "w", encoding="utf-8"))
        w.show_mode("cad"); pump()
        w.open_any(pp); pump(30)
        nd = sum(len(s.get("devices", [])) for s in (w.sch.sheets or []))
        check("Plan oeffnet im Schaltplan (Bereich wechselt selbst)", w.mode == "sch" and nd == 2, (w.mode, nd))
        w.grab().save(os.path.join(OUT, "02_schaltplan.png"))
        made = []
        ex = C.DRU.DrawingDialog.exec
        C.DRU.DrawingDialog.exec = lambda self: (made.append(self), self.show(), pump(20), self.grab().save(os.path.join(OUT, "03_plan_als_zeichnung.png")), 0)[-1]
        try:
            w.plan_to_drawing(); pump(10)
        finally:
            C.DRU.DrawingDialog.exec = ex
        d = made[-1] if made else None
        tx = [t[2] for t in d.canvas.sheet.texts] if d else []
        check("Plan als Zeichnung: Geraete, Anschluesse, Leitung als Einzelelemente", d is not None and all(any(s in t for t in tx) for s in ("Mischpult", "Endstufe", "Out 1", "In A"))
              and len(d.state["annos"]) > 20, ([t.encode("ascii", "replace") for t in tx][:16], len(d.state["annos"]) if d else 0))
        if d: d.reject(); pump()
        check("danach im Bereich Konstruktion", w.mode == "cad")
        import cadquery as cq
        sp = os.path.join(D, "Winkel.step"); cq.exporters.export(cq.Workplane("XY").box(80, 40, 6).faces(">Z").workplane().hole(8), sp)
        w.show_mode("sch"); pump()
        w.open_any(sp); pump(30)
        check("3D-Datei oeffnet in der Konstruktion", w.mode == "cad" and len(w.cad.doc.features) >= 1, (w.mode, len(w.cad.doc.features)))
        w.grab().save(os.path.join(OUT, "04_konstruktion_teil.png"))
        def shot3d(name):
            from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
            from vtkmodules.vtkIOImage import vtkPNGWriter
            rw = w.cad.viewer.vtk.GetRenderWindow(); rw.Render(); f = vtkWindowToImageFilter(); f.SetInput(rw); f.ReadFrontBufferOff(); f.Update()
            wr = vtkPNGWriter(); wr.SetFileName(os.path.join(OUT, name)); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
            im = QImage(os.path.join(OUT, name)); cols = set()
            for yy in range(0, im.height(), max(1, im.height() // 40)):
                for xx in range(0, im.width(), max(1, im.width() // 40)):
                    cols.add(im.pixel(xx, yy))
            return im.width(), len(cols)
        try:
            w.cad.viewer.view("Iso"); pump(10)
            r1 = shot3d("05_3d_ansicht.png")
            w.show_mode("sch"); pump(10); w.show_mode("cad"); pump(10)
            r2 = shot3d("06_3d_nach_umschalten.png")
            check("3D-Ansicht zeichnet im Fenster (auch nach dem Umschalten)", r1[0] > 300 and r1[1] > 20 and r2[1] > 20, (r1, r2))
        except Exception as e_:
            check("3D-Ansicht zeichnet im Fenster", False, repr(e_)[:300])
        png = os.path.join(D, "grundriss.png"); im = QImage(600, 400, QImage.Format_RGB32); im.fill(QColor("#dde3ee")); im.save(png)
        from PySide6.QtWidgets import QFileDialog
        gof = QFileDialog.getOpenFileName; QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (png, ""))
        n0 = len(w.sch.scene.items())
        try:
            w.drawing_to_plan(); pump(20)
        finally:
            QFileDialog.getOpenFileName = gof
        check("Zeichnung / Grundriss in den Plan", w.mode == "sch" and len(w.sch.scene.items()) > n0, (n0, len(w.sch.scene.items())))
        # renew the Schematic part with an update file of PA Schematic
        src = sorted(glob.glob(os.path.join(PROG, "schematic", "PA_Schematic_v*.py")))[-1]
        z = os.path.join(D, "PA_Schematic_v9.9.9.psupdate")
        with zipfile.ZipFile(z, "w") as zz:
            zz.writestr("PA_Schematic_v9.9.9.py", open(src, "rb").read().replace(b'VERSION = "', b'VERSION_ALT = "', 0))
            zz.writestr("update.json", "{}")
        ok = SC.KernUpdate(w).install(z)
        vs = [v for v, _p in SC.kern_files()]
        check("Schaltplan-Teil erneuern (psupdate)", ok and "9.9.9" in vs, vs)
        for v, p in SC.kern_files():
            if v == "9.9.9": os.remove(p)
        check("Update-Fenster PA SchemaCAD (*.pscupdate)", C.UPD.EXT == ".pscupdate" and C.UPD.FORMAT == "PA-SchemaCAD-Update")
        w.show_mode("cad"); pump(10)
        # 2.0.1: crash protection - state is written, copies of unsaved work
        w.session.ready = True
        w.cad.mark_dirty(True)
        w.session.save()
        import json as _j
        st_ = _j.load(open(os.path.join(os.path.expanduser("~"), "Documents", "PA SchemaCAD", "Programm", "sitzung.json"), encoding="utf-8"))
        check("Absturzschutz: Sitzung mit Kopie der ungespeicherten Arbeit", not st_["sauber"] and st_["cad"].get("kopie") and os.path.isfile(st_["cad"]["kopie"]), st_.get("cad"))
        w.cad.mark_dirty(False)
        # 2.0.1: DWG / DXF with several sheets -> drawing with all sheets
        import ezdxf as _ez
        dd = _ez.new("R2010")
        for i_ in range(6):
            dd.modelspace().add_lwpolyline([(i_ * 1000, 0), (i_ * 1000 + 800, 0), (i_ * 1000 + 800, 500), (i_ * 1000, 500)], close=True)
            nm_ = "Blatt %02d" % (i_ + 1)
            if i_ == 0:
                dd.layouts.rename("Layout1", nm_)
            lay_ = dd.layouts.get(nm_) if i_ == 0 else dd.layouts.new(nm_)
            lay_.add_lwpolyline([(0, 0), (420, 0), (420, 297), (0, 297)], close=True)
            lay_.add_text("Zeichnung %d" % (i_ + 1), dxfattribs={"height": 5}).set_placement((250, 20))
            lay_.add_viewport(center=(200, 160), size=(360, 220), view_center_point=(i_ * 1000 + 400, 250), view_height=600)
        p6 = os.path.join(D, "sechs_blaetter.dxf"); dd.saveas(p6)
        got_ = []
        _ex = C.DRU.DrawingDialog.exec
        C.DRU.DrawingDialog.exec = lambda self_: got_.append(self_) or 0
        C.MainWindow.ALL_SHEETS = True
        try:
            w.cad.open_path(p6); pump(20)
        finally:
            C.DRU.DrawingDialog.exec = _ex
            C.MainWindow.ALL_SHEETS = None
        dz = got_[0] if got_ else None
        check("DWG/DXF mit 6 Blaettern -> Zeichnung mit 6 Blaettern und Namen", dz is not None and len(dz.sheets) == 6 and
              "Blatt 04" in dz.cb_sheet.itemText(3), [dz.cb_sheet.itemText(i_) for i_ in range(dz.cb_sheet.count())] if dz else None)
        if dz is not None:
            dz.goto_sheet(3); pump(5); dz.grab().save(os.path.join(OUT, "09_dwg_blatt4.png"))
        # 2.1.0: Drucken und Feedback
        import schemacad_print as SP
        from PySide6.QtPrintSupport import QPrinter
        import pypdfium2
        def npages(p_):
            d_ = pypdfium2.PdfDocument(p_); n_ = len(d_); d_.close(); return n_
        def printer(name_):
            pr_ = QPrinter(QPrinter.HighResolution); pr_.setOutputFormat(QPrinter.PdfFormat)
            pr_.setOutputFileName(os.path.join(OUT, name_ + ".pdf")); SP.TEST["printer"] = pr_
            return os.path.join(OUT, name_ + ".pdf")
        fm = [a_.menu() for a_ in w.cad.menuBar().actions() if a_.menu() and a_.text().replace("&", "") == "Datei"][0]
        check("Datei > Drucken und Projekt drucken (Konstruktion), Knopf in der Projektansicht",
              any(a_.text().startswith("Drucken") for a_ in fm.actions()) and any(a_.text().startswith("Projekt drucken") for a_ in fm.actions())
              and getattr(w.cad.pbrowser, "b_print", None) is not None)
        if dz is not None:
            o_ = printer("druck_zeichnung"); n_ = SP.print_drawing(dz)
            check("Zeichnung mit 6 Blaettern drucken", n_ == 6 and npages(o_) == 6, n_)
            dz.show(); pump(8)
            check("Feedback-Knopf im Zeichnungsfenster", dz in w.feedback.buttons and w.feedback.buttons[dz].isVisible())
            dz.grab().save(os.path.join(OUT, "10_zeichnung_feedback.png")); dz.hide()
        ws_ = C.PRJ.active().ws()
        shutil.copy(p6, os.path.join(ws_, "Sechs.dxf")); C.PRJ.active().add_file(os.path.join(ws_, "Sechs.dxf"))
        dlg_ = SP.PrintDialog(w, "project"); dlg_.show(); pump(8); dlg_.grab().save(os.path.join(OUT, "11_druckfenster.png"))
        names_ = [t_ for _j, t_ in dlg_.jobs()]
        o_ = printer("druck_projekt"); dlg_.go("print"); dlg_.hide()
        check("Projekt drucken: alles Druckbare gewaehlt und gedruckt", "Sechs.dxf" in names_ and os.path.isfile(o_) and npages(o_) >= 6, (names_, npages(o_) if os.path.isfile(o_) else 0))
        SP.HOOK["ask"] = "print"; o_ = printer("druck_export"); w.show_mode("cad")
        C.MainWindow._run_dialog = lambda self_, d_: True
        if w.cad.shape is None:
            w.cad.add_feature("Vierkantrohr"); pump(15)
        w.cad.export_bom("pdf")
        for _i in range(40): pump(5)
        check("Export > Drucken (Stueckliste)", os.path.isfile(o_) and npages(o_) >= 1)
        SP.HOOK["ask"] = None
        vi_ = SP.view_image(w.cad.viewer); vi_.save(os.path.join(OUT, "13_druck_3d.png"))
        check("3D-Ansicht als Druckbild (nicht schwarz)", not SP._dark(vi_), (vi_.width(), vi_.height()))
        fb_ = w.feedback
        op_ = []
        w.S.FeedbackDialog.exec = lambda self_: op_.append(self_) or 0
        fb_.b_top.click(); pump(3)
        check("Feedback-Knopf oben (beide Bereiche), oeffnet das Feedback-Fenster", fb_.ok and fb_.b_top.isVisible() and len(op_) == 1)
        w.grab().save(os.path.join(OUT, "12_feedback_oben.png"))
        if dz is not None:
            dz.reject()
    except Exception:
        BAD.append("Ablauf"); print("FAIL Ablauf\n" + traceback.format_exc()[-2500:], flush=True)
    print("ERGEBNIS:", ("FEHLER: %s" % BAD) if BAD else "ALLES IN ORDNUNG", "| Meldungen:", MSGS[:6], flush=True)
    os._exit(0)
QTimer.singleShot(2500, go)
SC.main()
