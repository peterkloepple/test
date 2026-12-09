# Nachgebildeter IPP-Drucker (Get-Printer-Attributes, Print-Job) fuer Tests
import http.server, socketserver, struct, sys, os, json
LOG = []
def A(tag, name, val):
    if isinstance(val, str): val = val.encode()
    n = name.encode(); return bytes([tag]) + struct.pack(">H", len(n)) + n + struct.pack(">H", len(val)) + val
def I(tag, name, v): return A(tag, name, struct.pack(">i", v))
def multi(tag, name, vals, enc=None):
    out = b""
    for k, v in enumerate(vals):
        out += (I(tag, name if k == 0 else "", v) if enc == "int" else A(tag, name if k == 0 else "", v))
    return out
def printer_attrs():
    b = b"\x04"
    b += A(0x41, "printer-make-and-model", "EPSON WF-7830 Series") + A(0x42, "printer-name", "EPSON-WF7830")
    b += multi(0x49, "document-format-supported", ["application/octet-stream", "image/jpeg", "application/pdf", "image/pwg-raster", "image/urf"])
    b += multi(0x44, "media-supported", ["iso_a4_210x297mm", "iso_a5_148x210mm", "iso_a6_105x148mm", "na_letter_8.5x11in", "na_legal_8.5x14in", "na_index-4x6_4x6in", "na_5x7_5x7in", "iso_dl_110x220mm", "iso_a3_297x420mm"])
    b += A(0x44, "media-default", "iso_a4_210x297mm")
    b += multi(0x44, "media-source-supported", ["auto", "main", "alternate", "by-pass-tray"])
    b += multi(0x44, "media-type-supported", ["stationery", "photographic-glossy", "photographic-matte", "photographic-semi-gloss", "envelope", "stationery-heavyweight"])
    b += multi(0x44, "sides-supported", ["one-sided", "two-sided-long-edge", "two-sided-short-edge"]) + A(0x44, "sides-default", "one-sided")
    b += multi(0x44, "print-color-mode-supported", ["auto", "color", "monochrome"]) + A(0x44, "print-color-mode-default", "color")
    b += multi(0x23, "print-quality-supported", [3, 4, 5], "int") + I(0x23, "print-quality-default", 4)
    b += multi(0x23, "orientation-requested-supported", [3, 4, 5, 6], "int")
    b += multi(0x44, "print-scaling-supported", ["auto", "auto-fit", "fill", "fit", "none"]) + A(0x44, "print-scaling-default", "auto")
    b += A(0x44, "output-bin-supported", "face-up")
    b += A(0x32, "printer-resolution-supported", struct.pack(">iib", 360, 360, 3)) + A(0x32, "", struct.pack(">iib", 720, 720, 3)) + A(0x32, "", struct.pack(">iib", 4800, 1200, 3))
    b += A(0x33, "copies-supported", struct.pack(">ii", 1, 99)) + I(0x21, "copies-default", 1)
    # Sammlung (muss uebersprungen werden)
    b += A(0x34, "media-col-default", b"") + A(0x4A, "", "media-source") + A(0x44, "", "main") + A(0x37, "", b"")
    return b
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); d = self.rfile.read(n)
        op = struct.unpack(">H", d[2:4])[0]; rid = d[4:8]
        resp = struct.pack(">BBH", 2, 0, 0) + rid + b"\x01" + A(0x47, "attributes-charset", "utf-8") + A(0x48, "attributes-natural-language", "de")
        if op == 0x000B:
            resp += printer_attrs()
        elif op == 0x0002:
            end = d.find(b"\x03", 8)
            # Dokument nach dem end-of-attributes: grob trennen
            i = d.rfind(b"\x03%PDF") if b"%PDF" in d else -1
            LOG.append({"attrs": d[:i if i > 0 else 2000].hex(), "doc": len(d) - (i + 1 if i > 0 else 0)})
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_print.bin"), "wb").write(d)
            resp += b"\x02" + I(0x21, "job-id", 42) + A(0x44, "job-state-reasons", "none")
        resp += b"\x03"
        self.send_response(200); self.send_header("Content-Type", "application/ipp"); self.send_header("Content-Length", str(len(resp))); self.end_headers(); self.wfile.write(resp)
class S(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True; allow_reuse_address = True
if __name__ == "__main__":
    S(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 631), H).serve_forever()
