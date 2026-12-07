# ==========================================================================
# PA CAD - pacad_sketch.py
# Version : 5.0.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : 2D-Skizzen: Geometrie, Abhaengigkeiten, Bemassungen,
#           Constraint-Solver (Gauss-Newton), Profilerkennung,
#           DXF-Import, Projektion von Flaechenkanten
# ==========================================================================
import math
import copy

import numpy as np
import cadquery as cq
from OCP.BRepClass import BRepClass_FaceClassifier
from OCP.TopAbs import TopAbs_IN
from OCP.gp import gp_Pnt

VERSION = "5.0.0"

DIM_TYPES = ("dist", "hdist", "vdist", "len", "dia", "rad", "angle", "pldist")
GEO_CONS = ("coincident", "horizontal", "vertical", "parallel", "perpendicular",
            "equal", "tangent", "fix", "midpoint", "on", "concentric", "collinear", "symmetric")

CONS_LABEL = {
    "coincident": "K", "horizontal": "H", "vertical": "V", "parallel": "∥",
    "perpendicular": "⊥", "equal": "=", "tangent": "T", "fix": "F",
    "midpoint": "M", "on": "∈", "concentric": "◎", "collinear": "≡", "symmetric": "⇹",
}


class SketchError(Exception):
    pass


# --------------------------------------------------------------------------
# Data model helpers
# --------------------------------------------------------------------------
def new_sketch(plane=None):
    if plane is None:
        plane = {"o": [0, 0, 0], "x": [1, 0, 0], "n": [0, 0, 1]}
    return {
        "plane": plane,
        "pts": [{"id": 0, "x": 0.0, "y": 0.0, "fix": True, "ref": True}],
        "ents": [],
        "cons": [],
        "next": 1,
    }


def plane_for(name, off=0.0):
    if name == "XY":
        return {"o": [0, 0, off], "x": [1, 0, 0], "n": [0, 0, 1]}
    if name == "XZ":
        return {"o": [0, -off, 0], "x": [1, 0, 0], "n": [0, -1, 0]}
    if name == "YZ":
        return {"o": [off, 0, 0], "x": [0, 1, 0], "n": [1, 0, 0]}
    raise SketchError("Ebene unbekannt")


def cq_plane(pl):
    return cq.Plane(origin=cq.Vector(*pl["o"]), xDir=cq.Vector(*pl["x"]),
                    normal=cq.Vector(*pl["n"]))


class Sk:
    """Convenience wrapper around a sketch dict."""

    def __init__(self, d):
        self.d = d

    def nid(self):
        i = self.d["next"]
        self.d["next"] = i + 1
        return i

    def pt(self, pid):
        for p in self.d["pts"]:
            if p["id"] == pid:
                return p
        raise SketchError("Punkt %s fehlt" % pid)

    def ent(self, eid):
        for e in self.d["ents"]:
            if e["id"] == eid:
                return e
        raise SketchError("Element %s fehlt" % eid)

    def add_point(self, x, y, fix=False, ref=False):
        pid = self.nid()
        self.d["pts"].append({"id": pid, "x": float(x), "y": float(y), "fix": fix, "ref": ref})
        return pid

    def add_line(self, p1, p2, cons=False, ref=False):
        eid = self.nid()
        self.d["ents"].append({"id": eid, "t": "line", "p1": p1, "p2": p2, "cons": cons, "ref": ref})
        return eid

    def add_circle(self, c, r, cons=False, ref=False):
        eid = self.nid()
        self.d["ents"].append({"id": eid, "t": "circle", "c": c, "r": float(r), "cons": cons, "ref": ref})
        return eid

    def add_arc(self, c, p1, p2, cons=False, ref=False):
        eid = self.nid()
        self.d["ents"].append({"id": eid, "t": "arc", "c": c, "p1": p1, "p2": p2, "cons": cons, "ref": ref})
        return eid

    def add_cons(self, t, p=None, e=None, **kw):
        c = {"t": t, "p": list(p or []), "e": list(e or [])}
        c.update(kw)
        self.d["cons"].append(c)
        return c

    def xy(self, pid):
        p = self.pt(pid)
        return p["x"], p["y"]

    def radius(self, e):
        if e["t"] == "circle":
            return e["r"]
        cx, cy = self.xy(e["c"])
        x, y = self.xy(e["p1"])
        return math.hypot(x - cx, y - cy)

    def used_points(self):
        used = {0} | set(self.d.get("free", []))
        for e in self.d["ents"]:
            for k in ("p1", "p2", "c"):
                if k in e:
                    used.add(e[k])
        for c in self.d["cons"]:
            used.update(c.get("p", []))
        return used

    def delete_entity(self, eid):
        self.d["ents"] = [e for e in self.d["ents"] if e["id"] != eid]
        self.d["cons"] = [c for c in self.d["cons"] if eid not in c.get("e", [])]
        self.cleanup()

    def delete_point(self, pid):
        if pid == 0:
            return
        if pid in self.d.get("free", []):
            self.d["free"].remove(pid)
        self.d["ents"] = [e for e in self.d["ents"]
                          if pid not in (e.get("p1"), e.get("p2"), e.get("c"))]
        self.d["cons"] = [c for c in self.d["cons"] if pid not in c.get("p", [])]
        self.cleanup()

    def cleanup(self):
        ents = {e["id"] for e in self.d["ents"]}
        self.d["cons"] = [c for c in self.d["cons"] if all(x in ents for x in c.get("e", []))]
        used = self.used_points()
        self.d["pts"] = [p for p in self.d["pts"] if p["id"] in used]
        pids = {p["id"] for p in self.d["pts"]}
        self.d["cons"] = [c for c in self.d["cons"] if all(x in pids for x in c.get("p", []))]

    # ---- measurement of a dimension constraint (current geometry)
    def measure(self, c):
        t = c["t"]
        if t in ("dist", "hdist", "vdist"):
            (x1, y1), (x2, y2) = self.xy(c["p"][0]), self.xy(c["p"][1])
            if t == "dist":
                return math.hypot(x2 - x1, y2 - y1)
            if t == "hdist":
                return abs(x2 - x1)
            return abs(y2 - y1)
        if t == "len":
            e = self.ent(c["e"][0])
            (x1, y1), (x2, y2) = self.xy(e["p1"]), self.xy(e["p2"])
            return math.hypot(x2 - x1, y2 - y1)
        if t == "dia":
            return 2 * self.radius(self.ent(c["e"][0]))
        if t == "rad":
            return self.radius(self.ent(c["e"][0]))
        if t == "angle":
            a = self._line_angle(c["e"][0], c["e"][1])
            return abs(math.degrees(a))
        if t == "pldist":
            px, py = self.xy(c["p"][0])
            e = self.ent(c["e"][0])
            (x1, y1), (x2, y2) = self.xy(e["p1"]), self.xy(e["p2"])
            L = math.hypot(x2 - x1, y2 - y1) or 1e-12
            return abs((x2 - x1) * (y1 - py) - (x1 - px) * (y2 - y1)) / L
        return 0.0

    def _line_angle(self, l1, l2):
        e1, e2 = self.ent(l1), self.ent(l2)
        (a1, b1), (a2, b2) = self.xy(e1["p1"]), self.xy(e1["p2"])
        (c1, d1), (c2, d2) = self.xy(e2["p1"]), self.xy(e2["p2"])
        ux, uy = a2 - a1, b2 - b1
        vx, vy = c2 - c1, d2 - d1
        return math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)


