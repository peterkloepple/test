# -*- coding: utf-8 -*-
# PA SchemaCAD - PA_Signieren.py
# Version : 1.0.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : maker's tool in the folder Entwicklung - gives PA SchemaCAD a valid code signature, so Windows
#           SmartScreen and virus scanners (e.g. Panda) see a known publisher:
#             1  choose the certificate (code signing certificate in the Windows store, e.g. Certum SimplySign)
#             2  make a test certificate (valid only on this PC - to try everything before buying)
#             3  rebuild the setup SIGNED: PA_SchemaCAD.exe, setup and uninstaller signed, product key kept
#             4  sign any file          5  check a signature
#             6  pack a false alarm report for Panda / WatchGuard (ZIP with password "panda")
#             7  load signtool from Microsoft (if no Windows SDK is installed)
# Start   : PA_Signieren.exe (menu)  or  PA_Signieren.exe <command> ... [--ohne-pause]
#           commands: zertifikat [thumbprint] | testzertifikat | setup [folder] | datei <file>... |
#                     pruefen <file>... | panda <file>... | signtool-laden
import os
import re
import sys
import glob
import shutil
import subprocess

import pa_sign as P

VERSION = "1.0.0"
QUIET = False


def ask(prompt, default=""):
    if QUIET:
        return default
    try:
        return input(prompt).strip().strip('"')
    except EOFError:
        return default


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def find_setup(folder=None):
    cands = [folder] if folder else [os.path.dirname(P.here()), P.here()]
    while True:
        best = None
        for r in cands:
            for p in glob.glob(os.path.join(r, "PA_SchemaCAD_Setup_v*.exe")):
                m = re.search(r"PA_SchemaCAD_Setup_v([\d.]+)\.exe$", os.path.basename(p))
                if m and (best is None or vtuple(m.group(1)) > vtuple(best[0])):
                    best = (m.group(1), p)
            if best:
                return best
        r = ask("Kein PA_SchemaCAD_Setup_v*.exe gefunden. Lieferordner hier hineinziehen und Enter (leer = Ende): ")
        if not r:
            return None
        cands = [r]


# ------------------------------------------------------------------ 1 / 2 certificate
def cmd_zertifikat(args):
    cfg = P.cfg_load()
    if args:
        cfg["thumb"] = args[0].replace(" ", "").upper()
        P.cfg_save(cfg)
        print("Zertifikat gesetzt: %s" % cfg["thumb"])
        return 0
    certs = P.list_certs()
    if not certs:
        print("Kein Code-Signing-Zertifikat im Windows-Zertifikatspeicher gefunden.")
        print("Certum: SimplySign Desktop starten und mit dem Code aus der SimplySign-App verbinden - dann erscheint")
        print("das Zertifikat hier. Zum Ausprobieren ohne gekauftes Zertifikat: Menuepunkt 2 (Testzertifikat).")
        return 1
    print("Code-Signing-Zertifikate auf diesem PC:")
    for i, c in enumerate(certs, 1):
        mark = "  <- gewaehlt" if c["thumb"] == cfg.get("thumb") else ""
        print("  %d  %s\n     Aussteller %s, gueltig bis %s, %s%s" % (i, c["subject"], c["issuer"], c["until"], c["thumb"], mark))
    r = ask("Nummer waehlen (Enter = 1): ", "1") or "1"
    try:
        c = certs[int(r) - 1]
    except (ValueError, IndexError):
        print("Ungueltige Wahl.")
        return 1
    cfg["thumb"], cfg["name"] = c["thumb"], c["subject"]
    P.cfg_save(cfg)
    print("Gewaehlt: %s" % c["subject"])
    return 0


def cmd_testzertifikat(args):
    th = P.make_test_cert()
    cfg = P.cfg_load()
    cfg["thumb"], cfg["name"] = th, "CN=T. Pfeiffer (Testzertifikat)"
    P.cfg_save(cfg)
    print("Testzertifikat erstellt und gewaehlt: %s" % th)
    print("WICHTIG: Es gilt NUR auf diesem PC. Fuer Kunden und andere Rechner das gekaufte Zertifikat waehlen (Menuepunkt 1).")
    return 0


# ------------------------------------------------------------------ 3 setup signed
def signer_line():
    if getattr(sys, "frozen", False):
        return '"%s" datei --ohne-pause %%1' % sys.executable
    return '"%s" "%s" datei --ohne-pause %%1' % (sys.executable, os.path.abspath(__file__))


