# -*- coding: utf-8 -*-
# PA SchemaCAD - Media Flow-Projekte als Projekte (ab 2.0.0)
# Autor: T. Pfeiffer
#
# In the project lists (start dialog, Datei > Neu, Datei > Projekte) there is a group "Media Flow-Projekte":
#   - lists the projects of Mertens Media Flow (login and data of the Schematic part: Bibliothek > Media Flow)
#   - double click = the Media Flow project becomes a PA SchemaCAD project (folder Projekte\Media Flow\<Nr Name>)
#     with the Media Flow number and id in the project data; on first opening the material reserved for the
#     project in Media Flow comes as a plan (Schaltpläne\<Nr Name>.paschem) - work in it like in every project
#   - already created Media Flow projects stay in the group (marked by their Media Flow id)

import os
import re

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox, QDialog

VERSION = "2.0.0"


def _safe(t):
    t = re.sub(r'[\\/<>:"|?*\x00-\x1f]', "_", str(t)).strip(" .")
    return t[:80] or "Projekt"


class MediaFlowProjects(object):
    """provider for pacad_project.MEDIAFLOW"""

    def __init__(self, shell):
        self.shell = shell
        self.cache = None              # list of entries after the first load in this session
        self.res = []                  # reservations
        self.pk = ""

    @property
    def sch(self):
        return self.shell.sch

    def usable(self):
        return all(hasattr(self.sch, n) for n in ("mf_client", "mf_dialog", "bg_call"))

    def logged_in(self):
        if not self.usable():
            return False
        try:
            return bool(self.sch.mf_client().refresh)
        except Exception:
            return False

    def login(self, parent=None):
        self.sch.mf_dialog()
        self.cache = None
        return self.logged_in()

    def projects(self, parent=None):
        if self.cache is not None:
            return self.cache
        S, sch = self.shell.S, self.sch
        mf = sch.mf_client()

        def job():
            if not mf.key:
                mf.find_key()
            mf.renew()
            pr = mf.rows("projects", "select=*")
            try:
                rs = mf.rows("project_material_reservations", "select=*&status=eq.active")
            except Exception as ex:
                if getattr(ex, "status", None) not in (400, 404):
                    raise
                try:
                    rs = mf.rows("project_material_reservations", "select=*")
                except Exception:
                    rs = []
            return pr, rs
        pr, rs = sch.bg_call(job, "Media Flow: Projekte werden geladen ...", parent)
        sch.set.setValue("mf/key", mf.key)
        sch.set.setValue("mf/rt", mf.refresh)
        pr = [p for p in pr if isinstance(p, dict) and p.get("id")]
        pids = {str(p["id"]) for p in pr}
        keys = sorted({k for r in rs[:300] for k in r})
        self.pk = next((k for k in ["project_id"] + keys if k not in ("id", "material_id") and
                        any(str(r.get(k)) in pids for r in rs)), "")
        self.res = rs
        cnt = {}
        for r in rs:
            cnt[str(r.get(self.pk))] = cnt.get(str(r.get(self.pk)), 0) + 1
        out = []
        lab = S.mf_label
        for p in pr:
            num, nk = lab(p, ("projectnumber", "projektnummer", "number", "nummer", "ordernumber", "wwsnumber", "code"))
            name, k2 = lab(p, ("name", "title", "projectname", "bezeichnung", "titel", "description"), (nk,))
            cust, _k = lab(p, ("customer", "kunde", "customername", "client", "company", "firma"), (nk, k2))
            place, _k = lab(p, ("city", "ort", "location", "standort", "address", "adresse"), (nk, k2))
            out.append({"id": str(p["id"]), "nr": num, "name": name or str(p["id"]), "n": cnt.get(str(p["id"]), 0),
                        "info": ", ".join(x for x in (cust, place) if x), "kunde": cust})
        out.sort(key=lambda e: (e["n"] == 0, ("%s %s" % (e["nr"], e["name"])).lower()))
        self.cache = out
        return out

    # ---- open = create the local project (once), then the plan with the reserved material
    def open(self, e, parent=None):
        P = self.shell.C.PJ
        title = ("%s %s" % (e.get("nr", ""), e.get("name", ""))).strip()
        folder = os.path.join(P.docs_root(), "Media Flow", _safe(title))
        path = os.path.join(folder, _safe(title) + P.EXT)
        for p in P.PRJ.paths():                       # created earlier (maybe moved): same Media Flow id
            if P.mf_of(p) == e["id"] and os.path.isfile(p):
                return p
        if os.path.isfile(path) and P.mf_of(path) == e["id"]:
            return path
        pr = P.Project(path, title)
        pr.meta["beschreibung"] = "Media Flow-Projekt %s%s" % (title, (" - " + e["info"]) if e.get("info") else "")
        pr.meta["mediaflow_id"] = e["id"]
        pr.meta["mediaflow_nr"] = e.get("nr", "")
        pr.meta["mediaflow_name"] = e.get("name", "")
        if e.get("kunde"):
            pr.meta["kunde"] = e["kunde"]
        if "Schaltpläne" not in pr.subdirs:
            pr.subdirs.append("Schaltpläne")
        try:
            pr.save()
        except Exception as ex:
            QMessageBox.warning(parent, "Media Flow", "Das Projekt ließ sich nicht anlegen:\n%s" % ex)
            return None
        QTimer.singleShot(300, lambda: self.first_plan(e, path))
        return path

    def first_plan(self, e, prj_path):
        """first opening: material reserved in Media Flow as a plan in the project"""
        shell, sch = self.shell, self.sch
        if not e.get("n"):
            shell.cad.statusBar().showMessage("Media Flow-Projekt angelegt - in Media Flow ist dafür kein Material reserviert.", 8000)
            return
        if QMessageBox.question(shell, "Media Flow", "Projekt %s %s ist angelegt.\n\nDas in Media Flow reservierte Material "
                                "(%d Positionen) jetzt als Schaltplan in das Projekt übernehmen?" % (e.get("nr", ""), e.get("name", ""), e["n"]),
                                QMessageBox.Yes | QMessageBox.No) != QMessageBox.Yes:
            return
        self.make_plan(e, prj_path)

    def make_plan(self, e, prj_path, ask=True):
        shell, sch, S = self.shell, self.sch, self.shell.S
        shell.show_mode("sch")
        if not sch.ask_save():
            return None
        keep = sch.ask_save
        sch.ask_save = lambda: True
        try:
            sch.file_new()
        finally:
            sch.ask_save = keep
        sch.prj["title"] = e.get("name") or sch.prj.get("title", "")
        sch.prj["number"] = e.get("nr", "")
        if e.get("kunde"):
            sch.prj["customer"] = e["kunde"]
        old = S.MFProjectDialog

        class _Pick(object):                           # project is already chosen: no list
            def __init__(self, *_a, **_k):
                pass

            def exec(self):
                return QDialog.Accepted

            def pid(self):
                return e["id"]

            def deleteLater(self):
                pass
        S.MFProjectDialog = _Pick
        try:
            n = sch.mf_project(shell)
        finally:
            S.MFProjectDialog = old
        P = shell.C.PJ
        title = _safe(("%s %s" % (e.get("nr", ""), e.get("name", ""))).strip())
        d = os.path.join(os.path.dirname(prj_path), "Schaltpläne")
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, title + "." + S.EXT)
        k = 2
        while os.path.exists(path):
            path = os.path.join(d, "%s (%d).%s" % (title, k, S.EXT))
            k += 1
        sch.path = path
        sch.file_save()
        try:
            pr = P.PRJ.active()
            if pr.path and os.path.normcase(os.path.abspath(pr.path)) == os.path.normcase(os.path.abspath(prj_path)):
                pr.add_file(path, "plan")
                pr.save()
                P.PRJ.notify()
        except Exception:
            pass
        shell._title()
        return n


def install(shell):
    """register the provider in the project module and open plans of a project in the Schaltplan area"""
    P = shell.C.PJ
    prov = MediaFlowProjects(shell)
    if prov.usable():
        P.MEDIAFLOW = prov
    cad = shell.cad
    orig = cad.open_project_file

    def open_project_file(path, *a, **k):
        if os.path.splitext(path)[1].lower() in (".paschem", ".s07", ".json"):
            return shell.open_any(path)
        return orig(path, *a, **k)
    cad.open_project_file = open_project_file
    return prov
