# ==========================================================================
# PA CAD - pacad_link.py
# Version : 5.3.1
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Schnittstellen - PA Rechnung (Kalkulationsblock / Brueckendatei /
#           Stueckliste CSV) und Handy (Web-App vom PC im WLAN)
# ==========================================================================
import os
import io
import csv
import json
import math
import socket
import secrets
import datetime
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import pacad_model as M

VERSION = "5.3.1"
APP = "PA CAD"

# --------------------------------------------------------------------------
# PA Rechnung
# --------------------------------------------------------------------------
PA_DEFAULT = {
    "stueck": 1, "verschnitt": 10.0,
    "min_zuschnitt": 5.0, "min_bohrung": 2.0, "min_schweiss": 12.0, "min_ruest": 15.0, "min_kanten": 2.0,
    "arbeit": [["Konstruktion / Zeichnung", 0.0], ["Oberfläche / Lackieren", 0.0]],
    "preise": {},
    "projekt": {"titel": "", "nr": "", "kunde": "", "pa_projekt_id": None},
    "ordner": "", "auto": True, "bruecke": "",
}


def pa_settings(doc):
    """Settings dict stored in the document (filled with defaults, updated in place)."""
    cfg = doc.meta.get("pa")
    if not isinstance(cfg, dict):
        cfg = {}
        doc.meta["pa"] = cfg
    for k, v in json.loads(json.dumps(PA_DEFAULT)).items():
        if k == "projekt":
            cur = cfg.get("projekt") or {}
            for kk, vv in v.items():
                cur.setdefault(kk, vv)
            cfg["projekt"] = cur
        else:
            cfg.setdefault(k, v)
    return cfg


def _q4(h):
    return math.ceil(h * 4 - 1e-9) / 4.0


def _prof_name(f, v, mat):
    return "%s %s" % (M.preset_name(f["type"], v, mat) or M.profile_label(f["type"], v), mat)


def kalkulation(doc, mp):
    """Build the calculation block (same layout PA Rechnung reads from PA Schematic)."""
    cfg = pa_settings(doc)
    env, _vals, _err = doc.eval_params()
    b = M.Builder(doc)
    mat_name = doc.meta.get("werkstoff", M.DEFAULT_MATERIAL)
    mat = doc.material()
    n = max(1, int(cfg.get("stueck", 1)))
    waste = 1.0 + float(cfg.get("verschnitt", 0)) / 100.0
    groups = {}
    prof_mass = 0.0
    cuts = holes = bodies = 0
    frame_members = {}
    sheets = {}
    bends = 0
    if any(f["type"] in ("Gestell", "Blechteil") and not f.get("suppressed") for f in doc.features):
        try:
            b.rebuild()
            for bd in b.bodies:
                if bd.get("frame"):
                    frame_members.setdefault(bd["idx"], []).append(bd)
            sheets = dict(getattr(b, "sheet_info", {}) or {})
        except Exception:
            pass
    for fi, f in enumerate(doc.features):
        if f.get("suppressed"):
            continue
        if f["type"] == "Blechteil":
            si = sheets.get(f["name"])
            if si:
                name = "Blech %g mm %s" % (si["t"], mat_name)
                w, h = si["size"]
                groups.setdefault(("__blech__", name), []).append((w, h, si["area"]))
                prof_mass += si["area"] * si["t"] * mat["rho"] * 1e-6
                bends += len(si["bends"])
                cuts += 1
                bodies += 1
            continue
        if f["type"] == "Gestell":
            for bd in frame_members.get(fi, []):
                pv = bd["pv"]
                name = "%s %s" % (M.preset_name(bd["type"], pv, mat_name) or M.profile_label(bd["type"], pv), mat_name)
                groups.setdefault(name, []).append(pv["L"])
                try:
                    prof_mass += M.section_properties(bd["type"], pv)["A"] * pv["L"] * mat["rho"] * 1e-6
                except Exception:
                    pass
                cuts += 1
                bodies += 1
            continue
        spec = M.FEATURE_TYPES[f["type"]]
        try:
            v = b._values(f, env)
        except Exception:
            continue
        if spec.get("profile") and f.get("op", "Vereinigen") in ("Vereinigen", "Neuer Koerper"):
            name = _prof_name(f, v, mat_name)
            groups.setdefault(name, []).append(v["L"])
            try:
                sec = M.section_properties(f["type"], v)
                prof_mass += sec["A"] * v["L"] * mat["rho"] * 1e-6
            except Exception:
                pass
            cuts += 1
            bodies += 1
        elif f["type"] == "Muster":
            rf = next((x for x in doc.features if x["name"] == v["ref"]), None)
            extra = max(0, int(round(v["n"])) - 1)
            if rf is not None and extra:
                rs = M.FEATURE_TYPES[rf["type"]]
                try:
                    rv = b._values(rf, env)
                except Exception:
                    continue
                if rs.get("profile") and rf.get("op", "Vereinigen") in ("Vereinigen", "Neuer Koerper"):
                    groups.setdefault(_prof_name(rf, rv, mat_name), []).extend([rv["L"]] * extra)
                    try:
                        prof_mass += M.section_properties(rf["type"], rv)["A"] * rv["L"] * mat["rho"] * 1e-6 * extra
                    except Exception:
                        pass
                    cuts += extra
                    bodies += extra
                elif rf["type"] == "Bohrung":
                    holes += extra * max(1, int(round(rv["nx"]))) * max(1, int(round(rv["ny"])))
                elif rf["type"] == "Langloch":
                    holes += extra
                elif rs["solid"] and "fixed_op" not in rs and rf.get("op", "Vereinigen") in ("Vereinigen", "Neuer Koerper"):
                    cuts += extra
                    bodies += extra
        elif f["type"] == "Bohrung":
            holes += max(1, int(round(v["nx"]))) * max(1, int(round(v["ny"])))
        elif f["type"] == "Langloch":
            holes += 1
        elif spec["solid"] and "fixed_op" not in spec and f.get("op", "Vereinigen") in ("Vereinigen", "Neuer Koerper"):
            bodies += 1
            cuts += 1
    prices = cfg.get("preise") or {}
    znr = doc.meta.get("zeichnungsnr", "")
    pos = []
    sheet_groups = {k[1]: v for k, v in groups.items() if isinstance(k, tuple)}
    groups = {k: v for k, v in groups.items() if not isinstance(k, tuple)}
    for i, (name, lens) in enumerate(sorted(groups.items())):
        total = sum(lens) / 1000.0 * waste * n
        descr = "%d Zuschnitt(e): %s mm, inkl. %g %% Verschnitt" % (
            len(lens) * n, ", ".join("%g" % l for l in lens), cfg.get("verschnitt", 0))
        pos.append({"art": "geraet", "nr": "%s-%02d" % (znr, i + 1), "name": name, "descr": descr[:200],
                    "qty": round(total, 2), "unit": "m", "ek": round(float(prices.get(name, 0) or 0), 2)})
    for name, parts in sorted(sheet_groups.items()):
        m2 = sum(w * h for w, h, _a in parts) / 1e6 * waste * n
        descr = "%d Zuschnitt(e) aus der Abwicklung: %s mm, inkl. %g %% Verschnitt" % (
            len(parts) * n, ", ".join("%gx%g" % (round(w, 1), round(h, 1)) for w, h, _a in parts), cfg.get("verschnitt", 0))
        pos.append({"art": "geraet", "nr": "%s-%02d" % (znr, len(pos) + 1), "name": name, "descr": descr[:200],
                    "qty": round(m2, 3), "unit": "m²", "ek": round(float(prices.get(name, 0) or 0), 2)})
    total_mass = mp["mass_kg"] if mp else 0.0
    rest = total_mass - prof_mass
    if rest > 0.005:
        name = "Blech / Flachmaterial %s" % mat_name
        pos.append({"art": "geraet", "nr": "%s-%02d" % (znr, len(pos) + 1), "name": name,
                    "descr": "Zuschnittmasse inkl. %g %% Verschnitt" % cfg.get("verschnitt", 0),
                    "qty": round(rest * waste * n, 2), "unit": "kg",
                    "ek": round(float(prices.get(name, 0) or 0), 2)})
    arb = []
    if cfg.get("min_ruest"):
        arb.append({"bez": "Rüsten / Vorbereiten", "std": _q4(cfg["min_ruest"] / 60.0)})
    if cuts and cfg.get("min_zuschnitt"):
        arb.append({"bez": "Zuschnitt (%d Teile)" % (cuts * n), "std": _q4(cuts * n * cfg["min_zuschnitt"] / 60.0)})
    if bends:
        arb.append({"bez": "Kanten / Biegen (%d Biegungen)" % (bends * n),
                    "std": _q4(bends * n * float(cfg.get("min_kanten", 2) or 2) / 60.0)})
    if holes and cfg.get("min_bohrung"):
        arb.append({"bez": "Bohren / Langlöcher (%d Stk)" % (holes * n), "std": _q4(holes * n * cfg["min_bohrung"] / 60.0)})
    joints = max(0, bodies - 1)
    if joints and cfg.get("min_schweiss"):
        arb.append({"bez": "Schweißen / Fügen (%d Verbindungen)" % (joints * n),
                    "std": _q4(joints * n * cfg["min_schweiss"] / 60.0)})
    for bez, h in cfg.get("arbeit") or []:
        try:
            h = float(h)
        except Exception:
            h = 0.0
        if bez and h:
            arb.append({"bez": str(bez), "std": h})
    pr = cfg["projekt"]
    return {
        "format": "PA-CAD-Kalkulation", "version": 1, "programm": "%s %s" % (APP, VERSION),
        "stand": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "projekt": {"titel": pr.get("titel") or doc.meta.get("benennung", ""), "nr": pr.get("nr", ""),
                    "kunde": pr.get("kunde", ""), "zeichnung": znr, "rev": "",
                    "pa_projekt_id": pr.get("pa_projekt_id")},
        "stueck": n, "masse_kg": round(total_mass, 3), "werkstoff": mat_name,
        "positionen": pos, "arbeit": arb,
    }


def write_bridge(doc, mp, path):
    """Bridge file that PA Rechnung (module AV-Planung, from v4.10.0) can read today:
    it only evaluates the block 'pa_rechnung' with format 'PA-Schematic-Kalkulation'."""
    blk = kalkulation(doc, mp)
    compat = dict(blk)
    compat["format"] = "PA-Schematic-Kalkulation"
    data = {"format": "PA-CAD-Bruecke", "version": 1, "quelle": "%s %s" % (APP, VERSION),
            "hinweis": "Brueckendatei fuer PA Rechnung - nicht in PA Schematic bearbeiten",
            "pa_rechnung": compat}
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, path)
    return blk