# --------------------------------------------------------------------------
# Solver
# --------------------------------------------------------------------------
def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class Solver:
    def __init__(self, sketch, env, evaluate, drag=None):
        self.sk = Sk(sketch)
        self.env = env
        self.evaluate = evaluate
        self.drag = drag or {}     # pid -> (x, y) temporarily fixed
        self.var = []              # (kind, obj) kind 'x','y','r'
        self.pidx = {}
        self.ridx = {}
        for p in sketch["pts"]:
            if p.get("fix") or p.get("ref") or p["id"] in self.drag:
                continue
            self.pidx[p["id"]] = len(self.var)
            self.var.append(("x", p))
            self.var.append(("y", p))
        for e in sketch["ents"]:
            if e["t"] == "circle" and not e.get("ref"):
                self.ridx[e["id"]] = len(self.var)
                self.var.append(("r", e))
        self.targets = {}
        for i, c in enumerate(sketch["cons"]):
            if c["t"] in DIM_TYPES and not c.get("driven"):
                v = self.evaluate(c["val"], env)
                if c["t"] == "angle":
                    v = math.radians(v)
                self.targets[i] = v

    def x0(self):
        out = []
        for kind, o in self.var:
            out.append(o["r"] if kind == "r" else o[kind])
        return np.array(out, dtype=float)

    def apply(self, x):
        for (kind, o), v in zip(self.var, x):
            o["r" if kind == "r" else kind] = float(v)

    def _P(self, x, pid):
        if pid in self.pidx:
            i = self.pidx[pid]
            return x[i], x[i + 1]
        if pid in self.drag:
            return self.drag[pid]
        p = self.sk.pt(pid)
        return p["x"], p["y"]

    def _R(self, x, e):
        if e["t"] == "circle":
            if e["id"] in self.ridx:
                return x[self.ridx[e["id"]]]
            return e["r"]
        cx, cy = self._P(x, e["c"])
        px, py = self._P(x, e["p1"])
        return math.hypot(px - cx, py - cy)

    def _C(self, e):
        return e["c"]

    def residuals(self, x):
        sk = self.sk
        r = []
        P = lambda pid: self._P(x, pid)
        # implicit: arcs keep equal radius at both ends
        for e in sk.d["ents"]:
            if e["t"] == "arc":
                cx, cy = P(e["c"])
                x1, y1 = P(e["p1"])
                x2, y2 = P(e["p2"])
                r.append(math.hypot(x1 - cx, y1 - cy) - math.hypot(x2 - cx, y2 - cy))
        for i, c in enumerate(sk.d["cons"]):
            t = c["t"]
            if c.get("driven"):
                continue
            ps, es = c.get("p", []), [sk.ent(k) for k in c.get("e", [])]
            if t == "coincident":
                (a, b), (cc, d) = P(ps[0]), P(ps[1])
                r += [a - cc, b - d]
            elif t in ("horizontal", "vertical"):
                if es:
                    (a, b), (cc, d) = P(es[0]["p1"]), P(es[0]["p2"])
                else:
                    (a, b), (cc, d) = P(ps[0]), P(ps[1])
                r.append(b - d if t == "horizontal" else a - cc)
            elif t in ("parallel", "perpendicular"):
                (a1, b1), (a2, b2) = P(es[0]["p1"]), P(es[0]["p2"])
                (c1, d1), (c2, d2) = P(es[1]["p1"]), P(es[1]["p2"])
                ux, uy, vx, vy = a2 - a1, b2 - b1, c2 - c1, d2 - d1
                n = (math.hypot(ux, uy) * math.hypot(vx, vy)) or 1e-12
                r.append((ux * vy - uy * vx) / n if t == "parallel" else (ux * vx + uy * vy) / n)
            elif t == "equal":
                def size(e):
                    if e["t"] == "line":
                        (a, b), (cc, d) = P(e["p1"]), P(e["p2"])
                        return math.hypot(cc - a, d - b)
                    return self._R(x, e)
                r.append(size(es[0]) - size(es[1]))
            elif t == "tangent":
                l = [e for e in es if e["t"] == "line"]
                k = [e for e in es if e["t"] != "line"]
                shared = None
                if l and k and k[0]["t"] == "arc":
                    sh = {l[0]["p1"], l[0]["p2"]} & {k[0]["p1"], k[0]["p2"]}
                    shared = next(iter(sh)) if sh else None
                if shared is not None:
                    (a1, b1), (a2, b2) = P(l[0]["p1"]), P(l[0]["p2"])
                    cx, cy = P(k[0]["c"])
                    px, py = P(shared)
                    n = (math.hypot(a2 - a1, b2 - b1) * math.hypot(px - cx, py - cy)) or 1e-12
                    r.append(((a2 - a1) * (px - cx) + (b2 - b1) * (py - cy)) / n)
                elif l and k:
                    (a1, b1), (a2, b2) = P(l[0]["p1"]), P(l[0]["p2"])
                    cx, cy = P(k[0]["c"])
                    L = math.hypot(a2 - a1, b2 - b1) or 1e-12
                    dist = abs((a2 - a1) * (b1 - cy) - (a1 - cx) * (b2 - b1)) / L
                    r.append(dist - self._R(x, k[0]))
                elif len(k) == 2:
                    (c1x, c1y), (c2x, c2y) = P(k[0]["c"]), P(k[1]["c"])
                    d = math.hypot(c2x - c1x, c2y - c1y)
                    r1, r2 = self._R(x, k[0]), self._R(x, k[1])
                    if c.get("inner"):
                        r.append(d - abs(r1 - r2))
                    else:
                        r.append(d - (r1 + r2))
            elif t == "fix":
                a, b = P(ps[0])
                r += [a - c["x"], b - c["y"]]
            elif t == "midpoint":
                a, b = P(ps[0])
                (x1, y1), (x2, y2) = P(es[0]["p1"]), P(es[0]["p2"])
                r += [a - (x1 + x2) / 2, b - (y1 + y2) / 2]
            elif t == "concentric":
                if es[0]["c"] != es[1]["c"]:
                    (a, b), (cc, d) = P(es[0]["c"]), P(es[1]["c"])
                    r += [a - cc, b - d]
            elif t == "collinear":
                (a1, b1), (a2, b2) = P(es[0]["p1"]), P(es[0]["p2"])
                (c1, d1), (c2, d2) = P(es[1]["p1"]), P(es[1]["p2"])
                ux, uy = a2 - a1, b2 - b1
                L = math.hypot(ux, uy) or 1e-12
                # both end points of line 2 on the (infinite) line 1
                r.append((ux * (d1 - b1) - uy * (c1 - a1)) / L)
                r.append((ux * (d2 - b1) - uy * (c2 - a1)) / L)
            elif t == "symmetric":
                # points p0, p1 mirror images about the line e0
                (a, b), (cc, d) = P(ps[0]), P(ps[1])
                (x1, y1), (x2, y2) = P(es[0]["p1"]), P(es[0]["p2"])
                ux, uy = x2 - x1, y2 - y1
                L = math.hypot(ux, uy) or 1e-12
                mx, my = (a + cc) / 2, (b + d) / 2
                r.append((ux * (my - y1) - uy * (mx - x1)) / L)
                r.append((ux * (cc - a) + uy * (d - b)) / L)
            elif t == "on":
                a, b = P(ps[0])
                e = es[0]
                if e["t"] == "line":
                    (x1, y1), (x2, y2) = P(e["p1"]), P(e["p2"])
                    L = math.hypot(x2 - x1, y2 - y1) or 1e-12
                    r.append(((x2 - x1) * (y1 - b) - (x1 - a) * (y2 - y1)) / L)
                else:
                    cx, cy = P(e["c"])
                    r.append(math.hypot(a - cx, b - cy) - self._R(x, e))
            elif t in DIM_TYPES:
                v = self.targets[i]
                if t == "dist":
                    (a, b), (cc, d) = P(ps[0]), P(ps[1])
                    r.append(math.hypot(cc - a, d - b) - v)
                elif t == "hdist":
                    (a, b), (cc, d) = P(ps[0]), P(ps[1])
                    r.append(c.get("sign", 1) * (cc - a) - v)
                elif t == "vdist":
                    (a, b), (cc, d) = P(ps[0]), P(ps[1])
                    r.append(c.get("sign", 1) * (d - b) - v)
                elif t == "len":
                    (a, b), (cc, d) = P(es[0]["p1"]), P(es[0]["p2"])
                    r.append(math.hypot(cc - a, d - b) - v)
                elif t == "dia":
                    r.append(2 * self._R(x, es[0]) - v)
                elif t == "rad":
                    r.append(self._R(x, es[0]) - v)
                elif t == "angle":
                    (a1, b1), (a2, b2) = P(es[0]["p1"]), P(es[0]["p2"])
                    (c1, d1), (c2, d2) = P(es[1]["p1"]), P(es[1]["p2"])
                    ux, uy, vx, vy = a2 - a1, b2 - b1, c2 - c1, d2 - d1
                    ang = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
                    r.append(_wrap(ang - c.get("sign", 1) * v))
                elif t == "pldist":
                    a, b = P(ps[0])
                    (x1, y1), (x2, y2) = P(es[0]["p1"]), P(es[0]["p2"])
                    L = math.hypot(x2 - x1, y2 - y1) or 1e-12
                    r.append(c.get("sign", 1) * ((x2 - x1) * (y1 - b) - (x1 - a) * (y2 - y1)) / L - v)
        return np.array(r, dtype=float)

    def jacobian(self, x, r0):
        n = len(x)
        J = np.zeros((len(r0), n))
        for j in range(n):
            h = 1e-7 * max(1.0, abs(x[j]))
            xp = x.copy()
            xp[j] += h
            J[:, j] = (self.residuals(xp) - r0) / h
        return J

    def solve(self, iters=60, tol=1e-8):
        x = self.x0()
        n = len(x)
        r = self.residuals(x)
        if n == 0:
            return bool(np.all(np.abs(r) < 1e-6)) if len(r) else True, 0
        if len(r) == 0:
            return True, n
        err = float(np.linalg.norm(r))
        for _ in range(iters):
            if err < tol:
                break
            J = self.jacobian(x, r)
            dx = np.linalg.lstsq(J, -r, rcond=None)[0]
            step = 1.0
            improved = False
            for _ls in range(12):
                xn = x + step * dx
                rn = self.residuals(xn)
                en = float(np.linalg.norm(rn))
                if en < err:
                    x, r, err = xn, rn, en
                    improved = True
                    break
                step *= 0.5
            if not improved:
                break
        ok = err < 1e-5
        J = self.jacobian(x, r)
        rank = np.linalg.matrix_rank(J, tol=1e-6) if J.size else 0
        dof = n - rank
        if ok:
            self.apply(x)
        return ok, int(dof)


