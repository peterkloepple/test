import socket, threading, sys, time

def _ber_len(n):
    if n < 128: return bytes((n,))
    b = n.to_bytes((n.bit_length() + 7) // 8, "big"); return bytes((0x80 | len(b),)) + b
def _ber(tag, payload): return bytes((tag,)) + _ber_len(len(payload)) + payload
def _ber_int(v):
    n = max(1, (v.bit_length() + 8) // 8); return _ber(0x02, int(v).to_bytes(n, "big", signed=True))
def _ber_items(data):
    out, i = [], 0
    while i + 2 <= len(data):
        tag = data[i]; ln = data[i + 1]; i += 2
        if ln & 0x80:
            k = ln & 0x7F; ln = int.from_bytes(data[i:i + k], "big"); i += k
        out.append((tag, data[i:i + ln])); i += ln
    return out
def tcp(ip, port, resp=None):
    s=socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,1); s.bind((ip,port)); s.listen(20)
    def loop():
        while True:
            c,_=s.accept()
            def h(c=c):
                try:
                    c.settimeout(1); d=c.recv(4096)
                    if resp:
                        path=d.split(b" ")[1].decode() if b" " in d else "/"
                        body=resp(path).encode()
                        c.sendall(b"HTTP/1.0 200 OK\r\nContent-Type: text/html\r\n\r\n"+body)
                except Exception: pass
                c.close()
            threading.Thread(target=h,daemon=True).start()
    threading.Thread(target=loop,daemon=True).start()
def snmp(ip, descr, name):
    s=socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind((ip,161))
    def loop():
        while True:
            d,a=s.recvfrom(4096)
            try:
                msg=_ber_items(d)[0][1]; parts=_ber_items(msg); pdu=_ber_items(parts[2][1])
                vbs=_ber_items(pdu[3][1]); out=b""
                for (_t,vb),val in zip(vbs,(descr,name)):
                    oid=_ber_items(vb)[0]
                    out+=_ber(0x30, _ber(oid[0],oid[1])+_ber(0x04,val.encode()))
                p=_ber(0xA2, _ber(0x02,pdu[0][1])+_ber_int(0)+_ber_int(0)+_ber(0x30,out))
                s.sendto(_ber(0x30,_ber_int(1)+_ber(0x04,b"public")+p),a)
            except Exception as e: print("snmp err",e)
    threading.Thread(target=loop,daemon=True).start()
def start(base="127.0.0.", http=80):
    tcp(base+"21",49000, lambda p: "<root><device><friendlyName>Fritz</friendlyName><modelName>FRITZ!Box 7590</modelName></device></root>")
    tcp(base+"21",http, lambda p: "<html><title>FRITZ!Box</title></html>")
    tcp(base+"22",http, lambda p: "<html><head><title>Speedport Smart 4</title></head></html>")
    tcp(base+"23",4003)
    tcp(base+"24",10002)
    tcp(base+"25",631); tcp(base+"25",9100); tcp(base+"25",http, lambda p:"<title>EPSON WF-7830 Series</title>")
    snmp(base+"25","EPSON Built-in 11b/g/n Print Server","EPSON123")
    snmp(base+"26","TP-Link JetStream 28-Port Gigabit Smart Switch TL-SG2428P","SW1")
    tcp(base+"27",41794); tcp(base+"27",5001)
if __name__=="__main__":
    start(); time.sleep(3600)
