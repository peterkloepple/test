# -*- coding: utf-8 -*-
# PA SchemaCAD - pa_sign.py
# Version : 1.0.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : code signing (Authenticode) for PA SchemaCAD - shared by PA_Signieren and Produktkey_eintragen.
#           - certificate: thumbprint of a code signing certificate in the Windows store (e.g. Certum
#             SimplySign, appears while SimplySign Desktop is connected), kept in PA_Signieren.json
#           - signing: signtool.exe (Windows SDK, or loaded into Entwicklung\signtool), else PowerShell
#             Set-AuthenticodeSignature; always SHA-256 with RFC 3161 time stamp (several servers)
#           - PE helpers: find / remove an existing signature, so data can be changed and signed again
#           - product key block of the setup in front of the signature
#           - ZIP with password (ZipCrypto, e.g. "panda" for a false alarm report)
import os
import re
import sys
import json
import glob
import time
import struct
import zlib
import zipfile
import subprocess

VERSION = "1.0.0"
MAGIC = b"PFAKEY01"
TSA = ["http://time.certum.pl", "http://timestamp.digicert.com", "http://timestamp.sectigo.com"]
DESC = "PA SchemaCAD"
NOWIN = 0x08000000 if os.name == "nt" else 0          # CREATE_NO_WINDOW


def here():
    return os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))


def cfg_path():
    return os.path.join(here(), "PA_Signieren.json")


