# ==========================================================================
# PA CAD - pacad_asm.py
# Version : 5.7.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Baugruppen - Komponenten (Bauteildateien), Lage im Raum,
#           Abhaengigkeiten (Passend, Fluchtend, Achsen, Einfuegen, Winkel,
#           Tangential), Loeser, Freiheitsgrade, Kollision, Stueckliste
# ==========================================================================
import os
import json
import math
import copy

import numpy as np
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve

import pacad_model as M
import pacad_fast as FAST
import pacad_io as IO

VERSION = "5.7.0"
EXT = ".pacadasm"
LSC = 100.0     # weight of direction residuals against distances [mm]

CONS_TYPES = {
    "Passend": "Flaechen gegeneinander (oder zwei Achsen deckungsgleich)",
    "Fluchtend": "Flaechen in einer Ebene, gleiche Richtung",
    "Einfuegen": "Kreiskante auf Kreiskante: Achsen deckungsgleich und Flaechen aufeinander",
    "Winkel": "Winkel zwischen zwei ebenen Flaechen",
    "Tangential": "Ebene Flaeche beruehrt Zylinder",
}
COLORS = [(0.74, 0.78, 0.84), (0.42, 0.62, 0.86), (0.90, 0.66, 0.30), (0.50, 0.78, 0.55), (0.82, 0.50, 0.52),
          (0.66, 0.58, 0.84), (0.45, 0.76, 0.78), (0.85, 0.80, 0.45)]


class AsmError(Exception):
    pass


def ident():
    return [1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0, 0]      # 3x4 row major


def mat(T):
    return np.array(T, dtype=float).reshape(3, 4)


def location(T):
    tr = gp_Trsf()
    tr.SetValues(*[float(x) for x in T])
    return cq.Location(tr)


def rodrigues(w):
    th = float(np.linalg.norm(w))
    if th < 1e-12:
        return np.eye(3)
    k = w / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * (K @ K)


def rotate_T(T, axis_pt, axis_dir, deg):
    A = mat(T)
    d = np.array(axis_dir, dtype=float)
    d /= (np.linalg.norm(d) or 1.0)
    R = rodrigues(d * math.radians(deg))
    c = np.array(axis_pt, dtype=float)
    out = np.zeros((3, 4))
    out[:, :3] = R @ A[:, :3]
    out[:, 3] = R @ (A[:, 3] - c) + c
    return [float(x) for x in out.reshape(-1)]


