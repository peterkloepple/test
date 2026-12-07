# ==========================================================================
# PA CAD - pacad_model.py
# Version : 5.4.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Parametrisches Feature-Modell auf OpenCascade (CadQuery/OCP),
#           Werkstoffbibliothek, physikalische Eigenschaften, Traegerrechner
# ==========================================================================
import math
import json
import re
import copy

import base64
import io

import cadquery as cq
import pacad_sketch as SKM
import pacad_profiles as PROF
import pacad_sheet as SH
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

VERSION = "7.0.0"

# --------------------------------------------------------------------------
# Werkstoffbibliothek
# rho [g/cm3], E [N/mm2], fy [N/mm2] (Streckgrenze bzw. Rp0,2)
# --------------------------------------------------------------------------
MATERIALS = {
    "Stahl S235JR":          {"rho": 7.85, "E": 210000, "fy": 235},
    "Kein Werkstoff":        {"rho": 0.0,  "E": 0,      "fy": 0},
}
NO_MATERIAL = "Kein Werkstoff"          # no density: mass 0, not offered in the beam calculator
DEFAULT_MATERIAL = "Stahl S235JR"
# v6.0.0: the materials come from the library (pacad_mat.py: built-in + own + imported); this table is
# refilled in place by MAT.apply(MATERIALS) after every change of the library
try:
    import pacad_mat as MAT
    MAT.apply(MATERIALS)
except Exception:                       # library missing or damaged: the program still starts with steel
    MAT = None
MATERIAL_ALIAS = {}                     # v6.0.0: 1.4301 and 1.4307 are both in the library now


AXES = ["X", "Y", "Z"]
OPS = ["Vereinigen", "Abziehen", "Schnitt", "Neuer Koerper"]
PLANES = ["XY", "XZ", "YZ"]
DIRS = ["-Z", "+Z", "-X", "+X", "-Y", "+Y"]
EDGE_SEL = {
    "Alle Kanten": None,
    "Kanten parallel X": "|X",
    "Kanten parallel Y": "|Y",
    "Kanten parallel Z": "|Z",
    "Kanten oben (>Z)": ">Z",
    "Kanten unten (<Z)": "<Z",
    "Kanten vorne (<Y)": "<Y",
    "Kanten hinten (>Y)": ">Y",
    "Kanten links (<X)": "<X",
    "Kanten rechts (>X)": ">X",
    "Gewaehlte Kanten (3D-Klick)": "picked",
    "Eigener Selektor": "custom",
}

POS = [("x", "Position X", "expr", "0"),
       ("y", "Position Y", "expr", "0"),
       ("z", "Position Z", "expr", "0")]

