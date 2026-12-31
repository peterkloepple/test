# PA DJ-Planer - Android  core.py  v0.3.0
# Datenmodell, Lizenzpruefung, Mailversand, Line-up-PDF und WLAN-Abgleich.
# Gleiches SQLite-Schema wie das PC-Programm (PY-DJB), damit der Abgleich 1:1 passt.
# Autor: T. Pfeiffer. ASCII-Kommentare; Oberflaeche mit echten Umlauten.

import os
import re
import ssl
import json
import uuid
import glob
import hmac
import time
import zlib
import socket
import hashlib
import sqlite3
import datetime
import smtplib
import urllib.request
import urllib.error
from email.message import EmailMessage

VERSION = "0.3.0"
APP_NAME = "PA DJ-Planer"

# -- feste, unsichtbare Flyer-/Feedback-Adresse (nicht veraenderbar) -----------
FLYER_MAIL = "peter.kloepple@gmail.com"

FARBEN = ["#D6283A", "#2E8B4A", "#B8600B", "#AF52DE", "#D6336C",
          "#0E8F9C", "#8A6D00", "#5E5CE6", "#B3261E", "#4B6B8A"]

STATUS_TXT = {"gebucht": "gebucht", "angefragt": "angefragt",
              "bestaetigt": "bestätigt", "abgesagt": "abgesagt"}

WOCHENTAG = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def now_iso():
    return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def mail_ok(a):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", (a or "").strip()))


def iso(datum, zeit):
    # "2026-12-31" + "20:00" -> "2026-12-31T20:00"
    return "%sT%s" % (datum, zeit)


def de_date(s):
    try:
        d = datetime.date.fromisoformat((s or "")[:10])
        return "%s %02d.%02d.%04d" % (WOCHENTAG[d.weekday()], d.day, d.month, d.year)
    except Exception:
        return s or ""


def de_time(s):
    return (s or "")[11:16] if "T" in (s or "") else (s or "")


# ============================================================================
#  Lizenzpruefung - Pfeiffer-Lizenzsystem, Format v1 (identisch zum PC)
#     Schluessel : Name|Ablauf|Produkt|Bindung|Signatur
#       Signatur : HMAC-SHA256(Produkt-Key, "Name|Ablauf|Produkt|Bindung") hex
#       Bindung  : "*" = keine, sonst MAC-Adresse dieses Geraets
# ============================================================================
LIC_PRODUKT = "PY-DJB"
LIC_KEY_PARTS = [
    "ae7573ab6a5987cd",   # Teil A
    "6057534089f0cfc5",   # Teil B
    "f18c82f572d00c42",   # Teil C
    "72407d78ca7a5e9b",   # Teil D
]
LIC_KEY_ORDER = [2, 1, 4, 3]
LIC_UNLIMITED = "9999-12-31"
LIC_WARN_DAYS = 30


def date_de(iso_s):
    try:
        return datetime.date.fromisoformat(iso_s).strftime("%d.%m.%Y")
    except Exception:
        return iso_s


