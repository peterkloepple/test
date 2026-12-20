# -*- coding: utf-8 -*-
# PA Rechnung - iPhone/iPad-App v1.3.0 (Programm v3.8.1, holt neuere vom PC)
# v1.3.0: Abgleich auch, wenn das iPhone einschlaeft / die App in den Hintergrund geht:
#   - Bildschirm aus oder App verlassen: iOS gibt der App noch bis zu ~30 s - darin laeuft ein Abgleich zu Ende
#     (beginBackgroundTask), damit gerade Eingegebenes beim PC ankommt
#   - im Hintergrund: Hintergrundaktualisierung (BGAppRefreshTask) - iOS weckt die App von Zeit zu Zeit (fruehestens
#     alle 15 Minuten, wann genau entscheidet iOS) fuer einen Abgleich
#   - wieder vorne / iPhone entsperrt: sofort ein Abgleich
# v1.1.0: Programm-Updates kommen beim Abgleich vom PC (starter.py) - kein neuer Bau fuer jede Programmversion.
# Startet das komplette Programm (Ordner "programm") auf dem Geraet und zeigt es im eigenen Fenster (WKWebView).
# Daten: "Dateien"-App -> Auf meinem iPhone -> PA Rechnung -> PA Rechnung Daten (Datenbank, Belege, Projekte).
# Oeffnen von PDFs/Exporten: iOS-Teilen-Blatt (Drucken, Mail, In Dateien sichern, Oeffnen in ...).
# Abgleich mit dem PC: im Programm unter "Abgleich".
# Autor: T. Pfeiffer
import builtins
import os
import threading
import traceback

import toga
from toga.style import Pack

from parechnung import starter

APP_IOS_VERSION = "1.3.0"
BG_ID = "de.tpfeiffer.parechnung.abgleich"          # must be listed in Info.plist (BGTaskSchedulerPermittedIdentifiers)
HERE = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.join(HERE, "programm")


# program versions fetched from the PC (not in "Documents": must not be touched by the file sync or the Files app)
PROG_UPDATES = os.path.join(os.path.expanduser("~"), "Library", "Application Support", "PARechnung", "programm")


