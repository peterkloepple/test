# PA CAD - Test des installierten Programms unter Windows (laeuft mit dem mitgelieferten Python)
import sys, os, glob, time, platform, traceback, faulthandler, importlib.util
faulthandler.dump_traceback_later(1500, exit=True)
INST = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "PA CAD")
BASE = os.path.abspath("."); OUT = os.path.abspath("out"); T = os.path.abspath(os.path.join("lw", "test", "test-data"))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, INST); os.chdir(INST)
print("Windows:", platform.platform(), "| Python", sys.version.split()[0], flush=True)
print("Installiert:", sorted(os.listdir(INST))[:40], flush=True)
print("dwg:", sorted(os.listdir(os.path.join(INST, "dwg"))), flush=True)
BAD = []
def check(name, cond, info=""):
    print(("ok   " if cond else "FAIL ") + name, info, flush=True)
    if not cond: BAD.append(name)
def step(name, fn):
    try: fn()
    except Exception:
        BAD.append(name); print("FAIL " + name + "\n" + traceback.format_exc()[-1500:], flush=True)

# ---- 1. the DWG readers without window
import pacad_io as IO
files = sorted(glob.glob(os.path.join(T, "**", "*.dwg"), recursive=True))
def t_engine():
    check("DWG-Modul gefunden", IO.find_libredwg() is not None, IO.find_libredwg())
    objs = IO.dwg_objects(os.path.join(T, "2007", "ATMOS-DC22S.dwg"))
    ac = IO.dwg_acis(objs)
    check("dwgread.exe liest Objekte und ACIS-Daten", len(objs) > 300 and len(ac) == 58, (len(objs), len(ac)))
    import pacad_ipt as IPT
    t = time.time(); shapes, errs = IPT.acis_to_shapes([a[1] for a in ac]); good = [s for s in shapes if s is not None]
    check("58 Volumenkoerper umgesetzt", len(good) == 58, (len(good), round(time.time() - t, 1), errs[:2]))
step("DWG-Modul", t_engine)
def t_speed():
    import subprocess
    d = IO.find_libredwg()
    for nm in ("2018/Line.dwg", "example_2018.dwg", "2018/Dynblocks.dwg"):
        f = os.path.join(T, *nm.split("/")); row = [nm, "%d kB" % (os.path.getsize(f) // 1024)]
        for exe, args in (("dwg2dxf.exe", ["-y", "-o", os.path.join(OUT, "t.dxf"), f]), ("dwgread.exe", ["-O", "JSON", "-o", os.path.join(OUT, "t.json"), f])):
            for k in (1, 2):
                t = time.time(); subprocess.run([os.path.join(d, exe)] + args, capture_output=True); row.append("%s #%d %.1f s" % (exe, k, time.time() - t))
        t = time.time(); IO.read_plan(f); row.append("read_plan %.1f s" % (time.time() - t))
        print("  ZEIT", row, flush=True)
step("Zeiten", t_speed)
def t_slow():
    f = os.path.join(T, "2013", "gh44-error.dwg")
    t = time.time(); o = IO.dwg_objects(f); print("  gh44 dwg_objects %.1f s (%d)" % (time.time() - t, len(o)), flush=True)
    t = time.time(); d = IO.read_2d(f); print("  gh44 read_2d %.1f s" % (time.time() - t), flush=True)
    print("  gh44 xref", [b.block.dxf.get("xref_path") for b in d.blocks if b.block is not None and b.block.is_xref][:4], flush=True)
    t = time.time(); r = IO.embed_xrefs(d, os.path.dirname(f)); print("  gh44 embed_xrefs %.1f s %s" % (time.time() - t, r), flush=True)
step("langsame Datei", t_slow)
def t_all():
    ok, fail, direct, t0 = 0, [], 0, time.time()
    for f in files:
        try:
            t1 = time.time(); r = IO.read_plan(f); ok += 1
            if time.time() - t1 > 8: print("     langsam: %s %.0f s (%d kB)" % (os.path.relpath(f, T), time.time() - t1, os.path.getsize(f) // 1024), flush=True)
            direct += any("Direktleser" in n for n in r["notes"])
        except Exception as e:
            fail.append((os.path.relpath(f, T), str(e)[:120].replace("\n", " ")))
    check("alle DWG-Testdateien lesbar", len(files) > 130 and not fail, "%d Dateien, %d gelesen, %d ueber Direktleser, %.0f s" % (len(files), ok, direct, time.time() - t0))
    for x in fail[:15]: print("     ", x, flush=True)
step("alle Dateien", t_all)

# ---- 1b. Autodesk Inventor files
def t_inv():
    import pacad_ipt as IPT
    ipts = sorted(glob.glob(os.path.join(BASE, "delibot", "inventor", "*.ipt")))
    ok, bad, t0 = 0, [], time.time()
    for f in ipts:
        try:
            d, rep = IPT.part_document(os.path.abspath(f)); ok += 1 if (rep["solids"] or rep["shells"]) else 0
            if not (rep["solids"] or rep["shells"]): bad.append((os.path.basename(f), "kein Koerper"))
        except Exception as e:
            bad.append((os.path.basename(f), str(e)[:100]))
    check("Inventor-Bauteile (IPT)", len(ipts) >= 20 and ok >= len(ipts) - 1, "%d von %d, %.0f s %s" % (ok, len(ipts), time.time() - t0, bad[:4]))
    iam = os.path.join(BASE, "delibot", "inventor", "Assembly1.iam")
    out, rep = IPT.assembly_document(iam, os.path.join(OUT, "iam"))
    a = __import__("pacad_asm").AsmDoc.load(out)
    check("Inventor-Baugruppe (IAM)", len(a.comps) >= 5 and a.compound() is not None, (len(a.comps), rep.get("missing", "") if isinstance(rep, dict) else ""))
    idws = sorted(glob.glob(os.path.join(BASE, "duckify", "**", "*.idw"), recursive=True))
    n, found = 0, 0
    for f in idws:
        try:
            refs = IPT.referenced_models(os.path.abspath(f)); n += 1; found += len(refs)
        except Exception as e:
            print("     IDW", os.path.basename(f), str(e)[:100], flush=True)
    check("Inventor-Zeichnungen (IDW): Modelle gefunden", len(idws) >= 5 and n == len(idws) and found >= 1, "%d Dateien, %d gelesen, %d Modellverweise" % (len(idws), n, found))
step("Inventor", t_inv)

# ---- 2. the program itself
main = sorted(glob.glob(os.path.join(INST, "PA_CAD_v*.py")))[-1]; sys.argv = [main]
print("Programm:", os.path.basename(main), flush=True)
spec = importlib.util.spec_from_file_location("pacad", main); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
from PySide6.QtWidgets import QApplication, QMessageBox, QDialog
app = QApplication.instance() or QApplication(sys.argv); P.INV.apply_theme(app)
msgs = []
for fn in ("information", "warning", "critical"): setattr(QMessageBox, fn, staticmethod(lambda *a, **k: msgs.append(str(a[2])[:200])))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Yes)
def pump(n=15):
    for _ in range(n): app.processEvents()
def shot3d(win, name):
    try:
        from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
        from vtkmodules.vtkIOImage import vtkPNGWriter
        win.viewer.vtk.GetRenderWindow().Render(); f = vtkWindowToImageFilter(); f.SetInput(win.viewer.vtk.GetRenderWindow()); f.Update()
        wr = vtkPNGWriter(); wr.SetFileName(os.path.join(OUT, name)); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    except Exception as e: print("     Bild 3D:", e, flush=True)
w = P.MainWindow(); w.resize(1400, 850); w.show(); w.viewer.start(); pump(); w.maybe_save = lambda: True
P.DRU.DrawingDialog.ASK_OWN = False          # the question about the title block is tested in its own step
print("Hauptfenster offen, Version", P.VERSION, flush=True)
def t_part():
    w._set_doc(P.M.example_document()); pump(); w.viewer.view("Iso"); pump()
    check("Beispielbauteil gebaut", w.shape is not None and w.mp["mass_kg"] > 0, round(w.mp["mass_kg"], 3))
    shot3d(w, "1_bauteil_3d.png"); w.grab().save(os.path.join(OUT, "1_hauptfenster.png"))
    p = os.path.join(OUT, "konsole.pacad"); w.doc.save(p); check("Bauteil gespeichert und geladen", P.M.Document.load(p) is not None)
    made = []
    P.DRU.DrawingDialog.exec = lambda self: (made.append(self), self.show(), QDialog.Accepted)[2]
    w.make_drawing(); pump(20); d = made[-1]; d.resize(1400, 850); d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "2_zeichnung.png"))
    for ext in ("pdf", "dxf", "dwg"):
        q = os.path.join(OUT, "konsole_zng." + ext)
        (P.DR.export_dwg(d.canvas.sheet, q, "R2018", None) if ext == "dwg" else getattr(P.DR, "export_" + ext)(d.canvas.sheet, q))
        check("Zeichnung als %s" % ext.upper(), os.path.getsize(q) > 2000, os.path.getsize(q))
    back = IO.read_plan(os.path.join(OUT, "konsole_zng.dwg")); check("eigene DWG wieder gelesen", len(back["doc"].modelspace()) > 20, len(back["doc"].modelspace()))
    d.reject()
step("Bauteil und Zeichnung", t_part)
def t_solids():
    w.plan_win = None; w.open_path(os.path.join(T, "2007", "ATMOS-DC22S.dwg")); pump()
    n = len(w.shape.Solids()) if w.shape is not None else 0
    check("DWG mit 3D-Koerpern oeffnet als Bauteil", n >= 57 and w.mp["mass_kg"] > 0, (n, msgs[-1:] if not n else ""))
    w.viewer.view("Iso"); pump(); shot3d(w, "3_dwg_3d_koerper.png")
step("3D-DWG", t_solids)
def over(x):
    # same place and size; Windows cuts a window that is wider than the screen (test screen: 1024 wide)
    g, m, sw = x.geometry(), w.geometry(), w.screen().availableGeometry().width()
    return g.topLeft() == m.topLeft() and g.height() == m.height() and (g.width() == m.width() or (m.width() > sw and g.width() >= sw))
def t_plan():
    w.plan_win = None; w.open_path(os.path.join(T, "2018", "Dynblocks.dwg")); pump(); pw = w.plan_win
    check("Plan-Betrachter oeffnet DWG 2018", pw is not None and len(pw.scene.items()) > 5000, pw and (len(pw.scene.items()), pw.lab.text()))
    check("Plan-Fenster liegt ueber dem Hauptfenster (gleiche Groesse)", (w.isMaximized() and pw.isMaximized()) or over(pw), (w.isMaximized(), str(w.geometry()), str(pw.geometry())))
    pw.resize(1400, 850); pump(); pw.view.fit(); pump(); pw.grab().save(os.path.join(OUT, "4_plan_betrachter.png"))
    a = pw.export("pdf", os.path.join(OUT, "plan.pdf")); b = pw.save_plan(os.path.join(OUT, "plan"))
    check("Plan als PDF und als pacadplan", os.path.getsize(a) > 5000 and os.path.getsize(b) > 5000, (os.path.getsize(a), os.path.getsize(b)))
    w.plan_win = None; w.open_path(b); pump(); check("pacadplan oeffnet wieder", w.plan_win is not None and abs(len(w.plan_win.scene.items()) - len(pw.scene.items())) < 30, w.plan_win and (len(w.plan_win.scene.items()), len(pw.scene.items())))
    w.plan_win = None; w.open_path(os.path.join(T, "r11", "ACEB10.dwg")); pump(); check("R11-DWG ueber Direktleser", w.plan_win is not None and len(w.plan_win.scene.items()) > 300)
    w.plan_win.resize(1400, 850); pump(); w.plan_win.view.fit(); pump(); w.plan_win.grab().save(os.path.join(OUT, "5_plan_r11.png"))
step("Plan", t_plan)
def t_592():
    objs = [{"object": "BLOCK_HEADER", "name": "*Paper_Space", "handle": [0, 2, 65000]}, {"entity": "LINE", "handle": [0, 3, 10], "ownerhandle": [12, 2, 546, 0]},
            {"object": "BLOCK_HEADER", "name": "*I", "handle": [0, 3, 20]}, {"entity": "LINE", "handle": [0, 3, 5], "ownerhandle": [12, 3, 65521, 0]}]
    big = IO.true_handles(objs); hs = [o["handle"][-1] for o in objs]
    check("abgeschnittene Kennungen (grosse DWG) wiederhergestellt", big and hs == [65000, 65546, 65556, 131077], hs)
    heads = {65000: "*Paper_Space", 65556: "*I"}
    check("Besitzer ueber die unteren 16 Bit gefunden", IO._ref(objs[1]["ownerhandle"], 65546, heads, True) == 65000 and IO._ref(objs[3]["ownerhandle"], 131077, heads, True) == 65556)
    r = IO.acid_blockref({"unknown_bits": "ABA9308042947254C29D0950", "num_unknown_bits": 99})
    check("Inventor-Blockverweis (ACIDBLOCKREFERENCE) gelesen", r is not None and r[0] == 685093 and r[1] == (0.0, 0.0, 0.0) and r[2] == (1.0, 1.0, 1.0), r)
    import struct
    raw = bytearray(os.urandom(0)); check("Reparatur grosser DWG vorhanden", hasattr(IO, "fix_big_dwg") and hasattr(IO, "_lz2004"))
step("5.9.2", t_592)
def t_600():
    M = P.M; MAT = M.MAT
    check("Werkstoff-Bibliothek geladen", MAT is not None and len(M.MATERIALS) > 250, len(M.MATERIALS))
    cats = {r["cat"] for r in M.MATERIALS.values()}
    check("Kategorien Holz, Kunststoff, Gummi, Kupfer", all(any(k in c for c in cats) for k in ("Holz", "Kunststoff", "Gummi", "Kupfer")), sorted(cats)[:6])
    lib = MAT.lib(); lib.set("Windows-Teststoff", {"cat": "Holz", "rho": "0,8", "E": "12000", "fy": "30", "rm": "", "norm": "", "note": "Umlaute äöü"}); MAT.apply(M.MATERIALS)
    check("eigener Werkstoff gespeichert", "Windows-Teststoff" in M.MATERIALS and os.path.exists(lib.path), lib.path)
    ok = True
    for ext in (".pcmat", ".csv", ".xlsx"):
        q = os.path.join(OUT, "werkstoffe" + ext); n = lib.export(q); t, v, items, errs = lib.read_file(q)
        ok = ok and n == len(items) == len(M.MATERIALS) - 1 and not errs and lib.merge(items)[:2] == (0, 0)
    check("Export und Import pcmat, csv, xlsx verlustfrei", ok)
    d = MAT.MaterialDialog(w, M.MATERIALS, M.DEFAULT_MATERIAL); d.show(); pump(); d.search.setText("eiche"); pump()
    n = sum(d.tree.topLevelItem(i).childCount() for i in range(d.tree.topLevelItemCount()))
    check("Bibliotheksfenster mit Suche", n >= 1, n); d.search.setText(""); d.resize(1250, 720); pump(); d.grab().save(os.path.join(OUT, "7_werkstoffe.png")); d.close()
    w._fill_materials(); w.c_mat.setCurrentText("Holz Eiche"); pump(20)
    check("Bauteil aus Holz Eiche: Masse", w.mp and abs(w.mp["mass_kg"] - w.mp["volume_mm3"] * 0.69e-6) < 1e-6, w.mp and w.mp["mass_kg"])
    lib.remove("Windows-Teststoff"); MAT.apply(M.MATERIALS); w._fill_materials(); w.c_mat.setCurrentText(M.DEFAULT_MATERIAL); pump(10)
step("6.0.0 Werkstoffe", t_600)
def t_700():
    import math, numpy as np, cadquery as cq
    import pacad_fea as F, pacad_fea_ui as FEU, pacad_project as PJ
    pm = P.start_pixmap(); pm.save(os.path.join(OUT, "8_startbild.png")); src = open(P.__file__, encoding="utf-8").read()
    check("Startbild (erstes Bild) mit Pfeiffer Audio", pm.width() == 480 and 'drawText(30, 50, "Pfeiffer Audio")' in src and "pm = start_pixmap()" in src)
    sd = PJ.StartProjectDialog(w); sd.show(); pump(); check("Startfenster zeigt Pfeiffer Audio", "Pfeiffer Audio" in sd.brand.text()); sd.grab().save(os.path.join(OUT, "8_start.png")); sd.close()
    st = P.M.MATERIALS["Stahl S235JR"]; a_ = 20.0; I_ = a_ ** 4 / 12
    m1 = F.Model([F.member_manual("K", (0, 0, 0), (1000, 0, 0), "Stahl S235JR", st, a_ * a_, I_, I_, 0.141 * a_ ** 4, 10, 10)])
    m1.supports = [{"pos": [0, 0, 0], "fix": [1] * 6}]; c1 = F.new_case("F", False); c1["loads"].append({"type": "F", "pos": [1000, 0, 0], "vec": [0, 0, -100.0]}); m1.cases = [c1]; m1.mesh(); r = m1.solve(c1)
    check("Kragarm: Durchbiegung wie Handformel", abs(r["umax"] - 100 * 1e9 / (3 * 210000 * I_)) < 1e-5, r["umax"])
    D = os.path.join(OUT, "gestell"); os.makedirs(D, exist_ok=True)
    def tube(L): return cq.Workplane("XY").rect(40, 40).rect(34, 34).extrude(L)
    for n_, L in (("bein", 900), ("lang", 1160), ("quer", 760)): cq.exporters.export(tube(L), os.path.join(D, n_ + ".step"))
    a = P.ASM.AsmDoc(); I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]
    def put(f, T12): c = a.add(os.path.join(D, f)); c["T"] = list(T12)
    for x in (0, 1200):
        for y in (0, 800):
            t = list(I); t[3], t[7] = x, y; put("bein.step", t)
    for y in (0, 800): put("lang.step", [0, 0, 1, 20, 0, 1, 0, y, -1, 0, 0, 880])
    for x in (0, 1200): put("quer.step", [1, 0, 0, x, 0, 0, 1, 20, 0, -1, 0, 880])
    q = os.path.join(D, "tisch.pacadasm"); a.meta["benennung"] = "Tischgestell"; a.save(q); w.open_assembly(q); pump(20); aw = w.asm_win
    t0 = time.time(); fw = aw.analysis(); pump(10); m = fw.model
    check("Analyse: 8 Staebe, 12 Verbindungen, 4 Aufstandspunkte", len(m.used()) == 8 and len(m.connections) == 12 and len(m.supports) == 4, (len(m.used()), len(m.connections), len(m.supports), "%.1f s" % (time.time() - t0)))
    r = fw.run()["Eigengewicht"]; W = m.total_mass() * F.G_ACC
    check("Eigengewicht: Lager = Gewicht, haelt", "error" not in r and r["ok"] and abs(r["sumR"][2] - W) < 1e-3, (r.get("error"), W))
    li = [i for i, mb in enumerate(m.members) if abs(mb["L"] - 1160) < 1][0]; mid = F.point_at(m.members[li]["line"], 580)
    fw.view._cam = fw.view._fit(fw.view.width(), fw.view.height()); pp = fw.view.project(mid)
    fw.case_new("Last 200 kg"); fw.view.pick(pp); fw.add_load("F", m.g_dir() * 200 * F.G_ACC); r = fw.run()["Last 200 kg"]
    check("Last 200 kg: Summe und schwaechster Stab", abs(r["sumR"][2] - W - 200 * F.G_ACC) < 1e-3 and r["util_member"] == li, (r["util"], r["sumR"][2]))
    fw.view.pick(pp); rows = fw.test_directions(2000.0, "ring12"); cap = fw.test_capacity(m.g_dir()); tp = fw.test_tipping(); fr = fw.test_modal()
    check("Tests: Richtung, Tragfaehigkeit, Kippen, Eigenfrequenz", len(rows) == 12 and 2000 < cap["F"] < 1e6 and len(tp) == 16 and len(fr) == 6, (cap["F"], cap["limit"], [round(f, 1) for f, _ in fr]))
    fw.resize(1500, 880); pump(); fw.view.shape = None; fw._show(); pump(); fw.grab().save(os.path.join(OUT, "9_analyse.png"))
    pdf = fw.report(os.path.join(OUT, "Analyse_Bericht.pdf")); x = fw.export_tables(os.path.join(OUT, "Analyse.xlsx"))
    check("Bericht PDF und Tabellen Excel", os.path.getsize(pdf) > 80000 and os.path.getsize(x) > 3000, (os.path.getsize(pdf), os.path.getsize(x)))
    fw.close(); pump(); check("Analyse mit der Baugruppe gemerkt", len(aw.asm.meta.get("analyse", {}).get("cases", [])) == 2)
