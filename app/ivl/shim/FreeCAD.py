# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# minimal stand-in for the FreeCAD module (only what InventorLoader's reader / ACIS -> STEP path needs)
import math


class Vector(object):
    __slots__ = ("x", "y", "z")

    def __init__(self, x=0.0, y=0.0, z=0.0):
        if isinstance(x, Vector):
            x, y, z = x.x, x.y, x.z
        elif isinstance(x, (tuple, list)):
            x, y, z = (list(x) + [0.0, 0.0, 0.0])[:3]
        self.x, self.y, self.z = float(x), float(y), float(z)

    def __add__(self, o): return Vector(self.x + o.x, self.y + o.y, self.z + o.z)
    def __sub__(self, o): return Vector(self.x - o.x, self.y - o.y, self.z - o.z)
    def __neg__(self): return Vector(-self.x, -self.y, -self.z)

    def __mul__(self, o):
        if isinstance(o, Vector):
            return self.x * o.x + self.y * o.y + self.z * o.z
        return Vector(self.x * o, self.y * o, self.z * o)
    __rmul__ = __mul__

    def __truediv__(self, o): return Vector(self.x / o, self.y / o, self.z / o)
    def __eq__(self, o): return isinstance(o, Vector) and self.x == o.x and self.y == o.y and self.z == o.z
    def __ne__(self, o): return not self.__eq__(o)
    def __hash__(self): return hash((self.x, self.y, self.z))
    def __iter__(self): return iter((self.x, self.y, self.z))
    def __getitem__(self, i): return (self.x, self.y, self.z)[i]
    def __len__(self): return 3
    def __repr__(self): return "Vector (%r, %r, %r)" % (self.x, self.y, self.z)

    @property
    def Length(self): return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

    @Length.setter
    def Length(self, v):
        n = self.Length
        if n > 0:
            k = v / n
            self.x, self.y, self.z = self.x * k, self.y * k, self.z * k

    def add(self, o): return self + o
    def sub(self, o): return self - o
    def dot(self, o): return self.x * o.x + self.y * o.y + self.z * o.z
    def cross(self, o): return Vector(self.y * o.z - self.z * o.y, self.z * o.x - self.x * o.z, self.x * o.y - self.y * o.x)
    def negative(self): return -self
    def distanceToPoint(self, o): return (self - o).Length

    def multiply(self, f):
        self.x, self.y, self.z = self.x * f, self.y * f, self.z * f
        return self

    def scale(self, a, b, c):
        self.x, self.y, self.z = self.x * a, self.y * b, self.z * c
        return self

    def normalize(self):
        n = self.Length
        if n > 0:
            self.x, self.y, self.z = self.x / n, self.y / n, self.z / n
        return self

    def getAngle(self, o):
        n = self.Length * o.Length
        if n == 0:
            return 0.0
        return math.acos(max(-1.0, min(1.0, self.dot(o) / n)))

    def isEqual(self, o, tol=1e-7): return (self - o).Length <= tol
    def projectToPlane(self, base, normal):
        n = Vector(normal).normalize()
        d = (self - base).dot(n)
        self.x, self.y, self.z = self.x - n.x * d, self.y - n.y * d, self.z - n.z * d
        return self

    def distanceToPlane(self, base, normal):
        return (self - base).dot(Vector(normal).normalize())

    def distanceToLine(self, base, d):
        d = Vector(d).normalize()
        v = self - base
        return (v - d * v.dot(d)).Length


