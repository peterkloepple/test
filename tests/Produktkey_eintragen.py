# -*- coding: utf-8 -*-
# PA CAD - Produktkey_eintragen.py
# Version : 7.6.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : maker's tool - writes the product key for PY-PACAD into pacad_key.py (four swapped parts) and
#           1. rebuilds the update file PA_CAD_v<version>.pcupdate beside it,
#           2. makes the setup beside it (PA_CAD_Setup_v<version>.exe) a setup with the key - like the
#              other programs: the setup in the folder is replaced (the key travels at the end of the setup,
#              the setup writes it into the installation),
#           3. writes the key into an existing installation on this computer (program folder and an
#              already installed update of the same version), so nothing has to be reinstalled.
#           Without the key the licence key check of PA CAD is not active.
#           v7.5.1: setup with product key, installation patched as well.
#           v7.5.2: also as Produktkey_eintragen.exe (no Python needed, no PATH needed); the setup in the
#                   folder itself gets the key (no second file); finds the delivery folder beside / above
#                   the tool or asks for it (drag the folder into the window).
# Start   : Produktkey_eintragen.exe or .bat  (or: python Produktkey_eintragen.py [product key] [folder])
import os
import re
import sys
import glob
import json
import zipfile
import hashlib

VERSION = "7.6.0"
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
    here = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    folder = next((x for x in args if os.path.isdir(x.strip('"'))), None)
    cands = [folder.strip('"')] if folder else [os.path.dirname(here), here]
    root = up = st = None
    while True:
        for r in cands:
            up = newest(os.path.join(r, "PA_CAD_v*.pcupdate"), r"PA_CAD_v([\d.]+)\.pcupdate$")
            st = newest(os.path.join(r, "PA_CAD_Setup_v*.exe"), r"PA_CAD_Setup_v([\d.]+)\.exe$")
            if up or st:
                root = r
                break
        if root:
            break
        print("Im Ordner %s liegen weder PA_CAD_v*.pcupdate noch PA_CAD_Setup_v*.exe." % cands[0])
        r = input("Lieferordner von PA CAD (mit Setup und Update-Datei) hier hineinziehen und Enter (leer = Ende): ").strip().strip('"')
        if not r:
            return 1
        cands = [r]
    print("Lieferordner: %s" % root)
    keys = [x for x in args if not os.path.isdir(x.strip('"'))]
    key = (keys[0] if keys else input("Produkt-Key fuer PY-PACAD einfuegen und Enter: ")).strip()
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
    if base is None and st:                      # setup that already carries a key
        with open(st[1], "rb") as fh:
            fh.seek(0, 2)
            n_ = fh.tell()
            fh.seek(max(0, n_ - 70000))
            tail = fh.read()
        if tail.endswith(MAGIC):
            try:
                n = int(tail[-18:-8]) - 1000000000
                base = tail[-(18 + n):-18].decode("utf-8")
            except ValueError:
                pass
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
        setup_with_key(st[1], src, out)
        with open(out, "rb") as f:
            f.seek(-18, 2)
            tail = f.read()
        ok = tail.endswith(MAGIC)
        print("2. Setup neu gebaut (mit Produkt-Key): %s (%.1f MB)%s" % (os.path.basename(out), os.path.getsize(out) / 1e6,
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
    print("Neue Rechner: PA_CAD_Setup_v%s.exe aus diesem Ordner installieren - die Update-Datei muss dann nicht extra eingespielt werden." % ver)
    return 0


# pacad_key.py of PA CAD 7.6.0 (placeholder key), used when neither update file nor program folder is there
VORLAGE = (
    "eNq1Wut200qW/u+nqClWDtJpWzgB0mBwZkwSGhoSQpJzGDon4yVbJVsdWfLSJRcI/Sr9p5+h//RZa37wQPMK8+1dVbJkh4SePiPW"
    "wlGptOvbl9q30j3R+bEjxmkQJZOeKIuw84RGWvdE/ze7QOxgILYHO6Ij5v7YD4Zn6sqbX2H8Z5XlUZqInvi998hbx8igLKZpJjBy"
    "7ImDUEVhqDKMb6fzqyyaTAvhjF2x0d3YrE/wxCCOlThU42mhxHmajdTUjwuVeGK/LD6VyUQkZSZmUSHeRp9U8glzkjoB4bx9/afd"
    "/T95xWXheoS4zOZproAjjsYqGSsB0GI8VeMzkYaimKrFu3ZGfpUXaiacMM1mfiHO19tilgYlgK17+Md0F9eHCJyWhfDFuR9HAdM3"
    "cgpSlYskLURe+FnxDFOyMkmgIjHP0knmz0SUaywqaND0J36UCHWusisB4mBLXc4j3KQYAvtBQiJcAnLOsu+JNImvDOAcDIIDTWhU"
    "RnEBaENA89SlgrkkBdbJhZNeJOLV3mAb74qpn0/jaNRu0E5SMZ35Y/FAlCV4jGbzNAPLhRVMjCViF4bhJyKNA4Dc/c9dEfvjsxy2"
    "khW5FTYkkQR+FkDYo8zPrsACFnoDmfHVE/v+TF0PRrFfhtcHGaifFdcvoiSA7q+PokniF2XG0GiieSehP2FtqjPzo1j4QZCpvFqS"
    "1ZorBSHq5+N0BkwKbCQiTi8AduznymWqemWm+hFXZ2+vs7PTFk9xddY3Og/XRV+USRzBBI3ODEh64+Bj52AA6fK4AU3j8keJ15I0"
    "UW2RAlJ2EcEkSd4NqGQMgFYWZMe+3xuNeuNxLwh6SvXCUOOzIgBVUljn6NVg4/GmMycQ44KMry3kLTKUrvBzMVWXLPeDw3c7P20f"
    "ize7H3u0NgwmzNJZtSWGepcNoZ+JSoTT6cw1OTZyw63bFmPYf5QUKUMMyWArpa9vwsL9zB+DK1jaQLwQ24LeyYuUdDBSUAFpYhZd"
    "4jbNYDzargc5tAMB+jmrUVOE3vQdbEtNtal9Ulmq5+h9DTnuvzvG1JkKelpHej9iSqL3Yi4uqm1LvMAoRe5f5SJPhfMqikMltoyL"
    "ycfTuISOYN8a125SXETjsxjS/OWgEsdQQQCZDzF5I+yLiwwGUgPeFpmiDRjosXIe+PBwYRTDJCbRuZmaq6KckzBww2sFKo5484aa"
    "VZpEeB29jYdH9MLw/Pm5dsBbtK9d5mbuF5BGThtSXUZ5QV4He73w49gvMNX7bWOD8Qhpbv/KlP0L7tT+aXyLvSUZFNFMtVp7sMO3"
    "u8Ofdw+PXr/bx2aR7Gpliy30zfHw9Q4NWpOTLVjs8GBweHyE4ZMWuQHZXbpkG6P3WPxi++4pg7un7Nw95UXrlLG9O9zZPSRsG23x"
    "qC0QQh6e8qQ0j0j8vDcGbfGiLbbbYkc4650RnFDgtlo/7b99vff6eJc5Xjge2fowONwf7gw+Es8Pu63D3e1Xu9tvhnt8v9ntih/F"
    "OuC0WkOoGdbVF59leiZ74qUf57AzWajLArcyiRBfxUTNs1KFBeDLKAlTPPn85UurBcPo/IsXfAn0H6hQDI1nolzBcXsswAxGmyVC"
    "Su/PaZQ4lSpPIgSQ9VPYeiYi2gWVICEVpsZb2pKRUjJj4mKKbaS32sINkheA1cfxsrvAa3UUozSNnSZKLy+yaO7IrnTtwkOKfsN8"
    "6sPZDuE9HXa0s3yywFJzx8I5fLktNta7j9xaRBU+3JkCiwTIxE0OqkA6i/Jc71B4IAQzHasphpKLyC3mKESkTWhxF/5p85FenC7i"
    "uG9X8jRQnucF0UTlheO2FtPo/9+JkfzlEsYLq3E2HwGWpaxnRkkCf7NCcnQFt+aMxH+J7uXDTVbViFAzpN+xRJorGjHfQubx9goZ"
    "Xtz1IOiKltFDjvjnULxvC58DXFvMo6AtRjq8GXUABm2ea2NhJ99+4dT1kPOlgXIkZ82ygXpF7UuGsvSqtghAHcIWaFfuQ+EGeZyO"
    "/XgIcnnNfmspgFpNAtq17ITjFZ7AhCprmMTpyI8FL2bNQ68c6bSTll+YiOWpmk5gyEWd8l2RXS3mGgdNyV41llDqgwFvooqE2HYX"
    "00PhJGJrSzzqumJNbCCyiG5PLF33GBSSYMQnJBlIl0vVqk8gQJ4/n6skcGTPKE+udTcuJag6egnnCSw2cl3xA2zn5Ut34S4yynPh"
    "Qx0sMFHOpusaW1aXYzXHduIfON8Fn3M/z63o0tzjRBLYZQI/WU1qSKYmnbwcwRzGypCwF2UV/dpDD0m/cyIhNfBHzvYBfC1+xvk5"
    "3yVTeYoUyp9DPWqIt6H8/jFcc1uQw7Z/Ik7iWf9JuyXuusaZ4hgfxv4k73cvu090oCLPFhC8hkqoDsjTmEwMerlokCfZzrRsvRCP"
    "kT04mXT+vXfS7TwddF76nfD088aXjvv58ZfmEFjDSm5vBe0Mwpl5bNnYQZli1+zIDsmiJ92V+dDMjA2HckQYSO9G/uumM1sQ+bbm"
    "G9q3+5Wo1Pc/3+v9y6mlg1pisXt1tqkTyA4MMz3TGmsLCqfuM0rn8rq357Bsdy9IYUWiSKWLlDbsuF5s4s///OO/pXXGYUrh/Iu1"
    "VZIH3lzd3BBBfOXYgP8GSWktjf36K6WxAoMwRs5VpcHa0uKgxLhPhL18HkeFAw/q1gMPz3DFv/XF47uWXlmVCtEAuXyICZCceMnV"
    "dQPAt900yoWIXPrJpZUSm+YlGQWD0j4syodc4WEH/4ekZ0TRMmAeLoDr3c4/1h4b0pb0RPYMLKlx4d4ClKYYwhBjlQYs7i3shrlJ"
    "AKX0SxEMWYMkFKUxerlKxSBJgl4kwHdJfAeh4mgh74mafv07vNSnkhSOfga8rspQANmC1VnLXfKrjH2hhOg7oiwBwxwrtX/aFlCP"
    "oIqefP01LqBWpypqkbDNZoXg/NSVS6jI5skNlXE8o+IGjuiX4POjLx38v2H+lxbwnZh0eYwKpIR/m9UF1wDXANEIBOjIwEhsCePR"
    "Hx4Vz1Ge6saRY5DUQ9DPFPN2syzN/j/wIY+g0EPNIuRzTWhFGvhIWZCdocytzPxEFnAD8hRv0ctW1EzoOUL4XSYXKduII1RoaK2h"
    "4hxNFGGHd4F1DZEoGEEs6dMYE9kSNUioaDVD1q6s21/Nnb4fUsLWn1TWT71FymwnKMcxlFTboPI0DZAaOuUEVVlWSwwuSdzGvHvE"
    "u1MmIzXBOp8KJlr5H9TxVqx9URVyt5FCQv71b2XIAlgLxDG5a8Cp8Jr9STTbdSkbe4M0bqM+Qoq4ltforFBoitckIVVws/k43oLB"
    "G6009od5/7YNQm+SPw9pAhK9wFubeWsf5fduGbxvcWiUHIErjHq+LoY93XHBjL4N0/1qZr8WAzO0cRx5otvIpySqayso+e4Ne+30"
    "zDjsP+weHeweHh5LXrUptwaU36ao1lX9A+6cwRo041QfLhXWSGTR/Znq9NnewCdgC5Q59pX8C5UqEuNDdPEp71r0uKhxLt2qZvGr"
    "aruhWy5GUiRbjlm/LbgUQmLR18VQB+FB9xrDaTPpMiDDKXI/Im8D+h2ZetU0MNhy/1zV0rEGPPA889FTj7K84h83ZOgWMCGmttgQ"
    "BkG27d7Gm7yQKwzezBy44s6fc0Neh7pW/pLUMlzDEi1/I/O0QG0TG9Nc7kr2CNsKUXaHRlR8LlGrOmlBsmPTFZ35V3Qu0TPdU67R"
    "qM/SJvy6Z8+dWtNUYWq1hkQ1/wbfXLFmnQmb8Al1pU4NuAs/S27AZhuddkF0RArBhyBK927hFSs3WqGBk7NLcEfrdKXTY5BytKmj"
    "4YGISlvHJnqc5SyacbUJHDP1oYDb8Od245B7sUzdISKjz3n29deQz7fS8VQnQMI/K6LzSCGHc0zO1qGDklBNY0SXm+TKDT4r2Uzp"
    "mmW5YFlSqT5rQv1izKSm2hXMpghit9Dwdubd38bPvS8YfxChYTahmkMlRX+fT09mZV702bYXXOEp4jnc4hQHCdWBjz7p83Sjg94i"
    "y+rVbZ7zyTKpnQQsDvBwkDXmzciHaewSao/b2v/HCj5IrwDxWcutk+EeJEvaDwESth7QaVvWPKyozKOSvT6EuTqKArXpvS+2QcI2"
    "Hd4XN834EAUTKjbNJOf9DguvLd7//CK9fOtfgUHcvKrfvPVx9oLfgxgGcAzL2Q0iGj8o8+mLsijS5DtaDUK8HyD0RmNuOGibCLAN"
    "DQCjPTPuoSD+wE2G46iAa5XVefJyhSDtG9jueORsPumij77R1cOxT13MGmtOUD3w0E/T0nA0h458PoIWrmLVvx/ixLNDBHvrj+eX"
    "97f0+s8fjLbED8konz+riqO1/Pko25LfFoD8v55k30X3eY5AbQFTwy/r3QvDp2HXv7+1fAiuC7uV8mrpUNx7/oBo3rbqWq3OdG+T"
    "5cpaDk7MACP8+ivy0za2ihKcXceRCsl1XZQ40XN70ualbBwNk2v4E8VGcrBo19Msh080Rcrnyp09VMzXf8RFh7PHx9dr+fWP1dGw"
    "bLJSo/mSzhdfKdKY87R7E4/KWBEXUYZhO8Kmi8PJD5k/dxYJQ5NAbgzdNFbrZYsdX1CWphKBT08SUipEmLFGq9qkqmQc9Kfcnng+"
    "2oJdwlp1Oko5HOd4tITL2YYOHCqDcRQqHvmZlTumfIMF84Tk/Jo8KU5qsZNfUuvQeV94NH6kYjUuEBbVi6u9tMxvZB50GsNHBWID"
    "qvR1EyjgnPt1D2RkMp6zQVQ+x5FWHmfpPKKSTdqJBHM3IRiBw8Gc+a6ejuGFkPR5aGcmgOvE/mwU+L2Gg6JJ81EKP0yJp+aayZx0"
    "T7nTSJrTyb2VHLL9JYAHFKtRjJV0aDxXELnKLMr0jMjuqNAv46Im5SRdoaJ930gpUjUXFhSnzOpU70fq618r9iG/mrDH88boqqxr"
    "c5P0ptH0rKEtoxPMQRBn10s5NiKqM0nTQNc3izxA7we9NW/wV2v5/a0f7j3d/P3TZ8b1VCXUvYfdYP3xE2aXKBt24eEePX7oV4VU"
    "A8IwAYza6t/KqL4DWeVJV+B5NjWwVfdM7OEkLkEKgF1a6794xIhO8Gp9Zirv66nsv4zn5lXqRT2TJw3V89j2Ui5YEyVKpPop7J2S"
    "rCR/Q/lWDVXWgYUp/dYZInZhkVZOvs6CUfvSUlTLffsdewqA3bHa/A88nak5qycHS1BXpddIZ28OjPeQx6m5/XQJobz6jskm0Kv6"
    "MK0osuTbRFcTsHUdyy7MqMy6kJXnlB/9GX+4/0TGvqTXwBtSqYcf6ljgh9pJ+GGHxUXgGX2r08byZj4+MRk738j+yc4m1GfB+QFO"
    "fDlrX2TqOAGwH77xVzhtnRY3knb6KI1iUJWqcwY+oS/p0mQlE29m30WKiZjW1uUv3XOOfle1utz0oXrup/0/9ES97MI3gQitXJ5R"
    "RxCWWnzilC6r8lf+noLzs0X9dku9H63UaN+YpYV586mufuZNo+pAlt1q35ZPtbppEY2s8+XPnu4mzlbd0Di9XRXwFHlwdghTSYbc"
    "WGtqnT5gjO03l41vNdgSUILB+Q4SU92bojTHh4N0wuOLRF2AsHpW1WlRYU1jHOPTTt3MdoikPsC8D0vB94z8EKdOSRBH/BUZKMIg"
    "yNfQF2k4Agvwgea4JB+PtdArwgeV31OAHaNZmdXcatTUX3VSsaLZ2lOjHJbaQjer3g0TPGbkbvdGjUkt/yYZM+joYNI2UcocaFBS"
    "wvwQFDPmmaPmhRcCh/YZ71tn8emRHieY5KiG9Cp9NVKdJKxAug2OMa6i9b8UJkB2"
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
