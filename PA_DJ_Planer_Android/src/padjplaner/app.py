# PA DJ-Planer - Android  app.py  v0.3.0
# Volle Oberflaeche: Kalender, DJs, Veranstaltungen (mit Slots), Buchen, Mail.
# Mailversand per App-Passwort, Flyer + Feedback an die feste Adresse,
# Lizenzpruefung beim Start und WLAN-Abgleich zum PC-Programm.
# Autor: T. Pfeiffer. ASCII-Kommentare; Oberflaeche mit echten Umlauten.

import os
import asyncio
import datetime

import toga
from toga.style import Pack
from toga.constants import COLUMN, ROW

from padjplaner import core

# -- Farben (dunkelrotes Design wie das PC-Programm) --
BG = "#181314"
CARD = "#241A1C"
FG = "#F2E9EA"
DIM = "#9A8A8D"
RED = "#E5243B"
OKC = "#30D158"
BADC = "#FF453A"
LINE = "#3A2E30"

HEUTE = datetime.date.today


def t_von(r):
    return (r["von"] or "")


class PADJPlaner(toga.App):
    # ----------------------------------------------------------------- Start
    def startup(self):
        data = str(self.paths.data)
        os.makedirs(data, exist_ok=True)
        print("PADJ_DATA=" + data, flush=True)   # Pfad fuer den Simulator (Schluessel-Einspielung)
        self.store = core.Store(data)
        self.lic = core.License(os.path.join(data, "schluessel.txt"))
        self.lic.recheck()
        self.main_window = toga.MainWindow(title=self.formal_name)
        if self.lic.valid():
            self.build_main()
        else:
            self.build_lock()
        self.main_window.show()

    # ----------------------------------------------------------- Lizenz-Gate
    def build_lock(self):
        box = toga.Box(style=Pack(direction=COLUMN, margin=18, gap=10, background_color=BG, flex=1))
        box.add(toga.Label("PA DJ-Planer", style=Pack(color=RED, font_size=22, font_weight="bold")))
        box.add(toga.Label("Lizenzschlüssel eingeben", style=Pack(color=FG, font_size=15)))
        box.add(toga.Label(self.lic.status_text(), style=Pack(color=DIM, font_size=11)))
        self.lic_in = toga.MultilineTextInput(
            placeholder="Name|Ablauf|PY-DJB|Bindung|Signatur",
            style=Pack(height=120, color=FG, background_color=CARD))
        box.add(self.lic_in)
        self.lic_info = toga.Label("", style=Pack(color=BADC, font_size=11))
        box.add(self.lic_info)
        box.add(toga.Button("Schlüssel speichern", on_press=self.save_key,
                            style=Pack(background_color=RED, color="#FFFFFF", margin_top=6)))
        self.main_window.content = box
        print("PADJ_READY lock", flush=True)

    def save_key(self, w):
        key = (self.lic_in.value or "").strip()
        ok, txt = self.lic.check(key)
        if ok:
            self.lic.save(key)
            self.build_main()
        else:
            self.lic_info.text = txt

    # ----------------------------------------------------------- Hauptfenster
    def build_main(self):
        self.oc = toga.OptionContainer(
            content=[
                ("Kalender", self.tab_kalender()),
                ("DJs", self.tab_djs()),
                ("Veranst.", self.tab_events()),
                ("Buchen", self.tab_buchen()),
                ("Mail", self.tab_mail()),
            ],
            style=Pack(flex=1, background_color=BG))
        self.main_window.content = self.oc
        self.reload_all()
        print("PADJ_READY main", flush=True)

    def _scroll(self, box):
        return toga.ScrollContainer(content=box, horizontal=False, style=Pack(flex=1, background_color=BG))

    def _h(self, text):
        return toga.Label(text, style=Pack(color=RED, font_size=16, font_weight="bold", margin_bottom=6))

    def _info(self, color=DIM):
        return toga.Label("", style=Pack(color=color, font_size=11, margin_top=4))

    def _row(self, label, widget):
        r = toga.Box(style=Pack(direction=ROW, gap=8, margin_bottom=4))
        r.add(toga.Label(label, style=Pack(width=78, color=FG)))
        r.add(widget)
        return r

    # ------------------------------------------------------------- Kalender
    def tab_kalender(self):
        box = toga.Box(style=Pack(direction=COLUMN, margin=12, gap=4, background_color=BG, flex=1))
        box.add(self._h("Kalender - kommende Termine"))
        self.k_table = toga.Table(
            headings=["Datum", "Zeit", "Titel", "DJ", "Status"],
            accessors=["datum", "zeit", "titel", "dj", "status"],
            on_select=self.k_select,
            style=Pack(flex=1, height=320))
        box.add(self.k_table)
        btns = toga.Box(style=Pack(direction=ROW, gap=8, margin_top=6))
        btns.add(toga.Button("Aktualisieren", on_press=lambda w: self.reload_all(),
                             style=Pack(flex=1, background_color=CARD, color=FG)))
        btns.add(toga.Button("Termin löschen", on_press=self.k_delete,
                             style=Pack(flex=1, background_color=CARD, color=FG)))
        box.add(btns)
        box.add(toga.Button("Jetzt mit PC abgleichen (WLAN)", on_press=self.do_sync,
                            style=Pack(background_color=RED, color="#FFFFFF", margin_top=8)))
        self.k_info = self._info()
        box.add(self.k_info)
        return self._scroll(box)

    def k_select(self, w, *a):
        pass

    def load_kalender(self):
        self._k_rows = self.store.termine(kommend=True)
        data = []
        for r in self._k_rows:
            data.append({
                "datum": core.de_date(r["von"]),
                "zeit": core.de_time(r["von"]),
                "titel": r["titel"] or "",
                "dj": r["djname"] or "",
                "status": core.STATUS_TXT.get(r["status"], r["status"] or ""),
            })
        self.k_table.data = data

    def k_delete(self, w):
        sel = self.k_table.selection
        if sel is None:
            self.k_info.text = "Bitte einen Termin markieren."
            return
        i = list(self.k_table.data).index(sel)
        r = self._k_rows[i]
        self.store.del_termin(r["id"])
        self.load_kalender()
        self.k_info.text = "Termin gelöscht."

    # ----------------------------------------------------------------- DJs
    def tab_djs(self):
        box = toga.Box(style=Pack(direction=COLUMN, margin=12, gap=4, background_color=BG, flex=1))
        box.add(self._h("DJs"))
        self.dj_table = toga.Table(headings=["Name", "E-Mail", "Telefon"],
                                   accessors=["name", "email", "telefon"],
                                   style=Pack(flex=1, height=240))
        box.add(self.dj_table)
        self.dj_name = toga.TextInput(placeholder="Name", style=Pack(flex=1, color=FG, background_color=CARD))
        self.dj_mail = toga.TextInput(placeholder="E-Mail", style=Pack(flex=1, color=FG, background_color=CARD))
        self.dj_tel = toga.TextInput(placeholder="Telefon", style=Pack(flex=1, color=FG, background_color=CARD))
        box.add(self._row("Name", self.dj_name))
        box.add(self._row("E-Mail", self.dj_mail))
        box.add(self._row("Telefon", self.dj_tel))
        btns = toga.Box(style=Pack(direction=ROW, gap=8, margin_top=6))
        btns.add(toga.Button("DJ anlegen", on_press=self.dj_add,
                             style=Pack(flex=1, background_color=RED, color="#FFFFFF")))
        btns.add(toga.Button("DJ löschen", on_press=self.dj_del,
                             style=Pack(flex=1, background_color=CARD, color=FG)))
        box.add(btns)
        self.dj_info = self._info()
        box.add(self.dj_info)
        return self._scroll(box)

    def load_djs(self):
        self._dj_rows = self.store.djs()
        self.dj_table.data = [{"name": r["name"], "email": r["email"], "telefon": r["telefon"] or ""}
                              for r in self._dj_rows]
        self.refresh_dj_selects()

    def dj_add(self, w):
        n = (self.dj_name.value or "").strip()
        m = (self.dj_mail.value or "").strip()
        if not n:
            self.dj_info.text = "Name fehlt."
            return
        if m and not core.mail_ok(m):
            self.dj_info.text = "E-Mail ist ungültig."
            return
        self.store.add_dj(n, m, (self.dj_tel.value or "").strip())
        self.dj_name.value = self.dj_mail.value = self.dj_tel.value = ""
        self.load_djs()
        self.dj_info.text = "DJ angelegt."

    def dj_del(self, w):
        sel = self.dj_table.selection
        if sel is None:
            self.dj_info.text = "Bitte einen DJ markieren."
            return
        i = list(self.dj_table.data).index(sel)
        self.store.del_dj(self._dj_rows[i]["id"])
        self.load_djs()
        self.dj_info.text = "DJ gelöscht."

    def dj_items(self):
        return [{"label": r["name"], "id": r["id"], "email": r["email"]} for r in self._dj_rows]

    def refresh_dj_selects(self):
        items = self.dj_items()
        if hasattr(self, "b_dj"):
            self.b_dj.items = items
        if hasattr(self, "sl_dj"):
            self.sl_dj.items = items

    # --------------------------------------------------------- Veranstaltungen
    def tab_events(self):
        box = toga.Box(style=Pack(direction=COLUMN, margin=12, gap=4, background_color=BG, flex=1))
        box.add(self._h("Veranstaltungen"))
        self.ev_table = toga.Table(headings=["Datum", "Titel", "Ort", "DJs"],
                                   accessors=["datum", "titel", "ort", "djs"],
                                   on_select=self.ev_select,
                                   style=Pack(flex=1, height=200))
        box.add(self.ev_table)
        self.ev_titel = toga.TextInput(placeholder="Titel", style=Pack(flex=1, color=FG, background_color=CARD))
        self.ev_ort = toga.TextInput(placeholder="Ort", style=Pack(flex=1, color=FG, background_color=CARD))
        self.ev_datum = toga.TextInput(placeholder="JJJJ-MM-TT", value=HEUTE().isoformat(),
                                       style=Pack(flex=1, color=FG, background_color=CARD))
        box.add(self._row("Titel", self.ev_titel))
        box.add(self._row("Ort", self.ev_ort))
        box.add(self._row("Datum", self.ev_datum))
        box.add(toga.Button("Veranstaltung anlegen", on_press=self.ev_add,
                            style=Pack(background_color=RED, color="#FFFFFF", margin_top=4)))

        box.add(toga.Label("Slots der markierten Veranstaltung", style=Pack(color=FG, margin_top=10, font_weight="bold")))
        self.sl_table = toga.Table(headings=["Zeit", "DJ"], accessors=["zeit", "dj"],
                                   style=Pack(flex=1, height=150))
        box.add(self.sl_table)
        self.sl_von = toga.TextInput(placeholder="20:00", style=Pack(width=90, color=FG, background_color=CARD))
        self.sl_bis = toga.TextInput(placeholder="22:00", style=Pack(width=90, color=FG, background_color=CARD))
        self.sl_dj = toga.Selection(items=[], accessor="label", style=Pack(flex=1))
        zr = toga.Box(style=Pack(direction=ROW, gap=6, margin_top=4))
        zr.add(toga.Label("Zeit", style=Pack(width=40, color=FG)))
        zr.add(self.sl_von)
        zr.add(toga.Label("bis", style=Pack(color=FG)))
        zr.add(self.sl_bis)
        box.add(zr)
        box.add(self._row("DJ", self.sl_dj))
        sb = toga.Box(style=Pack(direction=ROW, gap=8, margin_top=4))
        sb.add(toga.Button("Slot + buchen", on_press=self.sl_add,
                           style=Pack(flex=1, background_color=RED, color="#FFFFFF")))
        sb.add(toga.Button("Slot löschen", on_press=self.sl_del,
                           style=Pack(flex=1, background_color=CARD, color=FG)))
        box.add(sb)
        box.add(toga.Button("Flyer (Line-up) senden", on_press=self.ev_flyer,
                            style=Pack(background_color=CARD, color=FG, margin_top=4)))
        box.add(toga.Button("Veranstaltung löschen", on_press=self.ev_del,
                            style=Pack(background_color=CARD, color=DIM, margin_top=2)))
        self.ev_info = self._info()
        box.add(self.ev_info)
        self._cur_event = None
        return self._scroll(box)

    def load_events(self):
        self._ev_rows = self.store.events(kommend=False)
        data = []
        for r in self._ev_rows:
            djs = ", ".join(s["djname"] for s in self.store.event_djs(r["id"]))
            data.append({"datum": core.de_date(r["von"]), "titel": r["titel"] or "",
                         "ort": r["ort"] or "", "djs": djs})
        self.ev_table.data = data
        self.load_slots()

    def ev_select(self, w, *a):
        sel = self.ev_table.selection
        if sel is None:
            self._cur_event = None
        else:
            i = list(self.ev_table.data).index(sel)
            self._cur_event = self._ev_rows[i]["id"]
        self.load_slots()

    def load_slots(self):
        if not self._cur_event:
            self.sl_table.data = []
            self._sl_rows = []
            return
        self._sl_rows = self.store.event_slots(self._cur_event)
        self.sl_table.data = [{"zeit": "%s-%s" % ((s["von"] or "")[-5:], (s["bis"] or "")[-5:]),
                               "dj": s["djname"] or "offen"} for s in self._sl_rows]

    def ev_add(self, w):
        tt = (self.ev_titel.value or "").strip()
        dd = (self.ev_datum.value or "").strip()
        if not tt or not self._is_date(dd):
            self.ev_info.text = "Titel oder Datum fehlt/ungültig."
            return
        ev = self.store.add_event(tt, (self.ev_ort.value or "").strip(), dd, dd)
        self._cur_event = ev
        self.ev_titel.value = self.ev_ort.value = ""
        self.load_events()
        self.ev_info.text = "Veranstaltung angelegt."

    def sl_add(self, w):
        if not self._cur_event:
            self.ev_info.text = "Bitte zuerst eine Veranstaltung markieren."
            return
        v = (self.sl_von.value or "").strip()
        b = (self.sl_bis.value or "").strip()
        if not self._is_time(v) or not self._is_time(b):
            self.ev_info.text = "Zeit muss HH:MM sein."
            return
        ev = self.store.one("SELECT * FROM events WHERE id=?", self._cur_event)
        datum = ev["von"]
        dj = self.sl_dj.value["id"] if self.sl_dj.value else None
        von = core.iso(datum, v)
        bis = core.iso(datum, b)
        slot = self.store.add_slot(self._cur_event, von, bis, dj)
        if dj:
            tid = self.store.book(dj, von, bis, ev["titel"], ev["ort"])
            self.store.run("UPDATE slots SET termin=? WHERE id=?", tid, slot)
            self._queue_dj_mail(dj, ev["titel"], von, bis, ev["ort"])
        self.load_events()
        self.reload_all()
        self.ev_info.text = "Slot angelegt%s." % (" und gebucht" if dj else "")

    def sl_del(self, w):
        sel = self.sl_table.selection
        if sel is None or not self._sl_rows:
            self.ev_info.text = "Bitte einen Slot markieren."
            return
        i = list(self.sl_table.data).index(sel)
        r = self._sl_rows[i]
        if r["termin"]:
            self.store.del_termin(r["termin"])
        self.store.del_slot(r["id"])
        self.load_events()
        self.reload_all()
        self.ev_info.text = "Slot gelöscht."

    def ev_del(self, w):
        if not self._cur_event:
            self.ev_info.text = "Bitte eine Veranstaltung markieren."
            return
        self.store.del_event(self._cur_event)
        self._cur_event = None
        self.load_events()
        self.reload_all()
        self.ev_info.text = "Veranstaltung gelöscht."

    def ev_flyer(self, w):
        if not self._cur_event:
            self.ev_info.text = "Bitte eine Veranstaltung markieren."
            return
        asyncio.ensure_future(self._send_flyer(self._cur_event))

    async def _send_flyer(self, ev_id):
        ev = self.store.one("SELECT * FROM events WHERE id=?", ev_id)
        slots = self.store.event_slots(ev_id)
        pdf = core.lineup_pdf(ev, slots)
        betreff = "Line-up: %s (%s)" % (ev["titel"], core.de_date(ev["von"]))
        text = "Anbei das Line-up zu %s am %s." % (ev["titel"], core.de_date(ev["von"]))
        mid = self.store.add_mail("flyer", "Flyer", core.FLYER_MAIL, betreff, text,
                                  anhang=pdf, anhangname="Line-up %s.pdf" % (ev["titel"] or "Event"))
        ok, err = await self._send_mail_id(mid)
        self.ev_info.text = "Flyer gesendet." if ok else ("Flyer-Versand fehlgeschlagen: " + err)

    def _queue_dj_mail(self, dj_id, titel, von, bis, ort):
        dj = self.store.one("SELECT * FROM djs WHERE id=?", dj_id)
        if not dj or not core.mail_ok(dj["email"]):
            return
        betreff = "Buchung: %s am %s" % (titel or "Termin", core.de_date(von))
        text = ("Hallo %s,\n\nhiermit bist du gebucht:\n\n%s\n%s - %s\nOrt: %s\n\nViele Grüße\n%s"
                % (dj["name"], titel or "", core.de_date(von), core.de_time(von), core.de_time(bis),
                   ort or "-", (self.store.cfg_get().get("absender") or "PA DJ-Planer")))
        self.store.add_mail("buchung", dj["name"], dj["email"], betreff, text, uid=None)

    def _is_date(self, s):
        try:
            datetime.date.fromisoformat(s)
            return True
        except Exception:
            return False

    def _is_time(self, s):
        try:
            datetime.datetime.strptime(s, "%H:%M")
            return True
        except Exception:
            return False

    # -------------------------------------------------------------- Buchen
    def tab_buchen(self):
        box = toga.Box(style=Pack(direction=COLUMN, margin=12, gap=4, background_color=BG, flex=1))
        box.add(self._h("Direkt buchen"))
        self.b_dj = toga.Selection(items=[], accessor="label", style=Pack(flex=1))
        self.b_date = toga.TextInput(placeholder="JJJJ-MM-TT", value=HEUTE().isoformat(),
                                     style=Pack(flex=1, color=FG, background_color=CARD))
        self.b_von = toga.TextInput(placeholder="20:00", style=Pack(width=90, color=FG, background_color=CARD))
        self.b_bis = toga.TextInput(placeholder="22:00", style=Pack(width=90, color=FG, background_color=CARD))
        self.b_titel = toga.TextInput(placeholder="Titel", style=Pack(flex=1, color=FG, background_color=CARD))
        self.b_ort = toga.TextInput(placeholder="Ort", style=Pack(flex=1, color=FG, background_color=CARD))
        box.add(self._row("DJ", self.b_dj))
        box.add(self._row("Datum", self.b_date))
        zr = toga.Box(style=Pack(direction=ROW, gap=6, margin_bottom=4))
        zr.add(toga.Label("Zeit", style=Pack(width=78, color=FG)))
        zr.add(self.b_von)
        zr.add(toga.Label("bis", style=Pack(color=FG)))
        zr.add(self.b_bis)
        box.add(zr)
        box.add(self._row("Titel", self.b_titel))
        box.add(self._row("Ort", self.b_ort))
        box.add(toga.Button("Buchen (+ E-Mail an DJ)", on_press=self.do_book,
                            style=Pack(background_color=RED, color="#FFFFFF", margin_top=6)))
        self.b_info = self._info()
        box.add(self.b_info)
        return self._scroll(box)

    def do_book(self, w):
        if not self.b_dj.value:
            self.b_info.text = "Bitte einen DJ wählen."
            return
        d = (self.b_date.value or "").strip()
        v = (self.b_von.value or "").strip()
        b = (self.b_bis.value or "").strip()
        if not self._is_date(d) or not self._is_time(v) or not self._is_time(b):
            self.b_info.text = "Datum/Zeit ungültig."
            return
        dj = self.b_dj.value["id"]
        von, bis = core.iso(d, v), core.iso(d, b)
        titel = (self.b_titel.value or "").strip()
        ort = (self.b_ort.value or "").strip()
        self.store.book(dj, von, bis, titel, ort)
        self._queue_dj_mail(dj, titel, von, bis, ort)
        self.b_titel.value = self.b_ort.value = ""
        self.reload_all()
        self.b_info.text = "Gebucht. Bestätigungs-Mail liegt unter Mail bereit."

    # ---------------------------------------------------------------- Mail
    def tab_mail(self):
        box = toga.Box(style=Pack(direction=COLUMN, margin=12, gap=4, background_color=BG, flex=1))
        box.add(self._h("Mailkonto"))
        cfg = self.store.cfg_get()
        self.m_anbieter = toga.Selection(items=["Gmail", "Eigener Server"],
                                         value=cfg.get("anbieter", "Gmail"),
                                         on_change=self.m_anbieter_change, style=Pack(flex=1))
        self.m_absender = toga.TextInput(value=cfg.get("absender", ""), placeholder="Angezeigter Name",
                                         style=Pack(flex=1, color=FG, background_color=CARD))
        self.m_email = toga.TextInput(value=cfg.get("email", ""), placeholder="E-Mail-Adresse",
                                      style=Pack(flex=1, color=FG, background_color=CARD))
        self.m_pass = toga.PasswordInput(value=cfg.get("passwort", ""), placeholder="App-Passwort (16 Zeichen)",
                                         style=Pack(flex=1, color=FG, background_color=CARD))
        self.m_server = toga.TextInput(value=cfg.get("server", ""), placeholder="SMTP-Server",
                                       style=Pack(flex=1, color=FG, background_color=CARD))
        self.m_port = toga.TextInput(value=cfg.get("port", "465"), placeholder="Port",
                                     style=Pack(width=90, color=FG, background_color=CARD))
        self.m_sich = toga.Selection(items=["SSL", "STARTTLS"], value=cfg.get("sicherheit", "SSL"),
                                     style=Pack(flex=1))
        box.add(self._row("Anbieter", self.m_anbieter))
        box.add(self._row("Absender", self.m_absender))
        box.add(self._row("E-Mail", self.m_email))
        box.add(self._row("Passwort", self.m_pass))
        box.add(self._row("Server", self.m_server))
        pr = toga.Box(style=Pack(direction=ROW, gap=6, margin_bottom=4))
        pr.add(toga.Label("Port", style=Pack(width=78, color=FG)))
        pr.add(self.m_port)
        pr.add(toga.Label("Schutz", style=Pack(color=FG)))
        pr.add(self.m_sich)
        box.add(pr)
        box.add(toga.Label("Bei Gmail: App-Passwort nötig (normales Passwort geht nicht).",
                           style=Pack(color=DIM, font_size=10)))
        mb = toga.Box(style=Pack(direction=ROW, gap=8, margin_top=6))
        mb.add(toga.Button("Speichern", on_press=self.m_save,
                           style=Pack(flex=1, background_color=CARD, color=FG)))
        mb.add(toga.Button("Test senden", on_press=self.m_test,
                           style=Pack(flex=1, background_color=CARD, color=FG)))
        box.add(mb)
        box.add(toga.Button("Offene E-Mails jetzt senden", on_press=self.m_send_pending,
                            style=Pack(background_color=RED, color="#FFFFFF", margin_top=6)))
        self.m_info = self._info()
        box.add(self.m_info)

        box.add(self._h("Abgleich mit PC"))
        self.s_host = toga.TextInput(value=cfg.get("sync_host", ""), placeholder="PC-IP (z.B. 192.168.1.20)",
                                     style=Pack(flex=1, color=FG, background_color=CARD))
        self.s_port = toga.TextInput(value=cfg.get("sync_port", "8766"), placeholder="Port",
                                     style=Pack(width=90, color=FG, background_color=CARD))
        box.add(self._row("PC-IP", self.s_host))
        box.add(self._row("Port", self.s_port))
        sb = toga.Box(style=Pack(direction=ROW, gap=8, margin_top=4))
        sb.add(toga.Button("PC suchen", on_press=self.do_find_pc,
                           style=Pack(flex=1, background_color=CARD, color=FG)))
        sb.add(toga.Button("Jetzt abgleichen", on_press=self.do_sync,
                           style=Pack(flex=1, background_color=RED, color="#FFFFFF")))
        box.add(sb)

        box.add(self._h("Feedback"))
        box.add(toga.Button("✉ Feedback + Statistik senden", on_press=self.do_feedback,
                            style=Pack(background_color=CARD, color=FG)))
        self.s_info = self._info()
        box.add(self.s_info)
        return self._scroll(box)

    def m_anbieter_change(self, w, *a):
        if self.m_anbieter.value == "Gmail":
            self.m_server.value = "smtp.gmail.com"
            self.m_port.value = "465"
            self.m_sich.value = "SSL"

    def m_collect(self):
        return {
            "anbieter": self.m_anbieter.value, "absender": self.m_absender.value or "",
            "email": (self.m_email.value or "").strip(), "benutzer": (self.m_email.value or "").strip(),
            "passwort": (self.m_pass.value or "").strip(), "server": (self.m_server.value or "").strip(),
            "port": (self.m_port.value or "465").strip(), "sicherheit": self.m_sich.value,
            "sync_host": (self.s_host.value or "").strip() if hasattr(self, "s_host") else "",
            "sync_port": (self.s_port.value or "8766").strip() if hasattr(self, "s_port") else "8766",
        }

    def m_save(self, w):
        self.store.cfg_set(self.m_collect())
        self.m_info.style.color = OKC
        self.m_info.text = "Gespeichert."

    def m_test(self, w):
        self.store.cfg_set(self.m_collect())
        cfg = self.store.cfg_get()
        mid = self.store.add_mail("test", "Test", cfg["email"] or core.FLYER_MAIL,
                                  "PA DJ-Planer Test", "Dies ist eine Test-E-Mail vom PA DJ-Planer (Android).")
        asyncio.ensure_future(self._send_and_report(mid, self.m_info))

    def m_send_pending(self, w):
        self.store.cfg_set(self.m_collect())
        asyncio.ensure_future(self._send_pending())

    async def _send_pending(self):
        cfg = self.store.cfg_get()
        ok, warum = core.mail_ready(cfg)
        if not ok:
            self.m_info.style.color = BADC
            self.m_info.text = warum
            return
        pend = self.store.pending()
        if not pend:
            self.m_info.style.color = DIM
            self.m_info.text = "Keine offenen E-Mails."
            return
        done = bad = 0
        for m in pend:
            o, err = await self._send_mail_id(m["id"])
            done += 1 if o else 0
            bad += 0 if o else 1
        self.m_info.style.color = OKC if bad == 0 else BADC
        self.m_info.text = "%d gesendet, %d Fehler." % (done, bad)

    async def _send_mail_id(self, mid):
        cfg = self.store.cfg_get()
        m = dict(self.store.one("SELECT * FROM mails WHERE id=?", mid))
        self.store.mail_mark(mid, "sendet")
        loop = asyncio.get_event_loop()
        ok, err = await loop.run_in_executor(None, core.send_one, cfg, m)
        self.store.mail_mark(mid, "gesendet" if ok else "fehler", "" if ok else err)
        return ok, err

    async def _send_and_report(self, mid, label):
        cfg = self.store.cfg_get()
        ok, warum = core.mail_ready(cfg)
        if not ok:
            label.style.color = BADC
            label.text = warum
            return
        o, err = await self._send_mail_id(mid)
        label.style.color = OKC if o else BADC
        label.text = "Gesendet." if o else ("Fehler: " + err)
        self.reload_all()

    # ------------------------------------------------------------- Feedback
    def do_feedback(self, w):
        asyncio.ensure_future(self._feedback())

    async def _feedback(self):
        rep = self._feedback_report()
        mid = self.store.add_mail("feedback", "Feedback", core.FLYER_MAIL,
                                  "PA DJ-Planer (Android) - Daten & Statistik", rep,
                                  anhang=rep.encode("utf-8"), anhangname="PA DJ-Planer Daten.txt")
        ok, err = await self._send_mail_id(mid)
        self.s_info.style.color = OKC if ok else BADC
        self.s_info.text = "Feedback gesendet." if ok else ("Fehler: " + err)

    def _feedback_report(self):
        c = self.store.counts()
        mc = self.store.mail_counts()
        cfg = self.store.cfg_get()
        L = []
        L.append("PA DJ-Planer (Android) %s" % core.VERSION)
        L.append("Stand: %s" % core.now_iso())
        L.append("")
        L.append("== Gesamtstatistik ==")
        L.append("DJs: %d" % c["djs"])
        L.append("Termine: %d" % c["termine"])
        L.append("Veranstaltungen: %d" % c["events"])
        L.append("Slots: %d" % c["slots"])
        L.append("E-Mails offen: %d, gesendet: %d" % (mc["offen"], mc["gesendet"]))
        L.append("Mailkonto: %s" % (cfg.get("email") or "-"))
        L.append("")
        L.append("== DJs ==")
        for r in self.store.djs():
            L.append("- %s <%s> %s" % (r["name"], r["email"], r["telefon"] or ""))
        L.append("")
        L.append("== Veranstaltungen ==")
        for r in self.store.events():
            djs = ", ".join(s["djname"] for s in self.store.event_djs(r["id"]))
            L.append("- %s  %s  %s  [%s]" % (core.de_date(r["von"]), r["titel"] or "", r["ort"] or "", djs))
        L.append("")
        L.append("== Termine ==")
        for r in self.store.termine():
            L.append("- %s %s  %s  DJ: %s  (%s)" % (core.de_date(r["von"]), core.de_time(r["von"]),
                     r["titel"] or "", r["djname"] or "", r["status"] or ""))
        return "\n".join(L)

    # --------------------------------------------------------------- Sync
    def do_find_pc(self, w):
        self.s_info.style.color = DIM
        self.s_info.text = "Suche PC im WLAN ..."
        asyncio.ensure_future(self._find_pc())

    async def _find_pc(self):
        port = (self.s_port.value or "8766").strip()
        loop = asyncio.get_event_loop()
        host = await loop.run_in_executor(None, core.find_pc, port)
        if host:
            self.s_host.value = host
            self.s_info.style.color = OKC
            self.s_info.text = "PC gefunden: %s" % host
        else:
            self.s_info.style.color = BADC
            self.s_info.text = "Kein PC mit offenem Port %s gefunden." % port

    def do_sync(self, w):
        self.store.cfg_set(self.m_collect()) if hasattr(self, "m_anbieter") else None
        asyncio.ensure_future(self._sync())

    async def _sync(self):
        host = (self.s_host.value or "").strip() if hasattr(self, "s_host") else self.store.cfg_get().get("sync_host")
        port = (self.s_port.value or "8766").strip() if hasattr(self, "s_port") else "8766"
        info = self.s_info if hasattr(self, "s_info") else self.k_info
        if not host:
            info.style.color = BADC
            info.text = "Bitte PC-IP eintragen oder PC suchen."
            return
        info.style.color = DIM
        info.text = "Gleiche ab mit %s ..." % host
        loop = asyncio.get_event_loop()
        try:
            rein, raus = await loop.run_in_executor(None, core.sync_with_pc, self.store, host, port)
            info.style.color = OKC
            info.text = "Abgeglichen: %d neu vom PC, %d zum PC." % (rein, raus)
            self.reload_all()
        except Exception as e:
            info.style.color = BADC
            info.text = "Abgleich fehlgeschlagen: %s" % e

    # -------------------------------------------------------------- gemeinsam
    def reload_all(self):
        self.load_djs()
        self.load_kalender()
        self.load_events()


def main():
    return PADJPlaner("PA DJ-Planer", "de.tpfeiffer.padjplaner")