class Matrix(object):
    def __init__(self, *a):
        if len(a) == 1 and isinstance(a[0], Matrix):
            self.m = [r[:] for r in a[0].m]
        elif len(a) == 16:
            self.m = [list(map(float, a[i * 4:i * 4 + 4])) for i in range(4)]
        elif len(a) == 4 and isinstance(a[0], Vector):
            # columns x, y, z, origin
            self.m = [[a[0].x, a[1].x, a[2].x, a[3].x], [a[0].y, a[1].y, a[2].y, a[3].y],
                      [a[0].z, a[1].z, a[2].z, a[3].z], [0.0, 0.0, 0.0, 1.0]]
        else:
            self.m = [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]

    def __getattr__(self, n):
        if len(n) == 3 and n[0] == "A" and n[1] in "1234" and n[2] in "1234":
            return self.m[int(n[1]) - 1][int(n[2]) - 1]
        raise AttributeError(n)

    def __setattr__(self, n, v):
        if len(n) == 3 and n[0] == "A" and n[1] in "1234" and n[2] in "1234":
            self.m[int(n[1]) - 1][int(n[2]) - 1] = float(v)
        else:
            object.__setattr__(self, n, v)

    @property
    def A(self): return tuple(x for r in self.m for x in r)

    def multiply(self, o):
        if isinstance(o, Vector):
            return self.multVec(o)
        r = Matrix()
        r.m = [[sum(self.m[i][k] * o.m[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
        return r
    __mul__ = multiply

    def multVec(self, v):
        m = self.m
        return Vector(m[0][0] * v.x + m[0][1] * v.y + m[0][2] * v.z + m[0][3],
                      m[1][0] * v.x + m[1][1] * v.y + m[1][2] * v.z + m[1][3],
                      m[2][0] * v.x + m[2][1] * v.y + m[2][2] * v.z + m[2][3])

    def move(self, *a):
        v = Vector(*a) if not isinstance(a[0], Vector) else a[0]
        self.m[0][3] += v.x
        self.m[1][3] += v.y
        self.m[2][3] += v.z

    def scale(self, *a):
        v = Vector(*a) if not isinstance(a[0], Vector) else a[0]
        for j in range(4):
            self.m[0][j] *= v.x
            self.m[1][j] *= v.y
            self.m[2][j] *= v.z

    def submatrix(self, n): return self
    def determinant(self):
        m = self.m
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))

    def isUnity(self):
        return all(abs(self.m[i][j] - (1.0 if i == j else 0.0)) < 1e-12 for i in range(4) for j in range(4))

    def __repr__(self): return "Matrix (%s)" % (self.m,)


class Rotation(object):
    def __init__(self, *a):
        self.M = Matrix()
        if len(a) == 2 and isinstance(a[0], Vector) and isinstance(a[1], Vector):
            self.M = _rot_from_to(a[0], a[1])
        elif len(a) == 2 and isinstance(a[0], Vector):
            self.M = _rot_axis(a[0], math.radians(a[1]))
        elif len(a) == 1 and isinstance(a[0], Matrix):
            self.M = Matrix(a[0])
            self.M.m[0][3] = self.M.m[1][3] = self.M.m[2][3] = 0.0

    def multVec(self, v): return self.M.multVec(v)
    @property
    def Matrix(self): return self.M

    @property
    def Axis(self):
        m = self.M.m
        v = Vector(m[2][1] - m[1][2], m[0][2] - m[2][0], m[1][0] - m[0][1])
        return v.normalize() if v.Length > 1e-12 else Vector(0, 0, 1)

    @property
    def Angle(self):
        m = self.M.m
        return math.acos(max(-1.0, min(1.0, (m[0][0] + m[1][1] + m[2][2] - 1.0) / 2.0)))


def _rot_axis(axis, ang):
    a = Vector(axis).normalize()
    c, s = math.cos(ang), math.sin(ang)
    t = 1 - c
    r = Matrix()
    r.m = [[t * a.x * a.x + c, t * a.x * a.y - s * a.z, t * a.x * a.z + s * a.y, 0.0],
           [t * a.x * a.y + s * a.z, t * a.y * a.y + c, t * a.y * a.z - s * a.x, 0.0],
           [t * a.x * a.z - s * a.y, t * a.y * a.z + s * a.x, t * a.z * a.z + c, 0.0], [0.0, 0.0, 0.0, 1.0]]
    return r


def _rot_from_to(a, b):
    a, b = Vector(a).normalize(), Vector(b).normalize()
    ax = a.cross(b)
    if ax.Length < 1e-12:
        if a.dot(b) > 0:
            return Matrix()
        o = Vector(1, 0, 0) if abs(a.x) < 0.9 else Vector(0, 1, 0)
        return _rot_axis(a.cross(o), math.pi)
    return _rot_axis(ax, a.getAngle(b))


class Placement(object):
    def __init__(self, *a):
        self.Base = Vector()
        self.Rotation = Rotation()
        if len(a) == 1 and isinstance(a[0], Matrix):
            m = a[0]
            self.Base = Vector(m.m[0][3], m.m[1][3], m.m[2][3])
            self.Rotation = Rotation(m)
        elif len(a) >= 2:
            self.Base = Vector(a[0])
            self.Rotation = a[1] if isinstance(a[1], Rotation) else Rotation()

    def toMatrix(self):
        m = Matrix(self.Rotation.M)
        m.m[0][3], m.m[1][3], m.m[2][3] = self.Base.x, self.Base.y, self.Base.z
        return m

    @property
    def Matrix(self): return self.toMatrix()
    def multVec(self, v): return self.toMatrix().multVec(v)
    def isIdentity(self): return self.toMatrix().isUnity()


class _Con(object):
    errors = []

    def PrintMessage(self, *a): pass
    PrintWarning = PrintLog = PrintMessage

    def PrintError(self, *a):
        self.errors.append(" ".join(str(x) for x in a).strip())
        del self.errors[:-200]


Console = _Con()


class _Prm(object):
    def GetBool(self, n, d=False): return {"checkLogging": False, "checkWarning": False, "checkError": True}.get(n, False if "Dump" in n else d)
    def GetInt(self, n, d=0): return 2 if n == "strategy" else d
    def GetString(self, n, d=""): return d
    def GetFloat(self, n, d=0.0): return d
    def GetUnsigned(self, n, d=0): return d
    def SetBool(self, *a): pass
    SetInt = SetString = SetFloat = SetUnsigned = SetBool


def ParamGet(name): return _Prm()


class Vector2d(object):
    def __init__(self, x=0.0, y=0.0):
        self.x, self.y = float(x), float(y)

    def __iter__(self): return iter((self.x, self.y))
    def __repr__(self): return "Vector2d (%r, %r)" % (self.x, self.y)


class _Base(object):
    Vector, Matrix, Placement, Rotation, Vector2d = Vector, Matrix, Placement, Rotation, Vector2d


Base = _Base()
ActiveDocument = None
GuiUp = False
def Version(): return ["0", "21", "0"]
def getUserAppDataDir(): return ""
def getResourceDir(): return ""


class BoundBox(object):
    def __init__(self, *a):
        v = [float(x) for x in a] if len(a) == 6 else [0.0] * 6
        self.XMin, self.YMin, self.ZMin, self.XMax, self.YMax, self.ZMax = v

    def __repr__(self): return "BoundBox (%g, %g, %g, %g, %g, %g)" % (self.XMin, self.YMin, self.ZMin, self.XMax, self.YMax, self.ZMax)
def ConfigGet(n): return "0"
