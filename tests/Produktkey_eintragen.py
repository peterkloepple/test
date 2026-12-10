# -*- coding: utf-8 -*-
# PA SchemaCAD - Produktkey_eintragen.py
# Version : 1.2.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : maker's tool - writes the product key for PY-SCHEMACAD into pacad_key.py (four swapped parts) and
#           1. rebuilds the update file PA_SchemaCAD_v<version>.pscupdate beside it,
#           2. makes the setup beside it (PA_SchemaCAD_Setup_v<version>.exe) a setup with the key - like the
#              other programs: the setup in the folder is replaced (the key travels at the end of the setup,
#              the setup writes it into the installation),
#           3. writes the key into an existing installation on this computer (program folder and an
#              already installed update of the same version), so nothing has to be reinstalled.
#           Without the key the licence key check of PA SchemaCAD is not active.
#           1.2.0: the key block stands IN FRONT of a code signature; a signed setup is signed again after
#                  the key is written (certificate of PA_Signieren, same folder) - the signature stays valid.
# Start   : Produktkey_eintragen.exe or .bat  (or: python Produktkey_eintragen.py [product key] [folder])
import os
import re
import sys
import glob
import json
import zipfile
import hashlib

import pa_sign as P

VERSION = "1.2.0"
MAGIC = b"PFAKEY01"


def patch(src, key):
    """source of pacad_key.py with the product key written in (parts C, A, D, B)"""
    n = len(key) // 4
    a, b, c, d = key[:n], key[n:2 * n], key[2 * n:3 * n], key[3 * n:]
    m = re.search(r"KEY_PARTS = \[\n(.*?)\n\]", src, re.S)
    if not m or "KEY_ORDER = [2, 4, 1, 3]" not in src:
        raise ValueError("pacad_key.py hat nicht den erwarteten Aufbau (KEY_PARTS / KEY_ORDER).")
    new = 'KEY_PARTS = [\n    "%s",   # part C\n    "%s",   # part A\n    "%s",   # part D\n    "%s",   # part B\n]' % (c, a, d, b)
    return src[:m.start()] + new + src[m.end():]


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def newest(pattern, rx):
    best = None
    for p in glob.glob(pattern):
        m = re.search(rx, os.path.basename(p))
        if m and (best is None or vtuple(m.group(1)) > vtuple(best[0])):
            best = (m.group(1), p)
    return best


def setup_with_key(src_exe, keysrc, out_exe):
    """setup with the key block (in front of a signature); returns True if the original was signed"""
    with open(src_exe, "rb") as f:
        raw = f.read()
    was_signed = P.signed_end(raw) != len(raw)
    data = P.key_attach(P.key_strip(raw), keysrc)
    tmp = out_exe + ".neu"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, out_exe)
    return was_signed


def write_file(path, src):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(src)


def installed_targets(ver):
    """pacad_key.py of the installation on this computer: program folder and installed update of version ver"""
    out = []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\PA SchemaCAD Setup") as k:
            prog = winreg.QueryValueEx(k, "Programm")[0]
            try:
                daten = winreg.QueryValueEx(k, "Daten")[0]
            except OSError:
                daten = ""
    except Exception:
        return out
    if prog:
        out.append(os.path.join(prog, "pacad_key.py"))
    if daten:
        out.append(os.path.join(daten, "Programm", "v" + ver, "pacad_key.py"))
    return [p for p in out if os.path.isfile(p)]


