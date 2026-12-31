"""PA DJ-Planer - Android-App. Touch-Oberflaeche (Toga): Termine, DJs, Buchen.
Nutzt dieselbe Datenbankstruktur wie das PC-Programm (core.py). Autor: T. Pfeiffer
"""
import datetime
import os
import re

import toga
from toga.style.pack import COLUMN, ROW, Pack

from padjplaner import core

BG = "#181314"
FG = "#F7F2F2"
DIM = "#B3A7A8"
BAD = "#FF6961"
OK = "#30D158"


class PADJPlaner(toga.App):
    def startup(self):
        d = str(self.paths.data)
        os.makedirs(d, exist_ok=True)
        self.store = core.Store(os.path.join(d, "dj_planer.db"))

        # --- Termine ---
        self.t_table = toga.Table(headings=["Datum", "Zeit", "Titel", "DJ", "Status"], data=[], style=Pack(flex=1))
        tbox = toga.Box(style=Pack(direction=COLUMN, flex=1, margin=10, gap=8, background_color=BG))
        tbox.add(self.t_table)
        trow = toga.Box(style=Pack(direction=ROW, gap=8))
        trow.add(toga.Button("Aktualisieren", on_press=self.reload_all, style=Pack(flex=1)))
        trow.add(toga.Button("Termin loeschen", on_press=self.del_termin, style=Pack(flex=1)))
        tbox.add(trow)

        # --- DJs ---
        self.d_table = toga.Table(headings=["Name", "E-Mail"], data=[], style=Pack(flex=1))
        dbox = toga.Box(style=Pack(direction=COLUMN, flex=1, margin=10, gap=8, background_color=BG))
        dbox.add(self.d_table)
        self.d_name = toga.TextInput(placeholder="Name", style=Pack(flex=1))
        self.d_mail = toga.TextInput(placeholder="E-Mail-Adresse", style=Pack(flex=1))
        drow = toga.Box(style=Pack(direction=ROW, gap=8))
        drow.add(self.d_name)
        drow.add(self.d_mail)
        dbox.add(drow)
        drow2 = toga.Box(style=Pack(direction=ROW, gap=8))
        drow2.add(toga.Button("DJ anlegen", on_press=self.add_dj, style=Pack(flex=1)))
        drow2.add(toga.Button("DJ loeschen", on_press=self.del_dj, style=Pack(flex=1)))
        dbox.add(drow2)
        self.d_info = toga.Label("", style=Pack(color=DIM))
        dbox.add(self.d_info)

        # --- Buchen ---
        bbox = toga.Box(style=Pack(direction=COLUMN, flex=1, margin=10, gap=6, background_color=BG))
        self.b_dj = toga.Selection(items=[], style=Pack(flex=1))
        self.b_date = toga.TextInput(value=datetime.date.today().isoformat(), style=Pack(flex=1))
        self.b_von = toga.TextInput(value="22:00", style=Pack(width=90))
        self.b_bis = toga.TextInput(value="04:00", style=Pack(width=90))
        self.b_titel = toga.TextInput(placeholder="Titel der Veranstaltung", style=Pack(flex=1))
        self.b_ort = toga.TextInput(placeholder="Ort", style=Pack(flex=1))

        def line(label, widget):
            row = toga.Box(style=Pack(direction=ROW, gap=8, margin_bottom=2))
            row.add(toga.Label(label, style=Pack(width=70, color=FG)))
            row.add(widget)
            return row
        bbox.add(line("DJ", self.b_dj))
        bbox.add(line("Datum", self.b_date))
        zrow = toga.Box(style=Pack(direction=ROW, gap=8, margin_bottom=2))
        zrow.add(toga.Label("Zeit", style=Pack(width=70, color=FG)))
        zrow.add(self.b_von)
        zrow.add(toga.Label("bis", style=Pack(color=FG)))
        zrow.add(self.b_bis)
        bbox.add(zrow)
        bbox.add(line("Titel", self.b_titel))
        bbox.add(line("Ort", self.b_ort))
        bbox.add(toga.Button("Buchen", on_press=self.do_book, style=Pack(margin_top=6)))
        self.b_info = toga.Label("", style=Pack(color=DIM))
        bbox.add(self.b_info)

        self.oc = toga.OptionContainer(content=[("Termine", tbox), ("DJs", dbox), ("Buchen", bbox)], style=Pack(flex=1))
        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = self.oc
        self.reload_all(None)
        self.main_window.show()

    # -- helpers --
    def _di(self, t, bad=False):
        self.d_info.text = t
        self.d_info.style.color = BAD if bad else OK

    def _bi(self, t, bad=False):
        self.b_info.text = t
        self.b_info.style.color = BAD if bad else OK

    def _index(self, table):
        sel = table.selection
        if sel is None:
            return None
        for i, r in enumerate(table.data):
            if r is sel:
                return i
        return None

    def reload_all(self, widget):
        djs = self.store.djs()
        self._djrows = djs
        self.djmap = {}
        items = []
        for d in djs:
            lab = "%s (%s)" % (d["name"], d["email"])
            self.djmap[lab] = d["id"]
            items.append(lab)
        self.b_dj.items = items or ["(noch kein DJ - erst anlegen)"]
        self.d_table.data = [(d["name"], d["email"]) for d in djs]
        self._trows = self.store.termine()
        rows = []
        for t in self._trows:
            rows.append((t["von"][:10], "%s-%s" % (t["von"][11:16], t["bis"][11:16]),
                         t["titel"] or "(ohne Titel)", t["djname"], core.STATUS_TXT.get(t["status"], t["status"])))
        self.t_table.data = rows

    def add_dj(self, widget):
        name = (self.d_name.value or "").strip()
        mail = (self.d_mail.value or "").strip()
        if not name:
            return self._di("Bitte einen Namen eingeben.", True)
        if not core.mail_ok(mail):
            return self._di("Bitte eine gueltige E-Mail-Adresse eingeben.", True)
        self.store.add_dj(name, mail)
        self.d_name.value = ""
        self.d_mail.value = ""
        self.reload_all(None)
        self._di("DJ angelegt.")

    def del_dj(self, widget):
        i = self._index(self.d_table)
        if i is None or i >= len(self._djrows):
            return self._di("Erst einen DJ in der Liste antippen.", True)
        self.store.del_dj(self._djrows[i]["id"])
        self.reload_all(None)
        self._di("DJ geloescht.")

    def del_termin(self, widget):
        i = self._index(self.t_table)
        if i is None or i >= len(self._trows):
            return
        self.store.del_termin(self._trows[i]["id"])
        self.reload_all(None)

    def do_book(self, widget):
        lab = self.b_dj.value
        if lab not in self.djmap:
            return self._bi("Bitte zuerst einen DJ anlegen und oben auswaehlen.", True)
        date = (self.b_date.value or "").strip()
        try:
            datetime.date.fromisoformat(date)
        except Exception:
            return self._bi("Datum als JJJJ-MM-TT, z. B. %s." % datetime.date.today().isoformat(), True)
        von = (self.b_von.value or "").strip()
        bis = (self.b_bis.value or "").strip()
        if not re.match(r"^\d\d:\d\d$", von) or not re.match(r"^\d\d:\d\d$", bis):
            return self._bi("Zeit als HH:MM, z. B. 22:00.", True)
        d1 = date if bis > von else (datetime.date.fromisoformat(date) + datetime.timedelta(days=1)).isoformat()
        self.store.book(self.djmap[lab], core.iso(date, von), core.iso(d1, bis),
                        (self.b_titel.value or "").strip(), (self.b_ort.value or "").strip())
        self.b_titel.value = ""
        self.b_ort.value = ""
        self.reload_all(None)
        self._bi("Gebucht: %s am %s." % (lab.split(" (")[0], date))


def main():
    return PADJPlaner("PA DJ-Planer", "de.tpfeiffer.padjplaner")
