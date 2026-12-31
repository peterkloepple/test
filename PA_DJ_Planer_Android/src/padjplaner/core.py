"""PA DJ-Planer - Kern fuer die Android-App.
Gleiche Datenbankstruktur wie das PC-Programm, damit der spaetere WLAN-Abgleich passt.
Reine Logik ohne Oberflaeche. Autor: T. Pfeiffer
"""
import datetime
import os
import sqlite3
import uuid

FARBEN = ["#D6283A", "#2E8B4A", "#B8600B", "#AF52DE", "#D6336C", "#0E8F9C", "#8A6D00", "#5E5CE6", "#B3261E", "#4B6B8A"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS djs(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, telefon TEXT DEFAULT '',
  notiz TEXT DEFAULT '', farbe TEXT, geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS termine(id INTEGER PRIMARY KEY, uid TEXT, folge INTEGER DEFAULT 0, dj INTEGER NOT NULL,
  von TEXT NOT NULL, bis TEXT NOT NULL, titel TEXT, ort TEXT, gage TEXT, notiz TEXT, status TEXT DEFAULT 'gebucht',
  geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS mails(id INTEGER PRIMARY KEY, termin INTEGER, uid TEXT, art TEXT, name TEXT, adresse TEXT,
  betreff TEXT, inhalt TEXT, ics TEXT, status TEXT, fehler TEXT DEFAULT '', erstellt TEXT, gesendet TEXT DEFAULT '',
  geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS serien(id INTEGER PRIMARY KEY, titel TEXT, ort TEXT, art TEXT, erster TEXT, letzter TEXT DEFAULT '',
  von TEXT, bis TEXT, geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS ausfall(id INTEGER PRIMARY KEY, serie INTEGER, tag TEXT, geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, titel TEXT, ort TEXT, von TEXT, bis TEXT, serie INTEGER, serie_tag TEXT,
  geloescht INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS slots(id INTEGER PRIMARY KEY, event INTEGER NOT NULL, von TEXT, bis TEXT, dj INTEGER, termin INTEGER,
  geloescht INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS ix_termine ON termine(von);
CREATE INDEX IF NOT EXISTS ix_mails ON mails(status);
"""
MIGR = [("termine", "serie", "INTEGER"), ("termine", "serie_tag", "TEXT"), ("serien", "slots", "TEXT DEFAULT ''"),
        ("termine", "sammel", "INTEGER"), ("mails", "anhang", "BLOB"), ("mails", "anhangname", "TEXT DEFAULT ''")]

Q = ("SELECT t.*, d.name AS djname, d.email AS djmail, d.farbe AS farbe FROM termine t "
     "JOIN djs d ON d.id=t.dj WHERE t.geloescht=0 ")

TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "Maerz", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
STATUS_TXT = {"gebucht": "Gebucht", "zugesagt": "Zugesagt", "storniert": "Abgesagt"}


def now_iso():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def mail_ok(x):
    x = (x or "").strip()
    return "@" in x and "." in x.split("@")[-1] and len(x) >= 5


def iso(date_str, time_str):
    """date_str YYYY-MM-DD, time_str HH:MM -> YYYY-MM-DDTHH:MM:00"""
    return "%sT%s:00" % (date_str, time_str)


def de_date(iso_str):
    d = datetime.date.fromisoformat(iso_str[:10])
    return "%s, %d. %s %d" % (TAGE[d.weekday()], d.day, MONATE[d.month - 1], d.year)


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        have = {t: [r["name"] for r in self.db.execute("PRAGMA table_info(%s)" % t)] for t in ("termine", "serien", "mails")}
        for t, c, ty in MIGR:
            if c not in have.get(t, []):
                self.db.execute("ALTER TABLE %s ADD COLUMN %s %s" % (t, c, ty))
        self.db.commit()

    def rows(self, sql, *a):
        return [dict(r) for r in self.db.execute(sql, a)]

    def one(self, sql, *a):
        r = self.db.execute(sql, a).fetchone()
        return dict(r) if r else None

    def counts(self):
        n = lambda s: self.db.execute(s).fetchone()[0]
        return {"djs": n("SELECT COUNT(*) FROM djs WHERE geloescht=0"),
                "termine": n("SELECT COUNT(*) FROM termine WHERE geloescht=0 AND status<>'storniert'")}

    # -- DJs --
    def djs(self):
        return self.rows("SELECT * FROM djs WHERE geloescht=0 ORDER BY name COLLATE NOCASE")

    def next_color(self):
        used = [d["farbe"] for d in self.djs()]
        return min(FARBEN, key=used.count)

    def add_dj(self, name, email):
        i = self.db.execute("INSERT INTO djs(name,email,farbe) VALUES(?,?,?)", (name.strip(), email.strip(), self.next_color())).lastrowid
        self.db.commit()
        return i

    def del_dj(self, i):
        self.db.execute("UPDATE djs SET geloescht=1 WHERE id=?", (i,))
        self.db.execute("UPDATE termine SET geloescht=1 WHERE dj=?", (i,))
        self.db.commit()

    # -- Termine --
    def termine(self):
        return self.rows(Q + "ORDER BY t.von")

    def book(self, dj, von, bis, titel, ort):
        uid = str(uuid.uuid4()) + "@pa-dj-planer"
        i = self.db.execute("INSERT INTO termine(uid,folge,dj,von,bis,titel,ort,gage,notiz,status) "
                            "VALUES(?,0,?,?,?,?,?,'','', 'gebucht')", (uid, dj, von, bis, titel, ort)).lastrowid
        self.db.commit()
        return i

    def del_termin(self, i):
        self.db.execute("UPDATE termine SET geloescht=1 WHERE id=?", (i,))
        self.db.commit()
