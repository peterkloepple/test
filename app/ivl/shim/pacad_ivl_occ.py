# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# The few operations of the Part stand-in that need a real kernel (OpenCascade via OCP).
import math
from FreeCAD import Vector


def _pnt(v):
    from OCP.gp import gp_Pnt
    return gp_Pnt(v.x, v.y, v.z)


def _dir(v):
    from OCP.gp import gp_Dir
    return gp_Dir(v.x, v.y, v.z)


def _fill_curve(bsc, c):
    """OCC Geom_BSplineCurve -> data of the stand-in curve"""
    bsc.poles = [Vector(c.Pole(i).X(), c.Pole(i).Y(), c.Pole(i).Z()) for i in range(1, c.NbPoles() + 1)]
    bsc.knots = [c.Knot(i) for i in range(1, c.NbKnots() + 1)]
    bsc.mults = [c.Multiplicity(i) for i in range(1, c.NbKnots() + 1)]
    bsc.Degree = c.Degree()
    bsc.periodic = bool(c.IsPeriodic())
    bsc.weights = [c.Weight(i) for i in range(1, c.NbPoles() + 1)] if c.IsRational() else None
    bsc.FirstParameter, bsc.LastParameter = c.FirstParameter(), c.LastParameter()
    bsc.StartPoint, bsc.EndPoint = bsc.poles[0], bsc.poles[-1]


def interpolate_curve(bsc, points):
    from OCP.TColgp import TColgp_HArray1OfPnt
    from OCP.GeomAPI import GeomAPI_Interpolate
    pts = [points[0]]
    for p in points[1:]:
        if (p - pts[-1]).Length > 1e-9:
            pts.append(p)
    if len(pts) < 2:
        raise ValueError("interpolate: zu wenige Punkte")
    arr = TColgp_HArray1OfPnt(1, len(pts))
    for i, p in enumerate(pts):
        arr.SetValue(i + 1, _pnt(p))
    ip = GeomAPI_Interpolate(arr, False, 1e-7)
    ip.Perform()
    if not ip.IsDone():
        raise ValueError("interpolate fehlgeschlagen")
    _fill_curve(bsc, ip.Curve())


def interpolate_surface(bss, rows):
    from OCP.TColgp import TColgp_Array2OfPnt
    from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
    nu, nv = len(rows), len(rows[0])
    arr = TColgp_Array2OfPnt(1, nu, 1, nv)
    for i, r in enumerate(rows):
        for j, p in enumerate(r):
            arr.SetValue(i + 1, j + 1, _pnt(Vector(p)))
    b = GeomAPI_PointsToBSplineSurface()
    b.Interpolate(arr)
    s = b.Surface()
    bss.poles = [[Vector(s.Pole(i, j).X(), s.Pole(i, j).Y(), s.Pole(i, j).Z()) for j in range(1, s.NbVPoles() + 1)]
                 for i in range(1, s.NbUPoles() + 1)]
    bss.uk = [s.UKnot(i) for i in range(1, s.NbUKnots() + 1)]
    bss.vk = [s.VKnot(i) for i in range(1, s.NbVKnots() + 1)]
    bss.um = [s.UMultiplicity(i) for i in range(1, s.NbUKnots() + 1)]
    bss.vm = [s.VMultiplicity(i) for i in range(1, s.NbVKnots() + 1)]
    bss.UDegree, bss.VDegree = s.UDegree(), s.VDegree()
    bss.up = bss.vp = False
    bss.weights = None


def occ_curve(c):
    from OCP.TColgp import TColgp_Array1OfPnt
    from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger
    from OCP.Geom import Geom_BSplineCurve
    n = len(c.poles)
    P = TColgp_Array1OfPnt(1, n)
    for i, p in enumerate(c.poles):
        P.SetValue(i + 1, _pnt(p))
    K = TColStd_Array1OfReal(1, len(c.knots))
    M = TColStd_Array1OfInteger(1, len(c.mults))
    for i, (k, m) in enumerate(zip(c.knots, c.mults)):
        K.SetValue(i + 1, float(k))
        M.SetValue(i + 1, int(m))
    for per in ((bool(c.periodic), False) if c.periodic else (False,)):
        try:
            if c.weights:
                Wt = TColStd_Array1OfReal(1, n)
                for i, w in enumerate(c.weights):
                    Wt.SetValue(i + 1, float(w))
                return Geom_BSplineCurve(P, Wt, K, M, c.Degree, per)
            return Geom_BSplineCurve(P, K, M, c.Degree, per)
        except Exception:
            continue
    return None


def curve_value(c, u):
    g = occ_curve(c)
    if g is None:
        return c.poles[0]
    q = g.Value(u)
    return Vector(q.X(), q.Y(), q.Z())