class PARechnung(toga.App):
    def startup(self):
        print(f"INIT PA Rechnung iOS-App v{APP_IOS_VERSION}")
        self.main_window = toga.MainWindow(title=self.formal_name)
        self.info = toga.Label("PA Rechnung startet …", style=Pack(margin=30, font_size=17, text_align="center"))
        self.main_window.content = toga.Box(children=[self.info], style=Pack(direction="column", align_items="center", justify_content="center", flex=1))
        self.main_window.show()
        self._keep = []                                      # ObjC blocks must stay alive
        self._sync_laeuft = threading.Lock()
        self._bg_einrichten()
        threading.Thread(target=self._start_program, daemon=True).start()

    # ---- v1.3.0: sync while the iPhone sleeps
    def _bg_einrichten(self):
        try:
            from rubicon.objc import ObjCClass, Block, ObjCInstance
            from rubicon.objc.runtime import objc_id
        except Exception:
            traceback.print_exc()
            return
        self._Block, self._ObjCInstance, self._objc_id = Block, ObjCInstance, objc_id
        # background refresh: registration must happen while the app finishes launching (= now)
        try:
            from rubicon.objc.runtime import load_library
            load_library("BackgroundTasks")
            BGTaskScheduler = ObjCClass("BGTaskScheduler")
            h = Block(self._bg_refresh, None, objc_id)
            self._keep.append(h)
            ok = BGTaskScheduler.sharedScheduler.registerForTaskWithIdentifier(BG_ID, usingQueue=None, launchHandler=h)
            print("INIT Hintergrund-Abgleich angemeldet:", bool(ok))
        except Exception:
            traceback.print_exc()
        try:
            nc = ObjCClass("NSNotificationCenter").defaultCenter
            for name, fn in (("UIApplicationDidEnterBackgroundNotification", self._ins_hintergrund),
                             ("UIApplicationWillEnterForegroundNotification", self._nach_vorne)):
                b = Block(lambda note, fn=fn: fn(), None, objc_id)
                self._keep.append(b)
                self._keep.append(nc.addObserverForName(name, object=None, queue=None, usingBlock=b))
        except Exception:
            traceback.print_exc()

    def _abgleich(self, grund):
        """one sync; never two at the same time"""
        if not self._sync_laeuft.acquire(blocking=False):
            return False, "läuft schon"
        try:
            ok, txt = starter.abgleich(grund)
            print(f"INIT Abgleich ({grund}):", ok, txt[:160])
            return ok, txt
        finally:
            self._sync_laeuft.release()

    def _ins_hintergrund(self):
        """screen off / app left: finish a sync within the time iOS still gives, then plan the background refresh"""
        self._bg_planen()
        try:
            from rubicon.objc import ObjCClass
            app = ObjCClass("UIApplication").sharedApplication
            box = {"id": 0}

            def fertig():
                tid, box["id"] = box["id"], 0
                if tid:
                    try:
                        app.endBackgroundTask(tid)
                    except Exception:
                        pass
            ende = self._Block(fertig, None)
            self._keep.append(ende)
            box["id"] = app.beginBackgroundTaskWithName("PA Rechnung Abgleich", expirationHandler=ende)

            def lauf():
                try:
                    self._abgleich("Bildschirm aus")
                finally:
                    fertig()
            threading.Thread(target=lauf, daemon=True).start()
        except Exception:
            traceback.print_exc()

    def _nach_vorne(self):
        threading.Thread(target=self._abgleich, args=("wieder vorne",), daemon=True).start()

    def _bg_planen(self):
        try:
            from rubicon.objc import ObjCClass
            req = ObjCClass("BGAppRefreshTaskRequest").alloc().initWithIdentifier(BG_ID)
            req.earliestBeginDate = ObjCClass("NSDate").dateWithTimeIntervalSinceNow(15 * 60)
            ObjCClass("BGTaskScheduler").sharedScheduler.submitTaskRequest(req, error=None)
        except Exception:
            traceback.print_exc()

    def _bg_refresh(self, task_ptr):
        """iOS woke the app in the background: plan the next one, sync, report done"""
        try:
            task = self._ObjCInstance(task_ptr)
        except Exception:
            traceback.print_exc()
            return
        self._bg_planen()
        box = {"fertig": False}

        def melden(ok):
            if not box["fertig"]:
                box["fertig"] = True
                try:
                    task.setTaskCompletedWithSuccess(bool(ok))
                except Exception:
                    traceback.print_exc()
        ab = self._Block(lambda: melden(False), None)
        self._keep.append(ab)
        try:
            task.expirationHandler = ab
        except Exception:
            pass

        def lauf():
            ok = False
            try:
                ok, _t = self._abgleich("Hintergrund")
            finally:
                melden(ok)
        threading.Thread(target=lauf, daemon=True).start()

    # ---- program in a background thread (database, modules, server on 127.0.0.1 only)
    def _start_program(self):
        try:
            docs = os.path.join(os.path.expanduser("~"), "Documents", "PA Rechnung Daten")
            os.makedirs(docs, exist_ok=True)
            os.environ["PA_RECHNUNG_DATA"] = docs
            os.environ["PA_RECHNUNG_PLATTFORM"] = "ios"
            builtins.PA_OPEN_HOOK = self._open_file
            url, info = starter.start(PROG, PROG_UPDATES)
            print("INIT Programm:", info)
            self.loop.call_soon_threadsafe(self._show, url)
        except Exception:
            err = traceback.format_exc()
            print(err)
            self.loop.call_soon_threadsafe(self._fail, err)

    def _show(self, url):
        self.web = toga.WebView(url=url, style=Pack(flex=1))
        try:
            self.web.user_agent = (self.web.user_agent or "Mozilla/5.0 (iPhone)") + " PARechnung-iOS/" + APP_IOS_VERSION
        except Exception:
            pass
        self.web.url = url
        self.main_window.content = self.web

    def _fail(self, err):
        self.info.text = "Das Programm konnte nicht starten:\n\n" + err[-1500:]

    # ---- "Oeffnen" from the program (PDF, export, beleg): share sheet with print / mail / files / open in
    def _open_file(self, path):
        if not os.path.exists(path):
            return False
        self.loop.call_soon_threadsafe(self._share, path)
        return True

    def _share(self, path):
        try:
            from rubicon.objc import ObjCClass
            NSURL = ObjCClass("NSURL")
            UIActivityViewController = ObjCClass("UIActivityViewController")
            UIApplication = ObjCClass("UIApplication")
            vc = UIActivityViewController.alloc().initWithActivityItems([NSURL.fileURLWithPath(path)], applicationActivities=None)
            root = UIApplication.sharedApplication.keyWindow.rootViewController
            while root.presentedViewController is not None:
                root = root.presentedViewController
            pop = vc.popoverPresentationController          # iPad: share sheet needs an anchor
            if pop is not None:
                pop.sourceView = root.view
                try:
                    from rubicon.objc.types import CGRect, CGPoint, CGSize
                    b = root.view.bounds
                    pop.sourceRect = CGRect(CGPoint(b.size.width / 2, 60), CGSize(1, 1))
                except Exception:
                    pass
            root.presentViewController(vc, animated=True, completion=None)
        except Exception:
            traceback.print_exc()


def main():
    return PARechnung("PA Rechnung", "de.tpfeiffer.parechnung")
