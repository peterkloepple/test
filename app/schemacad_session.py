# -*- coding: utf-8 -*-
# PA SchemaCAD - an derselben Stelle weiterarbeiten (ab 2.0.1)
# Autor: T. Pfeiffer
#
# Every 30 s and at every mode switch the state of the work is written to Dokumente\PA SchemaCAD\Programm\sitzung.json:
#   area (Konstruktion / Schaltplan), active project, open part / assembly / plan, unsaved changes as copies in
#   Programm\Wiederherstellung. A normal end marks the file as 'sauber'.
# At the next start the program asks whether to continue at the same place - always after a crash (with the unsaved
# changes), after a normal end when work was open (can be switched off in the question).

import os
import json
import time
import shutil

from PySide6.QtCore import QTimer, QSettings
from PySide6.QtWidgets import QMessageBox, QCheckBox

VERSION = "2.0.1"


def prog_dir():
    import pacad_update as U
    d = U.home_dir()                                  # Dokumente\PA SchemaCAD\Programm
    os.makedirs(d, exist_ok=True)
    return d


def state_file():
    return os.path.join(prog_dir(), "sitzung.json")


def rec_dir():
    d = os.path.join(prog_dir(), "Wiederherstellung")
    os.makedirs(d, exist_ok=True)
    return d