def main():
    print("INIT Produktkey_eintragen v%s" % VERSION)
    here = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    folder = next((x for x in args if os.path.isdir(x.strip('"'))), None)
    cands = [folder.strip('"')] if folder else [os.path.dirname(here), here]
    root = up = st = None
    while True:
        for r in cands:
            up = newest(os.path.join(r, "PA_SchemaCAD_v*.pscupdate"), r"PA_SchemaCAD_v([\d.]+)\.pscupdate$")
            st = newest(os.path.join(r, "PA_SchemaCAD_Setup_v*.exe"), r"PA_SchemaCAD_Setup_v([\d.]+)\.exe$")
            if up or st:
                root = r
                break
        if root:
            break
        print("Im Ordner %s liegen weder PA_SchemaCAD_v*.pscupdate noch PA_SchemaCAD_Setup_v*.exe." % cands[0])
        r = input("Lieferordner von PA SchemaCAD (mit Setup und Update-Datei) hier hineinziehen und Enter (leer = Ende): ").strip().strip('"')
        if not r:
            return 1
        cands = [r]
    print("Lieferordner: %s" % root)
    keys = [x for x in args if not os.path.isdir(x.strip('"'))]
    key = (keys[0] if keys else input("Produkt-Key fuer PY-SCHEMACAD einfuegen und Enter: ")).strip()
    if not re.fullmatch(r"[0-9a-fA-F]+", key) or len(key) < 32 or len(key) % 4:
        print("FEHLER: Der Produkt-Key besteht nur aus den Zeichen 0-9 und a-f (ueblich 64 Zeichen). Bitte vollstaendig kopieren.")
        return 1
    if not key.strip("0"):
        print("FEHLER: Das ist der Platzhalter, kein Produkt-Key.")
        return 1
    key = key.lower()
    ver = (up or st)[0]

    # source of pacad_key.py: update file, else program folder
    base = None
    if up:
        with zipfile.ZipFile(up[1]) as zi:
            base = zi.read("pacad_key.py").decode("utf-8")
    elif os.path.isfile(os.path.join(root, "Programm", "pacad_key.py")):
        with open(os.path.join(root, "Programm", "pacad_key.py"), encoding="utf-8") as fh:
            base = fh.read()
    if base is None and st:                      # setup that already carries a key (also when signed)
        with open(st[1], "rb") as fh:
            base = P.key_read(fh.read())
    if base is None:                             # built-in copy of pacad_key.py of this version
        import base64
        import zlib
        base = zlib.decompress(base64.b64decode(VORLAGE)).decode("utf-8")
    if base is None:
        print("FEHLER: pacad_key.py nicht gefunden (weder in der Update-Datei noch im Ordner Programm).")
        return 1
    src = patch(base, key)

    # 1. update file
    if up:
        tmp = up[1] + ".neu"
        with zipfile.ZipFile(up[1]) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            info = json.loads(zi.read("update.json").decode("utf-8"))
            data = src.encode("utf-8")
            info["files"]["pacad_key.py"] = hashlib.sha256(data).hexdigest()
            for it in zi.infolist():
                if it.filename == "update.json":
                    continue
                zo.writestr(it, data if it.filename == "pacad_key.py" else zi.read(it.filename))
            zo.writestr("update.json", json.dumps(info, indent=1, ensure_ascii=False))
        os.replace(tmp, up[1])
        print("1. Update-Datei mit Produkt-Key:  %s" % os.path.basename(up[1]))
    else:
        print("1. Keine Update-Datei im Ordner - uebersprungen.")

    # 2. setup with the key (the setup in the folder is replaced, like with the other programs)
    if st:
        out = st[1]
        was_signed = setup_with_key(st[1], src, out)
        sig = ""
        if was_signed or P.cfg_load().get("thumb"):
            try:
                P.sign(out)
                ok_, txt = P.verify(out)
                sig = "\n   Signatur: " + txt
            except Exception as e:
                sig = ("\n   ACHTUNG: nicht neu signiert (%s).\n   Das Setup ist jetzt OHNE Signatur - SimplySign verbinden und "
                       "Entwicklung\\PA_Signieren > 4 Datei signieren." % e)
        with open(out, "rb") as f:
            got = P.key_read(f.read())
        ok = got is not None and got.rstrip("\n") == src.rstrip("\n")
        print("2. Setup neu gebaut (mit Produkt-Key): %s (%.1f MB)%s%s" % (os.path.basename(out), os.path.getsize(out) / 1e6,
                                                                     "" if ok else "  - FEHLER beim Schreiben", sig))
        if not ok:
            return 1
    else:
        print("2. Kein PA_SchemaCAD_Setup_v*.exe im Ordner - kein Setup erzeugt.")

    # program folder of this delivery
    prog = os.path.join(root, "Programm", "pacad_key.py")
    if os.path.isfile(prog):
        write_file(prog, src)

    # 3. installation on this computer
    done = []
    for p in installed_targets(ver):
        try:
            write_file(p, src)
            done.append(p)
        except OSError as e:
            print("   Konnte nicht schreiben: %s (%s)" % (p, e))
    if done:
        print("3. Installation auf diesem Rechner aktualisiert:")
        for p in done:
            print("   " + p)
    else:
        print("3. Keine PA-SchemaCAD-Installation auf diesem Rechner gefunden - nichts geaendert.")
    print("")
    print("Jetzt: eigenen Lizenzschluessel fuer PY-SCHEMACAD ausstellen und in PA SchemaCAD eingeben (Hilfe > Lizenzschluessel).")
    print("Neue Rechner: PA_SchemaCAD_Setup_v%s.exe aus diesem Ordner installieren - die Update-Datei muss dann nicht extra eingespielt werden." % ver)
    return 0


# pacad_key.py of PA SchemaCAD 1.1.1 (placeholder key), used when neither update file nor program folder is there
VORLAGE = (
    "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"
)


def run():
    try:
        rc = main()
    except Exception as e:                       # show the reason instead of a window that just closes
        print("FEHLER: %s" % e)
        rc = 1
    if getattr(sys, "frozen", False) and not any(a == "--ohne-pause" for a in sys.argv):
        try:
            input("\nEnter zum Beenden ...")
        except EOFError:
            pass
    return rc


if __name__ == "__main__":
    sys.exit(run())