class License(object):
    def __init__(self, path):
        self.path = path
        self.ok, self.text, self.info, self._macs = False, "nicht geprüft", {}, None

    @staticmethod
    def product_key():
        return "".join(LIC_KEY_PARTS[i - 1] for i in LIC_KEY_ORDER)

    def armed(self):
        return bool(self.product_key().strip("0"))

    def sign(self, name, ablauf, pid, bindung):
        msg = "|".join([name, ablauf, pid, bindung]).encode("utf-8")
        return hmac.new(self.product_key().encode("utf-8"), msg, hashlib.sha256).hexdigest()

    def local_macs(self):
        if self._macs is None:
            macs, found = [], []
            n = uuid.getnode()
            if (n >> 40) % 2 == 0:
                macs.append(":".join("%02x" % ((n >> (8 * i)) & 0xFF) for i in reversed(range(6))))
            for p in glob.glob("/sys/class/net/*/address"):
                try:
                    with open(p) as f:
                        found.append(f.read().strip())
                except OSError:
                    pass
            for m in found:
                m = m.lower().replace("-", ":")
                if m not in macs and m != "00:00:00:00:00:00":
                    macs.append(m)
            self._macs = macs
        return self._macs

    def _set(self, ok, text, info):
        self.ok, self.text, self.info = ok, text, info
        return ok, text

    def check(self, key):
        key = (key or "").strip().lstrip("\ufeff")
        if not key:
            return self._set(False, "Kein Lizenzschlüssel eingetragen", {})
        parts = [x.strip() for x in key.split("|")]
        if len(parts) != 5:
            return self._set(False, "Lizenzschlüssel hat das falsche Format", {})
        name, ablauf, pid, bindung, sig = parts
        if "@" in name:
            name = name.lower()
        info = {"name": name, "ablauf": ablauf}
        if pid != LIC_PRODUKT:
            return self._set(False, "Der Schlüssel gehört zu einem anderen Produkt (%s)" % pid, info)
        if not hmac.compare_digest(self.sign(name, ablauf, pid, bindung).encode(), sig.lower().encode("utf-8")):
            return self._set(False, "Lizenzschlüssel ist ungültig (Signatur stimmt nicht)", info)
        try:
            rest = (datetime.date.fromisoformat(ablauf) - datetime.date.today()).days
        except ValueError:
            return self._set(False, "Ablaufdatum im Schlüssel ist ungültig", info)
        info["tage"] = rest
        if rest < 0:
            return self._set(False, "Die Lizenz ist am %s abgelaufen" % date_de(ablauf), info)
        if bindung != "*" and bindung.lower().replace("-", ":") not in self.local_macs():
            return self._set(False, "Die Lizenz ist an einen anderen Rechner gebunden (%s)" % bindung, info)
        if ablauf == LIC_UNLIMITED:
            return self._set(True, "Lizenz: %s (unbegrenzt)" % name, info)
        if rest <= LIC_WARN_DAYS:
            return self._set(True, "Lizenz: %s - läuft in %d Tagen ab (%s)" % (name, rest, date_de(ablauf)), info)
        return self._set(True, "Lizenz: %s bis %s" % (name, date_de(ablauf)), info)

    def load(self):
        try:
            with open(self.path, encoding="utf-8-sig") as f:
                return f.read().strip()
        except OSError:
            return ""

    def save(self, key):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                f.write((key or "").strip() + "\n")
            return True
        except OSError:
            return False

    def recheck(self):
        if self.armed():
            self.check(self.load())
        return self.valid()

    def valid(self):
        return True if not self.armed() else self.ok

    def status_text(self):
        return self.text if self.armed() else "Lizenzprüfung noch nicht aktiviert"


# ============================================================================
#  Datenbank - gleiches Schema wie das PC-Programm
# ============================================================================
SCHEMA = """
CREATE TABLE IF NOT EXISTS djs(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, telefon TEXT DEFAULT '',
  notiz TEXT DEFAULT '', farbe TEXT, geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS termine(id INTEGER PRIMARY KEY, uid TEXT, folge INTEGER DEFAULT 0, dj INTEGER NOT NULL,
  von TEXT NOT NULL, bis TEXT NOT NULL, titel TEXT, ort TEXT, gage TEXT, notiz TEXT, status TEXT DEFAULT 'gebucht',
  serie INTEGER, serie_tag TEXT, sammel INTEGER, geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS mails(id INTEGER PRIMARY KEY, termin INTEGER, uid TEXT, art TEXT, name TEXT, adresse TEXT,
  betreff TEXT, inhalt TEXT, ics TEXT, status TEXT, fehler TEXT DEFAULT '', erstellt TEXT, gesendet TEXT DEFAULT '',
  anhang BLOB, anhangname TEXT DEFAULT '', geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS serien(id INTEGER PRIMARY KEY, titel TEXT, ort TEXT, art TEXT, erster TEXT, letzter TEXT DEFAULT '',
  von TEXT, bis TEXT, slots TEXT DEFAULT '', geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS ausfall(id INTEGER PRIMARY KEY, serie INTEGER, tag TEXT, geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, titel TEXT, ort TEXT, von TEXT, bis TEXT, serie INTEGER, serie_tag TEXT,
  geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS slots(id INTEGER PRIMARY KEY, event INTEGER NOT NULL, von TEXT, bis TEXT, dj INTEGER, termin INTEGER,
  geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT);
CREATE INDEX IF NOT EXISTS ix_termine ON termine(von);
CREATE INDEX IF NOT EXISTS ix_mails ON mails(status);
"""

