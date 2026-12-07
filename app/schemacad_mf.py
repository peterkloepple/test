# -*- coding: utf-8 -*-
# PA SchemaCAD - Media Flow-Projekte als Projekte (ab 2.0.0) - in Konstruktion und Schaltplan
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
        if hasattr(self.sch, "mf_projects_list"):        # Schaltplan part 4.16.4+: one list for both parts
            self.cache = [dict(e, info=", ".join(x for x in (e.get("kunde"), e.get("ort")) if x)) for e in self.sch.mf_projects_list(parent)]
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

    # ---- one folder per Media Flow project, shared by both parts:
    #      Projekte\Media Flow\<Nr Name>\<Nr Name>.pacadprj (Konstruktion) and <Nr Name>.paschem (Schaltplan)
    def folder_for(self, e):
        S, P = self.shell.S, self.shell.C.PJ
        title = S.prj_safe_name(("%s %s" % (e.get("nr", ""), e.get("name", ""))).strip()) or "Media Flow %s" % e["id"]
        return os.path.join(P.docs_root(), "Media Flow", title), title

    def cad_project(self, e, plan=None, activate=True):
        """project file of the Konstruktion for this Media Flow project (created once), plan assigned, activated"""
        P = self.shell.C.PJ
        path = next((p for p in P.PRJ.paths() if P.mf_of(p) == e["id"] and os.path.isfile(p)), None)
        if path is None:
            folder, title = self.folder_for(e)
            if plan:
                folder = os.path.dirname(plan)
            path = os.path.join(folder, title + P.EXT)
            if not (os.path.isfile(path) and P.mf_of(path) == e["id"]):
                pr = P.Project(path, title)
                pr.meta["beschreibung"] = "Media Flow-Projekt %s%s" % (title, (" - " + ", ".join(x for x in (e.get("kunde"), e.get("ort")) if x))
                                                                       if (e.get("kunde") or e.get("ort")) else "")
                pr.meta["mediaflow_id"] = e["id"]
                pr.meta["mediaflow_nr"] = e.get("nr", "")
                pr.meta["mediaflow_name"] = e.get("name", "")
                if e.get("kunde"):
                    pr.meta["kunde"] = e["kunde"]
                pr.save()
            P.PRJ.register(path)
        try:
            pr = P.Project.load(path)
            if plan and not any(os.path.normcase(pr.abs(f["path"])) == os.path.normcase(os.path.abspath(plan)) for f in pr.files):
                pr.add_file(plan, "plan")
                pr.save()
            act = P.PRJ.active()
            if activate and not (act.path and os.path.normcase(os.path.abspath(act.path)) == os.path.normcase(os.path.abspath(path))):
                P.PRJ.activate(path)
            else:
                P.PRJ.reload()
            P.PRJ.notify()
        except Exception:
            pass
        return path

    def open(self, e, parent=None):
        """Konstruktion: project list -> project of this Media Flow project; the plan comes from the Schaltplan part"""
        try:
            path = self.cad_project(e, activate=False)
        except Exception as ex:
            QMessageBox.warning(parent, "Media Flow", "Das Projekt ließ sich nicht anlegen:\n%s" % ex)
            return None
        folder = os.path.dirname(path)
        has_plan = any(f.lower().endswith(".paschem") for f in os.listdir(folder)) if os.path.isdir(folder) else False
        if not has_plan:
            QTimer.singleShot(300, lambda: self.first_plan(e))
        return path

    def first_plan(self, e):
        """first opening: the Schaltplan part creates the plan (asks for the reserved material)"""
        self.shell.show_mode("sch")
        self.sch.mf_project_open(e)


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
    # Schaltplan part: its project folder = Projekte of PA SchemaCAD; opening a Media Flow project there also creates /
    # activates the project of the Konstruktion in the same folder
    S, sch = shell.S, shell.sch
    if hasattr(S, "prj_root"):
        S.prj_root = lambda: P.docs_root()
    if hasattr(sch, "mf_project_open"):
        orig_open = sch.mf_project_open

        def mf_project_open(e):
            ok = orig_open(e)
            if ok and sch.path:
                try:
                    prov.cad_project(e, sch.path)
                except Exception:
                    pass
                shell._title()
            return ok
        sch.mf_project_open = mf_project_open
    return prov
