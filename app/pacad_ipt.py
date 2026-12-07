# ==========================================================================
# PA CAD - pacad_ipt.py
# Version : 5.3.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Autodesk-Inventor-Dateien lesen (ohne Inventor):
#           *.ipt  Bauteil      -> Koerper (exakte Geometrie aus dem ASM/ACIS-Kern der Datei)
#           *.iam  Baugruppe    -> Liste der Bauteile mit Lage
#           iProperties, Vorschaubild
#           Der Leser fuer das Dateiformat ist das freie Projekt "InventorLoader"
#           von Jens M. Plonka (GPL v2, Ordner ivl/loader). PA CAD stellt ihm in
#           ivl/shim einen kleinen Ersatz fuer die FreeCAD-Module bereit und laesst
#           die Geometrie als STEP ausgeben, die dann der eigene Kern liest.
# ==========================================================================
import os
import sys
import shutil
import tempfile
import traceback
import types

VERSION = "5.3.0"
HERE = os.path.dirname(os.path.abspath(__file__))
_ready = {}


class IptError(Exception):
    pass


def _dirs():
    for base in (os.path.join(HERE, "ivl"), os.environ.get("PA_CAD_IVL", "")):
        if base and os.path.isfile(os.path.join(base, "loader", "Acis.py")):
            return os.path.join(base, "loader"), os.path.join(base, "shim")
    raise IptError("Der Inventor-Leser fehlt (Ordner ivl neben dem Programm).")


def available():
    try:
        _dirs()
        return True
    except IptError:
        return False


def _load():
    """import InventorLoader once, with the stand-in modules in front of everything"""
    if _ready:
        return _ready
    loader, shim = _dirs()
    if os.name == "nt" and sys.version_info[:2] == (3, 12):     # Zstandard for Inventor 2027+ (bundled Python)
        try:
            import zstandard  # noqa
        except ImportError:
            sys.path.append(os.path.join(os.path.dirname(loader), "win_cp312"))
    for p in (loader, shim):
        if p in sys.path:
            sys.path.remove(p)
        sys.path.insert(0, p)
    # modules of the stand-in must win against anything else of the same name
    for name in ("FreeCAD", "FreeCADGui", "Part", "ImportGui", "xlrd"):
        m = sys.modules.get(name)
        if m is not None and not str(getattr(m, "__file__", "")).startswith(shim):
            del sys.modules[name]
    stub = types.ModuleType("importerFreeCAD")       # the feature based importer needs FreeCAD itself
    stub.FreeCADImporter = object
    sys.modules["importerFreeCAD"] = stub
    import FreeCAD
    import importerUtils as U
    import Import_IPT as I
    import importerSAT
    import Acis
    import Acis2Step
    for mod in (U, I):
        mod.chooseImportStrategy = lambda: U.STRATEGY_STEP
        mod.chooseImportStrategyAcis = lambda: U.STRATEGY_STEP
    I.dumpiProperties = lambda *a: None
    I.dumpRSeDB = lambda *a: None
    I.dumpRevisionInfo = lambda *a: None
    U.Thumbnail.__str__ = lambda self: "thumbnail"
    _ready.update(FreeCAD=FreeCAD, U=U, I=I, SAT=importerSAT, Acis=Acis, A2S=Acis2Step)
    return _ready


def _set_dump(mods, folder):
    def sdf(_f):
        mods["U"]._dump_folder = folder
    for k in ("U", "I", "SAT"):
        mods[k].setDumpFolder = sdf
    mods["U"]._dump_folder = folder


def _props(model):
    """iProperties -> flat dict of the ones PA CAD uses"""
    out = {}
    try:
        for setname, props in model.iProperties.items():
            for _num, val in props.items():
                name, v = val[0], val[1]
                if isinstance(v, (str, int, float)) and str(v).strip():
                    out["%s" % name] = v
    except Exception:
        pass
    return out


def _version(path):
    """Inventor release of the file (e.g. 2023) or None; raises IptError if it is no Inventor file"""
    _load()                                   # puts the bundled olefile on the path
    from olefile import OleFileIO, isOleFile
    if not isOleFile(path):
        raise IptError("Keine Inventor-Datei (kein OLE-Container).")
    m = _load()
    ole = OleFileIO(path)
    try:
        for e in ole.listdir(streams=True, storages=False):
            if e[-1] == "RSeDb":
                ver, _i = m["I"].getVersionInfo(ole.openstream(e).read(), 20)
                return ver.major + 1996 if ver.major >= 11 else ver.major
    finally:
        ole.close()
    raise IptError("Keine Inventor-Datei (RSeDb fehlt).")


