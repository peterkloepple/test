# -*- coding: utf-8 -*-
# ===========================================================================
# pacad_fast.py - PA CAD: Zwischenspeicher fuer teure Geometrie-Rechnungen
# Version : 5.4.1
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
#
# - bbox()       : Huellquader, exakt (einmal je Koerper gerechnet, dann gemerkt)
# - bbox_fast()  : Huellquader aus dem Dreiecksnetz (fuer Anzeige, Baugruppen)
# - part_mesh()  : Dreiecksnetz und Kantenzuege eines Koerpers als numpy-Felder,
#                  in den Koordinaten des Koerpers; die Lage in der Baugruppe wird
#                  erst beim Anzeigen als Matrix angewendet. Dasselbe Bauteil wird
#                  so nur einmal vernetzt, egal wie oft es eingebaut ist.
# - volume_props(): Volumen und Schwerpunkt, je Koerper einmal
# ===========================================================================
from collections import OrderedDict

import numpy as np
import cadquery as cq
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.TopAbs import TopAbs_REVERSED
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

VERSION = "5.4.1"
_IDENT = TopLoc_Location()
import threading
_LOCK = threading.RLock()            # one meshing at a time, whoever asks (window, drawing, phone interface)


class LRU:
    """small cache; every entry keeps its shape alive, so a key can never be reused by another body"""

    def __init__(self, size):
        self.size = size
        self.d = OrderedDict()

    def get(self, k):
        v = self.d.get(k)
        if v is not None:
            self.d.move_to_end(k)
        return v

    def put(self, k, v):
        self.d[k] = v
        self.d.move_to_end(k)
        while len(self.d) > self.size:
            self.d.popitem(last=False)

    def clear(self):
        self.d.clear()


_BB = LRU(3000)
_BBF = LRU(3000)
_MESH = LRU(400)
_VOL = LRU(1500)
_orig_bb = cq.Shape.BoundingBox


def base(shape):
    """(key, body without its placement) - equal for every copy of one body, wherever it is placed"""
    u = shape.wrapped.Located(_IDENT)
    return hash(u), u


def matrix(shape):
    """placement of the shape as 3x4 numpy matrix, None if it is not moved"""
    loc = shape.wrapped.Location()
    t = loc.Transformation()
    m = np.array([[t.Value(i, j) for j in range(1, 5)] for i in range(1, 4)], dtype=float)
    if abs(m[:, :3] - np.eye(3)).max() < 1e-12 and abs(m[:, 3]).max() < 1e-12:
        return None
    return m


def _moved_box(vals, m):
    """bounding box (xmin, ymin, zmin, xmax, ymax, zmax) after the placement m; exact for pure shifts"""
    if m is None:
        return vals
    x0, y0, z0, x1, y1, z1 = vals
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], dtype=float)
    c = c @ m[:, :3].T + m[:, 3]
    lo, hi = c.min(axis=0), c.max(axis=0)
    return (lo[0], lo[1], lo[2], hi[0], hi[1], hi[2])


def _box(vals):
    b = Bnd_Box()
    b.Update(*[float(v) for v in vals])
    return cq.BoundBox(b)


def bbox(shape, tolerance=None, optimal=True):
    """cq.Shape.BoundingBox with memory: one exact computation per body. A rotated copy is computed
    on its own (and remembered), a shifted copy reuses the box of the body."""
    try:
        k, u = base(shape)
        m = matrix(shape)
        rot = m is not None and abs(m[:, :3] - np.eye(3)).max() > 1e-12
        key = (hash(shape.wrapped) if rot else k, bool(optimal), tolerance)
        hit = _BB.get(key)
        if hit is None:
            src = shape if rot else cq.Shape.cast(u)
            if k not in _MESH_BY_BODY and _many_faces(u):
                _ensure_mesh(u)                        # large body: mesh it once, the box then comes from the mesh
            bb = _orig_bb(src, tolerance)
            hit = ((bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax), shape.wrapped if rot else u)
            _BB.put(key, hit)
        return _box(hit[0] if rot else _moved_box(hit[0], m))
    except Exception:
        return _orig_bb(shape, tolerance)


def _diag_of(u):
    b = Bnd_Box()
    BRepBndLib.Add_s(u, b, True)
    try:
        x0, y0, z0, x1, y1, z1 = b.Get()
        d = max(float(np.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2)), 1.0)
    except Exception:
        d = 100.0
    return min(d, 1e5)


def _ensure_mesh(u):
    """triangulate the body (all faces at once, all cores). Faces that already have a fine enough mesh are kept."""
    with _LOCK:
        diag = _diag_of(u)
        BRepMesh_IncrementalMesh(u, max(diag * 0.0015, 0.004), False, 0.22, True)
        return diag


def _many_faces(wrapped, limit=300):
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_FACE
    ex = TopExp_Explorer(wrapped, TopAbs_FACE)
    n = 0
    while ex.More():
        n += 1
        if n > limit:
            return True
        ex.Next()
    return False


def bbox_fast(shape):
    """quick bounding box from the triangle mesh (meshes the body if needed). Accurate to the mesh
    tolerance - for display, fitting the view, placing parts. Not for dimensions."""
    try:
        if shape.ShapeType() == "Compound" and matrix(shape) is None:
            kids = [cq.Shape.cast(s) for s in _children(shape.wrapped)]
            if 1 < len(kids) <= 5000:
                acc = None
                for kd in kids:
                    b = bbox_fast(kd)
                    v = np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax])
                    acc = v if acc is None else np.concatenate([np.minimum(acc[:3], v[:3]), np.maximum(acc[3:], v[3:])])
                return _box(acc)
        k, u = base(shape)
        hit = _BBF.get(k)
        if hit is None:
            me = _MESH_BY_BODY.get(k)
            if me is not None and len(me["verts"]):
                lo, hi = me["verts"].min(axis=0), me["verts"].max(axis=0)
                vals = (lo[0], lo[1], lo[2], hi[0], hi[1], hi[2])
            else:
                b = Bnd_Box()
                BRepBndLib.Add_s(u, b, True)
                vals = b.Get()
            hit = (tuple(float(v) for v in vals), u)
            _BBF.put(k, hit)
        return _box(_moved_box(hit[0], matrix(shape)))
    except Exception:
        return _orig_bb(shape)


