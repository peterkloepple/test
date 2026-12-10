# PA SchemaCAD 2.0.2 - Windows-Test der ganzen Signierkette mit Testzertifikat. Autor: T. Pfeiffer
# Aufruf: python tests\sign_chain.py <kt-ordner> <out-ordner>
#   kt\Entwicklung: PA_Signieren.exe, Produktkey_eintragen.exe, nsis\, setup_bau\
#   kt\PA_SchemaCAD_Setup_v2.0.2.exe: unsigniertes Setup ohne Key (frisch gebaut)
import os, sys, shutil, subprocess, zipfile, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pa_sign as P

KT, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
E = os.path.join(KT, "Entwicklung")
SETUP = os.path.join(KT, "PA_SchemaCAD_Setup_v2.0.2.exe")
KA = "1111111111111111aaaaaaaaaaaaaaaa2222222222222222bbbbbbbbbbbbbbbb"
KB = "3333333333333333cccccccccccccccc4444444444444444dddddddddddddddd"
res = []
os.environ["PA_SIGN_OHNE_SDK"] = "1"           # whole chain with the signtool loaded by the tool


def log(t):
    print(t, flush=True)
    with open(os.path.join(OUT, "sign.txt"), "a", encoding="utf-8") as fh:
        fh.write(t + "\n")


def check(name, ok, info=""):
    res.append(ok)
    log(("OK      " if ok else "FEHLER  ") + name + ("  - " + info if info else ""))