def read_raw(path):
    """Parse an Inventor file. -> dict(model, steps=[step file], tmp, errors, version)
    The caller removes tmp when done."""
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise IptError("Datei nicht gefunden: %s" % path)
    ver = _version(path)
    if ver is not None and ver < 2010:
        raise IptError("Die Datei stammt aus Inventor %s - gelesen wird ab Inventor 2010." % ver)
    m = _load()
    U, I, SAT, Acis, A2S, FC = m["U"], m["I"], m["SAT"], m["Acis"], m["A2S"], m["FreeCAD"]
    tmp = tempfile.mkdtemp(prefix="pacad_ivl_")
    _set_dump(m, tmp)
    del FC.Console.errors[:]
    U.setInventorFile(path)
    try:
        ole = I.checkVersion(path)
        if ole is None:
            raise IptError("Die Inventor-Version dieser Datei wird nicht gelesen.")
        I.read(ole)
    except IptError:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    except Exception as e:
        shutil.rmtree(tmp, ignore_errors=True)
        raise IptError("Datei nicht lesbar: %s" % (str(e) or e.__class__.__name__))
    model = U.getModel() if hasattr(U, "getModel") else I.getModel()
    steps, errors = [], []
    brep = None
    try:
        brep = model.getBRep()
    except Exception:
        pass
    for asm in (getattr(brep, "AcisList", None) or []):
        try:
            Acis.setReader(asm.SAT)
            bodies = SAT.resolveNodes(asm.SAT)
            if not bodies:
                continue
            stp = A2S.export(asm.SAT.name, asm.SAT.header, bodies)
            if stp and os.path.isfile(stp):
                steps.append(stp)
        except Exception as e:
            errors.append("%s: %s" % (e.__class__.__name__, e))
            errors.append(traceback.format_exc()[-1200:])
        finally:
            try:
                Acis.setReader(None)
            except Exception:
                pass
    return {"model": model, "steps": steps, "tmp": tmp, "errors": errors, "version": ver, "props": _props(model),
            "log": list(FC.Console.errors)}


def _solidify(shape):
    """shells of a STEP result -> solids where the shell is closed"""
    import cadquery as cq
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.ShapeFix import ShapeFix_Solid, ShapeFix_Shape
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.TopoDS import TopoDS
    from OCP.TopAbs import TopAbs_SHELL
    out = []
    todo = list(shape.Solids())
    free_shells = [s for s in shape.Shells()] if not todo else []
    for sh in free_shells:
        try:
            w = sh.wrapped
            if not sh.Closed() if hasattr(sh, "Closed") else False:
                sew = BRepBuilderAPI_Sewing(1e-3)
                sew.Add(w)
                sew.Perform()
                r = sew.SewedShape()
                if r.ShapeType() == TopAbs_SHELL:
                    w = TopoDS.Shell_s(r)
            fx = ShapeFix_Solid()
            sol = fx.SolidFromShell(TopoDS.Shell_s(w))
            g = GProp_GProps()
            BRepGProp.VolumeProperties_s(sol, g)
            if g.Mass() < 0:
                sol.Reverse()
            s = cq.Solid(sol)
            if s.isValid() and abs(s.Volume()) > 1e-9:
                todo.append(s)
            else:
                out.append(sh)
        except Exception:
            out.append(sh)
    return todo, out


def read_ipt(path):
    """-> dict(solids=[cq.Solid], shells=[open shells], props, version, errors, name)"""
    import cadquery as cq
    raw = read_raw(path)
    solids, shells, errors = [], [], list(raw["errors"])
    try:
        for stp in raw["steps"]:
            try:
                res = cq.importers.importStep(stp)
                for v in res.vals():
                    so, sh = _solidify(v)
                    solids += so
                    shells += sh
            except Exception as e:
                errors.append("STEP: %s" % e)
    finally:
        shutil.rmtree(raw["tmp"], ignore_errors=True)
    return {"solids": solids, "shells": shells, "props": raw["props"], "version": raw["version"], "errors": errors,
            "log": raw["log"], "name": os.path.splitext(os.path.basename(path))[0]}


# --------------------------------------------------------------------------
# Baugruppen (*.iam): Vorkommen mit Lage und Datei
# --------------------------------------------------------------------------
_U16 = None


def _strings16(d, minlen=3):
    import re
    global _U16
    if _U16 is None:
        _U16 = {}
    rx = _U16.get(minlen)
    if rx is None:
        rx = _U16[minlen] = re.compile(b"(?:[\\x20-\\x7e\\xa0-\\xff]\\x00){%d,}" % minlen)
    return [(mm.start(), mm.group().decode("utf-16-le")) for mm in rx.finditer(d)]


def _matrix(d, i):
    """Inventor's packed 4x4 matrix: two 16 bit masks, then only the values that are not 0 / 1 / -1.
    -> (rows 3x4 with translation in mm, next offset) or None"""
    import struct
    if i + 4 > len(d):
        return None
    d1, d2 = struct.unpack_from("<HH", d, i)
    i += 4
    m = [[0.0] * 4 for _ in range(4)]
    for row in range(4):
        for col in range(4):
            b = 1 << (col + 4 * row)
            if d2 & b == 0:
                if d1 & b == 0:
                    if i + 8 > len(d):
                        return None
                    v, = struct.unpack_from("<d", d, i)
                    i += 8
                else:
                    v = 1.0
            else:
                v = 0.0 if d1 & b == 0 else -1.0
            m[row][col] = v
    if m[3] != [0.0, 0.0, 0.0, 1.0]:
        return None
    # must be a rotation (or mirror) with a sane translation
    for r in range(3):
        n = sum(m[r][c] ** 2 for c in range(3))
        if abs(n - 1.0) > 1e-4 or abs(m[r][3]) > 1e7:
            return None
    return [m[r][:3] + [m[r][3] * 10.0] for r in range(3)], i


