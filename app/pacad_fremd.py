# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# ---------------------------------------------------------------------------
# PA CAD - pacad_fremd.py
# Version : 7.4.5
# Autor   : T. Pfeiffer
# Inhalt  : Leser fuer fremde Dateiformate: 3D-Netze (3DS, OBJ), CAD4U-Zeichnungen und
#           -Bloecke (RLF, BLK, SNP, LSY), Bilder
# ---------------------------------------------------------------------------
import os
import math
import struct


class FremdError(Exception):
    pass


# ---------------------------------------------------------------------------
# 3D Studio (*.3ds): chunk file - 0x4D4D main, 0x3D3D editor, 0x4000 object, 0x4100 mesh,
# 0x4110 vertices, 0x4120 faces. Vertices are stored in world coordinates.
# ---------------------------------------------------------------------------
def read_3ds(path):
    """-> [(name, [(x, y, z)], [(a, b, c)])]"""
    with open(path, "rb") as f:
        b = f.read()
    if len(b) < 6 or struct.unpack_from("<H", b, 0)[0] != 0x4D4D:
        raise FremdError("Keine 3DS-Datei")
    out = []
    scale = [1.0]

    def walk(p, end, name):
        while p + 6 <= end:
            cid, ln = struct.unpack_from("<HI", b, p)
            if ln < 6 or p + ln > end:
                break
            q = p + 6
            if cid in (0x4D4D, 0x3D3D):
                walk(q, p + ln, name)
            elif cid == 0x0100 and ln >= 10:
                scale[0] = struct.unpack_from("<f", b, q)[0] or 1.0
            elif cid == 0x4000:
                z = b.find(b"\x00", q, p + ln)
                nm = b[q:z].decode("cp1252", "replace")
                walk(z + 1, p + ln, nm)
            elif cid == 0x4100:
                mesh = {"v": [], "f": []}
                r = q
                while r + 6 <= p + ln:
                    c2, l2 = struct.unpack_from("<HI", b, r)
                    if l2 < 6 or r + l2 > p + ln:
                        break
                    if c2 == 0x4110:
                        n = struct.unpack_from("<H", b, r + 6)[0]
                        fl = struct.unpack_from("<%df" % (3 * n), b, r + 8)
                        mesh["v"] = [(fl[i], fl[i + 1], fl[i + 2]) for i in range(0, 3 * n, 3)]
                    elif c2 == 0x4120:
                        n = struct.unpack_from("<H", b, r + 6)[0]
                        sh = struct.unpack_from("<%dH" % (4 * n), b, r + 8)
                        mesh["f"] = [(sh[i], sh[i + 1], sh[i + 2]) for i in range(0, 4 * n, 4)]
                    r += l2
                if mesh["v"] and mesh["f"]:
                    out.append((name or "Objekt", mesh["v"], mesh["f"]))
            p += ln
    walk(0, len(b), "")
    if not out:
        raise FremdError("Die 3DS-Datei enthaelt kein Netz")
    return out


def read_obj(path):
    """Wavefront OBJ -> [(name, vertices, faces)] (polygons become triangle fans)"""
    vs, groups, cur = [], [], None
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[0] == "v" and len(t) >= 4:
                try:
                    vs.append((float(t[1]), float(t[2]), float(t[3])))
                except ValueError:
                    pass
            elif t[0] in ("o", "g"):
                cur = [" ".join(t[1:]) or "Objekt", []]
                groups.append(cur)
            elif t[0] == "f" and len(t) >= 4:
                if cur is None:
                    cur = ["Objekt", []]
                    groups.append(cur)
                idx = []
                for w in t[1:]:
                    try:
                        i = int(w.split("/")[0])
                    except ValueError:
                        continue
                    idx.append(i - 1 if i > 0 else len(vs) + i)
                for k in range(1, len(idx) - 1):
                    cur[1].append((idx[0], idx[k], idx[k + 1]))
    out = []
    for nm, fs in groups:
        if not fs:
            continue
        used = sorted({i for f_ in fs for i in f_ if 0 <= i < len(vs)})
        mp = {i: k for k, i in enumerate(used)}
        out.append((nm, [vs[i] for i in used], [(mp[a], mp[b_], mp[c]) for a, b_, c in fs if a in mp and b_ in mp and c in mp]))
    if not out:
        raise FremdError("Die OBJ-Datei enthaelt kein Netz")
    return out