step("7.0.0 Analyse", t_700)
def t_710():
    import cadquery as cq
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QMouseEvent
    DRU = P.DRU; DR = P.DR; D = os.path.join(OUT, "zng"); os.makedirs(D, exist_ok=True)
    d = w.new_drawing(run=False); d.show(); pump(); c = d.canvas
    check("Zeichnung ohne Modell: leeres Blatt mit Schriftfeld", c.sheet is not None and len(c.sheet.views) == 0 and c.sheet.tb_rect is not None and not d.cb["Vorderansicht"].isEnabled())
    def click(x, y, shift=False):
        sp = c.p2s(x, y); c.mousePressEvent(QMouseEvent(QMouseEvent.MouseButtonPress, sp, c.mapToGlobal(sp.toPoint()), Qt.LeftButton, Qt.LeftButton, Qt.ShiftModifier if shift else Qt.NoModifier))
    d.scale.setCurrentText("1:2"); d.relayout()
    c.set_tool("hline"); click(100, 100); click(200, 100.4, True); c.hand_typed("100;90"); c.pick = []
    c.set_tool("rect"); click(250, 100); c.hand_typed("120;80"); c.set_tool("circ"); click(280, 120); c.hand_typed("40")
    c.set_tool("fdim"); click(250, 100); click(310, 100); click(280, 85)
    an = d.state["annos"]; txt = [t[2] for t in c.sheet.texts]
    check("von Hand: Linienzug, Rechteck, Kreis, freies Mass 120", sum(1 for a in an if a["t"] == "line") == 2 and sum(1 for a in an if a["t"] == "geo") == 2 and "120" in txt, [a["t"] for a in an])
    box = cq.Workplane("XY").box(200, 120, 60).faces(">Z").workplane().hole(40); mp_ = os.path.join(D, "Platte.step"); cq.exporters.export(box, mp_)
    d.scale.setCurrentText("auto"); d.relayout()
    made = d.insert_model(mp_, ["Vorderansicht", "Draufsicht", "Seitenansicht von links", "Isometrie"], None); pump()
    check("Modell eingefuegt: 4 Ansichten", made and len(c.sheet.views) == 4, (made and len(made), len(c.sheet.views), msgs[-1:]))
    pth = d.save_zng(path=os.path.join(D, "Z-0001.pacadzng")); c.set_tool("select"); c.fit(); pump(); d.grab().save(os.path.join(OUT, "10_zeichnung_ohne_modell.png"))
    ok = True
    for ext in ("pdf", "dxf", "dwg"):
        q = os.path.join(D, "z." + ext); getattr(DR, "export_" + ext)(c.sheet, q); ok = ok and os.path.getsize(q) > 2000
    check("gespeichert und exportiert (PDF, DXF, DWG)", pth and os.path.getsize(pth) > 1000 and ok)
    d.reject(); pump(); zd = DRU.DrawingDoc.load(pth); d2 = DRU.DrawingDialog(w, None, zd, None, P.num, w.dsettings(), []); d2.show(); pump()
    check("wieder geoeffnet", len(d2.canvas.sheet.views) == 4 and sum(1 for a in d2.state["annos"] if a["t"] in ("geo", "fdim")) == 3, len(d2.canvas.sheet.views)); d2.reject()
step("7.1.0 Zeichnung ohne Modell", t_710)
def t_720():
    import math, cadquery as cq, ezdxf
    DRU = P.DRU; DR = P.DR; D = os.path.join(OUT, "abw"); os.makedirs(D, exist_ok=True)
    ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: 0; DRU.DrawingDialog.EXPLODE_AUTO = 0
    def U(a, h, t, ri, wd):
        ro = ri + t
        s_ = cq.Workplane("XZ").moveTo(0, h).lineTo(0, ro).radiusArc((ro, 0), -ro).lineTo(a - ro, 0).radiusArc((a, ro), -ro).lineTo(a, h).lineTo(a - t, h).lineTo(a - t, ro)
        return s_.radiusArc((a - ro, t), ri).lineTo(ro, t).radiusArc((t, ro), ri).lineTo(t, h).close().extrude(wd)
    u = U(120, 40, 3, 4, 200).faces("<Z").workplane(centerOption="CenterOfMass").rect(60, 140, forConstruction=True).vertices().hole(9)
    q = os.path.join(D, "Buegel.step"); cq.exporters.export(u, q); w.open_path(q); pump(20)
    d = w.flat_of_body(run=False); pump(); info = getattr(w, "flat_info", None); exp = (120 - 14) + 2 * (40 - 7) + math.pi * (4 + 0.44 * 3)
    check("Abwicklung aus STEP-Teil: Zuschnitt und 2 Biegungen", d is not None and info and abs(min(info["size"]) - exp) < 1e-3 and len(info["bends"]) == 2 and len(info["holes"]) == 4, (info and info["size"], exp, msgs[-1:]))
    d.show(); pump(); txt = [t[2] for t in d.canvas.sheet.texts]
    check("Zeichnung mit Massen, Biegelinien, Bohrungen", "200" in txt and sum(1 for t in txt if "90° R4" in t) == 2 and any(t.startswith("4x Ø9") for t in txt) and sum(1 for a in d.state["annos"] if a["t"] == "dim") >= 8, [t for t in txt if "°" in t or "Ø" in t])
    mp_ = d.state["views"][0]["model"]; check("STEP und DXF der Abwicklung gespeichert", os.path.isfile(mp_) and os.path.isfile(mp_[:-5] + ".dxf"), mp_)
    d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "11_abwicklung.png")); d.reject()
    dd = ezdxf.new("R2010", setup=True); ms = dd.modelspace(); ms.add_lwpolyline([(0, 0), (400, 0), (400, 250), (0, 250)], close=True); ms.add_circle((100, 100), 30); ms.add_text("Grundplatte", height=12, dxfattribs={"insert": (20, 260)})
    lay = dd.layouts.new("Blatt A3"); lay.add_lwpolyline([(10, 10), (410, 10), (410, 287), (10, 287)], close=True); lay.add_viewport(center=(200, 160), size=(240, 160), view_center_point=(200, 125), view_height=320)
    pq = os.path.join(D, "plan.dxf"); dd.saveas(pq); w.open_path(pq); pump(10); pw = w.plan_win
    d = w._plan_to_drawing(pw.path, "Blatt A3", run=False); pump()
    check("DXF-Blatt im Zeichnungseditor geoeffnet", d is not None and len(d.canvas.sheet.views) == 1 and len(d.canvas.sheet.snaps) > 6, msgs[-1:])
    d.show(); pump(); d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "12_dwg_in_zeichnung.png")); d.reject(); DRU.DrawingDialog.exec = ex
