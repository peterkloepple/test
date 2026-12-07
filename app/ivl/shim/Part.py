# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Stand-in for FreeCAD's Part module: geometry as plain data (enough for the ACIS -> STEP path of
# InventorLoader). Operations that need a real kernel raise NotImplementedError - that face is skipped.
import math
from FreeCAD import Vector, Matrix, Placement

__version__ = "pacad"


class Shape(object):
    ShapeType = "Shape"
    Orientation = "Forward"

    def __init__(self, *a):
        self.Faces, self.Edges, self.Wires, self.Vertexes = [], [], [], []
        self.Placement = Placement()

    def rotate(self, *a): return self
    def translate(self, *a): return self
    def transformShape(self, *a): return self
    def transformGeometry(self, *a): return self
    def reverse(self): self.Orientation = "Reversed" if self.Orientation == "Forward" else "Forward"
    def reversed(self): return self
    def copy(self): return self
    def isValid(self): return True
    def isNull(self): return False
    def fuse(self, *a): return self
    def extrude(self, *a): raise NotImplementedError("extrude")
    def makePipeShell(self, *a): raise NotImplementedError("pipe")


class Vertex(Shape):
    ShapeType = "Vertex"

    def __init__(self, p=None):
        Shape.__init__(self)
        self.Point = Vector(p) if p is not None else Vector()
        self.Vertexes = [self]


class Edge(Shape):
    ShapeType = "Edge"

    def __init__(self, curve=None, a=None, b=None):
        Shape.__init__(self)
        self.Curve = curve
        self.FirstParameter, self.LastParameter = a, b
        self.Edges = [self]
        try:
            self.Vertexes = [Vertex(curve.StartPoint), Vertex(curve.EndPoint)]
        except Exception:
            self.Vertexes = []

    def valueAt(self, u): return self.Curve.value(u)
    def firstVertex(self, *a): return self.Vertexes[0]
    def lastVertex(self, *a): return self.Vertexes[-1]

    def multiFuse(self, others, *a):
        w = Wire([self] + list(others))
        return w


class Wire(Shape):
    ShapeType = "Wire"

    def __init__(self, edges=()):
        Shape.__init__(self)
        self.Edges = list(edges) if isinstance(edges, (list, tuple)) else [edges]
        self.Wires = [self]


class Face(Shape):
    ShapeType = "Face"

    def __init__(self, surface=None, *a):
        Shape.__init__(self)
        self.Surface = surface
        self.Faces = [self]


class Shell(Shape):
    ShapeType = "Shell"

    def __init__(self, faces=()):
        Shape.__init__(self)
        self.Faces = list(faces)


class Geom(object):
    def toShape(self, *a):
        raise NotImplementedError

    def rotate(self, *a): return self
    def translate(self, v): return self
    def transform(self, *a): return self
    def mirror(self, *a): return self
    def copy(self): return self


class Curve(Geom):
    def toShape(self, a=None, b=None, *x):
        return Edge(self, a, b)


class Surface(Geom):
    def toShape(self, *a):
        return Face(self)


class Point(Geom):
    def __init__(self, p=None):
        self.p = Vector(p) if p is not None else Vector()
        self.X, self.Y, self.Z = self.p.x, self.p.y, self.p.z

    def toShape(self): return Vertex(self.p)


class Line(Curve):
    def __init__(self, a=None, b=None):
        if isinstance(a, Line):
            a, b = a.Location, a.Location + a.Direction
        self.Location = Vector(a) if a is not None else Vector()
        d = (Vector(b) - self.Location) if b is not None else Vector(0, 0, 1)
        self.Direction = d.normalize() if d.Length > 0 else Vector(0, 0, 1)
        self.StartPoint = Vector(self.Location)
        self.EndPoint = Vector(b) if b is not None else self.Location + self.Direction
        self.FirstParameter, self.LastParameter = -2e100, 2e100

    def value(self, u): return self.Location + self.Direction * u
    def parameter(self, p): return (Vector(p) - self.Location).dot(self.Direction)


class LineSegment(Line):
    def __init__(self, a=None, b=None):
        Line.__init__(self, a, b)
        self.FirstParameter, self.LastParameter = 0.0, (self.EndPoint - self.StartPoint).Length


def _perp(axis):
    a = Vector(axis).normalize()
    o = Vector(1, 0, 0) if abs(a.x) < 0.9 else Vector(0, 1, 0)
    return a.cross(o).cross(a).normalize() if False else o.sub(a * o.dot(a)).normalize()


