# -*- coding: utf-8 -*-
# ============================================================================
# PA Schematic - Werkzeug: Produkt-Key eintragen
# Version : 1.0.1
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
# Traegt den Produkt-Key fuer PY-PASCHEMATIC (aus Pfeiffer_Lizenz_Keygen bzw. der App PA Lizenz)
# in PA_Schematic_v<Version>.py ein - in vier vertauschten Teilen - und baut die Update-Datei
# PA_Schematic_v<Version>.psupdate neu und danach die Setup.exe (PA_Schematic_Setup_bauen.py).
# Danach ist die Lizenzpruefung scharf.
# Aufruf: PA_Schematic_Produktkey_eintragen.bat   (oder: python PA_Schematic_Produktkey_eintragen.py [KEY])
# ============================================================================
import os, re, sys, random, subprocess

VERSION = "1.0.1"


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def main():
    print("[INIT] PA_Schematic_Produktkey_eintragen v%s" % VERSION)
    here = os.path.dirname(os.path.abspath(__file__))
    c = [n for n in os.listdir(here) if re.fullmatch(r"PA_Schematic_v\d+(\.\d+){1,3}\.py", n)]
    if not c:
        print("FEHLER: keine Datei PA_Schematic_v<Version>.py in diesem Ordner.")
        return 1
    src = os.path.join(here, max(c, key=vtuple))
    key = (sys.argv[1] if len(sys.argv) > 1 else input("Produkt-Key fuer PY-PASCHEMATIC (64 Zeichen): ")).strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", key) or not key.strip("0"):
        print("FEHLER: Das ist kein Produkt-Key (genau 64 Zeichen aus 0-9 und a-f).")
        return 1
    parts = [key[0:16], key[16:32], key[32:48], key[48:64]]          # A B C D
    pos = [0, 1, 2, 3]
    random.shuffle(pos)                                              # pos[i] = Teil auf Platz i
    order = [pos.index(i) + 1 for i in range(4)]                     # Plaetze von A, B, C, D (ab 1)
    code = open(src, encoding="utf-8").read()
    new_parts = "LIC_KEY_PARTS = [\n" + "".join('    "%s",   # Teil %s\n' % (parts[p], "ABCD"[p]) for p in pos) + "]\n"
    code2, n1 = re.subn(r"LIC_KEY_PARTS = \[\n(?:.*\n)*?\]\n", lambda m: new_parts, code, count=1)
    code2, n2 = re.subn(r"LIC_KEY_ORDER = \[[^\]]*\]", "LIC_KEY_ORDER = [%s]" % ", ".join(str(x) for x in order), code2, count=1)
    if n1 != 1 or n2 != 1:
        print("FEHLER: LIC_KEY_PARTS / LIC_KEY_ORDER in %s nicht gefunden." % os.path.basename(src))
        return 1
    with open(src, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(code2)
    print("Produkt-Key eingetragen: %s" % os.path.basename(src))
    tool = os.path.join(here, "PA_Schematic_Update_bauen.py")
    if os.path.isfile(tool):
        rc = subprocess.call([sys.executable, tool, src])
        if rc != 0:
            print("FEHLER: Update-Datei konnte nicht gebaut werden.")
            return 1
    else:
        print("Hinweis: PA_Schematic_Update_bauen.py fehlt - nur das Programm wurde geaendert.")
    print("Ab jetzt startet PA Schematic nur mit gueltigem Lizenzschluessel fuer PY-PASCHEMATIC.")
    setup = os.path.join(here, "PA_Schematic_Setup_bauen.py")
    if os.path.isfile(setup):
        print("\nSetup.exe wird mit dem eingetragenen Key neu gebaut ...")
        if subprocess.call([sys.executable, setup]) != 0:
            print("Das Setup konnte nicht gebaut werden - spaeter mit PA_Schematic_Setup_bauen.bat nachholen.")
            return 1
    else:
        print("Hinweis: PA_Schematic_Setup_bauen.py fehlt - die Setup.exe wurde nicht neu gebaut.")
    print("Fertig.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