# Schema: (key, label, kind, default[, choices])
SKETCH_SRC = ["XY", "XZ", "YZ", "Flaeche", "Arbeitsebene"]
WP_MODES = ["Versetzt", "Winkel", "Mittelebene"]
FEATURE_TYPES = {
    "Skizze": {"solid": False, "sketch": True, "params": [
        ("src", "Skizzenebene", "choice", "XY", SKETCH_SRC),
        ("wp", "Arbeitsebene (bei Skizzenebene Arbeitsebene)", "planeref", ""),
        ("off", "Ebenen-Abstand [mm]", "expr", "0")]},
    "Arbeitsebene": {"solid": False, "workplane": True, "params": [
        ("mode", "Art", "choice", "Versetzt", WP_MODES),
        ("base", "Bezugsebene", "planeref", "XY"),
        ("off", "Abstand [mm]", "expr", "20"),
        ("axis", "Drehachse (Art Winkel)", "choice", "Ebenen-X-Achse", ["Ebenen-X-Achse", "Ebenen-Y-Achse"]),
        ("ang", "Winkel [Grad] (Art Winkel)", "expr", "45"),
        ("base2", "Zweite Ebene (Art Mittelebene)", "planeref", "XZ"),
        ("size", "Anzeigegröße [mm] (0 = automatisch)", "expr", "0")]},
    "Extrusion": {"solid": True, "params": [
        ("sk", "Skizze", "sketchref", ""),
        ("prof", "Profile", "regions", ""),
        ("D", "Abstand [mm]", "expr", "10"),
        ("dir", "Richtung", "choice", "Normal", ["Normal", "Umgekehrt", "Symmetrisch"]),
        ("thru", "Durch alles (bei Abziehen)", "bool", "0")]},
    "Drehung": {"solid": True, "params": [
        ("sk", "Skizze", "sketchref", ""),
        ("prof", "Profile", "regions", ""),
        ("axis", "Drehachse", "choice", "Skizzen-Y-Achse",
         ["Skizzen-X-Achse", "Skizzen-Y-Achse", "Erste Konstruktionslinie"]),
        ("ang", "Winkel [Grad]", "expr", "360")]},
    "Sweeping": {"solid": True, "params": [
        ("sk", "Profil-Skizze (geschlossen)", "sketchref", ""),
        ("path", "Pfad-Skizze (Linienzug, Boegen)", "sketchref", ""),
        ("trans", "Ecken", "choice", "Gehrung", ["Gehrung", "Gerundet", "Verformt"])]},
    "Erhebung": {"solid": True, "params": [
        ("skl", "Skizzen (Reihenfolge, mit ; getrennt)", "text", ""),
        ("ruled", "Gerade Uebergaenge", "bool", "0")]},
    "Blechteil": {"solid": True, "fixed_op": "Neuer Koerper", "params": [
        ("sk", "Skizze (Aussenkontur, nur Linien)", "sketchref", ""),
        ("t", "Blechstaerke t [mm]", "expr", "2"),
        ("r", "Biegeradius innen [mm]", "expr", "2"),
        ("k", "K-Faktor (Abwicklung)", "expr", "0,44"),
        ("fl", "Laschen", "flanges", "{}")]},
    "Gestell": {"solid": False, "params": [
        ("sk", "Skelett-Skizze (Linien)", "sketchref", ""),
        ("ptype", "Profilart", "choice", "Vierkantrohr",
         ["Vierkantrohr", "Rundrohr", "Winkelprofil L", "U-Profil", "I-Profil", "T-Profil",
          "Flachstahl", "Rundstahl", "Vierkantstahl"]),
        ("size", "Normprofil", "prof", ""),
        ("ends", "Enden an Ecken", "choice", "Gehrung", ["Gehrung", "Stumpf"]),
        ("trim", "An vorhandenem Gestell / Koerper abschneiden", "bool", "0"),
        ("rot", "Drehung um Stabachse [Grad]", "expr", "0"),
        ("ox", "Versatz quer [mm]", "expr", "0"),
        ("oy", "Versatz senkrecht zur Skizze [mm]", "expr", "0")]},
    "Import": {"solid": True, "params": [
        ("file", "Quelldatei", "text", "")]},
    "Quader": {"solid": True, "params": [
        ("L", "Laenge X [mm]", "expr", "100"),
        ("B", "Breite Y [mm]", "expr", "50"),
        ("H", "Hoehe Z [mm]", "expr", "20")] + POS},
    "Zylinder": {"solid": True, "params": [
        ("D", "Durchmesser [mm]", "expr", "50"),
        ("H", "Laenge [mm]", "expr", "100"),
        ("axis", "Achse", "choice", "Z", AXES)] + POS},
    "Rundrohr": {"solid": True, "profile": True, "params": [
        ("D", "Aussendurchmesser [mm]", "expr", "48.3"),
        ("s", "Wandstaerke [mm]", "expr", "2.6"),
        ("L", "Laenge [mm]", "expr", "1000"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "Vierkantrohr": {"solid": True, "profile": True, "params": [
        ("B", "Breite [mm]", "expr", "40"),
        ("H", "Hoehe [mm]", "expr", "40"),
        ("s", "Wandstaerke [mm]", "expr", "3"),
        ("r", "Aussenradius [mm]", "expr", "6"),
        ("L", "Laenge [mm]", "expr", "1000"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "Winkelprofil L": {"solid": True, "profile": True, "params": [
        ("a", "Schenkel a [mm]", "expr", "50"),
        ("b", "Schenkel b [mm]", "expr", "50"),
        ("s", "Dicke [mm]", "expr", "5"),
        ("L", "Laenge [mm]", "expr", "500"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "U-Profil": {"solid": True, "profile": True, "params": [
        ("h", "Hoehe h [mm]", "expr", "80"),
        ("b", "Flanschbreite b [mm]", "expr", "45"),
        ("s", "Stegdicke s [mm]", "expr", "6"),
        ("t", "Flanschdicke t [mm]", "expr", "8"),
        ("r", "Ausrundung r [mm]", "expr", "0"),
        ("L", "Laenge [mm]", "expr", "1000"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "I-Profil": {"solid": True, "profile": True, "params": [
        ("h", "Hoehe h [mm]", "expr", "100"),
        ("b", "Flanschbreite b [mm]", "expr", "55"),
        ("s", "Stegdicke s [mm]", "expr", "4.1"),
        ("t", "Flanschdicke t [mm]", "expr", "5.7"),
        ("r", "Ausrundung r [mm]", "expr", "0"),
        ("L", "Laenge [mm]", "expr", "1000"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "T-Profil": {"solid": True, "profile": True, "params": [
        ("b", "Flanschbreite b [mm]", "expr", "40"),
        ("h", "Hoehe h [mm]", "expr", "40"),
        ("s", "Dicke s [mm]", "expr", "5"),
        ("L", "Laenge [mm]", "expr", "1000"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "Rundstahl": {"solid": True, "profile": True, "params": [
        ("D", "Durchmesser [mm]", "expr", "20"),
        ("L", "Laenge [mm]", "expr", "1000"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "Vierkantstahl": {"solid": True, "profile": True, "params": [
        ("a", "Kantenlaenge a [mm]", "expr", "20"),
        ("L", "Laenge [mm]", "expr", "1000"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "Flachstahl": {"solid": True, "profile": True, "params": [
        ("b", "Breite [mm]", "expr", "40"),
        ("s", "Dicke [mm]", "expr", "8"),
        ("L", "Laenge [mm]", "expr", "200"),
        ("axis", "Achse", "choice", "X", AXES),
        ("rot", "Drehung um Achse [Grad]", "expr", "0")] + POS},
    "Skizze extrudieren": {"solid": True, "params": [
        ("plane", "Skizzenebene", "choice", "XY", PLANES),
        ("off", "Ebenen-Abstand [mm]", "expr", "0"),
        ("pts", "Punkte  x,y; x,y; ...", "text", "0,0; 100,0; 100,20; 20,20; 20,80; 0,80"),
        ("H", "Extrusionstiefe [mm]", "expr", "10"),
        ("symm", "Symmetrisch", "bool", "0")]},
    "Drehteil (Rotation)": {"solid": True, "params": [
        ("pts", "Profil  r,h; r,h; ...  (r>=0)", "text", "0,0; 20,0; 20,10; 12,10; 12,60; 0,60"),
        ("ang", "Drehwinkel [Grad]", "expr", "360")] + POS},
    "Bohrung": {"solid": True, "fixed_op": "Abziehen", "params": [
        ("D", "Durchmesser [mm]", "expr", "11"),
        ("T", "Tiefe [mm] (0 = durch)", "expr", "0"),
        ("Ds", "Senkung Durchm. 90 Grad (0 = keine)", "expr", "0"),
        ("dir", "Bohrrichtung", "choice", "-Z", DIRS),
        ("nx", "Anzahl Reihe 1", "expr", "1"),
        ("dx", "Abstand Reihe 1 [mm]", "expr", "50"),
        ("ny", "Anzahl Reihe 2", "expr", "1"),
        ("dy", "Abstand Reihe 2 [mm]", "expr", "50")] + POS},
    "Langloch": {"solid": True, "fixed_op": "Abziehen", "params": [
        ("W", "Breite [mm]", "expr", "11"),
        ("Lg", "Gesamtlaenge [mm]", "expr", "30"),
        ("ang", "Winkel [Grad]", "expr", "0"),
        ("T", "Tiefe [mm] (0 = durch)", "expr", "0"),
        ("dir", "Richtung", "choice", "-Z", DIRS)] + POS},
    "Rundung": {"solid": False, "params": [
        ("R", "Radius [mm]", "expr", "5"),
        ("sel", "Kantenauswahl", "choice", "Kanten parallel Z", list(EDGE_SEL.keys())),
        ("csel", "Eigener Selektor (CadQuery)", "text", "|Z"),
        ("pts", "Gewaehlte Kanten (x,y,z; ...)", "text", ""),
        ("body", "Nur Koerper (leer = alle)", "text", "")]},
    "Fase": {"solid": False, "params": [
        ("C", "Fasenbreite [mm]", "expr", "2"),
        ("sel", "Kantenauswahl", "choice", "Kanten oben (>Z)", list(EDGE_SEL.keys())),
        ("csel", "Eigener Selektor (CadQuery)", "text", ">Z"),
        ("pts", "Gewaehlte Kanten (x,y,z; ...)", "text", ""),
        ("body", "Nur Koerper (leer = alle)", "text", "")]},
    "Wandung": {"solid": False, "params": [
        ("t", "Wandstaerke [mm]", "expr", "2"),
        ("face", "Offene Flaeche", "choice", "oben (>Z)",
         ["oben (>Z)", "unten (<Z)", "vorne (<Y)", "hinten (>Y)", "links (<X)", "rechts (>X)"]),
        ("body", "Nur Koerper (leer = alle)", "text", "")]},
    "Muster": {"solid": False, "params": [
        ("ref", "Feature wiederholen", "featref", ""),
        ("art", "Art", "choice", "Linear", ["Linear", "Rund"]),
        ("n", "Anzahl gesamt", "expr", "3"),
        ("dx", "Linear: Abstand X [mm]", "expr", "50"),
        ("dy", "Linear: Abstand Y [mm]", "expr", "0"),
        ("dz", "Linear: Abstand Z [mm]", "expr", "0"),
        ("axis", "Rund: Achse", "choice", "Z", AXES),
        ("ang", "Rund: Gesamtwinkel [Grad]", "expr", "360"),
        ("x", "Rund: Achspunkt X", "expr", "0"),
        ("y", "Rund: Achspunkt Y", "expr", "0"),
        ("z", "Rund: Achspunkt Z", "expr", "0")]},
    "Spiegeln": {"solid": False, "params": [
        ("plane", "Spiegelebene", "choice", "YZ", PLANES),
        ("off", "Ebenen-Abstand [mm]", "expr", "0")]},
}

SAFE_FUNCS = {k: getattr(math, k) for k in (
    "sin", "cos", "tan", "asin", "acos", "atan", "atan2", "sqrt", "radians",
    "degrees", "floor", "ceil", "hypot", "pi")}
SAFE_FUNCS.update({"abs": abs, "min": min, "max": max, "round": round})


class ModelError(Exception):
    pass


def evaluate(expr, env):
    """Evaluate a numeric expression with parameter names."""
    s = str(expr).strip()
    if s == "":
        raise ModelError("leerer Ausdruck")
    s = re.sub(r"(?<=[\d)])\s*mm\b", "", s)      # "40 mm" -> "40"
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)         # German decimal comma: 12,5 -> 12.5
    s = s.replace(";", ",")                          # argument separator: max(B; 100)
    try:
        v = eval(s, {"__builtins__": {}}, dict(SAFE_FUNCS, **env))
    except ZeroDivisionError:
        raise ModelError("Ausdruck '%s': Division durch 0" % expr)
    except NameError as e:
        raise ModelError("Ausdruck '%s': unbekannter Name %s" % (expr, str(e).split("'")[1] if "'" in str(e) else e))
    except Exception as e:
        raise ModelError("Ausdruck '%s': %s" % (expr, e))
    if isinstance(v, tuple):
        raise ModelError("Ausdruck '%s': Komma nur als Dezimalzeichen (12,5); Werte in Funktionen mit ; trennen" % expr)
    try:
        return float(v)
    except Exception:
        raise ModelError("Ausdruck '%s' ergibt keine Zahl" % expr)


def parse_points(text, env):
    pts = []
    for chunk in str(text).split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = [p for p in re.split(r"[,\s]+", chunk) if p]
        if len(parts) != 2:
            raise ModelError("Punkt '%s' braucht 2 Werte" % chunk)
        pts.append((evaluate(parts[0], env), evaluate(parts[1], env)))
    if len(pts) < 3:
        raise ModelError("mindestens 3 Punkte noetig")
    return pts


# --------------------------------------------------------------------------
# Dokument
# --------------------------------------------------------------------------
class Document:
    def __init__(self):
        self.params = [
            {"name": "L", "expr": "1000", "comment": "Laenge"},
        ]
        self.features = []
        self.meta = {
            "benennung": "Neues Bauteil",
            "zeichnungsnr": "PC-0001",
            "werkstoff": DEFAULT_MATERIAL,
            "bemerkung": "",
        }
        self.drawing = None
        self.pa_block = None
        self.path = None

    # ---- feature helpers
    @staticmethod
    def new_feature(ftype, name=None):
        spec = FEATURE_TYPES[ftype]
        p = {}
        for item in spec["params"]:
            p[item[0]] = item[3]
        f = {
            "type": ftype,
            "name": name or ftype,
            "op": spec.get("fixed_op", "Vereinigen"),
            "suppressed": False,
            "p": p,
        }
        if spec.get("sketch"):
            f["sketch"] = SKM.new_sketch()
        return f

    def sketch_names(self, before=None):
        fs = self.features if before is None else self.features[:before]
        return [f["name"] for f in fs if f["type"] == "Skizze"]

    def next_dim_name(self):
        names = {p["name"] for p in self.params}
        i = 0
        while "d%d" % i in names:
            i += 1
        return "d%d" % i

    def unique_name(self, base):
        names = {f["name"] for f in self.features}
        i = 1
        while "%s %d" % (base, i) in names:
            i += 1
        return "%s %d" % (base, i)

    # ---- parameters
    def eval_params(self):
        env, values, errors = {}, {}, {}
        for prm in self.params:
            n = prm["name"].strip()
            if not n:
                continue
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n):
                errors[n] = "ungueltiger Name"
                continue
            try:
                v = evaluate(prm["expr"], env)
                env[n] = v
                values[n] = v
            except ModelError as e:
                errors[n] = str(e)
        return env, values, errors

    # ---- io
    def to_dict(self):
        return {"format": "PA_CAD", "version": VERSION,
                "params": self.params, "features": self.features, "meta": self.meta,
                "drawing": self.drawing, "pa_rechnung": self.pa_block}

    def save(self, path):
        m = MATERIALS.get(self.meta.get("werkstoff"))
        if m is not None:               # v6.0.0: the values travel with the part (own materials on another PC)
            self.meta["werkstoff_daten"] = {k: m.get(k, 0) for k in ("rho", "E", "fy", "rm", "norm")}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=2, ensure_ascii=False)
        self.path = path

    @classmethod
    def load(cls, path):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                d = json.load(fh)
        except (ValueError, UnicodeDecodeError):
            raise ModelError("Die Datei ist keine lesbare PA-CAD-Bauteildatei (beschädigt oder falsches Format).")
        if not isinstance(d, dict) or "features" not in d:
            raise ModelError("Die Datei ist keine PA-CAD-Bauteildatei.")
        doc = cls()
        doc.params = d.get("params", [])
        doc.features = d.get("features", [])
        doc.meta.update(d.get("meta", {}))
        doc.meta["werkstoff"] = MATERIAL_ALIAS.get(doc.meta.get("werkstoff"), doc.meta.get("werkstoff"))
        doc.material()
        doc.drawing = d.get("drawing")
        for f in doc.features:
            spec = FEATURE_TYPES.get(f["type"])
            if spec:
                for item in spec["params"]:
                    f["p"].setdefault(item[0], item[3])
        doc.path = path
        return doc

    def material(self):
        name = self.meta.get("werkstoff")
        if name and name not in MATERIALS:
            d = self.meta.get("werkstoff_daten")
            if isinstance(d, dict) and "rho" in d:      # v6.0.0: material this PC does not know - values from the file
                try:
                    MATERIALS[name] = {"cat": "Aus Dateien", "rho": float(d["rho"]), "E": d.get("E", 0) or 0, "fy": d.get("fy", 0) or 0,
                                       "rm": d.get("rm", 0) or 0, "norm": str(d.get("norm", "")), "note": "", "src": "file"}
                    none = MATERIALS.pop(NO_MATERIAL)
                    MATERIALS[NO_MATERIAL] = none
                except Exception:
                    pass
        return MATERIALS.get(name, MATERIALS[DEFAULT_MATERIAL])


# --------------------------------------------------------------------------
# Geometrie-Bausteine
# --------------------------------------------------------------------------
def _orient(shape, axis, rot, x, y, z):
    """Shape is built along local +Z; rotate around Z, then map Z to axis."""
    if rot:
        shape = shape.rotate((0, 0, 0), (0, 0, 1), rot)
    if axis == "X":
        shape = shape.rotate((0, 0, 0), (0, 1, 0), 90)
    elif axis == "Y":
        shape = shape.rotate((0, 0, 0), (1, 0, 0), -90)
    return shape.translate(cq.Vector(x, y, z))


def section_wire_wp(ftype, v):
    """Return a CadQuery workplane with the closed cross-section in XY."""
    wp = cq.Workplane("XY")
    if ftype == "Rundrohr":
        D, s = v["D"], v["s"]
        if s <= 0 or 2 * s >= D:
            raise ModelError("Wandstaerke ungueltig")
        return wp.circle(D / 2).circle(D / 2 - s)
    if ftype == "Vierkantrohr":
        B, H, s = v["B"], v["H"], v["s"]
        if s <= 0 or 2 * s >= min(B, H):
            raise ModelError("Wandstaerke ungueltig")
        return None  # built as solid (radii)
    if ftype == "Winkelprofil L":
        a, b, s = v["a"], v["b"], v["s"]
        return wp.polyline([(0, 0), (a, 0), (a, s), (s, s), (s, b), (0, b)]).close()
    if ftype == "U-Profil":
        h, b, s, t = v["h"], v["b"], v["s"], v["t"]
        return wp.polyline([(0, 0), (b, 0), (b, t), (s, t), (s, h - t),
                            (b, h - t), (b, h), (0, h)]).close()
    if ftype == "I-Profil":
        h, b, s, t = v["h"], v["b"], v["s"], v["t"]
        x0 = -b / 2
        return wp.polyline([(x0, 0), (-x0, 0), (-x0, t), (s / 2, t), (s / 2, h - t),
                            (-x0, h - t), (-x0, h), (x0, h), (x0, h - t),
                            (-s / 2, h - t), (-s / 2, t), (x0, t)]).close()
    if ftype == "T-Profil":
        b, h, t = v["b"], v["h"], v["s"]
        return wp.polyline([(-b / 2, h), (b / 2, h), (b / 2, h - t), (t / 2, h - t), (t / 2, 0),
                            (-t / 2, 0), (-t / 2, h - t), (-b / 2, h - t)]).close()
    if ftype == "Rundstahl":
        return wp.circle(v["D"] / 2)
    if ftype == "Vierkantstahl":
        return wp.rect(v["a"], v["a"])
    if ftype == "Flachstahl":
        return wp.polyline([(0, 0), (v["b"], 0), (v["b"], v["s"]), (0, v["s"])]).close()
    raise ModelError("kein Profil")


def profile_solid_local(ftype, v, length):
    """Profile solid along local +Z with given length."""
    if ftype == "Vierkantrohr":
        B, H, s, r = v["B"], v["H"], v["s"], max(v["r"], 0.0)
        outer = cq.Workplane("XY").rect(B, H).extrude(length)
        if r > 0:
            outer = outer.edges("|Z").fillet(min(r, min(B, H) / 2 - 0.01))
        inner = cq.Workplane("XY").rect(B - 2 * s, H - 2 * s).extrude(length)
        ri = r - s
        if ri > 0.05:
            inner = inner.edges("|Z").fillet(min(ri, min(B, H) / 2 - s - 0.01))
        return outer.cut(inner).val()
    r = v.get("r", 0) or 0
    if ftype in ("I-Profil", "U-Profil") and r > 0:
        h, b, s, t = v["h"], v["b"], v["s"], v["t"]
        if ftype == "I-Profil":
            x0 = b / 2
            pts = [(-x0, 0), (x0, 0), (x0, t), (s / 2, t), (s / 2, h - t), (x0, h - t), (x0, h), (-x0, h),
                   (-x0, h - t), (-s / 2, h - t), (-s / 2, t), (-x0, t)]
            inner = [(s / 2, t), (s / 2, h - t), (-s / 2, h - t), (-s / 2, t)]
            rmax = min((b - s) / 2, (h - 2 * t) / 2) - 0.01
        else:
            pts = [(0, 0), (b, 0), (b, t), (s, t), (s, h - t), (b, h - t), (b, h), (0, h)]
            inner = [(s, t), (s, h - t)]
            rmax = min(b - s, (h - 2 * t) / 2) - 0.01
        try:
            w = cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in pts], close=True)
            vs = [vx for vx in w.Vertices() if any(abs(vx.X - x) < 1e-6 and abs(vx.Y - y) < 1e-6 for x, y in inner)]
            w = w.fillet2D(min(r, rmax), vs)
            return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, length))
        except Exception:
            pass
    return section_wire_wp(ftype, v).extrude(length).val()


def _frame_for_dir(dname):
    d = {"-Z": (0, 0, -1), "+Z": (0, 0, 1), "-X": (-1, 0, 0),
         "+X": (1, 0, 0), "-Y": (0, -1, 0), "+Y": (0, 1, 0)}[dname]
    if dname in ("-Z", "+Z"):
        xd = (1, 0, 0)
    elif dname in ("-X", "+X"):
        xd = (0, 1, 0)
    else:
        xd = (1, 0, 0)
    return cq.Vector(*d), cq.Vector(*xd)


def _place(shape, origin, zdir, xdir):
    pl = cq.Plane(origin=origin, xDir=xdir, normal=zdir)
    return shape.transformShape(pl.rG)


class Builder:
    def __init__(self, doc):
        self.doc = doc

    def rebuild(self, upto=None):
        env, values, perr = self.doc.eval_params()
        result = None
        errors = {}
        self.bodies = []
        self.env = env
        self.sketches = {}
        self.sketch_dof = {}
        self._reg_cache = {}
        self.sheet_info = {}
        self.workplanes = {}       # name -> (plane dict, display size)
        used = set()
        used_reg = {}          # sketch -> set of region numbers (None = all)
        for f in self.doc.features:
            if f.get("suppressed"):
                continue
            if f["type"] in ("Extrusion", "Drehung"):
                sel = self.parse_prof(f["p"].get("prof", ""))
                cur = used_reg.setdefault(f["p"].get("sk"), set())
                if cur is not None:
                    used_reg[f["p"].get("sk")] = None if not sel else cur | set(sel)
            if f["type"] in ("Sweeping", "Gestell", "Blechteil"):
                used.add(f["p"].get("sk"))
            if f["type"] == "Sweeping":
                used.add(f["p"].get("path"))
            if f["type"] == "Erhebung":
                used.update(x.strip() for x in str(f["p"].get("skl", "")).split(";"))
        self.visible_sketches = []
        for idx, f in enumerate(self.doc.features):
            if upto is not None and idx >= upto:
                break
            if f.get("suppressed"):
                continue
            try:
                v = self._values(f, env)
                if f["type"] == "Arbeitsebene":
                    self._workplane(f, v)
                    continue
                if f["type"] == "Skizze":
                    self._sketch(f, v, env, idx)
                    vis = f["name"] not in used
                    if vis and f["name"] in used_reg:
                        ur = used_reg[f["name"]]
                        # consumed (hidden) like Inventor, unless profiles are left for later
                        vis = ur is not None and len(ur) < len(self.regions(f["name"]))
                    if vis or str(f["p"].get("share", "0")) == "1":
                        self.visible_sketches.append(f["sketch"])
                    continue
                self._apply(f, v, idx)
            except Exception as e:
                errors[idx] = str(e) or e.__class__.__name__
        return self.result(), errors, perr

    def result(self):
        bs = [b["shape"] for b in self.bodies]
        if not bs:
            return None
        return bs[0] if len(bs) == 1 else cq.Compound.makeCompound(bs)

    def plane_of(self, name, f=None):
        """XY / XZ / YZ, Flaeche (stored plane of feature f) or the name of a work plane"""
        if name in ("XY", "XZ", "YZ"):
            return SKM.plane_for(name, 0.0)
        if name == "Flaeche" and f is not None and f.get("plane"):
            return f["plane"]
        if name in self.workplanes:
            return self.workplanes[name][0]
        raise ModelError("Ebene '%s' nicht gefunden" % name)

    def _workplane(self, f, v):
        base = self.plane_of(v["base"] or "XY", f)
        mode = v["mode"]
        if mode == "Winkel":
            pl = SKM.plane_rotate(base, "x" if "X" in v["axis"] else "y", v["ang"])
            pl = SKM.plane_offset(pl, v["off"])
        elif mode == "Mittelebene":
            pl = SKM.plane_mid(base, self.plane_of(v["base2"] or "XZ", f))
        else:
            pl = SKM.plane_offset(base, v["off"])
        self.workplanes[f["name"]] = (pl, v.get("size") or 0.0, not f.get("hide"))

    def _sketch(self, f, v, env, idx):
        sk = f["sketch"]
        if v["src"] == "Arbeitsebene":
            sk["plane"] = SKM.plane_offset(self.plane_of(v.get("wp") or "XY", f), v["off"])
        elif v["src"] != "Flaeche":
            sk["plane"] = SKM.plane_for(v["src"], v["off"])
        ok, dof = SKM.solve_sketch(sk, env, evaluate)
        self.sketch_dof[idx] = dof
        if not ok:
            raise ModelError("Skizze nicht loesbar (widerspruechliche Abhaengigkeiten)")
        try:
            faces = SKM.profile_faces(sk)
        except SKM.SketchError as e:
            faces = e
        self.sketches[f["name"]] = (faces, sk)

    def regions(self, name):
        """Profiles (closed regions) of a built sketch -> [(face, depth)], cached."""
        cache = self.__dict__.setdefault("_reg_cache", {})
        if name not in cache:
            if name not in self.sketches:
                return []
            try:
                cache[name] = SKM.profile_regions(self.sketches[name][1])
            except Exception:
                cache[name] = []
        return cache[name]

    @staticmethod
    def parse_prof(txt):
        out = []
        for t in str(txt or "").replace(",", ";").split(";"):
            t = t.strip()
            if t.isdigit() and int(t) > 0:
                out.append(int(t))
        return out

    def _profile_faces(self, name, prof):
        """Faces chosen in the feature (Inventor: Profil waehlen); empty = all outer regions."""
        faces, sk = self._sketch_faces(name)
        sel = self.parse_prof(prof)
        if not sel:
            return faces, sk
        reg = self.regions(name)
        chosen = [reg[i - 1][0] for i in sel if 0 < i <= len(reg)]
        if not chosen:
            raise ModelError("gewaehlte Profile gibt es in der Skizze nicht mehr - Profil neu waehlen")
        return SKM.merge_faces(chosen), sk

    def _sketch_faces(self, name):
        if name not in self.sketches:
            raise ModelError("Skizze '%s' nicht gefunden" % name)
        faces, sk = self.sketches[name]
        if isinstance(faces, Exception):
            raise ModelError(str(faces))
        return faces, sk

    def _values(self, f, env):
        spec = FEATURE_TYPES[f["type"]]
        v = {}
        for item in spec["params"]:
            key, kind = item[0], item[2]
            raw = f["p"].get(key, item[3])
            if kind == "expr":
                v[key] = evaluate(raw, env)
            elif kind == "bool":
                v[key] = str(raw) in ("1", "True", "true", "ja")
            elif kind in ("sketchref", "featref", "prof", "regions", "flanges", "planeref"):
                v[key] = str(raw)
            else:
                v[key] = raw
        v["_env"] = env
        return v

    def make_solid(self, f, v, result):
        t = f["type"]
        if t == "Extrusion":
            faces, sk = self._profile_faces(v["sk"], v.get("prof", ""))
            n = cq.Vector(*sk["plane"]["n"]).normalized()
            D = v["D"]
            op = f.get("op", "Vereinigen")
            if v["thru"] and op == "Abziehen":
                D = self._through_len(result, cq.Vector(*sk["plane"]["o"]))
                mode = "Symmetrisch"
            else:
                mode = v["dir"]
            if D <= 0:
                raise ModelError("Abstand muss > 0 sein")
            sols = []
            for fc in faces:
                if mode == "Normal":
                    sols.append(cq.Solid.extrudeLinear(fc, n * D))
                elif mode == "Umgekehrt":
                    sols.append(cq.Solid.extrudeLinear(fc, n * -D))
                else:
                    sols.append(cq.Solid.extrudeLinear(fc.translate(n * (-D / 2)), n * D))
            out = sols[0]
            for s2 in sols[1:]:
                out = out.fuse(s2)
            return out
        if t == "Drehung":
            faces, sk = self._profile_faces(v["sk"], v.get("prof", ""))
            a, b = SKM.sketch_axis(sk, v["axis"])
            sols = [cq.Solid.revolve(fc, v["ang"], a, b) for fc in faces]
            out = sols[0]
            for s2 in sols[1:]:
                out = out.fuse(s2)
            return out
        if t == "Blechteil":
            if v["sk"] not in self.sketches:
                raise ModelError("Skizze '%s' nicht gefunden" % v["sk"])
            try:
                sol, info = SH.build(self.sketches[v["sk"]][1], v["t"], v["r"], v["k"], SH.parse_flanges(v["fl"]))
            except SH.SheetError as e:
                raise ModelError(str(e))
            except Exception as e:
                raise ModelError("Blechteil nicht möglich (%s) - Laschenhöhe, Radius und Kontur prüfen" % e)
            self.__dict__.setdefault("sheet_info", {})[f["name"]] = info
            return sol
        if t == "Sweeping":
            faces, sk = self._sketch_faces(v["sk"])
            if v["path"] not in self.sketches:
                raise ModelError("Pfad-Skizze '%s' nicht gefunden" % v["path"])
            if v["path"] == v["sk"]:
                raise ModelError("Profil und Pfad muessen verschiedene Skizzen sein")
            try:
                path = SKM.path_wires(self.sketches[v["path"]][1])[0]
            except SKM.SketchError as e:
                raise ModelError(str(e))
            mode = {"Gehrung": "right", "Gerundet": "round", "Verformt": "transformed"}[v["trans"]]
            sols = []
            for fc in faces:
                sw = cq.Solid.sweep(fc.outerWire(), fc.innerWires(), path, True, False, None, mode)
                if not sw.isValid() or sw.Volume() <= 1e-6:
                    raise ModelError("Sweeping nicht moeglich - Profil muss am Pfadanfang quer zum Pfad liegen")
                sols.append(sw)
            out = sols[0]
            for s2 in sols[1:]:
                out = out.fuse(s2)
            return out
        if t == "Erhebung":
            names = [x.strip() for x in str(v["skl"]).split(";") if x.strip()]
            if len(names) < 2:
                raise ModelError("Erhebung braucht mindestens zwei Skizzen, z.B. Skizze 1; Skizze 2")
            wires = []
            for nm in names:
                faces, sk = self._sketch_faces(nm)
                big = max(faces, key=lambda fc: fc.Area())
                wires.append(big.outerWire())
            lo = cq.Solid.makeLoft(wires, bool(v["ruled"]))
            if not lo.isValid() or lo.Volume() <= 1e-6:
                raise ModelError("Erhebung nicht moeglich - Skizzen pruefen (gleiche Umlaufrichtung, nicht in einer Ebene)")
            return lo
        if t == "Import":
            data = f.get("brep")
            if not data:
                raise ModelError("keine Geometrie gespeichert")
            key = (len(data), hash(data))
            hit = _IMPORTED.get(key)                      # same stored body: no need to read it again on every rebuild
            if hit is None:
                hit = cq.Shape.importBrep(io.BytesIO(base64.b64decode(data)))
                if len(_IMPORTED) > 40:
                    _IMPORTED.clear()
                _IMPORTED[key] = hit
            return hit
        if t == "Quader":
            if min(v["L"], v["B"], v["H"]) <= 0:
                raise ModelError("Masse muessen > 0 sein")
            return cq.Solid.makeBox(v["L"], v["B"], v["H"], cq.Vector(v["x"], v["y"], v["z"]))
        if t == "Zylinder":
            s = cq.Solid.makeCylinder(v["D"] / 2, v["H"])
            return _orient(s, v["axis"], 0, v["x"], v["y"], v["z"])
        if FEATURE_TYPES[t].get("profile"):
            if v["L"] <= 0:
                raise ModelError("Laenge muss > 0 sein")
            s = profile_solid_local(t, v, v["L"])
            return _orient(s, v["axis"], v["rot"], v["x"], v["y"], v["z"])
        if t == "Skizze extrudieren":
            pts = parse_points(v["pts"], v["_env"])
            wp = cq.Workplane(v["plane"]).workplane(offset=v["off"])
            return wp.polyline(pts).close().extrude(v["H"], both=v["symm"]).val()
        if t == "Drehteil (Rotation)":
            pts = parse_points(v["pts"], v["_env"])
            if any(p[0] < -1e-9 for p in pts):
                raise ModelError("Radius r darf nicht negativ sein")
            s = (cq.Workplane("XZ").polyline(pts).close()
                 .revolve(v["ang"], (0, 0, 0), (0, 1, 0)).val())
            return s.translate(cq.Vector(v["x"], v["y"], v["z"]))
        if t == "Bohrung":
            return self._hole(v, result)
        if t == "Langloch":
            return self._slot(v, result)
        raise ModelError("unbekannter Typ")

    def _through_len(self, result, origin):
        if result is None:
            return 1000.0
        bb = result.BoundingBox()
        return 2.0 * (bb.DiagonalLength + (origin - bb.center).Length) + 10

    def _hole(self, v, result):
        D, T, Ds = v["D"], v["T"], v["Ds"]
        if D <= 0:
            raise ModelError("Durchmesser muss > 0 sein")
        nx, ny = max(1, int(round(v["nx"]))), max(1, int(round(v["ny"])))
        zd, xd = _frame_for_dir(v["dir"])
        origin = cq.Vector(v["x"], v["y"], v["z"])
        e = 0.05
        r = D / 2
        through = T <= 0
        length = self._through_len(result, origin) if through else T
        tools = []
        for i in range(nx):
            for j in range(ny):
                lx, ly = i * v["dx"], j * v["dy"]
                start = -length if through else -e
                h = (2 * length) if through else (T + e)
                cyl = cq.Solid.makeCylinder(r, h, cq.Vector(lx, ly, start))
                parts = [cyl]
                if not through:
                    hc = r / math.tan(math.radians(59.0))
                    parts.append(cq.Solid.makeCone(r, 0, hc, cq.Vector(lx, ly, T)))
                if Ds > D:
                    rs = Ds / 2
                    parts.append(cq.Solid.makeCone(rs + e, 0, rs + e, cq.Vector(lx, ly, -e)))
                    parts.append(cq.Solid.makeCylinder(rs + e, 5 * e + 1, cq.Vector(lx, ly, -1 - 5 * e)))
                tools.extend(parts)
        comp = tools[0]
        for t in tools[1:]:
            comp = comp.fuse(t)
        return _place(comp, origin, zd, xd)

    def _slot(self, v, result):
        W, Lg, T = v["W"], v["Lg"], v["T"]
        if W <= 0 or Lg < W:
            raise ModelError("Gesamtlaenge muss >= Breite sein")
        zd, xd = _frame_for_dir(v["dir"])
        origin = cq.Vector(v["x"], v["y"], v["z"])
        through = T <= 0
        length = self._through_len(result, origin) if through else T
        start = -length if through else -0.05
        h = 2 * length if through else T + 0.05
        sk = (cq.Workplane("XY").workplane(offset=start)
              .slot2D(Lg, W, v["ang"]).extrude(h).val())
        return _place(sk, origin, zd, xd)

    # ---- bodies
    def _boolean(self, s, op, f, idx):
        """Apply a tool solid to the body list."""
        if op == "Neuer Koerper" or (op == "Vereinigen" and not self.bodies):
            self.bodies.append({"shape": s, "name": f.get("_base", f["name"]), "idx": idx, "type": f["type"], "feat": f})
            return
        if not self.bodies:
            raise ModelError("kein Koerper vorhanden fuer '%s'" % op)
        if op == "Vereinigen":
            b = self.bodies[-1]
            b["shape"] = b["shape"].fuse(s).clean()
            b["mixed"] = True
            return
        sb = s.BoundingBox()
        keep = []
        for b in self.bodies:
            bb = b["shape"].BoundingBox()
            hit = not (bb.xmax < sb.xmin or bb.xmin > sb.xmax or bb.ymax < sb.ymin or bb.ymin > sb.ymax
                       or bb.zmax < sb.zmin or bb.zmin > sb.zmax)
            if op == "Abziehen":
                if hit:
                    b["shape"] = b["shape"].cut(s).clean()
            elif op == "Schnitt":
                b["shape"] = b["shape"].intersect(s).clean() if hit else None
            else:
                raise ModelError("unbekannte Operation")
            if b["shape"] is not None and b["shape"].Volume() > 1e-6:
                keep.append(b)
        if not keep:
            raise ModelError("%s würde alle Körper entfernen - Lage oder Größe prüfen" % op)
        self.bodies = keep

    def _targets(self, v):
        name = str(v.get("body", "")).strip()
        if not name:
            return list(self.bodies)
        bs = [b for b in self.bodies if b["name"] == name]
        if not bs:
            raise ModelError("Koerper '%s' nicht gefunden" % name)
        return bs

    def _picked_edges(self, v):
        """Map stored pick points to the nearest edges. Returns {body index: [edges]}."""
        pts = []
        for chunk in str(v.get("pts", "")).split(";"):
            parts = [x for x in re.split(r"[,\s]+", chunk.strip()) if x]
            if len(parts) == 3:
                pts.append(cq.Vector(*[float(x) for x in parts]))
        if not pts:
            raise ModelError("keine Kanten gewaehlt")
        out = {}
        for p in pts:
            vx = cq.Vertex.makeVertex(p.x, p.y, p.z)
            best = None
            for bi, b in enumerate(self.bodies):
                for e in b["shape"].Edges():
                    d = vx.distance(e)
                    if best is None or d < best[0]:
                        best = (d, bi, e)
            if best is not None:
                lst = out.setdefault(best[1], [])
                if not any(best[2].isSame(e) for e in lst):
                    lst.append(best[2])
        return out

    def _apply(self, f, v, idx):
        t = f["type"]
        spec = FEATURE_TYPES[t]
        if spec["solid"]:
            s = self.make_solid(f, v, self.result())
            self._boolean(s, spec.get("fixed_op", f.get("op", "Vereinigen")), f, idx)
            return
        if not self.bodies and t != "Gestell":
            raise ModelError("kein Koerper vorhanden")
        if t in ("Rundung", "Fase"):
            val = v["R"] if t == "Rundung" else v["C"]
            if val <= 0:
                raise ModelError("Wert muss > 0 sein")
            sel = EDGE_SEL.get(v["sel"])
            if sel == "custom":
                sel = v["csel"].strip() or None
            if sel == "picked":
                groups = self._picked_edges(v)
                jobs = [(self.bodies[bi], edges) for bi, edges in groups.items()]
            else:
                jobs = []
                for b in self._targets(v):
                    wp = cq.Workplane("XY").add(b["shape"])
                    try:
                        edges = (wp.edges(sel) if sel else wp.edges()).vals()
                    except Exception:
                        edges = []
                    if edges:
                        jobs.append((b, edges))
            done, last = 0, None
            for b, edges in jobs:
                try:
                    b["shape"] = b["shape"].fillet(val, edges) if t == "Rundung" else b["shape"].chamfer(val, None, edges)
                    done += 1
                except Exception as e:
                    last = e
            if not done:
                raise ModelError("%s nicht moeglich (Wert zu gross oder keine passende Kante)%s"
                                 % (t, "" if last is None else ""))
            return
        if t == "Wandung":
            if v["t"] <= 0:
                raise ModelError("Wandstaerke muss > 0 sein")
            sel = v["face"].split("(")[1].rstrip(")")
            for b in self._targets(v):
                faces = cq.Workplane("XY").add(b["shape"]).faces(sel).vals()
                v0 = b["shape"].Volume()
                try:
                    res = b["shape"].hollow(faces, -v["t"])
                except Exception:
                    res = None
                if res is None or not res.isValid() or res.Volume() >= v0 - 1e-6 or res.Volume() <= 1e-6:
                    raise ModelError("Wandung nicht möglich - Wandstärke zu groß für den Körper")
                b["shape"] = res
            return
        if t == "Muster":
            ref = None
            for j, rf in enumerate(self.doc.features[:idx]):
                if rf["name"] == v["ref"] and FEATURE_TYPES[rf["type"]]["solid"]:
                    ref = rf
            if ref is None:
                raise ModelError("Feature '%s' nicht gefunden (muss vor dem Muster stehen)" % v["ref"])
            n = int(round(v["n"]))
            if n < 2:
                raise ModelError("Anzahl muss >= 2 sein")
            rv = self._values(ref, self.env)
            tool = self.make_solid(ref, rv, self.result())
            op = FEATURE_TYPES[ref["type"]].get("fixed_op", ref.get("op", "Vereinigen"))
            for i in range(1, n):
                if v["art"] == "Linear":
                    c = tool.translate(cq.Vector(v["dx"] * i, v["dy"] * i, v["dz"] * i))
                else:
                    full = abs(abs(v["ang"]) - 360.0) < 1e-9
                    step = v["ang"] / (n if full else (n - 1))
                    a = cq.Vector(v["x"], v["y"], v["z"])
                    d = {"X": cq.Vector(1, 0, 0), "Y": cq.Vector(0, 1, 0), "Z": cq.Vector(0, 0, 1)}[v["axis"]]
                    c = tool.rotate(a, a + d, step * i)
                g = dict(ref)
                g["_base"] = ref["name"]
                self._boolean(c, op, g, idx)
            return
        if t == "Gestell":
            self._frame(f, v, idx)
            return
        if t == "Spiegeln":
            o = v["off"]
            base = {"XY": (0, 0, o), "XZ": (0, o, 0), "YZ": (o, 0, 0)}[v["plane"]]
            for b in self.bodies:
                b["shape"] = b["shape"].fuse(b["shape"].mirror(v["plane"], base)).clean()
                b["mixed"] = True
            return
        raise ModelError("unbekannter Typ")

    # ---- frame generator (Inventor: Gestell-Generator)
    def _frame(self, f, v, idx):
        if v["sk"] not in self.sketches:
            raise ModelError("Skelett-Skizze '%s' nicht gefunden" % v["sk"])
        try:
            lines, nrm = SKM.skeleton_lines(self.sketches[v["sk"]][1])
        except SKM.SketchError as e:
            raise ModelError(str(e))
        pt = v["ptype"]
        sizes = PROF.flat(pt)
        pv = sizes.get(v["size"])
        if pv is None:
            if not sizes:
                raise ModelError("keine Normprofile fuer %s" % pt)
            pv = list(sizes.values())[0]
        pv = {k: float(x) for k, x in pv.items()}
        pv.setdefault("r", 0.0)
        # section size / centre from a short piece
        probe = profile_solid_local(pt, dict(pv, L=1.0), 1.0)
        bb = probe.BoundingBox()
        cx, cy = (bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2
        maxdim = max(bb.xlen, bb.ylen)
        nrm = cq.Vector(nrm.x, nrm.y, nrm.z).normalized()
        key = lambda p: (round(p.x, 4), round(p.y, 4), round(p.z, 4))
        joints = {}
        for i, (a, b) in enumerate(lines):
            joints.setdefault(key(a), []).append((i, 0))
            joints.setdefault(key(b), []).append((i, 1))
        big = 20 * maxdim + 10 * max((b - a).Length for a, b in lines)
        members = []
        others = [bd.get("env", bd["shape"]) for bd in self.bodies] if v.get("trim") else []
        for i, (a, b) in enumerate(lines):
            d = (b - a).normalized()
            L = (b - a).Length
            ext = [0.0, 0.0]
            cuts = []
            for end, P in ((0, a), (1, b)):
                j = joints[key(P)]
                if v["ends"] != "Gehrung" or len(j) != 2:
                    continue
                (k, kend) = [x for x in j if x != (i, end)][0]
                ka, kb = lines[k]
                da = d * (1 if end == 0 else -1)            # away from the joint along this member
                db = (kb - ka).normalized() * (1 if kend == 0 else -1)
                c = max(-1.0, min(1.0, da.dot(db)))
                if c < -0.9999:
                    continue                                 # straight on: nothing to do
                th = math.acos(c)
                ext[end] = min(maxdim / max(math.tan(th / 2), 0.05) + maxdim, 50 * maxdim)
                nm = (da - db).normalized()
                cuts.append((P, nm))
            xd = nrm.cross(d)
            if xd.Length < 1e-9:
                xd = cq.Vector(1, 0, 0) if abs(d.x) < 0.9 else cq.Vector(0, 1, 0)
                xd = xd - d * xd.dot(d)

            def place(shape):
                shape = shape.translate(cq.Vector(-cx, -cy, -ext[0]))
                if v["rot"]:
                    shape = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), v["rot"])
                shape = shape.translate(cq.Vector(v["ox"], v["oy"], 0))
                shape = _place(shape, a, d, xd.normalized())
                for P, nm in cuts:
                    hx = cq.Vector(1, 0, 0) if abs(nm.x) < 0.9 else cq.Vector(0, 1, 0)
                    hx = (hx - nm * hx.dot(nm)).normalized()
                    box = cq.Solid.makeBox(2 * big, 2 * big, big, cq.Vector(-big, -big, -big))
                    shape = shape.cut(_place(box, P, nm, hx))
                return shape
            Ltot = L + ext[0] + ext[1]
            sol = place(profile_solid_local(pt, dict(pv, L=L), Ltot))
            env = place(cq.Solid.makeBox(bb.xlen, bb.ylen, Ltot, cq.Vector(bb.xmin, bb.ymin, 0)))
            if others:
                for o in others:
                    sol = sol.cut(o)
                    env = env.cut(o)
                parts = sol.Solids()
                if parts:
                    # keep the piece around the middle of the member
                    mid = a + d * (L / 2)
                    sol = min(parts, key=lambda q: (q.Center() - mid).Length)
                envs = env.Solids()
                if envs:
                    mid = a + d * (L / 2)
                    env = min(envs, key=lambda q: (q.Center() - mid).Length)
            vs = [vx.toTuple() for vx in sol.Vertices()]
            proj = [(cq.Vector(*q) - a).dot(d) for q in vs] or [0, L]
            cut_len = max(proj) - min(proj)
            members.append((sol, cut_len, env))
        for i, (sol, cl, env) in enumerate(members, 1):
            self.bodies.append({"shape": sol, "name": f["name"], "idx": idx, "type": pt, "feat": None,
                                "pv": dict(pv, L=round(cl, 1)), "frame": True, "env": env})

    # ---- parts list
    def bom(self):
        """Parts list of all bodies: identical parts are grouped."""
        rho = self.doc.material()["rho"] * 1e-6
        rows = {}
        order = []
        for b in self.bodies:
            sh = b["shape"]
            for sol in (sh.Solids() or [sh]):
                bb = sol.BoundingBox()
                dims = sorted([bb.xlen, bb.ylen, bb.zlen])
                mass = sol.Volume() * rho
                f = b.get("feat")
                length = dims[2]
                if b.get("pv") is not None and not b.get("mixed"):
                    pv = b["pv"]
                    descr = preset_name(b["type"], pv, self.doc.meta.get("werkstoff", "")) or profile_label(b["type"], pv)
                    length = pv["L"]
                elif f is not None and FEATURE_TYPES[b["type"]].get("profile") and not b.get("mixed"):
                    pv = self._values(f, self.env)
                    descr = preset_name(b["type"], pv, self.doc.meta.get("werkstoff", "")) or profile_label(b["type"], pv)
                    length = pv["L"]
                elif b["type"] == "Blechteil" and f is not None and f["name"] in getattr(self, "sheet_info", {}):
                    si = self.sheet_info[f["name"]]
                    descr = "Blech %s, Abw. %s x %s" % (_g(si["t"]), _g(si["size"][0]), _g(si["size"][1]))
                    length = max(si["size"])
                else:
                    descr = "Bl %s x %s" % (_g(dims[0]), _g(dims[1]))
                name = b["name"]
                key = (name, descr, round(length, 1), round(mass, 3))
                if key not in rows:
                    rows[key] = {"name": name, "descr": descr, "length": length, "mass": mass, "qty": 0}
                    order.append(key)
                rows[key]["qty"] += 1
        out = []
        for i, k in enumerate(order, 1):
            r = rows[k]
            r["pos"] = i
            out.append(r)
        return out


def _g(x):
    return ("%.1f" % x).rstrip("0").rstrip(".").replace(".", ",")


def profile_label(t, v):
    g = lambda k: _g(v[k])
    if t == "Rundrohr":
        return "Rohr %s x %s" % (g("D"), g("s"))
    if t == "Vierkantrohr":
        return "Vierkantrohr %s x %s x %s" % (g("B"), g("H"), g("s"))
    if t == "Winkelprofil L":
        return "L %s x %s x %s" % (g("a"), g("b"), g("s"))
    if t == "U-Profil":
        return "U %s x %s x %s" % (g("h"), g("b"), g("s"))
    if t == "I-Profil":
        return "I %s x %s x %s" % (g("h"), g("b"), g("s"))
    if t == "T-Profil":
        return "T %s x %s x %s" % (g("b"), g("h"), g("s"))
    if t == "Rundstahl":
        return "Rd %s" % g("D")
    if t == "Vierkantstahl":
        return "4kt %s" % g("a")
    return "Fl %s x %s" % (g("b"), g("s"))


# --------------------------------------------------------------------------
# Physik: Masseeigenschaften
# --------------------------------------------------------------------------
def mass_properties(shape, rho_g_cm3):
    """Return dict with volume, area, mass, center, inertia (kg*mm2).
    The geometry part is computed once per body (pacad_fast); another material only rescales it."""
    if shape is None:
        return None
    try:
        import pacad_fast as _F
        if _F.matrix(shape) is None:
            g = _F.memo(shape, "massprops", lambda s: _mass_properties(s, 1.0))
            k = rho_g_cm3
            out = dict(g)
            out["mass_kg"] = g["mass_kg"] * k
            out["weight_N"] = g["weight_N"] * k
            out["tensor"] = [[v * k for v in row] for row in g["tensor"]]
            out["principal"] = tuple(v * k for v in g["principal"])
            return out
    except Exception:
        pass
    return _mass_properties(shape, rho_g_cm3)


def _mass_properties(shape, rho_g_cm3):
    w = shape.wrapped
    vp = GProp_GProps()
    BRepGProp.VolumeProperties_s(w, vp)
    sp = GProp_GProps()
    BRepGProp.SurfaceProperties_s(w, sp)
    vol = vp.Mass()                       # mm3
    rho = rho_g_cm3 * 1e-6                # kg/mm3
    mass = vol * rho                      # kg
    c = vp.CentreOfMass()
    m = vp.MatrixOfInertia()              # mm5 about center (density 1)
    tensor = [[m.Value(i, j) * rho for j in (1, 2, 3)] for i in (1, 2, 3)]
    pp = vp.PrincipalProperties()
    I1, I2, I3 = pp.Moments()
    axes = []
    for ax in (pp.FirstAxisOfInertia(), pp.SecondAxisOfInertia(), pp.ThirdAxisOfInertia()):
        axes.append((ax.X(), ax.Y(), ax.Z()))
    bb = shape.BoundingBox()
    return {
        "volume_mm3": vol,
        "area_mm2": sp.Mass(),
        "mass_kg": mass,
        "weight_N": mass * 9.81,
        "center": (c.X(), c.Y(), c.Z()),
        "tensor": tensor,
        "principal": (I1 * rho, I2 * rho, I3 * rho),
        "principal_axes": axes,
        "bbox": (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax),
    }


# --------------------------------------------------------------------------
# Physik: Querschnittswerte und Traegerrechner
# --------------------------------------------------------------------------
def section_properties(ftype, v):
    """Cross-section values for profile features (local section plane x/y).
    Returns A [mm2], centroid, Ix, Iy [mm4] about centroid axes, Wx, Wy [mm3]."""
    slab = profile_solid_local(ftype, v, 1.0)
    # take bottom face (z=0) as section
    face = cq.Workplane("XY").add(slab).faces("<Z").val()
    p = GProp_GProps()
    BRepGProp.SurfaceProperties_s(face.wrapped, p)
    A = p.Mass()
    c = p.CentreOfMass()
    m = p.MatrixOfInertia()
    Ix = m.Value(1, 1)   # integral y^2 dA (bending about local x)
    Iy = m.Value(2, 2)   # integral x^2 dA (bending about local y)
    bb = face.BoundingBox()
    ey = max(bb.ymax - c.Y(), c.Y() - bb.ymin)
    ex = max(bb.xmax - c.X(), c.X() - bb.xmin)
    return {"A": A, "cx": c.X(), "cy": c.Y(), "Ix": Ix, "Iy": Iy,
            "Wx": Ix / ey if ey > 0 else 0.0, "Wy": Iy / ex if ex > 0 else 0.0,
            "ex": ex, "ey": ey, "w": bb.xmax - bb.xmin, "h": bb.ymax - bb.ymin}


PRESETS = PROF.PRESETS


def preset_name(ftype, v, material=""):
    """Name of the standard size matching the values (with tube kind prefix), or None."""
    n = _preset_name(ftype, v, material)
    if n and ftype in ("Rundrohr", "Vierkantrohr"):
        pre = "Rohr" if ftype == "Rundrohr" else "Vkt-Rohr"
        n = ("Alu " + pre + n[3:]) if n.startswith("Alu ") else (pre + " " + n)
    return n


def _preset_name(ftype, v, material=""):
    alu = str(material).startswith("Aluminium")
    items = sorted(PRESETS.get(ftype, {}).items(), key=lambda kv: kv[0].startswith("Aluminium") != alu)
    for series, sizes in items:
        for name, p in sizes.items():
            if all(abs(float(val) - float(v.get(k, 1e99))) < 1e-6 for k, val in p.items() if k != "r"):
                return name
    return None


def beam_curves(L, E, I, support, F_N, q_Nmm, n=101):
    """Moment [Nmm] and deflection [mm] along the beam (superposition)."""
    xs, Ms, ws = [], [], []
    for i in range(n):
        x = L * i / (n - 1)
        if support.startswith("Einfeld"):
            xa = x if x <= L / 2 else L - x
            M = F_N * xa / 2.0 + q_Nmm * x * (L - x) / 2.0
            w = (F_N * xa * (3 * L * L - 4 * xa * xa) / (48 * E * I)
                 + q_Nmm * x * (L ** 3 - 2 * L * x * x + x ** 3) / (24 * E * I))
        else:
            M = F_N * (L - x) + q_Nmm * (L - x) ** 2 / 2.0
            w = (F_N * x * x * (3 * L - x) / (6 * E * I)
                 + q_Nmm * x * x * (6 * L * L - 4 * L * x + x * x) / (24 * E * I))
        xs.append(x)
        Ms.append(M)
        ws.append(w)
    return xs, Ms, ws


SUPPORTS = ["Einfeldtraeger (beidseitig gelenkig)", "Kragtraeger (einseitig eingespannt)"]


def beam_check(sec, L, mat, support, F_N, q_Nmm, bend_axis, self_weight=True,
               gamma_m=1.0, f_limit_div=300.0):
    """Simple beam check. bend_axis 'x' -> Ix/Wx, 'y' -> Iy/Wy.
    F_N: point load [N] (mid span or free end), q_Nmm: line load [N/mm]."""
    I = sec["Ix"] if bend_axis == "x" else sec["Iy"]
    W = sec["Wx"] if bend_axis == "x" else sec["Wy"]
    E, fy = mat["E"], mat["fy"]
    g = sec["A"] * mat["rho"] * 1e-6 * 9.81 if self_weight else 0.0   # N/mm
    q = q_Nmm + g
    if support.startswith("Einfeld"):
        M = F_N * L / 4.0 + q * L * L / 8.0
        V = F_N / 2.0 + q * L / 2.0
        f = F_N * L ** 3 / (48 * E * I) + 5 * q * L ** 4 / (384 * E * I)
        R = (V, V)
        limit = L / f_limit_div
    else:
        M = F_N * L + q * L * L / 2.0
        V = F_N + q * L
        f = F_N * L ** 3 / (3 * E * I) + q * L ** 4 / (8 * E * I)
        R = (V, 0.0)
        limit = 2 * L / f_limit_div
    sigma = M / W if W > 0 else float("inf")
    tau = V / sec["A"] if sec["A"] > 0 else 0.0
    sigma_rd = fy / gamma_m
    return {
        "I": I, "W": W, "g_Nmm": g, "q_total": q, "M_Nmm": M, "V_N": V,
        "sigma": sigma, "tau_mean": tau, "sigma_rd": sigma_rd,
        "util_sigma": sigma / sigma_rd if sigma_rd > 0 else float("inf"),
        "f_mm": f, "f_limit": limit,
        "util_f": f / limit if limit > 0 else float("inf"),
        "reactions": R,
    }


def rename_param(doc, old, new):
    """Rename a parameter in every expression of the document."""
    if not old or old == new:
        return
    rx = re.compile(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(old))
    for p in doc.params:
        p["expr"] = rx.sub(new, str(p["expr"]))
    for f in doc.features:
        spec = FEATURE_TYPES.get(f["type"], {"params": []})
        for item in spec["params"]:
            if item[2] in ("expr", "text") and item[0] in f["p"] and item[0] not in ("csel", "file", "body"):
                f["p"][item[0]] = rx.sub(new, str(f["p"][item[0]]))
        if f["type"] == "Skizze":
            for c in f["sketch"]["cons"]:
                if c.get("val"):
                    c["val"] = rx.sub(new, str(c["val"]))


# --------------------------------------------------------------------------
# Farben: Koerper, einzelne Flaechen und Kanten (meta["farben"])
#   {"koerper": "#rrggbb", "flaechen": [{"k": [x, y, z, area], "c": "#rrggbb"}],
#    "kanten": [{"k": [x, y, z, length], "c": "#rrggbb"}]}
# A face / edge is recognised by its centre and size, so the colour stays
# as long as that face itself is not changed by a later feature.
# --------------------------------------------------------------------------
def hex_rgb(h):
    h = str(h or "").lstrip("#")
    if len(h) != 6:
        return None
    try:
        return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    except ValueError:
        return None


def face_key(face):
    c = face.Center()
    return [round(c.x, 3), round(c.y, 3), round(c.z, 3), round(face.Area(), 3)]


def edge_key(edge):
    c = edge.Center()
    return [round(c.x, 3), round(c.y, 3), round(c.z, 3), round(edge.Length(), 3)]


def same_key(a, b):
    tol = 0.02
    return (abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol and abs(a[2] - b[2]) < tol
            and abs(a[3] - b[3]) <= max(tol, 1e-4 * abs(b[3])))


def has_colors(meta):
    f = (meta or {}).get("farben") or {}
    return bool(f.get("koerper") or f.get("flaechen") or f.get("kanten"))


def color_map(shape, meta):
    """-> {"body": rgb or None, "faces": {index in shape.Faces(): rgb}, "edges": {index in shape.Edges(): rgb}} or None"""
    f = (meta or {}).get("farben") or {}
    if shape is None or not has_colors(meta):
        return None
    out = {"body": hex_rgb(f.get("koerper")), "faces": {}, "edges": {}}

    def keys_of(s, getter_name, keyfn):
        res = []
        for el in getattr(s, getter_name)():
            try:
                res.append(keyfn(el))
            except Exception:
                res.append(None)
        return res
    for kind, gname, keyfn, dst in (("flaechen", "Faces", face_key, out["faces"]),
                                    ("kanten", "Edges", edge_key, out["edges"])):
        want = [(e["k"], hex_rgb(e.get("c"))) for e in f.get(kind) or [] if e.get("k") and hex_rgb(e.get("c"))]
        if not want:
            continue
        try:
            import pacad_fast as _F
            if _F.matrix(shape) is not None:
                raise ValueError
            keys = _F.memo(shape, "keys_" + gname, lambda s: keys_of(s, gname, keyfn))    # once per body
        except Exception:
            keys = keys_of(shape, gname, keyfn)
        for i, k in enumerate(keys):
            if k is None:
                continue
            for wk, rgb in want:
                if same_key(k, wk):
                    dst[i] = rgb
                    break
    return out


def set_color(meta, kind, keys, hexcol):
    """kind 'koerper' | 'flaechen' | 'kanten'; hexcol None/'' removes the colour"""
    f = meta.setdefault("farben", {})
    if kind == "koerper":
        if hexcol:
            f["koerper"] = hexcol
        else:
            f.pop("koerper", None)
        return
    lst = [e for e in f.get(kind) or [] if not any(same_key(e["k"], k) for k in keys)]
    if hexcol:
        lst += [{"k": list(k), "c": hexcol} for k in keys]
    f[kind] = lst


def color_of(meta, kind, key):
    for e in ((meta or {}).get("farben") or {}).get(kind) or []:
        if same_key(e["k"], key):
            return e.get("c")
    return None


_IMPORTED = {}


def shape_to_b64(shape):
    bio = io.BytesIO()
    shape.exportBrep(bio)
    return base64.b64encode(bio.getvalue()).decode("ascii")


def example_document():
    """Example: Wandkonsole aus Flachstahl und Winkel mit Bohrungen."""
    doc = Document()
    doc.params = [
        {"name": "B", "expr": "120", "comment": "Konsolenbreite"},
        {"name": "A", "expr": "200", "comment": "Ausladung"},
        {"name": "t", "expr": "8", "comment": "Blechdicke"},
        {"name": "D_bohr", "expr": "11", "comment": "Bohrung M10"},
    ]
    f1 = Document.new_feature("Quader", "Wandplatte")
    f1["p"].update({"L": "B", "B": "t", "H": "160"})
    f2 = Document.new_feature("Quader", "Auflage")
    f2["op"] = "Neuer Koerper"
    f2["p"].update({"L": "B", "B": "A", "H": "t", "y": "0", "z": "160-t"})
    f3 = Document.new_feature("Skizze extrudieren", "Steg")
    f3["op"] = "Neuer Koerper"
    f3["p"].update({"plane": "YZ", "off": "B/2-t/2",
                    "pts": "t,40; t,160-t; A-10,160-t", "H": "t"})
    f4 = Document.new_feature("Bohrung", "Wandbohrungen")
    f4["p"].update({"D": "D_bohr", "dir": "+Y", "x": "25", "y": "-1", "z": "110",
                    "nx": "2", "dx": "B-50", "ny": "2", "dy": "80"})
    f5 = Document.new_feature("Langloch", "Langloecher Auflage")
    f5["p"].update({"W": "D_bohr", "Lg": "30", "ang": "90", "dir": "-Z",
                    "x": "30", "y": "A-40", "z": "160"})
    f6 = Document.new_feature("Langloch", "Langloch 2")
    f6["p"].update({"W": "D_bohr", "Lg": "30", "ang": "90", "dir": "-Z",
                    "x": "B-30", "y": "A-40", "z": "160"})
    f7 = Document.new_feature("Rundung", "Ecken Auflage")
    f7["p"].update({"R": "10", "sel": "Eigener Selektor", "csel": "|Z and >Y", "body": "Auflage"})
    doc.features = [f1, f2, f3, f4, f5, f6, f7]
    doc.meta.update({"benennung": "Wandkonsole", "zeichnungsnr": "PC-0001"})
    return doc
