# ==========================================================================
# PA CAD - pacad_dienst.py
# Version : 5.1.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : CAD-Kern als Dienst fuer PA Rechnung (ohne Fenster).
#           Start:  PA_CAD.exe --dienst --port 8791 --schluessel ABC --eltern 1234
#           PA Rechnung startet den Dienst selbst und spricht nur ueber
#           127.0.0.1 mit ihm. Der Dienst baut Bauteile und Baugruppen mit dem
#           echten Kern (OpenCascade), liefert Netz fuer die 3D-Ansicht,
#           Masse, Stueckliste, Kalkulation und exportiert Dateien.
#           Er endet, wenn PA Rechnung endet oder nach 30 Minuten ohne Auftrag.
# ==========================================================================
import os
import sys
import json
import time
import base64
import shutil
import tempfile
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "5.1.0"
LOCK = threading.Lock()
STATE = {"last": time.time(), "key": "", "parent": 0}
IDLE_S = 1800


def _mods():
    import pacad_model as M
    import pacad_link as L
    return M, L


def _clean(o):
    """make results JSON-safe (tuples, numpy numbers, nan)"""
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, float):
        return o if o == o and abs(o) != float("inf") else 0.0
    if isinstance(o, (str, int, bool)) or o is None:
        return o
    try:
        return float(o)
    except Exception:
        return str(o)


def schema():
    M, _L = _mods()
    ft = {}
    for name, spec in M.FEATURE_TYPES.items():
        ft[name] = {"solid": bool(spec.get("solid")), "profile": bool(spec.get("profile")), "sketch": bool(spec.get("sketch")),
                    "fixed_op": spec.get("fixed_op", ""),
                    "params": [{"key": it[0], "label": it[1], "kind": it[2], "default": it[3], "choices": list(it[4]) if len(it) > 4 else []}
                               for it in spec["params"]]}
    return {"ok": True, "version": VERSION, "features": ft, "ops": list(M.OPS), "materials": {k: dict(v) for k, v in M.MATERIALS.items()},
            "default_material": M.DEFAULT_MATERIAL, "presets": M.PRESETS}


def _netz(shape):
    """triangles and edge lines for the 3D view; finer than the phone viewer so small holes stay round"""
    _M, L = _mods()
    if shape is None:
        return L.mesh_data(None)
    bb = shape.BoundingBox()
    diag = max(bb.DiagonalLength, 1.0)
    import math
    V, N = [], []
    tol = max(0.02, diag * 0.0006)
    for face in shape.Faces():
        try:
            verts, tris = face.tessellate(tol, 0.12)
        except Exception:
            continue
        for a, b, c in tris:
            p1, p2, p3 = verts[a], verts[b], verts[c]
            ux, uy, uz = p2.x - p1.x, p2.y - p1.y, p2.z - p1.z
            vx, vy, vz = p3.x - p1.x, p3.y - p1.y, p3.z - p1.z
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            for q in (p1, p2, p3):
                V += [round(q.x, 3), round(q.y, 3), round(q.z, 3)]
                N += [round(nx / ln, 3), round(ny / ln, 3), round(nz / ln, 3)]
    out = L.mesh_data(shape, tol)
    out["v"], out["n"] = V, N
    return out


def _load_part(doc, folder, name="bauteil.pacad"):
    M, _L = _mods()
    p = os.path.join(folder, name)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False)
    return M.Document.load(p)