def solve_sketch(sketch, env, evaluate, drag=None):
    """Solve in place. Returns (ok, dof)."""
    s = Solver(sketch, env, evaluate, drag)
    ok, dof = s.solve()
    if ok and drag:
        for pid, (x, y) in drag.items():
            p = Sk(sketch).pt(pid)
            p["x"], p["y"] = x, y
    return ok, dof


def overconstrained(sketch, env, evaluate):
    """Return True when the newest constraint conflicts or is redundant."""
    test = copy.deepcopy(sketch)
    ok, dof = solve_sketch(test, env, evaluate)
    if not ok:
        return True
    base = copy.deepcopy(sketch)
    base["cons"] = base["cons"][:-1]
    s1 = Solver(base, env, evaluate)
    s2 = Solver(test, env, evaluate)
    x1, x2 = s1.x0(), s2.x0()
    r1, r2 = s1.residuals(x1), s2.residuals(x2)
    if len(x1) == 0:
        return False
    rk1 = np.linalg.matrix_rank(s1.jacobian(x1, r1), tol=1e-6) if len(r1) else 0
    rk2 = np.linalg.matrix_rank(s2.jacobian(x2, r2), tol=1e-6) if len(r2) else 0
    return rk2 <= rk1


# --------------------------------------------------------------------------
# Geometry output
# --------------------------------------------------------------------------
def arc_mid(sk, e):
    cx, cy = sk.xy(e["c"])
    x1, y1 = sk.xy(e["p1"])
    x2, y2 = sk.xy(e["p2"])
    a1 = math.atan2(y1 - cy, x1 - cx)
    a2 = math.atan2(y2 - cy, x2 - cx)
    while a2 <= a1:
        a2 += 2 * math.pi
    am = (a1 + a2) / 2
    r = math.hypot(x1 - cx, y1 - cy)
    return cx + r * math.cos(am), cy + r * math.sin(am), a1, a2, r


def sample_entity(sk, e, n_arc=48):
    """2D polyline of an entity (sketch coords)."""
    if e["t"] == "line":
        return [sk.xy(e["p1"]), sk.xy(e["p2"])]
    if e["t"] == "circle":
        cx, cy = sk.xy(e["c"])
        r = e["r"]
        return [(cx + r * math.cos(2 * math.pi * i / n_arc), cy + r * math.sin(2 * math.pi * i / n_arc))
                for i in range(n_arc + 1)]
    cx, cy = sk.xy(e["c"])
    _, _, a1, a2, r = arc_mid(sk, e)
    n = max(4, int(n_arc * (a2 - a1) / (2 * math.pi)))
    return [(cx + r * math.cos(a1 + (a2 - a1) * i / n), cy + r * math.sin(a1 + (a2 - a1) * i / n))
            for i in range(n + 1)]


def _edge3d(sk, e, pl):
    w = lambda p: pl.toWorldCoords(p)
    if e["t"] == "line":
        p1, p2 = sk.xy(e["p1"]), sk.xy(e["p2"])
        if math.hypot(p2[0] - p1[0], p2[1] - p1[1]) < 1e-7:
            return None
        return cq.Edge.makeLine(w(p1), w(p2))
    if e["t"] == "circle":
        return cq.Edge.makeCircle(e["r"], pnt=w(sk.xy(e["c"])), dir=pl.zDir)
    mx, my, a1, a2, r = arc_mid(sk, e)
    return cq.Edge.makeThreePointArc(w(sk.xy(e["p1"])), w((mx, my)), w(sk.xy(e["p2"])))


def _poly_area(pts):
    a = 0.0
    for i in range(len(pts) - 1):
        a += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
    return abs(a) / 2


def _inside(face, vec):
    cl = BRepClass_FaceClassifier(face.wrapped, gp_Pnt(vec.x, vec.y, vec.z), 1e-6)
    return cl.State() == TopAbs_IN


# --------------------------------------------------------------------------
# Profiles like Inventor: the sketch geometry is treated as a planar arrangement.
# All curves are split at every intersection (also T-joints and crossings), loose
# lines that stick out do not matter, tiny gaps are closed. Every smallest closed
# area is one profile (two overlapping rectangles = 3 profiles).
# --------------------------------------------------------------------------
SNAP_TOL = 0.01          # mm: end points closer than this are treated as one point


def _snapped_points(sk, ents):
    """Coordinates of the used points; end points closer than SNAP_TOL share one position."""
    used = []
    for e in ents:
        for k in ("p1", "p2", "c"):
            if e.get(k) is not None and e[k] not in used:
                used.append(e[k])
    pos = {pid: list(sk.xy(pid)) for pid in used}
    ends = [pid for pid in used if any(e.get("p1") == pid or e.get("p2") == pid for e in ents)]
    for a_i, a in enumerate(ends):
        for b in ends[a_i + 1:]:
            pa, pb = pos[a], pos[b]
            if pa is not pb and math.hypot(pa[0] - pb[0], pa[1] - pb[1]) < SNAP_TOL:
                pos[b] = pa
    return pos


def _arr_edges(sketch):
    sk = Sk(sketch)
    pl = cq_plane(sketch["plane"])
    ents = [e for e in sketch["ents"] if not e.get("cons") and not e.get("ref")]
    pos = _snapped_points(sk, ents)
    w = lambda pid: pl.toWorldCoords(tuple(pos[pid]))
    edges = []
    for e in ents:
        try:
            if e["t"] == "line":
                a, b = pos[e["p1"]], pos[e["p2"]]
                if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-7:
                    continue
                edges.append(cq.Edge.makeLine(w(e["p1"]), w(e["p2"])))
            elif e["t"] == "circle":
                edges.append(cq.Edge.makeCircle(e["r"], pnt=w(e["c"]), dir=pl.zDir))
            else:
                mx, my, a1, a2, r = arc_mid(sk, e)
                edges.append(cq.Edge.makeThreePointArc(w(e["p1"]), pl.toWorldCoords((mx, my)), w(e["p2"])))
        except Exception:
            continue
    return edges, pl


