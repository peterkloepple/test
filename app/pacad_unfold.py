# -*- coding: utf-8 -*-
# PA CAD - pacad_unfold.py
# Version : 7.2.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : flat pattern (Abwicklung) of any body that is a bent sheet: thickness and bends are read
#           from the faces of the body (imported parts, Inventor parts, own parts), no feature history needed
# Units   : mm, degrees
# Method  : one skin of the sheet is walked from its largest flat face across the bends; every flat face is
#           turned into the plane of the first one and moved by the bend allowance  BA = angle * (ri + k * t)
"""Flat pattern from the faces of a body. No Qt here."""
import math

K_DEFAULT = {"Stahl": 0.44, "Edelstahl": 0.45, "Aluminium": 0.43}


DEBUG = False


class UnfoldError(Exception):
    pass


def k_for(material):
    m = str(material or "")
    for key, k in (("Edelstahl", 0.45), ("Aluminium", 0.43), ("Kupfer", 0.44), ("Messing", 0.44)):
        if m.startswith(key):
            return k
    return 0.44


def _v(p):
    return (p.X(), p.Y(), p.Z())


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b, f=1.0):
    return (a[0] + b[0] * f, a[1] + b[1] * f, a[2] + b[2] * f)


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    return math.sqrt(_dot(a, a))


def _unit(a):
    n = _norm(a)
    return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-14 else a


