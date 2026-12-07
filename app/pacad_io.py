# ==========================================================================
# PA CAD - pacad_io.py
# Version : 5.3.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Import / Export / Konverter fuer 3D (STEP, IGES, STL, BREP, 3MF,
#           AMF, VRML) und 2D (DWG eingebaut (LibreDWG), DXF, PDF, SVG, PNG)
# ==========================================================================
import os
import math
import struct
import sys
import glob
import shutil

import cadquery as cq

VERSION = "5.3.0"

IN_3D = {".step": "STEP", ".stp": "STEP", ".iges": "IGES", ".igs": "IGES",
         ".stl": "STL", ".brep": "BREP", ".brp": "BREP", ".ipt": "Inventor"}
OUT_3D = {".step": "STEP", ".stp": "STEP", ".iges": "IGES", ".igs": "IGES",
          ".stl": "STL", ".brep": "BREP", ".3mf": "3MF", ".amf": "AMF", ".wrl": "VRML"}
IN_2D = {".dxf": "DXF", ".dwg": "DWG"}
# v7.4.5: formats of other programs
IN_3D.update({".3ds": "3D Studio", ".obj": "Wavefront OBJ", ".skp": "SketchUp", ".gsm": "ArchiCAD-Objekt"})
IN_2D.update({".rlf": "CAD4U-Zeichnung", ".blk": "CAD4U-Block", ".snp": "CAD4U-Fangpunkte", ".lsy": "CAD4U-Liniensymbol"})
MESH_EXT = (".3ds", ".obj", ".skp", ".gsm")
IN_IMG = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".bmp": "BMP", ".gif": "GIF", ".tif": "TIFF", ".tiff": "TIFF", ".webp": "WebP"}
IN_PDF = {".pdf": "PDF"}
# v7.6.0: plans of PA Schematic (drawn by PA Schematic itself, then read in single elements)
IN_SCHEM = {".paschem": "PA Schematic", ".s07": "Stardraw Design 7", ".s01": "Stardraw 2007", ".s05": "Stardraw", ".sdp": "Stardraw Professional",
            ".qsys": "Q-SYS Designer"}
NEVER_OPEN = (".exe", ".dll", ".msi", ".com", ".scr", ".bat", ".cmd", ".ps1", ".vbs", ".lnk", ".cpl", ".ocx", ".jar", ".reg")
MESH_UNITS = [("mm", 1.0), ("cm", 10.0), ("dm", 100.0), ("m", 1000.0), ("Zoll", 25.4), ("Fuß", 304.8)]
FREMD_SCALE = {}            # path -> mm per file unit (set by the window before reading)
_MESH_CACHE = {}
OUT_2D = {".dwg": "DWG", ".dxf": "DXF", ".pdf": "PDF", ".svg": "SVG", ".png": "PNG"}
NOT_POSSIBLE = {
    ".sldprt": "SolidWorks-Bauteil", ".sldasm": "SolidWorks-Baugruppe",
    ".catpart": "CATIA-Bauteil", ".prt": "NX/Creo-Bauteil", ".f3d": "Fusion-Datei",
}
DWG_VERSIONS = ["R2018", "R2013", "R2010", "R2007", "R2004", "R2000"]

FILTER_3D_IN = "3D-Modelle (*.step *.stp *.iges *.igs *.stl *.brep *.brp *.ipt *.3ds *.obj *.skp *.gsm)"
FILTER_INVENTOR = "Autodesk Inventor (*.ipt *.iam *.idw *.ipn)"
FILTER_ALL_IN = ("Alle unterstützten (*.pacad *.pacadasm *.ipt *.iam *.idw *.ipn *.step *.stp *.iges *.igs *.stl *.brep *.brp "
                 "*.3ds *.obj *.skp *.gsm *.dxf *.dwg *.rlf *.blk *.snp *.lsy *.paschem *.s07 *.s01 *.s05 *.sdp *.qsys *.json *.pdf *.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff *.pacadplan *.pacadzng);;"
                 "PA CAD Bauteil (*.pacad);;PA CAD Baugruppe (*.pacadasm);;PA CAD Zeichnung (*.pacadzng);;" + FILTER_INVENTOR + ";;" + FILTER_3D_IN +
                 ";;2D-Zeichnungen (*.dxf *.dwg);;CAD4U / CAMOD (*.rlf *.blk *.snp *.lsy);;SketchUp und ArchiCAD (*.skp *.gsm);;"
                 "3D-Netze (*.3ds *.obj *.stl);;PA Schematic, EasySchematic, Stardraw, Q-SYS (*.paschem *.json *.s07 *.s01 *.s05 *.sdp *.qsys);;Bilder und PDF (*.pdf *.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff)")


class IOError2(Exception):
    pass


def ext_of(path):
    return os.path.splitext(path)[1].lower()


def check_supported(path):
    e = ext_of(path)
    if e in NOT_POSSIBLE:
        raise IOError2(
            "%s (%s) ist ein geschlossenes Herstellerformat und kann nur vom Hersteller-"
            "programm gelesen werden.\n\nBitte dort als STEP (*.step) speichern - das "
            "öffnet PA CAD einwandfrei." % (NOT_POSSIBLE[e], e))


# --------------------------------------------------------------------------
# ODA File Converter (DWG)
# --------------------------------------------------------------------------
def find_oda(custom=None):
    cands = []
    if custom:
        cands.append(custom)
    for base in (os.environ.get("ProgramFiles", r"C:\Program Files"),
                 os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")):
        cands += sorted(glob.glob(os.path.join(base, "ODA", "ODAFileConverter*", "ODAFileConverter.exe")),
                        reverse=True)
    w = shutil.which("ODAFileConverter")
    if w:
        cands.append(w)
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def setup_oda(custom=None):
    import ezdxf
    path = find_oda(custom)
    if not path:
        raise IOError2(
            "Für DWG wird der kostenlose 'ODA File Converter' benötigt.\n\n"
            "1. https://www.opendesign.com/guestfiles/oda_file_converter öffnen\n"
            "2. Windows-Version herunterladen und installieren\n"
            "3. Vorgang in PA CAD wiederholen (wird automatisch gefunden)\n\n"
            "Bis dahin: als DXF speichern - DXF öffnet jedes CAD-Programm.")
    try:
        ezdxf.options.set("odafc-addon", "win_exec_path", path)
        ezdxf.options.set("odafc-addon", "unix_exec_path", path)
    except Exception:
        pass
    from ezdxf.addons import odafc
    try:
        odafc.win_exec_path = path
        odafc.unix_exec_path = path
    except Exception:
        pass
    return odafc


# --------------------------------------------------------------------------
# Built-in DWG engine (LibreDWG dwg2dxf / dxf2dwg, GPLv3, shipped in folder "dwg")
# - no extra program has to be installed. ODA File Converter is used only if it
#   is installed anyway (it can write newer DWG versions).
# --------------------------------------------------------------------------
_EXE = ".exe" if os.name == "nt" else ""


def dwg_dirs():
    here = os.path.dirname(os.path.abspath(__file__))
    out = [os.path.join(here, "dwg")]
    sp = os.environ.get("PA_CAD_STARTER_PFAD", "")
    if sp:
        out += [os.path.join(os.path.dirname(sp), "dwg"), os.path.join(os.path.dirname(sp), "_internal", "programm", "dwg")]
    mp = getattr(sys, "_MEIPASS", None)
    if mp:
        out.append(os.path.join(mp, "programm", "dwg"))
    out.append(os.path.join(os.path.dirname(sys.executable), "dwg"))
    # other installed versions (updates without the engine use the one already there)
    prog = os.path.dirname(here)
    out += sorted(glob.glob(os.path.join(prog, "v*", "dwg")), reverse=True)
    docs = os.path.join(os.environ.get("PA_CAD_DATEN") or os.path.join(os.path.expanduser("~"), "Documents", "PA SchemaCAD"),
                        "Programm")
    out += [os.path.join(docs, "dwg")] + sorted(glob.glob(os.path.join(docs, "v*", "dwg")), reverse=True)
    return out


def find_libredwg():
    """Folder with dwg2dxf + dxf2dwg or None."""
    for d in dwg_dirs():
        if os.path.isfile(os.path.join(d, "dwg2dxf" + _EXE)) and os.path.isfile(os.path.join(d, "dxf2dwg" + _EXE)):
            return d
    a, b = shutil.which("dwg2dxf"), shutil.which("dxf2dwg")
    if a and b:
        return os.path.dirname(a)
    return None


def dwg_engine(oda=None):
    """Text for the settings dialog: which DWG engine is used."""
    if find_oda(oda):
        return "ODA File Converter (DWG bis 2018)"
    if find_libredwg():
        return "eingebaut (DWG 2000, öffnet in jedem AutoCAD)"
    return "nicht gefunden"


def _run(args, timeout=None):
    """Run a converter. v5.9.1 (found on Windows): a converter that crashes on a difficult file must not
    wait for a hidden Windows error box, and the wait is limited by the size of the file - then the next
    reading route takes over instead of the program standing still for minutes."""
    import subprocess
    kw = {}
    if timeout is None:
        size = max([os.path.getsize(a) for a in args[1:] if isinstance(a, str) and os.path.isfile(a)] or [0])
        timeout = 25 + size / 1e6 * 20        # 25 s + 20 s per MB
    if os.name == "nt":
        kw["creationflags"] = 0x08000000      # CREATE_NO_WINDOW
        try:
            import ctypes
            ctypes.windll.kernel32.SetErrorMode(0x8003)      # no crash / missing-file boxes, inherited by the child
        except Exception:
            pass
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout, **kw)
    except subprocess.TimeoutExpired:
        return 1, "Zeit abgelaufen (%d s)" % timeout
    return r.returncode, (r.stdout or b"").decode("utf-8", "replace") + (r.stderr or b"").decode("utf-8", "replace")


def _tmpdir():
    import tempfile
    return tempfile.mkdtemp(prefix="pacad_dwg_")


def repair_dxf(src, dst):
    """A text DXF is a list of pairs: group code line, value line. Some converters write texts with a line
    break inside the value - then a value line stands where a group code belongs. Glue such lines back
    to the value before (as paragraph break) so the file can be read. Returns the number of repairs."""
    with open(src, "rb") as f:
        lines = f.read().decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out, n, i = [], 0, 0
    while i < len(lines):
        code = lines[i].strip()
        ok = code.lstrip("-").isdigit()
        if ok and i + 1 < len(lines):
            out.append(lines[i])
            out.append(lines[i + 1])
            i += 2
        elif ok:
            i += 1
        else:
            if out and (lines[i].strip() or i + 1 < len(lines)):
                out[-1] = out[-1] + "\\P" + lines[i]
                n += 1
            i += 1
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    return n