def _arrangement(sketch):
    """Smallest closed areas of the sketch -> list of cq.Face (in the sketch plane)."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Splitter
    from OCP.TopTools import TopTools_ListOfShape
    edges, pl = _arr_edges(sketch)
    if not edges:
        return []
    loc = []
    for ed in edges:
        for t in range(9):
            v = pl.toLocalCoords(ed.positionAt(t / 8.0))
            loc.append((v.x, v.y))
    x0, x1 = min(p[0] for p in loc), max(p[0] for p in loc)
    y0, y1 = min(p[1] for p in loc), max(p[1] for p in loc)
    m = max(x1 - x0, y1 - y0, 1.0) * 0.25 + 10.0
    X0, X1, Y0, Y1 = x0 - m, x1 + m, y0 - m, y1 + m
    corners = [pl.toWorldCoords(q) for q in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))]
    big = cq.Face.makeFromWires(cq.Wire.makePolygon(corners + [corners[0]]))
    args, tools = TopTools_ListOfShape(), TopTools_ListOfShape()
    args.Append(big.wrapped)
    for ed in edges:
        tools.Append(ed.wrapped)
    sp = BRepAlgoAPI_Splitter()
    sp.SetArguments(args)
    sp.SetTools(tools)
    sp.SetFuzzyValue(1e-4)
    sp.SetNonDestructive(True)
    sp.Build()
    if not sp.IsDone():
        raise SketchError("Profile konnten nicht ermittelt werden")
    res = cq.Shape.cast(sp.Shape())
    out = []
    tol = m * 0.01
    for f in res.Faces():
        bb = f.BoundingBox()
        lb = [pl.toLocalCoords(cq.Vector(x, y, z)) for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax)
              for z in (bb.zmin, bb.zmax)]
        lx0, lx1 = min(v.x for v in lb), max(v.x for v in lb)
        ly0, ly1 = min(v.y for v in lb), max(v.y for v in lb)
        if lx0 < X0 + tol or lx1 > X1 - tol or ly0 < Y0 + tol or ly1 > Y1 - tol:
            continue                     # the outside area
        if abs(f.Area()) < 1e-6:
            continue
        out.append(cq.Face(f.wrapped))
    return out


def _interior_point(face):
    """A point inside the face (not on its border)."""
    try:
        vs, tris = face.tessellate(0.05, 0.3)
        best = max(tris, key=lambda t: (vs[t[1]] - vs[t[0]]).cross(vs[t[2]] - vs[t[0]]).Length)
        return (vs[best[0]] + vs[best[1]] + vs[best[2]]) * (1.0 / 3.0)
    except Exception:
        return face.Center()


def merge_faces(faces):
    """Adjacent profiles become one face (no seam in the solid); separate ones stay separate."""
    faces = list(faces)
    if len(faces) < 2:
        return faces
    try:
        sh = faces[0].fuse(*faces[1:]).clean()
        fs = sh.Faces()
        return fs if fs else faces
    except Exception:
        return faces


def profile_regions(sketch):
    """All profiles like Inventor -> [(face, depth)], largest first. depth = how many other
    profiles' outlines enclose it (0 = outer, 1 = island in a hole ...)."""
    faces = _arrangement(sketch)
    faces.sort(key=lambda f: -abs(f.Area()))
    outer = []
    for f in faces:
        try:
            outer.append(cq.Face.makeFromWires(f.outerWire()))
        except Exception:
            outer.append(f)
    out = []
    for i, f in enumerate(faces):
        ip = _interior_point(f)
        d = 0
        for j, o in enumerate(outer):
            if j != i and abs(o.Area()) > abs(outer[i].Area()) + 1e-9 and _inside(o, ip) and not _inside(faces[j], ip):
                d += 1
        out.append((f, d))
    return out


def profile_faces(sketch):
    """Faces used when a feature has no explicit profile choice (old files):
    all outer profiles (even depth), adjacent ones merged."""
    if not [e for e in sketch["ents"] if not e.get("cons") and not e.get("ref")]:
        raise SketchError("Skizze enthaelt keine Geometrie")
    regs = profile_regions(sketch)
    if not regs:
        raise SketchError("keine geschlossene Kontur in der Skizze")
    return merge_faces([f for f, d in regs if d % 2 == 0])


def path_wires(sketch):
    """Wires (open or closed) of the normal geometry - path for a sweep."""
    sk = Sk(sketch)
    pl = cq_plane(sketch["plane"])
    edges = []
    for e in sketch["ents"]:
        if e.get("cons") or e.get("ref"):
            continue
        ed = _edge3d(sk, e, pl)
        if ed is not None:
            edges.append(ed)
    if not edges:
        raise SketchError("Pfad-Skizze enthaelt keine Geometrie")
    return sorted(cq.Wire.combine(edges, tol=1e-5), key=lambda w: -w.Length())


def skeleton_lines(sketch):
    """Lines of the sketch as 3D segments ((x,y,z), (x,y,z)) plus the plane normal.
    Construction and reference lines are skipped."""
    sk = Sk(sketch)
    pl = cq_plane(sketch["plane"])
    out = []
    for e in sketch["ents"]:
        if e["t"] != "line" or e.get("cons") or e.get("ref"):
            continue
        a, b = pl.toWorldCoords(sk.xy(e["p1"])), pl.toWorldCoords(sk.xy(e["p2"]))
        if (b - a).Length > 1e-6:
            out.append((a, b))
    if not out:
        raise SketchError("Skelett-Skizze enthaelt keine Linien")
    return out, pl.zDir


def sketch_wires_3d(sketch):
    """All entities as 3D polylines for display (list of (pts, kind))."""
    sk = Sk(sketch)
    pl = cq_plane(sketch["plane"])
    res = []
    for e in sketch["ents"]:
        kind = "ref" if e.get("ref") else ("cons" if e.get("cons") else "geo")
        pts = [pl.toWorldCoords(p) for p in sample_entity(sk, e, 32)]
        res.append(([(v.x, v.y, v.z) for v in pts], kind))
    return res


def sketch_axis(sketch, which):
    """Axis (start, end) in 3D for revolve."""
    sk = Sk(sketch)
    pl = cq_plane(sketch["plane"])
    if which == "Skizzen-X-Achse":
        a, b = (0, 0), (1, 0)
    elif which == "Skizzen-Y-Achse":
        a, b = (0, 0), (0, 1)
    else:
        lines = [e for e in sketch["ents"] if e["t"] == "line" and e.get("cons")]
        if not lines:
            raise SketchError("keine Konstruktionslinie als Achse vorhanden")
        a, b = sk.xy(lines[0]["p1"]), sk.xy(lines[0]["p2"])
    pa, pb = pl.toWorldCoords(a), pl.toWorldCoords(b)
    return pa, pb


# --------------------------------------------------------------------------
# Face projection (sketch on face)
# --------------------------------------------------------------------------
def plane_from_face(face):
    if face.geomType() != "PLANE":
        raise SketchError("Skizze nur auf ebenen Flaechen moeglich")
    c = face.Center()
    n = face.normalAt(c)
    cands = [cq.Vector(1, 0, 0), cq.Vector(0, 1, 0), cq.Vector(0, 0, 1)]
    # x axis: global axis most perpendicular to the normal (prefer X, then Y)
    xd = None
    for cnd in cands:
        if abs(cnd.dot(n)) < 0.99:
            xd = cnd - n * cnd.dot(n)
            break
    xd = xd.normalized()
    # origin: global origin projected onto the face plane
    o = cq.Vector(0, 0, 0)
    o = o - n * (o - c).dot(n)
    return {"o": [o.x, o.y, o.z], "x": [xd.x, xd.y, xd.z], "n": [n.x, n.y, n.z]}


def project_face_edges(sketch, face):
    """Add the face boundary as reference geometry."""
    project_edges(sketch, face.Edges())


def plane_offset(plane, d):
    o = [plane["o"][i] + plane["n"][i] * d for i in range(3)]
    return {"o": o, "x": list(plane["x"]), "n": list(plane["n"])}