def bridge_path_for(doc, folder):
    base = (doc.meta.get("zeichnungsnr") or "Bauteil").replace(" ", "_")
    plan = os.path.join(folder, "Planung")
    os.makedirs(plan, exist_ok=True)
    return os.path.join(plan, base + "_PA_CAD.paschem")


def write_bom_csv(doc, mp, path):
    blk = kalkulation(doc, mp)
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Pos", "Artikelnummer", "Benennung", "Beschreibung", "Menge", "Einheit", "EK", "Summe"])
        for i, p in enumerate(blk["positionen"], 1):
            w.writerow([i, p["nr"], p["name"], p["descr"], ("%.2f" % p["qty"]).replace(".", ","), p["unit"],
                        ("%.2f" % p["ek"]).replace(".", ","), ("%.2f" % (p["qty"] * p["ek"])).replace(".", ",")])
        w.writerow([])
        w.writerow(["", "", "Arbeit", "", "Stunden"])
        for a in blk["arbeit"]:
            w.writerow(["", "", a["bez"], "", ("%.2f" % a["std"]).replace(".", ",")])
    return blk


# --------------------------------------------------------------------------
# Mesh for the phone viewer
# --------------------------------------------------------------------------
def mesh_data(shape, tol=None):
    """Flat triangles with per-triangle normals plus edge segments."""
    if shape is None:
        return {"v": [], "n": [], "e": [], "bb": [0, 0, 0, 1, 1, 1]}
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GCPnts import GCPnts_QuasiUniformDeflection
    bb = shape.BoundingBox()
    diag = max(bb.DiagonalLength, 1.0)
    tol = tol or diag * 0.002
    V, N = [], []
    for face in shape.Faces():
        try:
            verts, tris = face.tessellate(tol, 0.3)
        except Exception:
            continue
        for a, b, c in tris:
            p1, p2, p3 = verts[a], verts[b], verts[c]
            ux, uy, uz = p2.x - p1.x, p2.y - p1.y, p2.z - p1.z
            vx, vy, vz = p3.x - p1.x, p3.y - p1.y, p3.z - p1.z
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            for p in (p1, p2, p3):
                V += [round(p.x, 3), round(p.y, 3), round(p.z, 3)]
                N += [round(nx / L, 3), round(ny / L, 3), round(nz / L, 3)]
    E = []
    for e in shape.Edges():
        try:
            c = BRepAdaptor_Curve(e.wrapped)
            d = GCPnts_QuasiUniformDeflection(c, tol)
            pts = [d.Value(i) for i in range(1, d.NbPoints() + 1)]
            for i in range(len(pts) - 1):
                E += [round(pts[i].X(), 3), round(pts[i].Y(), 3), round(pts[i].Z(), 3),
                      round(pts[i + 1].X(), 3), round(pts[i + 1].Y(), 3), round(pts[i + 1].Z(), 3)]
        except Exception:
            continue
    return {"v": V, "n": N, "e": E,
            "bb": [bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax]}