def build_part(job):
    M, L = _mods()
    tmp = tempfile.mkdtemp(prefix="pacad_dienst_")
    try:
        doc = _load_part(job.get("doc") or {}, tmp)
        b = M.Builder(doc)
        shape, errors, perr = b.rebuild()
        out = {"ok": True, "art": "teil", "fehler": {str(k): str(v) for k, v in errors.items()}, "param_fehler": _clean(perr),
               "leer": shape is None}
        env, values, _e = doc.eval_params()
        out["param_werte"] = _clean(values)
        mp = M.mass_properties(shape, doc.material()["rho"]) if shape is not None else None
        out["masse"] = _clean({k: mp[k] for k in ("volume_mm3", "area_mm2", "mass_kg", "center", "bbox")}) if mp else None
        try:
            out["koerper"] = _clean(b.bom())
        except Exception as e:
            out["koerper"] = []
            out["hinweis"] = "Stueckliste: %s" % e
        try:
            out["kalk"] = _clean(L.kalkulation(doc, mp))
        except Exception as e:
            out["kalk"] = None
            out["hinweis"] = "Kalkulation: %s" % e
        if job.get("netz", True):
            out["netz"] = _netz(shape)
        d = doc.to_dict()
        d["version"] = (job.get("doc") or {}).get("version") or d["version"]
        out["doc"] = _clean(d)
        if job.get("export") and shape is not None:
            out["datei"] = _export(shape, job["export"], tmp)
        return out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_asm(job):
    M, L = _mods()
    import pacad_asm as A
    tmp = tempfile.mkdtemp(prefix="pacad_dienst_")
    try:
        for rel, d in (job.get("teile") or {}).items():
            rel = os.path.basename(str(rel))
            with open(os.path.join(tmp, rel), "w", encoding="utf-8") as fh:
                json.dump(d, fh, ensure_ascii=False)
        doc = dict(job.get("doc") or {})
        for c in doc.get("comps") or []:
            rel = os.path.basename(str(c.get("rel") or c.get("file") or "").replace("\\", "/"))
            c["rel"] = rel
            c["file"] = os.path.join(tmp, rel)
        p = os.path.join(tmp, "baugruppe" + A.EXT)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False)
        a = A.AsmDoc.load(p)
        errs = {}
        for c, s, e in a.parts():
            if e:
                errs[str(c.get("name") or c.get("id"))] = e
        shape = a.compound()
        out = {"ok": True, "art": "baugruppe", "fehler": errs, "leer": shape is None, "param_fehler": {}, "param_werte": {}}
        if shape is not None:
            bb = shape.BoundingBox()
            cm = a.center_of_mass()
            out["masse"] = _clean({"mass_kg": a.mass(), "center": cm or (0, 0, 0), "volume_mm3": shape.Volume(), "area_mm2": 0,
                                   "bbox": (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)})
        else:
            out["masse"] = None
        rows = a.bom()
        out["koerper"] = _clean([{k: r.get(k) for k in ("pos", "name", "descr", "file", "length", "mass", "qty")} for r in rows])
        out["kalk"] = None
        if job.get("netz", True):
            out["netz"] = _netz(shape)
        if job.get("export") and shape is not None:
            out["datei"] = _export(shape, job["export"], tmp)
        return out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _export(shape, fmt, tmp):
    import pacad_io as IO
    fmt = "." + str(fmt).lower().lstrip(".")
    p = os.path.join(tmp, "export" + fmt)
    IO.write_3d(shape, p)
    with open(p, "rb") as fh:
        return {"format": fmt, "b64": base64.b64encode(fh.read()).decode("ascii")}


def handle(path, job):
    if path == "/ping":
        return {"ok": True, "version": VERSION, "programm": os.environ.get("PA_CAD_VERSION", VERSION)}
    if path == "/schema":
        return schema()
    if path == "/bau":
        return build_asm(job) if job.get("art") == "baugruppe" else build_part(job)
    if path == "/ende":
        threading.Timer(0.3, lambda: os._exit(0)).start()
        return {"ok": True}
    return {"ok": False, "error": "unbekannter Auftrag"}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _out(self, code, obj):
        raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        if self.headers.get("X-Schluessel", "") != STATE["key"]:
            return self._out(403, {"ok": False, "error": "kein Zugriff"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            job = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}
            STATE["last"] = time.time()
            with LOCK:
                res = handle(self.path, job)
            STATE["last"] = time.time()
            self._out(200, res)
        except Exception as e:
            self._out(200, {"ok": False, "error": str(e) or e.__class__.__name__, "trace": traceback.format_exc()[-1500:]})


def _alive(pid):
    if not pid:
        return True
    if os.name == "nt":
        try:
            import ctypes
            h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))   # PROCESS_QUERY_LIMITED_INFORMATION
            if not h:
                return False
            code = ctypes.c_ulong()
            ok = ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
            ctypes.windll.kernel32.CloseHandle(h)
            return bool(ok) and code.value == 259                            # STILL_ACTIVE
        except Exception:
            return True
    try:
        os.kill(int(pid), 0)
        return True
    except OSError:
        return False


def _watch():
    while True:
        time.sleep(5)
        if not _alive(STATE["parent"]) or time.time() - STATE["last"] > IDLE_S:
            os._exit(0)


def _keep_start_state():
    """the starter counts starts of a freshly installed version until its window is up -
    a start as service must not count (otherwise the version would be locked)"""
    try:
        import pacad_update as U
        st = U.load_state()
        pend = st.get("pending")
        if pend and int(pend.get("tries", 0)) > 0:
            pend["tries"] = int(pend["tries"]) - 1
            U.save_state(st)
    except Exception:
        pass


def _arg(name, default=""):
    a = sys.argv
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default


def main():
    _keep_start_state()
    port = int(_arg("--port", "8791"))
    STATE["key"] = _arg("--schluessel", "")
    STATE["parent"] = int(_arg("--eltern", "0") or 0)
    _mods()                                   # load the kernel now, so the first job is fast
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=_watch, daemon=True).start()
    print("INIT pacad_dienst v%s - CAD-Kern auf 127.0.0.1:%d" % (VERSION, port))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