class Circle(Curve):
    def __init__(self, center=None, axis=None, radius=1.0):
        if isinstance(center, Circle):
            c = center
            center, axis, radius = c.Center, c.Axis, c.Radius
        self.Center = Vector(center) if center is not None else Vector()
        self.Axis = Vector(axis).normalize() if axis is not None else Vector(0, 0, 1)
        self.Radius = float(radius)
        self.XAxis = _perp(self.Axis)
        self.YAxis = self.Axis.cross(self.XAxis)
        self.FirstParameter, self.LastParameter = 0.0, 2 * math.pi
        self.StartPoint = self.EndPoint = self.value(0.0)

    def value(self, u): return self.Center + self.XAxis * (self.Radius * math.cos(u)) + self.YAxis * (self.Radius * math.sin(u))

    def parameter(self, p):
        v = Vector(p) - self.Center
        return math.atan2(v.dot(self.YAxis), v.dot(self.XAxis)) % (2 * math.pi)


class Ellipse(Curve):
    def __init__(self, a=None, b=None, c=None):
        # Ellipse(S1, S2, Center) or Ellipse(Center, MajorRadius, MinorRadius)
        if isinstance(b, (int, float)):
            self.Center = Vector(a)
            self.MajorRadius, self.MinorRadius = float(b), float(c)
            self.XAxis, self.YAxis, self.Axis = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
        else:
            self.Center = Vector(c) if c is not None else Vector()
            ma = Vector(a) - self.Center if a is not None else Vector(2, 0, 0)
            mi = Vector(b) - self.Center if b is not None else Vector(0, 1, 0)
            self.MajorRadius, self.MinorRadius = ma.Length, mi.Length
            self.XAxis = Vector(ma).normalize()
            self.Axis = ma.cross(mi).normalize()
            self.YAxis = self.Axis.cross(self.XAxis)
        self.FirstParameter, self.LastParameter = 0.0, 2 * math.pi
        self.StartPoint = self.EndPoint = self.value(0.0)

    def value(self, u): return self.Center + self.XAxis * (self.MajorRadius * math.cos(u)) + self.YAxis * (self.MinorRadius * math.sin(u))

    def parameter(self, p):
        v = Vector(p) - self.Center
        return math.atan2(v.dot(self.YAxis) / (self.MinorRadius or 1.0), v.dot(self.XAxis) / (self.MajorRadius or 1.0)) % (2 * math.pi)


class _Arc(Curve):
    def __init__(self, base, a, b):
        self.base = base
        self.FirstParameter, self.LastParameter = a, b
        self.StartPoint, self.EndPoint = base.value(a), base.value(b)
        for k in ("Center", "Axis", "Radius", "MajorRadius", "MinorRadius", "XAxis", "YAxis"):
            if hasattr(base, k):
                setattr(self, k, getattr(base, k))

    def value(self, u): return self.base.value(u)
    def parameter(self, p): return self.base.parameter(p)


class ArcOfCircle(_Arc):
    def __init__(self, base, a, b):
        _Arc.__init__(self, base, a, b)
        self.Circle = base


class ArcOfEllipse(_Arc):
    def __init__(self, base, a, b):
        _Arc.__init__(self, base, a, b)
        self.Ellipse = base


class BSplineCurve(Curve):
    Continuity = "C2"

    def __init__(self, *a):
        self.poles, self.mults, self.knots, self.weights = [], [], [], None
        self.Degree, self.periodic = 3, False

    def buildFromPolesMultsKnots(self, poles=None, mults=None, knots=None, periodic=False, degree=3, weights=None, *a, **k):
        self.poles = [Vector(p) for p in poles]
        self.mults, self.knots = list(mults or []), list(knots or [])
        self.periodic, self.Degree = bool(periodic), int(degree)
        self.weights = list(weights) if weights else None
        self.FirstParameter = self.knots[0] if self.knots else 0.0
        self.LastParameter = self.knots[-1] if self.knots else 1.0
        self.StartPoint, self.EndPoint = self.poles[0], self.poles[-1]

    def interpolate(self, points, *a, **k):
        from pacad_ivl_occ import interpolate_curve
        interpolate_curve(self, [Vector(p) for p in points])

    def value(self, u):
        from pacad_ivl_occ import curve_value
        return curve_value(self, u)

    def getPoles(self): return self.poles
    def getMultiplicities(self): return self.mults
    def getKnots(self): return self.knots
    def getWeights(self): return self.weights or [1.0] * len(self.poles)
    def isRational(self): return bool(self.weights) and any(abs(w - self.weights[0]) > 1e-12 for w in self.weights)
    def isClosed(self): return bool(self.poles) and (self.poles[0] - self.poles[-1]).Length < 1e-9
    def isPeriodic(self): return self.periodic
    def NbPoles(self): return len(self.poles)


