# -*- coding: utf-8 -*-
# PA CAD - Produktkey_eintragen.py
# Version : 7.5.1
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : maker's tool - writes the product key for PY-PACAD into pacad_key.py (four swapped parts) and
#           1. rebuilds the update file PA_CAD_v<version>.pcupdate beside it,
#           2. builds PA_CAD_Setup_v<version>_mit_Produktkey.exe from the setup beside it (the key travels
#              at the end of the setup; the setup writes it into the installation),
#           3. writes the key into an existing installation on this computer (program folder and an
#              already installed update of the same version), so nothing has to be reinstalled.
#           Without the key the licence key check of PA CAD is not active.
#           v7.5.1: setup with product key, installation patched as well.
# Start   : Produktkey_eintragen.bat  (or: python Produktkey_eintragen.py [product key])
import os
import re
import sys
import glob
import json
import zipfile
import hashlib

VERSION = "7.5.1"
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


def strip_key(data):
    """setup bytes without an already attached product key"""
    if data.endswith(MAGIC):
        try:
            n = int(data[-18:-8]) - 1000000000
            if 0 < n < 65536:
                return data[:-(18 + n)]
        except ValueError:
            pass
    return data


def setup_with_key(src_exe, keysrc, out_exe):
    with open(src_exe, "rb") as f:
        data = strip_key(f.read())
    pay = keysrc.encode("utf-8")
    tmp = out_exe + ".neu"
    with open(tmp, "wb") as f:
        f.write(data)
        f.write(pay)
        f.write(b"%010d" % (1000000000 + len(pay)))
        f.write(MAGIC)
    os.replace(tmp, out_exe)


def write_file(path, src):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(src)


def installed_targets(ver):
    """pacad_key.py of the installation on this computer: program folder and installed update of version ver"""
    out = []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\PA CAD Setup") as k:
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
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    up = newest(os.path.join(root, "PA_CAD_v*.pcupdate"), r"PA_CAD_v([\d.]+)\.pcupdate$")
    st = newest(os.path.join(root, "PA_CAD_Setup_v*.exe"), r"PA_CAD_Setup_v([\d.]+)\.exe$")
    if not up and not st:
        print("FEHLER: weder PA_CAD_v*.pcupdate noch PA_CAD_Setup_v*.exe im Ordner %s" % root)
        return 1
    key = (sys.argv[1] if len(sys.argv) > 1 else input("Produkt-Key fuer PY-PACAD einfuegen und Enter: ")).strip()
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

    # 2. setup with the key
    if st:
        out = os.path.join(root, "PA_CAD_Setup_v%s_mit_Produktkey.exe" % st[0])
        setup_with_key(st[1], src, out)
        with open(out, "rb") as f:
            f.seek(-18, 2)
            tail = f.read()
        ok = tail.endswith(MAGIC)
        print("2. Setup mit Produkt-Key erzeugt: %s (%.1f MB)%s" % (os.path.basename(out), os.path.getsize(out) / 1e6,
                                                                   "" if ok else "  - FEHLER beim Schreiben"))
        if not ok:
            return 1
    else:
        print("2. Kein PA_CAD_Setup_v*.exe im Ordner - kein Setup erzeugt.")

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
        print("3. Keine PA-CAD-Installation auf diesem Rechner gefunden - nichts geaendert.")
    print("")
    print("Jetzt: eigenen Lizenzschluessel fuer PY-PACAD ausstellen und in PA CAD eingeben (Hilfe > Lizenzschluessel).")
    print("Neue Rechner: PA_CAD_Setup_v%s_mit_Produktkey.exe installieren - die Update-Datei muss dann nicht extra eingespielt werden." % ver)
    return 0


if __name__ == "__main__":
    sys.exit(main())