def _read_dxf_robust(path):
    """ezdxf document from a DXF that may be slightly broken (recover mode, then repaired copy)"""
    import ezdxf
    from ezdxf import recover
    err = None
    for fn in (lambda p: recover.readfile(p)[0], ezdxf.readfile):
        try:
            return fn(path)
        except Exception as e:
            err = e
    fix = path + ".fix.dxf"
    try:
        if repair_dxf(path, fix):
            for fn in (lambda p: recover.readfile(p)[0], ezdxf.readfile):
                try:
                    return fn(fix)
                except Exception as e:
                    err = e
    finally:
        try:
            os.remove(fix)
        except OSError:
            pass
    raise IOError2("Die Zeichnung ließ sich nicht lesen (%s).\n%s" % (os.path.basename(path), str(err)[:300]))


# ---- v5.9.2: large DWG files (2004 - 2018 container) ------------------------------------------
# The DWG converter miscounts the two directory sections of the file (page map, section map) once they are
# larger than 32 kB - that is the case for big drawings (from about 100 MB). Found with a 146 MB Inventor
# drawing. The directory is unpacked here and stored again in the plain form the converter reads correctly.
def _lz2004(src, out_size):
    """decompression of a DWG 2004 section"""
    i = 0
    dst = bytearray()

    def lit_len(op):
        nonlocal i
        n = op & 0x0F
        if n == 0:
            while src[i] == 0:
                n += 0xFF
                i += 1
            n += 0x0F + src[i]
            i += 1
        return n + 3
    op = src[i]
    i += 1
    if op & 0xF0 == 0:
        ll = lit_len(op)
        dst += src[i:i + ll]
        i += ll
        op = src[i]
        i += 1
    while i <= len(src) and len(dst) < out_size:
        if op == 0x11:
            break
        if op < 0x10 or op >= 0x40:
            comp = (op >> 4) - 1
            b2 = src[i]
            i += 1
            off = (((op >> 2) & 3) | (b2 << 2)) + 1
        elif op < 0x20:
            comp = op & 7
            if comp == 0:
                while src[i] == 0:
                    comp += 0xFF
                    i += 1
                comp += 7 + src[i]
                i += 1
            comp += 2
            b1, b2 = src[i], src[i + 1]
            i += 2
            off = (((op & 8) << 11) | (b1 >> 2) | (b2 << 6)) + 0x4000
            op = b1
        else:
            comp = op & 0x1F
            if comp == 0:
                while src[i] == 0:
                    comp += 0xFF
                    i += 1
                comp += 0x1F + src[i]
                i += 1
            comp += 2
            b1, b2 = src[i], src[i + 1]
            i += 2
            off = ((b1 >> 2) | (b2 << 6)) + 1
            op = b1
        litc = op & 3
        pos = len(dst) - off
        for k in range(comp):
            dst.append(dst[pos + k] if 0 <= pos + k < len(dst) else 0)
        if litc == 0:
            op = src[i]
            i += 1
            if op & 0xF0 == 0:
                ll = lit_len(op)
                dst += src[i:i + ll]
                i += ll
                op = src[i]
                i += 1
        else:
            dst += src[i:i + litc]
            i += litc
            op = src[i]
            i += 1
    return bytes(dst[:out_size])


def _lz_plain(d):
    """the same data as one literal run - valid for every reader"""
    n = len(d) - 3 - 0x0F
    k, last = divmod(n, 255)
    if last == 0:
        k -= 1
        last = 255
    return bytes([0x00]) + bytes(k) + bytes([last]) + d + bytes([0x11])


# ---- v7.4.3: R11 / R12 DWG files of other programs (table sections in another order, section marks swapped)
import struct as _struct
_R11_T = {"BLOCK":("DBEFB3F0C73E6DA6C9B6245C4C6F32CB","24104C0F38C192593649DBA3B390CD34"),"LAYER":("0EC4646FBB1DD38B0049C2EF18EA6FFB","F13B9B9044E22C74FFB63D10E7159004"),
"STYLE":("E23EC182439F617750ABC76696000618","1DC13E7DBC609E88AF54389969FFF9E7"),"LTYPE":("AC901ACA1CBD951516164C14CE1888AF","536FE535E3426AEAE9E9B3EB31E77750"),
"VIEW":("C13CAA5668F4B41E4B74F408424DBFA5","3EC355A9970B4BE1B48B0BF7BDB2405A"),"UCS":("604AFA3D8490CC5BEFE7D6A57F1E61CD","9FB505C27B6F33A41018295A80E19E32"),
"VPORT":("F6ED44612ADCE47B4EB92BBB6660638D","0912BB9ED5231B84B146D444999F9C72"),"APPID":("E125C25036686C0C3BD35D56C1791C3A","1EDA3DAFC99793F3C42CA2A93E86E3C5"),
"DIMSTYLE":("B4183E42C99FFFE5B6E2CBB375C3C3B0","4BE7C1BD3660001A491D344C8A3C3C4F"),"VX":("E0CA367CCEE7586F2B7D745505F1447F","1F35C9833118A790D4828BAAFA0EBB80")}
_R11_ENT_E = bytes.fromhex("3B9197AB0791CCCF9CC13E7AD5236BFE"); _R11_BENT_B = bytes.fromhex("722B7DEC3E8C886C7A720AFDC86C8426")
def _fix_r11(d):
    d = bytearray(d); a, b = d.find(_R11_ENT_E), d.find(_R11_BENT_B)
    allb = {bytes.fromhex(v[0]): k for k, v in _R11_T.items()}; alle = {bytes.fromhex(v[1]): k for k, v in _R11_T.items()}
    marks = []
    i = a + 16
    while i < b:
        s = bytes(d[i:i + 16])
        if s in allb: marks.append((i, "B")); i += 16
        elif s in alle: marks.append((i, "E")); i += 16
        else: i += 1
    order = ["BLOCK", "LAYER", "STYLE", "LTYPE", "VIEW", "UCS", "VPORT", "APPID", "DIMSTYLE", "VX"]
    seq = [(allb.get(bytes(d[p_:p_ + 16])) or alle.get(bytes(d[p_:p_ + 16])), t_) for p_, t_ in marks]
    if seq == [(n_, t_) for n_ in order for t_ in "BE"][:len(seq)]:
        return bytes(d)                              # the usual form: nothing to repair
    slots = [(marks[k][0], marks[k + 1][0]) for k in range(0, len(marks) - 1, 2) if marks[k][1] == "B" and marks[k + 1][1] == "E"]
    addr = {}
    o = 0x2c
    for nm in ("BLOCK", "LAYER", "STYLE", "LTYPE", "VIEW"):
        sz, num, flag, ad = _struct.unpack_from("<HHHI", d, o); addr[ad] = nm; o += 10
    names = [addr.get(s[0] + 16) for s in slots]
    rest = ["UCS", "VPORT", "APPID", "DIMSTYLE", "VX"]
    last = max(i for i, n in enumerate(names) if n)
    for i in range(last + 1, len(names)): names[i] = rest.pop(0) if rest else None
    for i in range(len(names)):
        if names[i] is None: names[i] = rest.pop(0) if rest else None
    for (pb, pe), nm in zip(slots, names):
        if nm: d[pb:pb + 16] = bytes.fromhex(_R11_T[nm][0]); d[pe:pe + 16] = bytes.fromhex(_R11_T[nm][1])
    # libredwg reads the tables one after the other in a fixed order: bring the chunks into this order
    want = ["BLOCK", "LAYER", "STYLE", "LTYPE", "VIEW", "UCS", "VPORT", "APPID", "DIMSTYLE", "VX"]
    contiguous = all(slots[i + 1][0] == slots[i][1] + 16 for i in range(len(slots) - 1))
    if sorted(names) == sorted(want) and names != want and contiguous and slots[0][0] == a + 16 and slots[-1][1] + 16 == b:
        chunk = {names[i]: bytes(d[slots[i][0]:slots[i][1] + 16]) for i in range(len(slots))}
        pos = slots[0][0]; newaddr = {}
        for n in want:
            d[pos:pos + len(chunk[n])] = chunk[n]; newaddr[n] = pos + 16; pos += len(chunk[n])
        assert pos == b
        old = {names[i]: slots[i][0] + 16 for i in range(len(slots))}
        hend = d.find(bytes.fromhex("C46E6854F86E3330633EC1852ADC9401"))
        patched = []
        for n in want:
            if old[n] == newaddr[n]: continue
            pat = _struct.pack("<I", old[n]); k = d.find(pat, 0x14, hend)
            while k >= 0:
                patched.append((n, k)); k = d.find(pat, k + 1, hend)
        for n, k in patched: _struct.pack_into("<I", d, k, newaddr[n])
    return bytes(d)


def fix_r11_dwg(path):
    """DWG R11 / R12 (AC1009) written by another program: the tables stand in another order and carry the marks of
    other tables - the converter stops there. Bring marks and order into the usual form (working copy). -> True when changed"""
    try:
        with open(path, "rb") as f:
            d = f.read()
        if d[:6] != b"AC1009":
            return False
        a, b = d.find(_R11_ENT_E), d.find(_R11_BENT_B)
        if a < 0 or b < a:
            return False
        n = _fix_r11(d)
        if n == d:
            return False
        with open(path, "wb") as f:
            f.write(n)
        return True
    except Exception:
        return False


def fix_big_dwg(path):
    """Rewrite the directory of a large DWG in place (path = our working copy). -> True when changed."""
    import struct
    with open(path, "rb") as f:
        size = f.seek(0, 2)
        f.seek(0)
        head = f.read(0x100)
        if head[:6] not in (b"AC1018", b"AC1024", b"AC1027", b"AC1032") or size < 0x200:
            return False
        seed, magic = 1, bytearray()
        for _ in range(0x6C):
            seed = (seed * 0x343FD + 0x269EC3) & 0xFFFFFFFF
            magic.append((seed >> 16) & 0xFF)
        h = bytearray(a ^ b for a, b in zip(head[0x80:0x80 + 0x6C], magic))
        if h[:11] != b"AcFssFcAJMB":
            return False
        pm_addr, = struct.unpack_from("<Q", h, 0x54)
        sm_id, = struct.unpack_from("<I", h, 0x5C)
        f.seek(pm_addr + 0x100)
        typ, dsz, csz, ctype, crc = struct.unpack("<IIIII", f.read(0x14))
        if typ != 0x41630E3B or dsz < 0x8000 or dsz > 64_000_000:
            return False                         # small directory: the converter reads it correctly
        data = _lz2004(f.read(csz), dsz)
        ents, i = [], 0
        while i + 8 <= len(data):
            num, sz = struct.unpack_from("<iI", data, i)
            i += 8
            extra = b""
            if num < 0:
                extra = data[i:i + 16]
                i += 16
            ents.append((num, sz, extra))
        addr, sm_at = 0x100, None
        for num, sz, _x in ents:
            if num == sm_id:
                sm_at = addr
            addr += sz
        if sm_at is None:
            return False
        f.seek(sm_at)
        typ2, dsz2, csz2, ct2, crc2 = struct.unpack("<IIIII", f.read(0x14))
        if typ2 != 0x4163003B:
            return False
        sm = _lz2004(f.read(csz2), dsz2)
    s_sm = _lz_plain(sm)
    blk_sm = struct.pack("<IIIII", typ2, dsz2, len(s_sm), ct2, crc2) + s_sm
    sm_size = (len(blk_sm) + 31) // 32 * 32
    new = bytearray()
    for num, sz, extra in ents:
        if num == sm_id:
            new += struct.pack("<iIiiii", -sm_id, sz, 0, 0, 0, 0)        # old place becomes a gap
        else:
            new += struct.pack("<iI", num, sz) + extra
    new += struct.pack("<iI", sm_id, sm_size)                           # section map moves behind everything
    end = max(addr, size)
    s_pm = _lz_plain(bytes(new))
    struct.pack_into("<Q", h, 0x54, end + sm_size - 0x100)
    with open(path, "r+b") as g:
        if end > size:
            g.seek(size)
            g.write(bytes(end - size))
        g.seek(end)
        g.write(blk_sm + bytes(sm_size - len(blk_sm)))
        g.write(struct.pack("<IIIII", typ, len(new), len(s_pm), ctype, crc) + s_pm)
        g.seek(0x80)
        g.write(bytes(a ^ b for a, b in zip(h, magic)))
    return True