class Session(object):

    def __init__(self, shell):
        self.shell = shell
        self.prev = None
        try:
            with open(state_file(), "r", encoding="utf-8") as fh:
                self.prev = json.load(fh)
        except Exception:
            self.prev = None
        self.ready = False
        self.timer = QTimer(shell)
        self.timer.timeout.connect(self.save)
        self.timer.start(30000)

    # ---- write
    def save(self, clean=False):
        if not self.ready and not clean:
            return
        sh, cad, sch = self.shell, self.shell.cad, self.shell.sch
        st = {"version": getattr(__import__("sys").modules.get(type(sh).__module__), "VERSION", ""), "zeit": time.strftime("%d.%m.%Y %H:%M:%S"), "sauber": bool(clean),
              "bereich": sh.mode, "projekt": "", "cad": {}, "asm": "", "sch": {}}
        try:
            P = sh.C.PJ
            st["projekt"] = P.PRJ.active().path or ""
        except Exception:
            pass
        rd = rec_dir()
        try:                                          # Konstruktion: open part
            doc = cad.doc
            if getattr(doc, "features", None) or getattr(doc, "path", None):
                c = {"path": doc.path or "", "dirty": bool(getattr(cad, "dirty", False)), "kopie": ""}
                if c["dirty"] and not clean:
                    cp = os.path.join(rd, "konstruktion.pacad")
                    keep = doc.path
                    with open(cp + ".tmp", "w", encoding="utf-8") as fh:
                        json.dump(doc.to_dict(), fh, ensure_ascii=False)
                    os.replace(cp + ".tmp", cp)
                    doc.path = keep
                    c["kopie"] = cp
                st["cad"] = c
        except Exception:
            pass
        try:                                          # assembly window
            aw = getattr(cad, "asm_win", None)
            if aw is not None and aw.isVisible():
                st["asm"] = getattr(aw, "path", "") or getattr(getattr(aw, "asm", None), "path", "") or ""
        except Exception:
            pass
        try:                                          # Schaltplan: open plan
            mod = bool(sch.modified())
            has = bool(sch.path) or mod
            if has:
                s = {"path": sch.path or "", "dirty": mod, "kopie": ""}
                if mod and not clean:
                    cp = os.path.join(rd, "schaltplan.paschem")
                    with open(cp + ".tmp", "w", encoding="utf-8") as fh:
                        json.dump(sch.doc(), fh, ensure_ascii=False)
                    os.replace(cp + ".tmp", cp)
                    s["kopie"] = cp
                st["sch"] = s
        except Exception:
            pass
        try:
            with open(state_file() + ".tmp", "w", encoding="utf-8") as fh:
                json.dump(st, fh, ensure_ascii=False, indent=1)
            os.replace(state_file() + ".tmp", state_file())
        except Exception:
            pass

    def end(self):
        """normal end: state with 'sauber', no copies needed"""
        self.timer.stop()
        self.save(clean=True)
        shutil.rmtree(os.path.join(prog_dir(), "Wiederherstellung"), ignore_errors=True)

    # ---- question at the start
    def has_work(self, p):
        return bool(p and (p.get("cad") or p.get("sch") or p.get("asm")))

    def ask(self):
        """True = continued at the same place (start project dialog is then skipped)"""
        p = self.prev
        self.ready = True
        if not self.has_work(p):
            return False
        crash = not p.get("sauber", False)
        qs = QSettings("PA_SchemaCAD", "Sitzung")
        if not crash and qs.value("fragen_normal", "1") == "0":
            return False
        lines = []
        if p.get("projekt"):
            lines.append("Projekt: %s" % os.path.splitext(os.path.basename(p["projekt"]))[0])
        if p.get("cad"):
            c = p["cad"]
            lines.append("Konstruktion: %s%s" % (os.path.basename(c.get("path") or "") or "unbenanntes Bauteil",
                                                  "  (ungespeicherte Änderungen)" if c.get("kopie") else ""))
        if p.get("asm"):
            lines.append("Baugruppe: %s" % os.path.basename(p["asm"]))
        if p.get("sch"):
            s = p["sch"]
            lines.append("Schaltplan: %s%s" % (os.path.basename(s.get("path") or "") or "unbenannter Plan",
                                                "  (ungespeicherte Änderungen)" if s.get("kopie") else ""))
        lines.append("Bereich: %s" % ("Schaltplan" if p.get("bereich") == "sch" else "Konstruktion"))
        head = ("PA SchemaCAD wurde am %s nicht richtig beendet (Absturz).\n\n" % p.get("zeit", "") if crash else
                "Zuletzt (%s) warst du hier:\n\n" % p.get("zeit", ""))
        box = QMessageBox(QMessageBox.Question, "PA SchemaCAD", head + "\n".join(lines) +
                          "\n\nAn derselben Stelle weiterarbeiten?", QMessageBox.Yes | QMessageBox.No, self.shell)
        box.button(QMessageBox.Yes).setText("Ja, weiterarbeiten")
        box.button(QMessageBox.No).setText("Nein, neu beginnen")
        box.setDefaultButton(QMessageBox.Yes)
        cb = None
        if not crash:
            cb = QCheckBox("Auch nach normalem Beenden fragen (nach einem Absturz wird immer gefragt)")
            cb.setChecked(True)
            box.setCheckBox(cb)
        ans = box.exec()
        if cb is not None:
            qs.setValue("fragen_normal", "1" if cb.isChecked() else "0")
        if ans != QMessageBox.Yes:
            return False
        self.restore(p)
        return True

    def restore(self, p):
        sh, cad, sch = self.shell, self.shell.cad, self.shell.sch
        msgs = []
        try:
            if p.get("projekt") and os.path.isfile(p["projekt"]):
                P = sh.C.PJ
                act = P.PRJ.active()
                if not (act.path and os.path.normcase(act.path) == os.path.normcase(p["projekt"])):
                    P.PRJ.register(p["projekt"])
                    P.PRJ.activate(p["projekt"])
        except Exception as ex:
            msgs.append("Projekt: %s" % ex)
        c = p.get("cad") or {}
        try:
            if c.get("kopie") and os.path.isfile(c["kopie"]):
                cad.open_path(c["kopie"])
                cad.doc.path = c.get("path") or None
                cad.mark_dirty(True)
            elif c.get("path") and os.path.isfile(c["path"]):
                cad.open_path(c["path"])
        except Exception as ex:
            msgs.append("Konstruktion: %s" % ex)
        try:
            if p.get("asm") and os.path.isfile(p["asm"]):
                cad.open_path(p["asm"])
        except Exception as ex:
            msgs.append("Baugruppe: %s" % ex)
        s = p.get("sch") or {}
        try:
            keep = sch.ask_save
            sch.ask_save = lambda: True
            try:
                if s.get("kopie") and os.path.isfile(s["kopie"]):
                    sch.file_open(s["kopie"])
                    sch.path = s.get("path") or None
                    sch.saved = None                  # unsaved changes again
                    sch.refresh_all()
                elif s.get("path") and os.path.isfile(s["path"]):
                    sch.file_open(s["path"])
            finally:
                sch.ask_save = keep
        except Exception as ex:
            msgs.append("Schaltplan: %s" % ex)
        sh.show_mode("sch" if p.get("bereich") == "sch" else "cad")
        try:
            sh._title()
        except Exception:
            pass
        if msgs:
            QMessageBox.warning(sh, "PA SchemaCAD", "Nicht alles ließ sich wiederherstellen:\n\n" + "\n".join(msgs))
        else:
            sh.cad.statusBar().showMessage("Weiter an derselben Stelle wie am %s." % p.get("zeit", ""), 8000)