def _occ_node(d):
    """occurrence node of the assembly definition -> (path of occurrence ids, matrix, document id) or None
    path = (id,) for a component of this assembly, (parent, ..., id) for one inside a sub-assembly
    (then the matrix is the position in THIS assembly)."""
    import struct
    if len(d) < 30 or struct.unpack_from("<I", d, 6)[0] != 0x30000002:
        return None
    depth, a, b = struct.unpack_from("<III", d, 10)
    if not (1 <= depth <= 12):
        return None
    # up to 2017: depth, depth, 0, parents, id        later: depth, x, y, parents, id
    base = 22
    off = base + 4 * (depth - 1) + 4
    if off + 4 > len(d):
        return None
    path = struct.unpack_from("<%dI" % depth, d, base)
    if not all(0 < x < 100000 for x in path):
        return None
    r = _matrix(d, off)
    if r is None:
        return None
    mat, end = r
    # behind the matrix: u32 0, name of the view representation (len32 + UTF-16), two document ids
    if end + 8 > len(d):
        return None
    ln, = struct.unpack_from("<I", d, end + 4)
    u = end + 8 + 2 * ln
    if ln > 200 or u + 32 > len(d):
        return None
    return tuple(path), mat, d[u:u + 16]


def _refs(ole):
    """UFRxDoc -> (list of referenced file paths, raw bytes, strings)"""
    try:
        d = ole.openstream(["UFRxDoc"]).read()
    except Exception:
        return [], b"", []
    ss = _strings16(d, 3)
    paths = []
    for _o, s in ss:
        low = s.lower()
        k = max(low.rfind(".ipt"), low.rfind(".iam"))
        if k > 0 and ("\\" in s or "/" in s):
            s = s[:k + 4]
            if s not in paths:
                paths.append(s)
    return paths, d, ss


def find_file(ref, base_dir, extra_dirs=()):
    """referenced Inventor file -> existing path or None (original path, then by name near the assembly)"""
    if ref and os.path.isfile(ref):
        return ref
    name = ref.replace("\\", "/").split("/")[-1]
    dirs = [base_dir] + list(extra_dirs)
    for dd in dirs:
        p = os.path.join(dd, name)
        if os.path.isfile(p):
            return p
    # same relative tail (…/Sub/part.ipt)
    parts = ref.replace("\\", "/").split("/")
    for n in (2, 3):
        if len(parts) > n:
            p = os.path.join(base_dir, *parts[-n:])
            if os.path.isfile(p):
                return p
    low = name.lower()
    seen = 0
    for root in (base_dir, os.path.dirname(base_dir)):
        for dp, dn, fn in os.walk(root):
            seen += 1
            if seen > 4000:
                break
            dn[:] = [x for x in dn if not x.startswith(".") and x.lower() not in ("oldversions",)]
            for x in fn:
                if x.lower() == low:
                    return os.path.join(dp, x)
    return None


