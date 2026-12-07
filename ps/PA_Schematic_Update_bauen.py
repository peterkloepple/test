# -*- coding: utf-8 -*-
# ============================================================================
# PA Schematic - Werkzeug: Update-Datei bauen
# Version : 1.2.0
# Autor   : T. Pfeiffer
# Baut aus PA_Schematic_v<Version>.py die Update-Datei PA_Schematic_v<Version>.psupdate.
# Aufruf im Ordner mit dem Programm:
#   python PA_Schematic_Update_bauen.py                       -> hoechste Version im Ordner
#   python PA_Schematic_Update_bauen.py PA_Schematic_v2.5.0.py "Text der Aenderungen"
# Der Aenderungstext kommt sonst aus aenderungen.txt (falls vorhanden).
# ============================================================================
import sys, os, re, json, ast, hashlib, zipfile, datetime

FORMAT = "PA-Schematic-Update"
MIN_LAUNCHER = "1.0.0"


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    args = sys.argv[1:]
    if args and args[0].lower().endswith(".py"):
        src = os.path.abspath(args.pop(0))
    else:
        c = [n for n in os.listdir(here) if re.fullmatch(r"PA_Schematic_v\d+(\.\d+){1,3}\.py", n)]
        if not c:
            sys.exit("FEHLER: keine Datei PA_Schematic_v<Version>.py gefunden.")
        src = os.path.join(here, max(c, key=lambda n: vtuple(n)))
    raw = open(src, "rb").read()
    code = raw.decode("utf-8")
    tree = ast.parse(code)
    m = re.search(r'^VERSION\s*=\s*"([^"]+)"', code, re.M)
    if not m:
        sys.exit("FEHLER: VERSION nicht gefunden.")
    ver = m.group(1)
    req = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            req.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            req.add(node.module.split(".")[0])
    req.discard("openpyxl")          # wird nur fuer den Excel-Export gebraucht und dort selbst geprueft
    req.discard("pypdf")             # nur fuer PDF-Links und Datenblaetter; das Programm prueft und holt ihn selbst
    log = " ".join(args).strip()
    if not log and os.path.isfile(os.path.join(os.path.dirname(src), "aenderungen.txt")):
        log = open(os.path.join(os.path.dirname(src), "aenderungen.txt"), encoding="utf-8").read().strip()
    name = os.path.basename(src)
    man = {"format": FORMAT, "app": "PA Schematic", "version": ver, "main": name,
           "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "author": "T. Pfeiffer", "min_launcher": MIN_LAUNCHER,
           "requires": sorted(req), "changelog": log or "Version %s" % ver,
           "files": [{"path": name, "sha256": hashlib.sha256(raw).hexdigest(), "size": len(raw)}]}
    extra = {}
    hb = os.path.join(os.path.dirname(src), "PA_Schematic_Handbuch.pdf")       # Handbuch kommt mit ins Update
    if os.path.isfile(hb):
        extra["PA_Schematic_Handbuch.pdf"] = open(hb, "rb").read()
    for fn in sorted(os.listdir(os.path.dirname(src) or ".")):                 # Lizenzvertrag kommt mit ins Update
        if fn == "LIZENZ.txt" or (fn.startswith("Lizenzvertrag_T_Pfeiffer") and fn.lower().endswith(".pdf")):
            extra[fn] = open(os.path.join(os.path.dirname(src), fn), "rb").read()
    vdir = os.path.join(os.path.dirname(src), "vorlagen_qsys")                 # Q-SYS-Vorlagen kommen mit ins Update
    if os.path.isdir(vdir):
        for fn in sorted(os.listdir(vdir)):
            if fn.lower().endswith(".qsys"):
                extra["vorlagen_qsys/" + fn] = open(os.path.join(vdir, fn), "rb").read()
    for n, data in extra.items():
        man["files"].append({"path": n, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)})
    out = os.path.join(os.path.dirname(src), "PA_Schematic_v%s.psupdate" % ver)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("update.json", json.dumps(man, indent=1, ensure_ascii=False))
        z.writestr(name, raw)
        for n, data in extra.items():
            z.writestr(n, data)
    print("Update-Datei: %s  (%d KB, Version %s)" % (out, os.path.getsize(out) // 1024, ver))


if __name__ == "__main__":
    main()