def plane_rotate(plane, axis, deg):
    """rotate a plane about its own x or y axis (through its origin) by deg"""
    o = np.array(plane["o"], float)
    x = np.array(plane["x"], float)
    n = np.array(plane["n"], float)
    x /= np.linalg.norm(x)
    n /= np.linalg.norm(n)
    y = np.cross(n, x)
    a = math.radians(deg)
    k = x if axis == "x" else y

    def rot(v):
        return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * np.dot(k, v) * (1 - math.cos(a))
    return {"o": [float(c) for c in o], "x": [float(c) for c in rot(x)], "n": [float(c) for c in rot(n)]}


def plane_mid(p1, p2):
    """plane in the middle of two planes (parallel: halfway; otherwise the bisector)"""
    o1, o2 = np.array(p1["o"], float), np.array(p2["o"], float)
    n1, n2 = np.array(p1["n"], float), np.array(p2["n"], float)
    n1 /= np.linalg.norm(n1)
    n2 /= np.linalg.norm(n2)
    if np.dot(n1, n2) < 0:
        n2 = -n2
    if np.linalg.norm(np.cross(n1, n2)) < 1e-9:
        d = np.dot(o2 - o1, n1)
        o = o1 + n1 * d / 2
        return {"o": [float(c) for c in o], "x": list(p1["x"]), "n": [float(c) for c in n1]}
    n = n1 + n2
    n /= np.linalg.norm(n)
    # a point on both planes: solve the line of intersection
    dline = np.cross(n1, n2)
    A = np.array([n1, n2, dline])
    b = np.array([np.dot(n1, o1), np.dot(n2, o2), 0.0])
    o = np.linalg.solve(A, b)
    x = dline / np.linalg.norm(dline)
    return {"o": [float(c) for c in o], "x": [float(c) for c in x], "n": [float(c) for c in n]}


def _vec(v):
    return cq.Vector(*v).normalized()


def plane_through_edge(edge, ref_normal, angle_deg):
    """Plane that contains a straight edge; angle measured from the plane
    perpendicular to ref_normal (0 = perpendicular to the adjacent face, 90 = parallel to it)."""
    a, b = edge.startPoint(), edge.endPoint()
    t = (b - a).normalized()
    n0 = _vec(ref_normal)
    n0 = (n0 - t * n0.dot(t)).normalized()
    # perpendicular plane: normal = t x n0
    nperp = t.cross(n0).normalized()
    ang = math.radians(angle_deg)
    n = (nperp * math.cos(ang) + n0 * math.sin(ang)).normalized()
    m = (a + b) * 0.5
    o = cq.Vector(0, 0, 0)
    o = o - n * (o - m).dot(n)
    return {"o": [o.x, o.y, o.z], "x": [t.x, t.y, t.z], "n": [n.x, n.y, n.z]}


def plane_of_circle(edge):
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    ci = BRepAdaptor_Curve(edge.wrapped).Circle()
    lp, ld = ci.Location(), ci.Axis().Direction()
    n = cq.Vector(ld.X(), ld.Y(), ld.Z())
    xd = None
    for cnd in (cq.Vector(1, 0, 0), cq.Vector(0, 1, 0), cq.Vector(0, 0, 1)):
        if abs(cnd.dot(n)) < 0.99:
            xd = (cnd - n * cnd.dot(n)).normalized()
            break
    return {"o": [lp.X(), lp.Y(), lp.Z()], "x": [xd.x, xd.y, xd.z], "n": [n.x, n.y, n.z]}


def project_edges(sketch, edges, as_ref=True):
    """Project 3D edges onto the sketch plane (reference geometry by default)."""
    sk = Sk(sketch)
    pl = cq_plane(sketch["plane"])
    cache = {}

    def P(v):
        l = pl.toLocalCoords(v)
        key = (round(l.x, 6), round(l.y, 6))
        if key not in cache:
            cache[key] = sk.add_point(l.x, l.y, fix=True, ref=as_ref)
        return cache[key]
    for ed in edges:
        gt = ed.geomType()
        if gt == "LINE":
            sk.add_line(P(ed.startPoint()), P(ed.endPoint()), ref=as_ref)
        elif gt == "CIRCLE":
            r = ed.radius()
            cen = ed.arcCenter()
            if ed.IsClosed():
                sk.add_circle(P(cen), r, ref=as_ref)
            else:
                a, b = ed.startPoint(), ed.endPoint()
                m = ed.positionAt(0.5)
                la, lb, lm, lc = (pl.toLocalCoords(v) for v in (a, b, m, cen))
                cr = (la.x - lc.x) * (lm.y - lc.y) - (la.y - lc.y) * (lm.x - lc.x)
                if cr >= 0:
                    sk.add_arc(P(cen), P(a), P(b), ref=as_ref)
                else:
                    sk.add_arc(P(cen), P(b), P(a), ref=as_ref)
        else:
            pts = [ed.positionAt(i / 16.0) for i in range(17)]
            for i in range(16):
                sk.add_line(P(pts[i]), P(pts[i + 1]), ref=as_ref)


# --------------------------------------------------------------------------
# DXF import into a sketch
# --------------------------------------------------------------------------
def import_dxf_doc(sketch, ddoc, as_ref=False, entities=None):
    """Import LINE/ARC/CIRCLE/LWPOLYLINE/POLYLINE/SPLINE/ELLIPSE from ezdxf doc."""
    sk = Sk(sketch)
    cache = {}

    def P(x, y):
        key = (round(x, 5), round(y, 5))
        if key not in cache:
            cache[key] = sk.add_point(x, y, fix=as_ref, ref=as_ref)
        return cache[key]
    msp = entities if entities is not None else ddoc.modelspace()      # v5.8.0: ready list from the plan viewer
    count = 0

    def handle(e):
        nonlocal count
        t = e.dxftype()
        if t == "LINE":
            s, en = e.dxf.start, e.dxf.end
            if math.hypot(en.x - s.x, en.y - s.y) > 1e-9:
                sk.add_line(P(s.x, s.y), P(en.x, en.y), ref=as_ref)
                count += 1
        elif t == "CIRCLE":
            c = e.dxf.center
            sk.add_circle(sk.add_point(c.x, c.y, fix=as_ref, ref=as_ref), e.dxf.radius, ref=as_ref)
            count += 1
        elif t == "ARC":
            c, r = e.dxf.center, e.dxf.radius
            a1, a2 = math.radians(e.dxf.start_angle), math.radians(e.dxf.end_angle)
            p1 = P(c.x + r * math.cos(a1), c.y + r * math.sin(a1))
            p2 = P(c.x + r * math.cos(a2), c.y + r * math.sin(a2))
            sk.add_arc(sk.add_point(c.x, c.y, fix=as_ref, ref=as_ref), p1, p2, ref=as_ref)
            count += 1
        elif t in ("LWPOLYLINE", "POLYLINE"):
            for v in e.virtual_entities():
                handle(v)
        elif t in ("SPLINE", "ELLIPSE"):
            pts = list(e.flattening(0.05))
            for i in range(len(pts) - 1):
                sk.add_line(P(pts[i].x, pts[i].y), P(pts[i + 1].x, pts[i + 1].y), ref=as_ref)
            count += 1
        elif t == "INSERT":
            for v in e.virtual_entities():
                handle(v)
    for e in msp:
        try:
            handle(e)
        except Exception:
            continue
    return count


# --------------------------------------------------------------------------
# Editing helpers: trim, corner fillet, polygon, slot
# --------------------------------------------------------------------------
TWO_PI = 2 * math.pi


def _geom(sk, e):
    if e["t"] == "line":
        return ("l", sk.xy(e["p1"]), sk.xy(e["p2"]))
    c = sk.xy(e["c"])
    if e["t"] == "circle":
        return ("c", c, e["r"], None)
    _, _, a1, a2, r = arc_mid(sk, e)
    return ("c", c, r, (a1, a2))


def _in_arc(a, rng):
    if rng is None:
        return True
    a1, a2 = rng
    while a < a1 - 1e-9:
        a += TWO_PI
    while a > a1 + TWO_PI:
        a -= TWO_PI
    return a <= a2 + 1e-9