def read_iam(path):
    """-> dict(occ=[{name, id, T (3x4, mm), ref, file}], props, version, missing=[names], errors, name)"""
    import struct
    _load()
    from olefile import OleFileIO
    path = os.path.abspath(path)
    m = _load()
    import importerSegment as SG
    rawnodes = []
    orig = SG.SegmentReader.HandleBlock

    def hb(self, node):
        try:
            t = node.typeName
            if t in ("216B3A55", "767A2031", "232792BC", "FDCD32FE"):
                rawnodes.append((t, bytes(node.data), node.index))
        except Exception:
            pass
        return orig(self, node)
    SG.SegmentReader.HandleBlock = hb
    try:
        raw = read_raw(path)
    finally:
        SG.SegmentReader.HandleBlock = orig
    shutil.rmtree(raw["tmp"], ignore_errors=True)
    ole = OleFileIO(path)
    try:
        paths, ufr, ustr = _refs(ole)
    finally:
        ole.close()
    stems = {}
    for p in paths:
        stems.setdefault(os.path.splitext(p.replace("\\", "/").split("/")[-1])[0].lower(), p)
    # occurrence names from the browser: "<name>:<n>" and the occurrence id behind the entry class
    names = {}
    for t, d, _ix in rawnodes:
        if t != "767A2031":
            continue
        ss = _strings16(d, 2)
        ci = next((i for i, (_o, s) in enumerate(ss) if s.startswith("Am") and s.endswith("InstEntry")), None)
        if not ci:
            continue
        nm, cls = ss[ci - 1][1], ss[ci]
        occ = None
        brx = d.rfind("BRx".encode("utf-16-le"))
        if brx >= 12:
            occ, = struct.unpack_from("<I", d, brx - 8)
        if occ is not None and 0 < occ < 100000:
            names[occ] = (nm, cls[1])
    occs, missing, done, nested = [], [], set(), {}
    base = os.path.dirname(path)
    placed = {}
    # 1) reference segment: one record per component with its position and document id (all releases)
    docs = {}
    for t, d, ix in rawnodes:
        if t == "FDCD32FE" and len(d) >= 46:
            occ, = struct.unpack_from("<I", d, 8)
            docs[ix] = (occ, d[30:46])
    for t, d, ix in rawnodes:
        if t != "232792BC" or len(d) < 14:
            continue
        ref = struct.unpack_from("<I", d, 6)[0] & 0x7FFFFFFF
        if ref not in docs:
            continue
        off = 14 if struct.unpack_from("<I", d, 10)[0] == 0x00000203 else 10
        r = _matrix(d, off)
        if r is None:
            continue
        occ, uid = docs[ref]
        if 0 < occ < 100000:
            placed.setdefault(occ, (r[0], uid))
    # 2) definition segment: the same positions, and those of components inside sub-assemblies
    for t, d, _ix in rawnodes:
        if t != "216B3A55":
            continue
        r = _occ_node(d)
        if r is None:
            continue
        pth, mat, uid = r
        if len(pth) > 1:
            nested.setdefault(pth, mat)
        else:
            placed.setdefault(pth[0], (mat, uid))
    ids = sorted(names) if names else sorted(placed)
    for occ in ids:
        mat, uid = placed.get(occ, (None, b""))
        nm, cls = names.get(occ, ("", ""))
        ref = None
        # 1) by the document id in UFRxDoc: the file stem stands next to it
        if uid and ufr:
            pos = ufr.find(uid)
            while pos >= 0 and ref is None:
                near = [(abs(o - pos), s) for o, s in ustr if abs(o - pos) < 700 and s.lower() in stems]
                if near:
                    ref = stems[min(near)[1].lower()]
                pos = ufr.find(uid, pos + 1)
        # 2) by the occurrence name ("name:1", imported: "name_1")
        if ref is None and nm:
            for cand in (nm.rsplit(":", 1)[0], nm.rsplit("_", 1)[0], nm):
                ref = ref or stems.get(cand.lower())
        fn = find_file(ref, base) if ref else None
        if fn is None and nm:
            for ext in (".ipt", ".iam"):
                fn = fn or find_file(nm.rsplit(":", 1)[0] + ext, base)
        if not nm:
            nm = "%s:%d" % (os.path.splitext(os.path.basename(ref or "Bauteil"))[0], occ)
        if fn is None:
            missing.append(nm)
        occs.append({"name": nm, "id": occ, "T": mat, "ref": ref, "file": fn, "kind": cls})
    occs.sort(key=lambda o: o["id"])
    return {"occ": occs, "nested": nested, "props": raw["props"], "version": raw["version"], "missing": missing,
            "errors": raw["errors"], "refs": paths, "name": os.path.splitext(os.path.basename(path))[0],
            "browser": len(names)}


def _mul(A, B):
    """3x4 * 3x4"""
    out = []
    for r in range(3):
        row = [sum(A[r][k] * B[k][c] for k in range(3)) for c in range(3)]
        row.append(sum(A[r][k] * B[k][3] for k in range(3)) + A[r][3])
        out.append(row)
    return out


IDENT = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]


def flatten(path, _cache=None, _depth=0):
    """Assembly with all sub-assemblies resolved.
    -> dict(parts=[{name, file (ipt) or None, T, level}], missing, unplaced, version, props, name, errors)"""
    cache = _cache if _cache is not None else {}
    top = read_iam(path)
    parts, missing, unplaced, errors = [], [], [], list(top["errors"])

    def walk(asm, pre, T0, pids, level, root):
        for o in asm["occ"]:
            pth = tuple(pids) + (o["id"],)
            T = None
            if level > 0 and pth in root["nested"]:
                T = root["nested"][pth]                # position stored by the top assembly
            elif o["T"] is not None:
                T = _mul(T0, o["T"]) if T0 is not None else None
            name = pre + o["name"]
            f = o["file"]
            if f and f.lower().endswith(".iam") and level < 8:
                key = os.path.abspath(f).lower()
                if key not in cache:
                    try:
                        cache[key] = read_iam(f)
                    except Exception as e:
                        cache[key] = None
                        errors.append("%s: %s" % (os.path.basename(f), e))
                sub = cache[key]
                if sub is None:
                    missing.append(name)
                    continue
                walk(sub, name + " / ", T if T is not None else (T0 if o["T"] is None else None), pth, level + 1, root)
                continue
            if f is None:
                missing.append(name)
            if T is None:
                unplaced.append(name)
                T = T0 if T0 is not None else IDENT
            parts.append({"name": name, "file": f, "T": T, "level": level})
    walk(top, "", IDENT, (), 0, top)
    return {"parts": parts, "missing": missing, "unplaced": unplaced, "version": top["version"], "props": top["props"],
            "name": top["name"], "errors": errors}


