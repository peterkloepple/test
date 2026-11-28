# ===========================================================================
#  mock_pc.py - PA CAD iOS - Nachbau des Programms am PC fuer den Test im Simulator
#  Autor: T. Pfeiffer
#  Liefert die Seite der Handy-App und feste Beispieldaten (tests/mock), wie sie
#  PA CAD im WLAN bereitstellt (Bauteil Wandkonsole). Aenderungen werden nur bestaetigt.
# ===========================================================================
import http.server, os, sys, urllib.parse

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock")
KEY = "testkey123"
FILES = {"/": ("index.html", "text/html; charset=utf-8"), "/api/state": ("state.json", "application/json"),
         "/api/mesh": ("mesh.json", "application/json"), "/drawing.png": ("drawing.png", "image/png"),
         "/drawing.pdf": ("drawing.pdf", "application/pdf")}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def out(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        k = urllib.parse.parse_qs(u.query).get("k", [""])[0]
        if k != KEY:
            return self.out(403, "<h3>PA CAD: Zugriff nur mit dem Link/QR-Code aus dem Programm.</h3>".encode("utf-8"), "text/html; charset=utf-8")
        if u.path in FILES:
            name, ctype = FILES[u.path]
            return self.out(200, open(os.path.join(D, name), "rb").read(), ctype)
        self.out(404, b'{"error": "nicht im Nachbau"}', "application/json")

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            self.rfile.read(n)
        self.out(200, b'{"ok": true}', "application/json")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