def _on(g, p, eps=1e-7):
    if g[0] == "l":
        (x1, y1), (x2, y2) = g[1], g[2]
        L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1e-18
        t = ((p[0] - x1) * (x2 - x1) + (p[1] - y1) * (y2 - y1)) / L2
        return -eps <= t <= 1 + eps
    return _in_arc(math.atan2(p[1] - g[1][1], p[0] - g[1][0]), g[3])


def _isect(g1, g2):
    pts = []
    if g1[0] == "l" and g2[0] == "l":
        (x1, y1), (x2, y2) = g1[1], g1[2]
        (x3, y3), (x4, y4) = g2[1], g2[2]
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) > 1e-12:
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            pts.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    elif g1[0] == "l" or g2[0] == "l":
        l, c = (g1, g2) if g1[0] == "l" else (g2, g1)
        (x1, y1), (x2, y2) = l[1], l[2]
        dx, dy = x2 - x1, y2 - y1
        fx, fy = x1 - c[1][0], y1 - c[1][1]
        a = dx * dx + dy * dy
        b = 2 * (fx * dx + fy * dy)
        cc = fx * fx + fy * fy - c[2] ** 2
        disc = b * b - 4 * a * cc
        if a > 1e-18 and disc >= 0:
            for sg in (-1, 1):
                t = (-b + sg * math.sqrt(disc)) / (2 * a)
                pts.append((x1 + t * dx, y1 + t * dy))
    else:
        (xa, ya), ra = g1[1], g1[2]
        (xb, yb), rb = g2[1], g2[2]
        d = math.hypot(xb - xa, yb - ya)
        if 1e-9 < d <= ra + rb and d >= abs(ra - rb):
            a = (ra * ra - rb * rb + d * d) / (2 * d)
            h = math.sqrt(max(ra * ra - a * a, 0.0))
            xm, ym = xa + a * (xb - xa) / d, ya + a * (yb - ya) / d
            for sg in (-1, 1):
                pts.append((xm + sg * h * (yb - ya) / d, ym - sg * h * (xb - xa) / d))
    return [p for p in pts if _on(g1, p) and _on(g2, p)]


def trim_entity(sk, eid, click):
    """Remove the piece of entity eid under the click, bounded by its intersections."""
    e = sk.ent(eid)
    if e.get("ref"):
        return False
    g = _geom(sk, e)
    cuts = []
    for o in sk.d["ents"]:
        if o["id"] == eid:
            continue
        for p in _isect(g, _geom(sk, o)):
            cuts.append((p, o["id"]))
    hv = [c["t"] for c in sk.d["cons"] if c["t"] in ("horizontal", "vertical") and c.get("e") == [eid]]
    cons_flag = e.get("cons", False)

    def newpt(p, oid):
        pid = sk.add_point(p[0], p[1])
        sk.add_cons("on", p=[pid], e=[oid])
        return pid
    if e["t"] == "line":
        (x1, y1), (x2, y2) = g[1], g[2]
        L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1e-18
        par = lambda p: ((p[0] - x1) * (x2 - x1) + (p[1] - y1) * (y2 - y1)) / L2
        tm = par(click)
        ts = sorted((par(p), p, oid) for p, oid in cuts if 1e-6 < par(p) < 1 - 1e-6)
        lo = [t for t in ts if t[0] < tm]
        hi = [t for t in ts if t[0] > tm]
        p1, p2 = e["p1"], e["p2"]
        sk.d["ents"] = [x for x in sk.d["ents"] if x["id"] != eid]
        sk.d["cons"] = [c for c in sk.d["cons"] if eid not in c.get("e", [])]
        for piece in ((p1, lo[-1]) if lo else None, (hi[0], p2) if hi else None):
            if piece is None:
                continue
            a, b = piece
            a = a if isinstance(a, int) else newpt(a[1], a[2])
            b = b if isinstance(b, int) else newpt(b[1], b[2])
            nid = sk.add_line(a, b, cons=cons_flag)
            for t in hv:
                sk.add_cons(t, e=[nid])
        sk.cleanup()
        return True
    cx, cy = g[1]
    ang = lambda p: math.atan2(p[1] - cy, p[0] - cx)
    if e["t"] == "circle":
        an = sorted((ang(p) % TWO_PI, p, oid) for p, oid in cuts)
        if len(an) < 2:
            sk.delete_entity(eid)
            return True
        am = ang(click) % TWO_PI
        i = max([k for k in range(len(an)) if an[k][0] <= am] or [len(an) - 1])
        start, end = an[(i + 1) % len(an)], an[i]
        c = e["c"]
        sk.d["ents"] = [x for x in sk.d["ents"] if x["id"] != eid]
        sk.d["cons"] = [k for k in sk.d["cons"] if eid not in k.get("e", [])]
        sk.add_arc(c, newpt(start[1], start[2]), newpt(end[1], end[2]), cons=cons_flag)
        sk.cleanup()
        return True
    a1, a2 = g[3]

    def norm(a):
        while a < a1 - 1e-9:
            a += TWO_PI
        while a > a1 + TWO_PI:
            a -= TWO_PI
        return a
    am = norm(ang(click))
    an = sorted((norm(ang(p)), p, oid) for p, oid in cuts if a1 + 1e-6 < norm(ang(p)) < a2 - 1e-6)
    lo = [t for t in an if t[0] < am]
    hi = [t for t in an if t[0] > am]
    c, p1, p2 = e["c"], e["p1"], e["p2"]
    sk.d["ents"] = [x for x in sk.d["ents"] if x["id"] != eid]
    sk.d["cons"] = [k for k in sk.d["cons"] if eid not in k.get("e", [])]
    if lo:
        sk.add_arc(c, p1, newpt(lo[-1][1], lo[-1][2]), cons=cons_flag)
    if hi:
        sk.add_arc(c, newpt(hi[0][1], hi[0][2]), p2, cons=cons_flag)
    sk.cleanup()
    return True


def corner_lines(sk, pid):
    return [e for e in sk.d["ents"] if e["t"] == "line" and not e.get("ref") and pid in (e["p1"], e["p2"])]


def fillet_corner(sk, pid, r):
    """Round the corner at point pid between two lines. Returns the arc id."""
    ls = corner_lines(sk, pid)
    if len(ls) != 2:
        raise SketchError("An diesem Punkt muessen genau zwei Linien enden")
    P = sk.xy(pid)
    ends = [l["p2"] if l["p1"] == pid else l["p1"] for l in ls]
    vec = []
    for q in ends:
        x, y = sk.xy(q)
        L = math.hypot(x - P[0], y - P[1])
        if L < 1e-9:
            raise SketchError("Linie hat keine Laenge")
        vec.append(((x - P[0]) / L, (y - P[1]) / L, L))
    cosv = max(-1.0, min(1.0, vec[0][0] * vec[1][0] + vec[0][1] * vec[1][1]))
    th = math.acos(cosv)
    if th < 1e-3 or abs(th - math.pi) < 1e-3:
        raise SketchError("Linien sind parallel")
    d = r / math.tan(th / 2)
    if d >= min(vec[0][2], vec[1][2]) - 1e-9:
        raise SketchError("Radius ist fuer diese Ecke zu gross")
    pa = (P[0] + vec[0][0] * d, P[1] + vec[0][1] * d)
    pb = (P[0] + vec[1][0] * d, P[1] + vec[1][1] * d)
    bx, by = vec[0][0] + vec[1][0], vec[0][1] + vec[1][1]
    bl = math.hypot(bx, by)
    k = r / math.sin(th / 2)
    c = (P[0] + bx / bl * k, P[1] + by / bl * k)
    ia, ib, ic = sk.add_point(*pa), sk.add_point(*pb), sk.add_point(*c)
    for l, np_ in zip(ls, (ia, ib)):
        if l["p1"] == pid:
            l["p1"] = np_
        else:
            l["p2"] = np_
    cr = (pa[0] - c[0]) * (pb[1] - c[1]) - (pa[1] - c[1]) * (pb[0] - c[0])
    aid = sk.add_arc(ic, ia, ib) if cr > 0 else sk.add_arc(ic, ib, ia)
    sk.add_cons("tangent", e=[ls[0]["id"], aid])
    sk.add_cons("tangent", e=[ls[1]["id"], aid])
    sk.add_cons("on", p=[pid], e=[ls[0]["id"]])
    sk.add_cons("on", p=[pid], e=[ls[1]["id"]])
    return aid