# --------------------------------------------------------------------------
# Zeichnung / Praesentation (*.idw, *.ipn, Inventor-*.dwg): nur das gezeigte Modell
# --------------------------------------------------------------------------
def referenced_models(path):
    """files (ipt/iam) an Inventor drawing or presentation refers to, existing ones only"""
    _load()                                   # puts the bundled olefile on the path
    from olefile import OleFileIO, isOleFile
    if not isOleFile(path):
        return []
    ole = OleFileIO(path)
    try:
        paths, _d, _ss = _refs(ole)
    finally:
        ole.close()
    out = []
    base = os.path.dirname(os.path.abspath(path))
    for r in paths:
        f = find_file(r, base)
        if f and f not in out:
            out.append(f)
    out.sort(key=lambda f: 0 if f.lower().endswith(".iam") else 1)
    return out


# --------------------------------------------------------------------------
# Umwandlung fuer PA CAD: Hilfsprozess, Zwischenspeicher, Dokumente
# --------------------------------------------------------------------------
EXT_PART = ".ipt"
EXT_ASM = ".iam"
EXT_REF = (".idw", ".ipn")
FILTER = "Inventor (*.ipt *.iam *.idw *.ipn)"


def cache_dir():
    d = os.path.join(os.path.expanduser("~"), ".pa_cad", "inventor")
    os.makedirs(d, exist_ok=True)
    return d


def _key(path):
    import hashlib
    st = os.stat(path)
    raw = "%s|%d|%d|%s" % (os.path.abspath(path).lower(), int(st.st_mtime), st.st_size, VERSION)
    return hashlib.sha1(raw.encode("utf-8", "replace")).hexdigest()[:20]


def _convert_one(path):
    """IPT -> BREP file in the cache. -> info dict (brep, solids, shells, props, version, errors)"""
    import json
    import cadquery as cq
    base = os.path.join(cache_dir(), _key(path))
    r = read_ipt(path)
    bodies = list(r["solids"]) + list(r["shells"])
    info = {"solids": len(r["solids"]), "shells": len(r["shells"]), "version": r["version"],
            "props": {k: v for k, v in r["props"].items() if isinstance(v, (str, int, float))},
            "errors": [e for e in r["errors"] if len(e) < 300][:5], "brep": None}
    if bodies:
        shape = bodies[0] if len(bodies) == 1 else cq.Compound.makeCompound(bodies)
        shape.exportBrep(base + ".brep")
        info["brep"] = base + ".brep"
    with open(base + ".json", "w", encoding="utf-8") as fh:
        json.dump(info, fh)
    return info


def _cached(path):
    import json
    try:
        base = os.path.join(cache_dir(), _key(path))
        with open(base + ".json", "r", encoding="utf-8") as fh:
            info = json.load(fh)
        if info.get("brep") and not os.path.isfile(info["brep"]):
            return None
        return info
    except Exception:
        return None


def _child(files, progress, done):
    """convert in a separate process: a crash of the geometry kernel cannot take PA CAD down"""
    import subprocess
    import json
    job = os.path.join(tempfile.mkdtemp(prefix="pacad_job_"), "job.json")
    with open(job, "w", encoding="utf-8") as fh:
        json.dump(files, fh)
    kw = {}
    if os.name == "nt":
        kw["creationflags"] = 0x08000000        # no console window
    exe = sys.executable
    if os.name == "nt" and os.path.basename(exe).lower() == "pythonw.exe":
        alt = os.path.join(os.path.dirname(exe), "python.exe")
        exe = alt if os.path.isfile(alt) else exe
    p = subprocess.Popen([exe, os.path.abspath(__file__), "--batch", job], stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, **kw)
    cur = None
    for raw in p.stdout:
        line = raw.decode("utf-8", "replace").strip()
        if line.startswith("@START "):
            cur = line[7:]
            if progress:
                progress(len(done), os.path.basename(cur))
        elif line.startswith("@DONE "):
            f = line[6:]
            done[f] = _cached(f) or {"error": "Umwandlung ohne Ergebnis"}
            cur = None
        elif line.startswith("@FAIL "):
            f, _s, msg = line[6:].partition("|")
            done[f] = {"error": msg or "nicht lesbar"}
            cur = None
    p.wait()
    shutil.rmtree(os.path.dirname(job), ignore_errors=True)
    if cur is not None and cur not in done:
        done[cur] = {"error": "Der Geometriekern ist an dieser Datei abgestürzt."}
    return p.returncode