def _faces(solid):
    """[{face, kind, n, c, area, axis, o, r, convex}] for every face of the body"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder
    from OCP.BRepTools import BRepTools
    out = []
    for f in solid.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        t = ad.GetType()
        d = {"face": f, "kind": "other", "area": f.Area()}
        c = f.Center()
        d["c"] = (c.x, c.y, c.z)
        if t == GeomAbs_Plane:
            n = f.normalAt()
            d.update(kind="plane", n=(n.x, n.y, n.z))
        elif t == GeomAbs_Cylinder:
            cy = ad.Cylinder()
            a = _v(cy.Axis().Direction())
            o = _v(cy.Location())
            umin, umax, vmin, vmax = BRepTools.UVBounds_s(f.wrapped)
            pm = ad.Value((umin + umax) / 2, (vmin + vmax) / 2)
            pm = _v(pm)
            rad = _sub(pm, o)
            rad = _unit(_sub(rad, tuple(x * _dot(rad, a) for x in a)))
            n = f.normalAt(__import__("cadquery").Vector(*pm))
            d.update(kind="cyl", axis=a, o=o, r=cy.Radius(), ang=abs(umax - umin), convex=_dot((n.x, n.y, n.z), rad) > 0)
        out.append(d)
    return out


def _edge_map(faces):
    """edge -> indices of the faces that share it; returns fn(edge) -> [face index]"""
    table = {}
    for i, fd in enumerate(faces):
        for e in fd["face"].Edges():
            lst = table.setdefault(e.hashCode(), [])
            for ent in lst:
                if ent[0].wrapped.IsSame(e.wrapped):
                    ent[1].append(i)
                    break
            else:
                lst.append((e, [i]))

    def others(e, me):
        for ent in table.get(e.hashCode(), []):
            if ent[0].wrapped.IsSame(e.wrapped):
                return [i for i in ent[1] if i != me]
        return []
    return others


def _line(e):
    """(p1, p2, unit direction, middle) of a straight edge or None"""
    if e.geomType() != "LINE":
        return None
    a, b = e.startPoint(), e.endPoint()
    p1, p2 = (a.x, a.y, a.z), (b.x, b.y, b.z)
    if _norm(_sub(p2, p1)) < 1e-7:
        return None
    return p1, p2, _unit(_sub(p2, p1)), tuple((p1[i] + p2[i]) / 2 for i in range(3))


def thickness(faces):
    """sheet thickness from the largest flat face and the face behind it -> (t, index of the base face)"""
    planes = [i for i, f in enumerate(faces) if f["kind"] == "plane"]
    if not planes:
        raise UnfoldError("Der Körper hat keine ebene Fläche - daraus lässt sich keine Abwicklung bilden.")
    for base in sorted(planes, key=lambda i: -faces[i]["area"])[:6]:
        fb = faces[base]
        best = None
        for j in planes:
            fj = faces[j]
            if j == base or _dot(fj["n"], fb["n"]) > -0.9999:
                continue
            d = _dot(_sub(fb["c"], fj["c"]), fb["n"])
            if d > 1e-3 and fj["area"] > 0.15 * fb["area"] and (best is None or d < best):
                best = d
        if best is not None and best < 0.25 * math.sqrt(fb["area"]):
            return best, base
    raise UnfoldError("Keine gleichmäßige Blechdicke erkennbar: Zur größten ebenen Fläche gibt es keine parallele Gegenfläche in "
                      "geringem Abstand. Der Körper ist kein Blechteil (oder ein Vollkörper).")


def unfold(solid, k=0.44, base_face=None):
    """flat pattern of a sheet body.
    -> {"face": flat face in XY (cq.Face), "solid": flat plate (cq.Solid), "t", "k", "size": (w, h), "area",
        "bends": [{"p1", "p2" (2D), "angle", "r", "dir": "auf"/"ab", "ba", "sharp"}], "holes": [(x, y, d)], "notes": [..]}"""
    import cadquery as cq
    from OCP.gp import gp_Trsf, gp_Ax1, gp_Ax3, gp_Pnt, gp_Dir, gp_Vec
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    from OCP.BRepClass import BRepClass_FaceClassifier
    from OCP.TopAbs import TopAbs_IN, TopAbs_ON
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    faces = _faces(solid)
    t, base = thickness(faces)
    if base_face is not None:
        for i, fd in enumerate(faces):
            if fd["kind"] == "plane" and fd["face"].wrapped.IsSame(base_face.wrapped):
                base = i
    others = _edge_map(faces)
    tol_t = max(0.02, 0.03 * t)
    planes = [i for i, f in enumerate(faces) if f["kind"] == "plane"]

    def is_skin(i):
        fi = faces[i]
        if "skin" not in fi:
            fi["skin"] = any(j != i and _dot(faces[j]["n"], fi["n"]) < -0.9999 and
                             abs(_dot(_sub(fi["c"], faces[j]["c"]), fi["n"]) - t) < tol_t for j in planes)
        return fi["skin"]
    if not is_skin(base):
        raise UnfoldError("Die gewählte Fläche ist keine Blechfläche (keine Gegenfläche im Abstand der Blechdicke %.2f mm)." % t)

    def inside(i, p):
        cl = BRepClass_FaceClassifier(faces[i]["face"].wrapped, gp_Pnt(*p), 1e-4)
        return cl.State() == TopAbs_IN

    def out_dir(i, ln):
        """direction in the plane of face i, across the straight edge ln, pointing away from the face"""
        d = _unit(_cross(ln[2], faces[i]["n"]))
        eps = 0.2 * t
        if inside(i, _add(ln[3], d, eps)) and not inside(i, _add(ln[3], d, -eps)):
            d = (-d[0], -d[1], -d[2])
        return d
    ident = gp_Trsf()
    T = {base: ident}
    queue = [base]
    bends, zones, notes = [], [], []
    seen_bend = set()
    parent = {}

    def place(i, j, ln, axis_o, axis_d, theta, shift, info):
        """face j follows face i across the edge ln: turn by theta about the axis, move by shift along the out direction"""
        d = out_dir(i, ln)
        rot = gp_Trsf()
        rot.SetRotation(gp_Ax1(gp_Pnt(*axis_o), gp_Dir(*axis_d)), theta)
        mv = gp_Trsf()
        mv.SetTranslation(gp_Vec(d[0] * shift, d[1] * shift, d[2] * shift))
        if j not in T:
            T[j] = T[i].Multiplied(mv.Multiplied(rot))
            parent[j] = i
            queue.append(j)
        if parent.get(j) != i:
            return                                   # the way back, or the seam of a closed ring (box, tube)
        key = (i, j, round(ln[3][0], 2), round(ln[3][1], 2), round(ln[3][2], 2))
        if key in seen_bend:
            return
        seen_bend.add(key)
        a, b = ln[0], ln[1]
        if shift > 1e-6:
            ov = 0.01                                # overlap into both faces: touching faces alone do not merge
            poly = [_add(a, d, -ov), _add(b, d, -ov), _add(b, d, shift + ov), _add(a, d, shift + ov)]
            if _dot(_cross(_sub(b, a), d), faces[i]["n"]) < 0:
                poly.reverse()                       # same side up as the faces, or the pieces do not merge
            zones.append((i, poly))
        bends.append({"i": i, "a": _add(a, d, shift / 2), "b": _add(b, d, shift / 2), "angle": math.degrees(abs(info["alpha"])),
                      "r": info["ri"], "dir": info["dir"], "ba": info["ba"], "sharp": info["sharp"]})
    while queue:
        i = queue.pop(0)
        fi = faces[i]
        for e in fi["face"].Edges():
            ln = _line(e)
            if ln is None:
                continue
            for c in others(e, i):
                fc = faces[c]
                if fc["kind"] == "cyl" and abs(abs(_dot(fc["axis"], ln[2])) - 1) < 1e-6 and abs(_dot(fc["axis"], fi["n"])) < 1e-6:
                    ri = fc["r"] - t if fc["convex"] else fc["r"]
                    if ri < -tol_t:
                        continue                             # rounded outline of a thick plate, not a bend
                    ri = max(ri, 0.0)
                    alpha = fc["ang"]
                    ba = alpha * (ri + k * t)
                    r1 = _sub(ln[3], fc["o"])
                    r1 = _sub(r1, tuple(x * _dot(r1, fc["axis"]) for x in fc["axis"]))
                    for e2 in fc["face"].Edges():
                        l2 = _line(e2)
                        if l2 is None or abs(abs(_dot(fc["axis"], l2[2])) - 1) > 1e-6:
                            continue
                        r2 = _sub(l2[3], fc["o"])
                        r2 = _sub(r2, tuple(x * _dot(r2, fc["axis"]) for x in fc["axis"]))
                        phi = math.atan2(_dot(_cross(r2, r1), fc["axis"]), _dot(r2, r1))
                        if abs(phi) < 1e-6 and alpha < 6.0:
                            continue                         # the same side of the bend
                        theta = min((phi, phi - 2 * math.pi, phi + 2 * math.pi), key=lambda x: abs(abs(x) - alpha))
                        if abs(abs(theta) - alpha) > 1e-3:
                            continue
                        for j in others(e2, c):
                            if faces[j]["kind"] == "plane" and j != i and is_skin(j):
                                place(i, j, ln, fc["o"], fc["axis"], theta, ba,
                                      {"alpha": alpha, "ri": ri, "ba": ba, "sharp": False, "dir": "ab" if fc["convex"] else "auf"})
                elif fc["kind"] == "plane" and c != i and is_skin(c):
                    n1, n2 = fi["n"], fc["n"]
                    cs = _dot(n1, n2)
                    if cs > 1 - 1e-9 or cs < -1 + 1e-9:
                        continue
                    theta = math.atan2(_dot(_cross(n2, n1), ln[2]), cs)       # turns n2 into n1 about the edge
                    alpha = abs(theta)
                    convex = _dot(_sub(fc["c"], ln[3]), n1) < 0
                    ba = alpha * k * t
                    shift = ba - (2 * t * math.tan(alpha / 2) if convex else 0.0)
                    place(i, c, ln, ln[3], ln[2], theta, shift,
                          {"alpha": alpha, "ri": 0.0, "ba": ba, "sharp": True, "dir": "ab" if convex else "auf"})
    # ---- into the plane of the base face
    fb = faces[base]
    ex = None
    for e in fb["face"].Edges():
        ln = _line(e)
        if ln is not None and (ex is None or _norm(_sub(ln[1], ln[0])) > ex[0]):
            ex = (_norm(_sub(ln[1], ln[0])), ln[2])
    xdir = ex[1] if ex else _unit(_cross(fb["n"], (0, 0, 1) if abs(fb["n"][2]) < 0.9 else (1, 0, 0)))
    to_xy = gp_Trsf()
    to_xy.SetTransformation(gp_Ax3(gp_Pnt(*fb["c"]), gp_Dir(*fb["n"]), gp_Dir(*xdir)))

    def moved(shape, trsf):
        f0 = cq.Face(BRepBuilderAPI_Transform(shape, to_xy.Multiplied(trsf), True).Shape())
        try:                                         # every piece anew, exactly in z = 0 and the same side up - otherwise they do not merge
            f1 = cq.Face.makeFromWires(_flat_wire(f0.outerWire()), [_flat_wire(w_) for w_ in f0.innerWires()])
            if f1.normalAt().z < 0:
                f1 = cq.Face(f1.wrapped.Reversed())
            if abs(f1.Area() - f0.Area()) < 1e-4 * max(f0.Area(), 1.0):
                return f1.wrapped
        except Exception:
            pass
        return f0.wrapped
    parts = [moved(faces[i]["face"].wrapped, T[i]) for i in T]
    for i, poly in zones:
        mp = BRepBuilderAPI_MakePolygon()
        for p in poly:
            mp.Add(gp_Pnt(*p))
        mp.Close()
        parts.append(moved(BRepBuilderAPI_MakeFace(mp.Wire(), True).Face(), T[i]))
    if DEBUG:
        for q in parts:
            b_ = cq.Shape.cast(q).BoundingBox(); print('part', [round(v, 2) for v in (b_.xmin, b_.xmax, b_.ymin, b_.ymax, b_.zmin, b_.zmax)])
    shape = parts[0]
    for p in parts[1:]:
        fu = BRepAlgoAPI_Fuse(shape, p)
        fu.SetFuzzyValue(1e-5)
        fu.Build()
        if fu.IsDone():
            shape = fu.Shape()
    try:
        up = ShapeUpgrade_UnifySameDomain(shape, True, True, True)
        up.Build()
        shape = up.Shape()
    except Exception:
        pass
    flat = cq.Shape.cast(shape)
    fl = flat.Faces()
    if not fl:
        raise UnfoldError("Die Abwicklung ließ sich nicht zusammensetzen.")
    if len(fl) > 1:
        notes.append("Die Abwicklung besteht aus %d getrennten Flächen - gezeigt wird die größte. Der Körper hat Stellen, die nicht über "
                     "Biegungen zusammenhängen." % len(fl))
    face = max(fl, key=lambda f: f.Area())
    # ---- lay it flat on XY: z = 0, lower left corner at the origin, longer side along X
    bb = face.BoundingBox()
    turn = (bb.ylen > bb.xlen + 1e-6)
    fin = gp_Trsf()
    if turn:
        fin.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), -math.pi / 2)
    face = cq.Shape.cast(BRepBuilderAPI_Transform(face.wrapped, fin, True).Shape())
    bb = face.BoundingBox()
    mv = gp_Trsf()
    mv.SetTranslation(gp_Vec(-bb.xmin, -bb.ymin, -bb.zmin))
    face = cq.Shape.cast(BRepBuilderAPI_Transform(face.wrapped, mv, True).Shape())
    fin = mv.Multiplied(fin)
    if face.ShapeType() != "Face":
        face = face.Faces()[0]

    def to2d(i, p):
        q = gp_Pnt(*p).Transformed(fin.Multiplied(to_xy.Multiplied(T[i])))
        return (q.X(), q.Y())
    out_b = []
    for b in bends:
        p1, p2 = to2d(b["i"], b["a"]), to2d(b["i"], b["b"])
        hit = next((o for o in out_b if abs(o["angle"] - b["angle"]) < 1e-6 and o["dir"] == b["dir"] and _collinear(o, p1, p2)), None)
        if hit:                                          # pieces of one bend line (cut by a notch): one line
            pts = sorted([hit["p1"], hit["p2"], p1, p2])
            hit["p1"], hit["p2"] = pts[0], pts[-1]
            continue
        out_b.append({"p1": p1, "p2": p2, "angle": b["angle"], "r": b["r"], "dir": b["dir"], "ba": b["ba"], "sharp": b["sharp"]})
    holes = []
    for w in face.innerWires():
        es = w.Edges()
        if len(es) == 1 and es[0].geomType() == "CIRCLE":
            c = es[0].Center() if hasattr(es[0], "Center") else None
            cc = es[0].arcCenter()
            holes.append((cc.x, cc.y, 2 * es[0].radius()))
    bb = face.BoundingBox()
    prism = cq.Shape.cast(BRepPrimAPI_MakePrism(face.wrapped, gp_Vec(0, 0, t)).Shape())
    vol = solid.Volume()
    dev = abs(face.Area() * t - vol) / max(vol, 1e-9)
    if dev > 0.06:
        notes.append("Volumen der Abwicklung weicht um %.0f %% vom Körper ab - der Körper hat nicht überall die Blechdicke %.2f mm oder "
                     "Teile hängen nicht über Biegungen zusammen. Abwicklung prüfen." % (dev * 100, t))
    if any(b["sharp"] for b in out_b):
        notes.append("Scharfkantig modellierte Biegungen (ohne Radius): gerechnet mit Innenradius 0.")
    if not out_b:
        notes.append("Keine Biegung gefunden - die Abwicklung ist der Zuschnitt der ebenen Platte.")
    n_other = sum(1 for f in faces if f["kind"] == "other")
    if n_other:
        notes.append("%d Flächen sind weder eben noch zylindrisch (gewalzte oder verformte Bereiche) und fehlen in der Abwicklung." % n_other)
    return {"face": face, "solid": prism, "t": t, "k": k, "size": (bb.xlen, bb.ylen), "area": face.Area(), "bends": out_b,
            "holes": holes, "notes": notes, "mass_vol": face.Area() * t}


def _flat_wire(w):
    """the wire again with every point at z = 0 (imported parts are often tilted by a millionth of a degree)"""
    import cadquery as cq
    V = lambda p: cq.Vector(p.x, p.y, 0.0)
    es = []
    for e in w.Edges():
        g = e.geomType()
        a, b = e.startPoint(), e.endPoint()
        if g == "LINE":
            es.append(cq.Edge.makeLine(V(a), V(b)))
        elif g == "CIRCLE" and (a - b).Length < 1e-7:
            es.append(cq.Edge.makeCircle(e.radius(), V(e.arcCenter()), cq.Vector(0, 0, 1)))
        elif g == "CIRCLE":
            es.append(cq.Edge.makeThreePointArc(V(a), V(e.positionAt(0.5)), V(b)))
        else:
            es.append(cq.Edge.makeSpline([V(e.positionAt(i / 24.0)) for i in range(25)]))
    return cq.Wire.assembleEdges(es)


def _collinear(o, p1, p2, tol=1e-3):
    ax, ay = o["p1"]
    dx, dy = o["p2"][0] - ax, o["p2"][1] - ay
    L = math.hypot(dx, dy) or 1e-9
    return all(abs((p[0] - ax) * dy - (p[1] - ay) * dx) / L < tol for p in (p1, p2))


def outline_values(face):
    """sorted x and y positions of the straight vertical / horizontal outline edges (for chain dimensions)"""
    xs, ys = set(), set()
    for e in face.outerWire().Edges():
        if e.geomType() != "LINE":
            continue
        a, b = e.startPoint(), e.endPoint()
        if abs(a.x - b.x) < 1e-6:
            xs.add(round(a.x, 4))
        elif abs(a.y - b.y) < 1e-6:
            ys.add(round(a.y, 4))
    bb = face.BoundingBox()
    xs.update((0.0, round(bb.xlen, 4)))
    ys.update((0.0, round(bb.ylen, 4)))
    return sorted(xs), sorted(ys)


def export_dxf(info, path, name="Abwicklung", material=""):
    """1:1 contour for cutting: layers KONTUR, BIEGELINIE, TEXT (DXF; *.dwg through the caller's converter)"""
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.layers.add("KONTUR", color=7)
    doc.layers.add("BIEGELINIE", color=1, linetype="DASHDOT")
    doc.layers.add("TEXT", color=3)
    msp = doc.modelspace()
    for w in [info["face"].outerWire()] + list(info["face"].innerWires()):
        for e in w.Edges():
            g = e.geomType()
            a, b = e.startPoint(), e.endPoint()
            if g == "LINE":
                msp.add_line((a.x, a.y), (b.x, b.y), dxfattribs={"layer": "KONTUR"})
            elif g == "CIRCLE":
                c, r = e.arcCenter(), e.radius()
                if (a - b).Length < 1e-7:
                    msp.add_circle((c.x, c.y), r, dxfattribs={"layer": "KONTUR"})
                else:
                    m = e.positionAt(0.5)
                    a1 = math.degrees(math.atan2(a.y - c.y, a.x - c.x))
                    a2 = math.degrees(math.atan2(b.y - c.y, b.x - c.x))
                    am = math.degrees(math.atan2(m.y - c.y, m.x - c.x))
                    if not ((am - a1) % 360.0 < (a2 - a1) % 360.0):
                        a1, a2 = a2, a1
                    msp.add_arc((c.x, c.y), r, a1, a2, dxfattribs={"layer": "KONTUR"})
            else:
                n = 24
                pts = [e.positionAt(i / n) for i in range(n + 1)]
                msp.add_lwpolyline([(p.x, p.y) for p in pts], dxfattribs={"layer": "KONTUR"})
    h = max(2.5, min(info["size"]) / 60.0)
    for b in info["bends"]:
        msp.add_line(b["p1"], b["p2"], dxfattribs={"layer": "BIEGELINIE"})
        ang = math.degrees(math.atan2(b["p2"][1] - b["p1"][1], b["p2"][0] - b["p1"][0]))
        if ang > 90 or ang <= -90:
            ang += 180
        msp.add_text(bend_text(b), height=h, rotation=ang, dxfattribs={"layer": "TEXT"}).set_placement(
            ((b["p1"][0] + b["p2"][0]) / 2, (b["p1"][1] + b["p2"][1]) / 2))
    msp.add_text("%s  t=%g  %s  Zuschnitt %.1f x %.1f  K=%.2f" % (name, round(info["t"], 3), material, info["size"][0], info["size"][1], info["k"]),
                 height=h * 1.2, dxfattribs={"layer": "TEXT"}).set_placement((0, -3 * h))
    doc.saveas(path)
    return path


def bend_text(b):
    return "%s %s° R%s" % (b["dir"].upper(), ("%.1f" % b["angle"]).rstrip("0").rstrip(".").replace(".", ","),
                           ("%.2f" % b["r"]).rstrip("0").rstrip(".").replace(".", ","))


def drawing_state(info, model_path, fmt="A3", src_path=None):
    """drawing sheet for a flat pattern: the flat plate as a view, bend lines with their data, all dimensions.
    -> (state for the drawing editor, scale)"""
    import pacad_drawing as DR
    st = DR.new_state()
    st.update(fmt=fmt, want=[], manual=True, auto_dims=False, hidden=False)
    W, H = info["size"]
    left, right, bottom, top = DR._frame(fmt)
    res_b, res_t = DR.tb_reserved(st)
    mg = 30.0                                            # room for two rows of dimensions on every side
    aw, ah = right - left - 2 * mg, top - bottom - res_b - res_t - 2 * mg - 10
    scale = DR.SCALES[-1]
    for n, d in DR.SCALES:
        if n / d > 2:
            continue
        if W * n / d <= aw and H * n / d <= ah:
            scale = (n, d)
            break
    s = scale[0] / scale[1]
    ox = left + mg + max(0.0, (aw - W * s) / 2)
    oy = bottom + res_b + mg + max(0.0, (ah - H * s) / 2)
    st["scale"] = [scale[0], scale[1]]
    st["scale_used"] = [scale[0], scale[1]]
    vid = "M1"
    st["views"] = [{"kind": "Draufsicht", "added": True, "free": True, "id": vid, "model": model_path, "s": [scale[0], scale[1]],
                    "label": "Abwicklung", "ox": ox, "oy": oy, "hidden": False}]
    an = st["annos"]
    o1, o2 = 9.0 / s, 17.0 / s
    xs, ys = outline_values(info["face"])
    if len(xs) > 14:
        xs = [xs[0], xs[-1]]
    if len(ys) > 14:
        ys = [ys[0], ys[-1]]

    def chain(vals, horizontal, far, off):
        """chain of dimensions along one side; far = on the top / right side"""
        for a, b in zip(vals, vals[1:]):
            if b - a < 1e-4:
                continue
            if horizontal:
                y0 = H if far else 0.0
                an.append({"t": "dim", "v": vid, "mode": "h", "p1": [a, y0], "p2": [b, y0], "pos": [(a + b) / 2, y0 + (off if far else -off)]})
            else:
                x0 = W if far else 0.0
                an.append({"t": "dim", "v": vid, "mode": "v", "p1": [x0, a], "p2": [x0, b], "pos": [x0 + (off if far else -off), (a + b) / 2]})
    if len(xs) > 2:
        chain(xs, True, False, o1)
        chain([0.0, W], True, False, o2)
    else:
        chain([0.0, W], True, False, o1)
    if len(ys) > 2:
        chain(ys, False, False, o1)
        chain([0.0, H], False, False, o2)
    else:
        chain([0.0, H], False, False, o1)
    holes = info["holes"]
    hx = sorted({round(h[0], 3) for h in holes}) if len(holes) <= 12 else []
    hy = sorted({round(h[1], 3) for h in holes}) if len(holes) <= 12 else []
    bx = sorted({round(b["p1"][0], 4) for b in info["bends"] if abs(b["p1"][0] - b["p2"][0]) < 1e-4})
    by = sorted({round(b["p1"][1], 4) for b in info["bends"] if abs(b["p1"][1] - b["p2"][1]) < 1e-4})
    for vals, horizontal in ((bx, True), (by, False)):               # bend lines: first row on the top / right side
        if vals:
            chain(sorted(set([0.0, round(W if horizontal else H, 4)] + vals)), horizontal, True, o1)
    for vals, bends_, horizontal in ((hx, bx, True), (hy, by, False)):  # hole centres: a row of their own
        if vals:
            chain(sorted(set([0.0, round(W if horizontal else H, 4)] + vals)), horizontal, True, o2 if bends_ else o1)
    by_d = {}
    for x, y, d in holes:
        by_d.setdefault(round(d, 3), []).append((x, y))
    for d, pts in sorted(by_d.items()):
        x, y = pts[0]
        an.append({"t": "dia", "v": vid, "c": [x, y], "r": d / 2, "pos": [x + d / 2 + 6 / s, y - d / 2 - 6 / s],
                   "pre": ("%dx " % len(pts)) if len(pts) > 1 else ""})
    for b in info["bends"]:
        an.append({"t": "line", "v": vid, "p1": list(b["p1"]), "p2": list(b["p2"]), "kind": "center"})
        ang = math.degrees(math.atan2(b["p2"][1] - b["p1"][1], b["p2"][0] - b["p1"][0]))
        if ang > 90 or ang <= -90:
            ang += 180 if ang < 0 else -180
        mx, my = (b["p1"][0] + b["p2"][0]) / 2, (b["p1"][1] + b["p2"][1]) / 2
        nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
        an.append({"t": "text", "v": vid, "x": mx + nx * 1.2 / s, "y": my + ny * 1.2 / s, "s": bend_text(b), "h": 2.5, "rot": ang, "ha": "center"})
    f = lambda v, nd=1: (("%%.%df" % nd) % v).rstrip("0").rstrip(".").replace(".", ",")
    nb = len(info["bends"])
    lines = ["Abwicklung   -   Blechdicke t = %s mm   -   K-Faktor %s   -   Zuschnitt %s x %s mm   -   %s"
             % (f(info["t"], 2), f(info["k"], 2), f(W), f(H), "keine Biegung" if not nb else "%d Biegung%s" % (nb, "" if nb == 1 else "en")),
             "Biegelinien strichpunktiert: AUF = zur Sichtseite, AB = von der Sichtseite weg; Winkel = Biegewinkel, R = Innenradius."]
    lines += ["Hinweis: " + n for n in info["notes"]]
    y = top - res_t - 7
    for ln in lines:
        while ln:                                        # wrap long notes
            cut = ln if len(ln) <= 150 else ln[:ln.rfind(" ", 0, 150)]
            an.append({"t": "text", "x": left + 6, "y": y, "s": cut, "h": 2.5})
            ln = ln[len(cut):].strip()
            y -= 4.5
    if src_path:                                         # small picture of the bent part
        try:
            g = DR.project(DR.model_shape(src_path), "Isometrie", False)
            k = min(60.0 / max(g.w, 1e-6), 45.0 / max(g.h, 1e-6))
            sc = next(((n, d) for n, d in DR.SCALE_LIST if n / d <= k), DR.SCALE_LIST[-1])
            k = sc[0] / sc[1]
            st["views"].append({"kind": "Isometrie", "added": True, "free": True, "id": "M2", "model": src_path, "s": [sc[0], sc[1]],
                                "label": "gekantet", "ox": right - 8 - g.bbox[2] * k, "oy": y - 6 - g.bbox[3] * k})
        except Exception:
            pass
    return st, scale