def tool(exe, *args, timeout=5400):
    p = subprocess.run([os.path.join(E, exe)] + list(args) + ["--ohne-pause"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout, input="")
    txt = (p.stdout or "") + (p.stderr or "")
    log("--- %s %s (rc %d)\n%s" % (exe, " ".join(args), p.returncode, txt.strip()[-2500:]))
    return p.returncode, txt


def key_of(path):
    try:
        spec = importlib.util.spec_from_file_location("k", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return "".join(m.KEY_PARTS[i - 1] for i in m.KEY_ORDER)
    except Exception as e:
        return "?%s" % e


def setup_key(path):
    with open(path, "rb") as fh:
        k = P.key_read(fh.read())
    if not k:
        return None
    ns = {}
    exec(compile(k, "k", "exec"), ns)
    return "".join(ns["KEY_PARTS"][i - 1] for i in ns["KEY_ORDER"])


def valid(path):
    ok, txt = P.verify(path)
    return ok, txt


def install(setup, d):
    shutil.rmtree(d, ignore_errors=True)
    subprocess.run('"%s" /S /D=%s' % (setup, d), timeout=1800)


# 1. test certificate
rc, t = tool("PA_Signieren.exe", "testzertifikat")
import json
cfg = {}
try:
    cfg = json.load(open(os.path.join(E, "PA_Signieren.json"), encoding="utf-8"))
except Exception:
    pass
check("Testzertifikat erstellt und gewaehlt", rc == 0 and len(cfg.get("thumb", "")) == 40, cfg.get("thumb", ""))

# 2. signtool from Microsoft's NuGet package
rc, t = tool("PA_Signieren.exe", "signtool-laden")
check("signtool geladen (NuGet)", rc == 0 and os.path.isfile(os.path.join(E, "signtool", "signtool.exe")))

# 3. key into the unsigned setup -> signed right away (certificate is set)
rc, t = tool("Produktkey_eintragen.exe", KA, KT)
ok, txt = valid(SETUP)
check("Produkt-Key A ins unsignierte Setup, danach signiert", rc == 0 and ok, txt)
check("Key A im Setup lesbar", setup_key(SETUP) == KA)

# 4. rebuild the setup signed (extract, sign EXE, makensis with !finalize / !uninstfinalize, key kept)
rc, t = tool("PA_Signieren.exe", "setup", KT)
ok, txt = valid(SETUP)
check("Setup signiert neu gebaut", rc == 0 and ok, txt)
check("Zeitstempel vorhanden", "Zeitstempel: keiner" not in txt)
check("Key A beim Neubau erhalten", setup_key(SETUP) == KA)
check("Altes Setup in Entwicklung\\_alt", os.path.isfile(os.path.join(E, "_alt", os.path.basename(SETUP))))
ok, txt = valid(os.path.join(E, "Produktkey_eintragen.exe"))
check("Produktkey_eintragen.exe signiert", ok, txt)

# 5. new key into the signed setup -> signed again
rc, t = tool("Produktkey_eintragen.exe", KB, KT)
ok, txt = valid(SETUP)
check("Produkt-Key B ins signierte Setup, neu signiert", rc == 0 and ok, txt)
check("Key B im Setup", setup_key(SETUP) == KB)

# 6. install the signed setup with key
inst = r"C:\kt_sig"
install(SETUP, inst)
check("Installation: Key B aus signiertem Setup", key_of(os.path.join(inst, "pacad_key.py")) == KB, key_of(os.path.join(inst, "pacad_key.py"))[:20])
for f in ("PA_SchemaCAD.exe", "Deinstallieren.exe"):
    ok, txt = valid(os.path.join(inst, f))
    check("Installiert und signiert: " + f, ok, txt)

# 7. unsigned setup with key (old way) still works
with open(SETUP, "rb") as fh:
    raw = fh.read()
os.makedirs(os.path.join(KT, "u"), exist_ok=True)
us = os.path.join(KT, "u", "PA_SchemaCAD_Setup_v2.0.2.exe")
kb_src = P.key_read(raw)
with open(us, "wb") as fh:
    fh.write(P.key_attach(P.key_strip(raw), kb_src))
install(us, r"C:\kt_uns")
check("Unsigniertes Setup mit Key: Key B installiert", key_of(r"C:\kt_uns\pacad_key.py") == KB)

# 8. PowerShell instead of signtool
st = os.path.join(E, "signtool")
os.rename(st, st + "_weg")
pt = os.path.join(KT, "ps_test.exe")
with open(os.path.join(inst, "Deinstallieren.exe"), "rb") as fh:
    open(pt, "wb").write(P.unsign(fh.read()))
rc, t = tool("PA_Signieren.exe", "datei", pt)
ok, txt = valid(pt)
check("Signieren ueber PowerShell (ohne signtool)", rc == 0 and ok and "PowerShell" in t, txt)
os.rename(st + "_weg", st)

# 9. false alarm package for Panda
rc, t = tool("PA_Signieren.exe", "panda", pt)
zp = os.path.join(KT, "Fehlalarm_Panda_ps_test.zip")
ok = False
try:
    with zipfile.ZipFile(zp) as z:
        ok = z.read("ps_test.exe", pwd=b"panda") == open(pt, "rb").read()
except Exception as e:
    log("zip: %s" % e)
check("Fehlalarm-ZIP mit Passwort panda", rc == 0 and ok)

# 10. signed setup WITHOUT key for the program test (licence check stays off)
k2 = os.path.join(KT, "ohne_key")
os.makedirs(k2, exist_ok=True)
s2 = os.path.join(k2, "PA_SchemaCAD_Setup_v2.0.2.exe")
with open(s2, "wb") as fh:
    fh.write(P.key_strip(raw))
rc, t = tool("PA_Signieren.exe", "datei", s2)
ok, txt = valid(s2)
check("Signiertes Setup ohne Key fuer den Programmtest", rc == 0 and ok and setup_key(s2) is None, txt)

# 11. uninstall the signed installation
subprocess.run([os.path.join(inst, "Deinstallieren.exe"), "/S", "_?=" + inst], timeout=900)
check("Deinstallation (signierter Deinstaller)", not os.path.isfile(os.path.join(inst, "PA_SchemaCAD.exe")))

log("SIGNIERKETTE: %d von %d ok - %s" % (sum(res), len(res), "ALLES IN ORDNUNG" if all(res) else "FEHLER"))
sys.exit(0 if all(res) else 1)