def mesh_stats(meshes):
    nv = sum(len(m[1]) for m in meshes)
    nf = sum(len(m[2]) for m in meshes)
    xs = [p[i] for m in meshes for p in m[1] for i in (0,)]
    ys = [p[1] for m in meshes for p in m[1]]
    zs = [p[2] for m in meshes for p in m[1]]
    return {"objects": len(meshes), "vertices": nv, "faces": nf,
            "size": (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) if xs else (0, 0, 0)}


# ---------------------------------------------------------------------------
# ArchiCAD library part (*.gsm): sections with a 16 byte table entry (tag reversed, offset, length).
# The 3D script ("CSD3") of converted models is GDL text: BASE / VERT / TEVE / EDGE / PGON / BODY.
# Lengths are metres.
# ---------------------------------------------------------------------------
def gsm_sections(b):
    out = {}
    for tag in (b"CSD3", b"CSD2", b"CSD1", b"DRAP", b"RDD2", b"EPYT", b"FFIG", b"CSDU", b"CSDP", b"CIPV"):
        p = b.find(tag, 0, 4000)
        while p > 0:
            off, ln = struct.unpack_from("<II", b, p + 4)
            if 0 < off < len(b) and 0 < ln <= len(b) - off and b[off:off + 4] == tag:
                out[tag.decode()[::-1]] = (off, ln)
                break
            p = b.find(tag, p + 4, 4000)
    return out