def add_polygon(sk, c, corner, n, cons=False):
    cx, cy = sk.xy(c)
    x, y = corner
    r = math.hypot(x - cx, y - cy)
    a0 = math.atan2(y - cy, x - cx)
    circ = sk.add_circle(c, r, cons=True)
    pts = [sk.add_point(cx + r * math.cos(a0 + TWO_PI * i / n), cy + r * math.sin(a0 + TWO_PI * i / n))
           for i in range(n)]
    lines = [sk.add_line(pts[i], pts[(i + 1) % n], cons=cons) for i in range(n)]
    for p in pts:
        sk.add_cons("on", p=[p], e=[circ])
    for i in range(n - 1):
        sk.add_cons("equal", e=[lines[i], lines[i + 1]])
    return lines


def add_slot(sk, c1, c2, h, cons=False):
    (x1, y1), (x2, y2) = sk.xy(c1), sk.xy(c2)
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 1e-9 or h < 1e-9:
        raise SketchError("Langloch zu klein")
    nx, ny = -(y2 - y1) / L * h, (x2 - x1) / L * h
    a1, a2 = sk.add_point(x1 + nx, y1 + ny), sk.add_point(x1 - nx, y1 - ny)
    b1, b2 = sk.add_point(x2 + nx, y2 + ny), sk.add_point(x2 - nx, y2 - ny)
    l1, l2 = sk.add_line(a1, b1, cons=cons), sk.add_line(a2, b2, cons=cons)
    r1, r2 = sk.add_arc(c1, a1, a2, cons=cons), sk.add_arc(c2, b2, b1, cons=cons)
    sk.add_cons("tangent", e=[l1, r1])
    sk.add_cons("tangent", e=[l1, r2])
    sk.add_cons("tangent", e=[l2, r1])
    sk.add_cons("tangent", e=[l2, r2])
    sk.add_cons("equal", e=[r1, r2])
    return [l1, l2, r1, r2]



# --------------------------------------------------------------------------
# Inventor "Aendern" / "Muster" tools (5.0): offset, mirror, patterns, extend
# --------------------------------------------------------------------------
def _ent_points(e):
    return [e[k] for k in ("p1", "p2", "c") if k in e]


def chain_of(sk, eid):
    """All non-reference entities connected end to end with eid (Inventor loop select)."""
    ents = [e for e in sk.d["ents"] if not e.get("ref")]
    start = sk.ent(eid)
    if start["t"] == "circle":
        return [eid]
    out, todo = {eid}, [start]
    while todo:
        e = todo.pop()
        ends = {e["p1"], e["p2"]}
        for o in ents:
            if o["id"] in out or o["t"] == "circle":
                continue
            if ends & {o["p1"], o["p2"]}:
                out.add(o["id"])
                todo.append(o)
    # keep the drawing order of the sketch
    return [e["id"] for e in sk.d["ents"] if e["id"] in out]


def _chain_order(sk, eids):
    """Order connected lines/arcs as a path. Returns [(eid, reversed)] and closed flag."""
    ents = [sk.ent(i) for i in eids]
    if len(ents) == 1:
        return [(ents[0]["id"], False)], False
    deg = {}
    for e in ents:
        for p in (e["p1"], e["p2"]):
            deg[p] = deg.get(p, 0) + 1
    ends = [p for p, n in deg.items() if n == 1]
    closed = not ends
    cur = ends[0] if ends else ents[0]["p1"]
    left = list(ents)
    order = []
    while left:
        nxt = next((e for e in left if cur in (e["p1"], e["p2"])), None)
        if nxt is None:
            nxt = left[0]
            cur = nxt["p1"]
        rev = nxt["p2"] == cur
        order.append((nxt["id"], rev))
        cur = nxt["p1"] if rev else nxt["p2"]
        left.remove(nxt)
    return order, closed