def cmd_setup(args):
    cfg = P.cfg_load()
    if not cfg.get("thumb"):
        print("Erst ein Zertifikat waehlen (Menuepunkt 1 oder 2).")
        return 1
    st = find_setup(args[0] if args else None)
    if not st:
        return 1
    ver, setup = st
    mk = os.path.join(P.here(), "nsis", "makensis.exe")
    bau = os.path.join(P.here(), "setup_bau")
    for need in (mk, os.path.join(bau, "PA_SchemaCAD_Setup_exe.nsi")):
        if not os.path.isfile(need):
            print("FEHLER: %s fehlt - bitte den ganzen Ordner Entwicklung aus der ZIP benutzen." % need)
            return 1
    print("Setup: %s" % setup)
    print("Zertifikat: %s" % cfg.get("name", cfg["thumb"]))
    with open(setup, "rb") as fh:
        data = fh.read()
    keysrc = P.key_read(data)
    print("Produkt-Key im Setup: %s" % ("ja - bleibt erhalten" if keysrc else "nein"))
    tmp = os.path.join(os.environ.get("TEMP", P.here()), "PA_SchemaCAD_Bau")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    free = shutil.disk_usage(tmp).free / 1e9
    if free < 3:
        print("FEHLER: auf %s sind nur %.1f GB frei - gebraucht werden etwa 3 GB." % (tmp, free))
        return 1

    print("1/5 Setup auspacken (nur Dateien, am PC wird nichts installiert) ...")
    src = os.path.join(tmp, "quelle.exe")
    shutil.copy2(setup, src)
    line = '"%s" /S /AUSPACKEN="%s"' % (src, tmp)
    subprocess.run(line, timeout=1800)
    exe = os.path.join(tmp, "Programm", "PA_SchemaCAD.exe")
    if not os.path.isfile(exe) or not os.path.isfile(os.path.join(tmp, "payload", "app", "LIZENZ.txt")):
        print("FEHLER: Auspacken hat nicht geklappt (%s fehlt). Setup ab Version 2.0.2 noetig." % exe)
        return 1
    os.remove(src)

    print("2/5 PA_SchemaCAD.exe signieren ...")
    print("    " + P.sign(exe))

    print("3/5 Setup bauen, Setup und Deinstaller signieren ...")
    for f in os.listdir(bau):
        s_ = os.path.join(bau, f)
        (shutil.copytree if os.path.isdir(s_) else shutil.copy2)(s_, os.path.join(tmp, f))
    with open(os.path.join(tmp, "sign.cmd"), "w", encoding="oem" if os.name == "nt" else "utf-8") as fh:
        fh.write("@echo off\r\n%s\r\n" % signer_line())
    with open(os.path.join(tmp, "sign.nsh"), "w", encoding="utf-8") as fh:
        fh.write("!finalize 'sign.cmd \"%1\"' = 0\n!uninstfinalize 'sign.cmd \"%1\"' = 0\n")
    os.makedirs(os.path.join(tmp, "out"), exist_ok=True)
    rc, out = _makensis(mk, tmp)
    new = os.path.join(tmp, "out", "PA_SchemaCAD_Setup_v%s.exe" % ver)
    if rc != 0 or not os.path.isfile(new):
        print(out[-3000:])
        print("FEHLER: Setup konnte nicht gebaut werden.")
        return 1

    print("4/5 Produkt-Key ...")
    if keysrc:
        with open(new, "rb") as fh:
            d = P.key_attach(P.key_strip(fh.read()), keysrc)
        with open(new, "wb") as fh:
            fh.write(d)
        print("    Key wieder eingetragen, neu signieren: " + P.sign(new))
    else:
        print("    kein Key - Setup bleibt ohne (Produktkey_eintragen kann ihn spaeter eintragen, signiert dann neu)")

    print("5/5 Pruefen und ablegen ...")
    ok, txt = P.verify(new)
    print("    Setup: " + txt)
    alt = os.path.join(P.here(), "_alt")
    os.makedirs(alt, exist_ok=True)
    shutil.copy2(setup, os.path.join(alt, os.path.basename(setup)))
    shutil.copy2(new, setup)
    pk = os.path.join(P.here(), "Produktkey_eintragen.exe")
    if os.path.isfile(pk):
        try:
            P.sign(pk)
            print("    Produktkey_eintragen.exe signiert")
        except RuntimeError as e:
            print("    Produktkey_eintragen.exe nicht signiert: %s" % e)
    shutil.rmtree(tmp, ignore_errors=True)
    print("")
    print("Fertig: %s ist signiert (vorheriges Setup in Entwicklung\\_alt)." % os.path.basename(setup))
    if not ok:
        print("Hinweis: Windows meldet die Signatur nicht als gueltig - bei einem Testzertifikat auf anderen PCs normal.")
    return 0