def _work_copy(path, t):
    """copy of the DWG for the converters, with the large-file repair"""
    src = os.path.join(t, "in.dwg")
    shutil.copyfile(path, src)
    try:
        fix_big_dwg(src)
        fix_r11_dwg(src)
    except Exception:
        shutil.copyfile(path, src)               # repair failed half way: use the original
    return src


def dwg_objects(path):
    """All objects of a DWG as dictionaries (LibreDWG dwgread, JSON) - used for what the DXF route loses:
    3D solids (ACIS data), their wireframes, and as last resort for files dwg2dxf cannot convert."""
    import json
    d = find_libredwg()
    exe = os.path.join(d, "dwgread" + _EXE) if d else None
    if not exe or not os.path.isfile(exe):
        exe = shutil.which("dwgread")
    if not exe:
        raise IOError2("dwgread fehlt im Ordner 'dwg' - Programm neu installieren oder Update einspielen.")
    t = _tmpdir()
    try:
        src = _work_copy(path, t)
        out = os.path.join(t, "out.json")
        _run([exe, "-O", "JSON", "-o", out, src])
        if not os.path.isfile(out) or os.path.getsize(out) < 50:
            return []
        txt = _dec1252(open(out, "rb").read())
        try:
            data = json.loads(txt, strict=False)
        except Exception:
            # the writer sometimes leaves a trailing comma or an unfinished file: cut at the last complete object
            # v5.9.1: few, time-limited attempts - a broken file must not hold the program for minutes
            import time
            data, t0, tries = None, time.time(), 0
            i = txt.rfind("},")
            while data is None and i > 0 and tries < 25 and time.time() - t0 < 6:
                tries += 1
                try:
                    data = json.loads(txt[:i + 1] + "]}", strict=False)
                except Exception:
                    i = txt.rfind("},", 0, i)
        return (data or {}).get("OBJECTS", []) if isinstance(data, dict) else []
    finally:
        shutil.rmtree(t, ignore_errors=True)


ACIS_KINDS = ("3DSOLID", "BODY", "REGION", "SURFACE", "EXTRUDEDSURFACE", "REVOLVEDSURFACE", "SWEPTSURFACE", "LOFTEDSURFACE", "PLANESURFACE", "NURBSURFACE")


def dwg_acis(objects):
    """[(kind, acis data, wires)] of the ACIS entities of a DWG"""
    out = []
    for o in objects:
        if o.get("entity") in ACIS_KINDS and o.get("acis_data"):
            wires = []
            for w in o.get("wires") or []:
                pts = w.get("points") if isinstance(w, dict) else None
                if pts and len(pts) > 1:
                    wires.append([tuple(float(c) for c in p[:3]) for p in pts])
            out.append((o["entity"], o["acis_data"], wires))
    return out


def _hv(ref):
    """value of a handle reference like [5, 1, 16, 16] -> 16"""
    try:
        return int(ref[-1])
    except Exception:
        return None


def _dec1252(raw):
    """text of the reader: UTF-8, single bytes that are not UTF-8 are Windows-1252 (umlauts in block and sheet names)"""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        import codecs

        def one(err):
            return err.object[err.start:err.end].decode("cp1252", "replace"), err.end
        try:
            codecs.register_error("pacad1252", one)
        except Exception:
            pass
        return raw.decode("utf-8", "pacad1252")


def true_handles(objs):
    """v5.9.2: the reader cuts handles of three and more bytes down to 16 bit (files with more than 65535 handles,
    e.g. big drawings from Inventor). The objects come in rising handle order, so the lost upper part can be
    counted back in (at least far enough to tell the objects apart). Returns True when handles were repaired -
    references are then resolved with _ref."""
    big = False
    for o in objs:
        h = o.get("handle")
        if isinstance(h, list) and len(h) >= 3:
            try:
                if int(h[1]) >= 3:
                    big = True
                    if int(h[-1]) > 65535:
                        return False             # this reader does not cut
            except Exception:
                pass
    if not big or not any(o.get("entity") and o.get("ownerhandle") for o in objs):
        return False                             # files before R13 have no owner handles and need no repair
    hi, last = 0, -1
    for o in objs:
        h = o.get("handle")
        if not isinstance(h, list) or len(h) < 3:
            continue
        try:
            v, size = int(h[-1]), int(h[1])
        except Exception:
            continue
        if v < last and size >= 3:
            hi += 65536
        last = v
        if size >= 3:
            h[-1] = v + hi                       # unique and in the right order; the true value may be higher
    _LOW.clear()
    return True


_LOW = {}


def _ref(ref, me, valid, big):
    """handle a reference points to. With cut handles (big) only the lower 16 bit of a reference can be trusted:
    of the objects in valid with these 16 bit the one closest to the referencing object is meant."""
    try:
        if not big:
            v = int(ref[-1])
            return v if v in valid else None
        code, val = int(ref[0]), int(ref[2]) if len(ref) > 2 else 0
        low = _LOW.get(id(valid))
        if low is None or low[0] != len(valid):
            m = {}
            for h in valid:
                m.setdefault(h & 0xFFFF, []).append(h)
            low = _LOW[id(valid)] = (len(valid), m)
        me0 = me or 0
        if me is not None and code in (6, 8, 10, 12):
            d = 1 if code == 6 else -1 if code == 8 else val if code == 10 else -val
            c = low[1].get((me + d) & 0xFFFF)
            if not c:
                return None
            side = [h for h in c if (h > me) == (d > 0)]
            return min(side or c, key=lambda x: abs(x - me))
        c = low[1].get(val & 0xFFFF)
        if not c:
            return None
        return min(c, key=lambda x: abs(x - me0))
    except Exception:
        return None


class _Bits:
    """bit reader for the data of objects the reader does not know"""

    def __init__(self, hexs, n):
        self.b = bin(int(hexs, 16))[2:].zfill(len(hexs) * 4)[:n]
        self.p = 0

    def u(self, n):
        if self.p + n > len(self.b):
            raise ValueError("end")
        v = int(self.b[self.p:self.p + n], 2)
        self.p += n
        return v

    def rd(self):
        return struct.unpack("<d", bytes(self.u(8) for _ in range(8)))[0]

    def bd(self):
        c = self.u(2)
        return self.rd() if c == 0 else 1.0 if c == 1 else 0.0

    def dd(self, d):
        c = self.u(2)
        if c == 0:
            return d
        if c == 3:
            return self.rd()
        raw = bytearray(struct.pack("<d", d))
        if c == 2:
            raw[4] = self.u(8)
            raw[5] = self.u(8)
        for i in range(4):
            raw[i] = self.u(8)
        return struct.unpack("<d", bytes(raw))[0]

    def h(self):
        code, ln, v = self.u(4), self.u(4), 0
        for _ in range(ln):
            v = (v << 8) | self.u(8)
        return code, v


def acid_blockref(o):
    """v5.9.2: ACIDBLOCKREFERENCE - the object Inventor uses to put views, borders, title blocks and symbols on a
    sheet. Its data is that of a block reference. Returns (block header handle, insert point, scale, rotation)."""
    b = _Bits(o["unknown_bits"], int(o["num_unknown_bits"]))
    ins = (b.bd(), b.bd(), b.bd())
    f = b.u(2)
    if f == 3:
        sc = (1.0, 1.0, 1.0)
    elif f == 1:
        sc = (1.0, b.dd(1.0), b.dd(1.0))
    elif f == 2:
        x = b.rd()
        sc = (x, x, x)
    else:
        x = b.rd()
        sc = (x, b.dd(x), b.dd(x))
    rot = b.bd()
    if not b.u(1):
        b.rd(), b.rd(), b.rd()
    b.u(1)
    b.u(6)
    hs = []
    try:
        while True:
            hs.append(b.h())
    except ValueError:
        pass
    hard = [v for c, v in hs if c == 5]          # layer, then the block
    if len(hard) < 2:
        return None
    return hard[1], ins, sc, rot


def _xy(p, z=False):
    p = list(p) + [0.0, 0.0, 0.0]
    return (float(p[0]), float(p[1]), float(p[2])) if z else (float(p[0]), float(p[1]))


