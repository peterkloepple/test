# Windows-Test v1.18.0: Scannen (eSCL) und Scan-Einstellungen (Web Config) gegen einen nachgebildeten Drucker
import sys, os, importlib.util, threading, time, json, tempfile
dst, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fake_printer
srv = fake_printer.S(("127.0.0.1", 8080), fake_printer.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
sys.argv = [os.path.join(dst, "StudioControlApp_Start.py")]
spec = importlib.util.spec_from_file_location("sca", os.path.join(dst, "StudioControlApp_core.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
res = []
def C(n, ok, info=""):
    res.append(("ok   " if ok else "FAIL ") + n + ("  " + str(info)[:220] if info else ""))
c = m.EsclClient("127.0.0.1:8080", timeout=5)
caps = c.caps()
C("Scanner-Faehigkeiten lesen", caps["model"] == "EPSON WF-7830 Series" and len(caps["sources"]) == 3,
  "%s, Quellen %s, Regler %s" % (caps["model"], list(caps["sources"]), list(caps["adjust"])))
C("Scannerstatus", c.status()["state"] == "Idle")
o = dict(m.ESCL_DEFAULT_OPTS); o.update(source="FeederDuplex", res="600x600", color="Grayscale8", blank_remove=True)
xml, src, fmt = m.escl_settings_xml(o, caps)
d = tempfile.mkdtemp()
files = c.scan(xml, d, "Test", ".pdf")
C("Scan vom Einzug (3 Seiten)", len(files) == 3, files)
C("Einstellungen im Auftrag", all(k in open(os.path.join(here, "last_scan.xml")).read() for k in
  ("<pwg:InputSource>Feeder", "<scan:Duplex>true", "<scan:XResolution>600", "Grayscale8", "BlankPageDetectionAndRemoval")))
ok = m.escl_merge_pdf(files, os.path.join(d, "Test_ganz.pdf"))
from pypdf import PdfReader
C("drei Seiten zu einer PDF (pypdf)", ok and len(PdfReader(os.path.join(d, "Test_ganz.pdf")).pages) == 3)
o.update(source="Platen", format="image/jpeg", res="1200x1200")
xml, src, fmt = m.escl_settings_xml(o, caps)
f2 = c.scan(xml, d, "Foto", ".jpg", single=True)
C("Scan vom Vorlagenglas (1 Seite)", len(f2) == 1, f2)
r = m.ep_wc_login("http://127.0.0.1:8080", "geheim")
C("Web Config Admin-Anmeldung", r["ok"], r["msg"])
pages, n = m.ep_wc_find_pages(r["session"], "http://127.0.0.1:8080", start=r["login_page"])
C("Scan-Seiten gefunden", len(pages) == 2, pages)
html = r["session"].get(pages[0][0]).text
form = m.ep_wc_edit_forms(html)[0]
rr = m.ep_wc_submit(r["session"], pages[0][0], form, {("sel", "WSD"): "0", ("txt", "DEVNAME"): "STUDIO-SCAN"})
C("Einstellung geschrieben", fake_printer.STATE["wsd"] == "0" and fake_printer.STATE["name"] == "STUDIO-SCAN", fake_printer.STATE)
C("Scan-Ordner", m.escl_scan_dir().endswith(os.path.join("Studio Control App", "Scans")), m.escl_scan_dir())
open(os.path.join(out, "scan_test.txt"), "w").write("\n".join(res))
print("\n".join(res))
sys.exit(1 if any(x.startswith("FAIL") for x in res) else 0)