def _line_x(p1, d1, p2, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12:
        return None
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return p1[0] + t * d1[0], p1[1] + t * d1[1]


def offset_entities(sk, eids, dist, side):
    """Copy entities at distance dist to the side of point 'side' (Inventor Versatz).
    Lines get parallel constraints, arcs / circles concentric ones. Returns new entity ids."""
    if not eids:
        raise SketchError("Nichts gewaehlt")
    if dist <= 1e-9:
        raise SketchError("Abstand muss groesser 0 sein")
    new = []
    circles = [i for i in eids if sk.ent(i)["t"] == "circle"]
    rest = [i for i in eids if sk.ent(i)["t"] != "circle"]
    for cid in circles:
        e = sk.ent(cid)
        cx, cy = sk.xy(e["c"])
        r = e["r"]
        outside = math.hypot(side[0] - cx, side[1] - cy) > r
        nr = r + dist if outside else r - dist
        if nr <= 1e-6:
            raise SketchError("Kreis wird zu klein")
        n = sk.add_circle(e["c"], nr, cons=e.get("cons", False))
        new.append(n)
    if not rest:
        return new
    order, closed = _chain_order(sk, rest)
    # side: sign of the normal on the entity nearest to the click
    best = None
    for eid, rv in order:
        e = sk.ent(eid)
        g = _geom(sk, e)
        if g[0] == "l":
            (x1, y1), (x2, y2) = g[1], g[2]
            L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1e-18
            t = max(0, min(1, ((side[0] - x1) * (x2 - x1) + (side[1] - y1) * (y2 - y1)) / L2))
            dd = math.hypot(side[0] - (x1 + t * (x2 - x1)), side[1] - (y1 + t * (y2 - y1)))
        else:
            dd = abs(math.hypot(side[0] - g[1][0], side[1] - g[1][1]) - g[2])
        if best is None or dd < best[0]:
            best = (dd, eid, rv)
    # direction of travel and left normal per entity
    segs = []
    for eid, rv in order:
        e = sk.ent(eid)
        if e["t"] == "line":
            a, b = sk.xy(e["p1"]), sk.xy(e["p2"])
            if rv:
                a, b = b, a
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-12
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            segs.append({"eid": eid, "t": "l", "a": a, "b": b, "d": d, "n": (-d[1], d[0]), "rv": rv})
        else:
            c = sk.xy(e["c"])
            a, b = sk.xy(e["p1"]), sk.xy(e["p2"])
            r = math.hypot(a[0] - c[0], a[1] - c[1])
            ccw = not rv                       # arcs are stored counter clockwise p1 -> p2
            if rv:
                a, b = b, a
            segs.append({"eid": eid, "t": "a", "a": a, "b": b, "c": c, "r": r, "ccw": ccw, "rv": rv})
    # which side is "left" for the picked entity?
    sg = None
    for sgm in segs:
        if sgm["eid"] == best[1]:
            if sgm["t"] == "l":
                n = sgm["n"]
                sg = 1 if (side[0] - sgm["a"][0]) * n[0] + (side[1] - sgm["a"][1]) * n[1] > 0 else -1
            else:
                inside = math.hypot(side[0] - sgm["c"][0], side[1] - sgm["c"][1]) < sgm["r"]
                # left of a ccw arc is the inside
                sg = 1 if (inside == sgm["ccw"]) else -1
    off = sg * dist                            # >0 = to the left of the travel direction

    def shifted(sgm):
        if sgm["t"] == "l":
            n = sgm["n"]
            return {"t": "l", "a": (sgm["a"][0] + n[0] * off, sgm["a"][1] + n[1] * off),
                    "b": (sgm["b"][0] + n[0] * off, sgm["b"][1] + n[1] * off), "d": sgm["d"]}
        # left of a ccw arc = towards the center
        nr = sgm["r"] - off if sgm["ccw"] else sgm["r"] + off
        if nr <= 1e-6:
            raise SketchError("Bogen wird zu klein - kleineren Abstand waehlen")
        c = sgm["c"]
        k = nr / sgm["r"]
        return {"t": "a", "c": c, "r": nr, "a": (c[0] + (sgm["a"][0] - c[0]) * k, c[1] + (sgm["a"][1] - c[1]) * k),
                "b": (c[0] + (sgm["b"][0] - c[0]) * k, c[1] + (sgm["b"][1] - c[1]) * k)}
    sh = [shifted(x) for x in segs]
    n = len(sh)
    # joints
    joint = []
    for i in range(n if closed else n - 1):
        s1, s2 = sh[i], sh[(i + 1) % n]
        p = None
        if s1["t"] == "l" and s2["t"] == "l":
            p = _line_x(s1["a"], s1["d"], s2["a"], s2["d"])
        if p is None:
            p = ((s1["b"][0] + s2["a"][0]) / 2, (s1["b"][1] + s2["a"][1]) / 2)
        joint.append(p)
    pids = []
    if closed:
        first = sk.add_point(*joint[-1])
        cur = first
        for i in range(n):
            nxt = first if i == n - 1 else sk.add_point(*joint[i])
            pids.append((cur, nxt))
            cur = nxt
    else:
        cur = sk.add_point(*sh[0]["a"])
        for i in range(n):
            nxt = sk.add_point(*(joint[i] if i < n - 1 else sh[-1]["b"]))
            pids.append((cur, nxt))
            cur = nxt
    for sgm, s2, (pa, pb) in zip(segs, sh, pids):
        e = sk.ent(sgm["eid"])
        if s2["t"] == "l":
            if sgm["rv"]:
                pa, pb = pb, pa
            nid = sk.add_line(pa, pb, cons=e.get("cons", False))
            sk.add_cons("parallel", e=[sgm["eid"], nid])
        else:
            a, b = (pa, pb) if not sgm["rv"] else (pb, pa)
            nid = sk.add_arc(e["c"], a, b, cons=e.get("cons", False))
        new.append(nid)
    return new


def _reflect(p, a, b):
    ux, uy = b[0] - a[0], b[1] - a[1]
    L2 = ux * ux + uy * uy or 1e-18
    t = ((p[0] - a[0]) * ux + (p[1] - a[1]) * uy) / L2
    fx, fy = a[0] + t * ux, a[1] + t * uy
    return 2 * fx - p[0], 2 * fy - p[1]


def mirror_entities(sk, eids, axis_id, symmetric=True):
    """Mirror entities about the line axis_id (Inventor Spiegeln) with symmetric constraints."""
    ax = sk.ent(axis_id)
    if ax["t"] != "line":
        raise SketchError("Spiegelachse muss eine Linie sein")
    a, b = sk.xy(ax["p1"]), sk.xy(ax["p2"])
    pmap = {}
    new = []

    def mp(pid):
        if pid in pmap:
            return pmap[pid]
        p = sk.xy(pid)
        q = _reflect(p, a, b)
        if math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-6:
            pmap[pid] = pid                     # point on the axis: shared
            return pid
        nid = sk.add_point(*q)
        if symmetric:
            sk.add_cons("symmetric", p=[pid, nid], e=[axis_id])
        pmap[pid] = nid
        return nid
    for eid in eids:
        if eid == axis_id:
            continue
        e = sk.ent(eid)
        if e["t"] == "line":
            new.append(sk.add_line(mp(e["p1"]), mp(e["p2"]), cons=e.get("cons", False)))
        elif e["t"] == "circle":
            n = sk.add_circle(mp(e["c"]), e["r"], cons=e.get("cons", False))
            if symmetric:
                sk.add_cons("equal", e=[eid, n])
            new.append(n)
        elif e["t"] == "arc":
            # mirroring reverses the turning direction: swap the end points
            n = sk.add_arc(mp(e["c"]), mp(e["p2"]), mp(e["p1"]), cons=e.get("cons", False))
            if symmetric:
                sk.add_cons("equal", e=[eid, n])
            new.append(n)
    return new


def _copy_ents(sk, eids, fn):
    """copy entities with a point transform fn(x, y) -> (x, y). Returns new ids."""
    pmap = {}
    out = []

    def mp(pid):
        if pid not in pmap:
            pmap[pid] = sk.add_point(*fn(*sk.xy(pid)))
        return pmap[pid]
    for eid in eids:
        e = sk.ent(eid)
        if e["t"] == "line":
            out.append(sk.add_line(mp(e["p1"]), mp(e["p2"]), cons=e.get("cons", False)))
        elif e["t"] == "circle":
            n = sk.add_circle(mp(e["c"]), e["r"], cons=e.get("cons", False))
            sk.add_cons("equal", e=[eid, n])
            out.append(n)
        elif e["t"] == "arc":
            out.append(sk.add_arc(mp(e["c"]), mp(e["p1"]), mp(e["p2"]), cons=e.get("cons", False)))
    return out


def pattern_rect(sk, eids, n1, d1, n2=1, d2=0.0, angle=0.0):
    """Rectangular pattern (Inventor Rechteckige Anordnung): n1 x n2 copies, spacing d1 / d2,
    direction 1 at angle (deg), direction 2 perpendicular to it."""
    n1, n2 = max(1, int(n1)), max(1, int(n2))
    if n1 * n2 > 2000:
        raise SketchError("Zu viele Elemente (max. 2000)")
    a = math.radians(angle)
    u = (math.cos(a), math.sin(a))
    v = (-u[1], u[0])
    out = []
    for i in range(n1):
        for j in range(n2):
            if i == 0 and j == 0:
                continue
            dx = u[0] * d1 * i + v[0] * d2 * j
            dy = u[1] * d1 * i + v[1] * d2 * j
            out += _copy_ents(sk, eids, lambda x, y, dx=dx, dy=dy: (x + dx, y + dy))
    return out


def pattern_circ(sk, eids, center, n, total=360.0):
    """Circular pattern (Inventor Runde Anordnung) about point center (x, y)."""
    n = max(1, int(n))
    if n > 2000:
        raise SketchError("Zu viele Elemente (max. 2000)")
    full = abs(abs(total) - 360.0) < 1e-6
    step = math.radians(total) / (n if full else max(1, n - 1))
    cx, cy = center
    out = []
    for i in range(1, n):
        ca, sa = math.cos(step * i), math.sin(step * i)
        out += _copy_ents(sk, eids, lambda x, y, ca=ca, sa=sa: (cx + (x - cx) * ca - (y - cy) * sa,
                                                                 cy + (x - cx) * sa + (y - cy) * ca))
    return out


def extend_entity(sk, eid, click):
    """Extend the end of line eid nearest to click up to the next geometry (Inventor Dehnen)."""
    e = sk.ent(eid)
    if e["t"] != "line" or e.get("ref"):
        raise SketchError("Dehnen geht bei Linien")
    a, b = sk.xy(e["p1"]), sk.xy(e["p2"])
    end = "p2" if math.hypot(click[0] - b[0], click[1] - b[1]) < math.hypot(click[0] - a[0], click[1] - a[1]) else "p1"
    P, Q = (b, a) if end == "p2" else (a, b)            # P = end to move, Q = other end
    L = math.hypot(P[0] - Q[0], P[1] - Q[1]) or 1e-12
    d = ((P[0] - Q[0]) / L, (P[1] - Q[1]) / L)
    far = (P[0] + d[0] * 1e6, P[1] + d[1] * 1e6)
    ray = ("l", P, far)
    best = None
    for o in sk.d["ents"]:
        if o["id"] == eid:
            continue
        for p in _isect(ray, _geom(sk, o)):
            t = (p[0] - P[0]) * d[0] + (p[1] - P[1]) * d[1]
            if t > 1e-6 and (best is None or t < best[0]):
                best = (t, p, o["id"])
    if best is None:
        raise SketchError("In dieser Richtung liegt keine Geometrie")
    pid = e[end]
    shared = [o for o in sk.d["ents"] if o["id"] != eid and pid in _ent_points(o)]
    if shared:
        pid = sk.add_point(*best[1])
        e[end] = pid
    else:
        p = sk.pt(pid)
        p["x"], p["y"] = best[1]
    sk.add_cons("on", p=[pid], e=[best[2]])
    return best[1]