def _makensis(mk, tmp):
    p = subprocess.run([mk, "-V2", "/DDIST=" + os.path.join(tmp, "Programm"), "/DSIGNINC=sign.nsh", "PA_SchemaCAD_Setup_exe.nsi"],
                       cwd=tmp, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3600)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


# ------------------------------------------------------------------ 4 .. 7
def files_from(args, prompt):
    if args:
        return args
    r = ask(prompt)
    return [r] if r else []


def cmd_datei(args):
    fs = files_from(args, "Datei hier hineinziehen und Enter: ")
    rc = 0
    for f in fs:
        try:
            print("%s: %s" % (os.path.basename(f), P.sign(f)))
        except Exception as e:
            print("FEHLER %s: %s" % (f, e))
            rc = 1
    return rc


def cmd_pruefen(args):
    fs = files_from(args, "Datei hier hineinziehen und Enter: ")
    rc = 0
    for f in fs:
        ok, txt = P.verify(f)
        print("%s: %s" % (os.path.basename(f), txt))
        rc = rc or (0 if ok else 1)
    return rc


def cmd_panda(args):
    fs = files_from(args, "Von Panda blockierte Datei hier hineinziehen und Enter: ")
    fs = [f for f in fs if os.path.isfile(f)]
    if not fs:
        print("Keine Datei.")
        return 1
    dst = os.path.join(os.path.dirname(fs[0]), "Fehlalarm_Panda_%s.zip" % os.path.splitext(os.path.basename(fs[0]))[0])
    how = P.zip_password(fs, dst, "panda")
    print("Gepackt (%s): %s" % (how, dst))
    print("Passwort: panda")
    print("Diese ZIP an den Panda-/WatchGuard-Support schicken (Fehlalarm melden). Text und Ablauf: Handbuch, Kapitel Code-Signatur.")
    return 0


def cmd_signtool(args):
    print("signtool: %s" % P.load_signtool())
    return 0


CMDS = {"zertifikat": cmd_zertifikat, "testzertifikat": cmd_testzertifikat, "setup": cmd_setup, "datei": cmd_datei,
        "pruefen": cmd_pruefen, "panda": cmd_panda, "signtool-laden": cmd_signtool}
MENU = [("1", "Zertifikat waehlen", "zertifikat"), ("2", "Testzertifikat erstellen (nur dieser PC)", "testzertifikat"),
        ("3", "Setup signiert neu bauen (EXE, Setup, Deinstaller)", "setup"), ("4", "Datei signieren", "datei"),
        ("5", "Signatur pruefen", "pruefen"), ("6", "Fehlalarm fuer Panda packen", "panda"),
        ("7", "signtool von Microsoft laden", "signtool-laden")]


def status():
    cfg = P.cfg_load()
    st = P.find_signtool()
    print("Zertifikat : %s" % (cfg.get("name") or cfg.get("thumb") or "noch keins gewaehlt"))
    print("Signieren  : %s" % (st or "PowerShell (signtool nicht gefunden - Menuepunkt 7 laedt es)"))


def main():
    global QUIET
    print("INIT PA_Signieren v%s" % VERSION)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    QUIET = "--ohne-pause" in sys.argv
    if args:
        c = args[0].lower()
        if c not in CMDS:
            print("Unbekannter Befehl %s. Moeglich: %s" % (c, ", ".join(CMDS)))
            return 1
        return CMDS[c](args[1:])
    while True:
        print("")
        print("PA SchemaCAD - Code-Signatur")
        status()
        print("")
        for k, t, _ in MENU:
            print("  %s  %s" % (k, t))
        print("  0  Ende")
        r = ask("Wahl: ", "0")
        if r in ("", "0"):
            return 0
        hit = [m for m in MENU if m[0] == r]
        if not hit:
            continue
        try:
            CMDS[hit[0][2]]([])
        except Exception as e:
            print("FEHLER: %s" % e)


def run():
    try:
        rc = main()
    except Exception as e:
        print("FEHLER: %s" % e)
        rc = 1
    if getattr(sys, "frozen", False) and len(sys.argv) > 1 and "--ohne-pause" not in sys.argv:
        try:
            input("\nEnter zum Beenden ...")
        except EOFError:
            pass
    return rc


if __name__ == "__main__":
    sys.exit(run())
