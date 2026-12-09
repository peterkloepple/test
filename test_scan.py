# Windows-Test v1.18.0: Scannen (eSCL) und Scan-Einstellungen (Web Config) gegen einen nachgebildeten Drucker
import sys, os, importlib.util, threading, time, json, tempfile
dst, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import fake_printer, fake_ipp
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
# v1.19.0: Druck-Einstellungen (IPP) und PIN
ipp = fake_ipp.S(("127.0.0.1", 631), fake_ipp.H)
threading.Thread(target=ipp.serve_forever, daemon=True).start()
pc, msg = m.ep_print_caps("127.0.0.1")
C("Druck-Faehigkeiten (IPP)", pc is not None and pc["copies_max"] == 99 and "application/pdf" in pc["formats"], msg)
o = dict(m.EP_PR_DEFAULT_OPTS); o.update(source="by-pass-tray", type="photographic-glossy", media="iso_a4_210x297mm", sides="two-sided-long-edge", copies="2")
r = m.ep_ipp_op_auto("127.0.0.1", "Print-Job", extra=m.ep_print_job_attrs(o, pc), document=m.ep_test_pdf(["Testseite", "Windows"]), doc_format="application/pdf", job_name="Test")
d = open(os.path.join(here, "last_print.bin"), "rb").read()
C("Testseite mit Einstellungen gedruckt", r["ok"] and all(k in d for k in (b"media-col", b"by-pass-tray", b"two-sided-long-edge", b"%PDF")), r["msg"])
r = m.ep_wc_login("http://127.0.0.1:8080", "geheim")
pages, n = m.ep_wc_find_pages(r["session"], "http://127.0.0.1:8080", words=m.EP_WC_PRINT_WORDS, start=r["login_page"])
C("Druck-Seiten in der Web Config", [t for u, t in pages] == ["Paper Source Settings", "Power Save"], pages)
m._base_dir = lambda: dst
C("PIN aus dem Setup als Hash", m.pin_is_set() and not os.path.exists(os.path.join(dst, "geraete_pin_neu.txt")) and "246810" not in open(os.path.join(dst, "geraete_pin.json")).read())
C("PIN richtig", m.pin_check("246810")[0])
C("PIN falsch abgewiesen", not m.pin_check("123456")[0])
# v1.20.0: iPhone-App
pk = m.ios_package(); C("iPhone-App im Programm", pk is not None and pk["version"] == "1.5.0", pk and (pk["version"], pk["build"]))
ok, msg = m.ios_fetch_github(); C("iPhone-App von GitHub holen", ok, msg)
open(os.path.join(out, "scan_test.txt"), "w").write("\n".join(res))
print("\n".join(res))
sys.exit(1 if any(x.startswith("FAIL") for x in res) else 0)