def cfg_load():
    try:
        with open(cfg_path(), encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def cfg_save(cfg):
    with open(cfg_path(), "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=1, ensure_ascii=False)


# ------------------------------------------------------------------ PE / signature
def pe_cert_entry(data):
    """(offset of the data directory entry 'certificate table', file offset, size) or None if no PE"""
    if len(data) < 0x40 or data[:2] != b"MZ":
        return None
    e = struct.unpack_from("<I", data, 0x3C)[0]
    if e + 24 + 2 > len(data) or data[e:e + 4] != b"PE\0\0":
        return None
    magic = struct.unpack_from("<H", data, e + 24)[0]
    dd = e + 24 + (96 if magic == 0x10B else 112)
    ent = dd + 4 * 8
    off, size = struct.unpack_from("<II", data, ent)
    return ent, off, size


def signed_end(data):
    """end of the data covered by the signature (= file size when not signed)"""
    pe = pe_cert_entry(data)
    if pe and pe[1] and pe[1] <= len(data):
        return pe[1]
    return len(data)


def unsign(data):
    """bytes without an Authenticode signature (certificate table cut off, directory entry cleared)"""
    pe = pe_cert_entry(data)
    if not pe or not pe[1] or pe[1] > len(data):
        return bytes(data)
    ent, off, size = pe
    b = bytearray(data[:off])
    b[ent:ent + 8] = b"\0" * 8
    return bytes(b)


def is_signed(path):
    with open(path, "rb") as fh:
        head = fh.read(4096)
    pe = pe_cert_entry(head)
    return bool(pe and pe[1])


# ------------------------------------------------------------------ product key block
def key_find(data):
    """(start, end) of the key block <payload><10 digits><MAGIC> in front of the signature, or None"""
    e = signed_end(data)
    for k in range(8):                          # up to 7 zero fill bytes in front of the signature
        if e >= 18 and data[e - 8:e] == MAGIC:
            try:
                n = int(data[e - 18:e - 8]) - 1000000000
            except ValueError:
                return None
            if 0 < n < 65536 and e - 18 - n >= 0:
                return e - 18 - n, e
            return None
        if e < 1 or data[e - 1:e] != b"\0":
            return None
        e -= 1
    return None


def key_read(data):
    f = key_find(data)
    if not f:
        return None
    s, e = f
    return data[s:e - 18].decode("utf-8")


def key_strip(data):
    """setup bytes without signature and without product key"""
    data = unsign(data)
    f = key_find(data)
    if f:
        data = data[:f[0]]
    return data


def key_attach(data, keysrc):
    """setup bytes (unsigned, without key) + key block, padded so the end is 8-byte aligned"""
    pay = keysrc.encode("utf-8")
    pad = (-(len(data) + len(pay) + 18)) % 8
    pay += b"\n" * pad                          # harmless at the end of pacad_key.py
    return data + pay + b"%010d" % (1000000000 + len(pay)) + MAGIC


# ------------------------------------------------------------------ tools
def run(cmd, timeout=600):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=NOWIN,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def ps(script, timeout=300):
    exe = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
    if not os.path.isfile(exe):
        exe = "powershell"
    return run([exe, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command",
                "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + script], timeout)


def find_signtool():
    cands = []
    if os.environ.get("PA_SIGNTOOL"):
        cands.append(os.environ["PA_SIGNTOOL"])
    cands.append(os.path.join(here(), "signtool", "signtool.exe"))
    if not os.environ.get("PA_SIGN_OHNE_SDK"):
        for pf in (os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), os.environ.get("ProgramFiles", r"C:\Program Files")):
            sdk = sorted(glob.glob(os.path.join(pf, "Windows Kits", "10", "bin", "10.*", "x64", "signtool.exe")),
                         key=lambda p: [int(x) for x in re.findall(r"\d+", p.split(os.sep)[-3])])
            cands += list(reversed(sdk))
            cands.append(os.path.join(pf, "Windows Kits", "10", "App Certification Kit", "signtool.exe"))
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def load_signtool(log=print):
    """signtool.exe from Microsoft's NuGet package Microsoft.Windows.SDK.BuildTools into Entwicklung\\signtool"""
    import urllib.request
    import io
    url = "https://www.nuget.org/api/v2/package/Microsoft.Windows.SDK.BuildTools"
    log("Lade signtool von Microsoft (NuGet-Paket Microsoft.Windows.SDK.BuildTools) ...")
    req = urllib.request.Request(url, headers={"User-Agent": "PA_Signieren"})
    with urllib.request.urlopen(req, timeout=300) as r:
        blob = r.read()
    log("  %.1f MB geladen" % (len(blob) / 1e6))
    dst = os.path.join(here(), "signtool")
    os.makedirs(dst, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names = [n for n in z.namelist() if re.match(r"bin/10\.[\d.]+/x64/[^/]+$", n)]
        vers = sorted({n.split("/")[1] for n in names}, key=lambda v: [int(x) for x in v.split(".")])
        if not vers:
            raise RuntimeError("Im NuGet-Paket ist kein bin/<Version>/x64 - signtool nicht gefunden.")
        v = vers[-1]
        n_ = 0
        for n in names:
            if n.split("/")[1] != v:
                continue
            base = n.split("/")[-1]
            low = base.lower()
            if low.startswith("signtool") or low.startswith("microsoft.windows.build") or low.endswith(".manifest") \
                    or low in ("mssign32.dll", "wintrust.dll", "appxsip.dll", "appxpackaging.dll", "opcservices.dll"):
                with open(os.path.join(dst, base), "wb") as fh:
                    fh.write(z.read(n))
                n_ += 1
    st = os.path.join(dst, "signtool.exe")
    if not os.path.isfile(st):
        raise RuntimeError("signtool.exe fehlt im Paket.")
    log("  signtool %s eingerichtet: %s (%d Dateien)" % (v, dst, n_))
    return st


# ------------------------------------------------------------------ certificates
def list_certs():
    """code signing certificates with private key: [{thumb, subject, issuer, until, store}]"""
    rc, out = ps("$r=@(); foreach($s in 'CurrentUser','LocalMachine'){ Get-ChildItem \"Cert:\\$s\\My\" -CodeSigningCert "
                 "-ErrorAction SilentlyContinue | ForEach-Object { $r += [pscustomobject]@{thumb=$_.Thumbprint; subject=$_.Subject; "
                 "issuer=$_.Issuer; until=$_.NotAfter.ToString('yyyy-MM-dd'); store=$s} } }; ConvertTo-Json -InputObject @($r) -Compress")
    try:
        js = json.loads(out.strip().splitlines()[-1]) if out.strip() else []
    except Exception:
        return []
    if isinstance(js, dict):
        js = [js]
    seen, res = set(), []
    for c in js:
        if c.get("thumb") and c["thumb"] not in seen:
            seen.add(c["thumb"])
            res.append(c)
    return res


def make_test_cert(log=print):
    """self-signed code signing certificate, trusted ONLY on this PC (for trying the whole chain)"""
    script = (
        "$c = New-SelfSignedCertificate -Type CodeSigningCert -Subject 'CN=T. Pfeiffer (Testzertifikat)' "
        "-CertStoreLocation Cert:\\CurrentUser\\My -KeyAlgorithm RSA -KeyLength 3072 -HashAlgorithm SHA256 "
        "-NotAfter (Get-Date).AddYears(3); "
        "$f = Join-Path $env:TEMP 'pa_testzert.cer'; Export-Certificate -Cert $c -FilePath $f | Out-Null; "
        "$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole("
        "[Security.Principal.WindowsBuiltInRole]::Administrator); "
        "$loc = if ($adm) {'LocalMachine'} else {'CurrentUser'}; "
        "Import-Certificate -FilePath $f -CertStoreLocation \"Cert:\\$loc\\Root\" | Out-Null; "
        "Import-Certificate -FilePath $f -CertStoreLocation \"Cert:\\$loc\\TrustedPublisher\" | Out-Null; "
        "Remove-Item $f; Write-Output ('THUMB=' + $c.Thumbprint + ' STORE=' + $loc)")
    log("Erzeuge Testzertifikat (Windows fragt evtl. einmal nach, ob dem Zertifikat vertraut werden soll - mit Ja bestaetigen) ...")
    rc, out = ps(script, 600)
    m = re.search(r"THUMB=([0-9A-F]{40})", out)
    if not m:
        raise RuntimeError("Testzertifikat konnte nicht erstellt werden:\n" + out.strip())
    return m.group(1)


# ------------------------------------------------------------------ sign / verify
def sign(path, thumb=None, desc=DESC, log=print):
    """sign a file; returns a short text how it was signed. Raises RuntimeError on failure."""
    thumb = (thumb or cfg_load().get("thumb") or "").replace(" ", "").upper()
    if not thumb:
        raise RuntimeError("Kein Zertifikat gewaehlt - in PA_Signieren zuerst 'Zertifikat waehlen'.")
    path = os.path.abspath(path)
    st = find_signtool()
    errs = []
    if st:
        for t in TSA + [None]:
            cmd = [st, "sign", "/sha1", thumb, "/fd", "sha256", "/d", desc]
            if t:
                cmd += ["/tr", t, "/td", "sha256"]
            rc, out = run(cmd + [path])
            if rc == 0:
                if not t:
                    log("  ACHTUNG: ohne Zeitstempel signiert (kein Zeitstempel-Server erreichbar) - die Signatur gilt "
                        "nur bis zum Ablauf des Zertifikats. Spaeter mit Internet erneut signieren.")
                return "signtool, Zeitstempel %s" % (t or "keiner")
            msg = " ".join(out.split())
            errs.append(msg[-300:] or "Rueckgabe %d" % rc)
            if "timestamp" not in msg.lower() and "zeitstempel" not in msg.lower():
                break                           # not a time stamp problem: other servers won't help
        raise RuntimeError("signtool: " + " | ".join(errs[-2:]))
    # PowerShell (always there; uses the time stamp server as well)
    for t in TSA + [None]:
        script = ("$c = Get-ChildItem Cert:\\CurrentUser\\My\\%s -ErrorAction SilentlyContinue; "
                  "if (-not $c) { $c = Get-ChildItem Cert:\\LocalMachine\\My\\%s -ErrorAction SilentlyContinue }; "
                  "if (-not $c) { Write-Output 'NOCERT'; exit 2 }; "
                  "$a = @{FilePath='%s'; Certificate=$c; HashAlgorithm='SHA256'}; %s"
                  "$r = Set-AuthenticodeSignature @a; Write-Output ('STATUS=' + $r.Status + ' ' + $r.StatusMessage); "
                  "if ($r.SignerCertificate) { exit 0 } else { exit 1 }"
                  % (thumb, thumb, path.replace("'", "''"), ("$a.TimestampServer='%s'; " % t) if t else ""))
        rc, out = ps(script)
        if "NOCERT" in out:
            raise RuntimeError("Zertifikat %s nicht im Zertifikatspeicher (SimplySign Desktop verbunden?)." % thumb)
        if rc == 0:
            if not t:
                log("  ACHTUNG: ohne Zeitstempel signiert - Signatur gilt nur bis zum Ablauf des Zertifikats.")
            return "PowerShell, Zeitstempel %s" % (t or "keiner")
        errs.append(out.strip())
    raise RuntimeError("PowerShell: " + " | ".join(errs[-2:]))


def verify(path):
    """(ok, text): Windows' own check of the signature"""
    rc, out = ps("$s = Get-AuthenticodeSignature -FilePath '%s'; "
                 "Write-Output ('STATUS=' + $s.Status); "
                 "if ($s.SignerCertificate) { Write-Output ('VON=' + $s.SignerCertificate.Subject); "
                 "Write-Output ('BIS=' + $s.SignerCertificate.NotAfter.ToString('yyyy-MM-dd')) }; "
                 "if ($s.TimeStamperCertificate) { Write-Output ('ZEIT=' + $s.TimeStamperCertificate.Subject) }; "
                 "Write-Output ('TEXT=' + $s.StatusMessage)" % os.path.abspath(path).replace("'", "''"))
    d = dict(re.findall(r"^(STATUS|VON|BIS|ZEIT|TEXT)=(.*)$", out, re.M))
    st = d.get("STATUS", "?").strip()
    txt = "Status %s" % st
    if d.get("VON"):
        txt += ", signiert von %s (Zertifikat bis %s)" % (d["VON"].strip(), d.get("BIS", "?").strip())
    txt += ", Zeitstempel: %s" % (d.get("ZEIT", "").strip() or "keiner")
    if st != "Valid" and d.get("TEXT"):
        txt += " - " + d["TEXT"].strip()
    return st == "Valid", txt


# ------------------------------------------------------------------ ZIP with password (ZipCrypto)
_CRC = [0] * 256
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0xEDB88320 if _c & 1 else _c >> 1
    _CRC[_i] = _c


def _zc_encrypt(buf, password, progress=None):
    k0, k1, k2 = 0x12345678, 0x23456789, 0x34567890
    crc = _CRC

    def upd(c, k0, k1, k2):
        k0 = crc[(k0 ^ c) & 0xFF] ^ (k0 >> 8)
        k1 = ((k1 + (k0 & 0xFF)) * 134775813 + 1) & 0xFFFFFFFF
        k2 = crc[(k2 ^ (k1 >> 24)) & 0xFF] ^ (k2 >> 8)
        return k0, k1, k2
    for ch in password.encode("utf-8"):
        k0, k1, k2 = upd(ch, k0, k1, k2)
    out = bytearray(len(buf))
    n = len(buf)
    step = max(1, n // 50)
    for i in range(n):
        p = buf[i]
        t = (k2 | 2) & 0xFFFF
        out[i] = p ^ (((t * (t ^ 1)) >> 8) & 0xFF)
        k0 = crc[(k0 ^ p) & 0xFF] ^ (k0 >> 8)
        k1 = ((k1 + (k0 & 0xFF)) * 134775813 + 1) & 0xFFFFFFFF
        k2 = crc[(k2 ^ (k1 >> 24)) & 0xFF] ^ (k2 >> 8)
        if progress and i % step == 0:
            progress(i / n)
    return bytes(out)


def zip_password(files, dst, password="panda", log=print):
    """ZIP with password: 7-Zip if installed (fast), else built-in ZipCrypto"""
    for z7 in (os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "7-Zip", "7z.exe"),
               os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), "7-Zip", "7z.exe")):
        if os.name == "nt" and os.path.isfile(z7):
            if os.path.exists(dst):
                os.remove(dst)
            rc, out = run([z7, "a", "-tzip", "-p" + password, "-mem=ZipCrypto", dst] + list(files), 1800)
            if rc == 0:
                return "7-Zip"
    entries, cd = [], b""
    with open(dst + ".neu", "wb") as fo:
        for f in files:
            with open(f, "rb") as fh:
                raw = fh.read()
            log("  packe %s (%.1f MB) ..." % (os.path.basename(f), len(raw) / 1e6))
            crc = zlib.crc32(raw) & 0xFFFFFFFF
            co = zlib.compressobj(6, zlib.DEFLATED, -15)
            comp = co.compress(raw) + co.flush()
            head = bytearray(os.urandom(11)) + bytes([crc >> 24])
            last = [-1]

            def prog(x, nm=os.path.basename(f)):
                p = int(x * 10)
                if p != last[0]:
                    last[0] = p
                    print("\r  verschluessele %s: %d %%" % (nm, p * 10), end="", flush=True)
            enc = _zc_encrypt(bytes(head) + comp, password, prog if len(comp) > 5e6 else None)
            if len(comp) > 5e6:
                print("\r  verschluessele %s: 100 %%" % os.path.basename(f))
            name = os.path.basename(f).encode("utf-8")
            t = time.localtime(os.path.getmtime(f))
            dt = ((t.tm_year - 1980) << 25) | (t.tm_mon << 21) | (t.tm_mday << 16) | (t.tm_hour << 11) | (t.tm_min << 5) | (t.tm_sec // 2)
            dtime, ddate = dt & 0xFFFF, dt >> 16
            off = fo.tell()
            flags = 0x0001 | 0x0800                 # encrypted, UTF-8 name
            fo.write(struct.pack("<IHHHHHIIIHH", 0x04034B50, 20, flags, 8, dtime, ddate, crc, len(enc), len(raw), len(name), 0))
            fo.write(name)
            fo.write(enc)
            cd += struct.pack("<IHHHHHHIIIHHHHHII", 0x02014B50, 20, 20, flags, 8, dtime, ddate, crc, len(enc), len(raw),
                              len(name), 0, 0, 0, 0, 0x20, off) + name
            entries.append(f)
        cdo = fo.tell()
        fo.write(cd)
        fo.write(struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, len(entries), len(entries), len(cd), cdo, 0))
    os.replace(dst + ".neu", dst)
    return "eingebaut (ZipCrypto)"
