# -*- coding: utf-8 -*-
# PA SchemaCAD - schemacad_feedback.py
# Version : 2.1.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : the Feedback button of PA Schematic (4.16.5 and newer) for ALL of PA SchemaCAD (v2.1.0):
#           - button "Feedback" in the bar on top (Konstruktion and Schaltplan)
#           - the same button in every larger window of the program (drawing, sketch, assembly, plan viewer,
#             analysis, project windows, settings ...) - top right, also while such a window blocks the main window
#           - Strg+F12 everywhere
#           The feedback window is the one of the Schaltplan part (text, screenshots, pictures, files, e-mail via
#           Outlook / mail server / ZIP). Here it takes the screenshot of the window one works in, names PA SchemaCAD
#           with version and area, and can attach the open part, the open drawing and the crash logs of PA SchemaCAD.
import os
import shutil

from PySide6.QtCore import Qt, QObject, QEvent, QTimer
from PySide6.QtWidgets import (QApplication, QDialog, QMainWindow, QToolButton, QMessageBox, QFileDialog, QCheckBox,
                               QProgressDialog, QInputDialog, QColorDialog, QFontDialog)

VERSION = "2.1.0"
APP = "PA SchemaCAD"
MIN_W, MIN_H = 620, 420                             # windows smaller than this get no button (questions, small forms)
STYLE = ("QToolButton { color: #FFFFFF; background: #0A84FF; border: 0; border-radius: 4px; padding: 2px 10px; "
         "font-weight: bold; } QToolButton:hover { background: #409CFF; }")
TIP = ("Problem oder Wunsch melden - mit Bildschirmfoto, Bildern und Dateien, geht per E-Mail an den Entwickler  "
       "(Strg+F12, überall im Programm)")


class _NoShow(QToolButton):
    """stands in for the corner button of the Schaltplan part (the bar on top has the button for both parts)"""

    def setVisible(self, on):
        super().setVisible(False)


class Feedback(QObject):

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.sch = win.sch
        self.S = win.S
        self.busy = False
        self.ok = hasattr(self.S, "FeedbackDialog") and hasattr(self.sch, "fb_send_outlook")
        self.buttons = {}
        if not self.ok:
            return
        self._wrap()
        # the bar on top
        b = QToolButton()
        b.setText("Feedback")
        b.setToolTip(TIP)
        b.setCursor(Qt.PointingHandCursor)
        b.setStyleSheet(STYLE)
        b.setObjectName("sc_feedback")
        b.clicked.connect(lambda: self.open())
        win.bar.layout().addSpacing(10)
        win.bar.layout().addWidget(b)
        self.b_top = b
        # the corner button of the Schaltplan part would be a second one in the same window
        try:
            old = self.sch.menuBar().cornerWidget(Qt.TopRightCorner)
            dummy = _NoShow(self.sch)
            dummy.hide()
            self.sch.menuBar().setCornerWidget(None, Qt.TopRightCorner)
            if old is not None:
                old.hide()
            self.sch.fb_btn = dummy
        except Exception as e:
            print("Feedback (Ecke):", e)
        QApplication.instance().installEventFilter(self)

    # ---- PA SchemaCAD in subject, text and logs
    def _wrap(self):
        sch, win = self.sch, self.win

        def subj(s):
            return s.replace("PA Schematic Feedback", "PA SchemaCAD Feedback", 1) if isinstance(s, str) else s
        for name in ("fb_send_outlook", "fb_send_net", "fb_zip"):
            if hasattr(sch, name):
                orig = getattr(sch, name)
                setattr(sch, name, lambda s, *a, _o=orig, **k: _o(subj(s), *a, **k))
        if hasattr(sch, "fb_sysinfo"):
            orig_info = sch.fb_sysinfo

            def info():
                try:
                    base = orig_info()
                except Exception as e:
                    base = "\n(Rechnerdaten: %s)\n" % e
                C = win.C
                try:
                    cad = win.cad
                    extra = ("\n--- PA SchemaCAD ---\nPA SchemaCAD %s, Bereich: %s, Fenster: %s\nProjekt: %s\nKonstruktion: %s\n" % (
                        os.environ.get("PA_CAD_VERSION", "?"),
                        "Konstruktion" if win.mode == "cad" else "Schaltplan", self.ctx_title or "Hauptfenster",
                        C.PRJ.active().name, cad.doc.path or "(nicht gespeichert)"))
                except Exception as e:
                    extra = "\n--- PA SchemaCAD ---\n(%s)\n" % e
                return extra + base
            sch.fb_sysinfo = info
    ctx_title = ""

    # ---- the button in every larger window
    def _wants(self, w):
        if not isinstance(w, (QDialog, QMainWindow)) or not w.isWindow() or w is self.win:
            return False
        if isinstance(w, (QMessageBox, QFileDialog, QProgressDialog, QInputDialog, QColorDialog, QFontDialog, self.S.FeedbackDialog)):
            return False
        n = type(w).__name__
        if n.startswith("QPrint") or n in ("QPageSetupDialog",):
            return False
        return w.width() >= MIN_W and w.height() >= MIN_H

    def _place(self, w):
        b = self.buttons.get(w)
        if b is None:
            return
        try:
            b.adjustSize()
            b.move(w.width() - b.width() - 8, 6)
            b.raise_()
        except RuntimeError:
            self.buttons.pop(w, None)

    def _add(self, w):
        if w in self.buttons or not self._wants(w):
            return
        b = QToolButton(w)
        b.setText("Feedback")
        b.setToolTip(TIP)
        b.setCursor(Qt.PointingHandCursor)
        b.setStyleSheet(STYLE)
        b.setFocusPolicy(Qt.NoFocus)
        b.setObjectName("sc_feedback")
        b.clicked.connect(lambda _=False, w=w: self.open(w))
        self.buttons[w] = b
        w.destroyed.connect(lambda *_a, w=w: self.buttons.pop(w, None))
        b.show()
        self._place(w)

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t == QEvent.KeyPress:
            if ev.key() == Qt.Key_F12 and (ev.modifiers() & Qt.ControlModifier) and not ev.isAutoRepeat():
                QTimer.singleShot(0, lambda: self.open())
                return True
        elif t == QEvent.Show:
            if isinstance(obj, (QDialog, QMainWindow)) and obj not in self.buttons:
                QTimer.singleShot(0, lambda o=obj: self._late(o))
        elif t == QEvent.Resize:
            if obj in self.buttons:
                self._place(obj)
        return False

    def _late(self, w):
        try:
            if w.isVisible():
                self._add(w)
        except RuntimeError:
            pass

    # ---- open
    def open(self, ctx=None):
        if not self.ok or self.busy:
            return
        ctx = ctx or QApplication.activeModalWidget() or QApplication.activeWindow() or self.win
        if isinstance(ctx, self.S.FeedbackDialog):
            return
        try:
            ctx = ctx.window()
        except Exception:
            ctx = self.win
        self.busy = True
        try:
            self.ctx_title = "" if ctx is self.win else (ctx.windowTitle() or type(ctx).__name__)
            dlg = make_dialog(self, ctx)
            dlg.exec()
        except Exception as e:
            QMessageBox.warning(ctx, APP, "Das Feedback-Fenster ließ sich nicht öffnen:\n%s" % e)
        finally:
            self.busy = False
            self.ctx_title = ""