# --------------------------------------------------------------------------
# Phone web app
# --------------------------------------------------------------------------
def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
    except Exception:
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except Exception:
            ip = "127.0.0.1"
    finally:
        s.close()
    return ip


PAGE = r"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#1b202b">
<title>PA CAD</title><style>
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#1b202b;color:#e8ecf3;font-family:-apple-system,Segoe UI,Roboto,sans-serif}
header{background:#3c4860;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #0a84ff}
header b{font-size:17px}header span{font-size:12px;color:#c7ccd6}
nav{display:flex;background:#232a38}nav button{flex:1;padding:12px 4px;background:none;border:0;color:#aab2c0;font-size:14px;border-bottom:3px solid transparent}
nav button.on{color:#fff;border-bottom-color:#0a84ff}
section{display:none;height:calc(100% - 96px);overflow:auto}section.on{display:block}
canvas{width:100%;height:100%;display:block;touch-action:none}section:not(.on) canvas{display:none}
.card{background:#232a38;margin:10px;padding:12px;border-radius:12px}
.row{display:flex;align-items:center;gap:8px;padding:7px 0;border-bottom:1px solid #323b4d}.row:last-child{border:0}
.row label{flex:1;font-size:14px}.row small{color:#8e96a6;display:block}
.row input{width:110px;background:#1b202b;color:#fff;border:1px solid #46506a;border-radius:8px;padding:8px;font-size:15px;text-align:right}
.row .v{color:#30d158;min-width:70px;text-align:right;font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;font-size:13px}td,th{padding:6px 4px;border-bottom:1px solid #323b4d;text-align:left}td.r,th.r{text-align:right}
a.btn,button.btn{display:block;text-align:center;background:#0a84ff;color:#fff;text-decoration:none;padding:12px;border-radius:10px;margin:8px 10px;border:0;font-size:15px}
a.btn.g{background:#3c4860}img{width:100%;height:auto;display:block;background:#fff;border-radius:8px}
.err{color:#ff453a}.ok{color:#30d158}h3{margin:4px 0 8px;font-size:15px;color:#c7ccd6}
#vb{position:absolute;right:10px;top:106px;display:flex;flex-direction:column;gap:6px}
#vb button{background:#3c4860cc;color:#fff;border:0;border-radius:8px;padding:8px 10px;font-size:13px}
</style></head><body>
<header><b id="ttl">PA CAD</b><span><span id="st">verbinde ...</span><button id="app" style="display:none;margin-left:10px;background:#ffffff22;color:#fff;border:0;border-radius:8px;padding:5px 10px;font-size:13px">App</button></span></header>
<nav><button class="on" data-t="t3d">3D</button><button data-t="tpar">Maße</button><button data-t="tdrw">Zeichnung</button><button data-t="tdat">Daten</button></nav>
<section id="t3d" class="on"><canvas id="gl"></canvas><div id="vb"><button data-v="iso">Iso</button><button data-v="front">Vorne</button><button data-v="top">Oben</button><button data-v="left">Links</button></div></section>
<section id="tpar"><div class="card"><h3>Parameter (ändern = Bauteil am PC wird neu berechnet)</h3><div id="pars"></div></div><div class="card"><h3>Features</h3><div id="feats"></div></div></section>
<section id="tdrw"><div class="card"><img id="dimg" alt="Zeichnung"></div><a class="btn" id="dpdf">Zeichnung als PDF</a><a class="btn g" id="dstep">3D-Modell STEP</a><a class="btn g" id="dstl">3D-Modell STL</a></section>
<section id="tdat"><div class="card"><h3>Physik</h3><table id="phys"></table></div><div class="card"><h3>Teile (Körper)</h3><table id="parts"></table></div><div class="card"><h3>Stückliste / Kalkulation (PA Rechnung)</h3><table id="bom"></table></div></section>
<script>
const K=new URLSearchParams(location.search).get('k')||'';const q=p=>p+(p.includes('?')?'&':'?')+'k='+K;
let ver=-1,mesh=null,gl,prog,lprog,bufV,bufN,bufE,nV=0,nE=0,rot=[-1.0,0.6],dist=3,cen=[0,0,0],rad=1,pan=[0,0];
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{document.querySelectorAll('nav button,section').forEach(x=>x.classList.remove('on'));b.classList.add('on');document.getElementById(b.dataset.t).classList.add('on');if(b.dataset.t=='t3d')resize();if(b.dataset.t=='tdrw')document.getElementById('dimg').src=q('/drawing.png?v='+ver)});
document.getElementById('dpdf').href=q('/drawing.pdf');document.getElementById('dstep').href=q('/model.step');document.getElementById('dstl').href=q('/model.stl');
const nf=(v,d=2)=>Number(v).toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});
function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o}
function mk(vs,fs){const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,vs));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);return p}
function initGL(){const c=document.getElementById('gl');gl=c.getContext('webgl',{antialias:true});
prog=mk('attribute vec3 p;attribute vec3 n;uniform mat4 m;uniform mat3 r;varying float l;void main(){vec3 nn=normalize(r*n);l=0.35+0.65*abs(dot(nn,normalize(vec3(0.3,0.5,0.8))));gl_Position=m*vec4(p,1.0);}','precision mediump float;varying float l;void main(){gl_FragColor=vec4(vec3(0.72,0.76,0.82)*l,1.0);}');
lprog=mk('attribute vec3 p;uniform mat4 m;void main(){gl_Position=m*vec4(p,1.0);gl_Position.z-=0.0008*gl_Position.w;}','precision mediump float;void main(){gl_FragColor=vec4(0.05,0.06,0.09,1.0);}');
bufV=gl.createBuffer();bufN=gl.createBuffer();bufE=gl.createBuffer();
let pts={},pd=0;c.addEventListener('pointerdown',e=>{pts[e.pointerId]=[e.clientX,e.clientY];c.setPointerCapture(e.pointerId)});
c.addEventListener('pointerup',e=>{delete pts[e.pointerId];pd=0});c.addEventListener('pointercancel',e=>{delete pts[e.pointerId];pd=0});
c.addEventListener('pointermove',e=>{if(!pts[e.pointerId])return;const o=pts[e.pointerId],ids=Object.keys(pts);
if(ids.length==1){rot[0]+=(e.clientX-o[0])*0.008;rot[1]+=(e.clientY-o[1])*0.008;rot[1]=Math.max(-1.55,Math.min(1.55,rot[1]))}
else if(ids.length==2){const a=pts[ids[0]],b=pts[ids[1]];const d0=Math.hypot(a[0]-b[0],a[1]-b[1]);pts[e.pointerId]=[e.clientX,e.clientY];const a2=pts[ids[0]],b2=pts[ids[1]];const d1=Math.hypot(a2[0]-b2[0],a2[1]-b2[1]);if(d0>0)dist*=d0/d1;pan[0]+=(e.clientX-o[0])*0.5/c.clientWidth*dist;pan[1]-=(e.clientY-o[1])*0.5/c.clientHeight*dist}
pts[e.pointerId]=[e.clientX,e.clientY];draw()});
c.addEventListener('wheel',e=>{dist*=e.deltaY>0?1.1:0.9;draw();e.preventDefault()},{passive:false});
document.querySelectorAll('#vb button').forEach(b=>b.onclick=()=>{const v={iso:[-0.8,0.55],front:[0,0],top:[0,1.5707],left:[1.5707,0]}[b.dataset.v];rot=v.slice();pan=[0,0];dist=3;draw()});
window.addEventListener('resize',resize);resize()}
function resize(){const c=document.getElementById('gl');const r=window.devicePixelRatio||1;c.width=c.clientWidth*r;c.height=c.clientHeight*r;draw()}
function mul(a,b){const o=new Array(16).fill(0);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)o[j*4+i]+=a[k*4+i]*b[j*4+k];return o}
function draw(){if(!gl||!document.getElementById('t3d').classList.contains('on'))return;const c=gl.canvas;gl.viewport(0,0,c.width,c.height);gl.clearColor(0.106,0.125,0.169,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);if(!nV)return;gl.enable(gl.DEPTH_TEST);
const ca=Math.cos(rot[0]),sa=Math.sin(rot[0]),cb=Math.cos(rot[1]),sb=Math.sin(rot[1]);
// model Z up: rotate about Z (azimuth), then tilt
const Rz=[ca,sa,0,0,-sa,ca,0,0,0,0,1,0,0,0,0,1];
const Rx=[1,0,0,0,0,sb,-cb,0,0,cb,sb,0,0,0,0,1];
const s=1/rad,T=[s,0,0,0,0,s,0,0,0,0,s,0,-cen[0]*s,-cen[1]*s,-cen[2]*s,1];
let R=mul(Rx,Rz);const asp=c.width/c.height,z=1/(dist*0.55);
const P=[z/Math.max(asp,1),0,0,0,0,z*Math.min(asp,1),0,0,0,0,-0.2,0,pan[0]*z,pan[1]*z,0,1];
const Mx=mul(P,mul(R,T));
gl.useProgram(prog);gl.uniformMatrix4fv(gl.getUniformLocation(prog,'m'),false,new Float32Array(Mx));
gl.uniformMatrix3fv(gl.getUniformLocation(prog,'r'),false,new Float32Array([R[0],R[1],R[2],R[4],R[5],R[6],R[8],R[9],R[10]]));
let a=gl.getAttribLocation(prog,'p');gl.bindBuffer(gl.ARRAY_BUFFER,bufV);gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,0,0);
let b=gl.getAttribLocation(prog,'n');gl.bindBuffer(gl.ARRAY_BUFFER,bufN);gl.enableVertexAttribArray(b);gl.vertexAttribPointer(b,3,gl.FLOAT,false,0,0);
gl.drawArrays(gl.TRIANGLES,0,nV);gl.disableVertexAttribArray(b);
gl.useProgram(lprog);gl.uniformMatrix4fv(gl.getUniformLocation(lprog,'m'),false,new Float32Array(Mx));
a=gl.getAttribLocation(lprog,'p');gl.bindBuffer(gl.ARRAY_BUFFER,bufE);gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,0,0);gl.drawArrays(gl.LINES,0,nE)}
async function loadMesh(){const m=await (await fetch(q('/api/mesh'))).json();gl.bindBuffer(gl.ARRAY_BUFFER,bufV);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(m.v),gl.STATIC_DRAW);gl.bindBuffer(gl.ARRAY_BUFFER,bufN);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(m.n),gl.STATIC_DRAW);gl.bindBuffer(gl.ARRAY_BUFFER,bufE);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(m.e),gl.STATIC_DRAW);nV=m.v.length/3;nE=m.e.length/3;const b=m.bb;cen=[(b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2];rad=Math.max(1,Math.hypot(b[3]-b[0],b[4]-b[1],b[5]-b[2])/2);draw()}
function fill(s){document.getElementById('ttl').textContent=s.name+' · '+s.znr;
document.getElementById('pars').innerHTML=s.params.map((p,i)=>`<div class="row"><label>${p.name}<small>${p.comment||''}</small></label><input data-n="${p.name}" value="${p.expr}" inputmode="text"><span class="v">${p.error?'<span class=err>Fehler</span>':nf(p.value,2)}</span></div>`).join('')||'<small>keine Parameter</small>';
document.querySelectorAll('#pars input').forEach(i=>i.onchange=async()=>{document.getElementById('st').textContent='rechne ...';const r=await fetch(q('/api/param'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:i.dataset.n,expr:i.value})});const j=await r.json();if(!j.ok)alert(j.error||'Fehler');poll(true)});
document.getElementById('feats').innerHTML=s.features.map(f=>`<div class="row"><label>${f.name}<small>${f.type}</small></label><span class="${f.error?'err':'ok'}">${f.suppressed?'aus':(f.error?'Fehler':'ok')}</span></div>`).join('');
const p=s.physics;document.getElementById('phys').innerHTML=p?[['Werkstoff',s.material],['Masse',nf(p.mass_kg,3)+' kg'],['Volumen',nf(p.volume_mm3/1000,2)+' cm³'],['Oberfläche',nf(p.area_mm2/100,2)+' cm²'],['Abmessungen',nf(p.bbox[3]-p.bbox[0],1)+' × '+nf(p.bbox[4]-p.bbox[1],1)+' × '+nf(p.bbox[5]-p.bbox[2],1)+' mm'],['Schwerpunkt',nf(p.center[0],1)+' / '+nf(p.center[1],1)+' / '+nf(p.center[2],1)+' mm']].map(r=>`<tr><td>${r[0]}</td><td class=r>${r[1]}</td></tr>`).join(''):'<tr><td>kein Körper</td></tr>';
document.getElementById('parts').innerHTML='<tr><th>Pos</th><th>Teil</th><th class=r>Stk</th><th class=r>Länge</th><th class=r>kg</th></tr>'+(s.parts||[]).map(x=>`<tr><td>${x.pos}</td><td>${x.name}<br><small style="color:#8e96a6">${x.descr}</small></td><td class=r>${x.qty}</td><td class=r>${nf(x.length,0)}</td><td class=r>${nf(x.mass*x.qty,2)}</td></tr>`).join('');const b=s.bom;document.getElementById('bom').innerHTML='<tr><th>Position</th><th class=r>Menge</th><th class=r>EK</th></tr>'+b.positionen.map(x=>`<tr><td>${x.name}<br><small style="color:#8e96a6">${x.descr}</small></td><td class=r>${nf(x.qty,2)} ${x.unit}</td><td class=r>${nf(x.ek,2)}</td></tr>`).join('')+b.arbeit.map(x=>`<tr><td>${x.bez}</td><td class=r>${nf(x.std,2)} h</td><td></td></tr>`).join('')}
async function poll(force){try{const s=await (await fetch(q('/api/state'))).json();if(s.error){document.getElementById('st').textContent=s.error;return}
document.getElementById('st').textContent='verbunden · v'+s.app;if(force||s.ver!=ver){ver=s.ver;fill(s);await loadMesh();if(document.getElementById('tdrw').classList.contains('on'))document.getElementById('dimg').src=q('/drawing.png?v='+ver)}}catch(e){document.getElementById('st').textContent='keine Verbindung zum PC'}}
const APPB=window.webkit&&window.webkit.messageHandlers&&window.webkit.messageHandlers.pa;if(APPB){const ab=document.getElementById('app');ab.style.display='inline-block';ab.onclick=()=>APPB.postMessage({cmd:'settings'})}
initGL();poll(true);setInterval(poll,3000);if(location.hash){const hb=document.querySelector('nav button[data-t="'+location.hash.slice(1)+'"]');if(hb)hb.click()}
</script></body></html>"""


class MobileServer:
    """HTTP server for the phone. 'host' must provide thread-safe callables:
    state() -> dict, mesh() -> dict, set_param(name, expr) -> (ok, error),
    drawing(kind) -> bytes, model(ext) -> bytes"""

    def __init__(self, host, port=8765, token=None):
        self.host = host
        self.port = port
        self.token = token or secrets.token_hex(3)      # kept by the program, so the iPhone app stays connected
        self.httpd = None
        self.thread = None

    def url(self):
        return "http://%s:%d/?k=%s" % (local_ip(), self.port, self.token)

    def running(self):
        return self.httpd is not None

    def start(self):
        if self.httpd:
            return
        srv = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _send(self, code, body, ctype="application/json", extra=None):
                if isinstance(body, (dict, list)):
                    body = json.dumps(body, ensure_ascii=False).encode("utf-8")
                elif isinstance(body, str):
                    body = body.encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)

            def _auth(self, qs):
                return qs.get("k", [""])[0] == srv.token

            def do_GET(self):
                u = urlparse(self.path)
                qs = parse_qs(u.query)
                try:
                    if u.path == "/":
                        if not self._auth(qs):
                            return self._send(403, "<h3>PA CAD: Zugriff nur mit dem Link/QR-Code aus dem Programm.</h3>",
                                              "text/html; charset=utf-8")
                        return self._send(200, PAGE, "text/html; charset=utf-8")
                    if not self._auth(qs):
                        return self._send(403, {"error": "kein Zugriff"})
                    if u.path == "/api/state":
                        return self._send(200, srv.host.state())
                    if u.path == "/api/mesh":
                        return self._send(200, srv.host.mesh())
                    if u.path == "/drawing.png":
                        return self._send(200, srv.host.drawing("png"), "image/png")
                    if u.path == "/drawing.pdf":
                        return self._send(200, srv.host.drawing("pdf"), "application/pdf",
                                          {"Content-Disposition": 'attachment; filename="Zeichnung.pdf"'})
                    if u.path in ("/model.step", "/model.stl"):
                        ext = u.path.split(".")[-1]
                        return self._send(200, srv.host.model(ext), "application/octet-stream",
                                          {"Content-Disposition": 'attachment; filename="Bauteil.%s"' % ext})
                    return self._send(404, {"error": "nicht gefunden"})
                except Exception as e:
                    try:
                        self._send(500, {"error": str(e)})
                    except Exception:
                        pass

            def do_POST(self):
                u = urlparse(self.path)
                qs = parse_qs(u.query)
                if not self._auth(qs):
                    return self._send(403, {"error": "kein Zugriff"})
                try:
                    n = int(self.headers.get("Content-Length", "0"))
                    data = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}
                    if u.path == "/api/param":
                        ok, err = srv.host.set_param(str(data.get("name", "")), str(data.get("expr", "")))
                        return self._send(200, {"ok": ok, "error": err})
                    return self._send(404, {"error": "nicht gefunden"})
                except Exception as e:
                    self._send(500, {"ok": False, "error": str(e)})

        last = None
        for port in [self.port] + list(range(8766, 8776)):
            try:
                self.httpd = ThreadingHTTPServer(("0.0.0.0", port), H)
                self.port = port
                break
            except OSError as e:
                last = e
        if not self.httpd:
            raise last
        self.httpd.daemon_threads = True
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None