def doc_from_r11(objs):
    """v7.4.3: drawing from the objects of a DWG R11 / R12 (AC1009). The DXF converter loses the layers and the block
    references of these files; here layers and blocks are taken by their place in the tables, as the old format means it.
    Layers of visible edges get a thick line. Returns (ezdxf document, number of entities)."""
    import ezdxf
    import math
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    layers = [str(o.get("name", "") or "0") for o in objs if o.get("object") == "LAYER"]
    lcol = [o.get("color", 7) for o in objs if o.get("object") == "LAYER"]
    ltypes = [str(o.get("name", "")) for o in objs if o.get("object") == "LTYPE"]
    for nme, col in zip(layers, lcol):
        up = nme.upper()
        thick = (("SICHTBAR" in up or "VISIBLE" in up or "KONTUR" in up or "OUTLINE" in up or "KOERPERKANTE" in up or "KÖRPERKANTE" in up)
                 and "UNSICHTBAR" not in up and "INVISIBLE" not in up)
        try:
            L = doc.layers.get(nme) if nme in doc.layers else doc.layers.add(nme)
            L.dxf.color = abs(int(col)) if 1 <= abs(int(col)) <= 255 else 7
            L.dxf.lineweight = 50 if thick else 13
            if int(col) < 0:
                L.off()
        except Exception:
            pass
    heads = [o for o in objs if o.get("object") == "BLOCK_HEADER" and not str(o.get("name", "")).upper().startswith(("*MODEL_SPACE", "*PAPER_SPACE"))]
    bnames = []
    for i, o in enumerate(heads):
        nme = str(o.get("name", "") or "B%d" % i)
        nme = "".join(c if c.isalnum() or c in "_-$*" else "_" for c in nme) or "B%d" % i
        while nme in bnames or nme in doc.blocks:
            nme += "_"
        bnames.append(nme)
        doc.blocks.new(nme)

    def ref(r, table):
        try:
            i = int(r[1]) if isinstance(r, (list, tuple)) and len(r) >= 2 else int(r)
            return table[i] if 0 <= i < len(table) else None
        except Exception:
            return None

    def attr(o):
        a = {"layer": ref(o.get("layer"), layers) or "0"}
        c = o.get("color")
        if isinstance(c, int) and 1 <= c <= 255:
            a["color"] = c
        lt = ref(o.get("ltype"), ltypes) if o.get("ltype") is not None else None
        if lt and lt in doc.linetypes:
            a["linetype"] = lt
        return a

    def p2(v):
        return (float(v[0]), float(v[1])) if isinstance(v, (list, tuple)) and len(v) >= 2 else None

    n = 0
    space, blk_i, in_first = msp, -1, False
    poly = None
    seen_tables = sum(1 for o in objs if o.get("entity") == "BLOCK") <= len(heads)   # False: the first BLOCK is the model space
    for o in objs:
        if o.get("object"):
            continue
        t = o.get("entity")
        if not t:
            continue
        try:
            if t == "BLOCK":
                if not seen_tables:                  # the pseudo block of the model space at the start
                    in_first = True
                    seen_tables = True
                    continue
                blk_i += 1
                space = doc.blocks.get(bnames[blk_i]) if blk_i < len(bnames) else doc.blocks.new("B_%d" % blk_i)
                continue
            if t == "ENDBLK":
                if in_first:
                    in_first = False
                else:
                    space = msp
                continue
            a = attr(o)
            if t == "LINE":
                s_, e_ = p2(o.get("start")), p2(o.get("end"))
                if s_ and e_:
                    space.add_line(s_, e_, dxfattribs=a)
                    n += 1
            elif t == "POINT":
                space.add_point((float(o.get("x", 0)), float(o.get("y", 0))), dxfattribs=a)
            elif t == "CIRCLE":
                c = p2(o.get("center"))
                if c and o.get("radius"):
                    space.add_circle(c, float(o["radius"]), dxfattribs=a)
                    n += 1
            elif t == "ARC":
                c = p2(o.get("center"))
                if c and o.get("radius"):
                    space.add_arc(c, float(o["radius"]), math.degrees(float(o.get("start_angle", 0))), math.degrees(float(o.get("end_angle", 0))), dxfattribs=a)
                    n += 1
            elif t in ("SOLID", "TRACE"):
                c = [p2(o.get("corner%d" % k)) for k in (1, 2, 3, 4)]
                if all(c[:3]):
                    (space.add_solid if t == "SOLID" else space.add_trace)([c[0], c[1], c[2], c[3] or c[2]], dxfattribs=a)
                    n += 1
            elif t in ("TEXT", "ATTRIB", "ATTDEF"):
                txt = str(o.get("text_value", o.get("default_value", "")) or "")
                ins = p2(o.get("ins_pt"))
                if txt.strip() and ins:
                    a["height"] = float(o.get("height", 2.5) or 2.5)
                    if o.get("rotation"):
                        a["rotation"] = math.degrees(float(o["rotation"]))
                    if o.get("width_factor"):
                        a["width"] = float(o["width_factor"])
                    te = space.add_text(txt, dxfattribs=a)
                    hal = int(o.get("horiz_alignment", 0) or 0)
                    al = p2(o.get("alignment_pt"))
                    if hal in (1, 2, 4) and al:
                        from ezdxf.enums import TextEntityAlignment as TA
                        te.set_placement(al, align={1: TA.CENTER, 2: TA.RIGHT, 4: TA.MIDDLE}[hal])
                    else:
                        te.dxf.insert = ins
                    n += 1
            elif t == "INSERT":
                nme = ref(o.get("block_header"), bnames)
                ins = p2(o.get("ins_pt")) or (0.0, 0.0)
                if nme:
                    sc = o.get("scale") if isinstance(o.get("scale"), (list, tuple)) else None
                    a["xscale"] = float(sc[0]) if sc else float(o.get("x_scale", 1) or 1)
                    a["yscale"] = float(sc[1]) if sc and len(sc) > 1 else float(o.get("y_scale", a["xscale"]) or 1)
                    if o.get("rotation"):
                        a["rotation"] = math.degrees(float(o["rotation"]))
                    space.add_blockref(nme, ins, dxfattribs=a)
                    n += 1
            elif t in ("POLYLINE_2D", "POLYLINE_3D", "POLYLINE"):
                poly = {"a": a, "pts": [], "closed": bool(int(o.get("flag", 0) or 0) & 1), "space": space}
            elif t in ("VERTEX_2D", "VERTEX_3D", "VERTEX") and poly is not None:
                pt = p2(o.get("point"))
                if pt:
                    poly["pts"].append((pt[0], pt[1], 0.0, 0.0, float(o.get("bulge", 0) or 0)))
            elif t == "SEQEND" and poly is not None:
                if len(poly["pts"]) >= 2:
                    poly["space"].add_lwpolyline(poly["pts"], format="xyseb", close=poly["closed"], dxfattribs=poly["a"])
                    n += 1
                poly = None
        except Exception:
            continue
    return doc, n