def contains(asm_path, target, _depth=0):
    """True if the assembly file asm_path contains the assembly file target (at any depth)"""
    if _depth > 12:
        return True
    try:
        with open(asm_path, "r", encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception:
        return False
    base = os.path.dirname(os.path.abspath(asm_path))
    tgt = os.path.normcase(os.path.abspath(target))
    for c in d.get("comps", []):
        f = c.get("file", "")
        if not os.path.isfile(f) and c.get("rel"):
            f = os.path.normpath(os.path.join(base, c["rel"]))
        if IO.ext_of(f) != EXT:
            continue
        if os.path.normcase(os.path.abspath(f)) == tgt or contains(f, target, _depth + 1):
            return True
    return False


class AsmDoc:
    def __init__(self):
        self.comps = []
        self.cons = []
        self.meta = {"benennung": "Neue Baugruppe", "zeichnungsnr": "BG-0001", "werkstoff": "", "bemerkung": ""}
        self.drawing = None
        self.path = None
        self.next = 1
        self.patterns = []          # Inventor Komponentenmuster
        self._cache = {}
        self._changed = set()
        self._mir = {}              # v5.6.0: mirrored bodies per file
        self._expl = None
        self.explode = 0.0          # exploded display factor (0 = assembled), not saved
        self.welds = []             # v5.7.0: weld beads [{"c": comp id, "k": edge key in part coords, "a": size}]
        self._beads = {}

    # ---- files
    def to_dict(self):
        base = os.path.dirname(self.path) if self.path else None
        comps = []
        for c in self.comps:
            d = {k: v for k, v in c.items() if not k.startswith("_")}
            if base and c.get("file"):
                try:
                    d["rel"] = os.path.relpath(c["file"], base)
                except ValueError:
                    d["rel"] = ""
            comps.append(d)
        return {"format": "PA_CAD_Baugruppe", "version": VERSION, "comps": comps, "cons": self.cons,
                "meta": self.meta, "drawing": self.drawing, "next": self.next,
                "patterns": self.patterns, "welds": self.welds}

    def save(self, path):
        self.path = path
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=1, ensure_ascii=False)

    @classmethod
    def load(cls, path):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                d = json.load(fh)
        except (ValueError, UnicodeDecodeError):
            raise AsmError("Die Datei ist keine lesbare PA-CAD-Baugruppe (beschädigt oder falsches Format).")
        if not isinstance(d, dict) or d.get("format") != "PA_CAD_Baugruppe":
            raise AsmError("Keine PA-CAD-Baugruppe")
        a = cls()
        a.path = path
        a.comps, a.cons = d.get("comps", []), d.get("cons", [])
        a.meta.update(d.get("meta", {}))
        a.drawing = d.get("drawing")
        a.patterns = d.get("patterns", [])
        a.welds = d.get("welds", [])
        a.next = d.get("next", 1 + max([c["id"] for c in a.comps] + [0]))
        base = os.path.dirname(path)
        for c in a.comps:
            if not os.path.isfile(c.get("file", "")) and c.get("rel"):
                p = os.path.normpath(os.path.join(base, c["rel"]))
                if os.path.isfile(p):
                    c["file"] = p
        return a

    # ---- components
    def part(self, path):
        """Load a part file. Returns dict shape, mass, material, name (cached by mtime)."""
        try:
            mt = os.path.getmtime(path)
        except OSError:
            raise AsmError("Datei fehlt: %s" % path)
        hit = self._cache.get(path)
        if hit and hit["mtime"] == mt:
            return hit
        ext = IO.ext_of(path)
        if ext == ".pacad":
            doc = M.Document.load(path)
            b = M.Builder(doc)
            shape, errors, _ = b.rebuild()
            if shape is None:
                raise AsmError("Bauteil %s enthaelt keinen Koerper" % os.path.basename(path))
            mat_name = doc.meta.get("werkstoff", M.DEFAULT_MATERIAL)
            info = {"shape": shape, "material": mat_name, "name": doc.meta.get("benennung") or "",
                    "znr": doc.meta.get("zeichnungsnr", ""),
                    "mass": FAST.volume_props(shape)[0] * doc.material()["rho"] * 1e-6}
            try:
                info["colors"] = M.color_map(shape, doc.meta)
            except Exception:
                info["colors"] = None
        elif ext == EXT:
            sub = AsmDoc.load(path)
            shape = sub.compound()
            if shape is None:
                raise AsmError("Unterbaugruppe ist leer")
            info = {"shape": shape, "material": "Baugruppe", "name": sub.meta.get("benennung", ""),
                    "znr": sub.meta.get("zeichnungsnr", ""), "mass": sub.mass()}
        else:
            shape = IO.import_all_solids(path)
            rho = M.MATERIALS[M.DEFAULT_MATERIAL]["rho"]
            info = {"shape": shape, "material": M.DEFAULT_MATERIAL + " (angenommen)", "name": "", "znr": "",
                    "mass": FAST.volume_props(shape)[0] * rho * 1e-6}
        info["mtime"] = mt
        if hit:
            self._changed.add(path)
        self._cache[path] = info
        return info

    def add(self, path, name=None):
        info = self.part(path)
        stem = os.path.splitext(os.path.basename(path))[0]
        base = name or info["name"] or stem
        n = 1 + sum(1 for c in self.comps if c["file"] == path)
        c = {"id": self.next, "name": "%s:%d" % (base, n), "file": path, "T": ident(),
             "fixed": False, "visible": True, "color": len(self.comps) % len(COLORS)}
        self.next += 1
        # place new parts beside the existing ones
        if self.comps:
            bb = FAST.bbox_fast(self.compound())
            sb = FAST.bbox_fast(info["shape"])
            c["T"][3] = bb.xmax - sb.xmin + max(20.0, 0.1 * bb.xlen)
        self.comps.append(c)
        return c

    def comp(self, cid):
        for c in self.comps:
            if c["id"] == cid:
                return c
        raise AsmError("Komponente fehlt")

    def remove(self, cid):
        gone = {cid}
        for pt in list(self.patterns):
            if pt["src"] == cid:                 # source deleted: the whole pattern goes
                gone |= set(pt["members"])
                self.patterns.remove(pt)
            elif cid in pt["members"]:
                pt["members"].remove(cid)
        self.comps = [c for c in self.comps if c["id"] not in gone]
        self.cons = [k for k in self.cons if k["a"]["c"] not in gone and k["b"]["c"] not in gone]
        self.welds = [w for w in self.welds if w["c"] not in gone]
        for c in self.comps:                     # rigid links to a deleted base go
            if c.get("rigid") and c["rigid"]["to"] in gone:
                c.pop("rigid")

    # ---- component patterns (Inventor: Komponente anordnen)
    AXES = {"X": (1.0, 0.0, 0.0), "Y": (0.0, 1.0, 0.0), "Z": (0.0, 0.0, 1.0)}

    def pattern_transforms(self, pt):
        """list of 3x4 transforms (the source itself excluded)"""
        out = []
        if pt["kind"] == "rect":
            u = np.array(self.AXES.get(pt.get("a1", "X"), (1, 0, 0)))
            v = np.array(self.AXES.get(pt.get("a2", "Y"), (0, 1, 0)))
            for i in range(max(1, int(pt.get("n1", 2)))):
                for j in range(max(1, int(pt.get("n2", 1)))):
                    if i == 0 and j == 0:
                        continue
                    D = np.zeros((3, 4))
                    D[:, :3] = np.eye(3)
                    D[:, 3] = u * float(pt.get("d1", 50)) * i + v * float(pt.get("d2", 50)) * j
                    out.append(D)
        else:
            ax = np.array(self.AXES.get(pt.get("axis", "Z"), (0, 0, 1)))
            c = np.array(pt.get("c", [0.0, 0.0, 0.0]), dtype=float)
            n = max(2, int(pt.get("n", 4)))
            tot = float(pt.get("ang", 360.0))
            full = abs(abs(tot) - 360.0) < 1e-6
            step = tot / (n if full else n - 1)
            for i in range(1, n):
                R = rodrigues(ax * math.radians(step * i))
                D = np.zeros((3, 4))
                D[:, :3] = R
                D[:, 3] = c - R @ c
                out.append(D)
        return out

    def add_pattern(self, src, kind, **par):
        if len(self.pattern_transforms(dict(par, kind=kind))) > 500:
            raise AsmError("Zu viele Elemente (max. 500)")
        pid = 1 + max([p["id"] for p in self.patterns] + [0])
        pt = {"id": pid, "src": src, "kind": kind, "members": []}
        pt.update(par)
        self.patterns.append(pt)
        self.update_patterns()
        return pt

    def update_patterns(self):
        """Pattern members follow their source (like Inventor)."""
        for pt in self.patterns:
            try:
                src = self.comp(pt["src"])
            except AsmError:
                continue
            Ts = self.pattern_transforms(pt)
            A = mat(src["T"])
            have = [c for c in self.comps if c["id"] in pt["members"]]
            # grow / shrink the member list to the new count
            while len(have) < len(Ts):
                n = 1 + sum(1 for c in self.comps if c["file"] == src["file"])
                base = src["name"].rsplit(":", 1)[0]
                c = {"id": self.next, "name": "%s:%d" % (base, n), "file": src["file"], "T": list(src["T"]),
                     "fixed": True, "visible": True, "color": src.get("color", 0), "pat": pt["id"]}
                self.next += 1
                self.comps.append(c)
                pt["members"].append(c["id"])
                have.append(c)
            for c in have[len(Ts):]:
                self.remove_member(pt, c["id"])
            for c, D in zip(have, Ts):
                B = np.zeros((3, 4))
                B[:, :3] = D[:, :3] @ A[:, :3]
                B[:, 3] = D[:, :3] @ A[:, 3] + D[:, 3]
                c["T"] = [float(x) for x in B.reshape(-1)]
                c["visible"] = src.get("visible", True)

    def remove_member(self, pt, cid):
        if cid in pt["members"]:
            pt["members"].remove(cid)
        self.comps = [c for c in self.comps if c["id"] != cid]
        self.cons = [k for k in self.cons if cid not in (k["a"]["c"], k["b"]["c"])]

    def dissolve_pattern(self, pid):
        """members become normal, free components"""
        for pt in list(self.patterns):
            if pt["id"] == pid:
                for c in self.comps:
                    if c["id"] in pt["members"]:
                        c.pop("pat", None)
                        c["fixed"] = False
                self.patterns.remove(pt)

    def pattern_of(self, cid):
        return next((p for p in self.patterns if cid == p["src"] or cid in p["members"]), None)

    def base_shape(self, c):
        """body of the component in its own coordinates (mirrored copy for mirrored components, v5.6.0)"""
        sh = self.part(c["file"])["shape"]
        if not c.get("mirror"):
            return sh
        hit = self._mir.get(c["file"])
        if hit is None or hit[0] is not sh:
            hit = (sh, sh.mirror("YZ"))
            self._mir[c["file"]] = hit
        return hit[1]

    def shape_of(self, c, explode=True):
        T = c["T"]
        if explode and self.explode > 1e-9:
            off = self._explode_offsets().get(c["id"])
            if off is not None:
                T = list(T)
                T[3], T[7], T[11] = T[3] + off[0], T[7] + off[1], T[11] + off[2]
        return self.base_shape(c).moved(location(T))

    # ---- v5.6.0: exploded display (not saved, like a quick Inventor presentation)
    def _explode_offsets(self):
        sig = (self.explode, tuple((c["id"], tuple(c["T"]), c.get("visible", True)) for c in self.comps))
        if self._expl and self._expl[0] == sig:
            return self._expl[1]
        cen = {}
        for c in self.comps:
            if not c.get("visible", True):
                continue
            try:
                bb = FAST.bbox_fast(self.shape_of(c, explode=False))
                cen[c["id"]] = np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2])
            except Exception:
                pass
        out = {}
        if cen:
            lo = np.min(list(cen.values()), axis=0)
            hi = np.max(list(cen.values()), axis=0)
            mid = (lo + hi) / 2
            for cid, p in cen.items():
                out[cid] = tuple(float(x) for x in (p - mid) * self.explode)
        self._expl = (sig, out)
        return out

    # ---- v5.6.0: mirror / copy / rotate / sub-assemblies
    def _new_name(self, c, suffix=""):
        base = c["name"].rsplit(":", 1)[0]
        if suffix and not base.endswith(suffix):
            base += suffix
        n = 1 + sum(1 for x in self.comps if x["name"].rsplit(":", 1)[0] == base)
        return "%s:%d" % (base, n)

    def mirror_comps(self, ids, axis="X", pos=0.0, keep=True):
        """Mirror components at a plane normal to the world axis through pos (Inventor: Komponenten spiegeln).
        The mirrored copy shows the mirror image of the part (left / right hand part). keep=False moves the original."""
        i = "XYZ".index(axis)
        W = np.eye(3)
        W[i, i] = -1.0
        Mx = np.diag([-1.0, 1.0, 1.0])
        p0 = np.zeros(3)
        p0[i] = float(pos)
        new = []
        for cid in ids:
            c = self.comp(cid)
            Amat = mat(c["T"])
            B = np.zeros((3, 4))
            B[:, :3] = W @ Amat[:, :3] @ Mx
            B[:, 3] = W @ Amat[:, 3] + (np.eye(3) - W) @ p0
            T = [float(x) for x in B.reshape(-1)]
            if keep:
                d = {"id": self.next, "name": "", "file": c["file"], "T": T, "fixed": True, "visible": True,
                     "color": c.get("color", 0), "mirror": not c.get("mirror", False)}
                d["name"] = self._new_name(c, " (gespiegelt)" if d["mirror"] else "")
                self.next += 1
                self.comps.append(d)
                new.append(d["id"])
            else:
                c["T"], c["mirror"] = T, not c.get("mirror", False)
                self.cons = [k for k in self.cons if cid not in (k["a"]["c"], k["b"]["c"])]
                new.append(cid)
        return new

    def copy_comps(self, ids, offset=(0.0, 0.0, 0.0)):
        """Independent copies of components (Inventor: Komponenten kopieren); constraints between the copies come along."""
        ids = [i for i in ids]
        mp = {}
        for cid in ids:
            c = self.comp(cid)
            d = json.loads(json.dumps(c))
            d.pop("pat", None)
            d["id"] = self.next
            d["name"] = self._new_name(c)
            d["fixed"] = False
            d["T"][3] += offset[0]
            d["T"][7] += offset[1]
            d["T"][11] += offset[2]
            self.next += 1
            self.comps.append(d)
            mp[cid] = d["id"]
        for k in list(self.cons):
            if k["a"]["c"] in mp and k["b"]["c"] in mp:
                k2 = json.loads(json.dumps(k))
                k2["a"]["c"], k2["b"]["c"] = mp[k["a"]["c"]], mp[k["b"]["c"]]
                self.cons.append(k2)
        return list(mp.values())

    def rotate_comps(self, ids, axis="Z", deg=90.0):
        """Turn components about a world axis through the centre of their common box."""
        boxes = [FAST.bbox_fast(self.shape_of(self.comp(i), explode=False)) for i in ids]
        if not boxes:
            return
        c = [(min(getattr(b, a + "min") for b in boxes) + max(getattr(b, a + "max") for b in boxes)) / 2 for a in "xyz"]
        for i in ids:
            cc = self.comp(i)
            cc["T"] = rotate_T(cc["T"], c, self.AXES[axis], deg)

    def demote(self, ids, path, name):
        """Selected components become one sub-assembly file (Inventor: Herabstufen). Returns the new component."""
        ids = list(ids)
        if any(self.pattern_of(i) for i in ids):
            raise AsmError("Bauteile eines Musters lassen sich nicht zusammenfassen - Muster zuerst auflösen.")
        if len(ids) < 1:
            raise AsmError("Nichts gewählt")
        sub = AsmDoc()
        sub.meta["benennung"] = name
        sub.meta["zeichnungsnr"] = name
        sub.comps = [json.loads(json.dumps(self.comp(i))) for i in ids]
        sub.cons = [json.loads(json.dumps(k)) for k in self.cons if k["a"]["c"] in ids and k["b"]["c"] in ids]
        sub.next = self.next
        if not any(c.get("fixed") for c in sub.comps):
            sub.comps[0]["fixed"] = True
        sub.save(path)
        fixed = any(self.comp(i).get("fixed") for i in ids)
        for i in ids:
            self.remove(i)
        c = self.add(path, name)
        c["T"] = ident()
        c["fixed"] = fixed
        return c

    def promote(self, cid):
        """Dissolve a sub-assembly: its parts become components of this assembly (Inventor: Heraufstufen)."""
        c = self.comp(cid)
        if IO.ext_of(c["file"]) != EXT:
            raise AsmError("Das ist keine Unterbaugruppe.")
        if c.get("mirror"):
            raise AsmError("Eine gespiegelte Unterbaugruppe lässt sich nicht auflösen.")
        if self.pattern_of(cid):
            raise AsmError("Die Unterbaugruppe gehört zu einem Muster - Muster zuerst auflösen.")
        sub = AsmDoc.load(c["file"])
        A0 = mat(c["T"])
        mp, new = {}, []
        for sc in sub.comps:
            d = json.loads(json.dumps(sc))
            d.pop("pat", None)
            S = mat(sc["T"])
            B = np.zeros((3, 4))
            B[:, :3] = A0[:, :3] @ S[:, :3]
            B[:, 3] = A0[:, :3] @ S[:, 3] + A0[:, 3]
            d["T"] = [float(x) for x in B.reshape(-1)]
            d["id"] = self.next
            d["fixed"] = bool(c.get("fixed")) and bool(sc.get("fixed"))
            d["name"] = self._new_name(sc)
            d["color"] = len(self.comps) % len(COLORS)
            self.next += 1
            mp[sc["id"]] = d["id"]
            self.comps.append(d)
            new.append(d["id"])
        for k in sub.cons:
            if k["a"]["c"] in mp and k["b"]["c"] in mp:
                k2 = json.loads(json.dumps(k))
                k2["a"]["c"], k2["b"]["c"] = mp[k["a"]["c"]], mp[k["b"]["c"]]
                self.cons.append(k2)
        self.remove(cid)
        return new

    # ---- v5.6.0: view representations (Inventor: Ansichtsdarstellungen) = named sets of hidden components
    def reps(self):
        return self.meta.setdefault("darstellungen", {})

    def save_rep(self, name):
        self.reps()[name] = [c["id"] for c in self.comps if not c.get("visible", True)]

    def apply_rep(self, name):
        hid = set(self.reps().get(name, []))
        for c in self.comps:
            c["visible"] = c["id"] not in hid

    def parts(self):
        """[(component, located shape or None, error)]"""
        out = []
        for c in self.comps:
            try:
                out.append((c, self.shape_of(c), ""))
            except Exception as e:
                out.append((c, None, str(e)))
        return out

    def colors_of(self, c):
        """colours set in the part file (body, faces, edges) or None"""
        try:
            cm = self.part(c["file"]).get("colors")
            if cm and c.get("mirror"):           # face colours are found by position - only the body colour survives a mirror
                return {"body": cm.get("body"), "faces": {}, "edges": {}} if cm.get("body") else None
            return cm
        except Exception:
            return None

    # ---- v5.7.0: rigid joints (Inventor: Gelenk Starr) - the part keeps its place relative to a base part
    def set_rigid(self, base_id, ids):
        B = mat(self.comp(base_id)["T"])
        for i in ids:
            if i == base_id:
                continue
            c = self.comp(i)
            if self.pattern_of(i):
                raise AsmError("Musterkopien lassen sich nicht starr verbinden.")
            Cm = mat(c["T"])
            rel = np.zeros((3, 4))
            rel[:, :3] = B[:, :3].T @ Cm[:, :3]
            rel[:, 3] = B[:, :3].T @ (Cm[:, 3] - B[:, 3])
            c["rigid"] = {"to": base_id, "rel": [float(x) for x in rel.reshape(-1)]}
            c["fixed"] = False
        b = self.comp(base_id)
        if b.get("rigid") and b["rigid"]["to"] in ids:
            b.pop("rigid")                       # no circle

    def apply_rigid(self):
        ids = {c["id"]: c for c in self.comps}
        for _round in range(4):                  # chains: base of a base
            for c in self.comps:
                r = c.get("rigid")
                if not r:
                    continue
                if r["to"] not in ids:
                    c.pop("rigid")
                    continue
                B, rel = mat(ids[r["to"]]["T"]), mat(r["rel"])
                T = np.zeros((3, 4))
                T[:, :3] = B[:, :3] @ rel[:, :3]
                T[:, 3] = B[:, :3] @ rel[:, 3] + B[:, 3]
                c["T"] = [float(x) for x in T.reshape(-1)]

    def solve(self, iters=80, lock=()):
        """constraints first, then the rigidly joined parts follow their base"""
        lock = set(lock) | {c["id"] for c in self.comps if c.get("rigid")}
        res = self._solve_core(iters, lock)
        self.apply_rigid()
        return res

    # ---- v5.7.0: weld beads as bodies (simplified: round bead along an edge of a part)
    WELD_RHO = 7.85e-6                           # kg / mm3

    def add_weld(self, c, world_edge, a):
        cen = world_edge.Center()
        loc = self.to_local(c, p=(cen.x, cen.y, cen.z))[0]
        if c.get("mirror"):
            pass                                 # local point already is in the mirrored body
        w = {"c": c["id"], "k": [round(v, 3) for v in loc] + [round(world_edge.Length(), 3)], "a": float(a)}
        if self._bead(c, w) is None:
            raise AsmError("An dieser Kante lässt sich keine Naht erzeugen.")
        self.welds.append(w)
        return w

    def _bead(self, c, w):
        base = self.base_shape(c)
        key = (id(base), tuple(w["k"]), w["a"])
        hit = self._beads.get(key)
        if hit is not None and hit[0] is base:
            return hit[1]
        bead = None
        for e in base.Edges():
            if M.same_key(M.edge_key(e), w["k"]):
                try:
                    r = max(0.3, float(w["a"]) * 0.9)
                    p0 = e.startPoint()
                    t0 = e.tangentAt(0)
                    prof = cq.Wire.makeCircle(r, p0, t0)
                    bead = cq.Solid.sweep(prof, [], cq.Wire.assembleEdges([e]))
                    if not bead.isValid() or bead.Volume() < 1e-6:
                        bead = None
                except Exception:
                    bead = None
                break
        if len(self._beads) > 400:
            self._beads.clear()
        self._beads[key] = (base, bead)
        return bead

    def weld_shapes(self):
        """[(index, located bead body)] for the welds of visible components"""
        out = []
        ids = {c["id"]: c for c in self.comps}
        for i, w in enumerate(self.welds):
            c = ids.get(w["c"])
            if c is None or not c.get("visible", True):
                continue
            try:
                b = self._bead(c, w)
                if b is None:
                    continue
                T = c["T"]
                if self.explode > 1e-9:
                    off = self._explode_offsets().get(c["id"])
                    if off is not None:
                        T = list(T)
                        T[3], T[7], T[11] = T[3] + off[0], T[7] + off[1], T[11] + off[2]
                out.append((i, b.moved(location(T))))
            except Exception:
                continue
        return out

    def weld_info(self):
        """(count, total length mm, mass kg) - mass from the fillet area a x a"""
        n = len(self.welds)
        L = sum(w["k"][3] for w in self.welds)
        m = sum(w["a"] ** 2 * w["k"][3] for w in self.welds) * self.WELD_RHO
        return n, L, m

    def compound(self, welds=True):
        shapes = [s for c, s, e in self.parts() if s is not None and c.get("visible", True)]
        if welds:
            shapes += [b for _i, b in self.weld_shapes()]
        if not shapes:
            return None
        return shapes[0] if len(shapes) == 1 else cq.Compound.makeCompound(shapes)

    def mass(self):
        m = 0.0
        for c in self.comps:
            if c.get("bom") == "ref":
                continue
            try:
                m += self.part(c["file"])["mass"]
            except Exception:
                pass
        return m + self.weld_info()[2]

    def center_of_mass(self):
        tot, acc = 0.0, np.zeros(3)
        for c, s, e in self.parts():
            if s is None:
                continue
            m = self.part(c["file"])["mass"]
            acc += m * np.array(FAST.volume_props(s)[1])        # centre of the body, moved with the component
            tot += m
        return tuple(acc / tot) if tot else None

    def bom(self):
        rows, order = {}, []
        for c in self.comps:
            try:
                info = self.part(c["file"])
            except Exception:
                info = {"name": "", "znr": "", "material": "Datei fehlt", "mass": 0.0}
            if c.get("bom") == "ref":            # v5.6.0: reference component (Inventor: Referenz) - not in the parts list
                continue
            key = c["file"] + ("|M" if c.get("mirror") else "")
            if key not in rows:
                rows[key] = {"name": (info["name"] or c["name"].rsplit(":", 1)[0]) + (" (gespiegelt)" if c.get("mirror") else ""), "descr": "%s  %s" % (info["znr"], info["material"]),
                             "file": os.path.basename(c["file"]), "length": 0.0, "mass": info["mass"], "qty": 0}
                try:
                    bb = info["shape"].BoundingBox(tolerance=0.001)
                    rows[key]["length"] = round(max(bb.xlen, bb.ylen, bb.zlen), 1)
                except Exception:
                    pass
                order.append(key)
            rows[key]["qty"] += 1
        out = []
        for i, k in enumerate(order, 1):
            rows[k]["pos"] = i
            out.append(rows[k])
        n, L, m = self.weld_info()
        if n:                                    # v5.7.0: weld beads as one row
            sizes = sorted({w["a"] for w in self.welds})
            out.append({"name": "Schweißnaht " + " / ".join("a%g" % x for x in sizes), "descr": "Schweißzusatz  (Kehlnaht)",
                        "file": "", "length": round(L, 1), "mass": m, "qty": n, "pos": len(out) + 1})
        return out

    def interference(self):
        """Pairs of components that intersect: [(name a, name b, volume mm3)]"""
        ps = [(c, s) for c, s, e in self.parts() if s is not None]
        out = []
        for i in range(len(ps)):
            bi = FAST.bbox_fast(ps[i][1])
            for j in range(i + 1, len(ps)):
                bj = FAST.bbox_fast(ps[j][1])
                g = 0.5        # boxes come from the mesh: keep a margin so that touching parts are still checked
                if (bi.xmax + g < bj.xmin or bi.xmin - g > bj.xmax or bi.ymax + g < bj.ymin or bi.ymin - g > bj.ymax
                        or bi.zmax + g < bj.zmin or bi.zmin - g > bj.zmax):
                    continue
                try:
                    v = ps[i][1].intersect(ps[j][1]).Volume()
                except Exception:
                    v = 0.0
                if v > 1e-3:
                    out.append((ps[i][0]["name"], ps[j][0]["name"], v))
        return out

    # ---- geometry references
    def to_local(self, c, p=None, d=None):
        A = mat(c["T"])
        R, t = A[:, :3], A[:, 3]
        out = []
        if p is not None:
            out.append([float(x) for x in R.T @ (np.array(p, dtype=float) - t)])
        if d is not None:
            out.append([float(x) for x in R.T @ np.array(d, dtype=float)])
        return out

    def ref_from_face(self, c, face):
        """Reference (plane or axis) of a located face in component coordinates."""
        gt = face.geomType()
        if gt == "PLANE":
            ce = face.Center()
            n = face.normalAt(ce)
            p, d = self.to_local(c, (ce.x, ce.y, ce.z), (n.x, n.y, n.z))
            return {"c": c["id"], "kind": "plane", "p": p, "d": d}
        if gt == "CYLINDER":
            cyl = BRepAdaptor_Surface(face.wrapped).Cylinder()
            ax = cyl.Axis()
            lp, ld = ax.Location(), ax.Direction()
            p, d = self.to_local(c, (lp.X(), lp.Y(), lp.Z()), (ld.X(), ld.Y(), ld.Z()))
            return {"c": c["id"], "kind": "axis", "p": p, "d": d, "r": cyl.Radius()}
        raise AsmError("Bitte eine ebene Flaeche oder eine Zylinderflaeche waehlen")

    def ref_from_edge(self, c, edge):
        if edge.geomType() != "CIRCLE":
            raise AsmError("Bitte eine Kreiskante waehlen (Bohrungsrand, Wellenende)")
        ci = BRepAdaptor_Curve(edge.wrapped).Circle()
        lp, ld = ci.Location(), ci.Axis().Direction()
        p, d = self.to_local(c, (lp.X(), lp.Y(), lp.Z()), (ld.X(), ld.Y(), ld.Z()))
        return {"c": c["id"], "kind": "circle", "p": p, "d": d, "r": ci.Radius()}

    def world(self, ref, state=None):
        A = state[ref["c"]] if state is not None else mat(self.comp(ref["c"])["T"])
        R, t = A[:, :3], A[:, 3]
        return R @ np.array(ref["p"], dtype=float) + t, R @ np.array(ref["d"], dtype=float)

    # ---- constraints
    def add_constraint(self, kind, a, b, val=0.0):
        if a["c"] == b["c"]:
            raise AsmError("Die beiden Elemente muessen zu verschiedenen Komponenten gehoeren")
        k = {"t": kind, "a": a, "b": b, "val": float(val), "s": 1}
        ka, kb = a["kind"], b["kind"]
        if kind == "Passend":
            if ka == "plane" and kb == "plane":
                k["m"] = "pp"
            elif ka == "axis" and kb == "axis":
                k["m"] = "aa"
            else:
                raise AsmError("Passend braucht zwei ebene Flaechen oder zwei Zylinderflaechen")
        elif kind == "Fluchtend":
            if not (ka == kb == "plane"):
                raise AsmError("Fluchtend braucht zwei ebene Flaechen")
        elif kind == "Einfuegen":
            if not (ka == kb == "circle"):
                raise AsmError("Einfuegen braucht zwei Kreiskanten")
            (_, d1), (_, d2) = self.world(a), self.world(b)
            k["s"] = -1          # opposed, like Inventor
        elif kind == "Winkel":
            if not (ka == kb == "plane"):
                raise AsmError("Winkel braucht zwei ebene Flaechen")
        elif kind == "Tangential":
            if {ka, kb} != {"plane", "axis"}:
                raise AsmError("Tangential braucht eine ebene Flaeche und eine Zylinderflaeche")
            if ka == "axis":
                k["a"], k["b"] = b, a
            (pp, n), (pc, d) = self.world(k["a"]), self.world(k["b"])
            k["s"] = 1 if float((pc - pp) @ n) >= 0 else -1
        else:
            raise AsmError("unbekannte Abhaengigkeit")
        backup = copy.deepcopy([c["T"] for c in self.comps])
        self.cons.append(k)
        self._prealign(k)
        # like Inventor: the component of the second selection moves to the first one;
        # all other parts stay where they are if possible
        ok, dof = self.solve(lock=[c["id"] for c in self.comps if c["id"] != k["b"]["c"]])
        if not ok:
            ok, dof = self.solve(lock=[k["a"]["c"]])
        if not ok:
            ok, dof = self.solve()
        if not ok:
            self.cons.pop()
            for c, T in zip(self.comps, backup):
                c["T"] = T
            raise AsmError("Abhaengigkeit widerspricht den vorhandenen oder ist nicht erfuellbar")
        return k

    def _prealign(self, k):
        """Bring the moving component close before Newton: flip it by 180 degrees when it faces the
        wrong way (Newton cannot leave that point) and shift its reference onto the other one."""
        t = k["t"]
        if t not in ("Passend", "Fluchtend", "Einfuegen"):
            return
        cb, ca = self.comp(k["b"]["c"]), self.comp(k["a"]["c"])
        if cb.get("fixed") and ca.get("fixed"):
            return
        mv_side, other = ("b", "a") if not cb.get("fixed") else ("a", "b")
        mv = self.comp(k[mv_side]["c"])
        if k.get("m") != "aa":
            (p1, d1), (p2, d2) = self.world(k["a"]), self.world(k["b"])
            want = -1.0 if (t == "Passend" or (t == "Einfuegen" and k["s"] < 0)) else 1.0
            if float(d1 @ d2) * want < -0.2:
                p, d = self.world(k[mv_side])
                perp = np.cross(d, [1.0, 0, 0])
                if np.linalg.norm(perp) < 0.1:
                    perp = np.cross(d, [0, 1.0, 0])
                mv["T"] = rotate_T(mv["T"], p, perp, 180.0)
        # shift: reference point of the moving part onto the other reference (plus offset)
        po, do = self.world(k[other])
        pm, _dm = self.world(k[mv_side])
        delta = po - pm
        if k.get("m") == "aa":
            delta = delta - float(delta @ do) * do          # only across the axis
        A = mat(mv["T"])
        A[:, 3] += delta
        mv["T"] = [float(x) for x in A.reshape(-1)]

    # ---- follow part changes
    def _rebind(self, ref, shape):
        """Find the face / edge in the changed part that best matches the stored reference."""
        p0, d0 = np.array(ref["p"], dtype=float), np.array(ref["d"], dtype=float)
        best = None
        if ref["kind"] == "plane":
            for f in shape.Faces():
                if f.geomType() != "PLANE":
                    continue
                ce = f.Center()
                n = f.normalAt(ce)
                if float(np.dot([n.x, n.y, n.z], d0)) < 0.999:
                    continue
                sc = float(np.linalg.norm(np.array([ce.x, ce.y, ce.z]) - p0))
                if best is None or sc < best[0]:
                    best = (sc, [ce.x, ce.y, ce.z], [n.x, n.y, n.z], None)
        elif ref["kind"] == "axis":
            for f in shape.Faces():
                if f.geomType() != "CYLINDER":
                    continue
                cyl = BRepAdaptor_Surface(f.wrapped).Cylinder()
                ax = cyl.Axis()
                lp, ld = ax.Location(), ax.Direction()
                d = np.array([ld.X(), ld.Y(), ld.Z()])
                if abs(float(d @ d0)) < 0.999:
                    continue
                v = p0 - np.array([lp.X(), lp.Y(), lp.Z()])
                sc = float(np.linalg.norm(v - (v @ d) * d)) + 5 * abs(cyl.Radius() - ref.get("r", 0))
                if best is None or sc < best[0]:
                    d = d if float(d @ d0) > 0 else -d
                    best = (sc, [lp.X(), lp.Y(), lp.Z()], list(d), cyl.Radius())
        elif ref["kind"] == "circle":
            for e in shape.Edges():
                if e.geomType() != "CIRCLE":
                    continue
                ci = BRepAdaptor_Curve(e.wrapped).Circle()
                lp, ld = ci.Location(), ci.Axis().Direction()
                d = np.array([ld.X(), ld.Y(), ld.Z()])
                if abs(float(d @ d0)) < 0.999:
                    continue
                sc = float(np.linalg.norm(np.array([lp.X(), lp.Y(), lp.Z()]) - p0)) + 5 * abs(ci.Radius() - ref.get("r", 0))
                if best is None or sc < best[0]:
                    d = d if float(d @ d0) > 0 else -d
                    best = (sc, [lp.X(), lp.Y(), lp.Z()], list(d), ci.Radius())
        if best is not None:
            ref["p"], ref["d"] = [float(x) for x in best[1]], [float(x) for x in best[2]]
            if best[3] is not None:
                ref["r"] = float(best[3])
            ref.pop("lost", None)
        else:
            ref["lost"] = True

    def rebind_changed(self):
        for c in self.comps:            # reload changed files
            try:
                self.part(c["file"])
            except Exception:
                pass
        if not self._changed:
            return
        ids = {c["id"]: c for c in self.comps if c["file"] in self._changed}
        for k in self.cons:
            for side in ("a", "b"):
                if k[side]["c"] in ids:
                    try:
                        self._rebind(k[side], self.part(ids[k[side]["c"]]["file"])["shape"])
                    except Exception:
                        k[side]["lost"] = True
        self._changed.clear()

    def _residuals(self, state):
        r = []
        for k in self.cons:
            if k.get("off"):
                continue                     # suppressed (Inventor: Unterdruecken)
            (p1, d1), (p2, d2) = self.world(k["a"], state), self.world(k["b"], state)
            t, v = k["t"], k["val"]
            if t == "Passend" and k.get("m") == "aa":
                r += list(LSC * np.cross(d1, d2))
                dp = p2 - p1
                r += list(dp - (dp @ d1) * d1)
            elif t == "Passend":
                r += list(LSC * (d1 + d2))
                r.append(float((p2 - p1) @ d1) - v)
            elif t == "Fluchtend":
                r += list(LSC * (d1 - d2))
                r.append(float((p2 - p1) @ d1) - v)
            elif t == "Einfuegen":
                r += list(LSC * (d1 - k["s"] * d2))
                r += list((p2 - p1) - v * d1)
            elif t == "Winkel":
                r.append(LSC * (float(d1 @ d2) - math.cos(math.radians(v))))
            elif t == "Tangential":
                r.append(LSC * float(d1 @ d2))
                r.append(k["s"] * float((p2 - p1) @ d1) - k["b"].get("r", 0.0) - v)
        return np.array(r, dtype=float)

    def _solve_core(self, iters=80, lock=()):
        """Move the free components so that all constraints hold. Returns (ok, open degrees of freedom).
        lock: component ids that must not move in this run (preferred mover, dragging)."""
        self.rebind_changed()
        lock = set(lock)
        free = [c for c in self.comps if not c.get("fixed") and c["id"] not in lock]
        n = 6 * len(free)
        base = {c["id"]: mat(c["T"]) for c in self.comps}
        cen = {}
        for c in free:
            try:
                bb = self.part(c["file"])["shape"].BoundingBox()
                A = base[c["id"]]
                cen[c["id"]] = A[:, :3] @ np.array([bb.center.x, bb.center.y, bb.center.z]) + A[:, 3]
            except Exception:
                cen[c["id"]] = base[c["id"]][:, 3].copy()

        def state_of(x, cur):
            st = dict(cur)
            for i, c in enumerate(free):
                w, u = x[6 * i:6 * i + 3], x[6 * i + 3:6 * i + 6]
                A = cur[c["id"]]
                R = rodrigues(w)
                B = np.zeros((3, 4))
                B[:, :3] = R @ A[:, :3]
                ce = cen[c["id"]]
                B[:, 3] = R @ (A[:, 3] - ce) + ce + u
                st[c["id"]] = B
            return st

        cur = base
        r = self._residuals(cur)
        if n == 0 or len(r) == 0:
            if self.patterns:
                self.update_patterns()
            return (len(r) == 0 or float(np.linalg.norm(r)) < 1e-4), n
        err = float(np.linalg.norm(r))
        J = None
        for _ in range(iters):
            J = np.zeros((len(r), n))
            x0 = np.zeros(n)
            for j in range(n):
                h = 1e-6 if j % 6 < 3 else 1e-4
                xp = x0.copy()
                xp[j] = h
                J[:, j] = (self._residuals(state_of(xp, cur)) - r) / h
            if err < 1e-7:
                break
            dx = np.linalg.lstsq(J, -r, rcond=1e-6)[0]
            for i in range(len(free)):               # limit the rotation per step
                wn = float(np.linalg.norm(dx[6 * i:6 * i + 3]))
                if wn > 0.6:
                    dx[6 * i:6 * i + 3] *= 0.6 / wn
            step, better = 1.0, False
            for _ls in range(14):
                st = state_of(step * dx, cur)
                rn = self._residuals(st)
                en = float(np.linalg.norm(rn))
                if en < err:
                    for c in free:        # rotation centres move with the parts
                        i = free.index(c)
                        cen[c["id"]] = cen[c["id"]] + step * dx[6 * i + 3:6 * i + 6]
                    cur, r, err, better = st, rn, en, True
                    break
                step *= 0.5
            if not better:
                break
        ok = err < 1e-3
        rank = int(np.linalg.matrix_rank(J, tol=1e-5)) if J is not None and J.size else 0
        if ok:
            for c in free:
                A = cur[c["id"]]
                U, _s, Vt = np.linalg.svd(A[:, :3])      # keep the rotation orthonormal
                A[:, :3] = U @ Vt
                c["T"] = [float(x) for x in A.reshape(-1)]
            if self.patterns:
                self.update_patterns()
        return ok, n - rank

    def describe(self, k):
        na, nb = self.comp(k["a"]["c"])["name"], self.comp(k["b"]["c"])["name"]
        unit = "°" if k["t"] == "Winkel" else " mm"
        return "%s: %s - %s  (%s%s)" % (k["t"].replace("ue", "ü"), na, nb, ("%g" % k["val"]).replace(".", ","), unit)