def occ_surface(g):
    """stand-in surface -> OCC Geom_Surface (None if not possible)"""
    import Part
    from OCP.gp import gp_Ax3, gp_Ax2
    from OCP.Geom import (Geom_Plane, Geom_CylindricalSurface, Geom_SphericalSurface, Geom_ToroidalSurface,
                          Geom_ConicalSurface, Geom_BSplineSurface)
    if isinstance(g, Part.Face):
        g = g.Surface
    if isinstance(g, Part.Plane):
        return Geom_Plane(_pnt(g.Position), _dir(g.Axis))
    if isinstance(g, Part.Cylinder):
        return Geom_CylindricalSurface(gp_Ax3(_pnt(g.Center), _dir(g.Axis)), g.Radius)
    if isinstance(g, Part.Sphere):
        return Geom_SphericalSurface(gp_Ax3(_pnt(g.Center), _dir(g.Axis)), g.Radius)
    if isinstance(g, Part.Toroid):
        return Geom_ToroidalSurface(gp_Ax3(_pnt(g.Center), _dir(g.Axis)), g.MajorRadius, g.MinorRadius)
    if isinstance(g, Part.Cone):
        return Geom_ConicalSurface(gp_Ax3(_pnt(g.Center), _dir(g.Axis)), g.SemiAngle, g.Radius)
    if isinstance(g, Part.BSplineSurface) and g.poles:
        from OCP.TColgp import TColgp_Array2OfPnt
        from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger, TColStd_Array2OfReal
        nu, nv = len(g.poles), len(g.poles[0])
        P = TColgp_Array2OfPnt(1, nu, 1, nv)
        for i in range(nu):
            for j in range(nv):
                P.SetValue(i + 1, j + 1, _pnt(g.poles[i][j]))

        def real(a):
            r = TColStd_Array1OfReal(1, len(a))
            for i, x in enumerate(a):
                r.SetValue(i + 1, float(x))
            return r

        def integer(a):
            r = TColStd_Array1OfInteger(1, len(a))
            for i, x in enumerate(a):
                r.SetValue(i + 1, int(x))
            return r
        for up, vp in ((g.up, g.vp), (False, False)):
            try:
                if g.weights:
                    Wt = TColStd_Array2OfReal(1, nu, 1, nv)
                    for i in range(nu):
                        for j in range(nv):
                            Wt.SetValue(i + 1, j + 1, float(g.weights[i][j]))
                    return Geom_BSplineSurface(P, Wt, real(g.uk), real(g.vk), integer(g.um), integer(g.vm), g.UDegree,
                                               g.VDegree, up, vp)
                return Geom_BSplineSurface(P, real(g.uk), real(g.vk), integer(g.um), integer(g.vm), g.UDegree, g.VDegree,
                                           up, vp)
            except Exception:
                continue
        return None
    return None


def pcurve_edge(c2, surf):
    """2D B-spline in the parameter space of a surface -> 3D B-spline edge (sampled and interpolated)"""
    import Part
    from OCP.TColgp import TColgp_Array1OfPnt2d
    from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger
    from OCP.Geom2d import Geom2d_BSplineCurve
    from OCP.gp import gp_Pnt2d
    s = occ_surface(surf)
    if s is None or not c2.poles:
        return None
    n = len(c2.poles)
    P = TColgp_Array1OfPnt2d(1, n)
    for i, p in enumerate(c2.poles):
        x, y = (p.x, p.y) if hasattr(p, "x") else (p[0], p[1])
        P.SetValue(i + 1, gp_Pnt2d(x, y))
    K = TColStd_Array1OfReal(1, len(c2.knots))
    M = TColStd_Array1OfInteger(1, len(c2.mults))
    for i, (k, m) in enumerate(zip(c2.knots, c2.mults)):
        K.SetValue(i + 1, float(k))
        M.SetValue(i + 1, int(m))
    if c2.weights:
        Wt = TColStd_Array1OfReal(1, n)
        for i, w in enumerate(c2.weights):
            Wt.SetValue(i + 1, float(w))
        g2 = Geom2d_BSplineCurve(P, Wt, K, M, c2.Degree, bool(c2.periodic))
    else:
        g2 = Geom2d_BSplineCurve(P, K, M, c2.Degree, bool(c2.periodic))
    a, b = g2.FirstParameter(), g2.LastParameter()
    cnt = max(12, min(120, 6 * n))
    pts = []
    for i in range(cnt + 1):
        uv = g2.Value(a + (b - a) * i / cnt)
        q = s.Value(uv.X(), uv.Y())
        pts.append(Vector(q.X(), q.Y(), q.Z()))
    bsc = Part.BSplineCurve()
    interpolate_curve(bsc, pts)
    return bsc.toShape()
