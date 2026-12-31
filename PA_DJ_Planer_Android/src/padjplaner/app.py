"""PA DJ-Planer - Android-App (Geruest). Spaeter kommt die komplette Logik dazu."""
import os
import sqlite3

import toga
from toga.style.pack import COLUMN, Pack


def data_dir():
    base = os.environ.get("ANDROID_APP_DATA") or os.path.expanduser("~")
    d = os.path.join(base, "PA_DJ_Planer")
    os.makedirs(d, exist_ok=True)
    return d


class PADJPlaner(toga.App):
    def startup(self):
        # Eigene Datenbank auf dem Geraet anlegen (Nachweis, dass Speicher funktioniert).
        db = os.path.join(data_dir(), "dj_planer.db")
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE IF NOT EXISTS start(zeit TEXT)")
        con.execute("INSERT INTO start(zeit) VALUES (datetime('now'))")
        con.commit()
        n = con.execute("SELECT COUNT(*) FROM start").fetchone()[0]
        con.close()

        box = toga.Box(style=Pack(direction=COLUMN, margin=24, gap=12, background_color="#181314"))
        box.add(toga.Label("PA DJ-Planer", style=Pack(font_size=26, font_weight="bold", color="#F7F2F2")))
        box.add(toga.Label("Android-App - das Geruest laeuft.", style=Pack(color="#F7F2F2")))
        box.add(toga.Label("Datenbank angelegt, %d Start(s) gezaehlt." % n, style=Pack(color="#B3A7A8")))
        box.add(toga.Label("Als Naechstes: DJs, Kalender, Buchungen und der Abgleich mit dem PC.",
                           style=Pack(color="#B3A7A8")))

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = box
        self.main_window.show()


def main():
    return PADJPlaner("PA DJ-Planer", "de.tpfeiffer.padjplaner")