def make_dialog(fb, ctx):
    S, win, sch = fb.S, fb.win, fb.sch

    class Dialog(S.FeedbackDialog):
        """feedback window of the Schaltplan part, opened over the window one works in"""

        def __init__(self):
            super().__init__(sch)
            if ctx is not sch:
                self.setParent(ctx, self.windowFlags())          # over the window that is in front (also a blocking one)
            self.setWindowTitle("Feedback an den Entwickler - %s" % APP)
            self.c_cad = QCheckBox("Aktuelle Konstruktion / Zeichnung mitschicken")
            self.c_cad.setToolTip("Das offene Bauteil (gespeicherter Stand) und, wenn das Feedback aus einer Zeichnung kommt, die Zeichnung als PDF")
            lay = self.layout()
            i = lay.indexOf(self.c_plan)
            lay.insertWidget(i + 1 if i >= 0 else lay.count() - 2, self.c_cad)
            is_cad = win.mode == "cad" or ctx is not win
            if type(ctx).__name__ == "DrawingDialog":
                self.c_cad.setChecked(True)
            self.c_plan.setChecked(False)
            if not is_cad:
                self.c_cad.setChecked(False)

        def shot_app(self):
            self.hide()
            QApplication.processEvents()

            def go():
                try:
                    pm = ctx.grab()
                except Exception:
                    pm = win.grab()
                self.add_image(pm, "Bildschirmfoto des Fensters")
                self.show()
            QTimer.singleShot(350, go)

        def send(self):
            tmp = S.fb_tempdir()
            add = []
            if self.c_cad.isChecked():
                try:
                    p = win.cad.doc.path
                    if p and os.path.isfile(p):
                        add.append(p)
                except Exception:
                    pass
                if type(ctx).__name__ == "DrawingDialog":
                    try:
                        import schemacad_print as SP
                        q = os.path.join(tmp, "Zeichnung.pdf")
                        shutil.copyfile(SP.drawing_pdf(ctx), q)
                        add.append(q)
                    except Exception as e:
                        print("Feedback (Zeichnung):", e)
            if self.c_log.isChecked():
                try:
                    import pacad_update as U
                    for n in ("absturz.log", "start_fehler.log", "sitzung.json"):
                        p = os.path.join(U.home_dir(), n)
                        if os.path.isfile(p) and os.path.getsize(p) > 0:
                            q = os.path.join(tmp, "SchemaCAD_" + n)
                            with open(p, "rb") as a, open(q, "wb") as b:
                                a.seek(max(0, os.path.getsize(p) - 400000))
                                b.write(a.read())
                            add.append(q)
                except Exception as e:
                    print("Feedback (Protokolle):", e)
            self.add_files(add)
            super().send()

    return Dialog()


def install(win):
    return Feedback(win)