# Spalten, die aeltere Datenbanken evtl. noch nicht haben
MIGR = [("termine", "serie", "INTEGER"), ("termine", "serie_tag", "TEXT"), ("termine", "sammel", "INTEGER"),
        ("serien", "slots", "TEXT DEFAULT ''"), ("mails", "anhang", "BLOB"), ("mails", "anhangname", "TEXT DEFAULT ''")]

Q = ("SELECT t.*, d.name AS djname, d.email AS djmail, d.farbe AS farbe "
     "FROM termine t JOIN djs d ON d.id=t.dj WHERE t.geloescht=0 ")

# Konfiguration (Mailkonto) - in der kv-Tabelle gespeichert
CFG_DEF = {
    "anbieter": "Gmail", "absender": "", "email": "", "benutzer": "", "passwort": "",
    "server": "smtp.gmail.com", "port": "465", "sicherheit": "SSL", "kopie": "0",
    "sync_host": "", "sync_port": "8766", "geraet": "Android",
}


def prepare(db):
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    have = {}
    for t in ("termine", "serien", "mails"):
        have[t] = [x["name"] for x in db.execute("PRAGMA table_info(%s)" % t)]
    for table, col, typ in MIGR:
        if col not in have.get(table, []):
            db.execute("ALTER TABLE %s ADD COLUMN %s %s" % (table, col, typ))
    db.commit()


