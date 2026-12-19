# Windows-Test v1.21.0: Startzeit alt/neu, Geraete-Finder, Uebernehmen, IP-Nachfuehrung, ARP
import sys, os, time, json, subprocess, importlib.util
dst, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
res = []
def C(n, ok, info=""):
    res.append(ok); print(("ok   " if ok else "FAIL ") + n + ("  " + str(info)[:240] if info else ""))
py = sys.executable
# ---- 1) Startzeit: alter Kern 1.20.0 gegen neuen Kern, je 1. und 2. Start
timer = os.path.join(here, "start_timer.py")
def t_start(core, tag):
    r = subprocess.run([py, timer, core, tag], capture_output=True, text=True, timeout=180, cwd=here)
    m = [l for l in r.stdout.splitlines() if l.startswith("ZEIT")]
    a = [l for l in r.stdout.splitlines() if l.startswith("ALLE")]
    ALLE[tag] = float(a[-1].split()[1]) if a else -1
    return float(m[-1].split()[1]) if m else -1, r.stderr[-300:]
ALLE = {}
old = os.path.join(here, "StudioControlApp_v1.20.0_core.py")
new = os.path.join(dst, "StudioControlApp_core.py")
t_old1, e1 = t_start(old, "alt"); t_old2, _ = t_start(old, "alt")
try:
    os.remove(os.path.join(os.environ.get("LOCALAPPDATA", ""), "StudioControlApp", "ui_cache.bin"))
except Exception:
    pass
t_new1, e2 = t_start(new, "neu"); t_new2, _ = t_start(new, "neu")
print("     Startzeit bis Fenster fertig: 1.20.0 = %.2f s / %.2f s   1.21.0 = %.2f s / %.2f s (1. / 2. Start)"
      % (t_old1, t_old2, t_new1, t_new2))
C("Start 1.21.0 schneller als 1.20.0", 0 < t_new2 < t_old2, "%.2f s statt %.2f s" % (t_new2, t_old2))
print("     alle Seiten geladen (2. Start): 1.20.0 = %.2f s   1.21.0 = %.2f s" % (ALLE.get("alt", -1), ALLE.get("neu", -1)))
json.dump({"alt": [t_old1, t_old2], "neu": [t_new1, t_new2], "alle": ALLE.get("neu", -1), "alle_alt": ALLE.get("alt", -1)},
          open(os.path.join(out, "startzeit.json"), "w"))
if t_new1 < 0: print(e2)
# ---- 2) Finder gegen nachgebildete Geraete auf 127.0.0.21..27
import fakes
fakes.start(http=8081)   # Port 80 ist auf dem Windows-Testrechner belegt
os.environ["SC_NF_SUBNETS"] = "127.0.0."
work = os.path.join(out, "finder_app"); os.makedirs(work, exist_ok=True)
sys.argv = [os.path.join(work, "StudioControlApp_Start.py")]
spec = importlib.util.spec_from_file_location("sca", new)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.SPLASH_MIN_S = 0
m.NF_HTTP_PORT = 8081
m.NF_PORTS = m.NF_PORTS + (8081,)
arp = m.nf_arp_table()
C("ARP-Tabelle lesen (arp -a)", len(arp) >= 1, "%d Eintraege, z.B. %s" % (len(arp), list(arp.items())[:2]))
m.pin_set("135790"); m.pin_dialog = lambda *a, **k: "135790"
app = m.StudioApp(); app.update()
_e = time.time() + 30
while (app._pending or app._load_t0 is None) and time.time() < _e:
    app.update(); time.sleep(0.02)
def pump(sec, cond=None):
    end = time.time() + sec
    while time.time() < end:
        app.update(); time.sleep(0.02)
        if cond and cond(): return True
    return False
app.open_finder(); pump(1.5)
dp = app.devices_page
C("Geraete suchen: PIN-Tor offen", app._pin_open)
t0 = time.time()
pump(3, lambda: dp.nf_running)
pump(90, lambda: not dp.nf_running)
found = {(k, h["ip"]): mo for (k, h, p, mo, w, hv) in dp.nf_rows}
print("     " + dp.nf_state.cget("text"))
want = {"fritzbox": "127.0.0.21", "speedport": "127.0.0.22", "clickshare": "127.0.0.23", "beamer": "127.0.0.24",
        "printer": "127.0.0.25", "switch": "127.0.0.26", "touchpanel": "127.0.0.27", "stegos": "127.0.0.27"}
for k, ip in want.items():
    C("erkannt: %s %s" % (k, ip), (k, ip) in found, found.get((k, ip), ""))
for (k, h, p, mo, w, hv) in list(dp.nf_rows):
    if not hv:
        dp.nf_adopt(k, h, p, mo, quiet=True)
pump(5)
for k, ip in want.items():
    mod = app._devmods.get(k)
    t = [m.addr_clean(h) for (h, p) in mod.status_targets()] if mod else []
    C("uebernommen: %s" % k, ip in t, t)
pump(6)
for k in ("fritzbox", "clickshare", "beamer", "touchpanel", "stegos"):
    st = app._tile_info.get(app._devmods[k], ("",))[0]
    C("erreichbar nach Uebernehmen: %s" % k, st == "ok", st)
try:
    from PIL import ImageGrab
    app.update(); ImageGrab.grab().save(os.path.join(out, "3_finder.png"))
except Exception as exc:
    print("     kein Bild:", exc)
mod = app._devmods["beamer"]
m.set_module_addr(mod, "127.0.0.98"); pump(0.5)
app._nf["dev"]["beamer"] = {"ip": "127.0.0.98", "mac": "3c:a6:2f:11:22:33"}
m.nf_arp_table = lambda: {"127.0.0.24": "3c:a6:2f:11:22:33"}
app.check_module(mod); pump(8, lambda: not mod._chk_busy)
app.check_module(mod)
pump(15, lambda: [m.addr_clean(h) for (h, p) in mod.status_targets()] == ["127.0.0.24"])
t = [m.addr_clean(h) for (h, p) in mod.status_targets()]
C("IP-Nachfuehrung per MAC", t == ["127.0.0.24"], t)
C("geraete_netz.json geschrieben", json.load(open(m.nf_cfg_path()))["dev"]["beamer"]["ip"] == "127.0.0.24")
C("UI-Cache-Datei", os.path.exists(m.ui_cache_path()), m.ui_cache_path())
app.main_nb.select(app._ov_page); pump(2)
try:
    from PIL import ImageGrab
    ImageGrab.grab().save(os.path.join(out, "4_uebersicht.png"))
except Exception:
    pass
app._on_close()
print("Finder-Test: %d von %d ok" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