def convert_parts(files, progress=None):
    """[ipt path] -> {path: info}. info has "brep" (file) or "error". progress(n_done, name) may raise to cancel."""
    out = {}
    todo = []
    for f in files:
        f = os.path.abspath(f)
        if f in out or f in todo:
            continue
        hit = _cached(f)
        if hit is not None:
            out[f] = hit
        else:
            todo.append(f)
    if not todo:
        return out
    if getattr(sys, "frozen", False):               # single EXE: no interpreter to start
        for f in todo:
            if progress:
                progress(len(out), os.path.basename(f))
            try:
                out[f] = _convert_one(f)
            except Exception as e:
                out[f] = {"error": str(e) or e.__class__.__name__}
        return out
    rounds = 0
    while todo and rounds < len(files) + 2:
        rounds += 1
        done = {}
        try:
            _child(todo, (lambda n, name: progress(len(out) + n, name)) if progress else None, done)
        except OSError:
            for f in todo:
                try:
                    done[f] = _convert_one(f)
                except Exception as e:
                    done[f] = {"error": str(e) or e.__class__.__name__}
        if not done:                                 # helper did not even start on a file
            for f in todo:
                out[f] = {"error": "Der Hilfsprozess für Inventor-Dateien ist nicht gestartet."}
            break
        out.update(done)
        todo = [f for f in todo if f not in out]
    return out


MAT_WORDS = [
    (("1.4571", "316ti"), "Edelstahl 1.4571"),
    (("1.4404", "316l"), "Edelstahl 1.4404"),
    (("1.4401", "316"), "Edelstahl 1.4401"),
    (("1.4301", "304 ", "v2a"), "Edelstahl 1.4301"),
    (("edelstahl", "stainless", "rostfrei", "1.4307", "304", "inox"), "Edelstahl 1.4307"),
    (("s355", "st52"), "Stahl S355J2"),
    (("gusseisen", "cast iron", "grauguss", "gjl", "gg-"), "Gusseisen EN-GJL-250"),
    (("7075",), "Aluminium EN AW-7075 T6"),
    (("5083",), "Aluminium EN AW-5083 H111"),
    (("5754", "almg3"), "Aluminium EN AW-5754 H22"),
    (("6082",), "Aluminium EN AW-6082 T6"),
    (("6061",), "Aluminium EN AW-6061 T6"),
    (("6063",), "Aluminium EN AW-6063 T6"),
    (("6060",), "Aluminium EN AW-6060 T66"),
    (("almg5", "5019"), "Aluminium AlMg5 (EN AW-5019 H112)"),
    (("alu",), "Aluminium AlMg1 (EN AW-5005 H14)"),
    (("messing", "brass"), "Messing CuZn39Pb3"),
    (("bronze",), "Bronze CuSn8 (R450)"),
    (("kupfer", "copper"), "Kupfer Cu-ETP (hart, R240)"),
    (("titan",), "Titan Grade 2"),
    (("pvc",), "Kunststoff PVC-U (hart)"),
    (("abs",), "Kunststoff ABS"),
    (("pmma", "acryl", "plexi"), "Kunststoff PMMA (Acrylglas)"),
    (("polycarbonat", "polycarbonate", "makrolon"), "Kunststoff PC"),
    (("pom", "delrin", "acetal"), "Kunststoff POM-C"),
    (("nylon", "polyamid", "pa6", "pa 6"), "Kunststoff PA 6 (konditioniert)"),
    (("polyprop", "pp-h"), "Kunststoff PP-H"),
    (("ptfe", "teflon"), "Kunststoff PTFE"),
    (("peek",), "Kunststoff PEEK"),
    (("pe-hd", "hdpe", "polyeth", "kunststoff", "plastic"), "Kunststoff PE-HD"),
    (("gummi", "rubber", "epdm"), "Gummi EPDM 70 Shore A"),
    (("eiche", "oak"), "Holz Eiche"),
    (("buche", "beech"), "Holz Buche"),
    (("holz", "wood", "fichte", "pine", "spruce"), "Holz Fichte"),
    (("glas", "glass"), "Glas Floatglas"),
    (("beton", "concrete"), "Beton C25/30"),
    (("stahl", "steel"), "Stahl S235JR"),
]


def material_of(props):
    """Inventor material name -> PA CAD material or None (v6.0.0: first the library by name / number, then key words)"""
    name = str(props.get("Material", "")).lower()
    try:
        import pacad_model as _M
        hit = _M.MAT.find(name, _M.MATERIALS) if _M.MAT else None
        if hit and hit != _M.NO_MATERIAL:
            return hit
    except Exception:
        _M = None
    for words, mat in MAT_WORDS:
        if any(w in name for w in words):
            if _M is not None and mat not in _M.MATERIALS:
                continue
            return mat
    return None


def _meta(meta, props, stem, src, ver):
    meta["benennung"] = str(props.get("Description") or props.get("Title") or stem)[:80]
    pn = str(props.get("PartNumber") or stem)
    meta["zeichnungsnr"] = pn[:60]
    mat = material_of(props)
    if "werkstoff" in meta:
        try:
            import pacad_model as _M
            none = _M.NO_MATERIAL
        except Exception:
            none = None
        if mat:
            meta["werkstoff"] = mat
        elif none:
            meta["werkstoff"] = none                    # unknown Inventor material: nothing is assumed
    note = "Aus Inventor%s: %s" % ((" %s" % ver) if ver else "", os.path.basename(src))
    if props.get("Material") and not mat:
        note += " - Material in Inventor: %s" % props.get("Material")
    meta["bemerkung"] = note