step("7.2.0 Abwicklung, DWG in Zeichnung", t_720)
def t_730():
    import ezdxf
    DRU = P.DRU; DR = P.DR; D = os.path.join(OUT, "sf"); os.makedirs(D, exist_ok=True)
    ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: 0; DRU.DrawingDialog.EXPLODE_AUTO = 0
    doc = ezdxf.new("R2010"); doc.layers.add("Rahmen", lineweight=50); b = doc.blocks.new("Schriftfeld_Firma")
    b.add_lwpolyline([(0, 0), (190, 0), (190, 48), (0, 48)], close=True, dxfattribs={"layer": "Rahmen"})
    for y in (12, 24, 36): b.add_line((0, y), (190, y))
    b.add_line((95, 0), (95, 48)); b.add_text("Mustermann Stahlbau", dxfattribs={"height": 5, "insert": (3, 39)})
    for tag, x, y in (("BENENNUNG", 2, 26), ("ZEICHNUNGSNUMMER", 97, 26), ("MASSSTAB", 2, 14), ("WERKSTOFF", 97, 14), ("DATUM", 2, 2), ("GEZEICHNET", 97, 2)):
        b.add_attdef(tag, (x, y), dxfattribs={"height": 3.5})
    lay = doc.layouts.new("Blatt 1"); lay.add_lwpolyline([(20, 10), (410, 10), (410, 287), (20, 287)], close=True, dxfattribs={"layer": "Rahmen"})
    lay.add_blockref("Schriftfeld_Firma", (220, 10)).add_auto_attribs({"BENENNUNG": "Konsole alt", "ZEICHNUNGSNUMMER": "A-4711", "MASSSTAB": "1:2", "WERKSTOFF": "S235JR", "DATUM": "03.05.2011", "GEZEICHNET": "Meier"})
    lay.add_lwpolyline([(80, 120), (280, 120), (280, 220), (80, 220)], close=True, dxfattribs={"lineweight": 50}); q = os.path.join(D, "Alt_A3.dxf"); doc.saveas(q)
    d = w._plan_to_drawing(q, "Blatt 1", run=False); pump(); d.show(); pump(); sh = d.canvas.sheet; txt = [t[2] for t in sh.texts]
    check("Alt-Zeichnung: eigenes Schriftfeld statt Standard", d.state["fmt"] == "A3" and DR.tb_mode(d.state) == "none" and "Mustermann Stahlbau" in txt and "A-4711" in txt and "Allgemeintoleranz" not in txt
          and not any(k == "frame" for pts, k, o in sh.lines) and d.tb["benennung"].text() == "Konsole alt", (d.state["fmt"], txt[:8]))
    d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "13_alt_zeichnung.png"))
    c = DR.tb_candidates(DR.PLAN_LOADER(q), "Blatt 1"); d._tb_silent = True; n = d.tb_from_file(q, "Blatt 1", c[0][0], "Firma"); d.reject()
    check("Schriftfeld als Vorlage uebernommen", n == "Firma" and "Firma" in DR.tb_templates(), (c, n))
    d = w.new_drawing(run=False); d.show(); pump(); d.tb["benennung"].setText("Halter neu"); d.tb_tpl.setCurrentIndex(d.tb_tpl.findText("Firma")); d._tb_tpl_chosen(); pump()
    sh = d.canvas.sheet; txt = [t[2] for t in sh.texts]
    check("neue Zeichnung mit Vorlage aus der DWG", abs(sh.tb_rect[2] - 190) < 1e-6 and "Mustermann Stahlbau" in txt and "Halter neu" in txt and "Konsole alt" not in txt and "Allgemeintoleranz" not in txt, txt[:10])
    d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "14_schriftfeld_vorlage.png"))
    d.set_tb("std"); pump(); check("zurueck auf Standard-Schriftfeld", "Allgemeintoleranz" in [t[2] for t in d.canvas.sheet.texts]); d.reject(); DR.tb_delete("Firma"); DRU.DrawingDialog.exec = ex
step("7.3.0 Schriftfelder aus DWG", t_730)
def t_731():
    import ezdxf
    DRU = P.DRU; DR = P.DR; D = os.path.join(OUT, "sf"); os.makedirs(D, exist_ok=True)
    ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: 0; DRU.DrawingDialog.EXPLODE_AUTO = 0
    doc = ezdxf.new("R2010"); b = doc.blocks.new("_I_2")
    b.add_lwpolyline([(0, 0), (256, 0), (256, 70), (0, 70)], close=True); b.add_line((125, 0), (125, 70)); b.add_line((170, 0), (170, 70))
    for txt, x, y, h in (("Massstab:", 125.06, 67, 3), ("Anzahl:", 152.06, 67, 3), ("Werkstoff", 169.8, 65.17, 3), (":", 188.74, 65.17, 3.5), ("Gew.:", 233.66, 65, 3),
                         ("Auftrag-Nr.:", 170.26, 45.2, 3), ("Kommission:", 170.26, 35.74, 3), ("Gezeichnet", 125.93, 41.25, 1.45), ("02.03.2020", 136.37, 41.25, 2),
                         ("T.Pfeiffer", 151.97, 41.25, 2), ("Datum", 140.09, 47.25, 1.65), ("Name", 156.97, 47.25, 2), ("b=", 130.47, 11.98, 3.5)):
        b.add_text(txt, dxfattribs={"height": h, "insert": (x, y)})
    lay = doc.layouts.new("Blatt"); lay.add_lwpolyline([(20, 10), (410, 10), (410, 287), (20, 287)], close=True); lay.add_blockref("_I_2", (154, 10))
    q = os.path.join(D, "Inventor_A3.dxf"); doc.saveas(q)
    d = w._plan_to_drawing(q, "Blatt", run=False); pump(); d.show(); pump()
    check("Schriftfeld ohne Attribute: Eintraege ueber Beschriftung gelesen", DR.tb_mode(d.state) == "none" and d.tb["gezeichnet"].text() == "T.Pfeiffer", d.tb["gezeichnet"].text()); d.reject()
    d = w.new_drawing(run=False); d.show(); pump(); d._tb_silent = True; c = DR.tb_candidates(DR.PLAN_LOADER(q), "Blatt")
    n = d.tb_from_file(q, "Blatt", c[0][0], "Inventor"); tags = sorted(t[6] for t in DR.tb_template(n)["texts"] if t[6])
    check("Felder ueber Beschriftungen erkannt", tags == ["BEMERKUNG", "DATUM", "GEZEICHNET", "MASSE", "MASSSTAB", "PROJEKT", "WERKSTOFF"], tags)
    d.tb["werkstoff"].setText("S235JR"); d.tb["benennung"].setText("Konsole links"); d.rebuild(); pump(); x0, y0 = DR.tb_origin(d.state)
    ok = d.tb_place_field(x0 + 172, y0 + 14, "benennung", 5.0); ok2 = d.tb_place_field(x0 + 131.5, y0 + 13.5, "del"); txt = [t[2] for t in d.canvas.sheet.texts]
    check("Feld per Klick gesetzt, alter Eintrag entfernt", ok and ok2 and "S235JR" in txt and "Konsole links" in txt and "b=" not in txt and "02.03.2020" not in txt, txt)
    d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "15_schriftfeld_inventor.png")); d.reject(); DR.tb_delete("Inventor"); DRU.DrawingDialog.exec = ex
step("7.3.1 Schriftfeld ohne Attribute, Feld setzen", t_731)
def t_732():
    from PySide6.QtCore import QTimer
    L = P.LIZ; f = L._file(); had = os.path.isfile(f)
    if had: os.replace(f, f + ".bak")
    try:
        check("Lizenz: Text und Vermerk", "T. Pfeiffer" in L.COPYRIGHT and "106" in L.TERMS and "LIZENZVERTRAG (EULA) - Fassung 1.1.0" in L.TERMS and not L.accepted())
        r = {}
        def rej():
            d = app.activeModalWidget(); r["dis"] = not d._ok.isEnabled(); d.grab().save(os.path.join(OUT, "16_lizenz.png")); d.reject()
        QTimer.singleShot(400, rej); no = L.dialog(None, ask=True)
        check("Lizenz: Ablehnen -> nicht angenommen, Annehmen nur mit Haken", no is False and r.get("dis") and not L.accepted(), r)
        def acc():
            d = app.activeModalWidget(); d._cb.setChecked(True); d._ok.click()
        QTimer.singleShot(400, acc); yes = L.dialog(None, ask=True)
        check("Lizenz: Annehmen wird gemerkt", yes is True and L.accepted())
        P.start_pixmap().save(os.path.join(OUT, "17_startbild.png"))
        src = open(P.__file__, encoding="utf-8").read(2500)
        check("Urhebervermerk in der Programmdatei", "Copyright (c) 2026 T. Pfeiffer" in src)
    finally:
        if had: os.replace(f + ".bak", f)
step("7.3.2 Lizenz und Urheberrecht", t_732)
def t_733():
    import inspect, types, subprocess
    m = types.ModuleType("schleife"); m.__wrapped__ = m
    try:
        inspect.getsource(m); r = "kein Fehler"
    except OSError: r = "OSError"
    except ValueError: r = "ValueError"
    check("Import-Haken: 'wrapper loop' haelt den Start nicht mehr an", r == "OSError", r)
    import PySide6, casadi
    print("   PySide6 %s, casadi %s, Python %s" % (PySide6.__version__, casadi.__version__, sys.version.split()[0]))
    st = os.path.join(os.path.dirname(P.__file__), "PA_CAD_Start.py"); env = dict(os.environ); env["PA_CAD_AUTOQUIT"] = "6"
    pr = subprocess.run([sys.executable, st], env=env, capture_output=True, text=True, errors="replace", timeout=240)
    out = (pr.stdout or "") + (pr.stderr or "")
    check("Start ueber den Starter bis zum Fenster (main)", ("INIT PA CAD v%s gestartet" % P.VERSION) in out and "Traceback" not in out and "startet nicht" not in out, out[-900:])
step("7.3.3 Startfehler casadi / Start ueber Starter", t_733)
def t_734():
    L = P.LIZ; f = L._file(); had = os.path.isfile(f)
    if had: os.replace(f, f + ".bak")
    old = {k: sys.modules.get(k, "x") for k in ("getpass", "datetime")}
    try:
        for k in old: sys.modules[k] = None          # as in a starter EXE that does not carry these modules
        L.set_accepted()
        check("Lizenz annehmen ohne getpass / datetime (Starter-EXE)", L.accepted())
    finally:
        for k, v in old.items():
            if v == "x": sys.modules.pop(k, None)
            else: sys.modules[k] = v
        if os.path.isfile(f): os.remove(f)
        if had: os.replace(f + ".bak", f)
    import ast
    src = open(L.__file__.replace(".pyc", ".py"), encoding="utf-8").read(); mods = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Import): mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom): mods.add((n.module or "").split(".")[0])
    check("pacad_lizenz braucht nur Module, die jeder Starter hat", mods <= {"os", "json", "time", "PySide6"}, sorted(mods))
step("7.3.4 Lizenzabfrage in der Starter-EXE", t_734)
def t_742():
    from PySide6.QtCore import QTimer
    import pacad_key as K
    check("Lizenzschluessel-Modul geladen, Lieferstand ohne Produkt-Key laesst starten", K.PRODUKT_ID == "PY-PACAD" and (K.armed() or K.gate(None) is True))
    DRU = P.DRU; ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: 0
    seen = {}
    def click(kind):
        def f():
            d = app.activeModalWidget(); seen["t"] = d.windowTitle() if d else None
            if d is None: return
            seen["lab"] = [d.kind_btns[k].text() for k, _a, _b in d.NEW_KINDS]
            if kind == "part": d.grab().save(os.path.join(OUT, "18_neu.png"))
            d.reject() if kind == "cancel" else (d.b_ok.click() if kind == "none" else d.kind_btns[kind].click())
        return f
    w.maybe_save = lambda: True; old = w.doc
    QTimer.singleShot(600, click("part")); w.cmd_actions["new"].trigger(); pump()
    check("Datei > Neu: Projektliste und 3D-Modell / Zeichnung / Skizze / Baugruppe", "Neu: was und in welchem Projekt" in (seen.get("t") or "")
          and seen.get("lab") == ["3D-Modell (Bauteil)", "Zeichnung", "Skizze (2D)", "Baugruppe"] and w.doc is not old, seen)
    w.zng_dlg = None; old = w.doc; QTimer.singleShot(600, click("drawing")); w.new_doc(); pump()
    check("Neu > Zeichnung: leeres Blatt, Bauteil bleibt", w.zng_dlg is not None and w.doc is old); w.zng_dlg.reject()
    w._open_sketch_editor = lambda f, new: seen.__setitem__("sk", (f["p"].get("src"), new))
    old = w.doc; QTimer.singleShot(600, click("sketch")); w.new_doc(); pump()
    check("Neu > Skizze: Skizzen-Editor auf XY", w.doc is not old and seen.get("sk") == ("XY", True), seen.get("sk")); del w._open_sketch_editor
    old = w.doc; QTimer.singleShot(600, click("asm")); w.new_doc(); pump()
    check("Neu > Baugruppe: Baugruppen-Fenster", w.asm_win is not None and w.asm_win.isVisible() and w.doc is old); w.asm_win.close()
    old = w.doc; QTimer.singleShot(600, click("cancel")); w.new_doc(); pump(); check("Neu > Abbrechen: nichts angelegt", w.doc is old)
    old = w.doc; w.new_doc(ask=False); check("Neu ohne Frage (intern)", w.doc is not old)
    d = P.PJ.StartProjectDialog(w); check("Projektseite beim Programmstart unveraendert", not d.kind_btns and d.b_ok.text() == "In diesem Projekt arbeiten")
    DRU.DrawingDialog.exec = ex