def _children(wrapped):
    from OCP.TopoDS import TopoDS_Iterator
    out = []
    it = TopoDS_Iterator(wrapped)
    while it.More():
        out.append(it.Value())
        it.Next()
    return out


_MESH_BY_BODY = {}          # key of the body -> newest mesh entry (for bbox_fast)


def part_mesh(shape, want_edges=True):
    """Mesh of one body in its own coordinates (placement not applied).
    -> {"verts" (N,3), "tris" (M,3) int, "tri_face" (M,) int = index in shape.Faces(),
        "nfaces", "edges": [array (k,3) or None] aligned with shape.Edges(), "diag"}"""
    k, u = base(shape)
    hit = _MESH.get(k)
    if hit is not None and (hit["edges"] is not None or not want_edges):
        return hit
    with _LOCK:
        return _part_mesh_locked(k, u, want_edges)


def _part_mesh_locked(k, u, want_edges):
    hit = _MESH.get(k)
    us = cq.Shape.cast(u)
    if hit is None:
        diag = _ensure_mesh(u)
        vs, ts, tf = [], [], []
        n0 = 0
        faces = us.Faces()
        for fi, f in enumerate(faces):
            loc = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(f.wrapped, loc)
            if tri is None or tri.NbNodes() == 0:
                continue
            nn, nt = tri.NbNodes(), tri.NbTriangles()
            a = np.empty((nn, 3))
            for i in range(nn):
                p = tri.Node(i + 1)
                a[i, 0], a[i, 1], a[i, 2] = p.X(), p.Y(), p.Z()
            t = loc.Transformation()
            m = np.array([[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)])
            if abs(m[:, :3] - np.eye(3)).max() > 1e-12 or abs(m[:, 3]).max() > 1e-12:
                a = a @ m[:, :3].T + m[:, 3]
            tt = np.empty((nt, 3), dtype=np.int64)
            for i in range(nt):
                tt[i] = tri.Triangle(i + 1).Get()
            tt += n0 - 1
            if f.wrapped.Orientation() == TopAbs_REVERSED:
                tt = tt[:, ::-1]
            vs.append(a)
            ts.append(tt)
            tf.append(np.full(nt, fi, dtype=np.int64))
            n0 += nn
        hit = {"verts": np.concatenate(vs) if vs else np.zeros((0, 3)),
               "tris": np.concatenate(ts) if ts else np.zeros((0, 3), dtype=np.int64),
               "tri_face": np.concatenate(tf) if tf else np.zeros(0, dtype=np.int64),
               "nfaces": len(faces), "edges": None, "diag": diag, "keep": u}
        _MESH.put(k, hit)
        _MESH_BY_BODY[k] = hit
        if len(_MESH_BY_BODY) > 2 * _MESH.size:
            for kk in [x for x in list(_MESH_BY_BODY) if x not in _MESH.d]:
                _MESH_BY_BODY.pop(kk, None)
    if want_edges and hit["edges"] is None:
        tol = max(hit["diag"] * 0.0008, 1e-3)
        out = []
        for e in us.Edges():
            try:
                c = BRepAdaptor_Curve(e.wrapped)
                d = GCPnts_QuasiUniformDeflection(c, tol)
                n = d.NbPoints()
                if n < 2:
                    out.append(None)
                    continue
                a = np.empty((n, 3))
                for i in range(n):
                    p = d.Value(i + 1)
                    a[i, 0], a[i, 1], a[i, 2] = p.X(), p.Y(), p.Z()
                out.append(a)
            except Exception:
                out.append(None)
        hit["edges"] = out
    return hit


def place(points, m):
    """apply a 3x4 placement to an (N,3) array"""
    return points if m is None else points @ m[:, :3].T + m[:, 3]


def volume_props(shape):
    """(volume mm3, centre of mass (x, y, z)) - computed once per body, moved copies reuse it"""
    k, u = base(shape)
    hit = _VOL.get(k)
    if hit is None:
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(u, g)
        c = g.CentreOfMass()
        hit = (float(g.Mass()), np.array([c.X(), c.Y(), c.Z()]), u)
        _VOL.put(k, hit)
    m = matrix(shape)
    c = hit[1] if m is None else m[:, :3] @ hit[1] + m[:, 3]
    return hit[0], (float(c[0]), float(c[1]), float(c[2]))


_MEMO = LRU(3000)


def memo(shape, tag, fn):
    """fn(body without placement) computed once per body and tag"""
    k, u = base(shape)
    hit = _MEMO.get((k, tag))
    if hit is None:
        hit = (fn(cq.Shape.cast(u)), u)
        _MEMO.put((k, tag), hit)
    return hit[0]


def install():
    """every BoundingBox() in the program goes through the memory above"""
    if getattr(cq.Shape, "_pacad_fast", False):
        return
    cq.Shape.BoundingBox = lambda self, tolerance=None, optimal=True: bbox(self, tolerance, optimal)
    cq.Shape._pacad_fast = True


def clear():
    for c in (_BB, _BBF, _MESH, _VOL, _MEMO):
        c.clear()
    _MESH_BY_BODY.clear()