def part_document(path, progress=None):
    """IPT -> (pacad_model.Document with one feature "Import", report dict)"""
    import base64
    import pacad_model as M
    path = os.path.abspath(path)
    info = convert_parts([path], progress)[path]
    if info.get("error"):
        raise IptError(info["error"])
    if not info.get("brep"):
        raise IptError("In der Datei ist kein Körper gespeichert (leeres Bauteil oder nur Skizzen).")
    stem = os.path.splitext(os.path.basename(path))[0]
    d = M.Document()
    d.params = []
    f = M.Document.new_feature("Import", "Inventor " + stem)
    f["p"]["file"] = os.path.basename(path)
    with open(info["brep"], "rb") as fh:
        f["brep"] = base64.b64encode(fh.read()).decode("ascii")
    d.features = [f]
    _meta(d.meta, info.get("props", {}), stem, path, info.get("version"))
    return d, {"solids": info["solids"], "shells": info["shells"], "version": info.get("version"),
               "material": info.get("props", {}).get("Material", "")}


def _safe(name):
    bad = '<>:"/\\|?*'
    return "".join("_" if ch in bad else ch for ch in name).strip(" .") or "Teil"


def target_dir(path):
    """folder for the converted assembly: beside the Inventor file, else in the user's documents"""
    stem = os.path.splitext(os.path.basename(path))[0]
    for base in (os.path.dirname(os.path.abspath(path)), os.path.join(os.path.expanduser("~"), "Documents", "PA CAD"),
                 tempfile.gettempdir()):
        d = os.path.join(base, _safe(stem) + " (PA CAD)")
        try:
            os.makedirs(d, exist_ok=True)
            t = os.path.join(d, ".schreibtest")
            open(t, "w").close()
            os.remove(t)
            return d
        except OSError:
            continue
    raise IptError("Kein Ordner zum Speichern der umgewandelten Baugruppe gefunden.")


def _edited(pacad):
    """True if a converted part was changed in PA CAD (more than the one imported body)"""
    import json
    try:
        with open(pacad, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        fs = d.get("features", [])
        return not (len(fs) == 1 and fs[0].get("type") == "Import") or bool(d.get("drawing"))
    except Exception:
        return False


def existing_assembly(path):
    """PA CAD assembly made from this Inventor assembly earlier, or None"""
    stem = os.path.splitext(os.path.basename(path))[0]
    for base in (os.path.dirname(os.path.abspath(path)), os.path.join(os.path.expanduser("~"), "Documents", "PA CAD")):
        p = os.path.join(base, _safe(stem) + " (PA CAD)", _safe(stem) + ".pacadasm")
        if os.path.isfile(p):
            return p
    return None


def assembly_document(path, out_dir=None, progress=None):
    """IAM -> PA CAD assembly on disk (parts as *.pacad, assembly as *.pacadasm).
    -> (path of the assembly file, report dict)"""
    import pacad_model as M
    import pacad_asm as A
    path = os.path.abspath(path)
    flat = flatten(path)
    files = []
    for p in flat["parts"]:
        if p["file"] and p["file"].lower().endswith(".ipt") and os.path.abspath(p["file"]) not in files:
            files.append(os.path.abspath(p["file"]))
    if not files:
        raise IptError("Zu dieser Baugruppe wurde kein Bauteil gefunden.\n\nDie IPT-Dateien müssen im Ordner der "
                       "Baugruppe (oder in Unterordnern) liegen. Fehlend:\n" + "\n".join(flat["missing"][:15]))
    total = len(files)
    res = convert_parts(files, (lambda n, name: progress(n, total, name)) if progress else None)
    out_dir = out_dir or target_dir(path)
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(path))[0]
    made, failed, surfaces, kept = {}, [], [], []
    used = set()
    for f in files:
        info = res.get(f) or {"error": "nicht umgewandelt"}
        name = os.path.splitext(os.path.basename(f))[0]
        if info.get("error") or not info.get("brep"):
            failed.append("%s: %s" % (os.path.basename(f), info.get("error") or "kein Körper"))
            continue
        try:
            d, rep = part_document(f)
        except Exception as e:
            failed.append("%s: %s" % (os.path.basename(f), e))
            continue
        if rep["shells"]:
            surfaces.append(os.path.basename(f))
        fn = _safe(name)
        k = 2
        while fn.lower() in used:
            fn = "%s_%d" % (_safe(name), k)
            k += 1
        used.add(fn.lower())
        dst = os.path.join(out_dir, fn + ".pacad")
        if os.path.isfile(dst) and _edited(dst):
            kept.append(os.path.basename(dst))          # the user's own changes win
        else:
            d.save(dst)
        made[f] = dst
    if not made:
        raise IptError("Kein Bauteil der Baugruppe ließ sich umwandeln:\n" + "\n".join(failed[:15]))
    a = A.AsmDoc()
    _meta(a.meta, flat.get("props", {}), stem, path, flat.get("version"))
    count = {}
    n = 0
    for p in flat["parts"]:
        src = os.path.abspath(p["file"]) if p["file"] else None
        if src not in made:
            continue
        T = p["T"]
        base = p["name"].split(" / ")[-1]
        base = base.rsplit(":", 1)[0] if ":" in base else base
        count[base] = count.get(base, 0) + 1
        a.comps.append({"id": a.next, "name": "%s:%d" % (base, count[base]), "file": made[src],
                        "T": [float(x) for row in T for x in row], "fixed": True, "visible": True,
                        "color": n % len(A.COLORS)})
        a.next += 1
        n += 1
    dst = os.path.join(out_dir, _safe(stem) + A.EXT)
    a.save(dst)
    return dst, {"parts": n, "files": len(made), "failed": failed, "missing": flat["missing"],
                 "unplaced": flat["unplaced"], "surfaces": surfaces, "version": flat.get("version"), "folder": out_dir, "kept": kept}


