# Fake-Drucker: eSCL + Web Config (Login, Scan-Seiten) fuer Tests
import http.server, socketserver, sys, os, re, urllib.parse, threading
CAPS=open(os.path.join(os.path.dirname(__file__),'caps.xml'),'rb').read()
JOBS={}; LOG=[]
def _pdf():
    import io
    from pypdf import PdfWriter
    w=PdfWriter(); w.add_blank_page(595,842); b=io.BytesIO(); w.write(b); return b.getvalue()
PDF=_pdf()
STATE={"wsd":"1","name":"EPSON-WF7830","dcp":"on"}
PDF_OLD=b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body=b"",ct="text/html",hdr=None):
        self.send_response(code); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(body)))
        for k,v in (hdr or {}).items(): self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
    def logged(self): return "sid=ok" in (self.headers.get("Cookie") or "")
    def do_GET(self):
        p=self.path
        if p=="/eSCL/ScannerCapabilities": return self.send(200,CAPS,"text/xml")
        if p=="/eSCL/ScannerStatus": return self.send(200,b'<?xml version="1.0"?><scan:ScannerStatus xmlns:pwg="http://www.pwg.org/schemas/2010/12/sm" xmlns:scan="http://schemas.hp.com/imaging/escl/2011/05/03"><pwg:Version>2.63</pwg:Version><pwg:State>Idle</pwg:State><scan:AdfState>ScannerAdfLoaded</scan:AdfState></scan:ScannerStatus>',"text/xml")
        m=re.match(r"/eSCL/ScanJobs/(\w+)/NextDocument",p)
        if m:
            j=JOBS.get(m.group(1))
            if not j or j["left"]<=0: return self.send(404)
            j["left"]-=1
            return self.send(200,PDF if "pdf" in j["xml"] else b"\xff\xd8\xff\xe0JPEGDATA\xff\xd9","application/pdf")
        if p in ("/","/PRESENTATION/HTML/TOP/INDEX.HTML"):
            return self.send(200,b'<html><head><meta http-equiv="refresh" content="0;url=/PRESENTATION/ADVANCED/PASSWORD/TOP"></head></html>')
        if p=="/PRESENTATION/ADVANCED/PASSWORD/TOP":
            if self.logged(): return self.send(200,b'<html><a href="/PRESENTATION/ADVANCED/COMMON/TOP">Menu</a> <a href="/LOGOUT">Logout</a></html>')
            return self.send(200,b'<html><form method="post" action="/PRESENTATION/ADVANCED/PASSWORD/SET"><input type="password" name="INPUTT_PASSWORD"><input type="submit" name="SET" value="OK"></form></html>')
        if not self.logged(): return self.send(403,b"no")
        if p=="/PRESENTATION/ADVANCED/COMMON/TOP":
            return self.send(200,b'<html><frameset><frame src="/PRESENTATION/ADVANCED/COMMON/MENU"></frameset></html>')
        if p=="/PRESENTATION/ADVANCED/COMMON/MENU":
            return self.send(200,('<html><a href="/PRESENTATION/ADVANCED/NWS_SCAN/TOP">Network Scan</a><a href="/PRESENTATION/ADVANCED/CONTACT/TOP">Contacts</a><a href="/PRESENTATION/ADVANCED/PROTOCOL/TOP">Protocol</a><a href="/PRESENTATION/ADVANCED/PAPER_SOURCE/TOP">Paper Source Settings</a><a href="/PRESENTATION/ADVANCED/POWER/TOP">Power Save</a><a href="/PRESENTATION/ADVANCED/RESET/TOP">Restore Default</a> <a href="/LOGOUT">Logout</a></html>').encode())
        if p=="/PRESENTATION/ADVANCED/NWS_SCAN/TOP":
            return self.send(200,('<html><form method="post" action="/PRESENTATION/ADVANCED/NWS_SCAN/SET">'
              '<input type="hidden" name="TOKEN" value="abc">EPSON Scan <input type="checkbox" name="EPSCAN" value="1" checked> '
              'Device Name <input type="text" name="DEVNAME" value="%s"> WSD Scan <select name="WSD"><option value="1" %s>Enable</option><option value="0" %s>Disable</option></select>'
              ' Document Capture Pro <input type="radio" name="DCP" value="on" %s>On <input type="radio" name="DCP" value="off" %s>Off'
              '<input type="submit" name="SET" value="Next"></form></html>'%(STATE["name"],"selected" if STATE["wsd"]=="1" else "","selected" if STATE["wsd"]=="0" else "","checked" if STATE["dcp"]=="on" else "","checked" if STATE["dcp"]=="off" else "")).encode())
        if p=="/PRESENTATION/ADVANCED/CONTACT/TOP":
            return self.send(200,b'<html><form method="post" action="/PRESENTATION/ADVANCED/CONTACT/SET">Name <input type="text" name="N1" value="Buero"> Ziel <input type="text" name="D1" value="\\\\nas\\scans"><input type="submit" name="SET" value="OK"></form></html>')
        if p=="/PRESENTATION/ADVANCED/PAPER_SOURCE/TOP":
            return self.send(200,('<html><form method="post" action="/PRESENTATION/ADVANCED/PAPER_SOURCE/SET">Paper Size <select name="PSIZE"><option value="A4" selected>A4</option><option value="LT">Letter</option></select> Paper Type <select name="PTYPE"><option value="PLAIN" selected>Plain paper</option><option value="PHOTO">Photo</option></select> Paper Size Error Notice <input type="checkbox" name="PNOTICE" value="1" checked><input type="submit" name="SET" value="OK"></form></html>').encode())
        if p=="/PRESENTATION/ADVANCED/POWER/TOP":
            return self.send(200,('<html><form method="post" action="/PRESENTATION/ADVANCED/POWER/SET">Sleep Timer <select name="SLEEP"><option value="5">5 min</option><option value="15" selected>15 min</option></select> Power Off Timer <select name="POFF"><option value="0" selected>Off</option><option value="60">1 h</option></select><input type="submit" name="SET" value="OK"></form></html>').encode())
        if p=="/PRESENTATION/ADVANCED/NWS_SCAN/CONFIRM":
            return self.send(200,b'<html><form method="post" action="/PRESENTATION/ADVANCED/NWS_SCAN/OK"><input type="hidden" name="T" value="1"><input type="submit" name="OK" value="OK"></form></html>')
        return self.send(404)
    def do_POST(self):
        n=int(self.headers.get("Content-Length") or 0); body=self.rfile.read(n).decode("utf-8","replace")
        LOG.append((self.path,body))
        if self.path=="/eSCL/ScanJobs":
            jid=str(len(JOBS)+1); JOBS[jid]={"xml":body,"left":3 if "Feeder" in body else 1}
            open(os.path.join(os.path.dirname(__file__),"last_scan.xml"),"w").write(body)
            return self.send(201,b"",hdr={"Location":"/eSCL/ScanJobs/"+jid})
        if self.path=="/PRESENTATION/ADVANCED/PASSWORD/SET":
            q=urllib.parse.parse_qs(body)
            if q.get("INPUTT_PASSWORD")==["geheim"]:
                return self.send(200,b'<html>ok <a href="/LOGOUT">Logout</a></html>',hdr={"Set-Cookie":"sid=ok; Path=/"})
            return self.send(200,b'<html>Password incorrect<form><input type="password" name="x"></form></html>')
        if self.path=="/PRESENTATION/ADVANCED/NWS_SCAN/SET":
            q=urllib.parse.parse_qs(body,keep_blank_values=True)
            STATE["wsd"]=q.get("WSD",["?"])[0]; STATE["name"]=q.get("DEVNAME",["?"])[0]; STATE["dcp"]=q.get("DCP",["?"])[0]
            open(os.path.join(os.path.dirname(__file__),"last_wc.txt"),"w").write(body)
            self.send_response(302); self.send_header("Location","/PRESENTATION/ADVANCED/NWS_SCAN/CONFIRM"); self.send_header("Content-Length","0"); self.end_headers(); return
        if self.path in ("/PRESENTATION/ADVANCED/PAPER_SOURCE/SET","/PRESENTATION/ADVANCED/POWER/SET"):
            q=urllib.parse.parse_qs(body,keep_blank_values=True); STATE.update({k:v[0] for k,v in q.items()})
            return self.send(200,b"<html>Setup complete</html>")
        if self.path=="/PRESENTATION/ADVANCED/NWS_SCAN/OK":
            open(os.path.join(os.path.dirname(__file__),"last_ok.txt"),"w").write(body)
            return self.send(200,b"<html>Setup complete</html>")
        return self.send(404)
class S(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads=True; allow_reuse_address=True
if __name__=="__main__":
    S(("127.0.0.1",int(sys.argv[1]) if len(sys.argv)>1 else 80),H).serve_forever()