def _cfb_streams(b):
    """minimal reader of an OLE compound file: {stream name: bytes}"""
    if b[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        return {}
    ss = 1 << struct.unpack_from("<H", b, 30)[0]
    ms = 1 << struct.unpack_from("<H", b, 32)[0]
    nfat, dir0, _x, cut, mini0, nmini, dif0, ndif = struct.unpack_from("<IIIIIIII", b, 44)
    sec = lambda i: b[512 + i * ss: 512 + (i + 1) * ss] if ss == 512 else b[(i + 1) * ss:(i + 2) * ss]
    difat = list(struct.unpack_from("<109I", b, 76))
    nx, guard = dif0, 0
    while nx < 0xFFFFFFFA and guard < 10000:
        s = sec(nx)
        v = struct.unpack("<%dI" % (ss // 4), s)
        difat.extend(v[:-1])
        nx = v[-1]
        guard += 1
    fat = []
    for i in difat[:nfat]:
        if i < 0xFFFFFFFA:
            fat.extend(struct.unpack("<%dI" % (ss // 4), sec(i).ljust(ss, b"\xff")))
    def chain(i, tab, get, limit=None):
        out, n = [], 0
        while i < 0xFFFFFFFA and i < len(tab) and n < len(tab) + 2:
            out.append(get(i))
            i = tab[i]
            n += 1
        d = b"".join(out)
        return d if limit is None else d[:limit]
    d = chain(dir0, fat, sec)
    ents = []
    for k in range(0, len(d) - 127, 128):
        e = d[k:k + 128]
        nl = struct.unpack_from("<H", e, 64)[0]
        if nl < 2 or e[66] not in (1, 2, 5):
            continue
        ents.append((e[:nl - 2].decode("utf-16-le", "replace"), e[66], struct.unpack_from("<I", e, 116)[0], struct.unpack_from("<I", e, 120)[0]))
    root = next((x for x in ents if x[1] == 5), None)
    mini = chain(root[2], fat, sec) if root else b""
    mfat = []
    md = chain(mini0, fat, sec)
    if md:
        mfat = list(struct.unpack("<%dI" % (len(md) // 4), md))
    res = {}
    for nm, ty, st, sz in ents:
        if ty != 2:
            continue
        if sz < cut and mfat:
            res[nm] = chain(st, mfat, lambda i: mini[i * ms:(i + 1) * ms], sz)
        else:
            res[nm] = chain(st, fat, sec, sz)
    return res


def _ole_picture(o):
    """v7.4.3: picture of an OLE2FRAME (the shaded views and logos of Inventor drawings are bitmaps kept as OLE objects).
    -> (file of the picture in ~/.pa_cad/bilder, (pixel w, pixel h), corners upper left, upper right, lower right, lower left)"""
    import binascii
    b = binascii.unhexlify(str(o.get("data") or ""))
    if len(b) < 700 or b[:2] != b"\x80\x55":
        return None
    c = struct.unpack_from("<12d", b, 2)
    j = b.find(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1")
    if j < 0:
        return None
    pic = None
    for nm, v in _cfb_streams(b[j:]).items():
        k = v.find(b"BM")
        if 0 <= k < 4096 and len(v) > k + 54 and struct.unpack_from("<I", v, k + 14)[0] in (40, 108, 124):
            pic = v[k:]
            break
    if pic is None:
        return None
    w, h = struct.unpack_from("<ii", pic, 18)
    d = os.path.join(os.path.expanduser("~"), ".pa_cad", "bilder")
    os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, "ole_%08x_%d.bmp" % (binascii.crc32(pic) & 0xFFFFFFFF, len(pic)))
    if not os.path.exists(fn):
        with open(fn, "wb") as f:
            f.write(pic)
    return fn, (abs(w), abs(h)), [(c[0], c[1]), (c[3], c[4]), (c[6], c[7]), (c[9], c[10])]


def _acid_as_entities(objs):
    """v7.4.3: some Inventor drawings carry their ACIDBLOCKREFERENCE objects (views, borders, title blocks on the sheets) as
    plain objects, not as entities - the reader then knows neither their owner nor where their data begins. Give them
    back both: the owner from the entity lists of the block headers, the data by trying the bit offsets until the block
    reference makes sense. Returns the object list with these objects turned into entities."""
    cand = [o for o in objs if o.get("object") == "UNKNOWN_OBJ" and o.get("dxfname") == "ACIDBLOCKREFERENCE" and o.get("unknown_bits")]
    if not cand:
        return objs
    heads16 = set()
    owner = {}
    for o in objs:
        if o.get("object") == "BLOCK_HEADER" and o.get("handle"):
            hb = _hv(o["handle"])
            heads16.add(hb & 0xFFFF)
            for r in o.get("entities") or []:
                try:
                    owner.setdefault(_hv(r) & 0xFFFF, []).append((int(o.get("index", 0) or 0), hb))
                except Exception:
                    pass

    def decode(o, off):
        hx = str(o["unknown_bits"])
        n = int(o["num_unknown_bits"])
        bits = bin(int(hx, 16))[2:].zfill(len(hx) * 4)[:n][off:]
        if len(bits) < 16:
            return None
        h2 = hex(int(bits + "0" * ((4 - len(bits) % 4) % 4), 2))[2:].zfill((len(bits) + 3) // 4)
        try:
            r = acid_blockref({"unknown_bits": h2, "num_unknown_bits": len(bits)})
        except Exception:
            return None
        if not r or not all(abs(c) < 1e7 for c in r[1]) or not all(1e-6 < abs(c) < 1e5 for c in r[2]) or abs(r[3]) > 7 or (r[0] & 0xFFFF) not in heads16:
            return None
        return h2, len(bits)
    votes = {}
    for o in cand[:40]:
        for off in range(0, 200):
            if decode(o, off):
                votes[off] = votes.get(off, 0) + 1
    if not votes:
        return objs
    best = max(votes, key=lambda k: (votes[k], -k))
    out = []
    for o in objs:
        if o.get("object") == "UNKNOWN_OBJ" and o.get("dxfname") == "ACIDBLOCKREFERENCE" and o.get("unknown_bits"):
            d = decode(o, best)
            hme = _hv(o["handle"]) if o.get("handle") else None
            own = owner.get((hme or 0) & 0xFFFF)
            if d and own:
                idx = int(o.get("index", 0) or 0)
                hb = min(own, key=lambda t: abs(t[0] - idx))[1]      # with cut handles: the block header nearest in the file
                e = dict(o)
                e.pop("object", None)
                e.update({"entity": "UNKNOWN_ENT", "unknown_bits": d[0], "num_unknown_bits": d[1], "ownerhandle": [4, 3, hb, hb]})
                out.append(e)
                continue
        out.append(o)
    return out


def doc_from_objects(objs):
    """Build a drawing straight from the objects of the DWG (v5.9.0) - the way around the DXF converter
    for files it cannot convert (very old versions, damaged structure) and for entities it drops (HELIX).
    Basic geometry, texts, blocks and inserts; no hatches. Returns (ezdxf document, number of entities)."""
    import ezdxf
    import math
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    try:
        objs = _acid_as_entities(objs)
    except Exception:
        pass
    big = true_handles(objs)
    heads = {}                                   # block header handle -> name
    lay_names = {}
    for o in objs:
        if o.get("object") == "BLOCK_HEADER" and o.get("handle"):
            heads[_hv(o["handle"])] = str(o.get("name", ""))
        elif o.get("object") == "LAYER" and o.get("handle"):
            lay_names[_hv(o["handle"])] = str(o.get("name", "0"))
    blocks, seq_blocks, papers = {}, [], {}
    count = [0]
    is_paper = lambda h: heads.get(h, "").upper().startswith("*PAPER_SPACE")
    is_model = lambda h: heads.get(h, "").upper().startswith("*MODEL_SPACE")
    # v5.9.2: the sheets with their real names (drawings exported from Inventor: one layout per sheet)
    lay_name, lay_order = {}, {}
    paper_heads = set(h for h in heads if is_paper(h))
    for o in objs:
        if o.get("object") == "LAYOUT" and o.get("block_header"):
            hb = _ref(o["block_header"], _hv(o.get("handle")) if o.get("handle") else None,
                      (paper_heads - set(lay_name)) if big else set(heads), big)
            if hb is not None and is_paper(hb):
                lay_name[hb] = str(o.get("layout_name", "")).strip()
                lay_order[hb] = int(o.get("tab_order", 0) or 0)
    active_paper = next((h for h in sorted(heads) if heads[h].upper() == "*PAPER_SPACE"), None)
    spaces = {}                                  # block header handle -> layout or block

    def paper_layout(hb):
        if hb not in spaces:
            n_p = sum(1 for h in spaces if is_paper(h))
            nm = "".join(c if c not in '<>/\\":;?*|=`' else "_" for c in lay_name.get(hb, "")) or "Blatt %d" % (n_p + 1)
            try:
                if not n_p:
                    if nm != "Layout1":
                        doc.layouts.rename("Layout1", nm)
                    spaces[hb] = doc.layouts.get(nm)
                else:
                    k, base = 2, nm
                    while nm in doc.layouts:
                        nm = "%s (%d)" % (base, k)
                        k += 1
                    spaces[hb] = doc.layouts.new(nm)
            except Exception:
                spaces[hb] = None
        return spaces[hb]
    for hb in sorted(lay_order, key=lambda h: lay_order[h]):
        paper_layout(hb)

    def new_block(name):
        safe = "".join(c if c.isalnum() or c in "_-$" else "_" for c in name) or "B"
        n, i = safe, 1
        while n in doc.blocks:
            i += 1
            n = "%s_%d" % (safe, i)
        return doc.blocks.new(n)

    def space_h(hb):
        """layout or block of a block header handle (several blocks may carry the same name, e.g. *I)"""
        if hb not in spaces:
            if is_model(hb):
                spaces[hb] = msp
            elif is_paper(hb):
                return paper_layout(hb)
            else:
                spaces[hb] = new_block(heads[hb])
                blocks.setdefault(heads[hb].upper(), spaces[hb])
        return spaces[hb]

    def space_for(name):                         # by name: files before R13 have no handles
        if not name or name.upper().startswith("*MODEL_SPACE"):
            return msp
        key = name.upper()
        if key.startswith("*PAPER_SPACE"):
            if active_paper is not None:
                return paper_layout(active_paper)
            if key not in papers:
                try:
                    papers[key] = doc.layouts.get("Layout1") if not papers else doc.layouts.new("Blatt %d" % (len(papers) + 1))
                except Exception:
                    papers[key] = None
            return papers[key]
        if key not in blocks:
            blocks[key] = new_block(name)
        return blocks[key]

    def layer_of(o):
        n = None
        if o.get("layer"):
            hl = _ref(o["layer"], _hv(o.get("handle")) if o.get("handle") else None, lay_names, big)
            n = lay_names.get(hl)
        if n and n not in doc.layers:
            try:
                doc.layers.add(n)
            except Exception:
                n = "0"
        return n or "0"

    has_own = big                                # owner handles that really lead to a block (not before R13)
    if not has_own and len(heads) > 1:
        k = 0
        for o in objs:
            if o.get("entity") and o.get("ownerhandle") and o.get("handle"):
                k += 1
                if _hv(o["handle"]) and _ref(o["ownerhandle"], _hv(o["handle"]), heads, big) is not None:
                    has_own = True
                    break
                if k > 3000:
                    break
    cur = msp                                    # sequential context (files before R13 have no owner handles)
    poly = None
    poly_layer = "0"                         # v1.1.1: set before the first SEQEND, even without POLYLINE
    pending_inserts = []
    last_vp = [None]
    skipped = {}
    for o in objs:
        t = o.get("entity")
        if not t:
            continue
        try:
            hme = _hv(o.get("handle")) if o.get("handle") else None
            if t == "BLOCK":
                if has_own:
                    continue
                nm = str(o.get("name", "")) or "B%d" % (len(seq_blocks) + 1)
                cur = space_for(nm)
                seq_blocks.append(cur)
                continue
            if t == "ENDBLK":
                cur = msp
                continue
            sp = cur
            if has_own:
                hb = _ref(o["ownerhandle"], hme, heads, big) if o.get("ownerhandle") else None
                if hb is not None:
                    sp = space_h(hb)
                elif str(o.get("entmode", "")) == "1" and active_paper is not None:
                    sp = paper_layout(active_paper)
                else:
                    sp = msp
            if t == "VIEWPORT":
                if sp is not None and sp is not msp and hme is not None:
                    last_vp[0] = (hme, sp, o)
                continue
            if t == "UNKNOWN_ENT":
                if sp is not None and o.get("dxfname") == "ACIDBLOCKREFERENCE" and o.get("unknown_bits"):
                    r = acid_blockref(o)
                    hbk = _ref([5, 3, r[0]], hme, heads, big) if r else None
                    if hbk is not None:
                        ins, sc, rot = r[1], r[2], r[3]
                        vp = last_vp[0]
                        if sp is msp and vp and 0 < hme - vp[0] <= 32:
                            # a drawing view: Inventor keeps it in model space in full size and shows it on the
                            # sheet through a viewport written right before it - put the view on the sheet itself
                            v = vp[2]
                            try:
                                k = float(v["height"]) / float(v["VIEWSIZE"])
                                c, vc = v["center"], v["VIEWCTR"]
                                ins = (float(c[0]) + (ins[0] - float(vc[0])) * k, float(c[1]) + (ins[1] - float(vc[1])) * k, 0.0)
                                sc = (sc[0] * k, sc[1] * k, sc[2] * k)
                                sp = vp[1]
                                last_vp[0] = None
                            except Exception:
                                pass
                        pending_inserts.append((sp, "ACID", hbk, {"ins_pt": ins, "scale": sc, "rotation": rot}, {"layer": layer_of(o)}))
                elif sp is not None and o.get("dxfname") == "OLE2FRAME":
                    skipped["OLE2FRAME"] = skipped.get("OLE2FRAME", 0) + 1
                continue
            if t == "OLE2FRAME" and (sp is None or not o.get("data")):
                skipped["OLE2FRAME"] = skipped.get("OLE2FRAME", 0) + 1
                continue
            if t in ("VERTEX_2D", "VERTEX_3D") and poly is not None:
                poly.append(_xy(o.get("point", [0, 0]), True) + (float(o.get("bulge", 0.0) or 0.0),))
                continue
            if t == "SEQEND":
                if poly is not None and len(poly[3:]) > 1 and poly[0] is not None:
                    pts = poly[3:]
                    if poly[2]:
                        poly[0].add_polyline3d([q[:3] for q in pts], close=poly[1], dxfattribs={"layer": poly_layer})
                    else:
                        poly[0].add_lwpolyline([(q[0], q[1], 0, 0, q[3]) for q in pts], close=poly[1], dxfattribs={"layer": poly_layer})
                    count[0] += 1
                poly = None
                continue
            if sp is None:
                continue
            at = {"layer": layer_of(o)}
            ex = o.get("extrusion")              # v5.9.2: mirrored arcs (dimension arcs) keep their side
            if ex and t in ("ARC", "CIRCLE", "LWPOLYLINE", "TEXT", "ATTRIB", "ATTDEF", "INSERT", "ELLIPSE", "SOLID", "TRACE"):
                try:
                    if abs(float(ex[2]) - 1.0) > 1e-9:
                        at["extrusion"] = (float(ex[0]), float(ex[1]), float(ex[2]))
                except Exception:
                    pass
            if t == "OLE2FRAME":
                try:
                    r = _ole_picture(o)
                    if r:
                        ul, ur, lr, ll = r[2]
                        idef = doc.add_image_def(r[0], size_in_pixel=r[1])
                        sp.add_image(idef, insert=(ll[0], ll[1], 0), size_in_units=(abs(lr[0] - ll[0]), abs(ul[1] - ll[1])),
                                     rotation=0, dxfattribs={"layer": at["layer"]})
                        count[0] += 1
                except Exception:
                    pass
                continue
            if t in ("LINE", "3DLINE"):
                sp.add_line(_xy(o["start"], True), _xy(o["end"], True), dxfattribs=at)
            elif t == "POINT":
                sp.add_point((float(o.get("x", 0)), float(o.get("y", 0)), float(o.get("z", 0) or 0)), dxfattribs=at)
            elif t == "CIRCLE":
                sp.add_circle(_xy(o["center"], True), float(o["radius"]), dxfattribs=at)
            elif t == "ARC":
                sp.add_arc(_xy(o["center"], True), float(o["radius"]), math.degrees(float(o["start_angle"])),
                           math.degrees(float(o["end_angle"])), dxfattribs=at)
            elif t in ("TEXT", "ATTRIB", "ATTDEF"):
                txt = str(o.get("text_value", o.get("default_value", "")))
                if txt.strip():
                    e = sp.add_text(txt, dxfattribs=dict(at, height=float(o.get("height", 2.5)) or 2.5,
                                                         rotation=math.degrees(float(o.get("rotation", 0.0) or 0.0))))
                    e.dxf.insert = _xy(o.get("ins_pt", [0, 0]), True)
            elif t == "MTEXT":
                e = sp.add_mtext(str(o.get("text", "")), dxfattribs=dict(at, char_height=float(o.get("text_height", 2.5)) or 2.5))
                e.dxf.insert = _xy(o.get("ins_pt", [0, 0, 0]), True)
                try:                             # v7.4.3: turned texts (vertical dimensions) and their anchor
                    xd = o.get("x_axis_dir")
                    if xd and (abs(float(xd[0]) - 1.0) > 1e-6 or abs(float(xd[1])) > 1e-6):
                        e.dxf.text_direction = (float(xd[0]), float(xd[1]), 0.0)
                    ap = int(o.get("attachment", 1) or 1)
                    if 1 <= ap <= 9:
                        e.dxf.attachment_point = ap
                except Exception:
                    pass
                if o.get("rect_width"):
                    e.dxf.width = float(o["rect_width"])
            elif t in ("SOLID", "TRACE", "3DFACE"):
                c = [_xy(o["corner%d" % i], True) for i in (1, 2, 3, 4) if o.get("corner%d" % i)]
                if len(c) >= 3:
                    if t == "3DFACE":
                        sp.add_3dface(c, dxfattribs=at)
                    else:
                        sp.add_solid(c, dxfattribs=at)
            elif t == "LWPOLYLINE":
                pts = o.get("points") or []
                bul = o.get("bulges") or []
                if len(pts) > 1:
                    sp.add_lwpolyline([(float(q[0]), float(q[1]), 0, 0, float(bul[i]) if i < len(bul) else 0.0) for i, q in enumerate(pts)],
                                      close=bool(int(o.get("flag", 0) or 0) & 512), dxfattribs=at)
            elif t in ("POLYLINE_2D", "POLYLINE_3D"):
                poly_layer = at["layer"]
                poly = [sp, bool(int(o.get("flag", 0) or 0) & 1), t == "POLYLINE_3D"]
                continue
            elif t == "ELLIPSE":
                sp.add_ellipse(_xy(o["center"], True), major_axis=_xy(o["sm_axis"], True), ratio=float(o.get("axis_ratio", 1.0)),
                               start_param=float(o.get("start_angle", 0.0)), end_param=float(o.get("end_angle", 2 * math.pi)), dxfattribs=at)
            elif t in ("SPLINE", "HELIX"):
                cp = o.get("ctrl_pts") or []
                if len(cp) > 1:
                    pts = [(float(q["x"]), float(q["y"]), float(q.get("z", 0.0))) if isinstance(q, dict) else _xy(q, True) for q in cp]
                    e = sp.add_open_spline(pts, degree=int(o.get("degree", 3) or 3), dxfattribs=at)
                    kn = o.get("knots") or []
                    if len(kn) == len(pts) + e.dxf.degree + 1:
                        e.knots = [float(k) for k in kn]
                elif o.get("fit_pts"):
                    sp.add_spline([_xy(q, True) for q in o["fit_pts"]], dxfattribs=at)
                else:
                    continue
            elif t == "INSERT" or t.startswith("DIMENSION") or t == "ARC_DIMENSION":
                ref = o.get("block_header") if t == "INSERT" else o.get("block")
                pending_inserts.append((sp, t, ref, o, at))
                continue
            else:
                continue
            count[0] += 1
        except Exception:
            continue
    for sp, t, ref, o, at in pending_inserts:
        try:
            if t == "ACID":
                h = ref
            else:
                h = _ref(ref, _hv(o.get("handle")) if o.get("handle") else None, heads, big) if has_own else _hv(ref)
            blk = space_h(h) if (has_own and h in heads and not is_paper(h) and not is_model(h)) else None
            if blk is None and not has_own:
                name = heads.get(h)
                blk = blocks.get(name.upper()) if name else None
            if blk is None and ref is not None and t != "ACID" and len(ref) <= 3 and h is not None and h < len(seq_blocks):
                blk = seq_blocks[h]              # before R13: index into the block list
            if blk is None or blk is msp:
                continue
            if t in ("INSERT", "ACID"):
                sc = list(o.get("scale", [1, 1, 1])) + [1, 1, 1]
                sp.add_blockref(blk.name, _xy(o.get("ins_pt", [0, 0]), True),
                                dxfattribs=dict(at, xscale=float(sc[0]), yscale=float(sc[1]), zscale=float(sc[2]),
                                                rotation=math.degrees(float(o.get("rotation", 0.0) or 0.0))))
            else:
                sp.add_blockref(blk.name, (0, 0, 0), dxfattribs=at)       # the drawn picture of a dimension
            count[0] += 1
        except Exception:
            continue
    doc.pacad_skipped = skipped
    # v5.9.2: a drawing with sheets opens on its first sheet that has something on it
    try:
        for hb in sorted(lay_order, key=lambda h: lay_order[h]):
            lay = spaces.get(hb)
            if lay is not None and len(lay) >= 5 and any(q[1] == "ACID" for q in pending_inserts):
                doc.pacad_start = lay.name
                doc.header["$INSUNITS"] = 4      # sheets of an Inventor drawing are in mm
                break
    except Exception:
        pass
    return doc, count[0]


def dxf_acis(ddoc):
    """ACIS records of a DXF document read by ezdxf: [(kind, data, [])]"""
    out = []
    for e in ddoc.modelspace():
        if e.dxftype() in ACIS_KINDS:
            try:
                if getattr(e, "has_binary_data", False) and e.sab:
                    raw = bytes(e.sab)
                    if raw.startswith(b"ACIS BinaryFile"):
                        raw = raw[len(b"ACIS BinaryFile"):]
                    out.append((e.dxftype(), ["ACIS BinaryFile", raw.hex()], []))
                elif e.sat:
                    out.append((e.dxftype(), list(e.sat), []))
            except Exception:
                continue
    return out


def find_ref_file(name, base_dir):
    """file referenced by a drawing (XRef, image): as written, beside the drawing, in sub folders one level"""
    if not name:
        return None
    n = name.replace("/", "\\")
    cands = []
    # v5.9.1 (found on Windows): never probe a server path (\\\\server\\share) or a drive that does not exist -
    # an unreachable server lets every look-up wait for minutes
    unc = n.startswith("\\\\")
    drive = n[:2] if len(n) > 2 and n[1] == ":" else ""
    if not unc and (not drive or os.name != "nt" or os.path.exists(drive + "\\")):
        cands.append(name)
        if not drive:
            cands.append(os.path.join(base_dir, name))
    cands.append(os.path.join(base_dir, os.path.basename(name.replace("\\", "/"))))
    for c in cands:
        if os.path.isfile(c):
            return c
    want = os.path.basename(name.replace("\\", "/")).lower()
    try:
        for root, dirs, files in os.walk(base_dir):
            if root[len(base_dir):].count(os.sep) > 1:
                dirs[:] = []
                continue
            for f in files:
                if f.lower() == want:
                    return os.path.join(root, f)
    except OSError:
        pass
    return None


def embed_xrefs(ddoc, base_dir, oda=None, _depth=0):
    """Load external references (XRef) that can be found and make them normal blocks. -> (loaded, missing names)"""
    loaded, missing = 0, []
    try:
        from ezdxf import xref
    except Exception:
        return 0, []
    for blk in list(ddoc.blocks):
        try:
            b = blk.block
            if b is None or not b.is_xref:
                continue
            name = b.dxf.get("xref_path", "") or ""
            f = find_ref_file(name, base_dir)
            if not f or _depth > 3:
                missing.append(os.path.basename(name.replace("\\", "/")) or blk.name)
                continue
            xd = read_2d(f, oda)
            embed_xrefs(xd, os.path.dirname(f), oda, _depth + 1)
            b.dxf.xref_path = f                  # the library insists on an existing path
            xref.embed(blk, load_fn=lambda _fn, xd=xd: xd)
            loaded += 1
        except Exception:
            missing.append(blk.name)
    return loaded, missing


def read_plan(path, oda=None):
    """Everything that can be got out of a DWG / DXF. -> dict(doc, solids=[acis records], notes=[text], objects)
    Tries the DXF route first, then fills gaps and failures from the DWG objects themselves."""
    notes, objs, doc, err = [], [], None, None
    e = ext_of(path)
    try:
        doc = read_2d(path, oda)
    except Exception as ex:
        err = ex
    acis = []
    if e == ".dwg":
        try:
            objs = dwg_objects(path)
        except Exception:
            objs = []
        acis = dwg_acis(objs)
        try:                                       # v7.4.3: R11 / R12 - layers and block references by table place
            with open(path, "rb") as fh_:
                raw_ = fh_.read()
            # only files of other programs (tables in another order): AutoCAD's own R11 / R12 files go the usual way
            r11 = raw_[:6] == b"AC1009" and raw_.find(_R11_ENT_E) > 0 and _fix_r11(raw_) != raw_
            if r11 and objs:
                d11, n11 = doc_from_r11(objs)
                n_old = sum(len(b) for b in doc.blocks) if doc is not None else 0
                if n11 and n11 >= 0.9 * n_old:
                    doc = d11
                    err = None
        except Exception:
            pass
        n_dxf = len(doc.modelspace()) if doc is not None else -1
        ents = [o for o in objs if o.get("entity") and o["entity"] not in ("BLOCK", "ENDBLK", "SEQEND", "VIEWPORT", "JUMP")]
        n_all = sum(len(b) for b in doc.blocks) if doc is not None else 0
        lost_most = doc is not None and len(ents) > 1000 and n_all * 3 < len(ents)      # converter stopped half way
        acid = sum(1 for o in objs if o.get("dxfname") == "ACIDBLOCKREFERENCE")
        empty_sheets = doc is not None and acid > 0 and sum(len(l_) for l_ in doc.layouts if l_.name != "Model") == 0
        if doc is None or (n_dxf == 0 and ents) or lost_most or empty_sheets:
            try:
                d2, n2 = doc_from_objects(objs)
                if n2:
                    doc = d2
                    if getattr(d2, "pacad_start", None):
                        notes.append("Inventor-Zeichnung mit %d Blättern, über den Direktleser geöffnet (%d Elemente). Die Ansichten "
                                     "stehen in wahrer Größe auf den Blättern; schattierte Ansichten (Bilder) und Schraffuren fehlen."
                                     % (len(d2.layouts) - 1, n2))
                    else:
                        notes.append("Über den Direktleser geöffnet (%d Elemente) - der normale Umwandler kam mit dieser Datei nicht zurecht. "
                                     "Schraffuren und Sonderobjekte fehlen dabei." % n2)
            except Exception as ex2:
                err = err or ex2
        elif doc is not None:
            # entities the converter drops
            lost = [o for o in objs if o.get("entity") == "HELIX"]
            if lost:
                try:
                    d2, n2 = doc_from_objects(lost)
                    for en in d2.modelspace():
                        doc.modelspace().add_foreign_entity(en)
                except Exception:
                    pass
    elif doc is not None:
        acis = dxf_acis(doc)
    if doc is None:
        raise IOError2(str(err) if err else "Die Datei ließ sich nicht lesen.")
    try:
        n, miss = embed_xrefs(doc, os.path.dirname(os.path.abspath(path)), oda)
        if n:
            notes.append("%d externe Referenz(en) geladen." % n)
        if miss:
            notes.append("Externe Referenz nicht gefunden: %s - neben die Zeichnung legen." % ", ".join(sorted(set(miss))[:6]))
    except Exception:
        pass
    kinds = {}
    for en in doc.modelspace():
        t = en.dxftype()
        if t in ("IMAGE", "PDFUNDERLAY", "DWFUNDERLAY", "DGNUNDERLAY", "OLE2FRAME"):
            kinds[t] = kinds.get(t, 0) + 1
    for o in objs:
        if o.get("entity") in ("PDFUNDERLAY", "DWFUNDERLAY", "DGNUNDERLAY", "OLE2FRAME") and o["entity"] not in kinds:
            kinds[o["entity"]] = kinds.get(o["entity"], 0) + 1
    if kinds:
        notes.append("Eingebettete Fremdinhalte: %s - gezeigt wird ihr Platz, nicht ihr Inhalt." %
                     ", ".join("%d x %s" % (v, {"IMAGE": "Bild", "PDFUNDERLAY": "PDF-Unterlage", "OLE2FRAME": "OLE-Objekt"}.get(k, k)) for k, v in kinds.items()))
    if objs is not None and len(objs) > 200000:
        objs = None                              # v5.9.2: several GB for big drawings - not needed any more
    return {"doc": doc, "solids": acis, "notes": notes, "objects": objs}


PLAN_EXT = ".pacadplan"


def save_plan(ddoc, path, meta=None):
    """PA CAD plan file: the complete drawing (lossless, as DXF text) with the layer states, in one zip"""
    import io
    import json
    import zipfile
    buf = io.StringIO()
    ddoc.write(buf)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("plan.dxf", buf.getvalue())
        z.writestr("meta.json", json.dumps(dict(meta or {}, format="PA CAD Plan", version=1), ensure_ascii=False))


def load_plan(path):
    """-> (ezdxf document, meta)"""
    import io
    import json
    import zipfile
    import ezdxf
    with zipfile.ZipFile(path) as z:
        txt = z.read("plan.dxf").decode("utf-8", "replace")
        try:
            meta = json.loads(z.read("meta.json").decode("utf-8"))
        except Exception:
            meta = {}
    return ezdxf.read(io.StringIO(txt)), meta


def lw_read_dwg(path):
    import ezdxf
    from ezdxf import recover
    d = find_libredwg()
    if not d:
        raise IOError2("Die eingebaute DWG-Unterstützung (Ordner 'dwg') fehlt - Programm neu installieren oder Update einspielen.")
    t = _tmpdir()
    try:
        src = _work_copy(path, t)
        out = os.path.join(t, "out.dxf")
        rc, msg = _run([os.path.join(d, "dwg2dxf" + _EXE), "-y", "-o", out, src])
        if not os.path.isfile(out) or os.path.getsize(out) < 100:
            raise IOError2("DWG konnte nicht gelesen werden (%s).\n%s" % (os.path.basename(path), msg.strip()[-400:]))
        return _read_dxf_robust(out)
    finally:
        shutil.rmtree(t, ignore_errors=True)


def _r2000_copy(ddoc):
    """Copy of a DXF document reduced to entities DWG 2000 knows (MESH -> polyface)."""
    import ezdxf
    nd = ezdxf.new("R2000", setup=True)
    nd.units = getattr(ddoc, "units", 4) or 4
    for ly in ddoc.layers:
        n = ly.dxf.name
        if n not in nd.layers:
            try:
                nd.layers.add(n, color=ly.dxf.color, linetype=ly.dxf.linetype if ly.dxf.linetype in nd.linetypes else "CONTINUOUS")
            except Exception:
                nd.layers.add(n)
    for lt in ddoc.linetypes:
        if lt.dxf.name not in nd.linetypes:
            try:
                nd.linetypes.add(lt.dxf.name, pattern=lt.pattern_tags.tags if hasattr(lt, "pattern_tags") else [0.0],
                                 description=lt.dxf.get("description", ""))
            except Exception:
                pass
    msp = nd.modelspace()
    for e in ddoc.modelspace():
        t = e.dxftype()
        try:
            if t == "MESH":
                # DWG 2000 has no MESH: one 3DFACE per triangle (robust in every DWG reader)
                vs = [tuple(v) for v in e.vertices]
                for f in e.faces:
                    q = [vs[i] for i in f]
                    if len(q) == 3:
                        q.append(q[2])
                    msp.add_3dface(q[:4], dxfattribs={"layer": e.dxf.layer})
            else:
                msp.add_entity(e.copy())
        except Exception:
            try:
                for v in e.virtual_entities():
                    msp.add_entity(v)
            except Exception:
                pass
    return nd


def lw_write_dwg(ddoc, path):
    d = find_libredwg()
    if not d:
        raise IOError2("Die eingebaute DWG-Unterstützung (Ordner 'dwg') fehlt - Programm neu installieren oder Update einspielen.")
    t = _tmpdir()
    try:
        dxf = os.path.join(t, "in.dxf")
        _r2000_copy(ddoc).saveas(dxf)
        out = os.path.join(t, "out.dwg")
        rc, msg = _run([os.path.join(d, "dxf2dwg" + _EXE), "-y", "--as", "r2000", "-o", out, dxf])
        if not os.path.isfile(out) or os.path.getsize(out) < 100:
            raise IOError2("DWG konnte nicht geschrieben werden.\n%s" % msg.strip()[-400:])
        # self check: the new DWG must read back
        chk = os.path.join(t, "chk.dxf")
        _run([os.path.join(d, "dwg2dxf" + _EXE), "-y", "-o", chk, out])
        if not os.path.isfile(chk) or os.path.getsize(chk) < 100:
            raise IOError2("Die erzeugte DWG ließ sich nicht zurücklesen - bitte als DXF speichern.")
        shutil.copyfile(out, path)
    finally:
        shutil.rmtree(t, ignore_errors=True)


def mesh_shape_from_dxf(ddoc, max_faces=60000):
    """3D faces (3DFACE, MESH, polyface) of a DXF/DWG as OCC shape - per layer one body
    (sewn shell -> solid if closed). None if the drawing has no 3D faces."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, \
        BRepBuilderAPI_MakeSolid
    from OCP.gp import gp_Pnt
    from OCP.TopoDS import TopoDS
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.TopExp import TopExp_Explorer
    groups = {}
    n = 0
    for e in ddoc.modelspace():
        t = e.dxftype()
        polys = []
        try:
            if t == "3DFACE":
                q = [tuple(e.dxf.get(k)) for k in ("vtx0", "vtx1", "vtx2", "vtx3")]
                if q[3] == q[2]:
                    q = q[:3]
                polys.append(q)
            elif t == "MESH":
                vs = [tuple(v) for v in e.vertices]
                polys += [[vs[i] for i in f] for f in e.faces]
            elif t == "POLYLINE" and e.is_poly_face_mesh:
                polys += [[tuple(v.dxf.location) for v in f] for f in e.faces()]
        except Exception:
            continue
        if polys:
            groups.setdefault(e.dxf.layer, []).extend(polys)
            n += len(polys)
            if n > max_faces:
                raise IOError2("Zu viele Flächen (%d) für den Import." % n)
    if not groups:
        return None
    bodies = []
    for _ly, polys in groups.items():
        sew = BRepBuilderAPI_Sewing(1e-3)
        for q in polys:
            pts = []
            for v in q:
                if not pts or max(abs(a_ - b_) for a_, b_ in zip(v, pts[-1])) > 1e-9:
                    pts.append(v)
            if len(pts) < 3:
                continue
            mp = BRepBuilderAPI_MakePolygon()
            for v in pts:
                mp.Add(gp_Pnt(*v))
            mp.Close()
            if not mp.IsDone():
                continue
            mf = BRepBuilderAPI_MakeFace(mp.Wire(), True)
            if mf.IsDone():
                sew.Add(mf.Face())
        sew.Perform()
        sh = sew.SewedShape()
        ex = TopExp_Explorer(sh, TopAbs_SHELL)
        found = False
        while ex.More():
            shell = TopoDS.Shell_s(ex.Current())
            try:
                ms = BRepBuilderAPI_MakeSolid(shell)
                so = ms.Solid()
                try:
                    from OCP.BRepLib import BRepLib
                    BRepLib.OrientClosedSolid_s(so)
                except Exception:
                    pass
                sol = cq.Solid(so)
                bodies.append(sol if sol.isValid() and abs(sol.Volume()) > 1e-6 else cq.Shell(shell))
            except Exception:
                bodies.append(cq.Shell(shell))
            found = True
            ex.Next()
        if not found:
            bodies.append(cq.Shape.cast(sh))
    return bodies[0] if len(bodies) == 1 else cq.Compound.makeCompound(bodies)


def has_2d(ddoc):
    return any(e.dxftype() in ("LINE", "ARC", "CIRCLE", "LWPOLYLINE", "SPLINE", "ELLIPSE")
               or (e.dxftype() == "POLYLINE" and not e.is_poly_face_mesh) for e in ddoc.modelspace())


def read_2d(path, oda=None):
    """Return an ezdxf document for DXF or DWG."""
    import ezdxf
    e = ext_of(path)
    if e == ".dxf":
        try:
            return ezdxf.readfile(path)
        except Exception:
            return _read_dxf_robust(path)
    if e in (".rlf", ".blk"):                      # v7.4.5: CAD4U / CAMOD
        import pacad_fremd as F
        return F.c4_to_doc(path)
    if e == ".snp":
        import pacad_fremd as F
        return F.c4_snp(path)
    if e == ".lsy":
        import pacad_fremd as F
        return F.lsy_doc(path)
    if e == ".dwg":
        if find_oda(oda):
            try:
                return setup_oda(oda).readfile(path)
            except Exception:
                pass
        return lw_read_dwg(path)
    raise IOError2("Kein 2D-Format: %s" % e)


def write_dwg(ddoc, path, version="R2018", oda=None):
    """DWG: ODA File Converter if installed, else the built-in engine (DWG 2000)."""
    if find_oda(oda):
        try:
            odafc = setup_oda(oda)
            odafc.export_dwg(ddoc, path, version=version, replace=True)
            return
        except Exception:
            pass
    lw_write_dwg(ddoc, path)


def write_2d(ddoc, path, dwg_version="R2018", oda=None):
    e = ext_of(path)
    if e == ".dxf":
        ddoc.saveas(path)
    elif e == ".dwg":
        write_dwg(ddoc, path, dwg_version, oda)
    elif e in (".pdf", ".svg", ".png"):
        from ezdxf.addons.drawing import matplotlib as dmpl
        dmpl.qsave(ddoc.modelspace(), path, bg="#FFFFFF", fg="#000000", dpi=300)
    else:
        raise IOError2("Zielformat %s für 2D nicht möglich" % e)


# --------------------------------------------------------------------------
# 3D
# --------------------------------------------------------------------------
def _sew(shp):
    """Sew faces to a shell and make a solid when the shell is closed."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
    from OCP.TopoDS import TopoDS
    from OCP.TopAbs import TopAbs_SHELL, TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    if TopExp_Explorer(shp, TopAbs_SOLID).More():
        return cq.Shape.cast(shp)
    sew = BRepBuilderAPI_Sewing(1e-3)
    sew.Add(shp)
    sew.Perform()
    res = sew.SewedShape()
    try:
        exp = TopExp_Explorer(res, TopAbs_SHELL)
        if exp.More():
            mk = BRepBuilderAPI_MakeSolid(TopoDS.Shell_s(exp.Current()))
            if mk.IsDone():
                sol = cq.Shape.cast(mk.Solid())
                if sol.Volume() < 0:
                    sol = cq.Shape.cast(mk.Solid().Reversed())
                return sol
    except Exception:
        pass
    return cq.Shape.cast(res)


def read_mesh(path):
    """3DS, OBJ, SketchUp, ArchiCAD -> [(name, vertices in file units, faces)] (kept for a second call)"""
    import pacad_fremd as F
    key = (path, os.path.getmtime(path))
    hit = _MESH_CACHE.get(key)
    if hit is not None:
        return hit
    e = ext_of(path)
    m = {".3ds": F.read_3ds, ".obj": F.read_obj, ".skp": F.read_skp, ".gsm": F.read_gsm}[e](path)
    _MESH_CACHE.clear()
    _MESH_CACHE[key] = m
    return m


def mesh_size(meshes):
    xs = [v for m in meshes for v in m[1]]
    if not xs:
        return (0.0, 0.0, 0.0)
    return tuple(max(p[i] for p in xs) - min(p[i] for p in xs) for i in range(3))


def mesh_units_guess(path, meshes=None):
    """-> mm per file unit. SketchUp: inch, ArchiCAD: metre; 3DS / OBJ have no unit: an ArchiCAD object of the
    same name beside it gives the true size, otherwise the size decides (small numbers metre, middle inch, else mm)"""
    e = ext_of(path)
    if e == ".skp":
        return 25.4
    if e == ".gsm":
        return 1000.0
    meshes = meshes if meshes is not None else read_mesh(path)
    d = max(mesh_size(meshes) or (0,))
    stem = os.path.splitext(path)[0]
    for g in (stem + ".gsm", stem + ".GSM"):
        if os.path.isfile(g) and d > 0:
            try:
                dg = max(mesh_size(__import__("pacad_fremd").read_gsm(g)))
                if dg > 0:
                    k = dg * 1000.0 / d
                    u = min((u for _n, u in MESH_UNITS), key=lambda u: abs(math.log(u / k)))
                    return u if abs(math.log(u / k)) < 0.02 else k
            except Exception:
                pass
    if d <= 0:
        return 1.0
    if d < 10:
        return 1000.0
    if d < 100:
        return 25.4
    return 1.0


def read_3d(path):
    check_supported(path)
    e = ext_of(path)
    if e in MESH_EXT:
        import pacad_fremd as F
        meshes = read_mesh(path)
        k = FREMD_SCALE.pop(path, None) or mesh_units_guess(path, meshes)
        comp, _ns = F.build_shape(meshes, k)
        return cq.Shape.cast(comp)
    if e == ".ipt":
        return read_inventor_part(path)
    if e in (".step", ".stp"):
        return cq.importers.importStep(path).val() if True else None
    if e in (".brep", ".brp"):
        return cq.importers.importBrep(path).val()
    if e in (".iges", ".igs"):
        from OCP.IGESControl import IGESControl_Reader
        rd = IGESControl_Reader()
        if rd.ReadFile(path) != 1:
            raise IOError2("IGES-Datei nicht lesbar")
        rd.TransferRoots()
        return _sew(rd.OneShape())
    if e == ".stl":
        from OCP.StlAPI import StlAPI_Reader
        from OCP.TopoDS import TopoDS_Shape
        from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
        from OCP.TopoDS import TopoDS
        from OCP.TopAbs import TopAbs_SHELL
        from OCP.TopExp import TopExp_Explorer
        shp = TopoDS_Shape()
        if not StlAPI_Reader().Read(shp, path):
            raise IOError2("STL-Datei nicht lesbar")
        return _sew(shp)
    raise IOError2("Format %s kann nicht als 3D-Modell gelesen werden" % e)


def read_inventor_part(path):
    """Autodesk Inventor part (*.ipt) -> shape (all bodies). Needs no Inventor."""
    import pacad_ipt as IPT
    try:
        info = IPT.convert_parts([path])[os.path.abspath(path)]
    except IPT.IptError as e:
        raise IOError2(str(e))
    if info.get("error"):
        raise IOError2("Inventor-Bauteil nicht lesbar:\n%s" % info["error"])
    if not info.get("brep"):
        raise IOError2("In der Inventor-Datei ist kein Körper gespeichert.")
    return cq.importers.importBrep(info["brep"]).val()


def import_all_solids(path):
    """Read 3D file; merge several bodies into one compound."""
    check_supported(path)
    e = ext_of(path)
    if e == ".ipt":
        return read_inventor_part(path)
    if e in (".step", ".stp"):
        wp = cq.importers.importStep(path)
        vals = wp.vals()
        if len(vals) == 1:
            return vals[0]
        return cq.Compound.makeCompound(vals)
    return read_3d(path)


def write_3d_cad(shape, path, dwg_version="R2018", oda=None):
    """3D model as AutoCAD drawing: one MESH per solid on layer 3D-Modell (units mm).
    Opens in AutoCAD / DWG viewers as 3D body (mesh)."""
    import ezdxf
    doc = ezdxf.new("R2018", setup=True)
    doc.units = ezdxf.units.MM
    doc.layers.add("3D-Modell", color=8)
    msp = doc.modelspace()
    solids = shape.Solids() if hasattr(shape, "Solids") else [shape]
    if not solids:
        solids = [shape]
    for k, sol in enumerate(solids, 1):
        vs, tris = sol.tessellate(0.05, 0.2)
        if not tris:
            continue
        # one layer per body: bodies stay separate when the DWG is opened again
        ly = "3D-Modell" if len(solids) == 1 else "3D-Modell-%d" % k
        if ly not in doc.layers:
            doc.layers.add(ly, color=8)
        mesh = msp.add_mesh(dxfattribs={"layer": ly})
        with mesh.edit_data() as md:
            md.vertices = [v.toTuple() for v in vs]
            md.faces = [tuple(t) for t in tris]
    if ext_of(path) == ".dwg":
        write_dwg(doc, path, dwg_version, oda)
    else:
        doc.saveas(path)


def write_3d(shape, path, dwg_version="R2018", oda=None):
    e = ext_of(path)
    if e in (".dwg", ".dxf"):
        return write_3d_cad(shape, path, dwg_version, oda)
    if e in (".step", ".stp"):
        cq.exporters.export(shape, path, cq.exporters.ExportTypes.STEP)
    elif e == ".stl":
        cq.exporters.export(shape, path, cq.exporters.ExportTypes.STL, tolerance=0.05, angularTolerance=0.1)
    elif e in (".brep", ".brp"):
        shape.exportBrep(path)
    elif e in (".iges", ".igs"):
        from OCP.IGESControl import IGESControl_Writer
        w = IGESControl_Writer("MM", 0)
        w.AddShape(shape.wrapped)
        w.ComputeModel()
        if not w.Write(path):
            raise IOError2("IGES konnte nicht geschrieben werden")
    elif e == ".3mf":
        cq.exporters.export(shape, path, cq.exporters.ExportTypes.THREEMF, tolerance=0.05, angularTolerance=0.1)
    elif e == ".amf":
        cq.exporters.export(shape, path, cq.exporters.ExportTypes.AMF, tolerance=0.05, angularTolerance=0.1)
    elif e == ".wrl":
        cq.exporters.export(shape, path, cq.exporters.ExportTypes.VRML, tolerance=0.05, angularTolerance=0.1)
    else:
        raise IOError2("Zielformat %s für 3D nicht möglich" % e)


def convert(src, dst, dwg_version="R2018", oda=None):
    """Convert any supported file to any compatible target format."""
    check_supported(src)
    es, ed = ext_of(src), ext_of(dst)
    if es in IN_3D:
        if ed in OUT_3D:
            write_3d(import_all_solids(src), dst)
            return "3D"
        raise IOError2("Ein 3D-Modell kann nicht direkt nach %s gewandelt werden.\n"
                       "Dafür in PA CAD öffnen und eine Zeichnung ableiten." % ed)
    if es in IN_2D:
        if ed in OUT_2D:
            write_2d(read_2d(src, oda), dst, dwg_version, oda)
            return "2D"
        raise IOError2("Eine 2D-Zeichnung kann nicht nach %s gewandelt werden." % ed)
    raise IOError2("Quellformat %s wird nicht unterstützt." % es)


# --------------------------------------------------------------------------
# v7.4.5: PDF pages as pictures (pypdfium2 - beside the program in 'pylib' or installed)
# --------------------------------------------------------------------------
def pdf_pages(path, dpi=150, pages=None):
    """-> [(picture file, width mm, height mm)] - one per page (all or the numbers in pages, from 0)"""
    try:
        import pypdfium2 as pdfium
    except Exception:
        raise IOError2("Zum Öffnen von PDF fehlt der PDF-Leser (pypdfium2). Bitte Setup 7.4.5 oder neuer ausführen.")
    import hashlib
    d = os.path.join(os.path.expanduser("~"), ".pa_cad", "bilder")
    os.makedirs(d, exist_ok=True)
    st = os.stat(path)
    key = hashlib.sha1(("%s|%s|%s|%s" % (os.path.abspath(path), st.st_size, st.st_mtime, dpi)).encode("utf-8")).hexdigest()[:16]
    pdf = pdfium.PdfDocument(path)
    out = []
    try:
        for i in range(len(pdf)):
            if pages is not None and i not in pages:
                continue
            page = pdf[i]
            w, h = page.get_size()
            fn = os.path.join(d, "pdf_%s_%03d.png" % (key, i + 1))
            if not os.path.isfile(fn):
                img = page.render(scale=dpi / 72.0).to_pil()
                img.save(fn)
            out.append((fn, w * 25.4 / 72.0, h * 25.4 / 72.0))
    finally:
        try:
            pdf.close()
        except Exception:
            pass
    return out


def pdf_count(path):
    try:
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(path)
        n = len(pdf)
        pdf.close()
        return n
    except Exception:
        return 0