def report_text(rep):
    """short German summary of assembly_document's report for a message box"""
    t = ["%d Komponenten aus %d Bauteildateien übernommen%s." % (
        rep["parts"], rep["files"], (" (Inventor %s)" % rep["version"]) if rep.get("version") else "")]
    t.append("Gespeichert in:\n%s" % rep["folder"])
    if rep["missing"]:
        t.append("Datei nicht gefunden (%d):\n  %s" % (len(rep["missing"]), "\n  ".join(rep["missing"][:12])))
    if rep["failed"]:
        t.append("Nicht umgewandelt (%d):\n  %s" % (len(rep["failed"]), "\n  ".join(rep["failed"][:12])))
    if rep["unplaced"]:
        t.append("Lage nicht gefunden, liegt im Ursprung (%d):\n  %s" % (len(rep["unplaced"]), "\n  ".join(rep["unplaced"][:12])))
    if rep.get("kept"):
        t.append("Von dir geändert, deshalb nicht neu eingelesen (%d):\n  %s" % (len(rep["kept"]), "\n  ".join(rep["kept"][:12])))
    if rep["surfaces"]:
        t.append("Enthält offene Flächen statt Volumen (%d):\n  %s" % (len(rep["surfaces"]), "\n  ".join(rep["surfaces"][:12])))
    t.append("Alle Komponenten sind fixiert (wie in Inventor abgelegt). Abhängigkeiten werden nicht übernommen.")
    return "\n\n".join(t)


def _main(argv):
    import json
    if len(argv) >= 3 and argv[1] == "--batch":
        with open(argv[2], "r", encoding="utf-8") as fh:
            files = json.load(fh)
        for f in files:
            print("@START " + f, flush=True)
            try:
                _convert_one(f)
                print("@DONE " + f, flush=True)
            except Exception as e:
                print("@FAIL %s|%s" % (f, (str(e) or e.__class__.__name__).replace("\n", " ")[:300]), flush=True)
        return 0
    print("PA CAD Inventor-Leser %s" % VERSION)
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(_main(sys.argv))


# --------------------------------------------------------------------------
# v5.9.0: ACIS bodies from DWG files (3DSOLID / BODY / REGION / SURFACE) -> bodies
# --------------------------------------------------------------------------
def acis_to_shapes(datas, progress=None):
    """datas: list of ACIS records as read from a DWG: either a list of SAT text lines or
    ('ACIS BinaryFile', hex string). Returns (shapes, errors) - one shape (or None) per record."""
    import pacad_io as IO
    m = _load()
    SAT, Acis, A2S, FC = m["SAT"], m["Acis"], m["A2S"], m["FreeCAD"]
    tmp = tempfile.mkdtemp(prefix="pacad_acis_")
    _set_dump(m, tmp)
    shapes, errors = [], []
    try:
        for i, data in enumerate(datas):
            if progress:
                progress(i, len(datas))
            shape = None
            try:
                binary = len(data) >= 2 and str(data[0]).startswith("ACIS BinaryFile")
                fn = os.path.join(tmp, "k%d.%s" % (i, "sab" if binary else "sat"))
                if binary:
                    with open(fn, "wb") as fh:
                        fh.write(b"ACIS BinaryFile" + bytes.fromhex("".join(str(x) for x in data[1:])))
                else:
                    with open(fn, "w", encoding="latin-1", errors="replace") as fh:
                        fh.write("\n".join(str(x) for x in data) + "\n")
                del FC.Console.errors[:]
                ok = SAT.readBinary(fn) if binary else SAT.readText(fn)
                reader = Acis.getReader()
                if ok and reader is not None:
                    bodies = SAT.resolveNodes(reader)
                    stp = A2S.export(reader.name, reader.header, bodies) if bodies else None
                    if stp and os.path.isfile(stp):
                        import cadquery as cq
                        parts = []
                        for v in cq.importers.importStep(stp).vals():
                            so, sh = _solidify(v)        # closed shells become real solids (volume, mass, cuts)
                            parts += list(so) + list(sh)
                        if parts:
                            shape = parts[0] if len(parts) == 1 else cq.Compound.makeCompound(parts)
            except Exception as e:
                errors.append("%s: %s" % (e.__class__.__name__, str(e)[:200]))
            finally:
                try:
                    Acis.setReader(None)
                except Exception:
                    pass
            shapes.append(shape)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return shapes, errors