step("7.4.2 / 7.4.3 Datei > Neu: Projekt und Art", t_742)
def t_743a():
    V = w.viewer; V._no_anim = True; V._cube_menu_test = True
    def cam():
        p, u, r = V._cam_axes(); return [round(x, 3) for x in p], [round(x, 3) for x in u]
    w.new_doc(ask=False); pump(); w.load_example(); pump(); V._first = True; w.rebuild(); pump()
    check("Modell beginnt in der Ansicht Oben, richtig herum (X rechts, Y oben)", cam() == ([0, 0, 1], [0, 1, 0]), cam())
    V.vtk.GetRenderWindow().Render(); pump(); ww, hh, n = V._cube_px(); at = lambda nx, ny: (int(ww - n + nx * n), int(hh - n + ny * n))
    check("Flaechenansicht: Rollpfeile und Dreiecke", V._cube_face and V.cube_roll_act.GetVisibility() and V.cube_tri.GetVisibility()
          and [V.cube_part(*at(*q)) for q in ((0.13, 0.85), (0.72, 0.85), (0.90, 0.80), (0.5, 0.94), (0.5, 0.06), (0.06, 0.5), (0.94, 0.5), (0.91, 0.08), (0.5, 0.5))]
          == [("home",), ("roll", -1), ("roll", 1), ("adj", "up"), ("adj", "down"), ("adj", "left"), ("adj", "right"), ("menu",), ("part", [0, 0, 1])])
    V.cube_click(*at(0.90, 0.80)); pump(); c1 = cam(); V.cube_click(*at(0.72, 0.85)); pump()
    check("Rollpfeile drehen um 90 Grad", c1 == ([0, 0, 1], [-1, 0, 0]) and cam() == ([0, 0, 1], [0, 1, 0]), (c1, cam()))
    V.cube_click(*at(0.5, 0.06)); pump(); c1 = cam(); V.cube_click(*at(0.94, 0.5)); pump()
    check("Dreiecke: Oben -> Vorne -> Rechts", c1 == ([0, -1, 0], [0, 0, 1]) and cam() == ([1, 0, 0], [0, 0, 1]), (c1, cam()))
    V.view("Iso"); pump(); V.vtk.GetRenderWindow().Render(); pump()
    check("schraege Ansicht: Pfeile weg", not V._cube_face and not V.cube_roll_act.GetVisibility())
    V.view("Vorne"); pump(); V.vtk.GetRenderWindow().Render(); pump(); hits = {}
    for iy in range(0, n, 2):
        for ix in range(0, n, 2):
            h_ = V.cube_part(ww - n + ix, hh - n + iy)
            if h_ and h_[0] == "part": hits.setdefault(tuple(h_[1]), (ww - n + ix, hh - n + iy))
    check("Flaeche, 4 Kanten, 4 Ecken", len(hits) == 9, sorted(hits))
    V.cube_click(*hits[(1, -1, 1)]); pump(); check("Klick auf Ecke", all(abs(abs(c) - 0.577) < 2e-3 for c in cam()[0]), cam())
    m = V.cube_menu(); labs = [a.text() for a in m.actions() if a.text()]
    check("ViewCube-Menue", labs[:3] == ["Ausgangsansicht", "Orthogonal", "Perspektive"] and "Aktuelle Ansicht festlegen als" in labs, labs)
    V.view("Rechts"); pump(); V.cube_set_home(); V.view("Oben"); pump(); V.home(); pump(); c1 = cam(); V.cube_set_home(True)
    check("eigene Ausgangsansicht", c1 == ([1, 0, 0], [0, 0, 1]) and V.cube_home is None, c1)
    V.view("Rechts"); pump(); V.cube_set_face("front"); V.view("Vorne"); pump(); c1 = cam(); V.cube_set_face(None); V.view("Vorne"); pump()
    check("Aktuelle Ansicht als Vorne / zuruecksetzen", c1 == ([1, 0, 0], [0, 0, 1]) and cam() == ([0, -1, 0], [0, 0, 1]), (c1, cam()))
    V._no_anim = False; V.view("Oben"); pump(); V.cube_adjacent("down"); pump(); check("animierter Wechsel endet genau", cam() == ([0, -1, 0], [0, 0, 1]), cam())
step("7.4.3 ViewCube wie Inventor, Start in Oben", t_743a)
def t_743b():
    import struct, ezdxf
    IO = P.IO; DR = P.DR; DRU = P.DRU; D = os.path.join(OUT, "r11"); os.makedirs(D, exist_ok=True)
    T = IO._R11_T; order = ["BLOCK", "LAYER", "STYLE", "LTYPE", "VIEW", "UCS", "VPORT", "APPID", "DIMSTYLE", "VX"]
    hdr = bytearray(0x700); hdr[:6] = b"AC1009"; ent = bytes(range(40)); sizes = {"BLOCK": 45, "LTYPE": 30, "LAYER": 41, "STYLE": 20, "VPORT": 25, "APPID": 37, "DIMSTYLE": 33}
    wrong = ["BLOCK", "LAYER", "LTYPE", "VIEW", "STYLE", "UCS", "VPORT", "APPID", "DIMSTYLE", "VX"]      # marks as such files carry them
    data = ["VX", "BLOCK", "LTYPE", "LAYER", "STYLE", "VIEW", "UCS", "VPORT", "APPID", "DIMSTYLE"]      # what really stands there
    body = bytearray(); pos0 = len(hdr) + 16 + len(ent) + 16; addr = {}
    for wn, dn in zip(wrong, data):
        body += bytes.fromhex(T[wn][0]); addr[dn] = pos0 + len(body); body += bytes([65 + data.index(dn)]) * sizes.get(dn, 0); body += bytes.fromhex(T[wn][1])
    for k, nme in enumerate(order[:5]): struct.pack_into("<HHHI", hdr, 0x2c + 10 * k, sizes.get(nme, 0), 1, 0, addr[nme])
    raw = bytes(hdr) + bytes.fromhex("C46E6854F86E3330633EC1852ADC9401") + ent + IO._R11_ENT_E + bytes(body) + IO._R11_BENT_B + b"rest"
    fx = IO._fix_r11(raw); a = fx.find(IO._R11_ENT_E) + 16; got = []
    while fx[a:a + 16] != IO._R11_BENT_B and len(got) < 12:
        nme = next(k for k, v in T.items() if bytes.fromhex(v[0]) == fx[a:a + 16]); a += 16; n_ = 0
        while fx[a + n_:a + n_ + 16] != bytes.fromhex(T[nme][1]): n_ += 1
        got.append((nme, n_, chr(fx[a]) if n_ else "")); a += n_ + 16
    check("DWG R11 / R12 mit vertauschten Tabellen wird geordnet", [g[0] for g in got] == order and len(fx) == len(raw)
          and all(g[1] == sizes.get(g[0], 0) and (not g[1] or g[2] == chr(65 + data.index(g[0]))) for g in got) and IO._fix_r11(fx) == fx, got)
    objs = [{"object": "BLOCK_HEADER", "name": "*MODEL_SPACE"}, {"entity": "BLOCK"}, {"entity": "ENDBLK"},
            {"entity": "LINE", "layer": [2, 1, 0], "start": [0, 0], "end": [100, 0]}, {"entity": "LINE", "layer": [2, 2, 0], "start": [0, 0], "end": [0, 50]},
            {"entity": "INSERT", "layer": [2, 0, 0], "block_header": [2, 1, 0], "ins_pt": [10, 10]},
            {"entity": "SOLID", "layer": [2, 0, 0], "corner1": [0, 0], "corner2": [5, 0], "corner3": [0, 5], "corner4": [0, 5]},
            {"entity": "TEXT", "layer": [2, 0, 0], "ins_pt": [1, 2], "height": 3.0, "text_value": "Wand"},
            {"object": "BLOCK_HEADER", "name": "TMP_0"}, {"object": "BLOCK_HEADER", "name": "TMP_1"},
            {"object": "LAYER", "name": "0", "color": 7}, {"object": "LAYER", "name": "SICHTBARE_KANTEN", "color": 7}, {"object": "LAYER", "name": "VERDECKTE_KANTEN", "color": 5},
            {"entity": "BLOCK"}, {"entity": "LINE", "layer": [2, 0, 0], "start": [0, 0], "end": [1, 1]}, {"entity": "ENDBLK"},
            {"entity": "BLOCK"}, {"entity": "LINE", "layer": [2, 0, 0], "start": [0, 0], "end": [2, 2]}, {"entity": "LINE", "layer": [2, 0, 0], "start": [0, 0], "end": [3, 3]}, {"entity": "ENDBLK"}]
    doc, n = IO.doc_from_r11(objs); ms = doc.modelspace()
    check("R11: Layer und Bloecke nach Tabellenplatz", n == 8 and [e.dxf.layer for e in ms.query("LINE")] == ["SICHTBARE_KANTEN", "VERDECKTE_KANTEN"]
          and ms.query("INSERT")[0].dxf.name == "TMP_1" and len(doc.blocks.get("TMP_1")) == 2 and len(doc.blocks.get("TMP_0")) == 1
          and doc.layers.get("SICHTBARE_KANTEN").dxf.lineweight == 50, n)
    # a whole sheet drawn in the model space, with filled areas: opens as its own sheet, in single elements
    dd = ezdxf.new("R2010"); dd.layers.add("SICHTBARE_KANTEN", lineweight=50); m = dd.modelspace(); W_, H_ = 14850.0, 10500.0
    for a_, b_ in (((0, 0), (W_, 0)), ((W_, 0), (W_, H_)), ((W_, H_), (0, H_)), ((0, H_), (0, 0))): m.add_line(a_, b_)
    m.add_line((2000, 3000), (8000, 3000), dxfattribs={"layer": "SICHTBARE_KANTEN"}); m.add_solid([(2000, 5000), (2600, 5000), (2000, 5200), (2600, 5200)])
    m.add_text("Paneelwand", dxfattribs={"height": 150, "insert": (9000, 800)}); q = os.path.join(D, "blatt_im_modell.dxf"); dd.saveas(q)
    g = DR.plan_geom(q, "Model")
    check("gefuellte Flaeche bleibt Flaeche; Blatt im Modellbereich erkannt", len(g.fills) == 1 and DR.plan_is_sheet(g) and DR.plan_sheet_fit(g) == ("A4", (1, 50)), (len(g.fills), DR.plan_sheet_fit(g)))
    ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: 0; DRU.DrawingDialog.EXPLODE_AUTO = 8000
    d = w._plan_to_drawing(q, "Model", run=False); pump(); d.show(); pump(); st = d.state; kinds = sorted(set(a["t"] for a in st["annos"]))
    check("oeffnet als eigenes Blatt A4 1:50 in einzelnen Elementen", st["fmt"] == "A4" and DR.tb_mode(st) == "none" and not st["views"] and kinds == ["fill", "line", "text"]
          and len(d.canvas.sheet.fills) == 1 and "Allgemeintoleranz" not in [t[2] for t in d.canvas.sheet.texts], (st["fmt"], kinds, len(st["views"])))
    i = next(i for i, a in enumerate(st["annos"]) if a["t"] == "text"); n0 = len(st["annos"]); d.delete(("anno", i)); pump()
    check("ein Element einzeln loeschen", len(d.state["annos"]) == n0 - 1 and "Paneelwand" not in [t[2] for t in d.canvas.sheet.texts])
    d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "19_dwg_einzelteile.png"))
    from PySide6.QtWidgets import QLabel, QMessageBox
    c = d.canvas; a_ = next(a for a in d.state["annos"] if a["t"] == "line" and abs(a["p1"][1] - a["p2"][1]) < 1e-6 and abs(a["p1"][0] - a["p2"][0]) > 50)
    true = round(abs(a_["p1"][0] - a_["p2"][0]) * 50)
    c.set_tool("measure"); pump(40); c._measure_click(c.p2s(*a_["p1"])); pump(5); c._measure_click(c.p2s(*a_["p2"])); pump()
    txt = " ".join(l.text() for l in c._meas.findChildren(QLabel)).replace(".", "").replace(",", "")
    try:
        from PySide6.QtWidgets import QWidget
        alltxt = []
        for w_ in c._meas.findChildren(QWidget):
            for nm in ("text", "toPlainText"):
                if hasattr(w_, nm):
                    try: alltxt.append(str(getattr(w_, nm)()))
                    except Exception: pass
        print("MESSDIAG items", len(c._meas.items), "free", len(c.sheet.free), "k", round(c.k, 3), "dpr", c.devicePixelRatioF(), " | ".join(alltxt).encode("ascii", "replace")[:700], flush=True)
        txt = txt + " " + " ".join(alltxt).replace(".", "").replace(",", "")
    except Exception as e_:
        print("MESSDIAG", repr(e_), flush=True)
    check("Messen in der aufgeloesten Zeichnung: wahre Laenge ueber den Blattmassstab", true == 6000 and "6000" in txt, (true, txt[:300].encode("ascii", "replace")))
    c.set_tool("dim"); check("Werkzeug Mass arbeitet ohne Ansicht zwischen freien Punkten", c.tool == "fdim", c.tool); c.set_tool("select"); d.reject()
    asked = []; q0 = QMessageBox.question; DRU.DrawingDialog.ASK_OWN = True
    try:
        QMessageBox.question = staticmethod(lambda *a, **k: (asked.append(a[2]), QMessageBox.No)[1])
        d = w._plan_to_drawing(q, "Model", run=False); pump(); d.show(); pump()
        check("Frage nach dem Schriftfeld; Nein = Ansicht auf Blatt mit PA-CAD-Schriftfeld", len(asked) == 1 and "ersetzen" in asked[0] and DR.tb_mode(d.state) == "std"
              and len(d.state["views"]) == 1 and "Allgemeintoleranz" in [t[2] for t in d.canvas.sheet.texts], (asked, DR.tb_mode(d.state)))
        d.reject()
    finally:
        QMessageBox.question = q0; DRU.DrawingDialog.ASK_OWN = False
    DRU.DrawingDialog.exec = ex; DRU.DrawingDialog.EXPLODE_AUTO = 0