def _gsm_text(sec):
    i = sec.find(b"!")
    j = sec.upper().find(b"IF ")
    s = min(x for x in (i, j) if x >= 0) if (i >= 0 or j >= 0) else 16
    raw = sec[s:]
    for enc in ("utf-8", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("cp1252", "replace")


def _gdl_stmts(txt):
    """GDL text -> [(KEYWORD, [numbers])] - comments dropped, lines joined after a trailing comma"""
    out = []
    buf = ""
    for line in txt.splitlines():
        k = line.find("!")
        if k >= 0:
            q = line.find('"')
            if q < 0 or q > k:
                line = line[:k]
        line = line.strip()
        if not line:
            continue
        buf = (buf + " " + line) if buf else line
        if buf.endswith(","):
            continue
        parts = buf.replace("\t", " ").split(None, 1)
        kw = parts[0].upper()
        nums = []
        if len(parts) > 1 and kw in ("VERT", "TEVE", "EDGE", "PGON", "BODY", "BASE", "MUL", "ADD", "ADDX", "ADDY", "ADDZ",
                                     "ROTX", "ROTY", "ROTZ", "DEL", "MULX", "MULY", "MULZ"):
            for w in parts[1].split(","):
                w = w.strip()
                try:
                    nums.append(float(w))
                except ValueError:
                    nums.append(None)
        out.append((kw, nums))
        buf = ""
    return out


def read_gsm(path):
    """ArchiCAD object -> [(name, vertices, faces)] in metres; also returns nothing for script-only parts"""
    with open(path, "rb") as f:
        b = f.read()
    if b[:2] != b"WW":
        raise FremdError("Keine GSM-Datei (ArchiCAD-Objekt)")
    secs = gsm_sections(b)
    if "3DSC" not in secs:
        raise FremdError("Das ArchiCAD-Objekt hat kein 3D-Skript")
    off, ln = secs["3DSC"]
    stm = _gdl_stmts(_gsm_text(b[off:off + ln]))
    out = []
    vs, es, fs = [], [], []
    n_body = 0

    def flush():
        if vs and fs:
            out.append(("Koerper %d" % (len(out) + 1), list(vs), list(fs)))
    for kw, a in stm:
        if kw == "BASE":
            flush()
            vs, es, fs = [], [], []
        elif kw in ("VERT", "TEVE") and len(a) >= 3 and None not in a[:3]:
            vs.append((a[0], a[1], a[2]))
        elif kw == "EDGE" and len(a) >= 2 and None not in a[:2]:
            es.append((int(a[0]) - 1, int(a[1]) - 1))
        elif kw == "PGON" and len(a) >= 4:
            n = int(a[0] or 0)
            ids = [int(x) for x in a[3:3 + n] if x is not None]
            loops, cur = [], []
            for e in ids:
                if e == 0:
                    if cur:
                        loops.append(cur)
                    cur = []
                    continue
                k = abs(e) - 1
                if not (0 <= k < len(es)):
                    cur = None
                    break
                v1, v2 = es[k]
                cur.append(v1 if e > 0 else v2)
            if cur:
                loops.append(cur)
            if loops and len(loops[0]) >= 3:
                lp = loops[0]                                   # holes are dropped (outline only)
                if all(0 <= i < len(vs) for i in lp):
                    for k in range(1, len(lp) - 1):
                        fs.append((lp[0], lp[k], lp[k + 1]))
        elif kw == "BODY":
            n_body += 1
            flush()
            fs = []                                             # vertices and edges stay until the next BASE
    flush()
    if not out:
        raise FremdError("Im 3D-Skript des ArchiCAD-Objekts steht kein Netz (BASE / PGON). "
                         "Nur Objekte mit ausgeschriebener Geometrie lassen sich lesen.")
    return out


def gsm_preview(path):
    """picture inside a GSM (PNG or JPEG) -> bytes or None"""
    with open(path, "rb") as f:
        b = f.read()
    for sig in (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff"):
        i = b.find(sig)
        if i >= 0:
            return b[i:]
    return None


# ---------------------------------------------------------------------------
# SketchUp (*.skp): MFC object archive. Class tag 0xFFFF (schema, name), new object 0x8000|class,
# reference = object number (0x7FFF + u32 for big numbers). The geometry is a run of CEdge, CVertex,
# CFace, CLoop, CEdgeUse objects; lengths are inches.
# ---------------------------------------------------------------------------
class _Skp:
    def __init__(s, b, start):
        s.b, s.p, s.n = b, start, 1
        s.cls, s.verts, s.edges, s.faces, s.loops = {}, {}, {}, [], {}
        s.cur = None

    def u16(s):
        v = struct.unpack_from("<H", s.b, s.p)[0]
        s.p += 2
        return v

    def item(s):
        at = s.p
        w = s.u16()
        if w == 0xFFFF:
            s.p += 2
            ln = s.u16()
            nm = s.b[s.p:s.p + ln].decode("latin-1")
            s.p += ln
            ci = s.n
            s.n += 1
            s.cls[ci] = nm
            return s.new(ci, at)
        if w == 0x7FFF:
            v = struct.unpack_from("<I", s.b, s.p)[0]
            s.p += 4
            return s.new(v & 0x7FFFFFFF, at) if v & 0x80000000 else v
        if w & 0x8000:
            return s.new(w & 0x7FFF, at)
        return w

    def new(s, ci, at):
        nm = s.cls.get(ci)
        fn = getattr(s, "r_" + str(nm), None)
        if fn is None:
            raise FremdError("SketchUp: Klasse %r an Stelle %d nicht lesbar" % (nm, at))
        oi = s.n
        s.n += 1
        fn(oi)
        return oi

    def r_CVertex(s, oi):
        s.p += 2
        s.verts[oi] = struct.unpack_from("<3d", s.b, s.p)
        s.p += 24

    def r_CEdge(s, oi):
        s.p += 12
        a = s.item()
        e = s.item()
        s.edges[oi] = (a, e)
        s.item()

    def r_CFace(s, oi):
        s.p += 12 + 32
        nl = struct.unpack_from("<I", s.b, s.p)[0]
        s.p += 4
        if nl > 10000:
            raise FremdError("SketchUp: Flaeche nicht lesbar")
        loops = [s.item() for _ in range(nl)]
        s.faces.append(loops)
        s.item()

    def _new_use(s):
        w = struct.unpack_from("<H", s.b, s.p)[0]
        if w == 0xFFFF:
            return True
        if w == 0x7FFF:
            v = struct.unpack_from("<I", s.b, s.p + 2)[0]
            return bool(v & 0x80000000) and s.cls.get(v & 0x7FFFFFFF) == "CEdgeUse"
        return bool(w & 0x8000) and s.cls.get(w & 0x7FFF) == "CEdgeUse"

    def r_CLoop(s, oi):
        s.p += 2
        s.cur = s.loops[oi] = []
        s.item()
        while s._new_use():
            s.item()
        s.item()

    def r_CEdgeUse(s, oi):
        s.p += 2
        e = s.item()
        s.p += 1
        s.item()
        if s.cur is not None:
            s.cur.append(e)


def read_skp(path):
    """SketchUp model -> [(name, vertices (inch), faces as [[loop vertex indices], ...])]"""
    with open(path, "rb") as f:
        b = f.read()
    if b[:4] != b"\xff\xfe\xff\x0e" or b[4:32].decode("utf-16-le", "replace")[:8] != "SketchUp":
        raise FremdError("Keine SketchUp-Datei")
    i = b.find(b"\x05\x00CEdge")
    if i < 0:
        raise FremdError("Das SketchUp-Modell enthaelt keine Geometrie")
    i -= 4
    end = b.find(b"CSkFont")
    end = end if end > 0 else len(b)
    best = None
    for n0 in range(1, 0x800):                     # number of the first object: the one that reads furthest
        p = _Skp(b, i)
        p.n = n0
        try:
            while p.p < end - 12:
                p.item()
        except Exception:
            pass
        if best is None or p.p > best.p:
            best = p
        if p.p >= end - 64:
            break
    p = best
    if not p.faces:
        raise FremdError("SketchUp: keine Flaechen gefunden")
    vidx = {}
    verts = []
    for k, v in p.verts.items():
        vidx[k] = len(verts)
        verts.append(v)
    faces = []
    for loops in p.faces:
        fl = []
        for li in loops:
            es = [p.edges.get(e) for e in p.loops.get(li, [])]
            if not es or None in es:
                continue
            seq = _chain([(a, e) for a, e in es])
            if seq and len(seq) >= 3 and all(k in vidx for k in seq):
                fl.append([vidx[k] for k in seq])
        if fl:
            faces.append(fl)
    return [(os.path.splitext(os.path.basename(path))[0], verts, faces)]


def _chain(es):
    """edges of one loop in order -> vertex sequence (each edge's direction found from its neighbour)"""
    if len(es) == 1:
        return None
    out = []
    a, b = es[0]
    n0, n1 = es[1]
    cur = b if b in (n0, n1) else a
    out.append(a if cur == b else b)
    for k in range(1, len(es)):
        x, y = es[k]
        if x == cur:
            out.append(x)
            cur = y
        elif y == cur:
            out.append(y)
            cur = x
        else:
            return None
    return out


def skp_thumb(path):
    with open(path, "rb") as f:
        b = f.read()
    i = b.find(b"\x89PNG\r\n\x1a\n")
    j = b.find(b"IEND", i)
    return b[i:j + 8] if i >= 0 and j > 0 else None


# ---------------------------------------------------------------------------
# Body from a mesh: points that lie on top of each other are joined, every edge is made once
# and shared by its two faces - the faces are connected without sewing; closed -> solid.
# faces: triangles (a, b, c) or [[outer loop], [hole], ...]
# ---------------------------------------------------------------------------
def _mesh_body(vs, fs, scale, tol):
    """triangle mesh -> (shell or solid, 1 if solid) with BRepBuilderAPI_MakeShapeOnMesh"""
    try:
        from OCP.Poly import Poly_Triangulation, Poly_Triangle
        from OCP.gp import gp_Pnt
        from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeShapeOnMesh, BRepBuilderAPI_MakeSolid
        from OCP.TopExp import TopExp_Explorer
        from OCP.TopAbs import TopAbs_SHELL
        from OCP.TopoDS import TopoDS
        from OCP.BRepCheck import BRepCheck_Analyzer
    except Exception:
        return None
    key, vmap, pts = {}, [], []
    for x, y, z in vs:
        k = (round(x / tol), round(y / tol), round(z / tol))
        if k not in key:
            key[k] = len(pts)
            pts.append((x, y, z))
        vmap.append(key[k])
    tris = []
    for a, b, c in fs:
        if 0 <= a < len(vmap) and 0 <= b < len(vmap) and 0 <= c < len(vmap):
            t = (vmap[a], vmap[b], vmap[c])
            if len(set(t)) == 3:
                tris.append(t)
    if not tris:
        return None
    T = Poly_Triangulation(len(pts), len(tris), False)
    for i, (x, y, z) in enumerate(pts):
        T.SetNode(i + 1, gp_Pnt(x * scale, y * scale, z * scale))
    for i, (a, b, c) in enumerate(tris):
        T.SetTriangle(i + 1, Poly_Triangle(a + 1, b + 1, c + 1))
    mk = BRepBuilderAPI_MakeShapeOnMesh(T)
    mk.Build()
    if not mk.IsDone():
        return None
    shape = mk.Shape()
    try:
        exp = TopExp_Explorer(shape, TopAbs_SHELL)
        if exp.More():
            sol = BRepBuilderAPI_MakeSolid(TopoDS.Shell_s(exp.Current()))
            exp.Next()
            if sol.IsDone() and not exp.More() and BRepCheck_Analyzer(sol.Solid()).IsValid():
                return sol.Solid(), 1
    except Exception:
        pass
    return shape, 0


def build_shape(meshes, scale=1.0, progress=None, limit=400000):
    from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace,
                                    BRepBuilderAPI_MakeVertex, BRepBuilderAPI_MakeSolid)
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Compound, TopoDS_Shell, TopoDS
    from OCP.gp import gp_Pnt
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.ShapeFix import ShapeFix_Solid
    bb = BRep_Builder()
    comp = TopoDS_Compound()
    bb.MakeCompound(comp)
    nf_all = sum(len(m[2]) for m in meshes)
    if nf_all > limit:
        raise FremdError("Das Modell hat %d Flaechen - mehr als %d lassen sich nicht als Koerper bearbeiten." % (nf_all, limit))
    xs = [abs(c) for m in meshes for v in m[1] for c in v]
    tol = max(max(xs) if xs else 1.0, 1e-9) * 1e-7
    done = 0
    solids = 0
    for nm, vs, fs in meshes:
        if fs and all(isinstance(f, tuple) and len(f) == 3 and isinstance(f[0], int) for f in fs):
            sh = _mesh_body(vs, fs, scale, tol)              # triangles: built in OCCT (fast, shared edges)
            if sh is not None:
                bb.Add(comp, sh[0])
                solids += sh[1]
                done += len(fs)
                if progress:
                    progress(done, nf_all)
                continue
        key = {}
        vmap = []
        tv = []
        for x, y, z in vs:
            k = (round(x / tol), round(y / tol), round(z / tol))
            if k not in key:
                key[k] = len(tv)
                tv.append(BRepBuilderAPI_MakeVertex(gp_Pnt(x * scale, y * scale, z * scale)).Vertex())
            vmap.append(key[k])
        edges = {}

        def edge(i, j):
            if i == j:
                return None
            k = (i, j) if i < j else (j, i)
            e = edges.get(k)
            if e is None:
                mk = BRepBuilderAPI_MakeEdge(tv[k[0]], tv[k[1]])
                if not mk.IsDone():
                    return None
                e = edges[k] = mk.Edge()
            return e
        shell = TopoDS_Shell()
        bb.MakeShell(shell)
        nface = 0
        for f in fs:
            loops = [list(f)] if f and isinstance(f[0], int) else [list(l_) for l_ in f]
            wires = []
            for lp in loops:
                lp = [vmap[i] for i in lp if 0 <= i < len(vmap)]
                lp = [lp[k] for k in range(len(lp)) if lp[k] != lp[k - 1]]
                if len(lp) < 3:
                    continue
                mw = BRepBuilderAPI_MakeWire()
                ok = True
                for k in range(len(lp)):
                    e = edge(lp[k], lp[(k + 1) % len(lp)])
                    if e is None:
                        ok = False
                        break
                    mw.Add(e)
                if ok and mw.IsDone():
                    wires.append(mw.Wire())
            if not wires:
                continue
            mf = BRepBuilderAPI_MakeFace(wires[0], True)
            if not mf.IsDone():
                continue
            for w in wires[1:]:
                mf.Add(w)
            bb.Add(shell, mf.Face())
            nface += 1
            done += 1
            if progress and done % 2000 == 0:
                progress(done, nf_all)
        if not nface:
            continue
        shape = shell
        try:
            sol = BRepBuilderAPI_MakeSolid(shell)
            if sol.IsDone():
                s_ = sol.Solid()
                if BRepCheck_Analyzer(s_).IsValid():
                    fx = ShapeFix_Solid(s_)
                    fx.Perform()
                    shape = fx.Solid()
                    solids += 1
        except Exception:
            pass
        bb.Add(comp, shape)
    return comp, solids


# ---------------------------------------------------------------------------
# CAD4U (CAMOD) drawings and blocks (*.rlf, *.blk): header "V\0", u32, sheet extents (4 doubles),
# drawing extents (4 doubles), scale (double), u16, paper format (text), 1 byte - then records:
# u16 type, u16 length, body. Every body starts with 8 bytes of attributes (pen, layer, ...).
#   1 circle (cx, cy, r)            2 line (x1, y1, x2, y2)         5 arc (cx, cy, +-r, start x y, end x y)
#   7 picture (file name)           15 point                         20 filled area (points + edges)
#   21 dimension and 8/28/31 groups - their parts follow as records inside
#   24 text with font (x, y, height mm, font names, text)          30 text (x, y, .., width, height, ..)
# ---------------------------------------------------------------------------
C4_KNOWN = (1, 2, 5, 7, 8, 15, 20, 21, 24, 28, 30, 31)


def c4_header(b):
    if b[:2] != b"V\x00" or len(b) < 90:
        raise FremdError("Keine CAD4U-Zeichnung")
    ext = struct.unpack_from("<8d", b, 6)
    sc = struct.unpack_from("<d", b, 70)[0] if len(b) > 78 else 1.0
    k = b.find(b"\x00", 82)
    paper = b[82:k].decode("cp1252", "replace") if k > 82 else ""
    return {"sheet": ext[:4], "extents": ext[4:], "scale": sc, "paper": paper, "start": k + 2}


def c4_records(b, p, end):
    out = []
    while p + 4 <= end:
        t, z = struct.unpack_from("<HH", b, p)
        if p + 4 + z > end or t > 200:
            break
        out.append((t, b[p + 4:p + 4 + z]))
        p += 4 + z
    return out, p


def _c4_nested(body):
    """records inside a group record (dimension): the start from which a clean chain of known records runs to the end"""
    for o in range(8, min(len(body) - 4, 600)):
        t, z = struct.unpack_from("<HH", body, o)
        if t not in (1, 2, 5, 15, 24, 30) or z < 8 or o + 4 + z > len(body):
            continue
        recs, q = c4_records(body, o, len(body))
        if recs and len(body) - q <= 24 and all(r[0] in C4_KNOWN for r in recs):
            return recs
    return []


def _c4_string(body, enc="cp850"):
    """text at the end of a text record: u16 length, characters, 0 (DOS characters; Windows text records: cp1252)"""
    best = ""
    for o in range(len(body) - 3, 8, -1):
        n = struct.unpack_from("<H", body, o)[0]
        if 0 < n < 400 and o + 2 + n <= len(body) and (o + 2 + n == len(body) or body[o + 2 + n] == 0):
            s = body[o + 2:o + 2 + n]
            if all(c >= 32 or c in (9, 10, 13) for c in s):
                best = s.decode(enc, "replace")              # CAD4U writes DOS characters (Ae, deg, ...)
                break
    return best.replace("\r\n", "\n").replace("\r", "\n")


def c4_to_doc(path, recs=None):
    """CAD4U drawing -> ezdxf document (mm). Pictures are looked for in the folder 'bitmaps' beside or above."""
    import ezdxf
    with open(path, "rb") as f:
        b = f.read()
    h = c4_header(b)
    recs, endp = c4_records(b, h["start"], len(b))
    doc = ezdxf.new("R2010", setup=True)
    doc.units = 4
    msp = doc.modelspace()
    for nm in ("C4U", "C4U_TEXT", "C4U_MASS", "C4U_FLAECHE", "C4U_BILD"):
        if nm not in doc.layers:
            doc.layers.add(nm)
    stats = {}
    sc = 1.0
    long_mm = {"A0": 1189.0, "A1": 841.0, "A2": 594.0, "A3": 420.0, "A4": 297.0, "A5": 210.0}.get(h["paper"].strip().upper()[:2], 297.0)
    sw = max(abs(h["sheet"][2] - h["sheet"][0]), abs(h["sheet"][3] - h["sheet"][1]))
    kpm = sw / long_mm if sw > 0 else 1.0                       # drawing units per paper mm
    diag = math.hypot(h["sheet"][2] - h["sheet"][0], h["sheet"][3] - h["sheet"][1]) or 100.0
    folder = os.path.dirname(os.path.abspath(path))
    bmp_dirs = [os.path.join(folder, "bitmaps"), os.path.join(os.path.dirname(folder), "bitmaps"), folder]

    def put(t, body, layer):
        stats[t] = stats.get(t, 0) + 1
        at = {"layer": layer}
        try:
            if t == 2 and len(body) >= 40:
                x1, y1, x2, y2 = struct.unpack_from("<4d", body, 8)
                msp.add_line((x1 * sc, y1 * sc), (x2 * sc, y2 * sc), dxfattribs=at)
            elif t == 1 and len(body) >= 32:
                cx, cy, r = struct.unpack_from("<3d", body, 8)
                if abs(r) > 1e-9:
                    msp.add_circle((cx * sc, cy * sc), abs(r) * sc, dxfattribs=at)
            elif t == 5 and len(body) >= 64:
                cx, cy, r, sx, sy, ex, ey = struct.unpack_from("<7d", body, 8)
                a1 = math.degrees(math.atan2(sy - cy, sx - cx))
                a2 = math.degrees(math.atan2(ey - cy, ex - cx))
                if r > 0:
                    a1, a2 = a2, a1
                msp.add_arc((cx * sc, cy * sc), abs(r) * sc, a1, a2, dxfattribs=at)
            elif t == 15 and len(body) >= 24:
                x, y = struct.unpack_from("<2d", body, 8)
                msp.add_point((x * sc, y * sc), dxfattribs=at)
            elif t == 30 and len(body) >= 64:
                x, y, _a, _b, w, hh, h7 = struct.unpack_from("<7d", body, 8)
                s = _c4_string(body)
                if s.strip():
                    hgt = hh if 0 < hh < 1e6 else max(diag * 0.012, 1e-3)      # no height stored: from the size of the drawing
                    for k, line in enumerate(s.split("\n")):
                        msp.add_text(line, dxfattribs={"layer": "C4U_TEXT", "height": hgt * 0.72 * sc,
                                                       "insert": (x * sc, (y - k * hgt * 1.2) * sc)})
            elif t == 24 and len(body) >= 40:                # Windows text: height in paper mm (cell), anchor upper left
                x, y, hm = struct.unpack_from("<3d", body, 8)
                s = _c4_string(body, "cp1252")
                if s.strip():
                    cell = hm * kpm if 0 < hm < 100 else 10.0
                    for k, line in enumerate(s.split("\n")):
                        msp.add_text(line, dxfattribs={"layer": "C4U_TEXT", "height": cell * 0.7 * sc,
                                                       "insert": (x * sc, (y - cell * 0.8 - k * cell * 1.15) * sc)})
            elif t == 20:                                   # area that covers what lies behind it - not drawn
                pass
            elif t == 7 and len(body) >= 72:
                x1, y1, x2, y2 = struct.unpack_from("<4d", body, 8)
                w, hh = struct.unpack_from("<2d", body, 40)
                s = body[60:].split(b"\x00")[0].decode("cp1252", "replace")
                fn = next((os.path.join(d, s) for d in bmp_dirs if s and os.path.isfile(os.path.join(d, s))), None)
                if fn and 0 < w < 1e7 and 0 < hh < 1e7:
                    try:
                        from PIL import Image as _I
                        with _I.open(fn) as im:
                            px = im.size
                    except Exception:
                        px = (int(w), int(hh))
                    idef = doc.add_image_def(fn, size_in_pixel=px)
                    msp.add_image(idef, insert=((x1 - w / 2) * sc, (y1 - hh / 2) * sc), size_in_units=(w * sc, hh * sc), rotation=0,
                                  dxfattribs={"layer": "C4U_BILD"})
                else:
                    x1, y1 = x1 - w / 2, y1 - hh / 2
                    msp.add_lwpolyline([(x1, y1), (x1 + w, y1), (x1 + w, y1 + hh), (x1, y1 + hh)], close=True,
                                       dxfattribs={"layer": "C4U_BILD"})
                    if s:
                        msp.add_text("Bild: " + s, dxfattribs={"layer": "C4U_BILD", "height": max(hh, w) * 0.03 or 10.0,
                                                                "insert": (x1 + 10, y1 + 10)})
            elif t in (8, 21, 28, 31):
                sub = _c4_nested(body)
                ends = []
                for t2, b2 in sub:
                    if t2 == 2 and len(b2) >= 40:
                        x1, y1, x2, y2 = struct.unpack_from("<4d", b2, 8)
                        ends += [((x1, y1), (x2, y2)), ((x2, y2), (x1, y1))]
                for t2, b2 in sub:
                    if t2 == 30 and len(b2) >= 64 and len(_c4_string(b2).strip()) == 1 and not _c4_string(b2).strip().isalnum():
                        x, y, _a, _b, _w, hh = struct.unpack_from("<6d", b2, 8)       # arrow / tick of the dimension font
                        hh = hh if 0 < hh < 1e6 else 10.0
                        best = min(ends, key=lambda e_: math.hypot(e_[0][0] - x, e_[0][1] - y), default=None)
                        if best and math.hypot(best[0][0] - x, best[0][1] - y) < hh * 3:
                            (ex, ey), (ox, oy) = best
                            ln = math.hypot(ox - ex, oy - ey) or 1.0
                            ux, uy = (ox - ex) / ln, (oy - ey) / ln
                            tx, ty = (ux - uy) * 0.7071, (uy + ux) * 0.7071      # 45 degrees to the dimension line
                            d = hh * 0.45
                            msp.add_line(((ex - tx * d) * sc, (ey - ty * d) * sc), ((ex + tx * d) * sc, (ey + ty * d) * sc),
                                         dxfattribs={"layer": "C4U_MASS"})
                        stats["pfeil"] = stats.get("pfeil", 0) + 1
                        continue
                    put(t2, b2, "C4U_MASS" if t == 21 else layer)
        except Exception:
            stats["fehler"] = stats.get("fehler", 0) + 1
    for t, body in recs:
        put(t, body, "C4U")
    sx0, sy0, sx1, sy1 = h["sheet"]
    doc.header["$EXTMIN"] = (sx0, sy0, 0)
    doc.header["$EXTMAX"] = (sx1, sy1, 0)
    doc.pacad_c4u = {"header": h, "stats": stats, "complete": endp >= len(b) - 4}
    return doc


def c4_snp(path):
    """CAD4U snap points (*.snp): u16 count, then (x, y) pairs -> ezdxf document with points"""
    import ezdxf
    with open(path, "rb") as f:
        b = f.read()
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    n = 0
    p = 36
    while p + 16 <= len(b) and n < 100000:
        x, y = struct.unpack_from("<2d", b, p)
        if abs(x) < 1e7 and abs(y) < 1e7 and x == x and y == y:
            msp.add_point((x, y))
            n += 1
        p += 20
    return doc


def lsy_doc(path):
    """CAD4U line symbol (*.lsy, text): name, header, then lines '0 x1 y1 x2 y2' -> ezdxf document"""
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    with open(path, "r", encoding="cp1252", errors="replace") as f:
        rows = [r.split() for r in f.read().splitlines()]
    n = 0
    for r in rows[2:]:
        try:
            v = [float(x) for x in r]
        except ValueError:
            continue
        if len(v) >= 5 and v[0] == 0:                        # line (further numbers: pen, ...)
            msp.add_line((v[1], v[2]), (v[3], v[4]))
            n += 1
        elif len(v) >= 6 and v[0] == 1:                      # arc: start, end, bulge
            msp.add_lwpolyline([(v[1], v[2], 0, 0, v[5]), (v[3], v[4], 0, 0, 0)], format="xyseb")
            n += 1
    if rows and rows[0]:
        msp.add_text(" ".join(rows[0]), dxfattribs={"height": 2.5, "insert": (0, -8)})
    if not n:
        raise FremdError("Im Liniensymbol stehen keine Linien")
    return doc
