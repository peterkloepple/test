# -*- coding: utf-8 -*-
# PA CAD - pacad_fea.py
# Version : 7.0.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : frame analysis (Gestellanalyse) - beam model from the bodies of an assembly,
#           supports, ground contact, load cases, gravity, 3D beam solver, stresses,
#           utilisation, buckling, tipping, natural frequencies, direction and capacity tests
# Units   : mm, N, N/mm2, kg (masses), g = 9.81 m/s2
# Method  : linear elastic 3D beams (Euler-Bernoulli, 6 degrees of freedom per node), first order theory
"""Core of the analysis environment. No Qt here."""
import math
import numpy as np

G_ACC = 9.80665
AXES = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}
RESULTS = [("util", "Auslastung", "%"), ("sv", "Vergleichsspannung", "N/mm²"), ("disp", "Verschiebung", "mm"),
           ("N", "Normalkraft N", "N"), ("Vy", "Querkraft Vy", "N"), ("Vz", "Querkraft Vz", "N"),
           ("T", "Torsionsmoment T", "Nmm"), ("My", "Biegemoment My", "Nmm"), ("Mz", "Biegemoment Mz", "Nmm")]


class FeaError(Exception):
    pass


def _unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


# ==========================================================================
# 1. bodies -> members (centre line and cross-section from the real shape)
# ==========================================================================
def _section_at(solid, p, a, size):
    """cut the body with a plane through p, normal a -> dict(A, c, T (inertia tensor of the area about c), face) or None"""
    import cadquery as cq
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    try:
        pl = cq.Face.makePlane(size, size, cq.Vector(*p), cq.Vector(*a))
        cut = solid.intersect(pl)
        faces = cut.Faces()
        if not faces:
            return None
        g = GProp_GProps()
        BRepGProp.SurfaceProperties_s(cut.wrapped, g)
        A = float(g.Mass())
        if A < 1e-6:
            return None
        c = g.CentreOfMass()
        m = g.MatrixOfInertia()
        T = np.array([[m.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
        return {"A": A, "c": np.array([c.X(), c.Y(), c.Z()]), "T": T, "faces": faces}
    except Exception:
        return None


def _section_props(sec, a):
    """principal second moments, extreme fibres, torsion constant of a cut"""
    import cadquery as cq
    a = _unit(a)
    h = np.array([1.0, 0, 0]) if abs(a[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = _unit(np.cross(a, h))
    e2 = np.cross(a, e1)
    T = sec["T"]
    m2 = np.array([[e1 @ T @ e1, e1 @ T @ e2], [e2 @ T @ e1, e2 @ T @ e2]])
    w, v = np.linalg.eigh(m2)
    # axis with the larger moment first: local y = strong axis (bending about y is the stiff direction)
    iy, iz = float(w[1]), float(w[0])
    ey = _unit(v[0, 1] * e1 + v[1, 1] * e2)
    ez = np.cross(a, ey)
    A, c = sec["A"], sec["c"]
    pts, U, holes, a_in, u_in = [], 0.0, 0, 0.0, 0.0
    for f in sec["faces"]:
        try:
            ow = f.outerWire()
            U += ow.Length()
            for e in ow.Edges():
                n = max(2, min(24, int(e.Length() / max(math.sqrt(A) / 8, 0.5)) + 1))
                for k in range(n + 1):
                    q = e.positionAt(k / n)
                    pts.append((q.x, q.y, q.z))
            for iw in f.innerWires():
                holes += 1
                u_in += iw.Length()
                try:
                    a_in += cq.Face.makeFromWires(iw).Area()
                except Exception:
                    pass
        except Exception:
            continue
    if pts:
        d = np.array(pts) - c
        cy = float(np.max(np.abs(d @ ey)))          # distance from the z axis (bending about z)
        cz = float(np.max(np.abs(d @ ez)))          # distance from the y axis (bending about y)
    else:
        cy = cz = math.sqrt(A) / 2
    ip = iy + iz
    if holes and len(sec["faces"]) == 1 and a_in > 0.05 * A:          # closed hollow section (Bredt)
        am = a_in + A / 2.0
        um = (U + u_in) / 2.0
        t = A / um
        J = 4 * am * am * t / um
        wt = 2 * am * t
        kind = "hohl"
    elif A / max(U * U, 1e-9) < 0.04:                                  # thin-walled open section or flat bar
        t = 2 * A / U
        J = A * t * t / 3.0
        wt = J / t
        kind = "offen"
    else:                                                              # compact solid section (Saint-Venant estimate)
        J = A ** 4 / (40.0 * ip)
        wt = J / max(cy, cz)
        t = 2 * min(cy, cz)
        kind = "voll"
    return {"A": A, "Iy": iy, "Iz": iz, "J": float(J), "Wt": float(wt), "ey": ey, "ez": ez, "cy": cy, "cz": cz,
            "kind": kind, "t": float(t), "U": float(U)}


def member_from_solid(solid, name, mat_name, mat, comp=None, quality=1):
    """one body -> member dict. Centre line = centroids of cuts along the main inertia axis."""
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    from OCP.Bnd import Bnd_OBB
    from OCP.BRepBndLib import BRepBndLib
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(solid.wrapped, g)
    vol = float(g.Mass())
    if vol < 1e-6:
        raise FeaError("kein Volumen")
    c0 = g.CentreOfMass()
    c0 = np.array([c0.X(), c0.Y(), c0.Z()])
    m = g.MatrixOfInertia()
    T = np.array([[m.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    w, v = np.linalg.eigh(T)
    a = _unit(v[:, 0])                                   # smallest inertia = long axis
    obb = Bnd_OBB()
    BRepBndLib.AddOBB_s(solid.wrapped, obb, True, True, False)
    oc = np.array([obb.Center().X(), obb.Center().Y(), obb.Center().Z()])
    ax = [np.array([d.X(), d.Y(), d.Z()]) * h for d, h in ((obb.XDirection(), obb.XHSize()), (obb.YDirection(), obb.YHSize()),
                                                         (obb.ZDirection(), obb.ZHSize()))]
    corners = [oc + sx * ax[0] + sy * ax[1] + sz * ax[2] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    s = [(q - c0) @ a for q in corners]
    smin, smax = min(s), max(s)
    diag = 2 * float(np.linalg.norm(ax[0] + ax[1] + ax[2])) + 10
    L = smax - smin
    warn = []

    def cuts(n):
        out = []
        for i in range(n):
            t = smin + L * (i + 0.5) / n
            sec = _section_at(solid, c0 + a * t, a, diag)
            if sec is not None:
                out.append((t, sec))
        return out
    cs = cuts(3)
    if not cs:
        raise FeaError("kein Querschnitt gefunden")
    bent = False
    if len(cs) == 3:
        p0, p1, p2 = (x[1]["c"] for x in cs)
        dev = np.linalg.norm(np.cross(p2 - p0, p1 - p0)) / max(np.linalg.norm(p2 - p0), 1e-9)
        ar = [x[1]["A"] for x in cs]
        if dev > 0.02 * L or max(ar) > 1.3 * min(ar):
            bent = dev > 0.02 * L
            cs = cuts(9 if quality else 5) or cs
    cs.sort(key=lambda x: x[0])
    areas = sorted(x[1]["A"] for x in cs)
    med = areas[len(areas) // 2]
    ref = min(cs, key=lambda x: abs(x[1]["A"] - med))[1]
    sec = _section_props(ref, a)
    pts = [x[1]["c"] for x in cs]
    if bent:
        d0, d1 = _unit(pts[1] - pts[0]), _unit(pts[-1] - pts[-2])
        first = pts[0] - d0 * (cs[0][0] - smin) / max(abs(d0 @ a), 0.2)
        last = pts[-1] + d1 * (smax - cs[-1][0]) / max(abs(d1 @ a), 0.2)
        line = [first] + pts + [last]
        warn.append("gebogen oder abgewinkelt - als Streckenzug gerechnet, Querschnitt aus einem Schnitt quer zur Hauptachse")
    else:
        cm = np.mean(pts, axis=0)
        cm = cm - a * ((cm - c0) @ a)
        line = [cm + a * smin, cm + a * smax]
    if max(areas) > 1.3 * min(areas) and not bent:
        warn.append("Querschnitt ändert sich über die Länge (%.0f bis %.0f mm²) - gerechnet mit %.0f mm²" % (areas[0], areas[-1], sec["A"]))
    dim = 2 * max(sec["cy"], sec["cz"])
    length = float(sum(np.linalg.norm(line[i + 1] - line[i]) for i in range(len(line) - 1)))
    if length < 2.5 * dim:
        warn.append("gedrungen (Länge %.0f mm bei Querschnitt %.0f mm) - Stabtheorie ungenau, wirkt hier als steifer Knoten" % (length, dim))
    rho = float(mat.get("rho", 0) or 0)
    return {"name": name, "comp": comp, "material": mat_name, "E": float(mat.get("E", 0) or 0), "fy": float(mat.get("fy", 0) or 0),
            "rho": rho, "G": shear_modulus(mat), "line": [np.array(q, float) for q in line], "sec": sec, "L": length, "dim": dim,
            "vol": vol, "mass": vol * rho * 1e-6, "cog": c0, "include": True, "warn": warn, "shape": solid, "bent": bent}


def shear_modulus(mat):
    e = float(mat.get("E", 0) or 0)
    cat = str(mat.get("cat", ""))
    if cat.startswith("Holz"):
        return e / 16.0
    if "Gummi" in cat:
        return e / 3.0
    return e / 2.6


def member_manual(name, p1, p2, mat_name, mat, A, Iy, Iz, J, cy, cz, ey=None, kind="voll", mass=None):
    """member from numbers (tests, hand models)"""
    p1, p2 = np.array(p1, float), np.array(p2, float)
    a = _unit(p2 - p1)
    if ey is None:
        h = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0, 0])
        ey = _unit(np.cross(h, a))
    ey = _unit(ey)
    L = float(np.linalg.norm(p2 - p1))
    rho = float(mat.get("rho", 0) or 0)
    sec = {"A": A, "Iy": Iy, "Iz": Iz, "J": J, "Wt": J / max(cy, cz), "ey": ey, "ez": np.cross(a, ey), "cy": cy, "cz": cz, "kind": kind,
           "t": 2 * min(cy, cz), "U": 0.0}
    return {"name": name, "comp": None, "material": mat_name, "E": float(mat["E"]), "fy": float(mat["fy"]), "rho": rho, "G": shear_modulus(mat),
            "line": [p1, p2], "sec": sec, "L": L, "dim": 2 * max(cy, cz), "vol": A * L, "mass": (A * L * rho * 1e-6) if mass is None else mass,
            "cog": (p1 + p2) / 2, "include": True, "warn": [], "shape": None, "bent": False}


def _closest_on_line(line, p):
    """closest point of a polyline to p -> (point, running length s, distance)"""
    best, s0 = None, 0.0
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        d = b - a
        ll = float(d @ d)
        t = 0.0 if ll < 1e-12 else min(1.0, max(0.0, float((p - a) @ d) / ll))
        q = a + t * d
        dist = float(np.linalg.norm(p - q))
        if best is None or dist < best[2]:
            best = (q, s0 + t * math.sqrt(ll), dist)
        s0 += math.sqrt(ll)
    return best


def point_at(line, s):
    for i in range(len(line) - 1):
        ll = float(np.linalg.norm(line[i + 1] - line[i]))
        if s <= ll + 1e-9 or i == len(line) - 2:
            return line[i] + (line[i + 1] - line[i]) * (min(max(s, 0.0), ll) / ll if ll > 1e-12 else 0.0)
        s -= ll
    return line[-1]


def find_connections(members, gap=1.0, progress=None):
    """pairs of members whose bodies touch (distance <= gap) -> [{i, j, pi, pj, dist, kind}]"""
    out = []
    boxes = []
    for mb in members:
        if mb.get("shape") is not None:
            bb = mb["shape"].BoundingBox()
            boxes.append((bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax))
        else:
            pts = np.array(mb["line"])
            r = mb["dim"] / 2
            boxes.append(tuple(pts.min(0) - r) + tuple(pts.max(0) + r))
    n = len(members)
    for i in range(n):
        if progress:
            progress(i, n)
        if not members[i]["include"]:
            continue
        for j in range(i + 1, n):
            if not members[j]["include"]:
                continue
            a, b = boxes[i], boxes[j]
            if any(a[k] > b[k + 3] + gap or b[k] > a[k + 3] + gap for k in range(3)):
                continue
            sols = _touch(members[i], members[j], gap)
            for pc, dist in sols:
                qi = _closest_on_line(members[i]["line"], pc)
                qj = _closest_on_line(members[j]["line"], pc)
                out.append({"i": i, "j": j, "si": _snap(members[i], qi[1]), "sj": _snap(members[j], qj[1]), "at": pc, "dist": dist, "kind": "starr"})
    return out


def _snap(mb, s):
    r = mb["dim"] * 0.6
    if s < r:
        return 0.0
    if s > mb["L"] - r:
        return mb["L"]
    return s


def _touch(m1, m2, gap):
    """contact points of two members: [(point, distance)] - at most two, far apart"""
    if m1.get("shape") is None or m2.get("shape") is None:
        best = None                                           # hand models: centre lines
        for p in m1["line"]:
            q = _closest_on_line(m2["line"], p)
            if best is None or q[2] < best[1]:
                best = ((p + q[0]) / 2, q[2])
        for p in m2["line"]:
            q = _closest_on_line(m1["line"], p)
            if q[2] < best[1]:
                best = ((p + q[0]) / 2, q[2])
        return [best] if best[1] <= gap + (m1["dim"] + m2["dim"]) / 2 else []
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    try:
        ex = BRepExtrema_DistShapeShape(m1["shape"].wrapped, m2["shape"].wrapped)
        if not ex.IsDone() or ex.NbSolution() < 1 or ex.Value() > gap:
            return []
        pts = []
        for k in range(1, min(ex.NbSolution(), 40) + 1):
            p, q = ex.PointOnShape1(k), ex.PointOnShape2(k)
            if p.Distance(q) > ex.Value() + 1e-3:           # the kernel sometimes returns points that do not belong together
                continue
            pts.append(np.array([(p.X() + q.X()) / 2, (p.Y() + q.Y()) / 2, (p.Z() + q.Z()) / 2]))
        d = float(ex.Value())
        if not pts:
            return []
        if len(pts) == 1:
            return [(pts[0], d)]
        far = max(((np.linalg.norm(a - b), ia, ib) for ia, a in enumerate(pts) for ib, b in enumerate(pts) if ib > ia), key=lambda x: x[0])
        if far[0] > 1.5 * max(m1["dim"], m2["dim"]):
            return [(pts[far[1]], d), (pts[far[2]], d)]
        return [(np.mean(pts, axis=0), d)]
    except Exception:
        return []


# ==========================================================================
# 2. model, mesh, solver
# ==========================================================================
def _k_local(E, G, A, Iy, Iz, J, L):
    k = np.zeros((12, 12))
    ea, gj = E * A / L, G * J / L
    k[0, 0] = k[6, 6] = ea
    k[0, 6] = k[6, 0] = -ea
    k[3, 3] = k[9, 9] = gj
    k[3, 9] = k[9, 3] = -gj
    for (I, v, r, sgn) in ((Iz, 1, 5, 1.0), (Iy, 2, 4, -1.0)):        # bending in the x-y plane (Iz) and in the x-z plane (Iy)
        a = 12 * E * I / L ** 3
        b = 6 * E * I / L ** 2 * sgn
        c = 4 * E * I / L
        d = 2 * E * I / L
        i1, j1, i2, j2 = v, r, v + 6, r + 6
        k[i1, i1] = k[i2, i2] = a
        k[i1, i2] = k[i2, i1] = -a
        k[i1, j1] = k[j1, i1] = b
        k[i1, j2] = k[j2, i1] = b
        k[i2, j1] = k[j1, i2] = -b
        k[i2, j2] = k[j2, i2] = -b
        k[j1, j1] = k[j2, j2] = c
        k[j1, j2] = k[j2, j1] = d
    return k


def _condense(k, rel):
    """end releases: degrees of freedom in rel carry no force"""
    if not rel:
        return k
    keep = [i for i in range(12) if i not in rel]
    kaa = k[np.ix_(keep, keep)]
    kar = k[np.ix_(keep, rel)]
    krr = k[np.ix_(rel, rel)]
    out = np.zeros((12, 12))
    out[np.ix_(keep, keep)] = kaa - kar @ np.linalg.solve(krr, kar.T)
    return out


class Model:
    """members + connections + supports + load cases; mesh() builds nodes and elements, solve() computes a case"""

    def __init__(self, members=None, connections=None):
        self.members = members or []
        self.connections = connections or []
        self.supports = []           # {"pos": xyz, "fix": [6 x bool], "ground": bool, "name": str}
        self.cases = [new_case("Eigengewicht")]
        self.points = []             # extra model points: {"member": index, "s": running length}
        self.down = "-Z"             # direction gravity acts in
        self.gap = 1.0
        self.elem_len = 0.0          # 0 = automatic
        self.gamma_m = 1.1           # partial safety factor of the material
        self.mu = 0.3                # friction between feet and ground
        self.defl_limit = 300.0      # L / x
        self.extra_weight = True     # weight of excluded bodies goes to the nearest node
        self.nodes = None
        self.log = []

    # ---- geometry helpers
    def g_dir(self):
        return np.array(AXES.get(self.down, (0, 0, -1)), float)

    def used(self):
        return [i for i, m in enumerate(self.members) if m["include"] and m["E"] > 0 and m["sec"]["A"] > 0]

    def total_mass(self, all_bodies=True):
        return sum(m["mass"] for m in self.members if all_bodies or m["include"])

    def cog(self):
        mt = sum(m["mass"] for m in self.members)
        if mt <= 0:
            return np.mean([m["cog"] for m in self.members], axis=0) if self.members else np.zeros(3)
        return sum(m["mass"] * m["cog"] for m in self.members) / mt

    def snap(self, p):
        """nearest point on a used member -> (member index, s, point, distance)"""
        best = None
        for i in self.used():
            q = _closest_on_line(self.members[i]["line"], np.asarray(p, float))
            if best is None or q[2] < best[3]:
                best = (i, q[1], q[0], q[2])
        return best

    # ---- mesh
    def mesh(self):
        used = self.used()
        if not used:
            raise FeaError("Kein Stab im Modell. Die Körper brauchen einen Werkstoff mit E-Modul.")
        self.log = []
        cuts = {i: {0.0, self.members[i]["L"]} for i in used}
        for i in used:
            s0 = 0.0
            ln = self.members[i]["line"]
            for k in range(1, len(ln) - 1):
                s0 += float(np.linalg.norm(ln[k] - ln[k - 1]))
                cuts[i].add(s0)
        conns = [c for c in self.connections if c["i"] in cuts and c["j"] in cuts and c.get("kind") != "aus"]
        for c in conns:
            cuts[c["i"]].add(c["si"])
            cuts[c["j"]].add(c["sj"])
        req = [np.asarray(s["pos"], float) for s in self.supports]
        for cs in self.cases:
            req += [np.asarray(l["pos"], float) for l in cs["loads"] if l["type"] in ("F", "M", "m")]
        for p in self.points:
            if p["member"] in cuts:
                cuts[p["member"]].add(min(max(p["s"], 0.0), self.members[p["member"]]["L"]))
        for p in req:
            hit = self.snap(p)
            if hit:
                cuts[hit[0]].add(_snap_s(self.members[hit[0]], hit[1]))
        ltot = sum(self.members[i]["L"] for i in used)
        el = self.elem_len or max(ltot / 700.0, min(max(self.members[i]["L"] for i in used) / 8.0, 250.0))
        nodes, index = [], {}

        def node(p):
            key = tuple(np.round(p / 0.01).astype(np.int64))
            if key not in index:
                index[key] = len(nodes)
                nodes.append(np.array(p, float))
            return index[key]
        elems = []
        self.m_nodes = {}
        for i in used:
            mb = self.members[i]
            ss = sorted(cuts[i])
            ss = [ss[0]] + [s for k, s in enumerate(ss[1:]) if s - ss[k] > 0.05]
            ids, sl = [], []
            for k in range(len(ss) - 1):
                n = max(1, int(math.ceil((ss[k + 1] - ss[k]) / el)))
                for q in range(n):
                    s = ss[k] + (ss[k + 1] - ss[k]) * q / n
                    ids.append(node(point_at(mb["line"], s)))
                    sl.append(s)
            ids.append(node(point_at(mb["line"], ss[-1])))
            sl.append(ss[-1])
            self.m_nodes[i] = (ids, sl)
            for k in range(len(ids) - 1):
                if ids[k] != ids[k + 1]:
                    elems.append({"n": (ids[k], ids[k + 1]), "m": i, "s": (sl[k], sl[k + 1]), "rel": []})
        big = max((self.members[i]["sec"]["A"] for i in used))
        bigi = max((max(self.members[i]["sec"]["Iy"], self.members[i]["sec"]["Iz"]) for i in used))
        emax = max(self.members[i]["E"] for i in used)
        self.links = []
        for ci, c in enumerate(conns):
            a = node(point_at(self.members[c["i"]]["line"], c["si"]))
            b = node(point_at(self.members[c["j"]]["line"], c["sj"]))
            if a == b:
                if c.get("kind") == "gelenkig":
                    self.log.append("Verbindung %s / %s liegt in einem Punkt - als starr gerechnet (Gelenk braucht Abstand der Achsen)."
                                    % (self.members[c["i"]]["name"], self.members[c["j"]]["name"]))
                continue
            elems.append({"n": (a, b), "m": -1, "link": ci, "s": (0, 0), "rel": [9, 10, 11] if c.get("kind") == "gelenkig" else [],
                          "sec": {"A": 30 * big, "Iy": 30 * bigi, "Iz": 30 * bigi, "J": 60 * bigi}, "E": emax})
            self.links.append((a, b, ci))
        self.nodes = np.array(nodes)
        self.elems = elems
        for e in elems:
            p1, p2 = self.nodes[e["n"][0]], self.nodes[e["n"][1]]
            L = float(np.linalg.norm(p2 - p1))
            ex = (p2 - p1) / L
            if e["m"] >= 0:
                mb = self.members[e["m"]]
                ey = mb["sec"]["ey"] - ex * (mb["sec"]["ey"] @ ex)
                if np.linalg.norm(ey) < 0.2:
                    ey = mb["sec"]["ez"] - ex * (mb["sec"]["ez"] @ ex)
                sec, E, G = mb["sec"], mb["E"], mb["G"]
            else:
                h = np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([1.0, 0, 0])
                ey = np.cross(h, ex)
                sec, E = e["sec"], e["E"]
                G = E / 2.6
            ey = _unit(ey)
            R = np.array([ex, ey, np.cross(ex, ey)])
            e["L"], e["R"] = L, R
            k = _condense(_k_local(E, G, sec["A"], sec["Iy"], sec["Iz"], sec["J"], L), e["rel"])
            Tm = np.zeros((12, 12))
            for q in range(4):
                Tm[3 * q:3 * q + 3, 3 * q:3 * q + 3] = R
            e["kl"], e["T"] = k, Tm
            e["kg"] = Tm.T @ k @ Tm
        nd = 6 * len(self.nodes)
        if nd > 9000:
            raise FeaError("Das Modell ist zu groß (%d Knoten). Elementlänge größer wählen oder Kleinteile ausschließen." % len(self.nodes))
        K = np.zeros((nd, nd))
        for e in elems:
            a, b = e["n"]
            dof = list(range(6 * a, 6 * a + 6)) + list(range(6 * b, 6 * b + 6))
            K[np.ix_(dof, dof)] += e["kg"]
        self.K = K
        # supports -> nodes
        self.sup_nodes = []
        for s in self.supports:
            d = np.linalg.norm(self.nodes - np.asarray(s["pos"], float), axis=1)
            self.sup_nodes.append(int(np.argmin(d)))
        self._islands()
        return self

    def _islands(self):
        """groups of nodes without any connection to a support"""
        n = len(self.nodes)
        par = list(range(n))

        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x
        for e in self.elems:
            a, b = find(e["n"][0]), find(e["n"][1])
            if a != b:
                par[a] = b
        held = {find(i) for i in self.sup_nodes}
        loose = {}
        for e in self.elems:
            if e["m"] >= 0 and find(e["n"][0]) not in held:
                loose.setdefault(find(e["n"][0]), set()).add(e["m"])
        self.loose = sorted(set(i for g in loose.values() for i in g))
        self.groups = len({find(i) for i in range(n)})
        return self.loose

    def node_at(self, p):
        d = np.linalg.norm(self.nodes - np.asarray(p, float), axis=1)
        return int(np.argmin(d))

    # ---- loads
    def load_vector(self, case):
        nd = 6 * len(self.nodes)
        F = np.zeros(nd)
        acc = np.array(case.get("acc", (0, 0, 0)), float)
        if case.get("gravity", True):
            acc = acc + self.g_dir() * float(case.get("g_factor", 1.0))
        w_el = {}
        if np.linalg.norm(acc) > 1e-12:
            for i in self.used():
                mb = self.members[i]
                w = acc * (mb["mass"] * G_ACC / max(mb["L"], 1e-9))        # N/mm, real mass of the body on its centre line
                w_el[i] = w
            if self.extra_weight:
                for mb in self.members:
                    if (not mb["include"] or mb["E"] <= 0) and mb["mass"] > 0:
                        F[6 * self.node_at(mb["cog"]):6 * self.node_at(mb["cog"]) + 3] += acc * mb["mass"] * G_ACC
        for l in case["loads"]:
            t = l["type"]
            if t == "F":
                n = self.node_at(l["pos"])
                F[6 * n:6 * n + 3] += np.array(l["vec"], float)
            elif t == "M":
                n = self.node_at(l["pos"])
                F[6 * n + 3:6 * n + 6] += np.array(l["vec"], float)
            elif t == "m":                                   # extra mass [kg] at a point
                n = self.node_at(l["pos"])
                F[6 * n:6 * n + 3] += acc * float(l["kg"]) * G_ACC
            elif t == "q":                                   # line load [N/mm] on a whole member, global direction
                i = l["member"]
                if i in self.m_nodes:
                    w_el[i] = w_el.get(i, np.zeros(3)) + np.array(l["vec"], float)
        self._w = w_el
        for e in self.elems:
            w = w_el.get(e["m"])
            if w is None:
                continue
            fl = e["R"] @ w
            L = e["L"]
            feq = np.zeros(12)
            feq[[0, 6]] = fl[0] * L / 2
            feq[[1, 7]] = fl[1] * L / 2
            feq[[2, 8]] = fl[2] * L / 2
            feq[5], feq[11] = fl[1] * L * L / 12, -fl[1] * L * L / 12
            feq[4], feq[10] = -fl[2] * L * L / 12, fl[2] * L * L / 12
            e["feq"] = feq
            a, b = e["n"]
            dof = list(range(6 * a, 6 * a + 6)) + list(range(6 * b, 6 * b + 6))
            F[dof] += e["T"].T @ feq
        for e in self.elems:
            if self._w.get(e["m"]) is None:
                e["feq"] = None
        return F

    # ---- solve one case
    def solve(self, case, F=None):
        if self.nodes is None:
            self.mesh()
        if not self.supports:
            raise FeaError("Es gibt kein Lager. Zuerst den Boden festlegen oder Lager setzen.")
        if F is None:
            F = self.load_vector(case)
        feqs = [e.get("feq") for e in self.elems]
        up = -self.g_dir()
        active = [True] * len(self.supports)
        note = []
        for it in range(25):
            fixed = {}
            for k, s in enumerate(self.supports):
                if not active[k]:
                    continue
                n = self.sup_nodes[k]
                for d in range(6):
                    if s["fix"][d]:
                        fixed[6 * n + d] = True
            free = np.array([i for i in range(len(F)) if i not in fixed], int)
            fx = np.array(sorted(fixed), int)
            if len(fx) < 6 and not self._enough(fx):
                raise FeaError("kippt" if it else "Die Lager halten das Modell nicht fest (zu wenige Lagerbedingungen).")
            Kff = self.K[np.ix_(free, free)]
            try:
                d = np.sqrt(np.clip(np.diag(Kff), 1e-30, None))
                Ks = Kff / d[:, None] / d[None, :]
                Lc = np.linalg.cholesky(Ks + np.eye(len(d)) * 1e-13)
                if float(np.min(np.diag(Lc))) < 3e-6:        # a direction without stiffness: mechanism
                    raise np.linalg.LinAlgError("mechanism")
                rb = np.sin(np.arange(1, len(d) + 1) * 1.2345)
                xb = np.linalg.solve(Lc.T, np.linalg.solve(Lc, rb))
                if np.linalg.norm(xb) > 1e10 * np.linalg.norm(rb):   # nearly no stiffness in some direction
                    raise np.linalg.LinAlgError("mechanism")
                y = np.linalg.solve(Lc, F[free] / d)
                u = np.linalg.solve(Lc.T, y) / d
            except np.linalg.LinAlgError:
                if it:
                    raise FeaError("kippt")
                raise FeaError(self._mechanism_text())
            U = np.zeros(len(F))
            U[free] = u
            if not np.all(np.isfinite(U)) or np.max(np.abs(U)) > 1e7:
                raise FeaError("kippt" if it else self._mechanism_text())
            Rf = self.K[np.ix_(fx, range(len(F)))] @ U - F[fx]
            R = dict(zip(fx.tolist(), Rf.tolist()))
            changed = False
            for k, s in enumerate(self.supports):
                if not s.get("ground"):
                    continue
                n = self.sup_nodes[k]
                if active[k]:
                    r = np.array([R.get(6 * n + q, 0.0) for q in range(3)])
                    if r @ up < -1e-6 * max(1.0, np.max(np.abs(F))):
                        active[k] = False
                        changed = True
                elif U[6 * n:6 * n + 3] @ up < -1e-9:
                    active[k] = True
                    changed = True
            if not changed:
                break
        lifted = [k for k, a in enumerate(active) if not a]
        res = self._post(case, U, R, F, lifted, feqs)
        return res

    def _enough(self, fx):
        return len(fx) >= 6

    def _mechanism_text(self):
        gp = [np.asarray(x["pos"], float) for x in self.supports]
        if not self.loose and len(gp) >= 1 and not any(any(x["fix"][3:]) for x in self.supports):
            line = len(gp) < 3 or max(np.linalg.norm(np.cross(gp[-1] - gp[0], q - gp[0])) for q in gp) < 1e-3 * max(np.linalg.norm(gp[-1] - gp[0]), 1.0)
            if line:
                return ("Die Lager liegen in einem Punkt oder auf einer Linie und sind nicht eingespannt - das Gestell würde umfallen. "
                        "Weitere Aufstandspunkte (Füße) ergänzen oder die Lager einspannen.")
        if self.loose:
            names = ", ".join(self.members[i]["name"] for i in self.loose[:8])
            return ("Das Modell ist beweglich: %d Stäbe haben keine Verbindung zu einem Lager (%s%s). Verbindungsabstand vergrößern, "
                    "die Teile ausschließen oder dort ein Lager setzen." % (len(self.loose), names, " ..." if len(self.loose) > 8 else ""))
        return ("Das Modell ist beweglich (Mechanismus). Häufige Ursache: nur gelenkige Lager in einer Linie, Gelenk-Verbindungen ohne "
                "Aussteifung oder ein Stab, der sich um seine Achse drehen kann.")

    # ---- results
    def _post(self, case, U, R, F, lifted, feqs):
        up = -self.g_dir()
        n_el = len(self.elems)
        ef = np.zeros((n_el, 12))
        for k, e in enumerate(self.elems):
            a, b = e["n"]
            ue = np.concatenate([U[6 * a:6 * a + 6], U[6 * b:6 * b + 6]])
            f = e["kl"] @ (e["T"] @ ue)
            if feqs[k] is not None:
                f = f - feqs[k]
            ef[k] = f
        # internal forces at both ends (sign: N > 0 tension)
        res = {"case": case["name"], "U": U.reshape(-1, 6), "ef": ef, "lifted": lifted, "members": {}, "reactions": [], "warn": []}
        sig = np.zeros((n_el, 2, 5))             # per end: N-stress, bending, tau, von Mises, utilisation
        for k, e in enumerate(self.elems):
            if e["m"] < 0:
                continue
            mb = self.members[e["m"]]
            s = mb["sec"]
            for end, sg in ((0, -1.0), (1, 1.0)):
                o = 6 * end
                N = sg * ef[k, o]
                Vy, Vz, Tq = ef[k, o + 1], ef[k, o + 2], ef[k, o + 3]
                My, Mz = ef[k, o + 4], ef[k, o + 5]
                sn = N / s["A"]
                sb = abs(My) * s["cz"] / s["Iy"] + abs(Mz) * s["cy"] / s["Iz"]
                kv = 1.5 if s["kind"] == "voll" else 2.0
                tau = abs(Tq) / s["Wt"] + kv * math.hypot(Vy, Vz) / s["A"]
                sx = abs(sn) + sb
                sv = math.sqrt(sx * sx + 3 * tau * tau)
                ut = sv * self.gamma_m / mb["fy"] if mb["fy"] > 0 else 0.0
                sig[k, end] = (sn, sb, tau, sv, ut)
        res["sig"] = sig
        gdir = self.g_dir()
        for i, (ids, sl) in self.m_nodes.items():
            mb = self.members[i]
            ks = [k for k, e in enumerate(self.elems) if e["m"] == i]
            if not ks:
                continue
            vals = {"N": [], "Vy": [], "Vz": [], "T": [], "My": [], "Mz": [], "s": [], "sv": [], "util": []}
            for k in ks:
                e = self.elems[k]
                for end, sg in ((0, -1.0), (1, 1.0)):
                    o = 6 * end
                    vals["s"].append(e["s"][end])
                    vals["N"].append(sg * ef[k, o])
                    vals["Vy"].append(-sg * ef[k, o + 1])
                    vals["Vz"].append(-sg * ef[k, o + 2])
                    vals["T"].append(sg * ef[k, o + 3])
                    vals["My"].append(sg * ef[k, o + 4])
                    vals["Mz"].append(sg * ef[k, o + 5])
                    vals["sv"].append(sig[k, end, 3])
                    vals["util"].append(sig[k, end, 4])
            disp = np.array([U[6 * n:6 * n + 3] for n in ids])
            # deflection relative to the chord between the member ends
            p = np.array([self.nodes[n] for n in ids])
            chord = disp[0][None, :] + (disp[-1] - disp[0])[None, :] * ((np.array(sl) - sl[0]) / max(sl[-1] - sl[0], 1e-9))[:, None]
            rel = np.linalg.norm(disp - chord, axis=1)
            nmin = min(vals["N"])
            imin = min(mb["sec"]["Iy"], mb["sec"]["Iz"])
            ncr = math.pi ** 2 * mb["E"] * imin / max(mb["L"], 1e-9) ** 2
            kb = (-nmin * self.gamma_m / ncr) if nmin < 0 and ncr > 0 else 0.0
            um = max(vals["util"])
            res["members"][i] = {"diag": {k: np.array(v) for k, v in vals.items()}, "disp": disp, "sl": np.array(sl), "pos": p,
                                 "Nmax": max(vals["N"]), "Nmin": nmin, "Vmax": max(max(abs(x) for x in vals["Vy"]), max(abs(x) for x in vals["Vz"])),
                                 "Mmax": max(max(abs(x) for x in vals["My"]), max(abs(x) for x in vals["Mz"])), "Tmax": max(abs(x) for x in vals["T"]),
                                 "sv": max(vals["sv"]), "util": um, "safety": (1.0 / um * self.gamma_m) if um > 1e-12 else float("inf"),
                                 "umax": float(np.max(np.linalg.norm(disp, axis=1))), "bow": float(rel.max()),
                                 "bow_ratio": (mb["L"] / rel.max()) if rel.max() > 1e-9 else float("inf"), "Ncr": ncr, "buckle": kb}
        tot = np.zeros(3)
        for k, s in enumerate(self.supports):
            n = self.sup_nodes[k]
            f = np.array([R.get(6 * n + q, 0.0) for q in range(6)])
            if k in lifted:
                f = np.zeros(6)
            v = float(f[:3] @ up)
            h = float(np.linalg.norm(f[:3] - up * v))
            res["reactions"].append({"name": s.get("name", "Lager %d" % (k + 1)), "pos": self.nodes[n], "F": f[:3], "M": f[3:], "V": v, "H": h,
                                     "mu": (h / v) if v > 1e-9 else (float("inf") if h > 1e-6 else 0.0), "lifted": k in lifted,
                                     "ground": bool(s.get("ground"))})
            tot += f[:3]
        res["sumR"] = tot
        res["sumF"] = F.reshape(-1, 6)[:, :3].sum(0)
        res["umax"] = float(np.max(np.linalg.norm(res["U"][:, :3], axis=1)))
        res["umax_node"] = int(np.argmax(np.linalg.norm(res["U"][:, :3], axis=1)))
        mm = res["members"]
        res["util"] = max((m["util"] for m in mm.values()), default=0.0)
        res["util_member"] = max(mm, key=lambda i: mm[i]["util"]) if mm else None
        res["buckle"] = max((m["buckle"] for m in mm.values()), default=0.0)
        res["buckle_member"] = max(mm, key=lambda i: mm[i]["buckle"]) if mm else None
        gr = [r for r in res["reactions"] if r["ground"] and not r["lifted"]]
        vs, hs = sum(r["V"] for r in gr), np.linalg.norm(sum((r["F"] - up * r["V"] for r in gr), np.zeros(3))) if gr else 0.0
        res["mu_need"] = (hs / vs) if vs > 1e-9 else 0.0
        res["slides"] = bool(gr) and res["mu_need"] > self.mu + 1e-9
        res["ok"] = res["util"] <= 1.0 + 1e-9 and res["buckle"] <= 1.0 + 1e-9 and not lifted and not res["slides"]
        if lifted:
            res["warn"].append("%d Aufstandspunkte heben ab: %s" % (len(lifted), ", ".join(res["reactions"][k]["name"] for k in lifted[:6])))
        if res["slides"]:
            res["warn"].append("Rutscht: nötige Reibzahl %.2f ist größer als %.2f" % (res["mu_need"], self.mu))
        return res

    def solve_all(self):
        self.mesh()
        out = {}
        for cs in self.cases:
            try:
                out[cs["name"]] = self.solve(cs)
            except FeaError as e:
                out[cs["name"]] = {"case": cs["name"], "error": "Das Gestell kippt um: die Lasten lassen sich mit den Aufstandspunkten nicht "
                                   "im Gleichgewicht halten." if str(e) == "kippt" else str(e)}
        return out

    # ---- tests
    def direction_test(self, case, pos, force, dirs="26"):
        """force of the same size from many directions at one point, each on top of the case -> list of rows"""
        base = self.load_vector(case)
        n = self.node_at(pos)
        out = []
        for name, v in directions(dirs, self.g_dir()):
            F = base.copy()
            F[6 * n:6 * n + 3] += np.array(v) * force
            self.load_vector(case)                           # restore element loads of the case
            try:
                r = self.solve(case, F)
                out.append({"dir": name, "vec": v, "util": r["util"], "member": r["util_member"], "umax": r["umax"], "buckle": r["buckle"],
                            "lifted": len(r["lifted"]), "ok": r["ok"], "res": r})
            except FeaError as e:
                out.append({"dir": name, "vec": v, "util": float("inf"), "member": None, "umax": float("inf"), "buckle": 0.0, "lifted": -1,
                            "ok": False, "error": "kippt um" if str(e) == "kippt" else str(e), "res": None})
        return out

    def capacity(self, case, pos, vec, fmax=1e9):
        """largest force along vec at pos (on top of the case) before utilisation, buckling, lift-off or sliding reach their limit"""
        n = self.node_at(pos)
        v = _unit(vec)
        base = self.load_vector(case)

        def state(f):
            F = base.copy()
            F[6 * n:6 * n + 3] += v * f
            self.load_vector(case)
            try:
                return self.solve(case, F)
            except FeaError:
                return None
        r0 = state(0.0)
        if r0 is None or not r0["ok"]:
            return {"F": 0.0, "limit": "schon ohne Zusatzkraft nicht in Ordnung", "res": r0}
        lo, hi = 0.0, 1000.0
        while hi < fmax:
            r = state(hi)
            if r is None or not r["ok"]:
                break
            lo, hi = hi, hi * 4
        else:
            return {"F": float("inf"), "limit": "keine Grenze gefunden", "res": r0}
        for _ in range(40):
            mid = (lo + hi) / 2
            r = state(mid)
            if r is not None and r["ok"]:
                lo = mid
            else:
                hi = mid
            if hi - lo < 1e-3 * hi:
                break
        r = state(hi)
        if r is None:
            why = "Kippen"
        elif r["lifted"]:
            why = "Abheben eines Aufstandspunkts"
        elif r["slides"]:
            why = "Rutschen"
        elif r["buckle"] > 1.0:
            why = "Knicken von %s" % self.members[r["buckle_member"]]["name"]
        else:
            why = "Spannung in %s" % self.members[r["util_member"]]["name"]
        return {"F": lo, "limit": why, "res": state(lo)}

    def tipping(self, n_dir=16):
        """tipping angle of the standing frame under its own weight for n directions -> [(azimuth deg, angle deg, direction vector)]"""
        up = -self.g_dir()
        pts = [np.asarray(s["pos"], float) for s in self.supports if s.get("ground")]
        if len(pts) < 2:
            return []
        h = np.array([1.0, 0, 0]) if abs(up[0]) < 0.9 else np.array([0, 1.0, 0])
        e1 = _unit(np.cross(up, h))
        e2 = np.cross(up, e1)
        c = self.cog()
        base = float(np.mean([p @ up for p in pts]))
        hc = float(c @ up) - base
        out = []
        for k in range(n_dir):
            az = 2 * math.pi * k / n_dir
            d = math.cos(az) * e1 + math.sin(az) * e2
            reach = max(float((p - c) @ d) for p in pts)                 # distance from the centre of gravity to the tipping edge
            ang = 90.0 if hc <= 1e-9 else math.degrees(math.atan2(reach, hc))
            out.append((math.degrees(az), max(ang, 0.0), d))
        return out

    def modal(self, n=6):
        """first natural frequencies [Hz] with lumped masses (own weight and extra masses of the first load case)"""
        if self.nodes is None:
            self.mesh()
        nd = 6 * len(self.nodes)
        if nd > 3600:
            raise FeaError("Für die Eigenfrequenzen ist das Modell zu fein (%d Knoten, höchstens 600). Elementlänge größer wählen." % len(self.nodes))
        Mv = np.zeros(nd)
        for e in self.elems:
            if e["m"] < 0:
                continue
            mb = self.members[e["m"]]
            me = mb["mass"] * e["L"] / max(mb["L"], 1e-9) * 1e-3           # t (N s2/mm)
            for nn in e["n"]:
                Mv[6 * nn:6 * nn + 3] += me / 2
                Mv[6 * nn + 3:6 * nn + 6] += me * e["L"] ** 2 / 24
        for l in self.cases[0]["loads"]:
            if l["type"] == "m":
                nn = self.node_at(l["pos"])
                Mv[6 * nn:6 * nn + 3] += float(l["kg"]) * 1e-3
        fixed = set()
        for k, s in enumerate(self.supports):
            for d in range(6):
                if s["fix"][d]:
                    fixed.add(6 * self.sup_nodes[k] + d)
        free = np.array([i for i in range(nd) if i not in fixed], int)
        mf = np.clip(Mv[free], 1e-12, None)
        A = self.K[np.ix_(free, free)] / np.sqrt(mf)[:, None] / np.sqrt(mf)[None, :]
        w, v = np.linalg.eigh((A + A.T) / 2)
        out = []
        for k in range(len(w)):
            if w[k] > 1e-6:
                shape = np.zeros(nd)
                shape[free] = v[:, k] / np.sqrt(mf)
                out.append((math.sqrt(w[k]) / (2 * math.pi), shape.reshape(-1, 6)))
            if len(out) >= n:
                break
        return out

    # ---- ground
    def set_ground(self, kind="aufliegend", tol=None):
        """supports at the lowest points of the model (seen along gravity). kind: aufliegend | gelenkig | eingespannt"""
        up = -self.g_dir()
        used = self.used()
        if not used:
            return 0
        low = {}
        for i in used:
            mb = self.members[i]
            if mb.get("shape") is not None:
                bb = mb["shape"].BoundingBox()
                low[i] = min(float(np.array(c) @ up) for c in ((bb.xmin, bb.ymin, bb.zmin), (bb.xmax, bb.ymax, bb.zmax)))
            else:
                low[i] = min(float(q @ up) for q in mb["line"]) - mb["dim"] / 2 * (1 - abs(_unit(mb["line"][-1] - mb["line"][0]) @ up))
        zmin = min(low.values())
        size = max(max(float(q @ up) for i in used for q in self.members[i]["line"]) - zmin, 1.0)
        tol = tol if tol is not None else max(2.0, 0.003 * size)
        self.supports = [s for s in self.supports if not s.get("ground") and s.get("kind") not in ("gelenkig", "eingespannt")]
        seen = []
        fix = {"aufliegend": [1, 1, 1, 0, 0, 0], "gelenkig": [1, 1, 1, 0, 0, 0], "eingespannt": [1, 1, 1, 1, 1, 1]}[kind]
        for i in used:
            if low[i] - zmin > tol:
                continue
            mb = self.members[i]
            e0 = min(float(mb["line"][0] @ up), float(mb["line"][-1] @ up))
            for p in (mb["line"][0], mb["line"][-1]):
                if float(p @ up) - e0 > max(mb["dim"], 0.02 * mb["L"]):
                    continue                                  # the upper end of a standing member
                if any(np.linalg.norm(p - q) < 1.0 for q in seen):
                    continue
                seen.append(p)
                self.supports.append({"pos": [float(x) for x in p], "fix": [bool(x) for x in fix], "ground": kind == "aufliegend",
                                      "name": "Boden %d" % len(seen), "kind": kind})
        # members lying flat on the ground: both ends are found already; add the middle of long ones
        self.nodes = None
        return len(seen)


def _snap_s(mb, s):
    if s < 0.5:
        return 0.0
    if s > mb["L"] - 0.5:
        return mb["L"]
    return s


def new_case(name, gravity=True):
    return {"name": name, "gravity": gravity, "g_factor": 1.0, "acc": [0.0, 0.0, 0.0], "loads": [], "note": ""}


def directions(kind, gdir=(0, 0, -1)):
    """named unit vectors: '6' axes, '26' axes + diagonals, 'ring12' / 'ring24' horizontal ring"""
    if kind in ("6", "26"):
        out = []
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    n = abs(x) + abs(y) + abs(z)
                    if n == 0 or (kind == "6" and n != 1):
                        continue
                    name = "".join(("%s%s" % ("+" if v > 0 else "-", a)) for a, v in zip("XYZ", (x, y, z)) if v)
                    out.append((name, tuple(_unit((x, y, z)))))
        return out
    n = 24 if kind == "ring24" else 12
    up = -_unit(gdir)
    h = np.array([1.0, 0, 0]) if abs(up[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = _unit(np.cross(up, h))
    e2 = np.cross(up, e1)
    return [("%d°" % round(360.0 * k / n), tuple(math.cos(2 * math.pi * k / n) * e1 + math.sin(2 * math.pi * k / n) * e2)) for k in range(n)]


# ==========================================================================
# 3. from an assembly / a part
# ==========================================================================
def members_from_bodies(bodies, materials, default_material, progress=None, min_len=0.0):
    """bodies: [(name, solid (located), material name, component id)] -> members, notes"""
    out, notes = [], []
    for k, (name, solid, mat_name, comp) in enumerate(bodies):
        if progress:
            progress(k, len(bodies), name)
        mat = materials.get(mat_name)
        note = None
        if mat is None or not mat.get("rho"):
            note = "Werkstoff '%s' unbekannt oder ohne Dichte - gerechnet mit %s" % (mat_name, default_material)
            mat_name, mat = default_material, materials[default_material]
        try:
            mb = member_from_solid(solid, name, mat_name, mat, comp)
        except Exception as e:
            notes.append("%s: nicht als Stab lesbar (%s) - ausgelassen" % (name, e))
            continue
        if note:
            mb["warn"].append(note)
        if not mat.get("E") or not mat.get("fy"):
            mb["include"] = False
            mb["warn"].append("Werkstoff ohne E-Modul oder Festigkeit - zählt nur mit seinem Gewicht")
        if mb["L"] < min_len:
            mb["include"] = False
            mb["warn"].append("Kleinteil (%.0f mm) - zählt nur mit seinem Gewicht" % mb["L"])
        out.append(mb)
    return out, notes


def to_store(model):
    """what is saved with the assembly (positions instead of node numbers)"""
    return {"down": model.down, "gap": model.gap, "elem_len": model.elem_len, "gamma_m": model.gamma_m, "mu": model.mu,
            "defl_limit": model.defl_limit, "extra_weight": model.extra_weight,
            "supports": [{"pos": [float(x) for x in s["pos"]], "fix": [bool(x) for x in s["fix"]], "ground": bool(s.get("ground")),
                          "name": s.get("name", ""), "kind": s.get("kind", "")} for s in model.supports],
            "cases": [{"name": c["name"], "gravity": bool(c["gravity"]), "g_factor": float(c["g_factor"]), "acc": [float(x) for x in c["acc"]],
                       "note": c.get("note", ""),
                       "loads": [{k: ([float(x) for x in v] if isinstance(v, (list, tuple, np.ndarray)) else v) for k, v in l.items()} for l in c["loads"]]}
                      for c in model.cases],
            "points": [{"name": model.members[p["member"]]["name"], "s": float(p["s"])} for p in model.points if p["member"] < len(model.members)],
            "exclude": [m["name"] for m in model.members if not m["include"]],
            "conn": [{"a": model.members[c["i"]]["name"], "b": model.members[c["j"]]["name"], "kind": c["kind"]} for c in model.connections
                     if c["kind"] != "starr"]}


def from_store(model, d):
    if not d:
        return
    for k in ("down", "gap", "elem_len", "gamma_m", "mu", "defl_limit", "extra_weight"):
        if k in d:
            setattr(model, k, d[k])
    names = {m["name"]: i for i, m in enumerate(model.members)}
    if "supports" in d:
        model.supports = [dict(s) for s in d["supports"]]
    if "cases" in d:
        model.cases = [dict(c, loads=[dict(l) for l in c.get("loads", [])]) for c in d["cases"]] or [new_case("Eigengewicht")]
        for c in model.cases:
            for l in c["loads"]:
                if l["type"] == "q":
                    l["member"] = names.get(l.get("name"), l.get("member", -1))
    if "points" in d:
        model.points = [{"member": names[p["name"]], "s": p["s"]} for p in d["points"] if p["name"] in names]
    for n in d.get("exclude", []):
        if n in names:
            model.members[names[n]]["include"] = False
    for c in d.get("conn", []):
        for cc in model.connections:
            if {model.members[cc["i"]]["name"], model.members[cc["j"]]["name"]} == {c["a"], c["b"]}:
                cc["kind"] = c["kind"]