step("7.4.3 DWG R11 / R12, Flaechen, einzelne Elemente", t_743b)
def t_asm():
    A = P.ASM; a = A.AsmDoc(); p = os.path.join(OUT, "konsole.pacad"); c1 = a.add(p); c1["fixed"] = True; c2 = a.add(p); c2["T"][3] = 200.0
    q = os.path.join(OUT, "bg.pacadasm"); a.save(q); w.open_assembly(q); pump(20); aw = w.asm_win
    check("Baugruppe mit 2 Teilen", len(aw.asm.comps) == 2 and len(aw.viewer._spans) == 2)
    check("Baugruppen-Fenster liegt ueber dem Hauptfenster (gleiche Groesse)", (w.isMaximized() and aw.isMaximized()) or over(aw), (w.isMaximized(), str(w.geometry()), str(aw.geometry())))
    aw.sel, aw.sels = c2["id"], {c2["id"]}; aw.asm.mirror_comps([c2["id"]], "X", 0.0); aw.refresh(); aw.viewer.view("Iso"); pump()
    check("Spiegeln", len(aw.asm.comps) == 3); shot3d(aw, "6_baugruppe.png")
step("Baugruppe", t_asm)
def t_744():
    from PySide6.QtWidgets import QDialog
    DRU = P.DRU; from PySide6.QtCore import Qt
    aw = w.asm_win; made = []
    ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: (made.append(self), self.show(), QDialog.Accepted)[2]
    aw.drawing(); pump(40); d = made[-1]; d.resize(1500, 900); pump(); d.canvas.fit(); pump(); c = d.canvas
    check("eine Werkzeugzeile mit den Menues", list(d.menu_btns)[:7] == ["Maß", "Beschriften", "Symbole", "Mittellinien", "Skizze", "Ansichten", "DWG"] and len(d.acts) == 41, (list(d.menu_btns), len(d.acts)))
    d.acts["angle"].trigger(); pump(); b = d.menu_btns["Maß"]
    check("Menueknopf zeigt das aktive Werkzeug", b.isChecked() and "Winkel" in b.text() and c.tool == "angle", b.text().encode("ascii", "replace"))
    d.acts["select"].trigger(); pump(); check("zurueck auf Auswahl", not b.isChecked() and "Winkel" not in b.text())
    rows = d.bom_numbers(); check("Stuecklistenzeilen fuer die Positionsnummern", len(rows) >= 1 and rows[0][0] == "1", rows[:3])
    d.auto_balloons(); pump(); nb = [a for a in d.state["annos"] if a["t"] == "balloon"]
    check("Pos.-Nr. automatisch", len(nb) == len(rows), (len(nb), len(rows)))
    d.state["annos"][:] = [a for a in d.state["annos"] if a["t"] != "balloon"]; d.rebuild(); pump()
    vid = next(v["id"] for v in d.state["views"] if v["kind"] == "Vorderansicht")
    def P_(fx, fy):
        v, sc, g = c.sheet.views[vid]; return (v["ox"] + (g.bbox[0] + g.w * fx) * sc, v["oy"] + (g.bbox[1] + g.h * fy) * sc)
    from PySide6.QtGui import QMouseEvent
    def click(x, y):
        sp = c.p2s(x, y)
        c.mousePressEvent(QMouseEvent(QMouseEvent.MouseButtonPress, sp, c.mapToGlobal(sp.toPoint()), Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
        c.mouseReleaseEvent(QMouseEvent(QMouseEvent.MouseButtonRelease, sp, c.mapToGlobal(sp.toPoint()), Qt.LeftButton, Qt.NoButton, Qt.NoModifier))
    qe = QDialog.exec; QDialog.exec = lambda self: QDialog.Accepted
    try:
        d.balloons_from_bom(); pump(); q0 = list(d.bal_queue)
        check("Pos.-Nr. aus Stueckliste: fehlende Zeilen in der Reihe", q0 == [r[0] for r in rows] and c.tool == "balloon" and "Pos. 1" in d.lbl.text(), (q0, d.lbl.text()[:60]))
        for k in range(len(q0)):
            click(*P_(0.3 + 0.1 * k, 0.5)); pump(3); click(*P_(0.3 + 0.1 * k, 1.3)); pump(3)
        nb = sorted(a["n"] for a in d.state["annos"] if a["t"] == "balloon")
        check("Reihe abgearbeitet, zurueck zur Auswahl", nb == sorted(q0) and not d.bal_queue and c.tool == "select", (nb, c.tool))
    finally:
        QDialog.exec = qe
    v, sc, g = c.sheet.views[vid]; w0, h0 = g.w, g.h; mid0 = (v["ox"] + (g.bbox[0] + g.w / 2) * sc, v["oy"] + (g.bbox[1] + g.h / 2) * sc)
    a0 = next(a for a in d.state["annos"] if a["t"] == "balloon" and a.get("v") == vid); p0 = list(a0["p"])
    c.sel = ("view", vid); d.rotate_view(90.0); pump(); v, sc, g = c.sheet.views[vid]
    mid1 = (v["ox"] + (g.bbox[0] + g.w / 2) * sc, v["oy"] + (g.bbox[1] + g.h / 2) * sc)
    check("Ansicht 90 Grad gedreht: Breite und Hoehe getauscht, Mitte bleibt, Positionsnummer dreht mit",
          abs(g.w - h0) < 1e-3 and abs(g.h - w0) < 1e-3 and abs(mid1[0] - mid0[0]) < 1e-3 and abs(mid1[1] - mid0[1]) < 1e-3
          and abs(a0["p"][0] + p0[1]) < 1e-6 and abs(a0["p"][1] - p0[0]) < 1e-6 and v.get("rot") == 90.0, (g.w, g.h, v.get("rot")))
    d.rotate_view(-60.0, vid); pump(); check("freier Winkel", next(x for x in d.state["views"] if x["id"] == vid).get("rot") == 30.0)
    d.canvas.fit(); pump(); d.grab().save(os.path.join(OUT, "20_zng_menue_posnr_drehen.png"))
    d.rotate_view(-30.0, vid); pump(); v, sc, g = c.sheet.views[vid]
    check("zurueck auf 0 Grad", "rot" not in v and abs(g.w - w0) < 1e-3)
    DR = P.DR; lst = DR.stamp_list()
    check("24 AV-Stempel im Ordner stempel, schwarz und weiss", len(lst) == 24 and all(os.path.isfile(DR.img_path("%s%s_%s.png" % (DR.STAMP, b, col))) for _n, _t, b in lst for col in ("Schwarz", "Weiss")), len(lst))
    def acc(self):
        dd, btns, rb_w, sz, ro = d._stamp_dlg; btns["08_Kamera"].click(); sz.setValue(20.0); return QDialog.Accepted
    qe = QDialog.exec; QDialog.exec = acc
    try:
        n0 = len(d.state["annos"]); d.acts["stamp"].trigger(); pump(); click(60, 250); click(90, 250); pump(); d.acts["select"].trigger(); pump()
        st = [a for a in d.state["annos"][n0:] if a["t"] == "img"]
        check("AV-Stempel: jeder Klick setzt einen", len(st) == 2 and st[0]["stamp"] == "08_Kamera" and st[0]["file"] == "stempel:08_Kamera_Schwarz.png"
              and abs(st[0]["pts"][1][0] - st[0]["pts"][0][0] - 20.0) < 1e-6 and len([i for i in c.sheet.images if str(i[1]).startswith("stempel:")]) == 2, len(st))
        o = c.owner_at(c.p2s(60, 250)); check("Stempel anklickbar", o == ("anno", n0), o)
        def acc2(self):
            dd, btns, rb_w, sz, ro = d._stamp_dlg; btns["14_Rack"].click(); rb_w.setChecked(True); ro.setCurrentIndex(1); return QDialog.Accepted
        QDialog.exec = acc2; d.edit_anno(n0); pump(); a = d.state["annos"][n0]
        check("Doppelklick aendert Zeichen, Farbe, Drehung - Lage bleibt", a["stamp"] == "14_Rack" and a["col"] == "Weiss" and a["rot"] == 90.0
              and abs(sum(q[0] for q in a["pts"]) / 4 - 60) < 1e-6 and abs(sum(q[1] for q in a["pts"]) / 4 - 250) < 1e-6, (a["stamp"], a["col"]))
        pdf = os.path.join(OUT, "stempel.pdf"); DR.export_pdf(c.sheet, pdf); check("PDF mit Stempeln", os.path.getsize(pdf) > 5000, os.path.getsize(pdf))
        d.grab().save(os.path.join(OUT, "21_av_stempel.png"))
    finally:
        QDialog.exec = qe
    d.reject(); DRU.DrawingDialog.exec = ex
step("7.4.4 Werkzeugzeile, Positionsnummern nach Stueckliste, Ansicht drehen", t_744)
def t_745():
    import struct, pacad_fremd as F
    from PySide6.QtWidgets import QDialog
    IO = P.IO; DRU = P.DRU; D = os.path.join(OUT, "fremd"); os.makedirs(D, exist_ok=True)
    V = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    T = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    def ch(cid, data): return struct.pack("<HI", cid, 6 + len(data)) + data
    vtx = ch(0x4110, struct.pack("<H", 8) + b"".join(struct.pack("<3f", *v) for v in V))
    fac = ch(0x4120, struct.pack("<H", 12) + b"".join(struct.pack("<4H", a, b_, c, 0) for a, b_, c in T))
    open(os.path.join(D, "wuerfel.3ds"), "wb").write(ch(0x4D4D, ch(0x3D3D, ch(0x4000, b"Wuerfel\x00" + ch(0x4100, vtx + fac)))))
    open(os.path.join(D, "wuerfel.obj"), "w").write("o Wuerfel\n" + "".join("v %g %g %g\n" % v for v in V) + "".join("f %d %d %d\n" % (a + 1, b_ + 1, c + 1) for a, b_, c in T))
    E = {}
    def edge(a, b_):
        k = (a, b_) if (a, b_) in E else (b_, a)
        if k not in E: E[k] = len(E) + 1
        return E[k] if k == (a, b_) else -E[k]
    pg = ["PGON 3, 0, 0, %d, %d, %d" % (edge(a, b_), edge(b_, c), edge(c, a)) for a, b_, c in T]
    txt = ("!Created from file:\"wuerfel.3ds\"\r\nIF AC3D_SHOW3D THEN\r\nBASE\r\n" + "".join("VERT %g, %g, %g\r\n" % tuple(x * 0.5 for x in v) for v in V)
           + "".join("EDGE %d, %d, -1, -1, 0\r\n" % (a + 1, b_ + 1) for (a, b_), _n in sorted(E.items(), key=lambda kv: kv[1])) + "\r\n".join(pg) + "\r\nBODY -1\r\nENDIF\r\n").encode()
    sec = b"CSD3WW\x11\x00" + b"\x00" * 8 + txt
    hdr = bytearray(b"WW\x11\x00" + b"Wuerfel".ljust(32, b"\x00") + b"\x06\x00\x00\x00MYSG" + b"\x00" * 4 + b"DAEH" + struct.pack("<II", 128, 0) + b"\x00" * 4)
    hdr += b"CSD3" + struct.pack("<III", 128, len(sec), 0)
    hdr = bytes(hdr).ljust(128, b"\x00")
    open(os.path.join(D, "wuerfel.gsm"), "wb").write(hdr + sec)
    def rec(t, body): return struct.pack("<HH", t, len(body)) + body
    att = b"\x01\x00\x00\x00\x00\x00\x01\x00"
    def t30(x, y, s_, h=50.0):
        sb = s_.encode("cp850")
        return rec(30, att + struct.pack("<7d", x, y, 0, 0, len(s_) * h * 0.6, h, h) + b"\x64\x00\x1e\x00\x00\x00\x00\x00\x00\x00" + struct.pack("<H", len(sb)) + sb + b"\x00")
    dim_sub = rec(2, att + struct.pack("<4d", 0, -300, 2000, -300)) + rec(2, att + struct.pack("<4d", 0, 0, 0, -350)) + rec(2, att + struct.pack("<4d", 2000, 0, 2000, -350)) + t30(900, -280, "2000")
    body = rec(2, att + struct.pack("<4d", 0, 0, 2000, 0)) + rec(2, att + struct.pack("<4d", 2000, 0, 2000, 1000)) + rec(1, att + struct.pack("<3d", 1000, 500, 200)) \
        + rec(5, att + struct.pack("<7d", 0, 1000, -300.0, 300, 1000, 0, 1300)) + t30(100, 1200, "Änderung 90°") + rec(21, att + b"\x00" * 20 + dim_sub)
    head = b"V\x00" + struct.pack("<I", 0) + struct.pack("<8d", -500, -1000, 5440, 3200, 0, -350, 2000, 1300) + struct.pack("<d", 1.0) + b"\x00\x00" + b"A4\x00\x81"
    rlf = os.path.join(D, "zeichnung.rlf"); open(rlf, "wb").write(head + body)
    doc = IO.read_2d(rlf); kinds = sorted(e.dxftype() for e in doc.modelspace())
    texts = [e.dxf.text for e in doc.modelspace().query("TEXT")]
    check("CAD4U-Zeichnung: Linien, Kreis, Bogen, Text (DOS-Zeichen), Mass mit Massteilen", kinds.count("LINE") == 5 and "CIRCLE" in kinds and "ARC" in kinds
          and "Änderung 90°" in texts and "2000" in texts, (kinds, [t.encode("ascii", "replace") for t in texts]))
    for nm, kind, size in (("wuerfel.gsm", "ArchiCAD-Objekt", 500), ("wuerfel.3ds", "3D Studio", 500), ("wuerfel.obj", "Wavefront OBJ", 500)):
        f = os.path.join(D, nm); w._mesh_auto = True; w.open_path(f); pump(20)
        bb = w.shape.BoundingBox() if w.shape is not None else None
        check("%s oeffnet als Koerper (12 Dreiecke; Einheit: Meter bzw. aus dem ArchiCAD-Objekt daneben)" % kind, bb is not None and len(w.shape.Faces()) == 12 and abs(bb.xlen - size) < 1e-3,
              (round(bb.xlen, 3) if bb else None, len(w.shape.Faces()) if w.shape is not None else 0))
    w._mesh_auto = False
    qe = QDialog.exec
    def pick_cm(self):
        d_, grp, units = w._units_dlg; grp.button([n for n, _u in units].index("cm")).setChecked(True); return QDialog.Accepted
    QDialog.exec = pick_cm
    try:
        w.open_path(os.path.join(D, "wuerfel.obj")); pump(20)
    finally:
        QDialog.exec = qe
    check("Einheit waehlbar (cm -> 10 mm)", w.shape is not None and abs(w.shape.BoundingBox().xlen - 10.0) < 1e-3, w.shape.BoundingBox().xlen if w.shape is not None else None)
    made = []; ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: (made.append(self), self.show(), QDialog.Accepted)[2]
    try:
        from PySide6.QtGui import QImage, QColor
        im = QImage(400, 200, QImage.Format_RGB32); im.fill(QColor("#3c4860")); png = os.path.join(D, "bild.png"); im.save(png)
        w.open_path(png); pump(20); d = made[-1]
        check("Bild oeffnet als Zeichnung (ein Bild-Element, ohne Schriftfeld)", len(d.canvas.sheet.images) == 1 and P.DR.tb_mode(d.state) == "none", len(d.canvas.sheet.images)); d.reject()
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
        pdf = os.path.join(D, "zwei_seiten.pdf")
        with PdfPages(pdf) as pp:
            for k in range(2):
                fig = plt.figure(figsize=(11.69, 8.27)); fig.text(0.4, 0.5, "Seite %d" % (k + 1), fontsize=40); pp.savefig(fig); plt.close(fig)
        try:
            w.PDF_MODE = "bild"; w.open_path(pdf); pump(20); d = made[-1]; w.PDF_MODE = None
            check("PDF oeffnet: jede Seite ein Blatt A4 mit Bild", len(d.sheets) == 2 and d.sheets[0]["fmt"] == "A4" and len(d.canvas.sheet.images) == 1, (len(d.sheets), d.sheets[0].get("fmt")))
            d.grab().save(os.path.join(OUT, "22_pdf_als_zeichnung.png")); d.reject()
        except Exception as e_:
            check("PDF oeffnet (PDF-Leser im Ordner pylib)", False, repr(e_)[:200])
        d = w.new_drawing(run=False); d.show(); pump(); n0 = len(d.state["annos"]); d.insert_picture(png); pump()
        check("Bild / PDF einfuegen in eine Zeichnung", len(d.state["annos"]) == n0 + 1 and d.state["annos"][-1]["t"] == "img"); d.reject()
    finally:
        DRU.DrawingDialog.exec = ex
    import pacad_viewer as VW
    seen = []; vx = VW.FileViewer.exec; VW.FileViewer.exec = lambda self: (seen.append(self), 0)[1]
    try:
        tf = os.path.join(D, "WC_TEST.SIZ"); open(tf, "wb").write(b"192 | 1.0 | draw\r\n193 | 2.0 | skip\r\n")
        w.open_path(tf); pump(); v = seen[-1]
        v.edit.setPlainText(v.edit.toPlainText() + "194 | 3.0 | draw"); v.save()
        check("unbekannte Textdatei: Betrachter, aenderbar, gespeichert", b"194 | 3.0" in open(tf, "rb").read() and b"\r\n" in open(tf, "rb").read())
        bf = os.path.join(D, "BOOK.NET"); open(bf, "wb").write(b"\xff" * 300 + b"\x01\x00\x02")
        w.open_path(bf); pump(); v = seen[-1]
        check("Binaerdatei: nur anzeigen (Hex)", v.edit is None and v.tabs.count() >= 2)
        n_ = len(seen); xf = os.path.join(D, "programm.exe"); open(xf, "wb").write(b"MZ\x90\x00")
        w.open_path(xf); pump(); check("EXE wird nicht geoeffnet", len(seen) == n_)
    finally:
        VW.FileViewer.exec = vx
step("7.4.5 Fremdformate: 3DS, OBJ, ArchiCAD, CAD4U, Bild, PDF, alle uebrigen Dateien", t_745)
def t_746():
    from PySide6.QtGui import QWheelEvent, QKeyEvent
    from PySide6.QtCore import QEvent, QPointF, QPoint, Qt
    class QTest:
        @staticmethod
        def qWait(ms):
            t_end = time.time() + ms / 1000.0
            while time.time() < t_end:
                app.processEvents(); time.sleep(0.01)
    INV = P.INV; INV.install_ui_zoom(app, lambda m_: w.statusBar().showMessage(m_, 4000)); INV.ui_zoom(0); QTest.qWait(300)
    def wheel(tw, dy, mods):
        p_ = QPointF(tw.width() / 2, tw.height() / 2)
        QApplication.sendEvent(tw, QWheelEvent(p_, tw.mapToGlobal(p_), QPoint(0, 0), QPoint(0, dy), Qt.NoButton, mods, Qt.NoScrollPhase, False))
    def key(t, k, mods): QApplication.sendEvent(w.viewer.vtk, QKeyEvent(t, k, mods, "", False))
    pt0 = app.font().pointSizeF(); h0 = w.ribbon.height()
    wheel(w.viewer.vtk, 120, Qt.ControlModifier); QTest.qWait(300)
    check("Strg + Mausrad allein aendert die Oberflaeche nicht", abs(INV.ui_scale() - 1.0) < 1e-6, INV.ui_scale())
    key(QEvent.KeyPress, Qt.Key_Control, Qt.ControlModifier); key(QEvent.KeyPress, Qt.Key_Tab, Qt.ControlModifier)
    for i in range(3): wheel(w.viewer.vtk, 120, Qt.ControlModifier)
    QTest.qWait(400)
    check("Strg + Tab + Mausrad: Oberflaeche 130 %, Schrift und Menueband wachsen", abs(INV.ui_scale() - 1.3) < 1e-6 and app.font().pointSizeF() > pt0 * 1.25 and w.ribbon.height() > h0,
          (INV.ui_scale(), pt0, app.font().pointSizeF(), h0, w.ribbon.height()))
    w.grab().save(os.path.join(OUT, "23_oberflaeche_130.png"))
    for i in range(6): wheel(w, -120, Qt.ControlModifier)
    QTest.qWait(400); check("kleiner bis 70 %", abs(INV.ui_scale() - 0.7) < 1e-6, INV.ui_scale())
    key(QEvent.KeyRelease, Qt.Key_Tab, Qt.ControlModifier); key(QEvent.KeyRelease, Qt.Key_Control, Qt.NoModifier)
    wheel(w.viewer.vtk, 120, Qt.ControlModifier); QTest.qWait(300); check("nach Loslassen wirkt das Rad wieder normal", abs(INV.ui_scale() - 0.7) < 1e-6)
    INV.ui_zoom(0); QTest.qWait(400); check("100 % setzt zurueck", abs(INV.ui_scale() - 1.0) < 1e-6 and abs(app.font().pointSizeF() - pt0) < 0.05, app.font().pointSizeF())
step("7.4.6 Oberflaeche groesser / kleiner mit Strg + Tab + Mausrad", t_746)
def t_750():
    import cadquery as cq, json, math as _m
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QDialog, QInputDialog
    DRU = P.DRU; DR = P.DR; DX = DRU.DX; D = os.path.join(OUT, "zng750"); os.makedirs(D, exist_ok=True)
    # synthetic test part (no customer files): plate with rounded corners, chamfer, counterbore and a bolt circle
    pl = (cq.Workplane("XY").box(160, 100, 20).edges("|Z").fillet(10).faces(">Z").edges().chamfer(2)
          .faces(">Z").workplane().cboreHole(20, 30, 5).faces(">Z").workplane().polarArray(25, 0, 360, 6).hole(6.6))
    mp_ = os.path.join(D, "Testplatte.step"); cq.exporters.export(pl, mp_)
    d = w.new_drawing(run=False); d.resize(1500, 900); d.show(); pump(); c = d.canvas
    d.tb["projekt"].setText("Testprojekt 750") if "projekt" in d.tb else None
    made = d.insert_model(mp_, ["Vorderansicht", "Draufsicht", "Seitenansicht von links"], None); pump()
    check("Testplatte eingefuegt", made and len(c.sheet.views) == 3, len(c.sheet.views))
    mb = list(d.menu_btns)
    check("Menues nach Inventor: Mass, Beschriften, Symbole, Mittellinien, Skizze, Ansichten",
          all(k in mb for k in ("Maß", "Beschriften", "Symbole", "Mittellinien", "Skizze", "Ansichten", "DWG")) and
          all(k in d.acts for k in ("bdim", "cdim", "odim", "alen", "chamf", "hnote", "cmark", "cbis", "pcirc", "dtarget", "fid", "cater", "endfill", "sym", "gtab", "secview", "auxview")),
          [x.encode("ascii", "replace") for x in mb])
    vf = next(v["id"] for v in d.state["views"] if v["kind"] == "Vorderansicht")
    vt = next(v["id"] for v in d.state["views"] if v["kind"] == "Draufsicht")
    def VP(vid, x, y):
        v, s, g = c.sheet.views[vid]; return (v["ox"] + x * s, v["oy"] + y * s)
    def press(x, y):
        sp = c.p2s(x, y)
        c.mousePressEvent(QMouseEvent(QMouseEvent.MouseButtonPress, sp, c.mapToGlobal(sp.toPoint()), Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
        c.mouseReleaseEvent(QMouseEvent(QMouseEvent.MouseButtonRelease, sp, c.mapToGlobal(sp.toPoint()), Qt.LeftButton, Qt.NoButton, Qt.NoModifier))
        pump(2)
    def vclick(vid, x, y): press(*VP(vid, x, y))
    def tool(t): d.acts[t].trigger(); pump(); c.pick = []; c.pick_circle = None
    def new(t): return [a for a in d.state["annos"] if a["t"] == t]
    def txts(): return [t[2] for t in c.sheet.texts]
    _v, st_, gt = c.sheet.views[vt]; x0, y0, x1, y1 = gt.bbox
    # top view: bbox is the plate outline 160 x 100, centre 0/0
    check("Draufsicht 160 x 100", abs((x1 - x0) - 160) < 0.5 and abs((y1 - y0) - 100) < 0.5, (x1 - x0, y1 - y0))
    _v, sf, gf = c.sheet.views[vf]; fx0, fy0, fx1, fy1 = gf.bbox
    qe, gtx, git, gdb = QDialog.exec, QInputDialog.getText, QInputDialog.getItem, QInputDialog.getDouble
    shots = {"DimDialog": "31_massdialog.png", "StyleDialog": "32_massstil.png", "BalloonDialog": "33_posnr_dialog.png", "HoleNoteDialog": "34_bohrung.png",
             "TableDialog": "35_tabelle.png"}
    def snap_dlg(self):
        nm = shots.pop(type(self).__name__, None)
        if nm:
            self.adjustSize(); self.show(); pump(); self.grab().save(os.path.join(OUT, nm)); self.hide()
    def acc_all(self):
        snap_dlg(self); return QDialog.Accepted
    QDialog.exec = acc_all
    QInputDialog.getText = staticmethod(lambda *a, **k: (k.get("text", "A1") or "A1", True))
    QInputDialog.getItem = staticmethod(lambda *a, **k: (a[3][a[4] if len(a) > 4 else 0], True))
    QInputDialog.getDouble = staticmethod(lambda *a, **k: (a[3], True))
    try:
        # Basismass / Kettenmass / Koordinatenmass in the front view (corners: 160 wide, 20 high)
        tool("bdim"); vclick(vf, fx0, fy0); vclick(vf, fx0 + 2, fy1); vclick(vf, fx1, fy0); vclick(vf, (fx0 + fx1) / 2, fy0 - 15)
        b = new("bdim"); check("Basismass gesetzt", len(b) == 1 and len(b[0]["pts"]) == 2 and "160" in txts(), b[:1])
        tool("cdim"); vclick(vf, fx0, fy1 - 2); vclick(vf, fx0 + 2, fy1); vclick(vf, fx1, fy1 - 2); vclick(vf, (fx0 + fx1) / 2, fy1 + 15)
        b = new("cdim"); check("Kettenmass gesetzt (2 + 158)", len(b) == 1 and "158" in txts(), b[:1])
        tool("odim"); vclick(vf, fx0, fy0); vclick(vf, fx0, fy1 - 2); vclick(vf, fx0, fy1); vclick(vf, fx0 - 15, (fy0 + fy1) / 2)
        b = new("odim"); check("Koordinatenmass gesetzt (0, 18, 20)", len(b) == 1 and "18" in txts() and "0" in txts(), b[:1])
        # Bogenlaenge on a rounded corner of the top view
        tool("alen"); k = _m.cos(_m.radians(45)) * 10
        vclick(vt, x1 - 10 + k, y1 - 10 + k); vclick(vt, x1, y1 - 10); vclick(vt, x1 - 10, y1); vclick(vt, x1 + 10, y1 + 10)
        b = new("alen"); check("Bogenlaenge R10 (15,71)", len(b) == 1 and any("15,71" in t for t in txts()), [t.encode("ascii", "replace") for t in txts()][-4:])
        # Fase in the front view: chamfer 2 x 45 at the top right
        tool("chamf"); vclick(vf, fx1 - 2, fy1); vclick(vf, fx1, fy1 - 2); vclick(vf, fx1 + 12, fy1 + 10)
        b = new("chamf"); check("Fasenbemassung 2 x 45", len(b) == 1 and any("2 x 45" in t.replace("×", "x") for t in txts()), [t.encode("ascii", "replace") for t in txts()][-3:])
        # Bohrungsbeschriftung on one hole of the bolt circle: 6x, counterbore suggestion off (different centre)
        tool("hnote"); vclick(vt, 25 + 3.3, 0); vclick(vt, 60, 30)
        b = new("hnote"); check("Bohrungsbeschriftung 6x Durchmesser 6,6", len(b) == 1 and b[0]["cfg"]["kind"] == "Bohrung" and b[0]["cfg"]["n"] == 6 and abs(b[0]["cfg"]["d"] - 6.6) < 0.01, b[:1] and b[0].get("cfg"))
        tool("hnote"); vclick(vt, 10, 0); vclick(vt, -40, 40)
        b = new("hnote"); check("Senkung erkannt (Ansenkung 30 an 20)", len(b) == 2 and abs(float(b[1]["cfg"].get("cb_d") or 0) - 30) < 0.01, b[1].get("cfg") if len(b) > 1 else None)
        # Mittelpunktmarkierung, Lochkreis, automatische Mittellinien
        tool("cmark"); vclick(vt, 15, 0)
        check("Mittelpunktmarkierung", len(new("cmark")) == 1)
        tool("pcirc"); vclick(vt, 0, 0); vclick(vt, 25 + 3.3, 0)
        b = new("pcirc"); check("Lochkreis mit 6 Bohrungen", len(b) == 1 and len(b[0]["holes"]) == 6 and abs(b[0]["R"] - 25) < 0.01, b[:1])
        n0 = len(new("cmark")); c.sel = ("view", vt); d.auto_centerlines(); pump()
        check("Automatische Mittellinien an allen Kreismitten", len(new("cmark")) >= n0 + 6, len(new("cmark")))
        # Symmetrielinie in the front view
        tool("cbis"); vclick(vf, fx0, fy0); vclick(vf, fx0 + 2, fy1); vclick(vf, fx1, fy0); vclick(vf, fx1 - 2, fy1)
        check("Symmetrielinie", len(new("cbis")) == 1)
        # Schweissraupe, Nahtende, Bezugsstelle, Kennzeichnung
        tool("cater"); vclick(vf, fx0, fy0); vclick(vf, fx1, fy0); check("Schweissraupe", len(new("cater")) == 1)
        tool("endfill"); vclick(vf, fx0, fy0); vclick(vf, fx0 + 2, fy1); vclick(vf, fx0, fy1 - 2); check("Nahtende", len(new("endfill")) == 1)
        tool("dtarget"); vclick(vf, -60, fy0); vclick(vf, -50, fy0 - 12); check("Bezugsstelle A1", len(new("dtarget")) == 1 and "A1" in txts())
        tool("fid"); vclick(vf, -30, fy1); vclick(vf, -40, fy1 + 20); check("Kennzeichnung", len(new("fid")) == 1)
        # Symbol, allgemeine Tabelle
        d.pick_symbol = lambda a=None: (DX.symbol_names()[0], 1.0, 0.0); DX.make_default_symbols()
        tool("sym"); press(60, 60); check("Symbol aus der Bibliothek", len(new("sym")) == 1 and len(DX.symbol_names()) >= 4, DX.symbol_names())
        tool("gtab"); press(40, 120); g_ = new("gtab"); check("allgemeine Tabelle", len(g_) == 1)
        # Schnittansicht B-B from a line through the top view, Hilfsansicht from the chamfer edge
        tool("secview"); vclick(vt, x0 - 10, 0); vclick(vt, x1 + 10, 0); press(300, 120); pump();
        sv = [v for v in d.state["views"] if v["kind"] == DX.SECTION2]
        hatch = sv and len([f for f in c.sheet.lines if f[2] == ("view", sv[0]["id"])]) > 10
        check("Schnittansicht aus Schnittlinie", len(sv) == 1 and hatch and any("B-B" in t or "A-A" in t for t in txts()), [t.encode("ascii", "replace") for t in txts() if "-" in t][:4])
        tool("auxview"); vclick(vf, fx1 - 2, fy1); vclick(vf, fx1, fy1 - 2); press(340, 175); pump()
        av = [v for v in d.state["views"] if v.get("label") == "Hilfsansicht"]
        check("Hilfsansicht senkrecht zur Fase", len(av) == 1 and av[0]["id"] in c.sheet.views, len(av))
        tool("select")
        # Masstoleranz per Bemassungsdialog: Passung H7 on the Basismass
        i = d.state["annos"].index(new("bdim")[0])
        def acc_dim(self):
            if isinstance(self, DRU.DimDialog):
                self.tolk.setCurrentIndex(self.tolk.findData("fit")); self.fit.setCurrentText("H7"); snap_dlg(self)
            return QDialog.Accepted
        QDialog.exec = acc_dim; d.edit_anno(i); pump(); QDialog.exec = acc_all
        check("Passung H7 am Mass", any("H7" in t for t in txts()), d.state["annos"][i].get("tol"))
        # Massstil: Punkt als Massbegrenzung, 2 Nachkommastellen
        def acc_st(self):
            if isinstance(self, DRU.StyleDialog):
                self.arrow.setCurrentIndex(self.arrow.findData("punkt")); self.prec.setCurrentIndex(3); snap_dlg(self)
            return QDialog.Accepted
        QDialog.exec = acc_st; d.style_dialog(); pump(); QDialog.exec = acc_all
        check("Massstil gespeichert, 160,00", d.state.get("dimstyle", {}).get("arrow") == "punkt" and any(t.startswith("160,00") for t in txts()), d.state.get("dimstyle"))
        # Anordnen
        d.arrange_dims(); pump(); check("Anordnen ohne Fehler", True)
        # Positionsnummern: two balloons, shape, renumber, align
        d.state["annos"] += [{"t": "balloon", "v": vf, "p": [fx1 - 5, fy1 - 5], "pos": [fx1 + 20, fy1 + 30], "n": "3"},
                             {"t": "balloon", "v": vf, "p": [fx0 + 5, fy0 + 5], "pos": [fx0 - 20, fy1 + 20], "n": "7"}]
        d.rebuild(); pump(); ib = len(d.state["annos"]) - 1
        def acc_b(self):
            if isinstance(self, DRU.BalloonDialog):
                self.shape.setCurrentIndex(self.shape.findData("sechseck")); snap_dlg(self)
            return QDialog.Accepted
        QDialog.exec = acc_b; d.edit_anno(ib); pump(); QDialog.exec = acc_all
        check("Positionsnummer Sechseck", d.state["annos"][ib].get("shape") == "sechseck", d.state["annos"][ib])
        d.renumber_balloons(); pump(); ns = sorted(a["n"] for a in new("balloon"))
        check("neu nummeriert 1, 2", ns == ["1", "2"] and d.state.get("pos_map"), (ns, d.state.get("pos_map")))
        c.sel = ("view", vf); d.align_balloons("Waagerecht (gleiche Höhe)"); pump(); bb = new("balloon")
        check("Positionsnummern waagerecht ausgerichtet", abs(bb[0]["pos"][1] - bb[1]["pos"][1]) < 1e-6)
        # Skizze auf dem Blatt (with constraints): the sketch editor is replaced by a quick stand-in that draws a rectangle
        import pacad_sketch as SK, pacad_sketch_ui as SKU
        nref = {}
        class FakeSk:
            def __init__(self, parent, sk, host, title=""):
                self.canvas = type("C", (), {})(); self.canvas.d = sk; nref["ref"] = sum(1 for e in sk["ents"] if e.get("ref"))
                s_ = SK.Sk(sk); a_ = s_.add_point(20, 20); b_ = s_.add_point(80, 20); c_ = s_.add_point(80, 50)
                s_.add_line(a_, b_); s_.add_line(b_, c_); s_.add_cons("perp", e=[sk["ents"][-2]["id"], sk["ents"][-1]["id"]])
            def exec(self): return QDialog.Accepted
        sd = SKU.SketchDialog; SKU.SketchDialog = FakeSk
        try:
            d.sketch_new(); pump()
        finally:
            SKU.SketchDialog = sd
        sk = new("sk"); n_sk = len([l for l in c.sheet.lines if l[2] and l[2][0] == "anno" and d.state["annos"][l[2][1]]["t"] == "sk"])
        check("Skizze auf dem Blatt mit Ansichtskanten als Bezug", len(sk) == 1 and nref.get("ref", 0) > 10 and n_sk >= 2, (len(sk), nref, n_sk))
        isk = d.state["annos"].index(sk[0]); d.save_symbol_from(isk)
        check("Skizze als Symbol gespeichert", "A1" in DX.symbol_names() or len(DX.symbol_names()) >= 6, DX.symbol_names())
        # Verschieben eines Symbols
        isy = d.state["annos"].index(new("sym")[0]); bk = json.loads(json.dumps(d.state)); x_ = d.state["annos"][isy]["x"]
        c.move_owner(("anno", isy), bk, 10, 5); check("Symbol verschoben", abs(d.state["annos"][isy]["x"] - x_ - 10) < 1e-9)
        im = d.state["annos"].index(new("cmark")[0]); bk = json.loads(json.dumps(d.state)); c.move_owner(("anno", im), bk, 10, 5)
        check("Mittelpunktmarkierung bleibt an der Geometrie", d.state["annos"][im] == bk["annos"][im])
    finally:
        QDialog.exec, QInputDialog.getText, QInputDialog.getItem, QInputDialog.getDouble = qe, gtx, git, gdb
    # Projekt im Schriftfeld
    d.rebuild(); pump()
    check("Projekt im Schriftfeld", any("Testprojekt 750" in t for t in txts()), [t.encode("ascii", "replace") for t in txts() if "rojekt" in t])
    c.fit(); pump(); d.grab().save(os.path.join(OUT, "30_zeichnung_inventor.png"))
    ok = True
    for ext in ("pdf", "dxf"):
        q = os.path.join(D, "z750." + ext); getattr(DR, "export_" + ext)(c.sheet, q); ok = ok and os.path.getsize(q) > 5000
    pth = d.save_zng(path=os.path.join(D, "Z-0750.pacadzng"))
    check("PDF / DXF / gespeichert", ok and pth and os.path.getsize(pth) > 1000)
    d.reject(); pump(); zd = DRU.DrawingDoc.load(pth); d2 = DRU.DrawingDialog(w, None, zd, None, P.num, w.dsettings(), []); d2.show(); pump()
    kinds = {a["t"] for a in d2.state["annos"]}
    check("wieder geoeffnet mit allen neuen Elementen", {"bdim", "cdim", "odim", "alen", "chamf", "hnote", "cmark", "pcirc", "cbis", "cater", "endfill", "dtarget", "fid", "sym", "gtab", "sk"} <= kinds
          and len(d2.canvas.sheet.views) == 5, (sorted(kinds), len(d2.canvas.sheet.views)))
    d2.reject(); pump()
step("7.5.0 Zeichnung wie Inventor", t_750)
def t_760():
    from PySide6.QtCore import Qt, QPointF, QRectF, QMarginsF
    from PySide6.QtGui import QPdfWriter, QPainter, QPen, QBrush, QColor, QFont, QPageSize, QPageLayout, QPolygonF
    from PySide6.QtWidgets import QDialog
    import pacad_pdfvec as PV
    DRU = P.DRU; DR = P.DR; D = os.path.join(OUT, "pdf760"); os.makedirs(D, exist_ok=True)
    # synthetic test drawing (no customer files): A3 landscape, frame, lines, hole d20, arc R20, dashed, dash-dot, texts, arrow
    pdf = os.path.join(D, "Testzeichnung.pdf")
    wr = QPdfWriter(pdf); wr.setResolution(1200)
    wr.setPageLayout(QPageLayout(QPageSize(QPageSize.A3), QPageLayout.Landscape, QMarginsF(0, 0, 0, 0), QPageLayout.Millimeter))
    pa = QPainter(wr); k = 1200 / 25.4; H = 297.0
    Q = lambda x, y: QPointF(x * k, (H - y) * k)
    def pen(wmm, style=Qt.SolidLine):
        p_ = QPen(QColor("black")); p_.setWidthF(wmm * k); p_.setStyle(style); return p_
    pa.setPen(pen(0.7)); pa.drawRect(QRectF(Q(20, 287), Q(410, 10)))
    pa.setPen(pen(0.5)); pa.drawLine(Q(50, 250), Q(210, 250))
    pa.drawEllipse(Q(130, 150), 10 * k, 10 * k)
    pa.drawArc(QRectF(Q(60, 120), Q(100, 80)), 0, 90 * 16)
    pa.setPen(pen(0.25, Qt.DashLine)); pa.drawLine(Q(50, 60), Q(210, 60))
    pa.setPen(pen(0.25, Qt.DashDotLine)); pa.drawLine(Q(130, 130), Q(130, 170))
    pa.setPen(pen(0.25)); f = QFont("Arial"); f.setPointSizeF(10); pa.setFont(f)
    pa.drawText(Q(300, 20), "Maßstab"); pa.drawText(Q(330, 20), "1:5")
    pa.setPen(Qt.NoPen); pa.setBrush(QBrush(QColor("black")))
    pa.drawPolygon(QPolygonF([Q(100, 200), Q(105, 202), Q(105, 198)]))
    pa.end()
    Pp = PV.read_page(pdf, 0)
    kinds = {l_[1] for l_ in Pp.lines}
    check("PDF-Vektoren gelesen: Kreis R10, Bogen R20, Linienarten, Flaeche, Text, Massstab 1:5",
          any(abs(c[2] - 10) < 0.05 and abs(c[0] - 130) < 0.1 and abs(c[1] - 150) < 0.1 for c in Pp.circles) and any(abs(a[2] - 20) < 0.05 for a in Pp.arcs)
          and {"thick", "hidden", "center"} <= kinds and len(Pp.fills) >= 1 and any(t[2] == "1:5" for t in Pp.texts) and Pp.scale == (1, 5)
          and abs(Pp.w - 420) < 0.5 and abs(Pp.h - 297) < 0.5,
          (Pp.circles, [a[2] for a in Pp.arcs], kinds, len(Pp.fills), [t[2] for t in Pp.texts], Pp.scale, Pp.w, Pp.h))
    made = []; ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: (made.append(self), self.show(), QDialog.Accepted)[2]
    try:
        w.PDF_MODE = "zeichnung"; w.open_path(pdf); pump(20); d = made[-1]; c = d.canvas
        an = d.state["annos"]; geo = [a for a in an if a["t"] == "geo"]
        check("PDF als Zeichnung: Einzelelemente, A3, eigenes Schriftfeld, Massstab 1:5",
              len(an) >= 9 and d.state["fmt"] == "A3" and P.DR.tb_mode(d.state) == "none" and DR.scale_of(d.state) == 0.2
              and any(a["g"] == "circ" for a in geo) and any(a["g"] == "arc" for a in geo), (len(an), d.state.get("fmt"), DR.scale_of(d.state), [a.get("g") for a in geo]))
        # measure the hole: true diameter 20 mm on paper x 5 = 100 mm
        d.acts["measure"].trigger(); pump()
        cc = next(a for a in d.state['annos'] if a['t'] == 'geo' and a['g'] == 'circ'); c._measure_click(c.p2s(cc['c'][0] + 7.0711 * cc['r'] / 10, cc['c'][1] + 7.0711 * cc['r'] / 10)); pump()
        txt = " ".join(c._meas.lines()) if hasattr(c, "_meas") else ""
        check("Messen an der PDF-Zeichnung in wahrer Groesse (Bohrung 100 mm bei 1:5)", "100" in txt, txt[:300].encode("ascii", "replace"))
        # change: diameter by double click, move a line, delete
        ic = an.index(next(a for a in geo if a["g"] == "circ"))
        from PySide6.QtWidgets import QInputDialog
        gi, gd = QInputDialog.getItem, QInputDialog.getDouble
        QInputDialog.getItem = staticmethod(lambda *a_, **k_: (a_[3][0], True)); QInputDialog.getDouble = staticmethod(lambda *a_, **k_: (60.0, True))
        try:
            d.edit_anno(ic); pump()
        finally:
            QInputDialog.getItem, QInputDialog.getDouble = gi, gd
        check("Kreis aendern: Durchmesser 60 mm (wahre Groesse)", abs(d.state["annos"][ic]["r"] - 6.0) < 1e-6, d.state["annos"][ic]["r"])
        il = next(i for i, a in enumerate(d.state["annos"]) if a["t"] == "line")
        import json as _j
        bk = _j.loads(_j.dumps(d.state)); p0 = list(d.state["annos"][il]["p1"]); c.move_owner(("anno", il), bk, 5.0, 0.0)
        check("Linie verschieben", abs(d.state["annos"][il]["p1"][0] - p0[0] - 5.0) < 1e-6)
        n0 = len(d.state["annos"]); c.sel = ("anno", il); d.delete(("anno", il)); pump()
        check("Element loeschen", len(d.state["annos"]) == n0 - 1, (n0, len(d.state["annos"])))
        d.select_tool(); c.fit(); pump(); d.grab().save(os.path.join(OUT, "31_pdf_als_zeichnung.png"))
        q = os.path.join(D, "zurueck.pdf"); DR.export_pdf(c.sheet, q)
        check("wieder als PDF ausgeben", os.path.getsize(q) > 3000)
        d.reject(); pump()
        # insert into an existing drawing from the menu
        d = w.new_drawing(run=False); d.show(); pump(); n0 = len(d.state["annos"])
        from PySide6.QtWidgets import QFileDialog
        gof = QFileDialog.getOpenFileName; QFileDialog.getOpenFileName = staticmethod(lambda *a_, **k_: (pdf, ""))
        try:
            d.insert_pdf_vector(); pump()
        finally:
            QFileDialog.getOpenFileName = gof
        check("PDF-Zeichnung in eine vorhandene Zeichnung einfuegen", len(d.state["annos"]) >= n0 + 9 and P.DR.tb_mode(d.state) != "none", len(d.state["annos"]))
        d.reject(); pump()
        # as a sketch in true size
        w.PDF_MODE = "skizze"
        gt = QInputDialog.getText; QInputDialog.getText = staticmethod(lambda *a_, **k_: (k_.get("text", "1:5"), True))
        try:
            w.open_path(pdf); pump(10)
        finally:
            QInputDialog.getText = gt
        sk = w.doc.features[0]["sketch"] if w.doc and w.doc.features else None
        ents = (sk or {}).get("ents", []); rs = sorted(e.get("r", 0) for e in ents if e.get("t") == "circle")
        check("PDF als Skizze in wahrer Groesse (Kreis R50, Bogen, Linien)", sk is not None and any(abs(r - 50) < 0.3 for r in rs)
              and any(e.get("t") == "arc" for e in ents) and sum(1 for e in ents if e.get("t") == "line") >= 6, (rs[:10], len(ents)))
        # a picture still works
        w.PDF_MODE = "bild"; w.open_path(pdf); pump(20); d = made[-1]
        check("PDF als Bild wie bisher", len(d.canvas.sheet.images) == 1); d.reject()
    finally:
        DRU.DrawingDialog.exec = ex; w.PDF_MODE = None
    # ---- plans of PA Schematic (synthetic plan, no customer files)
    import pacad_schematic as SCH, json as _js
    plan = {"app": "PA Schematic", "version": "4.16.0", "project": {"title": "Testraum", "number": "T-001", "format": "A3", "author": "T. Pfeiffer"},
            "sheets": [{"name": "Blatt 1", "devices": [
                {"id": "d1", "name": "Mischpult", "mfr": "Test", "model": "M1", "x": 0, "y": 0,
                 "ports": [{"id": "o1", "name": "Out 1", "side": "R", "sig": "Audio"}, {"id": "o2", "name": "Out 2", "side": "R", "sig": "Audio"}]},
                {"id": "d2", "name": "Endstufe", "mfr": "Test", "model": "E2", "x": 400, "y": 60,
                 "ports": [{"id": "i1", "name": "In A", "side": "L", "sig": "Audio"}, {"id": "i2", "name": "In B", "side": "L", "sig": "Audio"}]}],
                "wires": [{"a": ["d1", "o1"], "b": ["d2", "i1"], "sig": "Audio", "nr": "K001"}],
                "rooms": [{"name": "Technik", "x": -40, "y": -60, "w": 640, "h": 260}], "texts": [{"text": "Hinweis", "x": 0, "y": 160}]}]}
    pp = os.path.join(D, "Testplan.paschem"); _js.dump(plan, open(pp, "w", encoding="utf-8"))
    ej = {"version": 44, "name": "Easy", "nodes": [
        {"id": "device-n1", "type": "device", "position": {"x": 0, "y": 0}, "data": {"label": "Kamera", "deviceType": "camera", "ports": [
            {"id": "h1", "label": "HDMI Out", "signalType": "hdmi", "direction": "output", "connectorType": "hdmi"}]}},
        {"id": "device-n2", "type": "device", "position": {"x": 300, "y": 0}, "data": {"label": "Display", "deviceType": "display", "ports": [
            {"id": "h2", "label": "HDMI In", "signalType": "hdmi", "direction": "input", "connectorType": "hdmi"}]}}],
          "edges": [{"id": "e1", "source": "device-n1", "sourceHandle": "h1", "target": "device-n2", "targetHandle": "h2", "data": {"signalType": "hdmi"}}]}
    ep = os.path.join(D, "Easy.json"); _js.dump(ej, open(ep, "w", encoding="utf-8"))
    made = []; ex = DRU.DrawingDialog.exec; DRU.DrawingDialog.exec = lambda self: (made.append(self), self.show(), QDialog.Accepted)[2]
    try:
        w.open_path(pp); pump(20); d = made[-1]
        tx = [t[2] for t in d.canvas.sheet.texts]
        check("Plan aus PA Schematic als Zeichnung (Geraete, Anschluesse, Leitung, Raum, Text)",
              all(any(s_ in t for t in tx) for s_ in ("Mischpult", "Endstufe", "Out 1", "In A", "Technik", "Hinweis")) and len(d.state["annos"]) > 20,
              ([t.encode("ascii", "replace") for t in tx][:20], len(d.state["annos"])))
        d.grab().save(os.path.join(OUT, "32_schematic_als_zeichnung.png")); d.reject()
        w.open_path(ep); pump(20); d = made[-1]
        tx = [t[2] for t in d.canvas.sheet.texts]
        check("EasySchematic-JSON als Zeichnung", any("Kamera" in t for t in tx) and any("Display" in t for t in tx), [t.encode("ascii", "replace") for t in tx][:12]); d.reject()
        d = w.new_drawing(run=False); d.show(); pump(); n0 = len(d.state["annos"])
        from PySide6.QtWidgets import QFileDialog
        gof = QFileDialog.getOpenFileName; QFileDialog.getOpenFileName = staticmethod(lambda *a_, **k_: (pp, ""))
        try:
            d.insert_schematic(); pump()
        finally:
            QFileDialog.getOpenFileName = gof
        check("Plan aus PA Schematic in eine Zeichnung einfuegen", len(d.state["annos"]) > n0 + 20, len(d.state["annos"])); d.reject()
    finally:
        DRU.DrawingDialog.exec = ex
step("7.6.0 PDF-Zeichnungen und Plaene aus PA Schematic", t_760)
print("\nERGEBNIS:", "ALLES IN ORDNUNG" if not BAD else "FEHLER: %s" % BAD, "| Meldungen:", msgs[-3:], flush=True)
os._exit(0)