class Store(object):
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        self.folder = folder
        self.path = os.path.join(folder, "dj_planer.db")
        self.db = sqlite3.connect(self.path, check_same_thread=False)
        prepare(self.db)
        self.run("UPDATE mails SET status='fehler', fehler=? WHERE status='sendet'",
                 "Versand wurde unterbrochen - bitte pruefen, ob die E-Mail ankam.")

    # -- Basis --
    def rows(self, sql, *a):
        return self.db.execute(sql, a).fetchall()

    def one(self, sql, *a):
        return self.db.execute(sql, a).fetchone()

    def run(self, sql, *a):
        cur = self.db.execute(sql, a)
        self.db.commit()
        return cur.lastrowid

    def counts(self):
        d = {}
        for t in ("djs", "termine", "mails", "events", "slots"):
            d[t] = self.one("SELECT COUNT(*) c FROM %s WHERE geloescht=0" % t)["c"]
        return d

    # -- Konfiguration --
    def cfg_get(self):
        c = dict(CFG_DEF)
        for r in self.rows("SELECT k,v FROM kv"):
            c[r["k"]] = r["v"]
        return c

    def cfg_set(self, d):
        for k, v in d.items():
            self.run("INSERT INTO kv(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", k, str(v))

    # -- DJs --
    def djs(self):
        return self.rows("SELECT * FROM djs WHERE geloescht=0 ORDER BY name")

    def next_color(self):
        used = [r["farbe"] for r in self.djs()]
        for f in FARBEN:
            if f not in used:
                return f
        return FARBEN[len(used) % len(FARBEN)]

    def add_dj(self, name, email, tel="", notiz=""):
        return self.run("INSERT INTO djs(name,email,telefon,notiz,farbe) VALUES(?,?,?,?,?)",
                        name, email, tel, notiz, self.next_color())

    def del_dj(self, i):
        self.run("UPDATE djs SET geloescht=1 WHERE id=?", i)

    # -- Termine --
    def termine(self, kommend=False):
        sql = Q
        if kommend:
            sql += "AND t.von>=? "
            sql += "ORDER BY t.von"
            return self.rows(sql, datetime.date.today().isoformat())
        return self.rows(sql + "ORDER BY t.von")

    def book(self, dj, von, bis, titel="", ort="", gage="", notiz="", status="gebucht",
             serie=None, serie_tag=None, uid=None):
        uid = uid or (str(uuid.uuid4()) + "@pa-dj-planer")
        return self.run("INSERT INTO termine(uid,dj,von,bis,titel,ort,gage,notiz,status,serie,serie_tag) "
                        "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                        uid, dj, von, bis, titel, ort, gage, notiz, status, serie, serie_tag)

    def del_termin(self, i):
        self.run("UPDATE termine SET geloescht=1 WHERE id=?", i)

    # -- Veranstaltungen (events) + slots --
    def events(self, kommend=False):
        sql = "SELECT * FROM events WHERE geloescht=0 "
        if kommend:
            sql += "AND von>=? ORDER BY von"
            return self.rows(sql, datetime.date.today().isoformat())
        return self.rows(sql + "ORDER BY von")

    def add_event(self, titel, ort, von, bis):
        return self.run("INSERT INTO events(titel,ort,von,bis) VALUES(?,?,?,?)", titel, ort, von, bis)

    def del_event(self, i):
        self.run("UPDATE events SET geloescht=1 WHERE id=?", i)
        for s in self.event_slots(i):
            self.del_slot(s["id"])

    def event_slots(self, ev):
        return self.rows("SELECT s.*, d.name AS djname, d.email AS djmail, d.farbe AS farbe "
                         "FROM slots s LEFT JOIN djs d ON d.id=s.dj "
                         "WHERE s.event=? AND s.geloescht=0 ORDER BY s.von", ev)

    def add_slot(self, ev, von, bis, dj=None):
        return self.run("INSERT INTO slots(event,von,bis,dj) VALUES(?,?,?,?)", ev, von, bis, dj)

    def set_slot_dj(self, slot, dj):
        self.run("UPDATE slots SET dj=? WHERE id=?", dj, slot)

    def del_slot(self, i):
        self.run("UPDATE slots SET geloescht=1 WHERE id=?", i)

    def event_djs(self, ev):
        out = []
        for s in self.event_slots(ev):
            if s["dj"] and s["djname"]:
                out.append(s)
        return out

    # -- Mails --
    def add_mail(self, art, name, adresse, betreff, inhalt, termin=None, uid=None,
                 ics="", anhang=None, anhangname=""):
        return self.run(
            "INSERT INTO mails(termin,uid,art,name,adresse,betreff,inhalt,ics,status,erstellt,anhang,anhangname) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            termin, uid, art, name, adresse, betreff, inhalt, ics, "offen", now_iso(),
            sqlite3.Binary(anhang) if anhang else None, anhangname)

    def mails(self, nur_sichtbar=True):
        sql = "SELECT * FROM mails WHERE geloescht=0 "
        if nur_sichtbar:
            sql += "AND art NOT IN('flyer','feedback') "
        return self.rows(sql + "ORDER BY id DESC")

    def pending(self):
        return self.rows("SELECT * FROM mails WHERE geloescht=0 AND status IN('offen','fehler') ORDER BY id")

    def mail_mark(self, i, status, fehler=""):
        self.run("UPDATE mails SET status=?, fehler=?, gesendet=? WHERE id=?",
                 status, fehler, now_iso() if status == "gesendet" else "", i)

    def mail_counts(self):
        return {
            "offen": self.one("SELECT COUNT(*) c FROM mails WHERE geloescht=0 AND status IN('offen','fehler')")["c"],
            "gesendet": self.one("SELECT COUNT(*) c FROM mails WHERE geloescht=0 AND status='gesendet'")["c"],
        }

    # -- Abgleich: Export/Import ganzer Tabellen --
    def export_all(self):
        data = {"version": VERSION, "zeit": now_iso(), "tabellen": {}}
        for t in ("djs", "termine", "mails", "serien", "ausfall", "events", "slots"):
            rows = []
            for r in self.rows("SELECT * FROM %s" % t):
                d = dict(r)
                if d.get("anhang") is not None:
                    d["anhang"] = None  # Anhaenge nicht uebertragen (Groesse)
                rows.append(d)
            data["tabellen"][t] = rows
        return data

    def import_all(self, data, modus="merge"):
        # Fuegt fehlende Datensaetze ein (natuerliche Schluessel, damit lokale IDs
        # zwischen Geraeten nicht kollidieren). Slots/Serien werden nicht uebertragen -
        # die Buchungen stecken als Termine (mit uid) drin.
        tab = data.get("tabellen", {})
        neu = 0
        # Quell-DJ-ID -> (name,email), um Termine auf den lokalen DJ umzubiegen
        src_dj = {d.get("id"): (d.get("name"), d.get("email")) for d in tab.get("djs", [])}
        for d in tab.get("djs", []):
            if not self.one("SELECT 1 FROM djs WHERE name=? AND email=? AND geloescht=0",
                            d.get("name"), d.get("email")):
                self._insert("djs", d, drop_id=True)
                neu += 1
        for d in tab.get("events", []):
            if not self.one("SELECT 1 FROM events WHERE titel=? AND von=? AND geloescht=0",
                            d.get("titel"), d.get("von")):
                self._insert("events", d, drop_id=True)
                neu += 1
        for d in tab.get("termine", []):
            u = d.get("uid")
            if u and not self.one("SELECT 1 FROM termine WHERE uid=?", u):
                lok = self._local_dj(src_dj.get(d.get("dj")))
                if lok is None:
                    continue  # DJ nicht vorhanden - Termin ueberspringen
                d = dict(d)
                d["dj"] = lok
                self._insert("termine", d, drop_id=True)
                neu += 1
        for d in tab.get("mails", []):
            u = d.get("uid")
            if u and not self.one("SELECT 1 FROM mails WHERE uid=? AND art=?", u, d.get("art")):
                d["anhang"] = None
                self._insert("mails", d, drop_id=True)
                neu += 1
        self.db.commit()
        return neu

    def _local_dj(self, ne):
        if not ne:
            return None
        r = self.one("SELECT id FROM djs WHERE name=? AND email=? AND geloescht=0", ne[0], ne[1])
        return r["id"] if r else None

    def _insert(self, table, d, drop_id=False):
        cols = [x["name"] for x in self.db.execute("PRAGMA table_info(%s)" % table)]
        use = [c for c in cols if c in d and not (drop_id and c == "id")]
        ph = ",".join("?" for _ in use)
        self.db.execute("INSERT INTO %s(%s) VALUES(%s)" % (table, ",".join(use), ph),
                        [d[c] for c in use])


# ============================================================================
#  Line-up als einfache PDF (ohne Fremdbibliothek) - fuer den Flyer-Versand
# ============================================================================
def _pdf_escape(s):
    return (s or "").replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")


def lineup_pdf(event, slots):
    # Baut eine schlichte A4-PDF mit Titel, Datum, Ort und der DJ-Liste.
    lines = []
    lines.append(("H1", event["titel"] or "Veranstaltung"))
    lines.append(("P", de_date(event["von"])))
    if event["ort"]:
        lines.append(("P", "Ort: " + event["ort"]))
    lines.append(("S", ""))
    lines.append(("H2", "Line-up"))
    for s in slots:
        z = "%s - %s" % ((s["von"] or "")[-5:], (s["bis"] or "")[-5:])
        name = s["djname"] or "offen"
        lines.append(("P", "%s   %s" % (z, name)))
    lines.append(("S", ""))
    lines.append(("F", "PA DJ-Planer - T. Pfeiffer"))

    stream = []
    stream.append("BT /F1 22 Tf 0.84 0.16 0.23 rg 60 790 Td (%s) Tj ET" % _pdf_escape(lines[0][1]))
    y = 760
    for kind, txt in lines[1:]:
        if kind == "S":
            y -= 10
            continue
        size = 15 if kind == "H2" else (11 if kind == "P" else 9)
        col = "0.1 0.1 0.1 rg" if kind != "F" else "0.5 0.5 0.5 rg"
        stream.append("BT /F1 %d Tf %s 60 %d Td (%s) Tj ET" % (size, col, y, _pdf_escape(txt)))
        y -= (22 if kind == "H2" else 16)
    body = "\n".join(stream).encode("latin-1", "replace")

    objs = []
    objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objs.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objs.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>")
    objs.append(b"<< /Length %d >>\nstream\n" % len(body) + body + b"\nendstream")
    objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    pdf = b"%PDF-1.4\n"
    offsets = []
    for i, o in enumerate(objs, 1):
        offsets.append(len(pdf))
        pdf += ("%d 0 obj\n" % i).encode() + o + b"\nendobj\n"
    xref = len(pdf)
    pdf += ("xref\n0 %d\n" % (len(objs) + 1)).encode()
    pdf += b"0000000000 65535 f \n"
    for off in offsets:
        pdf += ("%010d 00000 n \n" % off).encode()
    pdf += ("trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % (len(objs) + 1, xref)).encode()
    return pdf


# ============================================================================
#  Mailversand (smtplib) - App-Passwort / eigener Server
# ============================================================================
def mail_ready(cfg):
    if not mail_ok(cfg.get("email")):
        return False, "Keine Absenderadresse eingetragen"
    if not cfg.get("passwort"):
        return False, "Kein Passwort / App-Passwort eingetragen"
    if not cfg.get("server"):
        return False, "Kein Server eingetragen"
    return True, ""


def _mget(m, key, default=None):
    try:
        v = m[key]
        return v if v is not None else default
    except (KeyError, IndexError):
        return default


def build_message(cfg, m):
    msg = EmailMessage()
    absn = cfg.get("absender") or "PA DJ-Planer"
    msg["From"] = "%s <%s>" % (absn, cfg["email"])
    msg["To"] = _mget(m, "adresse", "")
    art = _mget(m, "art", "")
    if cfg.get("kopie") == "1" and art not in ("flyer", "feedback"):
        msg["Cc"] = cfg["email"]
    msg["Subject"] = _mget(m, "betreff", APP_NAME) or APP_NAME
    msg.set_content(_mget(m, "inhalt", "") or "")
    an = _mget(m, "anhang")
    name = _mget(m, "anhangname", "") or ""
    if an:
        if (name or "").lower().endswith(".pdf"):
            msg.add_attachment(bytes(an), maintype="application", subtype="pdf", filename=name)
        else:
            msg.add_attachment(bytes(an), maintype="text", subtype="plain", filename=name or "anhang.txt")
    ics = _mget(m, "ics", "")
    if ics:
        msg.add_attachment(ics.encode("utf-8"), maintype="text", subtype="calendar",
                           filename="termin.ics")
    return msg


def send_one(cfg, m):
    ok, warum = mail_ready(cfg)
    if not ok:
        return False, warum
    msg = build_message(cfg, m)
    port = int(cfg.get("port") or 465)
    ctx = ssl.create_default_context()
    try:
        if cfg.get("sicherheit", "SSL").upper() == "SSL":
            with smtplib.SMTP_SSL(cfg["server"], port, context=ctx, timeout=25) as s:
                s.login(cfg["benutzer"] or cfg["email"], cfg["passwort"])
                s.send_message(msg)
        else:
            with smtplib.SMTP(cfg["server"], port, timeout=25) as s:
                s.ehlo()
                s.starttls(context=ctx)
                s.login(cfg["benutzer"] or cfg["email"], cfg["passwort"])
                s.send_message(msg)
        return True, ""
    except Exception as e:
        return False, str(e)


# ============================================================================
#  WLAN-Abgleich - Client zum PC-Sync-Server
#     GET  /export  -> JSON aller Tabellen vom PC
#     POST /import  <- JSON aller Tabellen vom Android
# ============================================================================
def sync_with_pc(store, host, port):
    base = "http://%s:%s" % (host, port)
    # 1) vom PC holen und einspielen
    req = urllib.request.Request(base + "/export", headers={"X-PA": "dj"})
    with urllib.request.urlopen(req, timeout=12) as r:
        remote = json.loads(r.read().decode("utf-8"))
    neu_rein = store.import_all(remote)
    # 2) eigene Daten zum PC schicken
    payload = json.dumps(store.export_all()).encode("utf-8")
    req2 = urllib.request.Request(base + "/import", data=payload,
                                  headers={"Content-Type": "application/json", "X-PA": "dj"})
    with urllib.request.urlopen(req2, timeout=12) as r:
        res = json.loads(r.read().decode("utf-8"))
    return neu_rein, int(res.get("neu", 0))


def find_pc(port, timeout=0.25):
    # Sucht im lokalen /24 nach einem offenen Sync-Port (einfacher Scan).
    ip = my_ip()
    if not ip:
        return ""
    base = ip.rsplit(".", 1)[0]
    for i in range(1, 255):
        host = "%s.%d" % (base, i)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            if s.connect_ex((host, int(port))) == 0:
                s.close()
                return host
        except Exception:
            pass
        finally:
            s.close()
    return ""


def my_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return ""