class BSplineSurface(Surface):
    def __init__(self, *a):
        self.poles, self.weights = [], None
        self.um, self.vm, self.uk, self.vk = [], [], [], []
        self.UDegree = self.VDegree = 3
        self.up = self.vp = False

    def buildFromPolesMultsKnots(self, poles=None, umults=None, vmults=None, uknots=None, vknots=None, uperiodic=False,
                                 vperiodic=False, udegree=3, vdegree=3, weights=None, *a, **k):
        self.poles = [[Vector(p) for p in row] for row in poles]
        self.um, self.vm, self.uk, self.vk = list(umults or []), list(vmults or []), list(uknots or []), list(vknots or [])
        self.up, self.vp = bool(uperiodic), bool(vperiodic)
        self.UDegree, self.VDegree = int(udegree), int(vdegree)
        self.weights = [list(r) for r in weights] if weights else None

    def interpolate(self, points, *a, **k):
        from pacad_ivl_occ import interpolate_surface
        interpolate_surface(self, points)

    def getPoles(self): return self.poles
    def getUMultiplicities(self): return self.um
    def getVMultiplicities(self): return self.vm
    def getUKnots(self): return self.uk
    def getVKnots(self): return self.vk
    def getWeights(self): return self.weights or [[1.0] * len(r) for r in self.poles]

    def isURational(self):
        if not self.weights:
            return False
        w0 = self.weights[0][0]
        return any(abs(w - w0) > 1e-12 for r in self.weights for w in r)
    isVRational = isURational

    def isUClosed(self): return self.up
    def isVClosed(self): return self.vp
    def isUPeriodic(self): return self.up
    def isVPeriodic(self): return self.vp


class Plane(Surface):
    def __init__(self, pos=None, normal=None, *a):
        self.Position = Vector(pos) if pos is not None else Vector()
        self.Axis = Vector(normal).normalize() if normal is not None else Vector(0, 0, 1)


class Cylinder(Surface):
    def __init__(self, circle=None):
        self.Center, self.Axis, self.Radius = Vector(), Vector(0, 0, 1), 1.0
        if isinstance(circle, Circle):
            self.Center, self.Axis, self.Radius = Vector(circle.Center), Vector(circle.Axis), circle.Radius

    def parameter(self, p):
        v = Vector(p) - self.Center
        h = v.dot(self.Axis)
        x = _perp(self.Axis)
        y = self.Axis.cross(x)
        return math.atan2(v.dot(y), v.dot(x)) % (2 * math.pi), h

    def value(self, u, v):
        x = _perp(self.Axis)
        y = self.Axis.cross(x)
        return self.Center + x * (self.Radius * math.cos(u)) + y * (self.Radius * math.sin(u)) + self.Axis * v


class Cone(Surface):
    def __init__(self, *a):
        self.Center, self.Axis, self.Apex, self.Radius, self.SemiAngle = Vector(), Vector(0, 0, 1), Vector(), 1.0, 0.0


class Sphere(Surface):
    def __init__(self, *a):
        self.Center, self.Axis, self.Radius = Vector(), Vector(0, 0, 1), 1.0


class Toroid(Surface):
    def __init__(self, *a):
        self.Center, self.Axis, self.MajorRadius, self.MinorRadius = Vector(), Vector(0, 0, 1), 2.0, 1.0


class SurfaceOfRevolution(Surface):
    def __init__(self, curve=None, loc=None, direction=None):
        self.BasisCurve = curve
        self.Location = Vector(loc) if loc is not None else Vector()
        self.Direction = Vector(direction) if direction is not None else Vector(0, 0, 1)


class SurfaceOfExtrusion(Surface):
    pass


class Mesh(object):
    pass


class _Geom2d(object):
    class BSplineCurve2d(Curve):
        FirstParameter, LastParameter = 0.0, 1.0

        def buildFromPolesMultsKnots(self, poles=None, mults=None, knots=None, periodic=False, degree=3, weights=None, *a, **k):
            self.poles, self.mults, self.knots = list(poles), list(mults or []), list(knots or [])
            self.periodic, self.Degree, self.weights = bool(periodic), int(degree), weights
            if self.knots:
                self.FirstParameter, self.LastParameter = self.knots[0], self.knots[-1]

        def toShape(self, surf=None, *a):
            from pacad_ivl_occ import pcurve_edge
            return pcurve_edge(self, surf)


Geom2d = _Geom2d()


def makeLine(a, b): return LineSegment(a, b).toShape()
def makeCircle(r, c=None, n=None, *a): return Circle(c, n, r).toShape()
def makePolygon(pts): return Wire([makeLine(a, b) for a, b in zip(pts[:-1], pts[1:])])
def makeRuledSurface(*a): raise NotImplementedError("ruled")
def makeFilledFace(*a): raise NotImplementedError("filled")
def makeLongHelix(*a): raise NotImplementedError("helix")
def show(*a): pass
