# ==========================================================================
# PA CAD - PA_CAD_v7.6.0.py
# Version : 7.6.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : 3D-Konstruktionsprogramm: 2D-Skizzen mit Bemassung und
#           Abhaengigkeiten, Extrusion/Drehung, Skizzen auf Flaechen,
#           Metallbau-Profile, editierbare Normzeichnung (DWG/DXF/PDF),
#           Import/Export/Konverter, Physik + Traegerrechner,
#           Schnittstellen: PA Rechnung und Handy (Web-App im WLAN)
#           v2.0.0: Multifunktionsleiste, Schweissbaugruppe (mehrere Koerper)
#           mit Stueckliste, Schnittansicht, Kanten/Flaechen im 3D waehlen,
#           Skizze: Stutzen, Rundung, Vieleck, Langloch; Muster, Wandung
#           v5.1.0: CAD-Kern als Dienst fuer PA Rechnung (Start mit --dienst, ohne Fenster,
#           Modul pacad_dienst); beim Start wird der Ort des Starters fuer PA Rechnung vermerkt
#           v5.4.0: schneller - Netz, Huellquader und Masse je Koerper nur einmal gerechnet
#           (pacad_fast), Anzeige mit numpy, Auswahl in der Baugruppe faerbt nur um, Startbild
#           v5.4.1: Fehlerpruefung - Stueckliste auf A4 nicht mehr gequetscht (Zahlen nie gekuerzt),
#           Netz-Zwischenspeicher gegen gleichzeitigen Zugriff gesichert
#           v5.5.0: beim Programmstart wird gefragt, in welchem Projekt gearbeitet wird
#           (abschaltbar; nicht beim Oeffnen per Doppelklick auf eine Datei)
#           v5.6.0: Baugruppe - Spiegeln, Kopieren, 90 Grad drehen, Unterbaugruppe bilden / aufloesen,
#           Ansichtsdarstellungen, Schnittdarstellung, Explosion, Referenzbauteile;
#           Zeichnung - beliebig viele Ansichten aus jeder Richtung, Winkel- und Radiusmass,
#           Hinweistext, Oberflaechen- und Schweisssymbol, Bohrungstabelle, Positionsnummern automatisch
#           v5.7.0: Zeichnung - mehrere Blaetter, unterbrochene Ansicht, Zuschnitt, Ausbruch, Bauteile je
#           Ansicht ausblenden, Revisionstabelle, Form- und Lagetoleranzen, Bezug; Baugruppe - Gelenke
#           (Starr, Drehung, Zylindrisch, Planar), Schweissnaehte als Koerper
#           v5.8.0: Plan-Betrachter - jede DWG / DXF mit Plaenen wird vollstaendig dargestellt
#           (Bloecke, Texte, Masse, Schraffuren, Layer, Layouts), Messen, PDF, als Skizze uebernehmen
#           v5.9.0: DWG vollstaendig - 3D-Volumenkoerper (ACIS) werden zu Koerpern, Direktleser fuer
#           sehr alte / beschaedigte DWG, externe Referenzen, eigenes Planformat *.pacadplan
#           v5.9.1: auf echtem Windows getestet (Setup, Programm, 142 DWG, Inventor); DWG-Umwandler
#           wartet nicht mehr minutenlang bei schwierigen Dateien
#           v5.9.2: grosse DWG (ueber 100 MB) und Inventor-Zeichnungen als DWG oeffnen mit allen
#           Blaettern und Ansichten; Arbeitsfenster oeffnen ueber dem Hauptfenster in dessen Groesse
#           v6.0.0: Werkstoff-Bibliothek (pacad_mat.py) - 268 Werkstoffe: Metalle, Holz, Kunststoff,
#           Gummi, Glas, Stein ...; eigene Werkstoffe, Import / Export / Aktualisieren (*.pcmat, Excel, CSV)
#           v7.0.0: Umgebung Analyse (pacad_fea.py, pacad_fea_ui.py) - Gestellanalyse einer Baugruppe:
#           Stabmodell aus den Koerpern, Boden, Lager, Lastfaelle, Schwerkraft, Kraftdiagramme, Tests, Bericht
#           v7.0.1: Startbild (das erste Bild beim Programmstart) mit Pfeiffer Audio
#           v7.1.0: Zeichnung ohne geoeffnetes Modell (leeres Blatt, *.pacadzng), Modelle aus Dateien
#           als Ansichten einfuegen, von Hand zeichnen (Linienzug, Rechteck, Kreis, freies Mass)
#           v7.2.0: Abwicklung aus jedem Blechkoerper (pacad_unfold.py) per Rechtsklick direkt als bemasste
#           Zeichnung; DWG / DXF als Ansicht in der Zeichnung oeffnen
#           v7.3.0: DWG-Zeichnung oeffnet mit ihrem eigenen Schriftfeld; Schriftfelder aus DWG / DXF
#           als Vorlagen zur Auswahl
#           v7.3.1: Schriftfelder ohne Attribute (Inventor): Felder ueber die Beschriftung erkannt,
#           Feld in Vorlage per Klick setzen / alten Eintrag entfernen
#           v7.3.2: Lizenzvertrag (EULA 1.1.0) und Urhebervermerk (pacad_lizenz), Annahme beim ersten Start
#           v7.3.3: Startfehler 'wrapper loop when unwrapping module casadi' behoben (Import-Haken
#           von PySide6 stolperte ueber den Rechenkern)
#           v7.4.0 / 7.4.1: Lizenzschluessel (pacad_key, Pfeiffer-Lizenzsystem, Produkt PY-PACAD): ohne gueltigen
#           Schluessel startet PA CAD nicht; stuendliche Nachpruefung; Hilfe > Lizenzschluessel
#           v7.4.1: Startfehler 'No module named getpass' behoben (aeltere PA_CAD.exe ohne dieses Modul)
#           v7.4.2: Datei > Neu fragt zuerst nach dem Projekt (dieselbe Seite wie beim Programmstart)
#           v7.4.3: die Seite von Datei > Neu fragt auch, was angelegt wird: 3D-Modell, Zeichnung, Skizze,
#           Baugruppe - im gewaehlten Projekt; ViewCube wie Inventor (Rollpfeile 90 Grad, Dreiecke zur
#           Nachbarflaeche, Ziehen, Menue, Vorne / Oben festlegen, Ausgangsansicht); Start in der Ansicht Oben;
#           DWG R11 / R12 anderer Programme, gefuellte Flaechen, DWG in einzelne Elemente aufloesen
#           v7.4.4: Zeichnung - eine schlanke Werkzeugzeile mit Menues statt vier Zeilen; Positionsnummern
#                   aus der Stueckliste von Hand (Zeile fuer Zeile) und automatisch; Ansichten drehen
#                   (90 Grad, 180 Grad, freier Winkel) mit Massen, Texten und Positionsnummern
#                   AV-Stempel (24 Zeichen, schwarz / weiss) als Bild-Elemente in Zeichnung und DWG
#           v7.4.5: fremde Formate - 3DS, OBJ, SketchUp (SKP), ArchiCAD-Objekte (GSM) als Koerper mit
#                   Einheitenwahl; CAD4U / CAMOD (RLF, BLK, SNP, LSY) als Zeichnung; Bilder und PDF als
#                   Zeichnung (jede Seite ein Blatt), Bild / PDF einfuegen; alle uebrigen Dateien im
#                   Datei-Betrachter (Text aenderbar); Programme (EXE ...) werden nie geoeffnet
#           v7.4.6: Strg + Tab gedrueckt halten + Mausrad = ganze Oberflaeche groesser / kleiner (70 - 200 %)
#           v7.5.0: Zeichnung wie Inventor - Basis-, Ketten-, Koordinatenmass, Bogenlaenge, Fase, Bohrungs- und
#           Gewindebeschriftung, Toleranzen und Passungen (ISO 286), Massstil, Anordnen, Mittelpunktmarkierung,
#           Symmetrielinie, Lochkreis, automatische Mittellinien, Positionsnummern (Formen, geteilt, gestapelt,
#           neu nummerieren, ausrichten), Bezugsstelle, Kennzeichnung, Schweissraupe, Nahtende, Symbole,
#           allgemeine Tabelle, Skizze mit Abhaengigkeiten auf dem Blatt, Schnittansicht aus Schnittlinie,
#           Hilfsansicht; Projekt im Schriftfeld
#           v7.5.1: Produktkey_eintragen erzeugt zusaetzlich ein Setup mit Produkt-Key und traegt den Key
#           in die vorhandene Installation ein
#           v7.5.2: Produktkey_eintragen auch als EXE (ohne Python, ohne PATH); das Setup im Lieferordner
#           bekommt den Produkt-Key selbst - wie bei den anderen Programmen
#           v7.6.0: PDF-Zeichnungen als Zeichnung in Einzelelementen (Linien, Kreise, Boegen, Flaechen, Texte),
#           aenderbar und messbar mit dem Massstab aus dem Schriftfeld; als Skizze in wahrer Groesse; als Bild
# Start   : python PA_CAD_v7.6.0.py
# ==========================================================================
import os
import re
import sys
import io
import json
import copy
import math
import tempfile
import threading
import traceback

if "--dienst" in sys.argv:            # v5.1.0: kernel service for PA Rechnung - no window, no Qt
    import pacad_dienst
    pacad_dienst.main()
    sys.exit(0)

os.environ.setdefault("QT_API", "pyside6")

# v7.3.3: the import hook of PySide6 (shiboken "feature") reads the source of every module imported later and
# stops the start with "ValueError: wrapper loop when unwrapping <module 'casadi'>" on some installations.
# So: load casadi before PySide6, and let inspect.getsource answer "no source" instead of raising ValueError.
try:                                       # v7.4.5: libraries shipped beside the program (PDF reader)
    import os as _os0, sys as _sys0
    _pl = _os0.path.join(_os0.path.dirname(_os0.path.abspath(__file__)), "pylib")
    if _os0.path.isdir(_pl) and _pl not in _sys0.path:
        _sys0.path.append(_pl)
except Exception:
    pass
try:
    import inspect as _inspect
    if not getattr(_inspect.getsource, "_pacad", False):
        _getsource = _inspect.getsource

        def _safe_getsource(obj, _f=_getsource):
            try:
                return _f(obj)
            except ValueError as e:
                raise OSError(str(e))
        _safe_getsource._pacad = True
        _inspect.getsource = _safe_getsource
except Exception:
    pass
try:
    import casadi  # noqa: F401
except Exception:
    pass

from PySide6.QtCore import Qt, QSize, QSettings, QObject, Signal, QUrl, QRectF
from PySide6.QtGui import (QAction, QKeySequence, QColor, QBrush, QFont, QPalette,
                           QDesktopServices, QPainter, QPixmap, QIcon, QPen, QPolygonF, QCursor, QPainterPath)
from PySide6.QtCore import QPointF, QPoint, QTimer
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QDockWidget, QTreeWidget, QTreeWidgetItem,
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QDialog, QFormLayout,
    QLineEdit, QComboBox, QCheckBox, QLabel, QDialogButtonBox, QMessageBox,
    QFileDialog, QTableWidget, QTableWidgetItem, QHeaderView, QTextBrowser,
    QGroupBox, QToolBar, QMenu, QToolTip, QDoubleSpinBox, QSpinBox, QStatusBar, QTabWidget,
    QToolButton, QFrame, QInputDialog, QProgressDialog, QColorDialog, QGridLayout)


# ---- start picture: shown at once, while the geometry kernel is still loading (v5.4.0)
_SPLASH = None


def start_pixmap():
    """the first picture at program start (v7.0.1: with Pfeiffer Audio)"""
    pm = QPixmap(480, 230)
    pm.fill(QColor("#1b202b"))
    qp = QPainter(pm)
    qp.setRenderHint(QPainter.Antialiasing)
    qp.fillRect(0, 0, 480, 6, QColor("#0a84ff"))
    f0 = QFont("Segoe UI", 15)
    f0.setBold(True)
    f0.setLetterSpacing(QFont.AbsoluteSpacing, 1.5)
    qp.setFont(f0)
    qp.setPen(QColor("#0a84ff"))
    qp.drawText(30, 50, "Pfeiffer Audio")
    qp.setPen(QColor("#2c3444"))
    qp.drawLine(30, 64, 450, 64)
    f = QFont("Segoe UI", 28)
    f.setBold(True)
    qp.setFont(f)
    qp.setPen(QColor("#ffffff"))
    qp.drawText(28, 118, "PA CAD")
    f2 = QFont("Segoe UI", 10)
    qp.setFont(f2)
    qp.setPen(QColor("#9aa4b5"))
    qp.drawText(30, 146, "3D-Konstruktion, Zeichnung, Physik, Analyse")
    qp.setPen(QColor("#6cb6ff"))
    qp.drawText(30, 176, "wird gestartet ...")
    qp.setPen(QColor("#5b6578"))
    qp.setFont(QFont("Segoe UI", 8))
    qp.drawText(30, 200, "\u00a9 2026 T. Pfeiffer \u00b7 Alle Rechte vorbehalten")
    qp.setPen(QColor("#ff9f0a"))
    qp.drawText(30, 216, "Lizenzpflichtige Software \u00b7 Nutzung nur mit Lizenz von T. Pfeiffer")
    qp.setFont(f2)
    qp.setPen(QColor("#5b6578"))
    qp.drawText(QRectF(300, 184, 150, 20), Qt.AlignRight | Qt.AlignVCenter, "Version %s" % (globals().get("VERSION") or (re.findall(r"v(\d+\.\d+\.\d+)", os.path.basename(__file__)) or [""])[0]))
    qp.end()
    return pm


def _start_picture():
    global _SPLASH
    prog = os.path.basename(sys.argv[0] if sys.argv else "").lower()
    started = (os.environ.get("PA_CAD_STARTER_PFAD") or prog.startswith("pa_cad_start") or prog.startswith("pa_cad_v")
               or (getattr(sys, "frozen", False) and prog.startswith("pa_cad")))
    if not started or QApplication.instance() is not None or os.environ.get("PA_CAD_AUTOQUIT"):
        return
    try:
        from PySide6.QtWidgets import QSplashScreen
        app = QApplication(sys.argv)
        pm = start_pixmap()
        _SPLASH = QSplashScreen(pm, Qt.WindowStaysOnTopHint)
        _SPLASH.show()
        app.processEvents()
    except Exception:
        _SPLASH = None


_start_picture()

import vtkmodules.qt
vtkmodules.qt.PyQtImpl = "PySide6"
from vtkmodules.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401
from vtkmodules.vtkRenderingCore import vtkRenderer, vtkActor, vtkPolyDataMapper, vtkCellPicker
from vtkmodules.vtkCommonCore import vtkPoints, vtkIntArray, vtkUnsignedCharArray
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray, vtkPolyLine, vtkTriangle
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkRenderingAnnotation import vtkAxesActor, vtkAnnotatedCubeActor
from vtkmodules.vtkRenderingCore import vtkActor2D, vtkPolyDataMapper2D, vtkCoordinate
from vtkmodules.vtkInteractionWidgets import vtkOrientationMarkerWidget
from vtkmodules.vtkFiltersSources import vtkSphereSource, vtkCubeSource
from vtkmodules.vtkInteractionStyle import vtkInteractorStyleTrackballCamera

# matplotlib is loaded only when the beam calculator opens (saves start time)

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection

import pacad_model as M
import pacad_sketch as SKM
import pacad_sketch_ui as SKU
import pacad_drawing as DR
import pacad_drawing_ui as DRU
import pacad_io as IO
import pacad_schematic as SCHEM
import pacad_link as LK
import pacad_bom as BOM
import pacad_asm as ASM


def _model_info(path):
    """model file for a drawing view -> body, name, material, mass (v7.1.0)"""
    return ASM.AsmDoc().part(path)


_PLAN_DOCS = {}


def _plan_doc(path):
    """ezdxf document of a DWG / DXF / PA CAD plan for a drawing view (v7.2.0; kept for the session)"""
    key = (path, os.path.getmtime(path))
    if key not in _PLAN_DOCS:
        if len(_PLAN_DOCS) > 3:
            _PLAN_DOCS.clear()
        _PLAN_DOCS[key] = IO.load_plan(path)[0] if path.lower().endswith(IO.PLAN_EXT) else IO.read_plan(path)["doc"]
    return _PLAN_DOCS[key]


DR.PLAN_LOADER = _plan_doc
DR.MODEL_LOADER = lambda path: _model_info(path)["shape"]
DRU.MODEL_INFO = lambda path: {k: (None if k in ("material", "mass") and "angenommen" in str(_model_info(path).get("material"))
                                   else _model_info(path).get(k)) for k in ("name", "material", "mass")}
import pacad_asm_ui as ASMU
import pacad_inventor as INV
import pacad_project as PJ
import pacad_measure as MEAS
PRJ = PJ.PRJ
import pacad_profiles as PROF
import pacad_update as UPD
import pacad_lizenz as LIZ
import pacad_key as KEY
import pacad_ipt as IPT
import numpy as _np
import pacad_fast as FAST
FAST.install()
import pacad_sheet as SH

APP = "PA SchemaCAD"
DOCK_NAMES = {"browser": "Modellbrowser", "project": "Projekt", "params": "Parameter / Bauteil",
              "phys": "Physik (iProperties)", "bom": "Stückliste"}
STATE_VER = 41          # bump = old window layouts are not restored
VERSION = "7.6.0"
HANDBUCH = "PA_CAD_v%s_Handbuch.pdf" % VERSION

GROUPS = [
    ("Skizze / 3D", ["Extrusion", "Drehung", "Sweeping", "Erhebung"]),
    ("Gestell-Generator", ["Gestell"]),
    ("Blech", ["Blechteil"]),
    ("Grundkoerper", ["Quader", "Zylinder", "Skizze extrudieren", "Drehteil (Rotation)"]),
    ("Profile (Metallbau)", ["Rundrohr", "Vierkantrohr", "Winkelprofil L", "U-Profil",
                             "I-Profil", "T-Profil", "Flachstahl", "Rundstahl", "Vierkantstahl"]),
    ("Bearbeitung", ["Bohrung", "Langloch", "Rundung", "Fase", "Wandung", "Muster", "Spiegeln"]),
]

LABELS = {
    "Laenge": "Länge", "Hoehe": "Höhe", "Wandstaerke": "Wandstärke",
    "Aussendurchmesser": "Außendurchmesser", "Aussenradius": "Außenradius",
    "Gesamtlaenge": "Gesamtlänge", "noetig": "nötig", "Grundkoerper": "Grundkörper",
    "Traeger": "Träger", "traeger": "träger", "Flaeche": "Fläche", "loesbar": "lösbar",
    "widerspruechliche": "widersprüchliche", "Abhaengigkeiten": "Abhängigkeiten",
    "Koerper": "Körper", "fuer": "für", "muessen": "müssen", "ungueltig": "ungültig",
    "enthaelt": "enthält", "moeglich": "möglich", "Flaechen": "Flächen", "Gewaehlte": "Gewählte",
    "gewaehlt": "gewählt", "gross": "groß", "Kantenlaenge": "Kantenlänge",
    "Uebergaenge": "Übergänge", "Blechstaerke": "Blechstärke", "Aussenkontur": "Außenkontur", "Hoehe": "Höhe", "Boegen": "Bögen", "Pfadanfang": "Pfadanfang", "pruefen": "prüfen",
    "Umlaufrichtung": "Umlaufrichtung",
}


def ui(text):
    for a, b in LABELS.items():
        text = text.replace(a, b)
    return text


def num(v, nd=2):
    return ("{:,.%df}" % nd).format(v).replace(",", "X").replace(".", ",").replace("X", ".")


def app_dir():
    """Folder of this program file - built-in folder of the EXE or the folder of an installed update."""
    return os.path.dirname(os.path.abspath(__file__))


def dark_theme(app):
    app.setStyle("Fusion")
    p = QPalette()
    bg, base, alt, txt = QColor("#232a38"), QColor("#1b202b"), QColor("#2a3242"), QColor("#e8ecf3")
    p.setColor(QPalette.Window, bg)
    p.setColor(QPalette.WindowText, txt)
    p.setColor(QPalette.Base, base)
    p.setColor(QPalette.AlternateBase, alt)
    p.setColor(QPalette.ToolTipBase, QColor("#3c4860"))
    p.setColor(QPalette.ToolTipText, txt)
    p.setColor(QPalette.Text, txt)
    p.setColor(QPalette.Button, QColor("#323b4d"))
    p.setColor(QPalette.ButtonText, txt)
    p.setColor(QPalette.BrightText, QColor("#ff453a"))
    p.setColor(QPalette.Link, QColor("#0a84ff"))
    p.setColor(QPalette.Highlight, QColor("#0a84ff"))
    p.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    p.setColor(QPalette.PlaceholderText, QColor("#8e96a6"))
    for role in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        p.setColor(QPalette.Disabled, role, QColor("#6e7686"))
    app.setPalette(p)
    app.setStyleSheet("""
        QToolTip { color:#e8ecf3; background:#3c4860; border:1px solid #0a84ff; }
        QDockWidget::title { background:#3c4860; padding:5px; }
        QGroupBox { border:1px solid #46506a; border-radius:6px; margin-top:10px; padding-top:6px; }
        QGroupBox::title { subcontrol-origin: margin; left:8px; padding:0 4px; color:#c7ccd6; }
        QToolBar { spacing:4px; border:0; }
        QToolBar QToolButton { padding:5px 8px; border-radius:5px; }
        QToolBar QToolButton:checked { background:#0a84ff; color:white; }
        QToolBar QToolButton:hover { background:#46506a; }
        QPushButton { padding:5px 10px; border-radius:5px; border:1px solid #46506a; background:#323b4d; }
        QPushButton:hover { background:#46506a; }
        QHeaderView::section { background:#3c4860; color:#e8ecf3; padding:4px; border:0; }
        QMenu::item:selected { background:#0a84ff; }
        QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox { padding:3px; border:1px solid #46506a; border-radius:4px; background:#1b202b; }
    """)


# --------------------------------------------------------------------------
# Icons (painted) and ribbon
# --------------------------------------------------------------------------
def make_icon(name, size=34):
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    qp = QPainter(pm)
    qp.setRenderHint(QPainter.Antialiasing)
    fg, blue, org, grn = QColor(INV.T["icon_fg"]), QColor("#0a84ff"), QColor("#ff9f0a"), QColor("#30d158")
    pen = lambda c=fg, w=2.0: qp.setPen(QPen(c, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    P = lambda *xy: QPolygonF([QPointF(xy[i] * size / 32.0, xy[i + 1] * size / 32.0) for i in range(0, len(xy), 2)])
    k = size / 32.0
    R = lambda x, y, w, h: QRectF(x * k, y * k, w * k, h * k)
    qp.setBrush(Qt.NoBrush)
    pen()
    iso = lambda c=fg: (pen(c), qp.drawPolygon(P(16, 5, 27, 10, 27, 22, 16, 27, 5, 22, 5, 10)),
                        qp.drawPolyline(P(5, 10, 16, 15, 27, 10)), qp.drawLine(P(16, 15)[0], P(16, 27)[0]))
    if name in ("sk_xy", "sk_xz", "sk_yz", "sk_face", "sk_edit"):
        pen(blue)
        qp.drawPolygon(P(4, 22, 18, 27, 28, 14, 14, 9))
        pen(fg, 2.2)
        if name == "sk_edit":
            qp.drawLine(P(9, 24)[0], P(23, 8)[0])
            qp.drawPolygon(P(23, 8, 26, 5, 28, 7, 25, 10))
        else:
            qp.drawPolyline(P(10, 20, 17, 22, 22, 15))
            pen(org)
            qp.setFont(QFont("Arial", int(7 * k), QFont.Bold))
            qp.drawText(R(16, 0, 16, 11), Qt.AlignCenter, {"sk_xy": "XY", "sk_xz": "XZ", "sk_yz": "YZ", "sk_face": "Fl"}[name])
    elif name == "extrude":
        pen(blue)
        qp.drawPolygon(P(5, 24, 16, 28, 27, 24, 16, 20))
        pen()
        qp.drawPolygon(P(5, 12, 16, 16, 27, 12, 16, 8))
        for x, y in ((5, 12), (16, 16), (27, 12)):
            qp.drawLine(P(x, y)[0], P(x, y + 12)[0])
        pen(org)
        qp.drawLine(P(16, 12)[0], P(16, 2)[0])
        qp.drawPolyline(P(13, 5, 16, 2, 19, 5))
    elif name == "revolve":
        pen(org, 1.4)
        qp.drawLine(P(16, 2)[0], P(16, 30)[0])
        pen()
        qp.drawEllipse(R(5, 6, 22, 7))
        qp.drawArc(R(5, 19, 22, 7), 180 * 16, 180 * 16)
        qp.drawLine(P(5, 9.5)[0], P(5, 22.5)[0])
        qp.drawLine(P(27, 9.5)[0], P(27, 22.5)[0])
    elif name == "box":
        iso()
    elif name == "cyl":
        qp.drawEllipse(R(7, 4, 18, 8))
        qp.drawArc(R(7, 20, 18, 8), 180 * 16, 180 * 16)
        qp.drawLine(P(7, 8)[0], P(7, 24)[0])
        qp.drawLine(P(25, 8)[0], P(25, 24)[0])
    elif name == "p_rund":
        qp.drawEllipse(R(5, 5, 22, 22))
        qp.drawEllipse(R(9, 9, 14, 14))
    elif name == "p_vk":
        qp.drawRoundedRect(R(5, 5, 22, 22), 4 * k, 4 * k)
        qp.drawRoundedRect(R(9, 9, 14, 14), 2 * k, 2 * k)
    elif name == "p_l":
        qp.drawPolygon(P(6, 5, 11, 5, 11, 22, 27, 22, 27, 27, 6, 27))
    elif name == "p_u":
        qp.drawPolygon(P(6, 5, 11, 5, 11, 22, 21, 22, 21, 5, 26, 5, 26, 27, 6, 27))
    elif name == "p_i":
        qp.drawPolygon(P(6, 5, 26, 5, 26, 9, 18, 9, 18, 23, 26, 23, 26, 27, 6, 27, 6, 23, 14, 23, 14, 9, 6, 9))
    elif name == "p_fl":
        qp.drawRect(R(4, 12, 24, 8))
    elif name == "p_t":
        qp.drawPolygon(P(5, 6, 27, 6, 27, 11, 18.5, 11, 18.5, 27, 13.5, 27, 13.5, 11, 5, 11))
    elif name == "p_rd":
        qp.setBrush(QColor("#8e96a6"))
        qp.drawEllipse(R(6, 6, 20, 20))
    elif name == "p_4k":
        qp.setBrush(QColor("#8e96a6"))
        qp.drawRect(R(7, 7, 18, 18))
    elif name in ("hole", "hole_face"):
        iso(QColor("#8e96a6"))
        pen(org, 2.2)
        qp.drawEllipse(R(11, 7, 10, 6))
        if name == "hole_face":
            pen(grn)
            qp.drawLine(P(24, 2)[0], P(18, 9)[0])
    elif name == "slot":
        iso(QColor("#8e96a6"))
        pen(org, 2.2)
        qp.drawRoundedRect(R(9, 8, 14, 5), 2.5 * k, 2.5 * k)
    elif name == "fillet":
        qp.drawPolyline(P(5, 27, 5, 16))
        qp.drawPolyline(P(16, 5, 27, 5))
        pen(org, 2.6)
        qp.drawArc(R(5, 5, 22, 22), 90 * 16, 90 * 16)
    elif name == "chamfer":
        qp.drawPolyline(P(5, 27, 5, 16))
        qp.drawPolyline(P(16, 5, 27, 5))
        pen(org, 2.6)
        qp.drawLine(P(5, 16)[0], P(16, 5)[0])
    elif name == "shell":
        qp.drawPolygon(P(5, 8, 27, 8, 27, 27, 5, 27))
        pen(org)
        qp.drawPolyline(P(9, 8, 9, 23, 23, 23, 23, 8))
    elif name == "pattern":
        for x in (4, 13, 22):
            for y in (8, 18):
                pen(org if (x, y) == (4, 8) else fg)
                qp.drawRect(R(x, y, 6, 6))
    elif name == "workplane":
        pen(org, 1.8)
        qp.drawPolygon(P(3, 21, 15, 27, 29, 15, 17, 9))
        pen(blue, 1.4)
        qp.drawPolygon(P(3, 13, 15, 19, 29, 7, 17, 1))
        pen(fg, 1.2)
        qp.drawLine(P(16, 14)[0], P(16, 23)[0])
    elif name == "color":
        for i, c in enumerate((QColor(255, 69, 58), QColor(255, 159, 10), QColor(48, 209, 88), QColor(10, 132, 255))):
            qp.setPen(QPen(c.darker(130), 1.0))
            qp.setBrush(c)
            qp.drawRect(R(4 + (i % 2) * 13, 4 + (i // 2) * 13, 11, 11))
        qp.setBrush(Qt.NoBrush)
        pen()
    elif name == "mirror":
        pen(org, 1.4)
        qp.drawLine(P(16, 3)[0], P(16, 29)[0])
        pen()
        qp.drawPolygon(P(12, 8, 12, 24, 4, 24))
        pen(blue)
        qp.drawPolygon(P(20, 8, 20, 24, 28, 24))
    elif name == "drawing":
        qp.drawRect(R(4, 6, 24, 20))
        pen(blue, 1.6)
        qp.drawRect(R(7, 9, 7, 6))
        qp.drawRect(R(17, 9, 5, 6))
        pen(fg, 1.2)
        qp.drawRect(R(18, 20, 10, 6))
    elif name == "beam":
        pen(fg, 2.6)
        qp.drawLine(P(4, 14)[0], P(28, 14)[0])
        pen(fg, 1.6)
        qp.drawPolygon(P(4, 14, 1, 20, 7, 20))
        qp.drawPolygon(P(28, 14, 25, 20, 31, 20))
        pen(org)
        qp.drawLine(P(16, 3)[0], P(16, 12)[0])
        qp.drawPolyline(P(13, 9, 16, 12, 19, 9))
        pen(blue, 1.6)
        qp.drawArc(R(4, 2, 24, 26), 200 * 16, 140 * 16)
    elif name == "pa":
        qp.drawRect(R(7, 4, 18, 24))
        pen(grn)
        qp.setFont(QFont("Arial", int(11 * k), QFont.Bold))
        qp.drawText(R(7, 4, 18, 24), Qt.AlignCenter, "\u20ac")
    elif name == "phone":
        qp.drawRoundedRect(R(9, 3, 14, 26), 3 * k, 3 * k)
        pen(blue)
        qp.drawLine(P(14, 25)[0], P(18, 25)[0])
    elif name in ("asm", "asm_add"):
        pen(blue)
        qp.drawRect(R(4, 14, 13, 13))
        pen(org)
        qp.drawRect(R(15, 5, 13, 13))
        if name == "asm_add":
            pen(grn, 2.4)
            qp.drawLine(P(22, 22)[0], P(22, 30)[0])
            qp.drawLine(P(18, 26)[0], P(26, 26)[0])
    elif name == "new":
        qp.drawPolygon(P(8, 4, 19, 4, 25, 10, 25, 28, 8, 28))
        qp.drawPolyline(P(19, 4, 19, 10, 25, 10))
    elif name == "open":
        qp.drawPolygon(P(3, 9, 12, 9, 14, 12, 26, 12, 26, 26, 3, 26))
        pen(org)
        qp.drawPolyline(P(3, 26, 8, 16, 30, 16, 26, 26))
    elif name == "project":
        qp.drawPolygon(P(3, 8, 12, 8, 14, 11, 29, 11, 29, 27, 3, 27))
        pen(blue)
        qp.drawRect(R(8, 15, 7, 8))
        pen(org)
        qp.drawRect(R(18, 15, 7, 8))
    elif name == "save":
        qp.drawPolygon(P(5, 5, 23, 5, 27, 9, 27, 27, 5, 27))
        qp.drawRect(R(10, 5, 10, 7))
        pen(blue)
        qp.drawRect(R(9, 17, 14, 10))
    elif name in ("import", "export"):
        qp.drawPolyline(P(5, 18, 5, 27, 27, 27, 27, 18))
        pen(grn if name == "import" else org)
        qp.drawLine(P(16, 4)[0], P(16, 21)[0])
        if name == "import":
            qp.drawPolyline(P(11, 16, 16, 21, 21, 16))
        else:
            qp.drawPolyline(P(11, 9, 16, 4, 21, 9))
    elif name == "convert":
        pen(blue)
        qp.drawArc(R(5, 5, 22, 22), 30 * 16, 150 * 16)
        qp.drawPolyline(P(22, 4, 26, 10, 19, 11))
        pen(org)
        qp.drawArc(R(5, 5, 22, 22), 210 * 16, 150 * 16)
        qp.drawPolyline(P(10, 28, 6, 22, 13, 21))
    elif name in ("undo", "redo"):
        if name == "redo":
            qp.translate(size, 0)
            qp.scale(-1, 1)
        qp.drawArc(R(7, 9, 18, 16), -60 * 16, 240 * 16)
        qp.drawPolyline(P(3, 12, 8, 17, 13, 11))
    elif name.startswith("v_"):
        iso(QColor("#8e96a6"))
        qp.setPen(Qt.NoPen)
        qp.setBrush(blue)
        poly = {"v_front": (5, 10, 16, 15, 16, 27, 5, 22), "v_top": (16, 5, 27, 10, 16, 15, 5, 10),
                "v_left": (5, 10, 16, 15, 16, 27, 5, 22), "v_right": (16, 15, 27, 10, 27, 22, 16, 27)}.get(name)
        if poly:
            qp.drawPolygon(P(*poly))
        elif name == "v_fit":
            pen(org)
            qp.setBrush(Qt.NoBrush)
            for a in ((2, 8, 2, 2, 8, 2), (24, 2, 30, 2, 30, 8), (30, 24, 30, 30, 24, 30), (8, 30, 2, 30, 2, 24)):
                qp.drawPolyline(P(*a))
    elif name == "sweep":
        pen(org, 1.6)
        qp.drawPolyline(P(6, 26, 6, 12, 14, 6, 27, 6))
        pen(blue, 2.4)
        qp.drawEllipse(R(2, 21, 8, 8))
        pen()
        qp.drawLine(P(10, 23)[0], P(10, 13)[0])
        qp.drawLine(P(2, 23)[0], P(2, 12)[0])
    elif name == "loft":
        pen(blue)
        qp.drawEllipse(R(9, 3, 14, 6))
        pen()
        qp.drawPolygon(P(4, 22, 28, 22, 28, 29, 4, 29))
        qp.drawLine(P(9, 6)[0], P(4, 22)[0])
        qp.drawLine(P(23, 6)[0], P(28, 22)[0])
    elif name == "frame":
        pen(blue, 2.6)
        qp.drawPolygon(P(5, 5, 27, 5, 27, 27, 5, 27))
        pen(org, 1.4)
        qp.drawLine(P(5, 5)[0], P(9, 9)[0])
        qp.drawLine(P(27, 5)[0], P(23, 9)[0])
        qp.drawLine(P(27, 27)[0], P(23, 23)[0])
        qp.drawLine(P(5, 27)[0], P(9, 23)[0])
    elif name == "sheet":
        pen(blue, 2.2)
        qp.drawPolyline(P(4, 8, 4, 24, 28, 24, 28, 8))
        pen(org, 1.4)
        qp.drawLine(P(4, 24)[0], P(9, 19)[0])
        qp.drawLine(P(28, 24)[0], P(23, 19)[0])
    elif name == "flat":
        pen(blue)
        qp.drawPolygon(P(10, 4, 22, 4, 22, 10, 28, 10, 28, 22, 22, 22, 22, 28, 10, 28, 10, 22, 4, 22, 4, 10, 10, 10))
        pen(org, 1.2)
        for a, b in (((10, 10), (22, 10)), ((10, 22), (22, 22)), ((10, 10), (10, 22)), ((22, 10), (22, 22))):
            qp.drawLine(P(*a)[0], P(*b)[0])
    elif name == "measure":
        pen(blue)
        qp.drawLine(P(4, 24)[0], P(28, 24)[0])
        for x in (4, 28):
            qp.drawLine(P(x, 19)[0], P(x, 29)[0])
        qp.drawPolyline(P(8, 21, 4, 24, 8, 27))
        qp.drawPolyline(P(24, 21, 28, 24, 24, 27))
        pen(org)
        qp.drawPolygon(P(6, 6, 26, 6, 26, 14, 6, 14))
        for x in (10, 14, 18, 22):
            qp.drawLine(P(x, 6)[0], P(x, 10)[0])
    elif name == "home":
        pen(blue, 2.4)
        qp.drawPolyline(P(4, 16, 16, 5, 28, 16))
        pen()
        qp.drawPolygon(P(8, 14, 24, 14, 24, 27, 8, 27))
        pen(org)
        qp.drawRect(R(14, 19, 5, 8))
    elif name in ("prev", "next"):
        pen(blue, 2.6)
        if name == "prev":
            qp.drawPolyline(P(14, 8, 6, 16, 14, 24))
            qp.drawLine(P(6, 16)[0], P(26, 16)[0])
        else:
            qp.drawPolyline(P(18, 8, 26, 16, 18, 24))
            qp.drawLine(P(6, 16)[0], P(26, 16)[0])
    elif name == "options":
        pen()
        qp.drawEllipse(R(10, 10, 12, 12))
        for i in range(8):
            a = i * math.pi / 4
            qp.drawLine(QPointF((16 + 8 * math.cos(a)) * k, (16 + 8 * math.sin(a)) * k),
                        QPointF((16 + 13 * math.cos(a)) * k, (16 + 13 * math.sin(a)) * k))
        pen(blue)
        qp.drawEllipse(R(14, 14, 4, 4))
    elif name == "keys":
        pen()
        qp.drawRoundedRect(R(3, 9, 26, 16), 2 * k, 2 * k)
        pen(blue, 1.6)
        for row, y in enumerate((13, 17)):
            for x in range(6, 27, 4):
                qp.drawRect(R(x, y, 2.5, 2.5))
        qp.drawLine(P(10, 22)[0], P(22, 22)[0])
    elif name in ("rpat", "cpat"):
        pen(blue)
        if name == "rpat":
            for x in (5, 14, 23):
                for y in (5, 14, 23):
                    qp.drawRect(R(x, y, 5, 5))
        else:
            for i in range(6):
                a = i * math.pi / 3
                qp.drawEllipse(R(14 + 10 * math.cos(a), 14 + 10 * math.sin(a), 5, 5))
            pen(org)
            qp.drawEllipse(R(14.5, 14.5, 3, 3))
    elif name == "pushpull":
        iso()
        pen(org, 2.4)
        qp.drawLine(P(16, 14)[0], P(16, 1)[0])
        qp.drawPolyline(P(12, 5, 16, 1, 20, 5))
    elif name == "help":
        pen(blue, 2.2)
        qp.drawEllipse(R(4, 4, 24, 24))
        qp.setFont(QFont("Arial", int(14 * k), QFont.Bold))
        qp.drawText(R(4, 4, 24, 24), Qt.AlignCenter, "?")
    elif name == "example":
        iso(blue)
    else:
        qp.drawEllipse(R(8, 8, 16, 16))
    qp.end()
    return QIcon(pm)


class Ribbon(QTabWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDocumentMode(True)
        self.setFixedHeight(round(128 * INV.ui_scale()))
        self.buttons = {}
        INV.ON_SCALE.append(self.rescale)               # v7.4.6: grows with the interface (Strg + Tab + Mausrad)
        self._qss()

    def _qss(self):
        sc = INV.ui_scale()
        self.setStyleSheet("""
            QTabWidget::pane { border:0; border-top:1px solid %(border)s; background:%(ribbon_bg)s; }
            QTabBar::tab { padding:5px 14px; background:%(ribbon_tab)s; color:%(muted)s; border:0; }
            QTabBar::tab:selected { background:%(ribbon_bg)s; color:%(ribbon_txt)s; border-top:2px solid #0a84ff; }
            QToolButton { border:1px solid transparent; border-radius:3px; padding:2px 3px; color:%(ribbon_txt)s; }
            QToolButton:hover { background:%(rb_hover)s; border:1px solid %(rb_hover_b)s; }
            QToolButton:pressed { background:#0a84ff; color:white; }
            QLabel#rgrp { color:%(muted)s; font-size:%(gpt).1fpt; }
        """ % dict(INV.T, gpt=8 * sc))

    def rescale(self, sc):
        try:
            self.setFixedHeight(round(128 * sc))
            self._qss()
            for b in self.buttons.values():
                fm = b.fontMetrics()
                b.setMinimumWidth(max(round(62 * sc), max(fm.horizontalAdvance(t) for t in b.text().split("\n")) + round(16 * sc)))
            self._fit_height(sc)
            QTimer.singleShot(80, lambda: self._fit_height(sc))     # once more after the new font has reached every button
        except RuntimeError:
            pass

    def _fit_height(self, sc):
        try:
            for i in range(self.count()):
                lay_ = self.widget(i).layout()
                if lay_ is not None:
                    lay_.invalidate()
            need = max((self.widget(i).sizeHint().height() for i in range(self.count())), default=0) + self.tabBar().sizeHint().height() + 4
            self.setFixedHeight(max(round(128 * sc), need))
            self.updateGeometry()
            if self.parentWidget() is not None:
                self.parentWidget().updateGeometry()
                self.parentWidget().adjustSize()
            lw = self.window().layout()
            if lw is not None:
                lw.invalidate()
                lw.activate()
        except RuntimeError:
            pass

    def add_tab(self, title, groups):
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setContentsMargins(6, 2, 6, 0)
        lay.setSpacing(2)
        for gi, (gname, items) in enumerate(groups):
            if gi:
                ln = QFrame()
                ln.setFrameShape(QFrame.VLine)
                ln.setStyleSheet("color:%s" % INV.T["border"])
                lay.addWidget(ln)
            box = QVBoxLayout()
            box.setSpacing(0)
            row = QHBoxLayout()
            row.setSpacing(1)
            for key, text, icon, tip, fn in items:
                b = QToolButton()
                b.setObjectName("rb_" + key)
                b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
                b.setIcon(make_icon(icon))
                b.setIconSize(QSize(32, 32))
                b.setText(text)
                b.setToolTip(tip)
                b.setMinimumWidth(max(62, max(b.fontMetrics().horizontalAdvance(t) for t in text.split("\n")) + 16))
                b.clicked.connect(fn)
                row.addWidget(b)
                self.buttons[key] = b
            box.addLayout(row)
            lab = QLabel(gname)
            lab.setObjectName("rgrp")
            lab.setAlignment(Qt.AlignCenter)
            box.addWidget(lab)
            lay.addLayout(box)
        lay.addStretch(1)
        self.addTab(page, title)


# --------------------------------------------------------------------------
# 3D viewer with face picking
# --------------------------------------------------------------------------
class InventorStyle(vtkInteractorStyleTrackballCamera):
    """Mouse: left click = select, left drag = orbit (Ctrl+left drag = pan), middle = pan,
    Shift+middle = orbit, wheel = zoom (to cursor), F2/F3/F4 held + left = pan / zoom / orbit."""

    def __init__(self, viewer):
        super().__init__()
        self.viewer = viewer
        self.state_ = None
        for ev, fn in (("LeftButtonPressEvent", self._ldown), ("LeftButtonReleaseEvent", self._up),
                       ("MiddleButtonPressEvent", self._mdown), ("MiddleButtonReleaseEvent", self._up),
                       ("RightButtonPressEvent", self._noop), ("RightButtonReleaseEvent", self._noop),
                       ("MouseWheelForwardEvent", self._wf), ("MouseWheelBackwardEvent", self._wb),
                       ("CharEvent", self._noop), ("KeyPressEvent", self._noop), ("KeyReleaseEvent", self._noop),
                       ("MouseMoveEvent", self._move)):
            self.AddObserver(ev, fn)

    def _noop(self, *_a):
        pass

    def _start(self, what):
        x, y = self.GetInteractor().GetEventPosition()
        self.FindPokedRenderer(x, y)
        self.state_ = what
        if what == "orbit":
            # own orbit around the middle of the model (like before, independent of zoom-to-cursor)
            self.last_ = (x, y)
            self.pivot_ = self.viewer.orbit_pivot()
            return
        {"pan": self.StartPan, "zoom": self.StartDolly}[what]()

    def _ldown(self, *_a):
        v = self.viewer
        if v.drag_cb and not v.hold and not v.pick_cb and not v.edge_cb and not v.any_cb:
            # assembly: press on a component = drag it (Inventor free move / Shift = free rotate)
            iren = self.GetInteractor()
            x, y = iren.GetEventPosition()
            if v.drag_cb("start", x, y, bool(iren.GetShiftKey())):
                self.state_ = "drag"
                return
        if self.viewer.hold:
            self._start(self.viewer.hold)
        elif INV.nav_opt("left_orbit", True):
            # like before: left drag = free orbit, a short click (no movement) still selects
            iren = self.GetInteractor()
            if iren.GetControlKey():
                self._start("pan")
            else:
                self._start("orbit")

    def _mdown(self, *_a):
        self._start("orbit" if self.GetInteractor().GetShiftKey() else "pan")

    def _up(self, *_a):
        if self.state_ == "drag":
            x, y = self.GetInteractor().GetEventPosition()
            self.state_ = None
            self.viewer.drag_cb("end", x, y, False)
            return
        if self.state_:
            if self.state_ != "orbit":
                {"pan": self.EndPan, "zoom": self.EndDolly}[self.state_]()
            self.state_ = None
            self.viewer.push_hist()

    def _move(self, *_a):
        if self.state_ == "drag":
            x, y = self.GetInteractor().GetEventPosition()
            self.viewer.drag_cb("move", x, y, False)
            return
        if self.state_ == "orbit":
            x, y = self.GetInteractor().GetEventPosition()
            dx, dy = x - self.last_[0], y - self.last_[1]
            self.last_ = (x, y)
            if dx or dy:
                self.viewer.orbit(dx, dy, self.pivot_)
            return
        self.OnMouseMove()

    def _wf(self, *_a):
        self.viewer.wheel_zoom(+1)

    def _wb(self, *_a):
        self.viewer.wheel_zoom(-1)


class Viewer3D(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.vtk = QVTKRenderWindowInteractor(self)
        lay.addWidget(self.vtk)
        self.ren = vtkRenderer()
        self.ren.SetBackground(*INV.T["view_bottom"])
        self.ren.SetBackground2(*INV.T["view_top"])
        self.ren.GradientBackgroundOn()
        rw = self.vtk.GetRenderWindow()
        rw.SetNumberOfLayers(2)
        rw.AddRenderer(self.ren)
        self.iren = rw.GetInteractor()
        self.hold = None                # 'pan' / 'zoom' / 'orbit' while F2 / F3 / F4 is held
        self.style = InventorStyle(self)
        self.iren.SetInteractorStyle(self.style)
        self.vtk.setFocusPolicy(Qt.StrongFocus)
        self.marker = vtkOrientationMarkerWidget()
        self.marker.SetOrientationMarker(vtkAxesActor())
        self.marker.SetInteractor(self.iren)
        self.marker.SetViewport(0.0, 0.0, 0.11, 0.16)
        self.hist, self.hist_i = [], -1
        self._hist_timer = QTimer(self)
        self._hist_timer.setSingleShot(True)
        self._hist_timer.timeout.connect(self.push_hist)
        self.menu_cb = None             # () -> (slots, overflow) for the marking menu
        self.gesture = INV.GestureTracker(self, lambda: self.menu_cb())
        self.cube_on = INV.nav_opt("viewcube", True)
        self._build_cube(rw)

        self.actors = []
        self.mesh_actor = None
        self.face_ids = None
        self.faces = []
        self.show_edges = True
        self.pick_cb = None
        self.edge_cb = None
        self.any_cb = None              # pick face or edge: cb(('f'|'e', index, pos))
        self.drag_cb = None             # assemblies: cb(phase, x, y, shift) -> bool
        self.edge_actor = None
        self.edge_list = []
        self.hl_actor = None
        self._press = None
        self.picker = vtkCellPicker()
        self.picker.SetTolerance(0.0008)
        self.epicker = vtkCellPicker()
        self.epicker.SetTolerance(0.008)
        self.epicker.PickFromListOn()
        self.ren.GetActiveCamera().ParallelProjectionOn()
        if INV.nav_opt("perspective", False):        # v7.4.3: set in the ViewCube menu
            self.ren.GetActiveCamera().ParallelProjectionOff()
        self.vtk.setMouseTracking(True)
        self._first = True
        self.dbl_cb = None
        self.sel_cb = None
        self.sel_actor = None
        self.face_owner = []
        self.edge_owner = []
        self.vtk.installEventFilter(self)
        self.iren.AddObserver("LeftButtonPressEvent", self._on_press, 1.0)
        self.iren.AddObserver("LeftButtonReleaseEvent", self._on_release, 1.0)

    # ---- ViewCube (Inventor) in an overlay renderer
    def _build_cube(self, rw):
        self.cube_ren = vtkRenderer()
        self.cube_ren.SetLayer(1)
        self.cube_ren.InteractiveOff()
        cube = vtkAnnotatedCubeActor()
        cube.SetXPlusFaceText("RECHTS")
        cube.SetXMinusFaceText("LINKS")
        cube.SetYPlusFaceText("HINTEN")
        cube.SetYMinusFaceText("VORNE")
        cube.SetZPlusFaceText("OBEN")
        cube.SetZMinusFaceText("UNTEN")
        cube.SetFaceTextScale(0.14)
        cube.SetZFaceTextRotation(90)
        cube.GetCubeProperty().SetColor(*INV.T["cube"])
        cube.GetCubeProperty().SetAmbient(0.55)
        cube.GetCubeProperty().SetEdgeVisibility(1)
        cube.GetCubeProperty().SetEdgeColor(*INV.T["cube_edge"])
        cube.GetCubeProperty().SetLineWidth(1.2)
        cube.GetTextEdgesProperty().SetColor(0.45, 0.48, 0.53)
        cube.GetTextEdgesProperty().SetLineWidth(1.0)
        for getp in ("GetXPlusFaceProperty", "GetXMinusFaceProperty", "GetYPlusFaceProperty",
                     "GetYMinusFaceProperty", "GetZPlusFaceProperty", "GetZMinusFaceProperty"):
            getattr(cube, getp)().SetColor(*INV.T["cube_txt"])
        self.cube = cube
        self.cube_ren.AddActor(cube)
        # small house = Home view (F6)
        pts = vtkPoints()
        hp = [(0.06, 0.84), (0.13, 0.92), (0.20, 0.84), (0.18, 0.84), (0.18, 0.77), (0.08, 0.77), (0.08, 0.84)]
        for x, y in hp:
            pts.InsertNextPoint(x, y, 0)
        ln = vtkPolyLine()
        ln.GetPointIds().SetNumberOfIds(len(hp) + 1)
        for i in range(len(hp)):
            ln.GetPointIds().SetId(i, i)
        ln.GetPointIds().SetId(len(hp), 0)
        cells = vtkCellArray()
        cells.InsertNextCell(ln)
        pd = vtkPolyData()
        pd.SetPoints(pts)
        pd.SetLines(cells)
        co = vtkCoordinate()
        co.SetCoordinateSystemToNormalizedViewport()
        m2 = vtkPolyDataMapper2D()
        m2.SetInputData(pd)
        m2.SetTransformCoordinate(co)
        house = vtkActor2D()
        house.SetMapper(m2)
        house.GetProperty().SetColor(*INV.T["house"])
        house.GetProperty().SetLineWidth(2.0)
        self.cube_ren.AddActor2D(house)
        self.cpicker = vtkCellPicker()
        self.cpicker.SetTolerance(0.0)
        # v7.4.3: ViewCube like Inventor - roll arrows, triangles to the next face, menu, highlight under the mouse
        self.cube_R = self._cube_load_R()            # columns: where the cube axes X (RECHTS), Y (HINTEN), Z (OBEN) point in the model
        self.cube_home = self._cube_load_home()
        self._cube_hover = None
        self._cube_drag = None
        self._cube_face = False

        def actor2d(polys=(), lines=(), color=(0.75, 0.80, 0.88), width=1.6):
            pts_, pc_, lc_ = vtkPoints(), vtkCellArray(), vtkCellArray()
            n_ = 0
            for poly in polys:
                pc_.InsertNextCell(len(poly))
                for x_, y_ in poly:
                    pts_.InsertNextPoint(x_, y_, 0)
                    pc_.InsertCellPoint(n_)
                    n_ += 1
            for ln_ in lines:
                lc_.InsertNextCell(len(ln_))
                for x_, y_ in ln_:
                    pts_.InsertNextPoint(x_, y_, 0)
                    lc_.InsertCellPoint(n_)
                    n_ += 1
            pd_ = vtkPolyData()
            pd_.SetPoints(pts_)
            pd_.SetPolys(pc_)
            pd_.SetLines(lc_)
            co_ = vtkCoordinate()
            co_.SetCoordinateSystemToNormalizedViewport()
            mp_ = vtkPolyDataMapper2D()
            mp_.SetInputData(pd_)
            mp_.SetTransformCoordinate(co_)
            ac_ = vtkActor2D()
            ac_.SetMapper(mp_)
            ac_.GetProperty().SetColor(*color)
            ac_.GetProperty().SetLineWidth(width)
            self.cube_ren.AddActor2D(ac_)
            return ac_

        def arc(cx, cy, r, a0, a1, n=10):
            return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                    for i in range(n + 1)]
        col = INV.T["house"]
        # four triangles: to the face above, below, left, right
        self.cube_tri = actor2d(polys=[[(0.44, 0.905), (0.56, 0.905), (0.50, 0.975)], [(0.44, 0.095), (0.56, 0.095), (0.50, 0.025)],
                                       [(0.095, 0.44), (0.095, 0.56), (0.025, 0.50)], [(0.905, 0.44), (0.905, 0.56), (0.975, 0.50)]], color=col)
        # two roll arrows top right: left one turns counter-clockwise, right one clockwise
        a_ccw = arc(0.80, 0.80, 0.085, 75, 165)
        a_cw = arc(0.83, 0.83, 0.085, 15, -75)
        self.cube_roll_act = actor2d(lines=[a_ccw, a_cw],
                                     polys=[[(a_ccw[-1][0] - 0.035, a_ccw[-1][1] + 0.02), (a_ccw[-1][0] + 0.035, a_ccw[-1][1] + 0.02), (a_ccw[-1][0], a_ccw[-1][1] - 0.045)],
                                            [(a_cw[-1][0] - 0.02, a_cw[-1][1] + 0.035), (a_cw[-1][0] - 0.02, a_cw[-1][1] - 0.035), (a_cw[-1][0] + 0.045, a_cw[-1][1])]],
                                     color=col, width=2.0)
        # menu button bottom right
        self.cube_menu_act = actor2d(polys=[[(0.86, 0.12), (0.96, 0.12), (0.91, 0.05)]], lines=[[(0.84, 0.15), (0.98, 0.15), (0.98, 0.03), (0.84, 0.03), (0.84, 0.15)]],
                                     color=col, width=1.2)
        src = vtkCubeSource()
        hm = vtkPolyDataMapper()
        hm.SetInputConnection(src.GetOutputPort())
        self.cube_hl_src = src
        self.cube_hl = vtkActor()
        self.cube_hl.SetMapper(hm)
        self.cube_hl.GetProperty().SetColor(0.04, 0.52, 1.0)
        self.cube_hl.GetProperty().SetOpacity(0.55)
        self.cube_hl.GetProperty().LightingOff()
        self.cube_hl.PickableOff()
        self.cube_hl.VisibilityOff()
        self.cube_ren.AddActor(self.cube_hl)
        self.cube_tri.VisibilityOff()
        self.cube_roll_act.VisibilityOff()
        if self.cube_on:
            rw.AddRenderer(self.cube_ren)
            self.ren.AddObserver("StartEvent", self._sync_cube)

    def _cube_px(self):
        w, h = self.vtk.GetRenderWindow().GetSize()
        return w, h, 130

    def _sync_cube(self, *_a):
        w, h, n = self._cube_px()
        if w < 10 or h < 10:
            return
        self.cube_ren.SetViewport(max(0.0, 1 - n / w), max(0.0, 1 - n / h), 1.0, 1.0)
        cam = self.ren.GetActiveCamera()
        p, f = cam.GetPosition(), cam.GetFocalPoint()
        d = [p[i] - f[i] for i in range(3)]
        L = math.sqrt(sum(x * x for x in d)) or 1.0
        c2 = self.cube_ren.GetActiveCamera()
        c2.SetFocalPoint(0, 0, 0)
        dc = self._wc([x / L for x in d])
        c2.SetPosition(*[x * 5.0 for x in dc])
        c2.SetViewUp(*self._wc(cam.GetViewUp()))
        face = max(abs(x) for x in dc) > 0.99995
        if face != self._cube_face:
            self._cube_face = face
            self.cube_tri.SetVisibility(1 if face else 0)
            self.cube_roll_act.SetVisibility(1 if face else 0)
        c2.ParallelProjectionOn()
        c2.SetParallelScale(1.05)
        c2.SetClippingRange(0.5, 10.0)

    def _cube_ray(self, x, y):
        """Point where the screen ray hits the ViewCube (unit cube +-0.5) or None."""
        r = self.cube_ren
        pts = []
        for z in (0.0, 1.0):
            r.SetDisplayPoint(x, y, z)
            r.DisplayToWorld()
            wx, wy, wz, ww = r.GetWorldPoint()
            if not ww:
                return None
            pts.append((wx / ww, wy / ww, wz / ww))
        o, e = pts
        d = [e[i] - o[i] for i in range(3)]
        t0, t1 = -1e18, 1e18
        for i in range(3):
            if abs(d[i]) < 1e-12:
                if not -0.5 <= o[i] <= 0.5:
                    return None
                continue
            a, b = (-0.5 - o[i]) / d[i], (0.5 - o[i]) / d[i]
            t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        if t0 > t1:
            return None
        return [o[i] + d[i] * t0 for i in range(3)]

    # ---- v7.4.3: cube orientation (Vorne / Oben can be redefined like in Inventor)
    def _cw(self, v):
        """cube -> model"""
        R = self.cube_R
        return [R[0][i] * v[0] + R[1][i] * v[1] + R[2][i] * v[2] for i in range(3)]

    def _wc(self, v):
        """model -> cube"""
        R = self.cube_R
        return [R[k][0] * v[0] + R[k][1] * v[1] + R[k][2] * v[2] for k in range(3)]

    def _cube_load_R(self):
        try:
            v = [float(x) for x in str(INV.settings().value("nav/cube_R") or "").split(",")]
            if len(v) == 9:
                return [v[0:3], v[3:6], v[6:9]]
        except Exception:
            pass
        return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]

    def _cube_load_home(self):
        try:
            v = [float(x) for x in str(INV.settings().value("nav/cube_home") or "").split(",")]
            if len(v) == 6:
                return (v[0:3], v[3:6])
        except Exception:
            pass
        return None

    def _cam_axes(self):
        """(p, u, r): unit vectors from the focal point to the eye, up and to the right on the screen"""
        cam = self.ren.GetActiveCamera()
        P, F, U = cam.GetPosition(), cam.GetFocalPoint(), cam.GetViewUp()
        p = [P[i] - F[i] for i in range(3)]
        L = math.sqrt(sum(x * x for x in p)) or 1.0
        p = [x / L for x in p]
        d = sum(U[i] * p[i] for i in range(3))
        u = [U[i] - d * p[i] for i in range(3)]
        L = math.sqrt(sum(x * x for x in u)) or 1.0
        u = [x / L for x in u]
        r = [u[1] * p[2] - u[2] * p[1], u[2] * p[0] - u[0] * p[2], u[0] * p[1] - u[1] * p[0]]
        return p, u, r

    def cube_part(self, x, y):
        """what lies under (x, y) in the cube corner: ('home',), ('roll', +1 / -1), ('adj', 'up' ...), ('menu',), ('part', [sx, sy, sz]) or None"""
        if not self.cube_on:
            return None
        w, h, n = self._cube_px()
        if x < w - n or y < h - n:
            return None
        nx, ny = (x - (w - n)) / n, (y - (h - n)) / n
        if 0.02 <= nx <= 0.25 and 0.72 <= ny <= 0.97:
            return ("home",)
        if 0.82 <= nx <= 1.0 and 0.0 <= ny <= 0.18:
            return ("menu",)
        if self._cube_face:
            if 0.66 <= nx <= 0.82 and 0.80 <= ny <= 0.92 or 0.66 <= nx < 0.80 and 0.72 <= ny <= 0.92:
                return ("roll", -1)
            if 0.80 <= nx <= 0.97 and 0.72 <= ny <= 0.94:
                return ("roll", 1)
            for name, (cx, cy) in (("up", (0.50, 0.94)), ("down", (0.50, 0.06)), ("left", (0.06, 0.50)), ("right", (0.94, 0.50))):
                if abs(nx - cx) <= 0.085 and abs(ny - cy) <= 0.085:
                    return ("adj", name)
        pos = self._cube_ray(x, y)
        if pos is None:
            return None
        sv = [(1 if c > 0 else -1) if abs(c) > 0.34 else 0 for c in pos]
        return ("part", sv) if any(sv) else None

    CUBE_NAMES = {(1, 0, 0): "RECHTS", (-1, 0, 0): "LINKS", (0, 1, 0): "HINTEN", (0, -1, 0): "VORNE", (0, 0, 1): "OBEN", (0, 0, -1): "UNTEN"}

    def cube_tip(self, hit):
        if hit is None:
            return ""
        if hit[0] == "home":
            return "Ausgangsansicht (F6)"
        if hit[0] == "menu":
            return "ViewCube-Menü: Ausgangsansicht, Orthogonal / Perspektive, Vorne und Oben festlegen"
        if hit[0] == "roll":
            return "Ansicht um 90° im Uhrzeigersinn drehen" if hit[1] > 0 else "Ansicht um 90° gegen den Uhrzeigersinn drehen"
        if hit[0] == "adj":
            return {"up": "Zur Fläche darüber", "down": "Zur Fläche darunter", "left": "Zur Fläche links", "right": "Zur Fläche rechts"}[hit[1]]
        sv = tuple(hit[1])
        k = sum(1 for c in sv if c)
        if k == 1:
            return "Ansicht " + self.CUBE_NAMES[sv].capitalize()
        names = [self.CUBE_NAMES[tuple(c if j == i else 0 for j in range(3))].capitalize() for i, c in enumerate(sv) if c]
        return ("Ansicht über die Kante " if k == 2 else "Ansicht über die Ecke ") + " / ".join(names)

    def cube_hover(self, hit):
        """highlight the part of the cube under the mouse"""
        key = None if hit is None else (hit[0], tuple(hit[1]) if hit[0] == "part" else hit[1:])
        if key == self._cube_hover:
            return
        self._cube_hover = key
        if hit is not None and hit[0] == "part":
            b = []
            for c in hit[1]:
                b += [0.34, 0.515] if c > 0 else ([-0.515, -0.34] if c < 0 else [-0.34, 0.34])
            self.cube_hl_src.SetBounds(*b)
            self.cube_hl.VisibilityOn()
        else:
            self.cube_hl.VisibilityOff()
        self.vtk.GetRenderWindow().Render()

    def cube_do(self, hit):
        """carry out a click on the cube corner -> True"""
        if hit is None:
            return False
        if hit[0] == "home":
            self.home()
        elif hit[0] == "menu":
            self.cube_menu()
        elif hit[0] == "roll":
            self.cube_roll(hit[1])
        elif hit[0] == "adj":
            self.cube_adjacent(hit[1])
        else:
            sv = list(hit[1])
            up = (0, 1, 0) if sv[0] == 0 and sv[1] == 0 else (0, 0, 1)
            self.view_dir(self._cw(sv), self._cw(up), animate=True)
        return True

    def cube_click(self, x, y):
        """True if (x, y) hit the ViewCube, its arrows or the Home icon (the view is changed then).
        Face = standard view, edge / corner = view from that edge / corner (like Inventor)."""
        return self.cube_do(self.cube_part(x, y))

    def cube_roll(self, sign):
        """turn the view by 90 degrees about the line of sight: +1 clockwise, -1 counter-clockwise"""
        p, u, r = self._cam_axes()
        self.view_dir(p, [-x for x in r] if sign > 0 else r, fit=False, animate=True)

    def cube_adjacent(self, side):
        """from a face view to the face above / below / left / right"""
        p, u, r = self._cam_axes()
        d, up = {"up": (u, [-x for x in p]), "down": ([-x for x in u], p), "right": (r, u), "left": ([-x for x in r], u)}[side]
        self.view_dir(d, up, animate=True)

    def cube_set_home(self, reset=False):
        if reset:
            self.cube_home = None
            INV.settings().remove("nav/cube_home")
        else:
            p, u, _r = self._cam_axes()
            self.cube_home = (p, u)
            INV.settings().setValue("nav/cube_home", ",".join("%.9f" % x for x in p + u))

    def cube_set_face(self, which=None):
        """Aktuelle Ansicht festlegen als Vorne / Oben; None = back to the standard"""
        if which is None:
            self.cube_R = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
            INV.settings().remove("nav/cube_R")
        else:
            p, u, r = self._cam_axes()
            snap = lambda v: [float(round(c)) for c in v] if max(abs(c) for c in v) > 0.9995 else list(v)
            p, u = snap(p), snap(u)
            cr = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
            if which == "front":                     # VORNE (-Y of the cube) looks at the eye, OBEN is up on the screen
                Y, Z = [-x for x in p], u
            else:                                    # OBEN looks at the eye, HINTEN is up on the screen
                Y, Z = u, p
            X = cr(Y, Z)
            self.cube_R = [X, Y, Z]
            INV.settings().setValue("nav/cube_R", ",".join("%.9f" % x for x in X + Y + Z))
        self._cube_face = None
        self.vtk.GetRenderWindow().Render()

    def cube_menu(self, gpos=None):
        """the menu of the ViewCube (right click on the cube or the small button below it)"""
        cam = self.ren.GetActiveCamera()
        m = QMenu(self)
        m.addAction("Ausgangsansicht").triggered.connect(lambda: self.home())
        m.addSeparator()
        a = m.addAction("Orthogonal")
        a.setCheckable(True)
        a.setChecked(bool(cam.GetParallelProjection()))
        a.triggered.connect(lambda: self.cube_projection(True))
        a = m.addAction("Perspektive")
        a.setCheckable(True)
        a.setChecked(not cam.GetParallelProjection())
        a.triggered.connect(lambda: self.cube_projection(False))
        m.addSeparator()
        m.addAction("Aktuelle Ansicht als Ausgangsansicht festlegen").triggered.connect(lambda: self.cube_set_home())
        a = m.addAction("Ausgangsansicht zurücksetzen (Isometrie)")
        a.setEnabled(self.cube_home is not None)
        a.triggered.connect(lambda: self.cube_set_home(True))
        sm = m.addMenu("Aktuelle Ansicht festlegen als")
        sm.addAction("Vorne").triggered.connect(lambda: self.cube_set_face("front"))
        sm.addAction("Oben").triggered.connect(lambda: self.cube_set_face("top"))
        a = m.addAction("Vorne zurücksetzen")
        a.setEnabled(self.cube_R != [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
        a.triggered.connect(lambda: self.cube_set_face(None))
        m.addSeparator()
        for key_, lab_, dflt in (("cube_anim", "Animierte Übergänge beim Wechsel der Ansicht", True),
                                 ("cube_fit", "Beim Wechsel der Ansicht alles einpassen", True),
                                 ("cube_snap", "Beim Ziehen am nächsten Standardblick einrasten", True)):
            a = m.addAction(lab_)
            a.setCheckable(True)
            a.setChecked(INV.nav_opt(key_, dflt))
            a.triggered.connect(lambda on, k=key_: INV.settings().setValue("nav/" + k, bool(on)))
        self._cube_menu = m
        if gpos is None:
            gpos = self.vtk.mapToGlobal(self.vtk.rect().topRight()) + QPoint(-150, 135)
        if not os.environ.get("PA_CAD_AUTOQUIT", "").isdigit() and self.isVisible() and QApplication.platformName() != "offscreen" \
                and not getattr(self, "_cube_menu_test", False):
            m.exec(gpos)
        return m

    def cube_projection(self, parallel):
        self.ren.GetActiveCamera().SetParallelProjection(bool(parallel))
        INV.settings().setValue("nav/perspective", not parallel)
        self.ren.ResetCameraClippingRange()
        self.vtk.GetRenderWindow().Render()

    def cube_snap(self):
        """after dragging the cube: jump to the standard view when the eye is within 10 degrees of it"""
        if not INV.nav_opt("cube_snap", True):
            return False
        p, _u, _r = self._cam_axes()
        pc = self._wc(p)
        best, bd = None, 0.0
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1):
                for sz in (-1, 0, 1):
                    if not (sx or sy or sz):
                        continue
                    L = math.sqrt(sx * sx + sy * sy + sz * sz)
                    d = (pc[0] * sx + pc[1] * sy + pc[2] * sz) / L
                    if d > bd:
                        best, bd = [sx, sy, sz], d
        if best is not None and bd >= math.cos(math.radians(10.0)) and bd < 0.999999:
            return self.cube_do(("part", best))
        return False

    def view_dir(self, d, up, fit=None, animate=False):
        """look from direction d (from the model to the eye) with up on the screen; fit: None = as set in the cube menu"""
        cam = self.ren.GetActiveCamera()
        if fit is None:
            fit = INV.nav_opt("cube_fit", True)
        s0 = self._cam_state()
        if fit:
            cam.SetFocalPoint(0, 0, 0)
            cam.SetPosition(*d)
            cam.SetViewUp(*up)
            self.ren.ResetCamera()
        else:
            F = cam.GetFocalPoint()
            dist = cam.GetDistance() or 1.0
            L = math.sqrt(sum(x * x for x in d)) or 1.0
            cam.SetPosition(*[F[i] + d[i] / L * dist for i in range(3)])
            cam.SetViewUp(*up)
            self.ren.ResetCameraClippingRange()
        s1 = self._cam_state()
        if animate and INV.nav_opt("cube_anim", True) and self.isVisible() and QApplication.platformName() != "offscreen" \
                and not os.environ.get("PA_CAD_AUTOQUIT", "").isdigit() and not getattr(self, "_no_anim", False):
            try:
                self._animate(s0, s1)
            except Exception:
                pass
        self._set_cam(s1)
        self.push_hist()

    def _animate(self, s0, s1, steps=9):
        """short turn from camera state s0 to s1 (position, focal point, up, parallel scale)"""
        import time

        def frame(st):
            P, F, U, sc = st
            b = [P[i] - F[i] for i in range(3)]
            dist = math.sqrt(sum(x * x for x in b)) or 1.0
            b = [x / dist for x in b]
            dd = sum(U[i] * b[i] for i in range(3))
            u = [U[i] - dd * b[i] for i in range(3)]
            L = math.sqrt(sum(x * x for x in u)) or 1.0
            u = [x / L for x in u]
            r = [u[1] * b[2] - u[2] * b[1], u[2] * b[0] - u[0] * b[2], u[0] * b[1] - u[1] * b[0]]
            return r, u, b, dist

        def quat(r, u, b):
            m = [[r[0], u[0], b[0]], [r[1], u[1], b[1]], [r[2], u[2], b[2]]]
            tr = m[0][0] + m[1][1] + m[2][2]
            if tr > 0:
                k = math.sqrt(tr + 1.0) * 2
                return [0.25 * k, (m[2][1] - m[1][2]) / k, (m[0][2] - m[2][0]) / k, (m[1][0] - m[0][1]) / k]
            if m[0][0] > m[1][1] and m[0][0] > m[2][2]:
                k = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2
                return [(m[2][1] - m[1][2]) / k, 0.25 * k, (m[0][1] + m[1][0]) / k, (m[0][2] + m[2][0]) / k]
            if m[1][1] > m[2][2]:
                k = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2
                return [(m[0][2] - m[2][0]) / k, (m[0][1] + m[1][0]) / k, 0.25 * k, (m[1][2] + m[2][1]) / k]
            k = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2
            return [(m[1][0] - m[0][1]) / k, (m[0][2] + m[2][0]) / k, (m[1][2] + m[2][1]) / k, 0.25 * k]

        def slerp(a, b, t):
            d = sum(a[i] * b[i] for i in range(4))
            if d < 0:
                b, d = [-x for x in b], -d
            if d > 0.9995:
                q = [a[i] + (b[i] - a[i]) * t for i in range(4)]
            else:
                th = math.acos(d)
                q = [(math.sin((1 - t) * th) * a[i] + math.sin(t * th) * b[i]) / math.sin(th) for i in range(4)]
            L = math.sqrt(sum(x * x for x in q)) or 1.0
            return [x / L for x in q]

        r0, u0, b0, d0 = frame(s0)
        r1, u1, b1, d1 = frame(s1)
        q0, q1 = quat(r0, u0, b0), quat(r1, u1, b1)
        cam = self.ren.GetActiveCamera()
        for k in range(1, steps):
            t = k / steps
            t = t * t * (3 - 2 * t)
            w_, x_, y_, z_ = slerp(q0, q1, t)
            u = [2 * (x_ * y_ - w_ * z_), 1 - 2 * (x_ * x_ + z_ * z_), 2 * (y_ * z_ + w_ * x_)]
            b = [2 * (x_ * z_ + w_ * y_), 2 * (y_ * z_ - w_ * x_), 1 - 2 * (x_ * x_ + y_ * y_)]
            F = [s0[1][i] + (s1[1][i] - s0[1][i]) * t for i in range(3)]
            dist = d0 + (d1 - d0) * t
            cam.SetFocalPoint(*F)
            cam.SetPosition(*[F[i] + b[i] * dist for i in range(3)])
            cam.SetViewUp(*u)
            cam.SetParallelScale(s0[3] + (s1[3] - s0[3]) * t)
            self.ren.ResetCameraClippingRange()
            self.vtk.GetRenderWindow().Render()
            time.sleep(0.012)

    # ---- camera history (F5 / Shift+F5) and Home (F6)
    def _cam_state(self):
        c = self.ren.GetActiveCamera()
        return (c.GetPosition(), c.GetFocalPoint(), c.GetViewUp(), c.GetParallelScale())

    def push_hist(self):
        st = self._cam_state()
        if self.hist and 0 <= self.hist_i < len(self.hist) and self.hist[self.hist_i] == st:
            return
        self.hist = self.hist[:self.hist_i + 1] + [st]
        self.hist = self.hist[-50:]
        self.hist_i = len(self.hist) - 1

    def _set_cam(self, st):
        c = self.ren.GetActiveCamera()
        c.SetPosition(*st[0])
        c.SetFocalPoint(*st[1])
        c.SetViewUp(*st[2])
        c.SetParallelScale(st[3])
        self.ren.ResetCameraClippingRange()
        self.vtk.GetRenderWindow().Render()

    def prev_view(self):
        if self.hist_i > 0:
            self.hist_i -= 1
            self._set_cam(self.hist[self.hist_i])

    def next_view(self):
        if self.hist_i < len(self.hist) - 1:
            self.hist_i += 1
            self._set_cam(self.hist[self.hist_i])

    def home(self):
        if self.cube_home is not None:               # v7.4.3: the view set with 'Aktuelle Ansicht als Ausgangsansicht festlegen'
            self.view_dir(self.cube_home[0], self.cube_home[1], fit=True, animate=True)
        else:
            self.view("Iso")

    def start_view(self):
        """v7.4.3: the view a new or opened model begins with - from above, the right way round (X to the right, Y up);
        an own Ausgangsansicht goes first"""
        if self.cube_home is not None:
            self.view_dir(self.cube_home[0], self.cube_home[1], fit=True)
        else:
            self.view("Oben")

    def zoom_selected(self):
        if self.sel_actor is not None:
            self.ren.ResetCamera(self.sel_actor.GetBounds())
            self.vtk.GetRenderWindow().Render()
            self.push_hist()
        else:
            self.fit()

    def orbit_pivot(self):
        """Centre of the model (bounding box), else the focal point."""
        if self.mesh_actor is not None:
            b = self.mesh_actor.GetBounds()
            return ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2)
        return self.ren.GetActiveCamera().GetFocalPoint()

    def orbit(self, dx, dy, pivot):
        """Rotate the camera around pivot: dx turns about the world Z axis (turntable, like
        before), dy tilts about the camera's right axis. 0.45 degree per pixel."""
        cam = self.ren.GetActiveCamera()
        P = list(cam.GetPosition())
        F = list(cam.GetFocalPoint())
        U = list(cam.GetViewUp())
        d = [F[i] - P[i] for i in range(3)]
        right = [d[1] * U[2] - d[2] * U[1], d[2] * U[0] - d[0] * U[2], d[0] * U[1] - d[1] * U[0]]
        rl = math.sqrt(sum(c * c for c in right)) or 1.0
        right = [c / rl for c in right]

        def rot(v, axis, ang):
            c, s_ = math.cos(ang), math.sin(ang)
            ax, ay, az = axis
            dot = v[0] * ax + v[1] * ay + v[2] * az
            cr = [ay * v[2] - az * v[1], az * v[0] - ax * v[2], ax * v[1] - ay * v[0]]
            return [v[i] * c + cr[i] * s_ + (ax, ay, az)[i] * dot * (1 - c) for i in range(3)]

        def about(pt, axis, ang):
            q = [pt[i] - pivot[i] for i in range(3)]
            q = rot(q, axis, ang)
            return [q[i] + pivot[i] for i in range(3)]
        k = math.radians(0.45)
        for axis, ang in (((0.0, 0.0, 1.0), -dx * k), (tuple(right), dy * k)):
            P = about(P, axis, ang)
            F = about(F, axis, ang)
            U = rot(U, axis, ang)
        cam.SetPosition(*P)
        cam.SetFocalPoint(*F)
        cam.SetViewUp(*U)
        cam.OrthogonalizeViewUp()
        self.ren.ResetCameraClippingRange()
        self.vtk.GetRenderWindow().Render()

    def wheel_zoom(self, direction):
        f = INV.zoom_factor(direction)
        x, y = self.iren.GetEventPosition()
        ren = self.ren
        cam = ren.GetActiveCamera()
        F = cam.GetFocalPoint()
        P = F
        if INV.nav_opt("zoom_cursor", True):
            ren.SetWorldPoint(F[0], F[1], F[2], 1.0)
            ren.WorldToDisplay()
            z = ren.GetDisplayPoint()[2]
            ren.SetDisplayPoint(x, y, z)
            ren.DisplayToWorld()
            wp = ren.GetWorldPoint()
            if wp[3]:
                P = (wp[0] / wp[3], wp[1] / wp[3], wp[2] / wp[3])
        if cam.GetParallelProjection():
            cam.SetParallelScale(cam.GetParallelScale() / f)
        else:
            cam.Dolly(f)
        k = 1 - 1 / f
        d = [(P[i] - F[i]) * k for i in range(3)]
        F2, P2 = cam.GetFocalPoint(), cam.GetPosition()
        cam.SetFocalPoint(*[F2[i] + d[i] for i in range(3)])
        cam.SetPosition(*[P2[i] + d[i] for i in range(3)])
        ren.ResetCameraClippingRange()
        self.vtk.GetRenderWindow().Render()
        self._hist_timer.start(500)

    def eventFilter(self, obj, ev):
        t = ev.type()
        if obj is self.vtk and t in (ev.Type.KeyPress, ev.Type.KeyRelease) and not ev.isAutoRepeat():
            m = {Qt.Key_F2: "pan", Qt.Key_F3: "zoom", Qt.Key_F4: "orbit"}.get(ev.key())
            if m:
                self.hold = m if t == ev.Type.KeyPress else None
                self.vtk.setCursor({"pan": Qt.OpenHandCursor, "zoom": Qt.SizeVerCursor,
                                    "orbit": Qt.SizeAllCursor}.get(self.hold, Qt.ArrowCursor))
                return True
        if obj is self.vtk and self.cube_on and t in (ev.Type.MouseMove, ev.Type.MouseButtonPress, ev.Type.MouseButtonRelease, ev.Type.Leave):
            if self._cube_mouse(ev, t):
                return True
        if obj is self.vtk and t == ev.Type.MouseButtonPress:
            self.vtk.setFocus()
            if ev.button() == Qt.RightButton and self.menu_cb and not self.pick_cb and not self.edge_cb:
                self.gesture.press(ev.position())
                return True
        if obj is self.vtk and t == ev.Type.MouseButtonRelease and ev.button() == Qt.RightButton \
                and self.menu_cb and self.gesture.p0 is not None:
            self.gesture.release(ev.position(), ev.globalPosition())
            return True
        return self._eventFilter_dbl(obj, ev)

    def _cube_mouse(self, ev, t):
        """v7.4.3: mouse in the ViewCube corner - highlight and tool tip, click, drag = orbit, right click = menu. -> True if used"""
        if t == ev.Type.Leave:
            self.cube_hover(None)
            return False
        dpr = self.vtk.devicePixelRatioF()
        x, y = int(ev.position().x() * dpr), int((self.vtk.height() - ev.position().y()) * dpr)
        if self._cube_drag is not None:
            if t == ev.Type.MouseMove:
                x0, y0, lx, ly, moved, hit = self._cube_drag
                if moved or abs(x - x0) + abs(y - y0) > 4:
                    self.orbit(x - lx, y - ly, self.orbit_pivot())
                    self._cube_drag = (x0, y0, x, y, True, hit)
                return True
            if t == ev.Type.MouseButtonRelease and ev.button() == Qt.LeftButton:
                x0, y0, lx, ly, moved, hit = self._cube_drag
                self._cube_drag = None
                if moved:
                    if not self.cube_snap():
                        self.push_hist()
                else:
                    self.cube_do(hit)
                return True
            return True
        if self.hold or (t == ev.Type.MouseMove and ev.buttons() != Qt.NoButton):
            return False
        hit = self.cube_part(x, y)
        if t == ev.Type.MouseMove:
            self.cube_hover(hit)
            tip = self.cube_tip(hit)
            if tip:
                QToolTip.showText(ev.globalPosition().toPoint(), tip, self.vtk)
            return False
        if hit is None:
            return False
        if t == ev.Type.MouseButtonPress and ev.button() == Qt.LeftButton:
            self._cube_drag = (x, y, x, y, False, hit)
            return True
        if t == ev.Type.MouseButtonPress and ev.button() == Qt.RightButton:
            self.cube_menu(ev.globalPosition().toPoint())
            return True
        return t == ev.Type.MouseButtonRelease

    def _eventFilter_dbl(self, obj, ev):
        if obj is self.vtk and ev.type() == ev.Type.MouseButtonDblClick and self.dbl_cb \
                and not self.pick_cb and not self.edge_cb and ev.button() == Qt.LeftButton:
            dpr = self.vtk.devicePixelRatioF()
            x, y = int(ev.position().x() * dpr), int((self.vtk.height() - ev.position().y()) * dpr)
            self.picker.Pick(x, y, 0, self.ren)
            cid = self.picker.GetCellId()
            if cid >= 0 and self.picker.GetActor() is self.mesh_actor and self.face_ids is not None:
                self.dbl_cb(int(self.face_ids.GetValue(cid)), self.picker.GetPickPosition())
                return True
        return super().eventFilter(obj, ev)

    def start(self):
        self.iren.Initialize()
        self.marker.SetEnabled(1)
        self.marker.InteractiveOff()

    def start_pick(self, cb):
        self.pick_cb = cb
        self.setCursor(Qt.CrossCursor)

    def start_pick_any(self, cb):
        self.any_cb = cb
        self.setCursor(Qt.CrossCursor)

    def stop_pick(self):
        self.pick_cb = None
        self.edge_cb = None
        self.any_cb = None
        self.highlight_edges([])
        self.setCursor(Qt.ArrowCursor)

    def start_pick_edges(self, cb):
        self.edge_cb = cb
        self.setCursor(Qt.CrossCursor)

    def highlight_edges(self, idxs):
        if self.hl_actor is not None:
            self.ren.RemoveActor(self.hl_actor)
            self.hl_actor = None
        pls = [self.edge_list[i][1] for i in idxs if 0 <= i < len(self.edge_list)]
        if pls:
            self.hl_actor = self._line_actor(pls, (1.0, 0.62, 0.04), 5.0)
            self.ren.AddActor(self.hl_actor)
        self.vtk.GetRenderWindow().Render()

    def _on_press(self, *_a):
        self._press = self.iren.GetEventPosition()

    def _on_release(self, *_a):
        if self._press is None:
            return
        x, y = self.iren.GetEventPosition()
        if abs(x - self._press[0]) + abs(y - self._press[1]) > 4 or self.hold:
            return
        if self.cube_click(x, y):
            return
        if self.any_cb:
            hit = self.pick_at(x, y)
            if hit is not None:
                self.any_cb(hit)
            return
        if not self.pick_cb and not self.edge_cb:
            if self.sel_cb:
                add = bool(self.iren.GetControlKey() or self.iren.GetShiftKey())
                self.sel_cb(self.pick_at(x, y), add)
            return
        if self.edge_cb:
            if self.edge_actor is not None and self.epicker.Pick(x, y, 0, self.ren):
                cid = self.epicker.GetCellId()
                if 0 <= cid < len(self.edge_list):
                    self.edge_cb(cid)
            return
        self.picker.Pick(x, y, 0, self.ren)
        cid = self.picker.GetCellId()
        if cid >= 0 and self.picker.GetActor() is self.mesh_actor and self.face_ids is not None:
            fi = int(self.face_ids.GetValue(cid))
            cb = self.pick_cb
            pos = self.picker.GetPickPosition()
            self.stop_pick()
            cb(fi, pos)

    def pick_at(self, x, y):
        """('e', edge index, pos) / ('f', face index, pos) / None. Edges win when the click is very close."""
        if self.edge_actor is not None:
            self.epicker.SetTolerance(0.004)
            ok = self.epicker.Pick(x, y, 0, self.ren)
            self.epicker.SetTolerance(0.008)
            if ok:
                cid = self.epicker.GetCellId()
                if 0 <= cid < len(self.edge_list):
                    return ("e", cid, self.epicker.GetPickPosition())
        self.picker.Pick(x, y, 0, self.ren)
        cid = self.picker.GetCellId()
        if cid >= 0 and self.picker.GetActor() is self.mesh_actor and self.face_ids is not None:
            return ("f", int(self.face_ids.GetValue(cid)), self.picker.GetPickPosition())
        return None

    def show_selection(self, items):
        """Highlight selected faces (blue) and edges (orange)."""
        if self.sel_actor is not None:
            self.ren.RemoveActor(self.sel_actor)
            self.sel_actor = None
        fids = [it[1] for it in items if it[0] == "f"]
        if fids and getattr(self, "_scene_v", None) is not None:
            from vtkmodules.util import numpy_support as _ns
            sel = self._scene_t[_np.isin(self._tri_face, fids)]          # triangles of the chosen faces, from the scene mesh
            used, inv = _np.unique(sel, return_inverse=True)
            pts = vtkPoints()
            pts.SetData(_ns.numpy_to_vtk(_np.ascontiguousarray(self._scene_v[used]), deep=True))
            polys = vtkCellArray()
            polys.SetData(_ns.numpy_to_vtkIdTypeArray(_np.arange(0, 3 * len(sel) + 1, 3, dtype=_np.int64), deep=True),
                          _ns.numpy_to_vtkIdTypeArray(_np.ascontiguousarray(inv.reshape(-1)).astype(_np.int64), deep=True))
            pd = vtkPolyData()
            pd.SetPoints(pts)
            pd.SetPolys(polys)
            mp = vtkPolyDataMapper()
            mp.SetInputData(pd)
            mp.SetResolveCoincidentTopologyToPolygonOffset()
            mp.SetRelativeCoincidentTopologyPolygonOffsetParameters(-2, -2)
            a = vtkActor()
            a.SetMapper(mp)
            a.GetProperty().SetColor(0.04, 0.52, 1.0)
            a.GetProperty().SetOpacity(0.75)
            a.GetProperty().SetAmbient(0.5)
            a.PickableOff()
            self.sel_actor = a
            self.ren.AddActor(a)
        self.highlight_edges([it[1] for it in items if it[0] == "e"])

    # ---- temporary actor for dragging one part (fast: only a matrix changes while dragging)
    def temp_actor(self, shape, rgb):
        from vtkmodules.util import numpy_support as _ns
        me = FAST.part_mesh(shape, want_edges=False)
        allv = _np.ascontiguousarray(FAST.place(me["verts"], FAST.matrix(shape)))
        pts = vtkPoints()
        pts.SetData(_ns.numpy_to_vtk(allv, deep=True))
        polys = vtkCellArray()
        polys.SetData(_ns.numpy_to_vtkIdTypeArray(_np.arange(0, 3 * len(me["tris"]) + 1, 3, dtype=_np.int64), deep=True),
                      _ns.numpy_to_vtkIdTypeArray(_np.ascontiguousarray(me["tris"]).astype(_np.int64).ravel(), deep=True))
        pd = vtkPolyData()
        pd.SetPoints(pts)
        pd.SetPolys(polys)
        nrm = vtkPolyDataNormals()
        nrm.SetInputData(pd)
        nrm.SetFeatureAngle(40.0)
        nrm.Update()
        mp = vtkPolyDataMapper()
        mp.SetInputData(nrm.GetOutput())
        a = vtkActor()
        a.SetMapper(mp)
        a.GetProperty().SetColor(*rgb)
        a.GetProperty().SetSpecular(0.3)
        a.GetProperty().SetAmbient(0.3)
        a.PickableOff()
        self.ren.AddActor(a)
        self.actors.append(a)
        return a

    @staticmethod
    def set_actor_T(actor, D):
        """D: 3x4 rigid transform (numpy) applied to the actor."""
        from vtkmodules.vtkCommonMath import vtkMatrix4x4
        m = vtkMatrix4x4()
        for i in range(3):
            for j in range(4):
                m.SetElement(i, j, float(D[i][j]))
        actor.SetUserMatrix(m)

    def display_to_world(self, x, y, ref):
        """Display point -> world point in the plane through ref parallel to the screen."""
        r = self.ren
        r.SetWorldPoint(ref[0], ref[1], ref[2], 1.0)
        r.WorldToDisplay()
        z = r.GetDisplayPoint()[2]
        r.SetDisplayPoint(x, y, z)
        r.DisplayToWorld()
        w = r.GetWorldPoint()
        return (w[0] / w[3], w[1] / w[3], w[2] / w[3]) if w[3] else tuple(ref)

    def render(self):
        self.vtk.GetRenderWindow().Render()

    def clear(self):
        if self.sel_actor is not None:
            self.ren.RemoveActor(self.sel_actor)
            self.sel_actor = None
        for a in self.actors:
            self.ren.RemoveActor(a)
        self.actors = []
        self.mesh_actor = None
        self.edge_actor = None
        self.edge_list = []
        if self.hl_actor is not None:
            self.ren.RemoveActor(self.hl_actor)
            self.hl_actor = None

    def _line_actor(self, polylines, color, width):
        """polylines: list of point lists / (k,3) arrays. Built with numpy - no loop over points."""
        from vtkmodules.util import numpy_support as _ns
        pls = [_np.asarray(pl, dtype=float).reshape(-1, 3) for pl in polylines if len(pl) >= 2]
        pd = vtkPolyData()
        if pls:
            lens = _np.fromiter((len(a) for a in pls), dtype=_np.int64, count=len(pls))
            allp = _np.concatenate(pls) if len(pls) > 1 else pls[0]
            vp = vtkPoints()
            vp.SetData(_ns.numpy_to_vtk(_np.ascontiguousarray(allp), deep=True))
            off = _np.zeros(len(pls) + 1, dtype=_np.int64)
            _np.cumsum(lens, out=off[1:])
            cells = vtkCellArray()
            cells.SetData(_ns.numpy_to_vtkIdTypeArray(off, deep=True),
                          _ns.numpy_to_vtkIdTypeArray(_np.arange(len(allp), dtype=_np.int64), deep=True))
            pd.SetPoints(vp)
            pd.SetLines(cells)
        mp = vtkPolyDataMapper()
        mp.SetInputData(pd)
        a = vtkActor()
        a.SetMapper(mp)
        a.GetProperty().SetColor(*color)
        a.GetProperty().SetLineWidth(width)
        a.GetProperty().LightingOff()
        a.PickableOff()
        return a

    def _workplane_actors(self, workplanes, shape):
        """Inventor work planes: transparent orange square with outline and name."""
        import numpy as _np
        from vtkmodules.vtkRenderingCore import vtkBillboardTextActor3D
        from vtkmodules.vtkCommonDataModel import vtkQuad
        bc, diag = None, 100.0
        if shape is not None:
            bb = shape.BoundingBox()
            bc = _np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2])
            diag = max(bb.DiagonalLength, 1.0)
        for name, (pl, size, vis) in workplanes.items():
            if not vis:
                continue
            o = _np.array(pl["o"], float)
            n = _np.array(pl["n"], float)
            n /= _np.linalg.norm(n) or 1.0
            x = _np.array(pl["x"], float)
            x = x - n * _np.dot(x, n)
            x /= _np.linalg.norm(x) or 1.0
            y = _np.cross(n, x)
            c = o if bc is None else bc - n * _np.dot(bc - o, n)
            h = (size / 2.0) if size and size > 0 else max(diag * 0.45, 40.0)
            cs = [c - x * h - y * h, c + x * h - y * h, c + x * h + y * h, c - x * h + y * h]
            pts = vtkPoints()
            for q in cs:
                pts.InsertNextPoint(*q)
            quad = vtkQuad()
            for i in range(4):
                quad.GetPointIds().SetId(i, i)
            cells = vtkCellArray()
            cells.InsertNextCell(quad)
            pd = vtkPolyData()
            pd.SetPoints(pts)
            pd.SetPolys(cells)
            mp = vtkPolyDataMapper()
            mp.SetInputData(pd)
            a = vtkActor()
            a.SetMapper(mp)
            a.GetProperty().SetColor(1.0, 0.62, 0.04)
            a.GetProperty().SetOpacity(0.16)
            a.GetProperty().LightingOff()
            a.PickableOff()
            self.ren.AddActor(a)
            self.actors.append(a)
            ol = self._line_actor([[tuple(q) for q in cs + [cs[0]]]], (1.0, 0.62, 0.04), 1.6)
            self.ren.AddActor(ol)
            self.actors.append(ol)
            t = vtkBillboardTextActor3D()
            t.SetInput(name)
            t.SetPosition(*cs[3])
            t.GetTextProperty().SetColor(1.0, 0.7, 0.2)
            t.GetTextProperty().SetFontSize(13)
            t.PickableOff()
            self.ren.AddActor(t)
            self.actors.append(t)

    @staticmethod
    def _face_colors(n, rgb, cmap):
        """(n,3) uint8: colour of every face of one part"""
        rgb = (cmap or {}).get("body") or rgb or INV.T["model"]
        fc = _np.empty((n, 3), dtype=_np.uint8)
        fc[:] = [int(255 * x) for x in rgb]
        for fno, c in ((cmap or {}).get("faces") or {}).items():
            if 0 <= fno < n:
                fc[fno] = [int(255 * x) for x in c]
        return fc

    def recolor(self, parts):
        """Assemblies: only the colours changed (selection) - repaint without building the scene again.
        parts: {owner: (rgb, colours or None)}. -> False if the scene has to be rebuilt."""
        out = getattr(self, "_mesh_out", None)
        if out is None or self.mesh_actor is None or not getattr(self, "_spans", None):
            return False
        if {o for o, _a, _b in self._spans} != set(parts):
            return False
        from vtkmodules.util import numpy_support as _ns
        for owner, f0, f1 in self._spans:
            rgb, cmap = parts[owner]
            self._face_col[f0:f1] = self._face_colors(f1 - f0, rgb, cmap)
        arr = _ns.numpy_to_vtk(_np.ascontiguousarray(self._face_col[self._tri_face]), deep=True)
        arr.SetName("Col")
        cd = out.GetCellData()
        cd.RemoveArray("Col")
        cd.AddArray(arr)
        out.Modified()
        self.mesh_actor.GetMapper().Modified()
        self.vtk.GetRenderWindow().Render()
        return True

    def set_shape(self, shape, cog=None, sketches=(), parts=None, workplanes=None, colors=None):
        """parts (assemblies): list of (shape, (r, g, b), owner[, colours]) - coloured per part, picking knows the owner.
        colors (part) / 4th entry (assembly): result of pacad_model.color_map - body, faces, edges."""
        self.clear()
        self.faces = []
        self.face_owner = []
        self.edge_owner = []
        self.face_ids = None
        self._mesh_out = None
        self._spans = []
        self._scene_v = self._scene_t = None
        self._tri_face = _np.zeros(0, dtype=_np.int64)
        diag = 100.0
        if parts:
            shape = parts[0][0] if len(parts) == 1 else cq.Compound.makeCompound([p[0] for p in parts])
        plist = [(tuple(q) + (None,))[:4] for q in parts] if parts else ([(shape, None, None, colors)] if shape is not None else [])
        painted = bool(parts) or bool(colors)
        edge_cols = {}                  # index in self.edge_list -> rgb
        if shape is not None:
            from vtkmodules.util import numpy_support as _ns
            Vs, Ts, FIs, FCs, spans, eparts = [], [], [], [], [], []
            nvert = 0
            for pshape, rgb, owner, cmap in plist:
                try:
                    me = FAST.part_mesh(pshape, want_edges=self.show_edges)     # once per body, then from memory
                except Exception:
                    traceback.print_exc()
                    continue
                mtx = FAST.matrix(pshape)
                faces = pshape.Faces()
                f0 = len(self.faces)
                self.faces.extend(faces)
                self.face_owner.extend([owner] * len(faces))
                spans.append((owner, f0, f0 + len(faces)))
                FCs.append(self._face_colors(len(faces), rgb, cmap))
                if len(me["verts"]):
                    Vs.append(FAST.place(me["verts"], mtx))
                    Ts.append(me["tris"] + nvert)
                    FIs.append(me["tri_face"] + f0)
                    nvert += len(me["verts"])
                eparts.append((pshape, owner, cmap, me, mtx))
            allv = _np.ascontiguousarray(_np.concatenate(Vs)) if Vs else _np.zeros((0, 3))
            tris = _np.ascontiguousarray(_np.concatenate(Ts)) if Ts else _np.zeros((0, 3), dtype=_np.int64)
            self._tri_face = _np.concatenate(FIs) if FIs else _np.zeros(0, dtype=_np.int64)
            self._face_col = _np.concatenate(FCs) if FCs else _np.zeros((0, 3), dtype=_np.uint8)
            self._spans = spans
            self._scene_v, self._scene_t = allv, tris
            if len(allv):
                diag = max(float(_np.linalg.norm(allv.max(axis=0) - allv.min(axis=0))), 1.0)
            pts = vtkPoints()
            pts.SetData(_ns.numpy_to_vtk(allv, deep=True))
            polys = vtkCellArray()
            polys.SetData(_ns.numpy_to_vtkIdTypeArray(_np.arange(0, 3 * len(tris) + 1, 3, dtype=_np.int64), deep=True),
                          _ns.numpy_to_vtkIdTypeArray(tris.astype(_np.int64).ravel(), deep=True))
            ids = _ns.numpy_to_vtk(self._tri_face.astype(_np.int32), deep=True)
            ids.SetName("FaceId")
            cols = _ns.numpy_to_vtk(_np.ascontiguousarray(self._face_col[self._tri_face]) if len(self._tri_face)
                                    else _np.zeros((0, 3), dtype=_np.uint8), deep=True)
            cols.SetName("Col")
            pd = vtkPolyData()
            pd.SetPoints(pts)
            pd.SetPolys(polys)
            pd.GetCellData().AddArray(ids)
            pd.GetCellData().AddArray(cols)
            nrm = vtkPolyDataNormals()
            nrm.SetInputData(pd)
            nrm.SetFeatureAngle(40.0)
            nrm.SplittingOn()
            nrm.ConsistencyOff()
            nrm.AutoOrientNormalsOff()
            nrm.Update()
            out = nrm.GetOutput()
            self._mesh_out = out
            self.face_ids = out.GetCellData().GetArray("FaceId")
            mp = vtkPolyDataMapper()
            mp.SetInputData(out)
            if painted:
                mp.SetScalarModeToUseCellFieldData()
                mp.SelectColorArray("Col")
                mp.SetColorModeToDirectScalars()
                mp.ScalarVisibilityOn()
            else:
                mp.ScalarVisibilityOff()
            mp.SetResolveCoincidentTopologyToPolygonOffset()
            act = vtkActor()
            act.SetMapper(mp)
            pr = act.GetProperty()
            pr.SetColor(*INV.T["model"])
            pr.SetSpecular(0.35)
            pr.SetSpecularPower(30)
            pr.SetDiffuse(0.8)
            pr.SetAmbient(0.28)
            self.ren.AddActor(act)
            self.actors.append(act)
            self.mesh_actor = act
            if self.show_edges:
                pls = []
                for pshape, eowner, cmap, me, mtx in eparts:
                    ed = me.get("edges_packed")
                    if ed is None:
                        ok = [(k, a) for k, a in enumerate(me["edges"] or []) if a is not None]
                        ed = me["edges_packed"] = (_np.concatenate([a for _k, a in ok]) if ok else _np.zeros((0, 3)),
                                                   _np.cumsum([len(a) for _k, a in ok])[:-1] if ok else [],
                                                   [k for k, _a in ok])
                    if not len(ed[2]):
                        continue
                    edges = pshape.Edges()
                    placed = _np.split(FAST.place(ed[0], mtx), ed[1])
                    ecols = (cmap or {}).get("edges") or {}
                    base = len(self.edge_list)
                    self.edge_list.extend((edges[k], pl) for k, pl in zip(ed[2], placed))
                    self.edge_owner.extend([eowner] * len(placed))
                    pls.extend(placed)
                    if ecols:
                        for n, k in enumerate(ed[2]):
                            if k in ecols:
                                edge_cols[base + n] = ecols[k]
                ea = self._line_actor(pls, INV.T["edge"], 1.4)
                ea.PickableOn()
                self.ren.AddActor(ea)
                self.actors.append(ea)
                self.edge_actor = ea
                self.epicker.InitializePickList()
                self.epicker.AddPickList(ea)
                by = {}
                for ei, rgb in edge_cols.items():                 # coloured edges: thicker line on top
                    by.setdefault(tuple(rgb), []).append(self.edge_list[ei][1])
                for rgb, cpls in by.items():
                    ca = self._line_actor(cpls, rgb, 3.2)
                    self.ren.AddActor(ca)
                    self.actors.append(ca)
            if cog is not None:
                sp = vtkSphereSource()
                sp.SetCenter(*cog)
                sp.SetRadius(diag * 0.012)
                sp.SetThetaResolution(24)
                sp.SetPhiResolution(24)
                m2 = vtkPolyDataMapper()
                m2.SetInputConnection(sp.GetOutputPort())
                ca = vtkActor()
                ca.SetMapper(m2)
                ca.GetProperty().SetColor(1.0, 0.27, 0.23)
                ca.PickableOff()
                self.ren.AddActor(ca)
                self.actors.append(ca)
        cols = ({"geo": (0.42, 0.71, 1.0), "cons": (0.85, 0.65, 0.34), "ref": (0.71, 0.56, 0.68)} if INV.T["dark"]
                else {"geo": (0.11, 0.37, 0.77), "cons": (0.69, 0.48, 0.16), "ref": (0.54, 0.31, 0.66)})
        for sk in sketches:
            try:
                by = {"geo": [], "cons": [], "ref": []}
                for pts3, kind in SKM.sketch_wires_3d(sk):
                    by[kind].append(pts3)
                for kind, pls in by.items():
                    if pls:
                        a = self._line_actor(pls, cols[kind], 2.2 if kind == "geo" else 1.2)
                        self.ren.AddActor(a)
                        self.actors.append(a)
            except Exception:
                continue
        if workplanes:
            try:
                self._workplane_actors(workplanes, shape)
            except Exception:
                traceback.print_exc()
        if self._first and (shape is not None or sketches):
            self.start_view()
            self._first = False
        self._apply_clip()
        self.vtk.GetRenderWindow().Render()

    # ---- v5.6.0: section display (Inventor: Halbschnitt) - a clipping plane, the model itself is not cut
    def set_clip(self, origin=None, normal=None):
        """normal points to the side that stays visible; None switches the section off"""
        self._clip = None if origin is None else (tuple(origin), tuple(normal))
        self._apply_clip()
        self.vtk.GetRenderWindow().Render()

    def _apply_clip(self):
        clip = getattr(self, "_clip", None)
        try:
            from vtkmodules.vtkCommonDataModel import vtkPlane
            acts = self.ren.GetActors()
            acts.InitTraversal()
            for _i in range(acts.GetNumberOfItems()):
                mp = acts.GetNextActor().GetMapper()
                if mp is None:
                    continue
                mp.RemoveAllClippingPlanes()
                if clip:
                    pl = vtkPlane()
                    pl.SetOrigin(*clip[0])
                    pl.SetNormal(*clip[1])
                    mp.AddClippingPlane(pl)
        except Exception:
            traceback.print_exc()

    def camera_frame(self):
        """(direction towards the viewer, right direction) of the current view - for a drawing view 'as seen'"""
        cam = self.ren.GetActiveCamera()
        p, f, up = _np.array(cam.GetPosition()), _np.array(cam.GetFocalPoint()), _np.array(cam.GetViewUp())
        n = p - f
        n /= (_np.linalg.norm(n) or 1.0)
        x = _np.cross(up, n)
        x /= (_np.linalg.norm(x) or 1.0)
        return tuple(float(v) for v in n), tuple(float(v) for v in x)

    def view(self, name):
        cam = self.ren.GetActiveCamera()
        dirs = {
            "Vorne": ((0, -1, 0), (0, 0, 1)), "Hinten": ((0, 1, 0), (0, 0, 1)),
            "Oben": ((0, 0, 1), (0, 1, 0)), "Unten": ((0, 0, -1), (0, 1, 0)),
            "Links": ((-1, 0, 0), (0, 0, 1)), "Rechts": ((1, 0, 0), (0, 0, 1)),
            "Iso": ((1, -1, 0.8), (0, 0, 1)),
        }
        d, up = dirs[name]
        d, up = self._cw(d), self._cw(up)            # v7.4.3: the standard views follow a redefined Vorne / Oben
        cam.SetFocalPoint(0, 0, 0)
        cam.SetPosition(*d)
        cam.SetViewUp(*up)
        self.ren.ResetCamera()
        self.vtk.GetRenderWindow().Render()
        self.push_hist()

    def look_at(self, center, normal):
        """Camera perpendicular onto a plane."""
        cam = self.ren.GetActiveCamera()
        d = cam.GetDistance() or 500.0
        cam.SetFocalPoint(*center)
        cam.SetPosition(center[0] + normal[0] * d, center[1] + normal[1] * d, center[2] + normal[2] * d)
        up = (0, 0, 1) if abs(normal[2]) < 0.9 else (0, 1, 0)
        cam.SetViewUp(*up)
        self.ren.ResetCameraClippingRange()
        self.vtk.GetRenderWindow().Render()
        self.push_hist()

    def fit(self):
        self.ren.ResetCamera()
        self.vtk.GetRenderWindow().Render()
        self.push_hist()

    def set_parallel(self, on):
        self.ren.GetActiveCamera().SetParallelProjection(bool(on))
        self.ren.ResetCamera()
        self.vtk.GetRenderWindow().Render()


# --------------------------------------------------------------------------
# Profile picker (Inventor: Profil waehlen) - shows the closed regions of a
# sketch, click toggles a region.
# --------------------------------------------------------------------------
class RegionPicker(QWidget):
    changed = Signal()

    def __init__(self, builder):
        super().__init__()
        self.builder = builder
        self.setMinimumHeight(200)
        self.setMouseTracking(True)
        self.regs = []          # [(tris [(QPolygonF)], outline [((x,y),(x,y))], label (x,y), depth)]
        self.sel = set()
        self.hot = None
        self.bb = (0, 0, 1, 1)
        self.name = ""
        self.setToolTip("Profil anklicken = wählen / abwählen (wie in Inventor). Nicht gewählte Bereiche bleiben in der "
                        "Skizze für später.")

    def load(self, name, prof, new):
        self.name = name
        self.regs = []
        regions = self.builder.regions(name) if self.builder else []
        if regions:
            pl = SKM.cq_plane(self.builder.sketches[name][1]["plane"])
            loc = lambda v: (pl.toLocalCoords(v).x, pl.toLocalCoords(v).y)
            xs, ys = [], []
            for face, depth in regions:
                vs, tris = face.tessellate(0.2, 0.3)
                pts = [loc(v) for v in vs]
                polys = [QPolygonF([QPointF(*pts[a]), QPointF(*pts[b]), QPointF(*pts[c])]) for a, b, c in tris]
                segs = []
                for e in face.Edges():
                    n = 2 if e.geomType() == "LINE" else 24
                    q = [loc(e.positionAt(i / n)) for i in range(n + 1)]
                    segs += list(zip(q[:-1], q[1:]))
                big = max(tris, key=lambda t: abs((pts[t[1]][0] - pts[t[0]][0]) * (pts[t[2]][1] - pts[t[0]][1])
                                                  - (pts[t[2]][0] - pts[t[0]][0]) * (pts[t[1]][1] - pts[t[0]][1]))) if tris else None
                lab = ((pts[big[0]][0] + pts[big[1]][0] + pts[big[2]][0]) / 3,
                       (pts[big[0]][1] + pts[big[1]][1] + pts[big[2]][1]) / 3) if big else (0, 0)
                self.regs.append((polys, segs, lab, depth, abs(face.Area())))
                xs += [p[0] for p in pts]
                ys += [p[1] for p in pts]
            self.bb = (min(xs), min(ys), max(xs), max(ys))
        sel = M.Builder.parse_prof(prof)
        if str(prof).strip() == "-":
            self.sel = set()
        elif sel:
            self.sel = {i for i in sel if 0 < i <= len(self.regs)}
        elif new:
            self.sel = {1} if len(self.regs) == 1 else set()
        else:
            self.sel = {i + 1 for i, r in enumerate(self.regs) if r[3] % 2 == 0}
        self.update()
        self.changed.emit()

    def value(self):
        if not self.regs:
            return ""
        return ";".join(str(i) for i in sorted(self.sel)) if self.sel else "-"

    def set_all(self, on):
        self.sel = set(range(1, len(self.regs) + 1)) if on else set()
        self.update()
        self.changed.emit()

    def _xf(self):
        x0, y0, x1, y1 = self.bb
        w, h = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
        k = min((self.width() - 20) / w, (self.height() - 20) / h)
        ox = (self.width() - w * k) / 2 - x0 * k
        oy = (self.height() + h * k) / 2 + y0 * k
        return k, ox, oy

    def _hit(self, pos):
        k, ox, oy = self._xf()
        x, y = (pos.x() - ox) / k, (oy - pos.y()) / k
        p = QPointF(x, y)
        best = None
        for i, r in enumerate(self.regs):
            if any(poly.containsPoint(p, Qt.OddEvenFill) for poly in r[0]):
                if best is None or r[4] < self.regs[best][4]:
                    best = i
        return best

    def mouseMoveEvent(self, ev):
        h = self._hit(ev.position())
        if h != self.hot:
            self.hot = h
            self.update()

    def mousePressEvent(self, ev):
        h = self._hit(ev.position())
        if h is None:
            return
        n = h + 1
        self.sel ^= {n}
        self.update()
        self.changed.emit()

    def paintEvent(self, _e):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.Antialiasing)
        qp.fillRect(self.rect(), QColor(INV.T["sk_bg"]))
        if not self.regs:
            qp.setPen(QColor(INV.T["muted"]))
            qp.drawText(self.rect(), Qt.AlignCenter, "Skizze hat keine geschlossene Kontur")
            qp.end()
            return
        k, ox, oy = self._xf()
        X = lambda p: QPointF(ox + p[0] * k, oy - p[1] * k)
        for i, (polys, segs, lab, depth, area) in enumerate(self.regs):
            n = i + 1
            col = QColor("#ff9f0a") if n in self.sel else QColor("#55607a")
            col.setAlpha(170 if n in self.sel else (110 if self.hot == i else 60))
            path = QPainterPath()
            path.setFillRule(Qt.WindingFill)
            for poly in polys:
                path.addPolygon(QPolygonF([X((p.x(), p.y())) for p in poly]))
                path.closeSubpath()
            qp.fillPath(path.simplified(), col)
        qp.setPen(QPen(QColor(INV.T["sk_full"]), 1.4))
        for polys, segs, lab, depth, area in self.regs:
            for a, b in segs:
                qp.drawLine(X(a), X(b))
        f = QFont("Segoe UI", 9, QFont.Bold)
        qp.setFont(f)
        for i, (polys, segs, lab, depth, area) in enumerate(self.regs):
            c = X(lab)
            r = QRectF(c.x() - 11, c.y() - 9, 22, 18)
            qp.setPen(Qt.NoPen)
            qp.setBrush(QColor("#0a84ff") if (i + 1) in self.sel else QColor("#3c4860"))
            qp.drawRoundedRect(r, 9, 9)
            qp.setPen(QColor("white"))
            qp.drawText(r, Qt.AlignCenter, str(i + 1))
        qp.end()


# --------------------------------------------------------------------------
# Sheet metal: flange editor (click an edge = Lasche an/aus) and flat pattern
# --------------------------------------------------------------------------
class FlangeEditor(QWidget):
    changed = Signal()

    def __init__(self, builder):
        super().__init__()
        self.builder = builder
        self.pts = []
        self.fl = {}
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        self.pic = QWidget()
        self.pic.setMinimumHeight(190)
        self.pic.paintEvent = self._paint
        self.pic.mousePressEvent = self._click
        self.pic.setMouseTracking(True)
        self.pic.setToolTip("Kante anklicken = Lasche an / aus (wie Inventor: Kante wählen)")
        v.addWidget(self.pic)
        self.tab = QTableWidget(0, 5)
        self.tab.setHorizontalHeaderLabels(["Kante", "Seite, Länge", "Höhe außen", "Winkel °", "Richtung"])
        self.tab.verticalHeader().setVisible(False)
        self.tab.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tab.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.tab.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.tab.setMinimumHeight(120)
        self.tab.itemChanged.connect(self._edit)
        v.addWidget(self.tab)
        self.lab = QLabel("")
        self.lab.setStyleSheet("color:%s" % INV.T["muted"])
        self.lab.setWordWrap(True)
        v.addWidget(self.lab)

    def load(self, name, txt):
        self.pts = []
        if self.builder and name in getattr(self.builder, "sketches", {}):
            try:
                self.pts = SH.outline(self.builder.sketches[name][1])
                self.lab.setText("%d Kanten. Kante anklicken = Lasche an/aus. Höhe = Außenmaß ab Unterseite Blech." % len(self.pts))
            except SH.SheetError as e:
                self.lab.setText(str(e))
        else:
            self.lab.setText("Skizze noch nicht berechnet")
        self.fl = {k: v for k, v in SH.parse_flanges(txt).items() if 1 <= k <= len(self.pts)}
        self._fill()

    def _fill(self):
        self.tab.blockSignals(True)
        self.tab.setRowCount(0)
        info = SH.edge_info(self.pts) if self.pts else []
        for k in sorted(self.fl):
            r = self.tab.rowCount()
            self.tab.insertRow(r)
            it = QTableWidgetItem(str(k))
            it.setFlags(Qt.ItemIsEnabled)
            self.tab.setItem(r, 0, it)
            it = QTableWidgetItem("%s, %s mm" % (SH.side_name(info[k - 1][1]), num(info[k - 1][0])))
            it.setFlags(Qt.ItemIsEnabled)
            self.tab.setItem(r, 1, it)
            self.tab.setItem(r, 2, QTableWidgetItem(num(self.fl[k]["h"])))
            self.tab.setItem(r, 3, QTableWidgetItem(num(self.fl[k]["a"])))
            cb = QComboBox()
            cb.addItems(["oben", "unten"])
            cb.setCurrentText(self.fl[k]["dir"])
            cb.currentTextChanged.connect(lambda t_, kk=k: self._dir(kk, t_))
            self.tab.setCellWidget(r, 4, cb)
        self.tab.blockSignals(False)
        self.pic.update()
        self.changed.emit()

    def _dir(self, k, t_):
        self.fl[k]["dir"] = t_
        self.pic.update()
        self.changed.emit()

    def _edit(self, it):
        r, c = it.row(), it.column()
        k = int(self.tab.item(r, 0).text())
        try:
            val = float(it.text().replace(",", ".").replace("mm", "").strip())
        except ValueError:
            return
        self.fl[k]["h" if c == 2 else "a"] = val
        self.changed.emit()

    def value(self):
        return json.dumps({str(k): v for k, v in sorted(self.fl.items())})

    def _xf(self):
        xs = [p[0] for p in self.pts] or [0, 1]
        ys = [p[1] for p in self.pts] or [0, 1]
        w, h = max(max(xs) - min(xs), 1e-6), max(max(ys) - min(ys), 1e-6)
        W, H = self.pic.width(), self.pic.height()
        k = min((W - 70) / w, (H - 50) / h)
        ox = (W - w * k) / 2 - min(xs) * k
        oy = (H + h * k) / 2 + min(ys) * k
        return lambda p: QPointF(ox + p[0] * k, oy - p[1] * k)

    def _click(self, ev):
        if not self.pts:
            return
        X = self._xf()
        q = ev.position()
        best, bd = None, 1e9
        n = len(self.pts)
        for i in range(n):
            a, b = X(self.pts[i]), X(self.pts[(i + 1) % n])
            dx, dy = b.x() - a.x(), b.y() - a.y()
            L2 = dx * dx + dy * dy or 1
            t = max(0, min(1, ((q.x() - a.x()) * dx + (q.y() - a.y()) * dy) / L2))
            d = math.hypot(a.x() + t * dx - q.x(), a.y() + t * dy - q.y())
            if d < bd:
                best, bd = i + 1, d
        if bd > 18:
            return
        if best in self.fl:
            del self.fl[best]
        else:
            self.fl[best] = {"h": 30.0, "a": 90.0, "dir": "oben"}
        self._fill()

    def _paint(self, _e):
        qp = QPainter(self.pic)
        qp.setRenderHint(QPainter.Antialiasing)
        qp.fillRect(self.pic.rect(), QColor(INV.T["sk_bg"]))
        if not self.pts:
            qp.end()
            return
        X = self._xf()
        n = len(self.pts)
        qp.setBrush(QColor(85, 96, 122, 90))
        qp.setPen(Qt.NoPen)
        qp.drawPolygon(QPolygonF([X(p) for p in self.pts]))
        qp.setFont(QFont("Segoe UI", 8, QFont.Bold))
        for i in range(n):
            a, b = X(self.pts[i]), X(self.pts[(i + 1) % n])
            on = (i + 1) in self.fl
            qp.setPen(QPen(QColor("#ff9f0a") if on else QColor(INV.T["sk_full"]), 4 if on else 1.6))
            qp.drawLine(a, b)
            m = QPointF((a.x() + b.x()) / 2, (a.y() + b.y()) / 2)
            dx, dy = b.x() - a.x(), b.y() - a.y()
            L = math.hypot(dx, dy) or 1
            c = QPointF(m.x() + dy / L * 16, m.y() - dx / L * 16)     # outside (screen y flipped)
            r = QRectF(c.x() - 10, c.y() - 9, 20, 18)
            qp.setPen(Qt.NoPen)
            qp.setBrush(QColor("#0a84ff") if on else QColor("#3c4860"))
            qp.drawRoundedRect(r, 9, 9)
            qp.setPen(QColor("white"))
            qp.drawText(r, Qt.AlignCenter, str(i + 1))
        qp.end()


class FlatDialog(QDialog):
    """Abwicklung of a sheet metal part with bend table and export (DWG preselected)."""

    def __init__(self, win, name, info):
        super().__init__(win)
        self.win, self.name, self.info = win, name, info
        self.setWindowTitle("Abwicklung - %s" % name)
        self.resize(1000, 700)
        v = QVBoxLayout(self)
        self.view = QWidget()
        self.view.paintEvent = self._paint
        v.addWidget(self.view, 1)
        w, h = info["size"]
        mat = win.doc.meta.get("werkstoff", "")
        rho = win.doc.material()["rho"]
        head = QLabel("<b>%s</b> &nbsp; Blech t = %s mm &nbsp; %s &nbsp; | &nbsp; Abwicklung <b>%s x %s mm</b> &nbsp; "
                      "Fläche %s m² &nbsp; Masse %s kg &nbsp; K = %s%s" % (
                          name, num(info["t"]), mat, num(w), num(h), num(info["area"] / 1e6, 3),
                          num(info["area"] * info["t"] * rho * 1e-6, 2), num(info["k"], 2),
                          (" &nbsp; | &nbsp; %d Ausschnitt(e) in der Grundfläche" % info["holes"]) if info.get("holes") else ""))
        v.addWidget(head)
        t = QTableWidget(len(info["bends"]), 7)
        t.setHorizontalHeaderLabels(["Kante", "Seite", "Richtung", "Winkel", "Radius innen", "Lasche außen", "Biegezugabe"])
        t.verticalHeader().setVisible(False)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        for r, bd in enumerate(info["bends"]):
            for c, val in enumerate((str(bd["kante"]), bd["seite"], "AUF" if bd["richtung"] == "oben" else "AB",
                                     num(bd["winkel"]) + "°", num(bd["radius"]), num(bd["hoehe"]), num(bd["ba"], 2))):
                t.setItem(r, c, QTableWidgetItem(val))
        t.setFixedHeight(36 + 30 * max(1, len(info["bends"])))
        v.addWidget(t)
        hb = QHBoxLayout()
        b = QPushButton("Abwicklung speichern unter ...  (DWG, DXF, PDF, PNG, SVG)")
        b.setStyleSheet("background:#0a84ff; color:white; font-weight:bold;")
        b.clicked.connect(self.save)
        hb.addWidget(b)
        hb.addStretch(1)
        c = QPushButton("Schließen")
        c.clicked.connect(self.accept)
        hb.addWidget(c)
        v.addLayout(hb)

    FMTS = [("dwg", "AutoCAD DWG (*.dwg)"), ("dxf", "DXF für Laser / Kantbank (*.dxf)"), ("pdf", "PDF (*.pdf)"),
            ("png", "PNG (*.png)"), ("svg", "SVG (*.svg)")]

    def save(self):
        base = "%s_Abwicklung" % (self.win.doc.meta.get("zeichnungsnr") or self.name).replace(" ", "_")
        folder = os.path.dirname(self.win.doc.path) if self.win.doc.path else ""
        p, sel = QFileDialog.getSaveFileName(self, "Abwicklung speichern - Format wählen", os.path.join(folder, base + ".dwg"),
                                             ";;".join(t for _k, t in self.FMTS), self.FMTS[0][1])
        if not p:
            return
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        if ext not in [k for k, _t in self.FMTS]:
            ext = next((k for k, t in self.FMTS if t == sel), "dwg")
            p += "." + ext
        st = self.win.settings
        mat = self.win.doc.meta.get("werkstoff", "")
        try:
            SH.export_flat(self.info, p, self.name, mat, st.value("dwg_version", "R2018"), st.value("oda_path", "") or None)
            QMessageBox.information(self, "Gespeichert", p)
        except IO.IOError2 as e:
            alt = os.path.splitext(p)[0] + ".dxf"
            SH.export_flat(self.info, alt, self.name, mat)
            QMessageBox.warning(self, "DWG", "%s\n\nStatt DWG wurde %s gespeichert (gleicher Inhalt)." % (e, os.path.basename(alt)))
        except Exception as e:
            QMessageBox.critical(self, APP, str(e))

    def _paint(self, _e):
        qp = QPainter(self.view)
        qp.setRenderHint(QPainter.Antialiasing)
        qp.fillRect(self.view.rect(), QColor(INV.T["sk_bg"]))
        info = self.info
        x0, y0, x1, y1 = info["bbox"]
        W, H = self.view.width(), self.view.height()
        k = min((W - 120) / max(x1 - x0, 1), (H - 90) / max(y1 - y0, 1))
        ox = (W - (x1 - x0) * k) / 2 - x0 * k + 20
        oy = (H + (y1 - y0) * k) / 2 + y0 * k - 10
        X = lambda p: QPointF(ox + p[0] * k, oy - p[1] * k)
        qp.setPen(QPen(QColor(INV.T["sk_full"]), 1.6))
        for a, b in info["contour"]:
            qp.drawLine(X(a), X(b))
        for a, b, kind in info["bend_lines"]:
            pen = QPen(QColor("#ff453a") if kind == "Biegelinie" else QColor("#8e96a6"), 1)
            pen.setStyle(Qt.DashDotLine if kind == "Biegelinie" else Qt.DashLine)
            qp.setPen(pen)
            qp.drawLine(X(a), X(b))
        dim = QColor("#30d158")
        qp.setPen(QPen(dim, 1))
        qp.setFont(QFont("Segoe UI", 9))
        A, B = X((x0, y0)), X((x1, y1))
        yb = A.y() + 22
        qp.drawLine(QPointF(A.x(), yb), QPointF(B.x(), yb))
        qp.drawText(QRectF(A.x(), yb + 2, B.x() - A.x(), 16), Qt.AlignCenter, num(x1 - x0))
        xl = A.x() - 22
        qp.drawLine(QPointF(xl, A.y()), QPointF(xl, B.y()))
        qp.save()
        qp.translate(xl - 4, (A.y() + B.y()) / 2)
        qp.rotate(-90)
        qp.drawText(QRectF(-60, -16, 120, 16), Qt.AlignCenter, num(y1 - y0))
        qp.restore()
        bl = [x for x in info["bend_lines"] if x[2] == "Biegelinie"]
        qp.setPen(QColor("#ff9f0a"))
        for (a, b, _k), bd in zip(bl, info["bends"]):
            m = X(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
            qp.drawText(QPointF(m.x() + 4, m.y() - 4), "%s %s°" % ("AUF" if bd["richtung"] == "oben" else "AB", num(bd["winkel"])))
        qp.end()


# --------------------------------------------------------------------------
# Feature dialog
# --------------------------------------------------------------------------
def dim_menu_for(parent, line_edit, button, env):
    """Inventor 'Bemaßungen anzeigen / Liste der Parameter': existing dimensions and
    parameters; click inserts the value as number, submenu inserts the name (linked)."""
    win = parent
    while win is not None and not hasattr(win, "doc"):
        win = win.parent()
    params = list(getattr(getattr(win, "doc", None), "params", []) or [])
    m = QMenu(parent)
    if not params:
        a = m.addAction("Noch keine Maße vorhanden")
        a.setEnabled(False)
    groups = {}
    for p in params:
        groups.setdefault(p.get("comment") or "Parameter", []).append(p)
    link = QMenu("Als Parameter einfügen (verknüpft)", m)
    for grp, lst in groups.items():
        sec = m.addSection(grp)
        for p in lst:
            v = env.get(p["name"])
            if not isinstance(v, (int, float)):
                continue
            val = ("%.4f" % v).rstrip("0").rstrip(".").replace(".", ",")
            a = m.addAction("%s = %s" % (p["name"], val))
            a.triggered.connect(lambda _=False, t=val: (line_edit.insert(t), line_edit.setFocus()))
            b = link.addAction("%s  (%s)" % (p["name"], val))
            b.triggered.connect(lambda _=False, t=p["name"]: (line_edit.insert(t), line_edit.setFocus()))
    if params:
        m.addSeparator()
        m.addMenu(link)
    m.exec(button.mapToGlobal(button.rect().bottomLeft()))


class FeatureDialog(QDialog):
    def _dim_menu(self, w, b):
        dim_menu_for(self, w, b, self.env)

    def __init__(self, parent, feature, env, sketches=(), feats=()):
        super().__init__(parent)
        self.f = feature
        self.env = env
        self.preview = None
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(250)
        self._timer.timeout.connect(self._do_preview)
        spec = M.FEATURE_TYPES[feature["type"]]
        self.setWindowTitle("Feature: %s" % ui(feature["type"]))
        self.setMinimumWidth(480)
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.name = QLineEdit(feature["name"])
        form.addRow("Name", self.name)
        self.op = None
        if spec["solid"] and "fixed_op" not in spec:
            self.op = QComboBox()
            self.op.addItems([ui(o) for o in M.OPS])
            self.op.setCurrentIndex(M.OPS.index(feature.get("op", "Vereinigen")) if feature.get("op") in M.OPS else 0)
            self.op.setToolTip("Vereinigen: zum letzten Körper dazu. Neuer Körper: eigenes Teil der Schweißbaugruppe "
                               "(eigene Position in der Stückliste). Abziehen / Schnitt wirken auf alle Körper.")
            form.addRow("Operation", self.op)
        if feature["type"] in M.PRESETS:
            self.series = QComboBox()
            self.series.addItems(list(M.PRESETS[feature["type"]].keys()))
            self.preset = QComboBox()
            self.preset.setMaxVisibleItems(25)
            form.addRow("Reihe (Stahl / Aluminium)", self.series)
            form.addRow("Normprofil", self.preset)
            mat = str(parent.doc.meta.get("werkstoff", "")) if hasattr(parent, "doc") else ""
            if mat.startswith("Aluminium"):
                for i in range(self.series.count()):
                    if self.series.itemText(i).startswith("Aluminium"):
                        self.series.setCurrentIndex(i)
                        break
            self._fill_sizes()
            self.series.currentTextChanged.connect(lambda _t: self._fill_sizes())
            self.preset.currentTextChanged.connect(self._apply_preset)
        self.widgets = {}
        self.vals = {}
        for item in spec["params"]:
            key, label, kind, default = item[0], ui(item[1]), item[2], item[3]
            cur = feature["p"].get(key, default)
            if kind == "choice":
                w = QComboBox()
                w.addItems([ui(c) for c in item[4]])
                w.setCurrentIndex(item[4].index(cur) if cur in item[4] else 0)
                w._choices = item[4]
                form.addRow(label, w)
            elif kind in ("sketchref", "featref"):
                src = sketches if kind == "sketchref" else feats
                w = QComboBox()
                w.addItems(list(src))
                w._choices = list(src)
                if cur in w._choices:
                    w.setCurrentIndex(w._choices.index(cur))
                elif w._choices:
                    w.setCurrentIndex(len(w._choices) - 1)
                form.addRow(label, w)
            elif kind == "planeref":
                ch = ["XY", "XZ", "YZ"]
                pdoc = getattr(parent, "doc", None)
                if pdoc is not None:
                    for x in pdoc.features:
                        if x is feature or x["name"] == feature["name"]:
                            break
                        if x["type"] == "Arbeitsebene":
                            ch.append(x["name"])
                if feature.get("plane"):
                    ch.append("Flaeche")
                if cur and cur not in ch:
                    ch.append(cur)
                w = QComboBox()
                w.addItems([ui(c) for c in ch])
                w._choices = ch
                w.setCurrentIndex(ch.index(cur) if cur in ch else 0)
                form.addRow(label, w)
            elif kind == "prof":
                w = QComboBox()
                w.setMaxVisibleItems(25)
                w._choices = []
                w._cur = cur
                form.addRow(label, w)
            elif kind == "flanges":
                w = FlangeEditor(getattr(parent, "builder", None))
                w._cur = cur
                form.addRow(label, w)
            elif kind == "regions":
                box = QWidget()
                vb = QVBoxLayout(box)
                vb.setContentsMargins(0, 0, 0, 0)
                w = RegionPicker(getattr(parent, "builder", None))
                vb.addWidget(w)
                hb = QHBoxLayout()
                lab_r = QLabel()
                lab_r.setStyleSheet("color:%s" % INV.T["muted"])
                hb.addWidget(lab_r, 1)
                for t_, on in (("Alle", True), ("Keins", False)):
                    b_ = QPushButton(t_)
                    b_.clicked.connect(lambda _=False, o=on, ww=w: ww.set_all(o))
                    hb.addWidget(b_)
                vb.addLayout(hb)
                w._lab = lab_r
                w._cur = cur
                form.addRow(label, box)
            elif kind == "bool":
                w = QCheckBox()
                w.setChecked(str(cur) in ("1", "True", "true"))
                form.addRow(label, w)
            else:
                w = QLineEdit(str(cur))
                if kind == "expr":
                    row = QWidget()
                    hl = QHBoxLayout(row)
                    hl.setContentsMargins(0, 0, 0, 0)
                    hl.addWidget(w, 3)
                    bm = QToolButton()
                    bm.setText("▾")
                    bm.setToolTip("Vorhandenes Maß einfügen (Wert als Zahl, oder als Parameter verknüpft)")
                    bm.clicked.connect(lambda _=False, ww=w, bb=bm: self._dim_menu(ww, bb))
                    hl.addWidget(bm)
                    lv = QLabel()
                    lv.setMinimumWidth(90)
                    hl.addWidget(lv, 1)
                    self.vals[key] = lv
                    w.textChanged.connect(lambda _t, k=key: self._check(k))
                    form.addRow(label, row)
                else:
                    form.addRow(label, w)
            w._kind = kind
            self.widgets[key] = w
        lay.addLayout(form)
        fe = self.widgets.get("fl")
        if fe is not None and getattr(fe, "_kind", "") == "flanges":
            skw2 = self.widgets.get("sk")
            skn2 = lambda: skw2._choices[skw2.currentIndex()] if skw2 is not None and skw2._choices else ""
            fe.load(skn2(), fe._cur)
            fe.changed.connect(lambda: self._timer.start())
            if skw2 is not None:
                skw2.currentIndexChanged.connect(lambda _i: fe.load(skn2(), "{}"))
        rp = self.widgets.get("prof")
        if rp is not None and getattr(rp, "_kind", "") == "regions":
            is_new = not (hasattr(parent, "doc") and any(x is feature for x in parent.doc.features))
            rp.changed.connect(self._regions_changed)
            skw = self.widgets.get("sk")
            skn = lambda: skw._choices[skw.currentIndex()] if skw is not None and skw._choices else ""
            rp.load(skn(), rp._cur, is_new)
            if skw is not None:
                skw.currentIndexChanged.connect(lambda _i: rp.load(skn(), "", True))
        if "size" in self.widgets and getattr(self.widgets["size"], "_kind", "") == "prof":
            self._fill_prof()
            self.widgets["ptype"].currentIndexChanged.connect(lambda _i: self._fill_prof())
        self.l_prev = QLabel("")
        self.l_prev.setWordWrap(True)
        lay.addWidget(self.l_prev)
        hint = QLabel("Alle Maße in mm. Ausdrücke erlaubt, z.B.  L/2-20  oder  B+2*t   (Parameter aus Tabelle fx)")
        hint.setStyleSheet("color:#8e96a6")
        lay.addWidget(hint)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        for k in self.vals:
            self._check(k)
        for w in self.widgets.values():
            if isinstance(w, QComboBox):
                w.currentIndexChanged.connect(lambda _i: self._timer.start())
            elif isinstance(w, QCheckBox):
                w.toggled.connect(lambda _o: self._timer.start())
            elif isinstance(w, (RegionPicker, FlangeEditor)):
                pass                                   # connected separately
            else:
                w.textChanged.connect(lambda _t: self._timer.start())
        if self.op:
            self.op.currentIndexChanged.connect(lambda _i: self._timer.start())

    def _regions_changed(self):
        rp = self.widgets["prof"]
        n = len(rp.regs)
        if not n:
            rp._lab.setText("")
        elif not rp.sel:
            rp._lab.setText("Profil anklicken (%d Bereiche in der Skizze)" % n)
        else:
            rp._lab.setText("Gewählt: %s von %d - Rest bleibt für später"
                            % (", ".join(str(i) for i in sorted(rp.sel)), n))
        self._timer.start()

    def accept(self):
        rp = self.widgets.get("prof")
        if rp is not None and getattr(rp, "_kind", "") == "regions" and rp.regs and not rp.sel:
            QMessageBox.information(self, APP, "Bitte mindestens ein Profil anklicken.")
            return
        super().accept()

    def set_preview(self, fn):
        """fn(feature dict) -> error text or ''. Shows the result live in the 3D view."""
        self.preview = fn
        self._timer.start()

    def _do_preview(self):
        if not self.preview:
            return
        g = json.loads(json.dumps(self.f))
        self.apply(g)
        try:
            err = self.preview(g)
        except Exception as e:
            err = str(e)
        if err:
            self.l_prev.setText("Vorschau: " + ui(err))
            self.l_prev.setStyleSheet("color:#ff453a")
        else:
            self.l_prev.setText("Vorschau im 3D-Fenster aktuell")
            self.l_prev.setStyleSheet("color:#30d158")

    def _fill_prof(self):
        w = self.widgets["size"]
        pt = self.widgets["ptype"]._choices[self.widgets["ptype"].currentIndex()]
        names = list(PROF.flat(pt).keys())
        mat = str(getattr(self.parent(), "doc", None).meta.get("werkstoff", "")) if hasattr(self.parent(), "doc") else ""
        if mat.startswith("Aluminium"):
            names = [n for n in names if n.startswith("Aluminium")] + [n for n in names if not n.startswith("Aluminium")]
        w.blockSignals(True)
        w.clear()
        w.addItems(names)
        w._choices = names
        if w._cur in names:
            w.setCurrentIndex(names.index(w._cur))
        w.blockSignals(False)

    def _fill_sizes(self):
        self.preset.blockSignals(True)
        self.preset.clear()
        self.preset.addItem("- frei -")
        self.preset.addItems(list(M.PRESETS[self.f["type"]].get(self.series.currentText(), {}).keys()))
        self.preset.blockSignals(False)

    def _apply_preset(self, name):
        p = M.PRESETS.get(self.f["type"], {}).get(self.series.currentText(), {}).get(name)
        if not p:
            return
        for k, v in p.items():
            if k in self.widgets:
                self.widgets[k].setText(v)

    def _check(self, key):
        w, lv = self.widgets[key], self.vals[key]
        try:
            v = M.evaluate(w.text(), self.env)
            lv.setText("= " + num(v, 3).rstrip("0").rstrip(","))
            lv.setStyleSheet("color:#30d158")
        except Exception:
            lv.setText("Fehler")
            lv.setStyleSheet("color:#ff453a")

    def apply(self, target=None):
        f = self.f if target is None else target
        f["name"] = self.name.text().strip() or f["type"]
        if self.op:
            f["op"] = M.OPS[self.op.currentIndex()]
        for k, w in self.widgets.items():
            if w._kind in ("choice", "sketchref", "featref", "prof", "planeref"):
                f["p"][k] = w._choices[w.currentIndex()] if w._choices else ""
            elif w._kind == "bool":
                f["p"][k] = "1" if w.isChecked() else "0"
            elif w._kind in ("regions", "flanges"):
                f["p"][k] = w.value()
            else:
                f["p"][k] = w.text().strip()


# --------------------------------------------------------------------------
# Beam calculator
# --------------------------------------------------------------------------
class BeamDialog(QDialog):
    def __init__(self, parent, doc, env):
        super().__init__(parent)
        self.doc, self.env = doc, env
        self.setWindowTitle("Trägerrechner (Physik) - %s" % APP)
        self.resize(1150, 740)
        self.items = [(i, f) for i, f in enumerate(doc.features)
                      if M.FEATURE_TYPES[f["type"]].get("profile")]
        main = QHBoxLayout(self)
        left = QFormLayout()
        self.feat = QComboBox()
        for i, f in self.items:
            self.feat.addItem("%s  (%s)" % (f["name"], f["type"]))
        self.feat.addItem("- Profil frei wählen -")
        self.ptype = QComboBox()
        self.ptype.addItems([t for t, s in M.FEATURE_TYPES.items() if s.get("profile")])
        self.preset = QComboBox()
        self.mat = QComboBox()
        _m = doc.meta.get("werkstoff", M.DEFAULT_MATERIAL)
        _ok = lambda k: k in M.MATERIALS and M.MATERIALS[k]["E"] and M.MATERIALS[k]["fy"]    # v6.0.0: only materials with E and strength
        if M.MAT is not None:
            M.MAT.fill_combo(self.mat, M.MATERIALS, _m if _ok(_m) else M.DEFAULT_MATERIAL, usable_only=True)
        else:
            self.mat.addItems([k for k in M.MATERIALS if _ok(k)])
            self.mat.setCurrentText(_m if _ok(_m) else M.DEFAULT_MATERIAL)
        self.sup = QComboBox()
        self.sup.addItems([ui(s) for s in M.SUPPORTS])
        self.L = self._spin(1000, 1, 100000, " mm")
        self.F = self._spin(1.0, 0, 10000, " kN", 3)
        self.q = self._spin(0.0, 0, 10000, " kN/m", 3)
        self.axis = QComboBox()
        self.axis.addItems(["um lokale x-Achse (Last in Profil-y)", "um lokale y-Achse (Last in Profil-x)"])
        self.sw = QCheckBox("Eigengewicht berücksichtigen")
        self.sw.setChecked(True)
        self.gm = self._spin(1.0, 0.5, 3, "", 2)
        self.fl = self._spin(300, 50, 1000, "", 0)
        for lab, w in (("Bauteil", self.feat), ("Profiltyp (frei)", self.ptype),
                       ("Normprofil (frei)", self.preset), ("Werkstoff", self.mat),
                       ("Lagerung", self.sup), ("Spannweite / Kraglänge L", self.L),
                       ("Einzellast F (Mitte / Ende)", self.F), ("Streckenlast q", self.q),
                       ("Biegeachse", self.axis), ("", self.sw), ("Teilsicherheit γM", self.gm),
                       ("Durchbiegungsgrenze L /", self.fl)):
            left.addRow(lab, w)
        b = QPushButton("Berechnen")
        b.clicked.connect(self.calc)
        left.addRow(b)
        self.out = QTextBrowser()
        lw = QWidget()
        lv = QVBoxLayout(lw)
        lv.addLayout(left)
        lv.addWidget(self.out, 1)
        lw.setFixedWidth(450)
        main.addWidget(lw)
        import matplotlib
        matplotlib.rcParams.update({"font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8})
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
        self.fig = Figure(figsize=(7, 6), facecolor="#1b202b")
        self.canvas = FigureCanvasQTAgg(self.fig)
        main.addWidget(self.canvas, 1)
        self.ptype.currentTextChanged.connect(self._fill_presets)
        self.feat.currentIndexChanged.connect(self._feat_changed)
        self._fill_presets(self.ptype.currentText())
        self._feat_changed()
        self.calc()

    def _spin(self, val, lo, hi, suffix, dec=1):
        s = QDoubleSpinBox()
        s.setRange(lo, hi)
        s.setDecimals(dec)
        s.setValue(val)
        s.setSuffix(suffix)
        return s

    def _fill_presets(self, t):
        self.preset.clear()
        self.preset.addItems(list(M.PROF.flat(t).keys()))
        self.preset.setMaxVisibleItems(25)

    def _feat_changed(self):
        idx = self.feat.currentIndex()
        free = idx >= len(self.items)
        self.ptype.setEnabled(free)
        self.preset.setEnabled(free)
        if not free:
            try:
                v = M.Builder(self.doc)._values(self.items[idx][1], self.env)
                self.L.setValue(v["L"])
            except Exception:
                pass

    def _section(self):
        idx = self.feat.currentIndex()
        if idx < len(self.items):
            f = self.items[idx][1]
            return f["type"], f["name"], M.Builder(self.doc)._values(f, self.env)
        t = self.ptype.currentText()
        f = M.Document.new_feature(t)
        f["p"].update(M.PROF.flat(t).get(self.preset.currentText(), {}))
        return t, self.preset.currentText(), M.Builder(self.doc)._values(f, {})

    def calc(self):
        try:
            t, name, v = self._section()
            sec = M.section_properties(t, v)
            mat = M.MATERIALS[self.mat.currentText()]
            sup = M.SUPPORTS[self.sup.currentIndex()]
            L = self.L.value()
            F = self.F.value() * 1000.0
            q = self.q.value()
            ax = "x" if self.axis.currentIndex() == 0 else "y"
            r = M.beam_check(sec, L, mat, sup, F, q, ax, self.sw.isChecked(),
                             self.gm.value(), self.fl.value())
        except Exception as e:
            self.out.setHtml("<b style='color:#ff453a'>Fehler:</b> %s" % e)
            return

        def ok(u):
            c = "#30d158" if u <= 1.0 else "#ff453a"
            return "<b style='color:%s'>%s %%  %s</b>" % (c, num(u * 100, 1), "OK" if u <= 1 else "NICHT OK")
        rows = [
            ("Querschnitt A", "%s cm²" % num(sec["A"] / 100)),
            ("I<sub>x</sub> / I<sub>y</sub>", "%s / %s cm⁴" % (num(sec["Ix"] / 1e4), num(sec["Iy"] / 1e4))),
            ("W<sub>x</sub> / W<sub>y</sub>", "%s / %s cm³" % (num(sec["Wx"] / 1e3), num(sec["Wy"] / 1e3))),
            ("Metergewicht", "%s kg/m" % num(sec["A"] * mat["rho"] * 1e-3)),
            None,
            ("q gesamt (inkl. g)", "%s kN/m" % num(r["q_total"], 3)),
            ("M<sub>max</sub>", "%s kNm" % num(r["M_Nmm"] / 1e6, 3)),
            ("V<sub>max</sub> / Auflagerkraft", "%s kN" % num(r["V_N"] / 1e3, 3)),
            ("σ<sub>max</sub> = M/W", "%s N/mm²" % num(r["sigma"], 1)),
            ("σ<sub>Rd</sub> = f<sub>y</sub>/γM", "%s N/mm²" % num(r["sigma_rd"], 1)),
            ("Ausnutzung Spannung", ok(r["util_sigma"])),
            ("f<sub>max</sub>", "%s mm" % num(r["f_mm"], 2)),
            ("f<sub>zul</sub>", "%s mm" % num(r["f_limit"], 2)),
            ("Ausnutzung Durchbiegung", ok(r["util_f"])),
            ("τ<sub>mittel</sub> = V/A", "%s N/mm²" % num(r["tau_mean"], 1)),
        ]
        html = "<h3>%s - %s</h3><table cellpadding=2>" % (name, ui(sup.split(" (")[0]))
        for row in rows:
            html += "<tr><td colspan=2><hr></td></tr>" if row is None else \
                "<tr><td>%s</td><td align=right>%s</td></tr>" % row
        html += ("</table><p style='color:#8e96a6;font-size:9pt'>Vereinfachter Nachweis nach Balkentheorie "
                 "(elastisch, ohne Stabilität/Kippen/Beulen, ohne Schweißnähte). Ersetzt keine prüffähige Statik.</p>")
        self.out.setHtml(html)
        xs, Ms, ws = M.beam_curves(L, mat["E"], r["I"], sup, F, r["q_total"])
        self.fig.clear()
        fg = "#e8ecf3"
        axs = [self.fig.add_subplot(311), self.fig.add_subplot(312), self.fig.add_subplot(313)]
        for a in axs:
            a.set_facecolor("#232a38")
            a.tick_params(colors=fg)
            for sp in a.spines.values():
                sp.set_color("#46506a")
            a.yaxis.label.set_color(fg)
            a.xaxis.label.set_color(fg)
            a.title.set_color(fg)
        a1, a2, a3 = axs
        a1.plot([0, L], [0, 0], color=fg, lw=4)
        if sup.startswith("Einfeld"):
            for x in (0, L):
                a1.plot([x - L * 0.02, x, x + L * 0.02, x - L * 0.02], [-0.3, 0, -0.3, -0.3], color=fg)
            fx = L / 2
        else:
            a1.plot([0, 0], [-0.5, 0.5], color=fg, lw=6)
            fx = L
        if F:
            a1.annotate("F", xy=(fx, 0.05), xytext=(fx, 0.8), ha="center", color="#ff9f0a",
                        arrowprops=dict(arrowstyle="->", lw=1.5, color="#ff9f0a"))
        if r["q_total"] > 0:
            for i in range(11):
                x = L * i / 10
                a1.annotate("", xy=(x, 0.05), xytext=(x, 0.45),
                            arrowprops=dict(arrowstyle="->", lw=0.7, color="#8e96a6"))
            a1.text(L * 0.02, 0.5, "q", color="#8e96a6")
        a1.set_ylim(-0.8, 1.1)
        a1.set_xlim(-L * 0.05, L * 1.05)
        a1.axis("off")
        a1.set_title("System")
        a2.fill_between(xs, [m / 1e6 for m in Ms], color="#ff453a", alpha=0.35)
        a2.plot(xs, [m / 1e6 for m in Ms], color="#ff453a")
        a2.set_ylabel("M [kNm]")
        a2.invert_yaxis()
        a2.grid(alpha=0.2)
        a3.plot(xs, [-w for w in ws], color="#0a84ff")
        a3.axhline(0, color=fg, lw=0.8)
        a3.set_ylabel("Biegelinie [mm]")
        a3.set_xlabel("x [mm]")
        a3.grid(alpha=0.2)
        self.fig.subplots_adjust(left=0.13, right=0.97, top=0.95, bottom=0.08, hspace=0.45)
        self.canvas.draw()


# --------------------------------------------------------------------------
# Converter / settings / phone / PA Rechnung dialogs
# --------------------------------------------------------------------------
# colours close to common RAL shades and bare metals (screen values, not a colour reference)
COLOR_TABLE = [
    ("RAL 9016 Verkehrsweiß", "#f1f0ea"), ("RAL 9010 Reinweiß", "#f1ece1"), ("RAL 9002 Grauweiß", "#d7d5cb"),
    ("RAL 7035 Lichtgrau", "#c5c7c4"), ("RAL 9006 Weißaluminium", "#a1a1a0"), ("RAL 9007 Graualuminium", "#878581"),
    ("RAL 7016 Anthrazitgrau", "#383e42"), ("RAL 7024 Graphitgrau", "#45494e"), ("RAL 9005 Tiefschwarz", "#0e0e10"),
    ("RAL 3000 Feuerrot", "#a72920"), ("RAL 3020 Verkehrsrot", "#c1121c"), ("RAL 3003 Rubinrot", "#8d1d2c"),
    ("RAL 2004 Reinorange", "#e25303"), ("RAL 1023 Verkehrsgelb", "#f7b500"), ("RAL 1021 Rapsgelb", "#eec900"),
    ("RAL 1015 Hellelfenbein", "#e6d2b5"), ("RAL 6018 Gelbgrün", "#61993b"), ("RAL 6002 Laubgrün", "#325928"),
    ("RAL 6005 Moosgrün", "#114232"), ("RAL 5012 Lichtblau", "#0089b6"), ("RAL 5015 Himmelblau", "#007cb0"),
    ("RAL 5010 Enzianblau", "#004f7c"), ("RAL 5002 Ultramarinblau", "#00387b"), ("RAL 8017 Schokoladenbraun", "#442f29"),
    ("Stahl blank", "#9aa0a8"), ("Edelstahl gebürstet", "#c3c7cc"), ("Aluminium natur", "#d0d3d6"),
    ("Verzinkt", "#aeb4b9"), ("Messing", "#c9a544"), ("Kupfer", "#b9703e"),
]


class ColorDialog(QDialog):
    """Pick a colour for the body or the selected faces / edges: table, own colour, remove."""

    def __init__(self, parent, what, current, settings):
        super().__init__(parent)
        self.settings = settings
        self.result_color = None
        self.setWindowTitle("Farbe - %s" % APP)
        v = QVBoxLayout(self)
        self.l_what = QLabel("Farbe für: <b>%s</b>%s" % (what, ("   (jetzt %s)" % current) if current else "   (jetzt ohne eigene Farbe)"))
        v.addWidget(self.l_what)
        grid = QGridLayout()
        grid.setSpacing(4)
        self.swatches = []
        last = [c for c in str(settings.value("farben_zuletzt", "") or "").split(",") if M.hex_rgb(c)][:6]
        items = list(COLOR_TABLE) + [("Zuletzt benutzt", c) for c in last]
        for i, (name, hx) in enumerate(items):
            b = QPushButton()
            b.setFixedSize(92, 34)
            r, g, bl = [int(255 * x) for x in M.hex_rgb(hx)]
            dark = (0.299 * r + 0.587 * g + 0.114 * bl) < 140
            short = name.replace("RAL ", "").split(" ")[0] if name.startswith("RAL") else name.split(" ")[0]
            b.setText(short if name != "Zuletzt benutzt" else hx)
            b.setToolTip("%s  %s" % (name, hx))
            b.setStyleSheet("QPushButton{background:%s;color:%s;border:1px solid #5a6270;border-radius:3px;font-size:11px;}"
                            "QPushButton:hover{border:2px solid #0a84ff;}" % (hx, "#ffffff" if dark else "#000000"))
            b.clicked.connect(lambda _=False, h=hx: self._take(h))
            grid.addWidget(b, i // 6, i % 6)
            self.swatches.append(b)
        v.addLayout(grid)
        hint = QLabel("Die Zahlen sind RAL-Nummern - am Bildschirm nur annähernd, kein Farbmuster. Zeiger auf ein Feld zeigt den Namen.")
        hint.setStyleSheet("color:#8e96a6")
        hint.setWordWrap(True)
        v.addWidget(hint)
        row = QHBoxLayout()
        self.b_own = QPushButton("Eigene Farbe ...")
        self.b_own.clicked.connect(self._own)
        self.b_del = QPushButton("Farbe entfernen")
        self.b_del.setEnabled(bool(current))
        self.b_del.clicked.connect(lambda: self._take(None))
        self.b_cancel = QPushButton("Abbrechen")
        self.b_cancel.clicked.connect(self.reject)
        row.addWidget(self.b_own)
        row.addWidget(self.b_del)
        row.addStretch(1)
        row.addWidget(self.b_cancel)
        v.addLayout(row)
        self._current = current

    def _own(self):
        c = QColorDialog.getColor(QColor(self._current or "#3c78c8"), self, "Eigene Farbe", QColorDialog.DontUseNativeDialog)
        if c.isValid():
            self._take(c.name())

    def _take(self, hx):
        self.result_color = hx
        if hx:
            last = [c for c in str(self.settings.value("farben_zuletzt", "") or "").split(",") if c and c != hx]
            if hx not in [c for _n, c in COLOR_TABLE]:
                self.settings.setValue("farben_zuletzt", ",".join([hx] + last[:5]))
        self.accept()


class ConvertDialog(QDialog):
    def __init__(self, parent, settings):
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("Datei umwandeln - %s" % APP)
        self.setMinimumWidth(620)
        f = QFormLayout(self)
        row = QHBoxLayout()
        self.src = QLineEdit()
        b = QPushButton("...")
        b.clicked.connect(self._browse)
        row.addWidget(self.src)
        row.addWidget(b)
        rw = QWidget()
        rw.setLayout(row)
        f.addRow("Quelldatei", rw)
        self.dst = QComboBox()
        f.addRow("Zielformat", self.dst)
        self.ver = QComboBox()
        self.ver.addItems(IO.DWG_VERSIONS)
        self.ver.setCurrentText(settings.value("dwg_version", "R2018"))
        f.addRow("DWG-Version", self.ver)
        info = QLabel("3D: STEP, IGES, STL, BREP, Inventor IPT → STEP, IGES, STL, BREP, 3MF, AMF, VRML\n"
                      "2D: DWG, DXF → DWG, DXF, PDF, SVG, PNG\n"
                      "DWG lesen (2000 bis 2018) und schreiben ist eingebaut. Inventor-Bauteile (IPT) werden\n"
                      "direkt gelesen, Baugruppen (IAM) über Datei > Öffnen. SolidWorks-Dateien bitte als STEP speichern.")
        info.setStyleSheet("color:#8e96a6")
        f.addRow(info)
        b2 = QPushButton("Umwandeln ...")
        b2.clicked.connect(self._run)
        f.addRow(b2)
        self.src.textChanged.connect(self._fill)

    def _browse(self):
        p, _ = QFileDialog.getOpenFileName(self, "Quelldatei", "",
                                           IO.FILTER_ALL_IN + ";;Alle Dateien (*)")
        if p:
            self.src.setText(p)

    def _fill(self, path):
        self.dst.clear()
        e = IO.ext_of(path)
        if e in IO.IN_3D:
            self.dst.addItems(["step", "iges", "stl", "brep", "3mf", "amf", "wrl"])
        elif e in IO.IN_2D:
            self.dst.addItems(["dwg", "dxf", "pdf", "svg", "png"])

    def _run(self):
        src = self.src.text().strip()
        if not os.path.isfile(src) or not self.dst.count():
            try:
                IO.check_supported(src)
                QMessageBox.information(self, APP, "Bitte eine unterstützte Quelldatei wählen.")
            except IO.IOError2 as e:
                QMessageBox.warning(self, APP, str(e))
            return
        ext = self.dst.currentText()
        base = os.path.splitext(src)[0] + "." + ext
        dst, _ = QFileDialog.getSaveFileName(self, "Speichern unter", base, "%s (*.%s)" % (ext.upper(), ext))
        if not dst:
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            IO.convert(src, dst, self.ver.currentText(), self.settings.value("oda_path", "") or None)
            QApplication.restoreOverrideCursor()
            QMessageBox.information(self, APP, "Umgewandelt:\n%s" % dst)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, APP, str(e))


class SettingsDialog(QDialog):
    def __init__(self, parent, settings):
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("Einstellungen - %s" % APP)
        self.setMinimumWidth(620)
        f = QFormLayout(self)
        row = QHBoxLayout()
        self.oda = QLineEdit(settings.value("oda_path", ""))
        self.oda.setPlaceholderText("leer = automatisch suchen")
        b = QPushButton("...")
        b.clicked.connect(self._browse)
        row.addWidget(self.oda)
        row.addWidget(b)
        rw = QWidget()
        rw.setLayout(row)
        eng = IO.dwg_engine(self.oda.text() or None)
        le = QLabel(eng)
        le.setStyleSheet("color:%s; font-weight:bold;" % ("#ff453a" if eng == "nicht gefunden" else "#30d158"))
        f.addRow("DWG lesen / speichern", le)
        f.addRow("ODA File Converter (optional)", rw)
        found = IO.find_oda(self.oda.text() or None)
        lab = QLabel("gefunden: %s - wird bevorzugt (DWG bis 2018)" % found if found else
                     "nicht nötig - DWG ist eingebaut. Nur falls du DWG neuer als 2000 brauchst.")
        lab.setStyleSheet("color:#8e96a6")
        lab.setWordWrap(True)
        f.addRow("", lab)
        self.ver = QComboBox()
        self.ver.addItems(IO.DWG_VERSIONS)
        self.ver.setCurrentText(settings.value("dwg_version", "R2018"))
        f.addRow("DWG-Version (nur mit ODA)", self.ver)
        self.port = QSpinBox()
        self.port.setRange(1024, 65000)
        self.port.setValue(int(settings.value("mobile_port", 8765)))
        f.addRow("Port Handy-Schnittstelle", self.port)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self._ok)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def _browse(self):
        p, _ = QFileDialog.getOpenFileName(self, "ODAFileConverter.exe", "", "Programme (*.exe);;Alle Dateien (*)")
        if p:
            self.oda.setText(p)

    def _ok(self):
        self.settings.setValue("oda_path", self.oda.text().strip())
        self.settings.setValue("dwg_version", self.ver.currentText())
        self.settings.setValue("mobile_port", self.port.value())
        self.accept()


class QrWidget(QWidget):
    def __init__(self, text=""):
        super().__init__()
        self.m = None
        self.setFixedSize(260, 260)
        self.set_text(text)

    def set_text(self, text):
        self.m = None
        if text:
            try:
                import qrcode
                q = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
                q.add_data(text)
                q.make(fit=True)
                self.m = q.get_matrix()
            except Exception:
                self.m = None
        self.update()

    def paintEvent(self, _e):
        qp = QPainter(self)
        qp.fillRect(self.rect(), QColor("#ffffff"))
        if not self.m:
            qp.setPen(QColor("#000000"))
            qp.drawText(self.rect(), Qt.AlignCenter, "QR-Code nicht verfügbar\n(Modul 'qrcode' fehlt)\nBitte Adresse eintippen")
            return
        n = len(self.m)
        s = self.width() / n
        qp.setPen(Qt.NoPen)
        qp.setBrush(QColor("#000000"))
        for y, row in enumerate(self.m):
            for x, v in enumerate(row):
                if v:
                    qp.drawRect(QRectF(x * s, y * s, s + 0.5, s + 0.5))


IOS_APP_PAGE = "https://github.com/peterkloepple/test/releases/tag/pacad-ios-latest"


class MobileDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setWindowTitle("Handy-Schnittstelle - %s" % APP)
        lay = QVBoxLayout(self)
        self.lab = QLabel()
        self.lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.lab.setWordWrap(True)
        self.qr = QrWidget()
        lay.addWidget(QLabel("<b>PA CAD am Handy / Tablet</b><br>Handy und PC müssen im selben WLAN sein. "
                             "QR-Code mit der Kamera scannen oder die Adresse im Browser eintippen.<br>"
                             "Am Handy: 3D-Ansicht drehen/zoomen, Parameter ändern (Bauteil wird am PC neu berechnet), "
                             "Zeichnung ansehen und als PDF laden, STEP/STL laden, Physik und Stückliste."))
        lay.addWidget(self.qr, 0, Qt.AlignHCenter)
        lay.addWidget(self.lab)
        hb = QHBoxLayout()
        self.b_start = QPushButton()
        self.b_start.clicked.connect(self.toggle)
        b_open = QPushButton("Im Browser am PC testen")
        b_open.clicked.connect(lambda: self.win.mobile.running() and
                               QDesktopServices.openUrl(QUrl(self.win.mobile.url().replace(LK.local_ip(), "127.0.0.1"))))
        hb.addWidget(self.b_start)
        hb.addWidget(b_open)
        lay.addLayout(hb)
        hb2 = QHBoxLayout()
        b_app = QPushButton("iPhone-App laden ...")
        b_app.setToolTip("Öffnet die Download-Seite der iPhone-App PA CAD (Datei PACAD_iOS.ipa, Installation mit Sideloadly)")
        b_app.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(IOS_APP_PAGE)))
        b_tok = QPushButton("Neuer Zugriffscode")
        b_tok.setToolTip("Vergibt einen neuen Zugriffscode - alle Handys müssen den QR-Code danach neu scannen")
        b_tok.clicked.connect(self.new_token)
        hb2.addWidget(b_app)
        hb2.addWidget(b_tok)
        lay.addLayout(hb2)
        note = QLabel("Falls das Handy keine Verbindung bekommt: Windows-Firewall-Abfrage mit "
                      "\"Zugriff zulassen\" (privates Netzwerk) bestätigen.\nDer Link enthält einen Zugriffscode; "
                      "ohne ihn bekommt niemand im Netz Zugriff. Der Code bleibt gleich, bis du einen neuen vergibst - "
                      "die iPhone-App bleibt so verbunden.")
        note.setStyleSheet("color:#8e96a6")
        note.setWordWrap(True)
        lay.addWidget(note)
        self.refresh()

    def toggle(self):
        try:
            if self.win.mobile.running():
                self.win.mobile.stop()
            else:
                self.win.mobile.port = int(self.win.settings.value("mobile_port", 8765))
                self.win.mobile.start()
        except Exception as e:
            QMessageBox.warning(self, APP, "Server konnte nicht starten:\n%s" % e)
        self.refresh()
        self.win.update_mobile_status()

    def new_token(self):
        import secrets as _secrets
        tok = _secrets.token_hex(4)
        self.win.settings.setValue("mobile_token", tok)
        self.win.mobile.token = tok
        self.refresh()
        self.win.update_mobile_status()

    def refresh(self):
        on = self.win.mobile.running()
        self.b_start.setText("Schnittstelle stoppen" if on else "Schnittstelle starten")
        if on:
            url = self.win.mobile.url()
            self.lab.setText("<span style='color:#30d158'>Aktiv:</span> <b>%s</b>" % url)
            self.qr.set_text(url)
        else:
            self.lab.setText("<span style='color:#ff9f0a'>Nicht aktiv</span>")
            self.qr.set_text("")


class PaDialog(QDialog):
    """PA Rechnung interface: calculation block, bridge file, BOM."""

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.doc = win.doc
        self.cfg = LK.pa_settings(self.doc)
        self.setWindowTitle("PA Rechnung - Schnittstelle - %s" % APP)
        self.resize(980, 760)
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        g1 = QGroupBox("Projekt (wie in PA Rechnung)")
        f1 = QFormLayout(g1)
        pr = self.cfg["projekt"]
        self.e_tit = QLineEdit(pr.get("titel") or self.doc.meta.get("benennung", ""))
        self.e_nr = QLineEdit(pr.get("nr", ""))
        self.e_kd = QLineEdit(pr.get("kunde", ""))
        self.e_id = QLineEdit("" if pr.get("pa_projekt_id") in (None, "") else str(pr.get("pa_projekt_id")))
        self.e_id.setPlaceholderText("optional")
        f1.addRow("Titel", self.e_tit)
        f1.addRow("Projektnummer", self.e_nr)
        f1.addRow("Kunde", self.e_kd)
        f1.addRow("PA-Projekt-ID", self.e_id)
        top.addWidget(g1)
        g2 = QGroupBox("Kalkulationsgrundlagen")
        f2 = QFormLayout(g2)
        self.s_n = QSpinBox()
        self.s_n.setRange(1, 100000)
        self.s_n.setValue(int(self.cfg.get("stueck", 1)))
        self.s_w = self._dspin(self.cfg.get("verschnitt", 10), 0, 100, " %")
        self.s_r = self._dspin(self.cfg.get("min_ruest", 15), 0, 600, " min")
        self.s_z = self._dspin(self.cfg.get("min_zuschnitt", 5), 0, 600, " min")
        self.s_b = self._dspin(self.cfg.get("min_bohrung", 2), 0, 600, " min")
        self.s_s = self._dspin(self.cfg.get("min_schweiss", 12), 0, 600, " min")
        self.s_k = self._dspin(self.cfg.get("min_kanten", 2), 0, 600, " min")
        f2.addRow("Stückzahl", self.s_n)
        f2.addRow("Verschnitt", self.s_w)
        f2.addRow("Rüsten (einmalig)", self.s_r)
        f2.addRow("je Zuschnitt", self.s_z)
        f2.addRow("je Bohrung / Langloch", self.s_b)
        f2.addRow("je Schweißverbindung", self.s_s)
        f2.addRow("je Biegung (Blech)", self.s_k)
        top.addWidget(g2)
        g3 = QGroupBox("Zusätzliche Arbeit")
        v3 = QVBoxLayout(g3)
        self.t_arb = QTableWidget(0, 2)
        self.t_arb.setHorizontalHeaderLabels(["Bezeichnung", "Stunden"])
        self.t_arb.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for bez, h in self.cfg.get("arbeit") or []:
            self._arb_row(bez, h)
        v3.addWidget(self.t_arb)
        hb = QHBoxLayout()
        b = QPushButton("+ Zeile")
        b.clicked.connect(lambda: self._arb_row("", 0))
        hb.addWidget(b)
        b = QPushButton("- Zeile")
        b.clicked.connect(lambda: self.t_arb.removeRow(self.t_arb.currentRow()))
        hb.addWidget(b)
        v3.addLayout(hb)
        top.addWidget(g3)
        lay.addLayout(top)
        b = QPushButton("Kalkulation aktualisieren")
        b.clicked.connect(self.refresh)
        lay.addWidget(b)
        self.t_pos = QTableWidget(0, 6)
        self.t_pos.setHorizontalHeaderLabels(["Benennung", "Beschreibung", "Menge", "Einheit", "EK je Einheit", "Summe"])
        self.t_pos.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.t_pos.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.t_pos.itemChanged.connect(self._price_edit)
        lay.addWidget(self.t_pos, 2)
        self.sum = QLabel()
        lay.addWidget(self.sum)
        g4 = QGroupBox("Übergabe an PA Rechnung")
        v4 = QVBoxLayout(g4)
        row = QHBoxLayout()
        self.e_dir = QLineEdit(self.cfg.get("ordner", ""))
        self.e_dir.setPlaceholderText("Projektordner des Projekts in PA Rechnung")
        b = QPushButton("...")
        b.clicked.connect(self._pick_dir)
        row.addWidget(QLabel("Projektordner"))
        row.addWidget(self.e_dir, 1)
        row.addWidget(b)
        v4.addLayout(row)
        self.cb_auto = QCheckBox("Bei jedem Speichern des Bauteils automatisch aktualisieren (PA Rechnung erkennt die Änderung)")
        self.cb_auto.setChecked(bool(self.cfg.get("auto", True)))
        v4.addWidget(self.cb_auto)
        hb = QHBoxLayout()
        for txt, fn in (("In Projektordner übergeben (Unterordner Planung)", self.to_project),
                        ("Brückendatei speichern unter ...", self.save_bridge),
                        ("Stückliste als CSV ...", self.save_csv)):
            b = QPushButton(txt)
            b.clicked.connect(fn)
            hb.addWidget(b)
        v4.addLayout(hb)
        self.l_br = QLabel()
        self.l_br.setStyleSheet("color:#8e96a6")
        self.l_br.setWordWrap(True)
        v4.addWidget(self.l_br)
        lay.addWidget(g4)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(self.accept)
        bb.accepted.connect(self.accept)
        lay.addWidget(bb)
        self.refresh()

    def _dspin(self, val, lo, hi, suffix):
        s = QDoubleSpinBox()
        s.setRange(lo, hi)
        s.setDecimals(1)
        s.setValue(float(val))
        s.setSuffix(suffix)
        return s

    def _arb_row(self, bez, h):
        r = self.t_arb.rowCount()
        self.t_arb.insertRow(r)
        self.t_arb.setItem(r, 0, QTableWidgetItem(str(bez)))
        self.t_arb.setItem(r, 1, QTableWidgetItem(("%g" % float(h or 0)).replace(".", ",")))

    def _pick_dir(self):
        d = QFileDialog.getExistingDirectory(self, "Projektordner in PA Rechnung", self.e_dir.text())
        if d:
            self.e_dir.setText(d)

    def collect(self):
        c = self.cfg
        pid = self.e_id.text().strip()
        c["projekt"] = {"titel": self.e_tit.text().strip(), "nr": self.e_nr.text().strip(),
                        "kunde": self.e_kd.text().strip(),
                        "pa_projekt_id": int(pid) if pid.isdigit() else (pid or None)}
        c["stueck"] = self.s_n.value()
        c["verschnitt"] = self.s_w.value()
        c["min_ruest"], c["min_zuschnitt"] = self.s_r.value(), self.s_z.value()
        c["min_bohrung"], c["min_schweiss"] = self.s_b.value(), self.s_s.value()
        c["min_kanten"] = self.s_k.value()
        arb = []
        for r in range(self.t_arb.rowCount()):
            bez = self.t_arb.item(r, 0).text().strip() if self.t_arb.item(r, 0) else ""
            try:
                h = float((self.t_arb.item(r, 1).text() if self.t_arb.item(r, 1) else "0").replace(",", "."))
            except ValueError:
                h = 0.0
            if bez:
                arb.append([bez, h])
        c["arbeit"] = arb
        c["ordner"] = self.e_dir.text().strip()
        c["auto"] = self.cb_auto.isChecked()

    def refresh(self):
        self.collect()
        blk = LK.kalkulation(self.doc, self.win.mp)
        self.blk = blk
        self.t_pos.blockSignals(True)
        self.t_pos.setRowCount(len(blk["positionen"]))
        mat = 0.0
        for r, p in enumerate(blk["positionen"]):
            vals = [p["name"], p["descr"], num(p["qty"], 2), p["unit"], num(p["ek"], 2), num(p["qty"] * p["ek"], 2)]
            mat += p["qty"] * p["ek"]
            for c, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if c != 4:
                    it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                else:
                    it.setBackground(QBrush(QColor("#2f3d2f")))
                if c in (2, 4, 5):
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.t_pos.setItem(r, c, it)
        self.t_pos.blockSignals(False)
        std = sum(a["std"] for a in blk["arbeit"])
        missing = sum(1 for p in blk["positionen"] if not p["ek"])
        arb_txt = ";  ".join("%s %s h" % (a["bez"], num(a["std"], 2)) for a in blk["arbeit"])
        self.sum.setText("<b>Material EK: %s €</b> &nbsp; | &nbsp; <b>Arbeit: %s h</b> &nbsp; | &nbsp; Masse je Stück: %s kg%s"
                         "<br><span style='color:#8e96a6'>%s</span>" % (
                             num(mat, 2), num(std, 2), num(blk["masse_kg"], 3),
                             ("" if not missing else " &nbsp; | &nbsp; <span style='color:#ff9f0a'>%d Position(en) ohne Preis "
                              "(grüne Spalte ausfüllen)</span>" % missing), arb_txt))
        br = self.cfg.get("bruecke", "")
        self.l_br.setText("Aktuelle Brückendatei: %s" % br if br else
                          "Noch nicht übergeben. PA Rechnung (ab v4.10.0, Reiter AV-Planung) findet die Datei im "
                          "Unterordner \"Planung\" des Projektordners von selbst und überwacht sie.")

    def _price_edit(self, item):
        if item.column() != 4:
            return
        name = self.t_pos.item(item.row(), 0).text()
        try:
            v = float(item.text().replace(".", "").replace(",", ".")) if "," in item.text() else float(item.text())
        except ValueError:
            v = 0.0
        self.cfg.setdefault("preise", {})[name] = v
        self.refresh()

    def _write(self, path):
        self.collect()
        LK.write_bridge(self.doc, self.win.mp, path)
        self.cfg["bruecke"] = path
        self.refresh()
        QMessageBox.information(self, APP, "Übergeben:\n%s\n\nIn PA Rechnung: Projekt öffnen > Reiter \"AV-Planung\".\n"
                                "Liegt die Datei im Unterordner \"Planung\" des Projektordners, wird sie von selbst "
                                "verknüpft; sonst dort \"Planung verknüpfen\" wählen." % path)

    def to_project(self):
        d = self.e_dir.text().strip()
        if not os.path.isdir(d):
            QMessageBox.information(self, APP, "Bitte zuerst den Projektordner des Projekts in PA Rechnung wählen.")
            return
        try:
            self._write(LK.bridge_path_for(self.doc, d))
        except Exception as e:
            QMessageBox.warning(self, APP, str(e))

    def save_bridge(self):
        base = (self.doc.meta.get("zeichnungsnr") or "Bauteil") + "_PA_CAD.paschem"
        p, _ = QFileDialog.getSaveFileName(self, "Brückendatei", base, "PA-Rechnung-Brücke (*.paschem)")
        if p:
            try:
                self._write(p)
            except Exception as e:
                QMessageBox.warning(self, APP, str(e))

    def save_csv(self):
        base = (self.doc.meta.get("zeichnungsnr") or "Bauteil") + "_Stueckliste.csv"
        p, _ = QFileDialog.getSaveFileName(self, "Stückliste", base, "CSV (*.csv)")
        if p:
            self.collect()
            LK.write_bom_csv(self.doc, self.win.mp, p)
            QMessageBox.information(self, APP, "Gespeichert:\n%s" % p)

    def accept(self):
        self.collect()
        super().accept()


# --------------------------------------------------------------------------
# Hosts (sketch editor, phone)
# --------------------------------------------------------------------------
class SketchHost:
    def __init__(self, win, sketch_name):
        self.win = win
        self.name = sketch_name
        self.tool_changed = lambda k: None

    def evaluate(self, expr, env):
        return M.evaluate(expr, env)

    def env(self):
        return self.win.doc.eval_params()[0]

    def new_param(self, expr):
        n = self.win.doc.next_dim_name()
        self.win.doc.params.append({"name": n, "expr": expr, "comment": self.name})
        return n

    def set_param(self, name, expr):
        for p in self.win.doc.params:
            if p["name"] == name:
                p["expr"] = expr

    def param_expr(self, name):
        for p in self.win.doc.params:
            if p["name"] == name:
                return p["expr"]
        return str(name)

    def del_param(self, name):
        self.win.doc.params = [p for p in self.win.doc.params if p["name"] != name]

    def read_2d(self, path):
        return IO.read_2d(path, self.win.settings.value("oda_path", "") or None)


class GuiCall(QObject):
    sig = Signal(object)

    def __init__(self):
        super().__init__()
        self.sig.connect(self._run, Qt.QueuedConnection)

    def _run(self, job):
        fn, box, ev = job
        try:
            box["r"] = fn()
        except Exception as e:
            box["e"] = e
        ev.set()

    def call(self, fn, timeout=90):
        box, ev = {}, threading.Event()
        self.sig.emit((fn, box, ev))
        if not ev.wait(timeout):
            raise TimeoutError("PA CAD ist beschäftigt")
        if "e" in box:
            raise box["e"]
        return box.get("r")


class MobileHost:
    def __init__(self, win):
        self.win = win
        self.gui = GuiCall()
        self._mesh = (None, None)

    def state(self):
        return self.gui.call(self.win.mobile_state)

    def mesh(self):
        def job():
            if self._mesh[0] != self.win.ver:
                self._mesh = (self.win.ver, LK.mesh_data(self.win.shape))
            return self._mesh[1]
        return self.gui.call(job)

    def set_param(self, name, expr):
        return self.gui.call(lambda: self.win.mobile_set_param(name, expr))

    def drawing(self, kind):
        return self.gui.call(lambda: self.win.mobile_drawing(kind))

    def model(self, ext):
        return self.gui.call(lambda: self.win.mobile_model(ext))


# --------------------------------------------------------------------------
# Main window
# --------------------------------------------------------------------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("PA", "PA CAD")
        self.doc = M.Document()
        self.shape = None
        self.errors = {}
        self.mp = None
        self.env = {}
        self.builder = None
        self.ver = 0
        self.undo_stack, self.redo_stack = [], []
        self.resize(1500, 900)
        self.viewer = Viewer3D(self)
        self.viewer.dbl_cb = self._face_dbl
        self.viewer.sel_cb = self._on_select
        self.viewer.menu_cb = self._marking_menu
        self.selection = []
        self.asm_win = None
        central = QWidget()
        cl = QVBoxLayout(central)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)
        cl.addWidget(self.viewer, 1)
        self.setCentralWidget(central)
        self._build_docks()
        self._build_menus()
        self.setStatusBar(QStatusBar())
        self.l_mobile = QLabel("")
        self.b_pick_ok = QPushButton("Auswahl fertig")
        self.b_pick_ok.setStyleSheet("background:#0a84ff; color:white; font-weight:bold;")
        self.statusBar().showMessage("Bereit.  Links ziehen = Drehen, Mitte = Verschieben, Rad = Zoom, Klick = Auswahl, Rechtsklick = Markierungsmenü, F6 = Home", 12000)
        self.b_pick_no = QPushButton("Abbrechen")
        self.b_pick_ok.clicked.connect(lambda: self._pick_done(True))
        self.b_pick_no.clicked.connect(lambda: self._pick_done(False))
        for b in (self.b_pick_ok, self.b_pick_no):
            self.statusBar().addPermanentWidget(b)
            b.hide()
        self.statusBar().addPermanentWidget(self.l_mobile)
        tok = str(self.settings.value("mobile_token", "") or "")
        if len(tok) < 6:
            import secrets as _secrets
            tok = _secrets.token_hex(4)
            self.settings.setValue("mobile_token", tok)
        self.mobile = LK.MobileServer(MobileHost(self), int(self.settings.value("mobile_port", 8765)), tok)
        g, s = self.settings.value("geometry"), self.settings.value("state")
        if g is not None:
            self.restoreGeometry(g)
        if self.settings.value("state_restoring", "0") == "1":
            # SchemaCAD 2.0.1: the last start ended while restoring the window layout (Qt aborts hard on Windows
            # when an old layout does not match the windows) - this time the basic layout, then saved anew
            self.settings.remove("state")
            s = None
            self.settings.setValue("state_restoring", "0")
            self._layout_note = "Die letzte Fensteraufteilung ließ sich nicht wiederherstellen - die Fenster stehen in der Grundaufteilung."
        if s is not None and int(self.settings.value("state_ver", 0) or 0) == STATE_VER:
            self.settings.setValue("state_restoring", "1")
            self.settings.sync()
            try:
                self.restoreState(s, STATE_VER)
            except Exception:
                pass
            self.settings.setValue("state_restoring", "0")
            self.settings.sync()
        self.update_title()

    def dsettings(self):
        return {"oda_path": self.settings.value("oda_path", "") or None,
                "dwg_version": self.settings.value("dwg_version", "R2018")}

    # ---- ui construction
    def _build_docks(self):
        d1 = QDockWidget("Modellbrowser", self)
        d1.setObjectName("dock_browser")
        w1 = QWidget()
        v1 = QVBoxLayout(w1)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Feature", "Typ", "Status"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._tree_menu)
        self.tree.itemDoubleClicked.connect(self._tree_dbl)
        v1.addWidget(self.tree)
        hb = QHBoxLayout()
        hb.setSpacing(2)
        # small buttons so the browser can be made narrow (Inventor: browser width free)
        for txt, tip, fn in (("✎", "Bearbeiten (Doppelklick)", self.edit_feature), ("▲", "Nach oben", self.move_up),
                             ("▼", "Nach unten", self.move_down), ("⊘", "Unterdrücken ein/aus", self.toggle_suppress),
                             ("✕", "Löschen (Entf)", self.delete_feature)):
            b = QToolButton()
            b.setText(txt)
            b.setToolTip(tip)
            b.setMinimumWidth(26)
            b.clicked.connect(fn)
            hb.addWidget(b)
        hb.addStretch(1)
        v1.addLayout(hb)
        v1.setContentsMargins(2, 2, 2, 2)
        self.tree.setMinimumWidth(80)
        self.tree.header().setMinimumSectionSize(30)
        self.tree.header().setStretchLastSection(False)
        self.tree.setColumnWidth(1, 62)
        self.tree.setColumnWidth(2, 66)
        # right click on the header: show/hide Typ and Status (narrow browser = only names)
        hd = self.tree.header()
        hd.setContextMenuPolicy(Qt.CustomContextMenu)

        def _hdr_menu(pos):
            m = QMenu(self)
            for col, nm in ((1, "Typ"), (2, "Status")):
                a_ = m.addAction(nm)
                a_.setCheckable(True)
                a_.setChecked(not self.tree.isColumnHidden(col))
                a_.toggled.connect(lambda on, c=col: (self.tree.setColumnHidden(c, not on),
                                                      self.settings.setValue("tree_hide_%d" % c, not on)))
            m.exec(hd.mapToGlobal(pos))
        hd.customContextMenuRequested.connect(_hdr_menu)
        for col in (1, 2):
            if str(self.settings.value("tree_hide_%d" % col, False)).lower() == "true":
                self.tree.setColumnHidden(col, True)
        d1.setWidget(w1)
        self.addDockWidget(Qt.LeftDockWidgetArea, d1)
        d2 = QDockWidget("Parameter (fx) / Bauteil", self)
        d2.setObjectName("dock_params")
        w2 = QWidget()
        v2 = QVBoxLayout(w2)
        f2 = QFormLayout()
        self.e_ben = QLineEdit()
        self.e_znr = QLineEdit()
        self.c_mat = QComboBox()
        self._fill_materials()
        f2.addRow("Benennung", self.e_ben)
        f2.addRow("Zeichnungsnr.", self.e_znr)
        hm = QHBoxLayout()                      # v6.0.0: list grouped by category + the library window
        hm.setContentsMargins(0, 0, 0, 0)
        hm.addWidget(self.c_mat, 1)
        self.b_mat = QToolButton()
        self.b_mat.setText("...")
        self.b_mat.setToolTip("Werkstoff-Bibliothek: suchen, eigene Werkstoffe anlegen, importieren, exportieren")
        self.b_mat.clicked.connect(self.material_library)
        hm.addWidget(self.b_mat)
        wm = QWidget()
        wm.setLayout(hm)
        f2.addRow("Werkstoff", wm)
        self.e_ben.editingFinished.connect(self._meta_changed)
        self.e_znr.editingFinished.connect(self._meta_changed)
        self.c_mat.currentTextChanged.connect(self._meta_changed)
        v2.addLayout(f2)
        self.ptab = QTableWidget(0, 4)
        self.ptab.setHorizontalHeaderLabels(["Name", "Ausdruck", "Wert", "Kommentar"])
        self.ptab.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.ptab.itemChanged.connect(self._param_edited)
        self.ptab.export_title = "Parameter"
        self.ptab.export_info = self.export_info
        v2.addWidget(self.ptab)
        self.ptab.setMinimumWidth(80)
        for e_ in (self.e_ben, self.e_znr, self.c_mat):
            e_.setMinimumWidth(40)
        self.c_mat.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.c_mat.setMinimumContentsLength(6)
        hb2 = QHBoxLayout()
        f2.setRowWrapPolicy(QFormLayout.WrapLongRows)
        b1 = QToolButton()
        b1.setText("+ Param.")
        b1.setToolTip("Parameter hinzufügen")
        b1.clicked.connect(self.add_param)
        b2 = QToolButton()
        b2.setText("- Param.")
        b2.setToolTip("Parameter löschen")
        b2.clicked.connect(self.del_param)
        hb2.addWidget(b1)
        hb2.addWidget(b2)
        hb2.addStretch(1)
        v2.addLayout(hb2)
        d2.setWidget(w2)
        self.addDockWidget(Qt.LeftDockWidgetArea, d2)
        d3 = QDockWidget("Physik (iProperties)", self)
        d3.setObjectName("dock_phys")
        w3 = QWidget()
        v3 = QVBoxLayout(w3)
        self.phys = QTextBrowser()
        self.phys.export_title = "Physik (iProperties)"
        v3.addWidget(self.phys)
        self.cb_cog = QCheckBox("Schwerpunkt zeigen")
        self.cb_cog.setToolTip("Schwerpunkt im 3D-Fenster anzeigen")
        self.cb_cog.setChecked(True)
        self.cb_cog.toggled.connect(lambda _on: self._redisplay())
        v3.addWidget(self.cb_cog)
        bb = QToolButton()
        bb.setText("Trägerrechner ...")
        bb.clicked.connect(self.beam_calc)
        v3.addWidget(bb)
        d3.setWidget(w3)
        self.addDockWidget(Qt.RightDockWidgetArea, d3)
        d4 = QDockWidget("Stückliste (Körper)", self)
        d4.setObjectName("dock_bom")
        w4 = QWidget()
        v4 = QVBoxLayout(w4)
        v4.setContentsMargins(2, 2, 2, 2)
        h4 = QHBoxLayout()
        for txt, fn, tip in (("Bearbeiten ...", self.edit_bom, "Stückliste frei bearbeiten: Werte ändern, eigene Zeilen "
                                                              "und Spalten, Reihenfolge, ausblenden (Doppelklick)"),
                             ("Excel", lambda: self.export_bom("xlsx"), "Stückliste als Excel (.xlsx)"),
                             ("PDF", lambda: self.export_bom("pdf"), "Stückliste als PDF")):
            b4 = QToolButton()
            b4.setText(txt)
            b4.setToolTip(tip)
            b4.clicked.connect(fn)
            h4.addWidget(b4)
        h4.addStretch(1)
        v4.addLayout(h4)
        self.btab = QTableWidget(0, 6)
        self.btab.setHorizontalHeaderLabels(["Pos", "Stk", "Benennung", "Abmessung / Profil", "Länge", "kg"])
        self.btab.verticalHeader().setVisible(False)
        self.btab.setEditTriggers(QTableWidget.NoEditTriggers)
        self.btab.setToolTip("Doppelklick: Stückliste bearbeiten  ·  Rechtsklick: Export Excel / PDF")
        self.btab.doubleClicked.connect(lambda _i: self.edit_bom())
        self.btab.setContextMenuPolicy(Qt.CustomContextMenu)
        self.btab.customContextMenuRequested.connect(self._bom_menu)
        v4.addWidget(self.btab)
        d4.setWidget(w4)
        self.addDockWidget(Qt.RightDockWidgetArea, d4)
        self.tabifyDockWidget(d3, d4)
        d3.raise_()
        # Projekt browser (Inventor: browser switch Modell / Projekt) - tabbed with the model browser
        d5 = QDockWidget("Projekt", self)
        d5.setObjectName("dock_project")
        self.pbrowser = PJ.ProjectBrowser(self)
        d5.setWidget(self.pbrowser)
        self.addDockWidget(Qt.LeftDockWidgetArea, d5)
        self.tabifyDockWidget(d1, d5)
        d1.raise_()
        PRJ.listeners.append(self.update_title)
        self.docks = {"browser": d1, "params": d2, "phys": d3, "bom": d4, "project": d5}
        self.phys.setMinimumWidth(60)
        self.btab.setMinimumWidth(60)
        for k_, d in self.docks.items():
            d.setContextMenuPolicy(Qt.CustomContextMenu)
            d.customContextMenuRequested.connect(lambda pos, kk=k_: self._dock_menu(kk, pos))
            d.setMinimumWidth(110)
            d.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetClosable)
            d.setAllowedAreas(Qt.AllDockWidgetAreas)
            d.setToolTip("Titelleiste ziehen = verschieben (links/rechts/oben/unten), Doppelklick = lösen/andocken,\n"
                         "Rand zwischen den Fenstern ziehen = Breite ändern, Rechtsklick Titelleiste = Menü")
        self.setDockOptions(QMainWindow.AnimatedDocks | QMainWindow.AllowNestedDocks | QMainWindow.AllowTabbedDocks)
        self.setStyleSheet(self.styleSheet() + """
            QMainWindow::separator { background:%(border)s; width:6px; height:6px; }
            QMainWindow::separator:hover { background:#0a84ff; }""" % INV.T)

    def _dock_menu(self, key, pos):
        """Right click on a dock title bar: move left/right, float, narrower/wider."""
        d = self.docks[key]
        m = QMenu(self)
        m.addAction("An den linken Rand", lambda: self.move_dock(key, "links"))
        m.addAction("An den rechten Rand", lambda: self.move_dock(key, "rechts"))
        m.addAction("Lösen (frei schwebend)" if not d.isFloating() else "Wieder andocken",
                    lambda: d.setFloating(not d.isFloating()))
        m.addSeparator()
        m.addAction("Schmaler", lambda: self.resizeDocks([d], [max(110, d.width() - 80)], Qt.Horizontal))
        m.addAction("Breiter", lambda: self.resizeDocks([d], [d.width() + 80], Qt.Horizontal))
        m.addSeparator()
        m.addAction("Ausblenden", d.hide)
        m.addAction("Fensteranordnung zurücksetzen", self._default_docks)
        m.exec(d.mapToGlobal(pos))

    def _default_docks(self):
        """Factory layout: browser + parameters left, physics / parts list right."""
        D = self.docks
        for d in D.values():
            d.setFloating(False)
            d.show()
        self.addDockWidget(Qt.LeftDockWidgetArea, D["browser"])
        self.addDockWidget(Qt.LeftDockWidgetArea, D["project"])
        self.tabifyDockWidget(D["browser"], D["project"])
        D["browser"].raise_()
        self.addDockWidget(Qt.LeftDockWidgetArea, D["params"])
        self.addDockWidget(Qt.RightDockWidgetArea, D["phys"])
        self.addDockWidget(Qt.RightDockWidgetArea, D["bom"])
        self.tabifyDockWidget(D["phys"], D["bom"])
        D["phys"].raise_()

    def move_dock(self, key, side):
        d = self.docks[key]
        d.setFloating(False)
        d.show()
        area = Qt.LeftDockWidgetArea if side == "links" else Qt.RightDockWidgetArea
        self.addDockWidget(area, d)
        pair = {"phys": "bom", "bom": "phys", "browser": "project", "project": "browser"}
        if key in pair and self.docks[pair[key]].isVisible():
            # physics + parts list and model + project browser stay together as tabs
            other = self.docks[pair[key]]
            other.setFloating(False)
            self.addDockWidget(area, other)
            self.tabifyDockWidget(d, other)
            d.raise_()

    def swap_docks(self):
        """Browser and physics change sides (Inventor users often want the browser right)."""
        left = self.dockWidgetArea(self.docks["browser"]) == Qt.LeftDockWidgetArea
        for k in ("browser", "params"):
            self.move_dock(k, "rechts" if left else "links")
        self.move_dock("phys", "links" if left else "rechts")

    # ---- commands (Inventor names, keys from pacad_inventor - customizable)
    def _cmd(self, cid, fn, text=None, menu=None, repeatable=True):
        a = QAction(text or INV.name(cid), self)
        a.triggered.connect(lambda _=False, c=cid, f=fn, r=repeatable: self._run_cmd(c, f, r))
        INV.bind(a, cid)
        a.setShortcutContext(Qt.WindowShortcut)
        self.addAction(a)
        self.cmd_actions[cid] = a
        self.cmd_fns[cid] = fn
        if menu is not None:
            menu.addAction(a)
        return a

    def _run_cmd(self, cid, fn, repeatable=True):
        if repeatable:
            self.last_cmd = cid
        fn()

    def repeat_last(self):
        if self.last_cmd and self.last_cmd in self.cmd_fns:
            self.cmd_fns[self.last_cmd]()

    def _build_menus(self):
        self.cmd_actions, self.cmd_fns = {}, {}
        self.last_cmd = None
        mb = self.menuBar()
        m = mb.addMenu("&Datei")
        self._cmd("new", self.new_doc, "Neu", m, False)
        self._act(m, "Neue Zeichnung (leeres Blatt) ...", lambda: self.new_drawing())
        self._act(m, "Neue Skizzendatei (2D)", self.new_sketch_file)
        self._cmd("open", self.open_doc, "Öffnen ... (PA CAD, STEP, IGES, STL, BREP, DXF, DWG)", m, False)
        self._act(m, "Beispiel laden (Wandkonsole)", self.load_example)
        self._cmd("save", self.save_doc, "Speichern", m, False)
        self._cmd("saveas", self.save_doc_as, "Speichern unter ... (Format wählen, Standard DWG)", m, False)
        m.addSeparator()
        self._act(m, "Projekte ... (aktives Projekt wählen, neu, Eigenschaften)", self.projects_dialog)
        self._act(m, "Aktuelle Datei einem Projekt zuordnen ...", self.assign_current)
        self._act(m, "Projekt packen (ZIP) ...", lambda: PJ.pack_dialog(self, PRJ.active()))
        m.addSeparator()
        self._cmd("assembly", lambda: self.open_assembly(), "Baugruppe ...", m, False)
        self._act(m, "Importieren (Körper hinzufügen) ...", self.import_body)
        self._act(m, "Exportieren 3D ... (STEP, IGES, STL, BREP, 3MF, AMF, VRML)", self.export_3d, QKeySequence("Ctrl+E"))
        self._act(m, "Datei umwandeln ...", lambda: ConvertDialog(self, self.settings).exec())
        mx = m.addMenu("Listen exportieren (Excel / PDF)")
        self._act(mx, "Stückliste bearbeiten ...", self.edit_bom)
        mx.addSeparator()
        self._act(mx, "Stückliste als Excel ...", lambda: self.export_bom("xlsx"))
        self._act(mx, "Stückliste als PDF ...", lambda: self.export_bom("pdf"))
        self._act(mx, "Stückliste als CSV ...", lambda: self.export_bom("csv"))
        mx.addSeparator()
        self._act(mx, "Parameter als Excel ...", lambda: self.export_params("xlsx"))
        self._act(mx, "Parameter als PDF ...", lambda: self.export_params("pdf"))
        self._act(mx, "Physik (iProperties) als PDF ...", self.export_phys)
        m.addSeparator()
        self._act(m, "Einstellungen (DWG, Handy-Port) ...", lambda: SettingsDialog(self, self.settings).exec())
        self._act(m, "Beenden", self.close, QKeySequence.Quit)
        self.m_recent = m.addMenu("Zuletzt geöffnet")
        self._fill_recent()
        e = mb.addMenu("&Bearbeiten")
        self._cmd("undo", self.undo, "Rückgängig", e, False)
        self._cmd("redo", self.redo, "Wiederherstellen", e, False)
        self._cmd("repeat", self.repeat_last, "Letzten Befehl wiederholen", e, False)
        self._cmd("delete", self.cmd_delete, "Löschen", e, False)
        tb = QToolBar("Multifunktionsleiste")
        tb.setObjectName("tb_main")
        tb.setMovable(False)
        self.addToolBar(tb)
        self.ribbon = Ribbon(self)
        tb.addWidget(self.ribbon)
        sk = mb.addMenu("&Skizze")
        self._cmd("sketch", self.cmd_sketch, "2D-Skizze erstellen", sk)
        sk.addSeparator()
        self._act(sk, "Neue Skizze auf XY-Ebene", lambda _=False: self.new_sketch("XY"))
        self._act(sk, "Neue Skizze auf XZ-Ebene", lambda _=False: self.new_sketch("XZ"))
        self._act(sk, "Neue Skizze auf YZ-Ebene", lambda _=False: self.new_sketch("YZ"))
        self._act(sk, "Neue Skizze auf Fläche (Fläche anklicken)", self.new_sketch_on_face)
        sk.addSeparator()
        self._act(sk, "Skizze bearbeiten", self.edit_feature)
        ins = mb.addMenu("3D-&Modell")
        self._cmd("extrude", lambda: self.add_feature("Extrusion"), "Extrusion", ins)
        self._cmd("revolve", lambda: self.add_feature("Drehung"), "Drehung", ins)
        self._cmd("sweep", lambda: self.add_feature("Sweeping"), "Sweeping", ins)
        self._cmd("loft", lambda: self.add_feature("Erhebung"), "Erhebung", ins)
        self._cmd("frame", lambda: self.add_feature("Gestell"), "Gestell einfügen (Gestell-Generator)", ins)
        bm = ins.addMenu("Blech")
        self._cmd("sheet", lambda: self.add_feature("Blechteil"), "Blechteil (Fläche + Laschen)", bm)
        self._cmd("flat", self.flat_pattern, "Abwicklung ...", bm)
        self._act(bm, "Abwicklung aus Körper als Zeichnung (jedes Blechteil, auch importiert)", lambda: self.flat_of_body())
        self._act(bm, "K-Faktor für die Abwicklung aus Körper ...", self.unfold_k_dialog)
        self._cmd("hole", self.cmd_hole, "Bohrung", ins)
        self._cmd("fillet", lambda: self.cmd_edges("Rundung"), "Rundung", ins)
        self._cmd("chamfer", lambda: self.cmd_edges("Fase"), "Fase", ins)
        self._cmd("shell", self.cmd_shell, "Wandung", ins)
        self._cmd("pushpull", self.cmd_pushpull, "Fläche drücken / ziehen", ins)
        ins.addSeparator()
        self._cmd("rect_pat", lambda: self.add_feature("Muster", {"art": "Linear"}), "Rechteckige Anordnung", ins)
        self._cmd("circ_pat", lambda: self.add_feature("Muster", {"art": "Rund"}), "Runde Anordnung", ins)
        self._cmd("mirror", lambda: self.add_feature("Spiegeln"), "Spiegeln", ins)
        ins.addSeparator()
        self._cmd("color", self.cmd_color, "Farbe (Körper, Flächen, Kanten) ...", ins, repeatable=False)
        self._act(ins, "Alle Farben entfernen", self.clear_colors)
        ins.addSeparator()
        for gname, types in GROUPS:
            sm = ins.addMenu(ui(gname))
            for t in types:
                self._act(sm, ui(t), lambda _=False, tt=t: self.add_feature(tt))
        pr = mb.addMenu("&Prüfen")
        self._cmd("measure", self.cmd_measure, "Messen", pr)
        self._act(pr, "Physikalische Eigenschaften kopieren", self.copy_phys)
        self._act(pr, "Trägerrechner ...", self.beam_calc, QKeySequence("Ctrl+T"))
        v = mb.addMenu("&Ansicht")
        V = self.viewer
        self._cmd("home_view", V.home, "Ausgangsansicht (Home)", v, False)
        self._cmd("zoom_all", V.fit, "Alles zoomen", v, False)
        self._cmd("zoom_sel", V.zoom_selected, "Auswahl zoomen", v, False)
        self._cmd("look_at", self.cmd_look_at, "Ansicht auf Fläche", v, False)
        self._cmd("prev_view", V.prev_view, "Vorherige Ansicht", v, False)
        self._cmd("next_view", V.next_view, "Nächste Ansicht", v, False)
        v.addSeparator()
        um = v.addMenu("Oberfläche größer / kleiner  (Strg + Tab + Mausrad)")         # v7.4.6
        for txt_, st_ in (("Größer", 1), ("Kleiner", -1), ("100 %", 0)):
            a_ = QAction(txt_, self)
            a_.triggered.connect(lambda _=False, k=st_: INV.ui_zoom(k, lambda m_: self.statusBar().showMessage(m_, 4000)))
            um.addAction(a_)
        v.addSeparator()
        for cid, n in (("v_front", "Vorne"), ("v_top", "Oben"), ("v_left", "Links"), ("v_right", "Rechts"),
                       ("v_back", "Hinten"), ("v_bottom", "Unten"), ("v_iso", "Iso")):
            self._cmd(cid, lambda nn=n: self.viewer.view(nn), INV.name(cid), v, False)
        v.addSeparator()
        a = QAction("Parallelprojektion (orthogonal)", self, checkable=True, checked=True)
        a.toggled.connect(self.viewer.set_parallel)
        v.addAction(a)
        a2 = QAction("Kanten anzeigen", self, checkable=True, checked=True)
        a2.toggled.connect(self._edges_toggled)
        v.addAction(a2)
        fm = v.addMenu("Fenster (Modellbrowser, Physik ...)")
        names = DOCK_NAMES
        for k, n in names.items():
            fm.addAction(self.docks[k].toggleViewAction())
        fm.addSeparator()
        for k, n in names.items():
            sm = fm.addMenu(n + " verschieben")
            sm.addAction("an den linken Rand", lambda kk=k: self.move_dock(kk, "links"))
            sm.addAction("an den rechten Rand", lambda kk=k: self.move_dock(kk, "rechts"))
            sm.addAction("lösen (frei schwebend)", lambda kk=k: self.docks[kk].setFloating(True))
        fm.addSeparator()
        fm.addAction("Seiten tauschen (Browser <-> Physik)", self.swap_docks)
        fm.addAction("Fensteranordnung zurücksetzen", self._default_docks)
        w = mb.addMenu("&Werkzeuge")
        self._act(w, "Anwendungsoptionen ...", self.app_options)
        self._cmd("keys", self.customize_keys, "Anpassen - Tastatur ...", w, False)
        self._act(w, "Datei umwandeln ...", lambda: ConvertDialog(self, self.settings).exec())
        self._act(w, "Werkstoff-Bibliothek ...", self.material_library)
        u = mb.addMenu("&Umgebungen")
        self._cmd("drawing", self.make_drawing, "Zeichnung erstellen / bearbeiten ...", u, False)
        self._act(u, "Neue Zeichnung ohne Modell (leeres Blatt) ...", lambda: self.new_drawing())
        self._act(u, "Baugruppe ...", lambda: self.open_assembly())
        self._act(u, "In Baugruppe einbauen", self.place_in_assembly)
        self._act(u, "Analyse (Gestell, Kräfte) ...", self.analysis)
        u.addSeparator()
        self._act(u, "PA Rechnung ...", self.pa_dialog, QKeySequence("Ctrl+R"))
        self._act(u, "Handy / Tablet ...", self.mobile_dialog, QKeySequence("Ctrl+H"))
        self._build_ribbon()
        self.selbar = QToolBar("Auswahl")
        self.selbar.setObjectName("tb_sel")
        self.selbar.setMovable(False)
        self.selbar.setStyleSheet(("QToolBar { background:%(selbar)s; border-bottom:1px solid #0a84ff; } "
                                   "QToolButton { color:%(selbar_txt)s; padding:4px 7px; } "
                                   "QToolButton:hover { background:#0a84ff; color:white; }"
                                   "QLabel { color:%(selbar_txt)s; font-weight:bold; padding:0 8px; }") % INV.T)
        self.centralWidget().layout().insertWidget(0, self.selbar)
        self.selbar.hide()
        self._cmd("cancel", self._escape, "Abbrechen / Auswahl aufheben", None, False)
        h = mb.addMenu("&Hilfe")
        self._cmd("help", self.open_manual, "Handbuch (PDF)", h, False)
        self._act(h, "Tastenkürzel-Übersicht ...", self.customize_keys)
        self._cmd("update", self.update_dialog, "Info und Update ...", h, False)
        self._act(h, "Lizenzvertrag ...", lambda: LIZ.dialog(self))
        self._act(h, "Lizenzschlüssel ...", self.key_dialog)
        self._act(h, "Über %s" % APP, self.about)

    def _build_ribbon(self):
        r = self.ribbon
        A = lambda t: (lambda _=False: self.add_feature(t))
        V = lambda n: (lambda _=False: self.viewer.view(n))
        K = lambda cid, txt: "%s (%s)" % (txt, INV.key_text(cid)) if INV.key_text(cid) else txt
        r.add_tab("Erste Schritte", [
            ("Starten", [("new", "Neu", "new", K("new", "Neues Bauteil"), self.new_doc),
                         ("newdrw", "Zeichnung", "new", "Neue Zeichnung: leeres Blatt mit Schriftfeld - Modelle einfügen oder von Hand zeichnen",
                          self.new_drawing),
                         ("open", "Öffnen", "open", K("open", "PA CAD, STEP, IGES, STL, BREP, DXF, DWG"), self.open_doc),
                         ("save", "Speichern", "save", K("save", "Bauteil speichern"), self.save_doc),
                         ("projects", "Projekte", "project", "Projekte: aktives Projekt wählen, neues Projekt, Eigenschaften",
                          self.projects_dialog),
                         ("example", "Beispiel", "example", "Beispiel Wandkonsole laden", self.load_example)]),
            ("Austausch", [("import", "Import", "import", "Körper aus Datei hinzufügen", self.import_body),
                           ("export", "Export", "export", "3D-Modell exportieren (Strg+E)", self.export_3d),
                           ("convert", "Umwandeln", "convert", "Datei in ein anderes Format umwandeln",
                            lambda: ConvertDialog(self, self.settings).exec())]),
            ("Bearbeiten", [("undo", "Zurück", "undo", K("undo", "Rückgängig"), self.undo),
                            ("redo", "Vor", "redo", K("redo", "Wiederherstellen"), self.redo)]),
            ("Hilfe", [("help", "Handbuch", "help", K("help", "Handbuch öffnen"), self.open_manual),
                       ("update", "Info und\nUpdate", "import", K("update", "Neue Version einspielen (Update-Datei *.pcupdate)"), self.update_dialog)]),
        ])
        r.add_tab("3D-Modell", [
            ("Skizze", [("sketch", "2D-Skizze\nerstellen", "sk_face", K("sketch", "Ebene oder Fläche wählen, dann skizzieren"), self.cmd_sketch),
                        ("sk_edit", "Skizze\nbearbeiten", "sk_edit", "Gewählte Skizze im Browser bearbeiten", self.edit_feature)]),
            ("Erstellen", [("extrude", "Extrusion", "extrude", K("extrude", "Skizze in die Tiefe ziehen - mit Vorschau"), A("Extrusion")),
                           ("revolve", "Drehung", "revolve", K("revolve", "Skizze um eine Achse drehen - mit Vorschau"), A("Drehung")),
                           ("sweep", "Sweeping", "sweep", K("sweep", "Profil-Skizze entlang einer Pfad-Skizze führen (z.B. Rohrbogen, Handlauf)"), A("Sweeping")),
                           ("loft", "Erhebung", "loft", K("loft", "Übergang zwischen zwei oder mehr Skizzen (z.B. Trichter, Übergangsstück)"), A("Erhebung")),
                           ("box", "Quader", "box", "Grundkörper Quader", A("Quader")),
                           ("cyl", "Zylinder", "cyl", "Grundkörper Zylinder", A("Zylinder"))]),
            ("Ändern", [("hole", "Bohrung", "hole", K("hole", "Bohrung - auf gewählter Fläche an der Klickstelle oder mit Maßen"), self.cmd_hole),
                        ("fillet", "Rundung", "fillet", K("fillet", "Gewählte Kanten runden oder Kanten anklicken"), lambda: self.cmd_edges("Rundung")),
                        ("chamfer", "Fase", "chamfer", K("chamfer", "Gewählte Kanten fasen oder Kanten anklicken"), lambda: self.cmd_edges("Fase")),
                        ("shell", "Wandung", "shell", "Körper aushöhlen (gewählte Fläche bleibt offen)", self.cmd_shell),
                        ("pushpull", "Drücken/\nZiehen", "pushpull", K("pushpull", "Gewählte Fläche nach außen/innen ziehen"), self.cmd_pushpull),
                        ("slot", "Langloch", "slot", "Langloch", A("Langloch"))]),
            ("Arbeitselemente", [("workplane", "Ebene", "workplane", K("workplane", "Arbeitsebene: versetzt, gedreht oder Mittelebene - "
                                                                              "auch von einer gewählten Fläche"), self.cmd_workplane)]),
            ("Muster", [("rpat", "Rechteckig", "rpat", K("rect_pat", "Rechteckige Anordnung"), lambda: self.add_feature("Muster", {"art": "Linear"})),
                        ("cpat", "Rund", "cpat", K("circ_pat", "Runde Anordnung"), lambda: self.add_feature("Muster", {"art": "Rund"})),
                        ("mirror", "Spiegeln", "mirror", K("mirror", "An einer Ebene spiegeln"), A("Spiegeln"))]),
            ("Darstellung", [("color", "Farbe", "color", K("color", "Farbe geben: gewählte Flächen und Kanten, ohne Auswahl der ganze Körper"),
                              self.cmd_color)]),
        ])
        r.add_tab("Skizze", [
            ("Neue Skizze auf", [("sk_xy", "XY-Ebene", "sk_xy", "Neue Skizze auf der XY-Ebene", lambda: self.new_sketch("XY")),
                                 ("sk_xz", "XZ-Ebene", "sk_xz", "Neue Skizze auf der XZ-Ebene", lambda: self.new_sketch("XZ")),
                                 ("sk_yz", "YZ-Ebene", "sk_yz", "Neue Skizze auf der YZ-Ebene", lambda: self.new_sketch("YZ")),
                                 ("sk_face", "Fläche", "sk_face", "Ebene Fläche im 3D anklicken (Doppelklick auf Fläche geht auch)", self.new_sketch_on_face),
                                 ("sk_edit2", "Bearbeiten", "sk_edit", "Gewählte Skizze im Editor öffnen", self.edit_feature)]),
        ])
        r.add_tab("Blech", [
            ("Erstellen", [("sheet", "Blechteil", "sheet", K("sheet", "Blech aus Skizze (Außenkontur) mit Laschen an den gewählten Kanten"), lambda: self.add_feature("Blechteil")),
                           ("sheet_edit", "Laschen\nbearbeiten", "sk_edit", "Gewähltes Blechteil bearbeiten (Doppelklick im Browser geht auch)", self.edit_feature)]),
            ("Abwicklung", [("flat", "Abwicklung", "flat", K("flat", "Abwicklung anzeigen und als DWG / DXF / PDF speichern"), self.flat_pattern)]),
            ("Ändern", [("hole_s", "Bohrung", "hole", "Bohrung in das Blech (nicht in der Abwicklung)", self.cmd_hole)]),
        ])
        r.add_tab("Gestell", [
            ("Gestell-Generator", [("frame", "Gestell\neinfügen", "frame", "Normprofile auf alle Linien einer Skelett-Skizze setzen, Ecken auf Gehrung - jeder Stab ein Körper in der Stückliste", A("Gestell"))]),
            ("Normprofile Stahl / Alu", [("p_rund", "Rundrohr", "p_rund", "Rundrohr", A("Rundrohr")),
                                   ("p_vk", "Vkt-Rohr", "p_vk", "Vierkant-/Rechteckrohr", A("Vierkantrohr")),
                                   ("p_l", "Winkel", "p_l", "Winkelprofil L", A("Winkelprofil L")),
                                   ("p_u", "U-Profil", "p_u", "U-Profil", A("U-Profil")),
                                   ("p_i", "I-Profil", "p_i", "I-Profil (IPE, HEA, HEB)", A("I-Profil")),
                                   ("p_t", "T-Profil", "p_t", "T-Profil", A("T-Profil")),
                                   ("p_fl", "Flach", "p_fl", "Flachstahl / Flachstange", A("Flachstahl")),
                                   ("p_rd", "Rund", "p_rd", "Rundstahl / Rundstange", A("Rundstahl")),
                                   ("p_4k", "Vierkant", "p_4k", "Vierkantstahl / Vierkantstange", A("Vierkantstahl"))]),
        ])
        r.add_tab("Prüfen", [
            ("Messen", [("measure", "Messen", "measure", K("measure", "Gewählte Elemente messen (Länge, Abstand, Winkel)"), self.cmd_measure)]),
            ("Physik", [("beam", "Träger", "beam", "Trägerrechner (Strg+T)", self.beam_calc),
                        ("phys", "Physik\nkopieren", "beam", "Masse, Schwerpunkt, Trägheit in die Zwischenablage", self.copy_phys)]),
        ])
        r.add_tab("Werkzeuge", [
            ("Optionen", [("options", "Anwendungs-\noptionen", "options", "Farbschema, Zoomverhalten, ViewCube", self.app_options),
                          ("keys", "Anpassen", "keys", "Tastenkürzel anpassen (wie Inventor)", self.customize_keys),
                          ("settings", "Einstellungen", "options", "DWG, Handy-Port",
                           lambda: SettingsDialog(self, self.settings).exec())]),
        ])
        r.add_tab("Ansicht", [
            ("Navigieren", [("home", "Home", "home", K("home_view", "Ausgangsansicht"), self.viewer.home),
                            ("v_fit", "Alles", "v_fit", K("zoom_all", "Alles zoomen"), self.viewer.fit),
                            ("prev", "Vorherige", "prev", K("prev_view", "Vorherige Ansicht"), self.viewer.prev_view),
                            ("next", "Nächste", "next", K("next_view", "Nächste Ansicht"), self.viewer.next_view)]),
            ("Ausrichtung", [("v_front", "Vorne", "v_front", K("v_front", "Ansicht von vorne"), V("Vorne")),
                             ("v_top", "Oben", "v_top", K("v_top", "Ansicht von oben"), V("Oben")),
                             ("v_left", "Links", "v_left", K("v_left", "Ansicht von links"), V("Links")),
                             ("v_iso", "Iso", "box", K("v_iso", "Isometrie"), V("Iso"))]),
        ])
        r.add_tab("Fenster", [
            ("Anordnung", [("swap", "Seiten\ntauschen", "next", "Modellbrowser und Physik tauschen die Seite", self.swap_docks),
                           ("b_left", "Browser\nlinks", "prev", "Modellbrowser an den linken Rand", lambda: self.move_dock("browser", "links")),
                           ("b_right", "Browser\nrechts", "next", "Modellbrowser an den rechten Rand", lambda: self.move_dock("browser", "rechts")),
                           ("p_left", "Physik\nlinks", "prev", "Physik an den linken Rand", lambda: self.move_dock("phys", "links")),
                           ("p_right", "Physik\nrechts", "next", "Physik an den rechten Rand", lambda: self.move_dock("phys", "rechts")),
                           ("ui_reset", "Zurück-\nsetzen", "home", "Fensteranordnung wie beim ersten Start", self._default_docks)]),
        ])
        r.add_tab("Umgebungen", [
            ("Zeichnung", [("drawing", "Zeichnung", "drawing", K("drawing", "Normzeichnung ableiten und bearbeiten"), self.make_drawing)]),
            ("Baugruppe", [("asm", "Baugruppe", "asm", K("assembly", "Baugruppen-Umgebung: platzieren und abhängig machen"), lambda: self.open_assembly()),
                           ("asm_add", "Einbauen", "asm_add", "Dieses Bauteil speichern und in die Baugruppe einbauen", self.place_in_assembly)]),
            ("Schnittstellen", [("pa", "PA Rechnung", "pa", "Kalkulation und Übergabe (Strg+R)", self.pa_dialog),
                                ("phone", "Handy", "phone", "Web-App im WLAN (Strg+H)", self.mobile_dialog)]),
        ])
        r.setCurrentIndex(1)

    # ---- Inventor-style context commands
    def flat_pattern(self):
        info = getattr(self.builder, "sheet_info", {}) if self.builder else {}
        if not info:
            QMessageBox.information(self, APP, "Kein Blechteil vorhanden. Reiter Blech > Blechteil.")
            return
        names = list(info)
        name = names[0]
        if len(names) > 1:
            name, ok = QInputDialog.getItem(self, "Abwicklung", "Blechteil:", names, len(names) - 1, False)
            if not ok:
                return
        body = next((bd["shape"] for bd in self.builder.bodies if bd.get("feat") is not None
                     and bd["feat"].get("name") == name), None)
        FlatDialog(self, name, SH.with_holes(info[name], body)).exec()

    def _sel_kind(self):
        """'face_plane' / 'face' / 'edge_line' / 'edge_circle' / 'edges' / None"""
        sel = self.selection
        if not sel:
            return None
        if all(s[0] == "e" for s in sel):
            if len(sel) > 1:
                return "edges"
            gt = self._sel_edge(0).geomType()
            return {"LINE": "edge_line", "CIRCLE": "edge_circle"}.get(gt, "edges")
        if len(sel) == 1 and sel[0][0] == "f":
            return "face_plane" if self._sel_face(0).geomType() == "PLANE" else "face"
        return "mixed"

    def cmd_sketch(self):
        """S like Inventor: selected face / edge / origin plane -> sketch there, otherwise choose."""
        k = self._sel_kind()
        if k == "face_plane":
            return self._sel_sketch()
        if k == "edge_line":
            return self._sel_sketch_edge()
        if k == "edge_circle":
            return self._sel_sketch_circle()
        it = self.tree.currentItem()
        if it is not None and it.data(0, Qt.UserRole) in ("XY", "XZ", "YZ"):
            return self.new_sketch(it.data(0, Qt.UserRole))
        cur = it.data(0, Qt.UserRole) if it is not None else None
        if isinstance(cur, int) and 0 <= cur < len(self.doc.features) and self.doc.features[cur]["type"] == "Arbeitsebene":
            return self.sketch_on_workplane(self.doc.features[cur]["name"])
        m = QMenu(self)
        m.addSection("2D-Skizze erstellen - Ebene wählen")
        for pl, txt in (("XY", "XY-Ebene (Draufsicht)"), ("XZ", "XZ-Ebene (Vorderansicht)"), ("YZ", "YZ-Ebene (Seitenansicht)")):
            m.addAction(txt, lambda p=pl: self.new_sketch(p))
        wps = self._workplane_names()
        if wps:
            m.addSeparator()
            for n in wps:
                m.addAction("Arbeitsebene %s" % n, lambda nn=n: self.sketch_on_workplane(nn))
        if self.shape is not None:
            m.addSeparator()
            m.addAction("Fläche im 3D anklicken ...", self.new_sketch_on_face)
        m.exec(QCursor.pos())

    # ---- Arbeitsebenen (Inventor work planes)
    def _workplane_names(self):
        return [f["name"] for f in self.doc.features if f["type"] == "Arbeitsebene"]

    def cmd_workplane(self):
        """Inventor Arbeitsebene: from the selected face, the selected plane in the browser, or a menu."""
        if self._sel_kind() == "face_plane":
            return self._sel_workplane()
        it = self.tree.currentItem()
        cur = it.data(0, Qt.UserRole) if it is not None else None
        if cur in ("XY", "XZ", "YZ"):
            return self.new_workplane({"base": cur})
        if isinstance(cur, int) and 0 <= cur < len(self.doc.features) and self.doc.features[cur]["type"] == "Arbeitsebene":
            return self.new_workplane({"base": self.doc.features[cur]["name"]})
        m = QMenu(self)
        m.addSection("Arbeitsebene - Bezug wählen")
        for pl, txt in (("XY", "Versetzt zur XY-Ebene"), ("XZ", "Versetzt zur XZ-Ebene"), ("YZ", "Versetzt zur YZ-Ebene")):
            m.addAction(txt, lambda p=pl: self.new_workplane({"base": p}))
        m.addSeparator()
        m.addAction("Gedreht (Winkel um eine Achse der Bezugsebene) ...",
                    lambda: self.new_workplane({"mode": "Winkel", "base": "XY", "off": "0"}))
        m.addAction("Mittelebene zwischen zwei Ebenen ...", lambda: self.new_workplane({"mode": "Mittelebene", "base": "XY"}))
        for n in self._workplane_names():
            m.addAction("Versetzt zu %s" % n, lambda nn=n: self.new_workplane({"base": nn}))
        if self.shape is not None:
            m.addSeparator()
            m.addAction("Fläche im 3D anklicken ...", self._pick_face_workplane)
        m.exec(QCursor.pos())

    def new_workplane(self, preset, plane=None):
        f = M.Document.new_feature("Arbeitsebene", self.doc.unique_name("Arbeitsebene"))
        f["p"].update(preset)
        if plane is not None:
            f["plane"] = plane
        dlg = FeatureDialog(self, f, self.env, self.doc.sketch_names(), self._solid_names())
        if self._run_dialog(dlg):
            dlg.apply()
            self.snapshot()
            self.doc.features.append(f)
            self.rebuild()
            self.tree.setCurrentItem(self._feat_item(len(self.doc.features) - 1))
            self.statusBar().showMessage("Arbeitsebene %s angelegt - S oder Rechtsklick > Neue Skizze skizziert darauf." % f["name"], 8000)

    def _sel_workplane(self):
        idx = self.selection[0][1]
        try:
            plane = SKM.plane_from_face(self.viewer.faces[idx])
        except Exception as e:
            QMessageBox.information(self, APP, ui(str(e)))
            return
        self._set_selection([])
        self.new_workplane({"base": "Flaeche", "off": "10"}, plane)

    def _pick_face_workplane(self):
        self.statusBar().showMessage("Ebene Fläche im 3D-Fenster anklicken ...  (Esc bricht ab)")

        def got(idx, pos=None):
            self.statusBar().clearMessage()
            try:
                plane = SKM.plane_from_face(self.viewer.faces[idx])
            except Exception as e:
                QMessageBox.information(self, APP, ui(str(e)))
                return
            self.new_workplane({"base": "Flaeche", "off": "10"}, plane)
        self.viewer.start_pick(got)

    def sketch_on_workplane(self, name):
        if not self.builder or name not in getattr(self.builder, "workplanes", {}):
            self.rebuild()
        if name not in getattr(self.builder, "workplanes", {}):
            QMessageBox.information(self, APP, "Arbeitsebene %s ist fehlerhaft oder unterdrückt." % name)
            return
        f = M.Document.new_feature("Skizze", self.doc.unique_name("Skizze"))
        f["p"]["src"] = "Arbeitsebene"
        f["p"]["wp"] = name
        f["sketch"] = SKM.new_sketch(copy.deepcopy(self.builder.workplanes[name][0]))
        self._open_sketch_editor(f, True)

    def _toggle_wp_visible(self, i):
        self.snapshot()
        f = self.doc.features[i]
        f["hide"] = not f.get("hide")
        self.rebuild()

    def cmd_edges(self, ftype):
        if self.selection and all(s[0] == "e" for s in self.selection):
            self._sel_edges_feature(ftype)
        else:
            self.pick_edges(ftype)

    def cmd_hole(self):
        if self._sel_kind() == "face_plane":
            self._sel_hole()
        else:
            self.add_feature("Bohrung")

    def cmd_shell(self):
        if self._sel_kind() == "face_plane":
            self._sel_shell()
        else:
            self.add_feature("Wandung")

    def cmd_pushpull(self):
        if self._sel_kind() == "face_plane":
            self._sel_pushpull()
        else:
            self.statusBar().showMessage("Drücken/Ziehen: zuerst eine ebene Fläche anklicken, dann Q.", 6000)

    def cmd_measure(self):
        self._sel_measure()

    def cmd_look_at(self):
        if self._sel_kind() in ("face_plane", "face"):
            self._sel_look()
        else:
            self.viewer.home()

    def cmd_delete(self):
        if self.tree.hasFocus() or not self.selection:
            if self._sel_index() is not None:
                self.delete_feature()

    def app_options(self):
        if INV.OptionsDialog(self).exec():
            self.statusBar().showMessage("Optionen gespeichert. Farbschema und ViewCube wirken nach dem Neustart.", 8000)

    def customize_keys(self):
        if INV.KeyDialog(self).exec():
            for cid, a in self.cmd_actions.items():
                INV.bind(a, cid)
            self.statusBar().showMessage("Tastenkürzel übernommen.", 5000)

    def _marking_menu(self):
        """Right click in 3D: marking menu like Inventor (part environment)."""
        last = self.last_cmd
        slots = {"N": ("2D-Skizze erstellen", self.cmd_sketch),
                 "NO": ("Extrusion", lambda: self.add_feature("Extrusion")),
                 "O": ("Drehung", lambda: self.add_feature("Drehung")),
                 "SO": ("Bohrung", self.cmd_hole),
                 "S": ("Rundung", lambda: self.cmd_edges("Rundung")),
                 "SW": ("Fase", lambda: self.cmd_edges("Fase")),
                 "W": ("Messen", self.cmd_measure),
                 "NW": ("Rückgängig", self.undo)}
        over = []
        if last and last in self.cmd_fns:
            over.append(("Wiederholen: " + INV.name(last), self.repeat_last))
            over.append(None)
        k = self._sel_kind()
        if k == "face_plane":
            over += [("Skizze auf Fläche", self._sel_sketch), ("Drücken / Ziehen", self._sel_pushpull),
                     ("Ansicht auf Fläche", self._sel_look), None]
        if self.selection:
            over.append(("Auswahl aufheben", lambda: self._set_selection([])))
        over += [("Ausgangsansicht (Home)", self.viewer.home), ("Alles zoomen", self.viewer.fit),
                 ("Vorherige Ansicht", self.viewer.prev_view), None,
                 ("Zeichnung erstellen", self.make_drawing)]
        if self.shape is not None:
            over.append(("Abwicklung erstellen (Zeichnung mit Maßen)", lambda: self.flat_of_body()))
        return slots, over

    def place_in_assembly(self):
        if self.shape is None:
            QMessageBox.information(self, APP, "Kein Körper vorhanden.")
            return
        if not self.doc.path:
            QMessageBox.information(self, APP, "Das Bauteil muss zuerst gespeichert werden - die Baugruppe verweist auf die Datei.")
            self.save_doc_as()
            if not self.doc.path:
                return
        else:
            self._write_doc(self.doc.path)
        self.open_assembly()
        self.asm_win.add_file(self.doc.path)

    # ---- recent files
    def _recent_list(self):
        v = self.settings.value("recent", []) or []
        if isinstance(v, str):          # QSettings returns a plain string for a one-element list
            v = [v]
        return [p for p in v if isinstance(p, str) and p]

    def _fill_recent(self):
        self.m_recent.clear()
        lst = self._recent_list()
        for p in lst[:10]:
            self._act(self.m_recent, p, lambda _=False, pp=p: self.open_path(pp))
        self.m_recent.setEnabled(bool(lst))

    def _add_recent(self, path):
        lst = [p for p in self._recent_list() if p != path]
        self.settings.setValue("recent", [path] + lst[:9])
        self._fill_recent()

    # ---- picking in 3D
    def pick_edges(self, ftype):
        if self.shape is None:
            QMessageBox.information(self, APP, "Kein Körper vorhanden.")
            return
        self._pick_type = ftype
        self._pick_sel = []
        self.b_pick_ok.setText("%s: Auswahl fertig" % ftype)
        self.b_pick_ok.show()
        self.b_pick_no.show()
        self.statusBar().showMessage("Kanten im 3D anklicken (nochmal klicken = abwählen), dann \"Auswahl fertig\".")
        self.viewer.start_pick_edges(self._edge_clicked)

    def _edge_clicked(self, i):
        if i in self._pick_sel:
            self._pick_sel.remove(i)
        else:
            self._pick_sel.append(i)
        self.viewer.highlight_edges(self._pick_sel)

    def _pick_done(self, ok):
        sel = list(getattr(self, "_pick_sel", []))
        edges = [self.viewer.edge_list[i][0] for i in sel if i < len(self.viewer.edge_list)]
        self.viewer.stop_pick()
        self.b_pick_ok.hide()
        self.b_pick_no.hide()
        self.statusBar().clearMessage()
        if not ok or not edges:
            return
        pts = []
        for e in edges:
            m = e.positionAt(0.5)
            pts.append("%.3f,%.3f,%.3f" % (m.x, m.y, m.z))
        f = M.Document.new_feature(self._pick_type, self.doc.unique_name(self._pick_type))
        f["p"]["sel"] = "Gewaehlte Kanten (3D-Klick)"
        f["p"]["pts"] = "; ".join(pts)
        self._finish_feature(f)

    def hole_on_face(self):
        if self.shape is None:
            QMessageBox.information(self, APP, "Kein Körper vorhanden.")
            return
        self.statusBar().showMessage("Stelle für die Bohrung auf einer ebenen Fläche anklicken ...  (Esc bricht ab)")
        self.viewer.start_pick(self._hole_picked)

    def _hole_picked(self, idx, pos):
        self.statusBar().clearMessage()
        face = self.viewer.faces[idx]
        n = face.normalAt(face.Center()) if face.geomType() == "PLANE" else None
        dname = None
        if n is not None:
            for name, vec in (("-X", (1, 0, 0)), ("+X", (-1, 0, 0)), ("-Y", (0, 1, 0)), ("+Y", (0, -1, 0)),
                              ("-Z", (0, 0, 1)), ("+Z", (0, 0, -1))):
                if abs(n.x - vec[0]) + abs(n.y - vec[1]) + abs(n.z - vec[2]) < 1e-6:
                    dname = name
        if dname is None:
            QMessageBox.information(self, APP, "Bohrung per Klick geht auf ebenen Flächen, die parallel zu einer "
                                    "Hauptebene liegen. Sonst: Skizze auf Fläche und Extrusion (Abziehen).")
            return
        f = M.Document.new_feature("Bohrung", self.doc.unique_name("Bohrung"))
        g = lambda x: ("%.1f" % x).rstrip("0").rstrip(".")
        f["p"].update({"dir": dname, "x": g(pos[0]), "y": g(pos[1]), "z": g(pos[2])})
        self._finish_feature(f)

    def _preview(self, f, index=None):
        """Rebuild a temporary copy with feature f and show it. Returns error text."""
        tmp = copy.copy(self.doc)
        feats = list(self.doc.features)
        if index is None:
            feats.append(f)
            index = len(feats) - 1
        else:
            feats[index] = f
        tmp.features = feats
        b = M.Builder(tmp)
        shape, errors, _ = b.rebuild()
        self.viewer.set_shape(shape, None, b.visible_sketches, workplanes=getattr(b, "workplanes", None))
        return errors.get(index, "")

    def _run_dialog(self, dlg, index=None):
        """Feature dialog beside the 3D view with live preview."""
        dlg.set_preview(lambda g: self._preview(g, index))
        g = self.viewer.mapToGlobal(self.viewer.rect().topLeft())
        dlg.move(g.x() + 12, g.y() + 12)
        ok = dlg.exec() == QDialog.Accepted
        if not ok:
            self._redisplay()
        return ok

    def _finish_feature(self, f):
        dlg = FeatureDialog(self, f, self.env, self.doc.sketch_names(), self._solid_names())
        if self._run_dialog(dlg):
            dlg.apply()
            self.snapshot()
            self.doc.features.append(f)
            self.rebuild()
            self.tree.setCurrentItem(self._feat_item(len(self.doc.features) - 1))

    def _solid_names(self, before=None):
        fs = self.doc.features if before is None else self.doc.features[:before]
        return [f["name"] for f in fs if M.FEATURE_TYPES[f["type"]]["solid"]]

    def _act(self, menu, text, fn, shortcut=None):
        a = QAction(text, self)
        a.triggered.connect(fn)
        if shortcut is not None:
            a.setShortcut(shortcut)
        menu.addAction(a)
        return a

    # ---- document state
    def mark_dirty(self, on=True):
        self.dirty = on
        self.update_title()

    def maybe_save(self):
        """Ask before discarding changes. Returns False when the user cancels."""
        if not getattr(self, "dirty", False):
            return True
        r = QMessageBox.question(self, APP, "Das Bauteil \"%s\" wurde geändert.\nÄnderungen speichern?" %
                                 (self.doc.meta.get("benennung") or "Unbenannt"),
                                 QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel, QMessageBox.Save)
        if r == QMessageBox.Cancel:
            return False
        if r == QMessageBox.Save:
            self.save_doc()
            return not self.dirty
        self.dirty = False
        return True

    def snapshot(self):
        self.mark_dirty(True)
        self.undo_stack.append(json.dumps(self.doc.to_dict()))
        self.undo_stack = self.undo_stack[-80:]
        self.redo_stack.clear()

    def _restore(self, s):
        d = json.loads(s)
        self.doc.params, self.doc.features, self.doc.meta = d["params"], d["features"], d["meta"]
        self.doc.drawing = d.get("drawing")
        self.refresh_all()

    def undo(self):
        if self.undo_stack:
            self.redo_stack.append(json.dumps(self.doc.to_dict()))
            self._restore(self.undo_stack.pop())

    def redo(self):
        if self.redo_stack:
            self.undo_stack.append(json.dumps(self.doc.to_dict()))
            self._restore(self.redo_stack.pop())

    # ---- updates (like PA Schematic / PA Rechnung)
    def update_dialog(self):
        UPD.make_dialog(self).exec()

    def dragEnterEvent(self, ev):
        if ev.mimeData().hasUrls() and any(u.toLocalFile().lower().endswith((UPD.EXT, ".pacad", ".pacadasm", ".ipt", ".iam", ".idw", ".ipn", ".step", ".stp",
                                                                                ".iges", ".igs", ".stl", ".brep", ".dxf", ".dwg"))
                                           for u in ev.mimeData().urls()):
            ev.acceptProposedAction()

    def dropEvent(self, ev):
        for u in ev.mimeData().urls():
            p = u.toLocalFile()
            if p.lower().endswith(UPD.EXT):
                UPD.make_dialog(self).install(p)
                return
            if p.lower().endswith((".pacadasm", ".iam", ".idw", ".ipn")):
                self.open_path(p)
                return
            if os.path.isfile(p) and self.maybe_save():
                self.open_path(p)
                return

    def update_title(self, *_a):
        n = os.path.basename(self.doc.path) if self.doc.path else "Unbenannt"
        self.setWindowTitle("%s %s  -  [Projekt: %s]  %s%s" % (APP, VERSION, PRJ.name(), n,
                                                               " *" if getattr(self, "dirty", False) else ""))

    def refresh_all(self):
        self.e_ben.setText(self.doc.meta.get("benennung", ""))
        self.e_znr.setText(self.doc.meta.get("zeichnungsnr", ""))
        self._fill_materials(self.doc.meta.get("werkstoff", M.DEFAULT_MATERIAL))
        self.rebuild()
        self.update_title()

    def rebuild(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.builder = M.Builder(self.doc)
            self.shape, self.errors, perr = self.builder.rebuild()
            self.env, values, _ = self.doc.eval_params()
            self._fill_params(values, perr)
            self._fill_tree()
            self.mp = None
            if self.shape is not None:
                try:
                    self.mp = M.mass_properties(self.shape, self.doc.material()["rho"])
                except Exception:
                    self.mp = None
            self.ver += 1
            self._redisplay()
            self._fill_phys()
            self._fill_bom()
            msg = "Features: %d   |   Körper: %d" % (len(self.doc.features), len(self.builder.bodies))
            if self.mp and self.doc.material()["rho"]:
                msg += "   |   Masse: %s kg" % num(self.mp["mass_kg"], 3)
            elif self.mp:
                msg += "   |   kein Werkstoff"
            if self.errors:
                msg += "   |   FEHLER in %d Feature(s)" % len(self.errors)
            self.statusBar().showMessage(msg)
        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, APP, "Neuaufbau fehlgeschlagen:\n%s" % e)
        finally:
            QApplication.restoreOverrideCursor()

    def _redisplay(self):
        if getattr(self, "selection", None):
            self.selection = []
            self._fill_selbar()
        cog = self.mp["center"] if (self.mp and self.cb_cog.isChecked()) else None
        sks = self.builder.visible_sketches if self.builder else ()
        wps = getattr(self.builder, "workplanes", None) if self.builder else None
        try:
            cmap = M.color_map(self.shape, self.doc.meta)
        except Exception:
            cmap = None
        self.viewer.set_shape(self.shape, cog, sks, workplanes=wps, colors=cmap)

    def bom_rows(self):
        try:
            return self.builder.bom() if self.builder else []
        except Exception:
            return []

    def _fill_bom(self):
        BOM.fill_widget(self.btab, self.bom_rows(), self.doc.meta.get("bom_edit"), "part", num)

    def bom_table(self):
        """parts list for the drawing sheet (with the edits of the BOM editor)"""
        return BOM.drawing_table(self.bom_rows(), self.doc.meta.get("bom_edit"), "part", num)

    def export_info(self):
        m = self.doc.meta
        out = [("Benennung", m.get("benennung", "")), ("Zeichnungsnr.", m.get("zeichnungsnr", "")),
               ("Werkstoff", m.get("werkstoff", ""))]
        if self.doc.path:
            out.append(("Datei", os.path.basename(self.doc.path)))
        out.append(("Projekt", PRJ.name()))
        return [x for x in out if x[1]]

    def _export_folder(self):
        return os.path.dirname(self.doc.path) if self.doc.path else PRJ.start_dir(self.doc_kind())

    def _bom_title(self):
        return "Stückliste %s" % (self.doc.meta.get("zeichnungsnr") or self.doc.meta.get("benennung") or "")

    def edit_bom(self, parent=None):
        dlg = BOM.BomEditor(parent or self, self.bom_rows(), self.doc.meta.get("bom_edit"), "part",
                            self._bom_title().strip(), self.export_info(), num, self._export_folder())
        if dlg.exec() != QDialog.Accepted:
            return None
        self.snapshot()
        self.doc.meta["bom_edit"] = dlg.result()
        self._fill_bom()
        self.ver += 1
        return self.bom_table()

    def export_bom(self, fmt):
        BOM.export_bom(self, fmt, self.bom_rows(), self.doc.meta.get("bom_edit"), "part", self._bom_title().strip(),
                       self.export_info(), num, self._export_folder())

    def export_params(self, fmt):
        self.docks["params"].show()
        BOM.export_table(self.ptab, fmt, "Parameter %s" % (self.doc.meta.get("benennung") or ""))

    def export_phys(self):
        p = BOM._ask_path(self, "Physik als PDF", "pdf", "Physik_%s" % (self.doc.meta.get("benennung") or "Bauteil"),
                          self._export_folder())
        if p:
            BOM.text_to_pdf(p, "Physik (iProperties) - %s" % self.doc.meta.get("benennung", ""), self.phys.toHtml())
            self.statusBar().showMessage("Exportiert: %s" % p, 5000)

    def _bom_menu(self, pos):
        m = QMenu(self)
        m.addAction("Stückliste bearbeiten ...", self.edit_bom)
        m.addSeparator()
        m.addAction("Als Excel exportieren ...", lambda: self.export_bom("xlsx"))
        m.addAction("Als PDF exportieren ...", lambda: self.export_bom("pdf"))
        m.addAction("Als CSV exportieren ...", lambda: self.export_bom("csv"))
        m.addAction("Kopieren (für Excel)", lambda: BOM.copy_table(self.btab))
        m.exec(self.btab.viewport().mapToGlobal(pos))

    def _fill_tree(self):
        cur = self._sel_index()
        self.tree.clear()
        root = QTreeWidgetItem([self.doc.meta.get("benennung", "Bauteil"), "Bauteil", ""])
        f = QFont()
        f.setBold(True)
        root.setFont(0, f)
        self.tree.addTopLevelItem(root)
        org = QTreeWidgetItem(["Ursprung", "Ordner", ""])
        org.setData(0, Qt.UserRole, "origin")
        for pl, txt in (("YZ", "YZ-Ebene"), ("XZ", "XZ-Ebene"), ("XY", "XY-Ebene")):
            oi = QTreeWidgetItem([txt, "Ebene", ""])
            oi.setData(0, Qt.UserRole, pl)
            oi.setToolTip(0, "Doppelklick oder S: Skizze auf dieser Ebene")
            org.addChild(oi)
        for txt in ("X-Achse", "Y-Achse", "Z-Achse", "Mittelpunkt"):
            org.addChild(QTreeWidgetItem([txt, "Achse" if "Achse" in txt else "Punkt", ""]))
        root.addChild(org)
        for i, ft in enumerate(self.doc.features):
            spec = M.FEATURE_TYPES[ft["type"]]
            st = ui(spec.get("fixed_op", ft.get("op", ""))) if spec["solid"] else "-"
            if ft["type"] == "Skizze":
                dof = self.builder.sketch_dof.get(i) if self.builder else None
                st = "-" if dof is None else ("voll bestimmt" if dof == 0 else "%d FG offen" % dof)
            if ft["type"] == "Arbeitsebene":
                pp = ft["p"]
                st = {"Winkel": "%s° zu %s" % (pp.get("ang", ""), pp.get("base", "")),
                      "Mittelebene": "Mitte %s / %s" % (pp.get("base", ""), pp.get("base2", ""))}.get(
                    pp.get("mode"), "%s mm zu %s" % (pp.get("off", ""), ui(pp.get("base", ""))))
                if ft.get("hide"):
                    st += " (ausgeblendet)"
            it = QTreeWidgetItem([ft["name"], ui(ft["type"]), st])
            it.setData(0, Qt.UserRole, i)
            if ft["type"] == "Skizze":
                it.setForeground(0, QBrush(QColor("#6cb6ff")))
            if ft["type"] == "Arbeitsebene":
                it.setForeground(0, QBrush(QColor("#ffb340")))
            if ft.get("suppressed"):
                for c in range(3):
                    it.setForeground(c, QBrush(QColor("#6e7686")))
                it.setText(2, "unterdrückt")
            if i in self.errors:
                for c in range(3):
                    it.setForeground(c, QBrush(QColor("#ff453a")))
                it.setToolTip(0, ui(self.errors[i]))
                it.setToolTip(2, ui(self.errors[i]))
                it.setText(2, "FEHLER")
            root.addChild(it)
        eop = QTreeWidgetItem(["Bauteilende", "", ""])
        eop.setForeground(0, QBrush(QColor("#c0392b")))
        eop.setData(0, Qt.UserRole, "eop")
        root.addChild(eop)
        root.setExpanded(True)
        if cur is not None and 0 <= cur < len(self.doc.features):
            self.tree.setCurrentItem(self._feat_item(cur))

    def _fill_params(self, values, perr):
        self.ptab.blockSignals(True)
        self.ptab.setRowCount(len(self.doc.params))
        for r, p in enumerate(self.doc.params):
            self.ptab.setItem(r, 0, QTableWidgetItem(p["name"]))
            self.ptab.setItem(r, 1, QTableWidgetItem(p["expr"]))
            if p["name"] in perr:
                it = QTableWidgetItem("Fehler")
                it.setForeground(QBrush(QColor("#ff453a")))
                it.setToolTip(perr[p["name"]])
            else:
                it = QTableWidgetItem(num(values.get(p["name"], 0), 3).rstrip("0").rstrip(","))
            it.setFlags(it.flags() & ~Qt.ItemIsEditable)
            self.ptab.setItem(r, 2, it)
            self.ptab.setItem(r, 3, QTableWidgetItem(p.get("comment", "")))
        self.ptab.blockSignals(False)

    def _fill_phys(self):
        mat = self.doc.material()
        if not self.mp:
            self.phys.setHtml("<i>Kein Körper vorhanden.</i>")
            return
        mp = self.mp
        c, t, p, bb = mp["center"], mp["tensor"], mp["principal"], mp["bbox"]
        rows = [
            ("Werkstoff", self.doc.meta.get("werkstoff")), ("Dichte", "%s g/cm³" % num(mat["rho"]) if mat["rho"] else "-"),
            ("E-Modul", "%s N/mm²" % num(mat["E"], 0 if mat["E"] >= 10 else 2) if mat["E"] else "-"),
            ("Streckgrenze f<sub>y</sub>", "%s N/mm²" % num(mat["fy"], 0 if mat["fy"] >= 10 else 2) if mat["fy"] else "-"),
            ("Zugfestigkeit R<sub>m</sub>", "%s N/mm²" % num(mat["rm"], 0 if mat["rm"] >= 10 else 2) if mat.get("rm") else "-"),
            ("Norm / Nummer", mat.get("norm") or "-"),
            ("Hinweis", mat.get("note") or "-"),
            None,
            ("<b>Masse</b>", "<b>%s kg</b>" % num(mp["mass_kg"], 3) if mat["rho"] else "<b>-</b> (kein Werkstoff)"),
            ("Gewichtskraft", "%s N" % num(mp["weight_N"], 1) if mat["rho"] else "-"),
            ("Volumen", "%s cm³" % num(mp["volume_mm3"] / 1000, 2)), ("Oberfläche", "%s cm²" % num(mp["area_mm2"] / 100, 2)),
            ("Abmessungen X/Y/Z", "%s / %s / %s mm" % (num(bb[3] - bb[0], 1), num(bb[4] - bb[1], 1), num(bb[5] - bb[2], 1))),
            None,
            ("<b>Schwerpunkt</b> X", "%s mm" % num(c[0], 2)), ("Y", "%s mm" % num(c[1], 2)), ("Z", "%s mm" % num(c[2], 2)),
            None,
            ("<b>Massenträgheit</b> [kg·mm²]", "bez. Schwerpunkt"),
            ("I<sub>xx</sub> / I<sub>yy</sub> / I<sub>zz</sub>", "%s / %s / %s" % (num(t[0][0], 1), num(t[1][1], 1), num(t[2][2], 1))),
            ("I<sub>xy</sub> / I<sub>xz</sub> / I<sub>yz</sub>", "%s / %s / %s" % (num(t[0][1], 1), num(t[0][2], 1), num(t[1][2], 1))),
            ("Hauptmomente I1 / I2 / I3", "%s / %s / %s" % (num(p[0], 1), num(p[1], 1), num(p[2], 1))),
        ]
        html = "<h3>Physikalische Eigenschaften</h3><table cellpadding=2>"
        for row in rows:
            html += "<tr><td colspan=2><hr></td></tr>" if row is None else \
                "<tr><td>%s</td><td align=right>%s</td></tr>" % row
        self.phys.setHtml(html + "</table>")

    # ---- sketches
    def _open_sketch_editor(self, f, new):
        params_before = copy.deepcopy(self.doc.params)
        sk = copy.deepcopy(f["sketch"])
        dlg = SKU.SketchDialog(self, sk, SketchHost(self, f["name"]), f["name"])
        if dlg.exec() == QDialog.Accepted:
            cur = self.doc.params
            self.doc.params = params_before
            self.snapshot()
            self.doc.params = cur
            f["sketch"] = sk
            if new:
                self.doc.features.append(f)
            self.rebuild()
            if new:
                self.tree.setCurrentItem(self._feat_item(len(self.doc.features) - 1))
                self.viewer.view("Iso")
                faces = self.builder.sketches.get(f["name"], (None,))[0] if self.builder else None
                if isinstance(faces, list) and faces:
                    self.statusBar().showMessage("Skizze fertig. Extrusion (E) oder Drehung (R) wählen und dort das "
                                                 "Profil anklicken - der Rest der Skizze bleibt für später.", 12000)
                else:
                    self.statusBar().showMessage("Skizze hat noch keine geschlossene Kontur - Skizze doppelklicken "
                                                 "und schließen, dann Extrusion (Taste E).", 10000)
        else:
            self.doc.params = params_before

    def new_sketch(self, src):
        f = M.Document.new_feature("Skizze", self.doc.unique_name("Skizze"))
        f["p"]["src"] = src
        f["sketch"] = SKM.new_sketch(SKM.plane_for(src, 0.0))
        self._open_sketch_editor(f, True)

    def new_sketch_on_face(self):
        if self.shape is None:
            QMessageBox.information(self, APP, "Es gibt noch keinen Körper. Bitte zuerst eine Skizze auf einer Ebene anlegen.")
            return
        self.statusBar().showMessage("Ebene Fläche im 3D-Fenster anklicken ...  (Esc bricht ab)")
        self.viewer.start_pick(self._face_picked)

    def _face_dbl(self, idx, pos=None):
        """Double click on a planar face: start a sketch there (like Inventor)."""
        try:
            if self.viewer.faces[idx].geomType() == "PLANE":
                self._face_picked(idx, pos)
            else:
                self.statusBar().showMessage("Skizzen gehen nur auf ebenen Flächen.", 5000)
        except Exception:
            pass

    def open_assembly(self, path=None):
        if self.asm_win is not None:
            try:
                self.asm_win.isVisible()        # deleted C++ object -> RuntimeError
            except RuntimeError:
                self.asm_win = None
        if self.asm_win is None:
            self.asm_win = ASMU.AsmWindow(self, Viewer3D, num, ui)
        self.asm_win.show()
        self.asm_win.raise_()
        self.asm_win.activateWindow()
        self.asm_win.start()
        if path:
            self.asm_win.open_path(path)

    def _face_picked(self, idx, pos=None, offset=0.0):
        self.statusBar().clearMessage()
        try:
            face = self.viewer.faces[idx]
            plane = SKM.plane_from_face(face)
        except Exception as e:
            QMessageBox.information(self, APP, ui(str(e)))
            return
        if offset:
            plane = SKM.plane_offset(plane, offset)
        self._sketch_on_plane(plane, face.Edges())

    def _sketch_on_plane(self, plane, ref_edges=()):
        f = M.Document.new_feature("Skizze", self.doc.unique_name("Skizze"))
        f["p"]["src"] = "Flaeche"
        f["sketch"] = SKM.new_sketch(plane)
        if ref_edges:
            SKM.project_edges(f["sketch"], ref_edges)
        self._open_sketch_editor(f, True)

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Escape:
            self._escape()
        else:
            super().keyPressEvent(ev)

    # ---- selection in 3D (click = select, Ctrl/Shift = add)
    def _escape(self):
        if self.viewer.pick_cb or self.viewer.edge_cb:
            self._pick_done(False)
        else:
            self._set_selection([])

    def _on_select(self, item, add):
        sel = list(self.selection) if add else []
        if item is not None:
            same = [s for s in sel if s[0] == item[0] and s[1] == item[1]]
            if same:
                sel.remove(same[0])
            else:
                sel.append(item)
        self._set_selection(sel)

    def _set_selection(self, sel):
        # drop entries that no longer exist (model rebuilt, edges hidden ...)
        V = self.viewer
        sel = [x for x in sel if (x[0] == "f" and 0 <= x[1] < len(V.faces)) or
               (x[0] == "e" and 0 <= x[1] < len(V.edge_list)) or x[0] not in ("f", "e")]
        self.selection = sel
        self.viewer.show_selection(sel)
        self._fill_selbar()

    def _sel_face(self, i):
        return self.viewer.faces[self.selection[i][1]]

    def _sel_edge(self, i):
        return self.viewer.edge_list[self.selection[i][1]][0]

    def _fill_selbar(self):
        bar = self.selbar
        bar.clear()
        sel = self.selection
        if not sel:
            bar.hide()
            return
        faces = [s for s in sel if s[0] == "f"]
        edges = [s for s in sel if s[0] == "e"]
        if len(sel) == 1 and faces:
            gt = self._sel_face(0).geomType()
            title = {"PLANE": "Fläche (eben)", "CYLINDER": "Fläche (Zylinder)"}.get(gt, "Fläche")
        elif len(sel) == 1:
            gt = self._sel_edge(0).geomType()
            title = {"LINE": "Kante (gerade)", "CIRCLE": "Kante (Kreis/Bogen)"}.get(gt, "Kante")
        else:
            title = "%d Flächen, %d Kanten" % (len(faces), len(edges))
        lab = QLabel("Auswahl: " + title)
        bar.addWidget(lab)

        snap = list(sel)

        def act(text, fn, tip=""):
            a = bar.addAction(text)
            a.setToolTip(tip or text)
            # only act on the selection this bar was built for
            a.triggered.connect(lambda *_a, fn=fn: fn() if (fn is not None and
                                (self.selection == snap or not snap)) else None)
        if len(sel) == 1 and faces and self._sel_face(0).geomType() == "PLANE":
            act("Skizze", self._sel_sketch, "Neue Skizze auf dieser Fläche (wie Doppelklick)")
            act("Skizze + Abstand", self._sel_sketch_offset, "Skizze auf einer parallelen Ebene im Abstand zur Fläche")
            act("Arbeitsebene", self._sel_workplane, "Arbeitsebene versetzt zu dieser Fläche (bleibt im Browser, Skizzen darauf)")
            act("Ziehen", self._sel_pushpull, "Umriss der Fläche extrudieren - nach außen (Vereinigen) oder nach innen (Abziehen)")
            act("Bohrung", self._sel_hole, "Bohrung an der angeklickten Stelle")
            act("Wandung", self._sel_shell, "Körper aushöhlen, diese Fläche bleibt offen")
            act("Senkrecht", self._sel_look, "Blick senkrecht auf die Fläche")
        if len(sel) == 1 and edges:
            gt = self._sel_edge(0).geomType()
            if gt == "LINE":
                act("Skizze durch Kante", self._sel_sketch_edge, "Skizze auf einer Ebene, die diese Kante enthält (Winkel zur Nachbarfläche wählbar)")
            elif gt == "CIRCLE":
                act("Skizze in Kreisebene", self._sel_sketch_circle, "Skizze in der Ebene der Kreiskante, Ursprung in der Kreismitte")
        if edges and not faces:
            act("Rundung", lambda: self._sel_edges_feature("Rundung"), "Gewählte Kanten runden")
            act("Fase", lambda: self._sel_edges_feature("Fase"), "Gewählte Kanten fasen")
        act("Farbe", self.cmd_color, "Den gewählten Flächen und Kanten eine Farbe geben oder die Farbe entfernen")
        act("Messen", self._sel_measure, "Länge, Fläche, Radius; bei zwei Elementen Abstand und Winkel")
        act("\u2715", lambda: self._set_selection([]), "Auswahl aufheben (Esc)")
        bar.show()
        self.statusBar().showMessage("Strg oder Umschalt + Klick: weitere Elemente wählen.  Esc: Auswahl aufheben.", 6000)

    # ---- colours for body, faces and edges
    def cmd_color(self):
        if self.shape is None:
            QMessageBox.information(self, APP, "Kein Körper vorhanden.")
            return
        sel = list(getattr(self, "selection", None) or [])
        fkeys, ekeys = [], []
        for it in sel:
            try:
                if it[0] == "f":
                    fkeys.append(M.face_key(self.viewer.faces[it[1]]))
                elif it[0] == "e":
                    ekeys.append(M.edge_key(self.viewer.edge_list[it[1]][0]))
            except Exception:
                pass
        meta = self.doc.meta
        if fkeys or ekeys:
            what = ", ".join(t for t in ("%d Fläche%s" % (len(fkeys), "" if len(fkeys) == 1 else "n") if fkeys else "",
                                         "%d Kante%s" % (len(ekeys), "" if len(ekeys) == 1 else "n") if ekeys else "") if t)
            cur = (M.color_of(meta, "flaechen", fkeys[0]) if fkeys else M.color_of(meta, "kanten", ekeys[0]))
        else:
            what = "Ganzer Körper"
            cur = (meta.get("farben") or {}).get("koerper")
        dlg = ColorDialog(self, what, cur, self.settings)
        if dlg.exec() != QDialog.Accepted:
            return
        col = dlg.result_color                      # "#rrggbb" or None = remove
        self.snapshot()
        if fkeys or ekeys:
            if fkeys:
                M.set_color(meta, "flaechen", fkeys, col)
            if ekeys:
                M.set_color(meta, "kanten", ekeys, col)
        else:
            M.set_color(meta, "koerper", [], col)
        self._redisplay()
        self.update_title()
        self._asm_refresh()
        self.statusBar().showMessage("%s: %s" % (what, ("Farbe %s" % col) if col else "Farbe entfernt"), 6000)

    def clear_colors(self):
        if not M.has_colors(self.doc.meta):
            self.statusBar().showMessage("Das Bauteil hat keine eigenen Farben.", 5000)
            return
        self.snapshot()
        self.doc.meta.pop("farben", None)
        self._redisplay()
        self.update_title()
        self.statusBar().showMessage("Alle Farben entfernt.", 5000)

    def _sel_sketch(self):
        idx, pos = self.selection[0][1], self.selection[0][2]
        self._set_selection([])
        self._face_picked(idx, pos)

    def _sel_sketch_offset(self):
        idx = self.selection[0][1]
        d, ok = QInputDialog.getDouble(self, "Skizze mit Abstand", "Abstand zur Fläche in mm\n(positiv = nach außen, negativ = in den Körper):",
                                       10.0, -1e5, 1e5, 2)
        if not ok:
            return
        self._set_selection([])
        self._face_picked(idx, None, d)

    def _sel_pushpull(self):
        face = self._sel_face(0)
        try:
            plane = SKM.plane_from_face(face)
        except Exception as e:
            QMessageBox.information(self, APP, ui(str(e)))
            return
        self._set_selection([])
        f = M.Document.new_feature("Skizze", self.doc.unique_name("Skizze"))
        f["p"]["src"] = "Flaeche"
        f["sketch"] = SKM.new_sketch(plane)
        SKM.project_edges(f["sketch"], face.Edges(), as_ref=False)
        self.snapshot()
        self.doc.features.append(f)
        self.rebuild()
        e = M.Document.new_feature("Extrusion", self.doc.unique_name("Extrusion"))
        e["p"]["sk"] = f["name"]
        dlg = FeatureDialog(self, e, self.env, self.doc.sketch_names(), self._solid_names())
        dlg.setWindowTitle("Fläche ziehen - Abstand in mm (Abziehen = nach innen)")
        if self._run_dialog(dlg):
            dlg.apply()
            self.doc.features.append(e)
            self.rebuild()
        else:
            self.doc.features.remove(f)
            self.undo_stack.pop()
            self.rebuild()

    def _sel_hole(self):
        idx, pos = self.selection[0][1], self.selection[0][2]
        self._set_selection([])
        self._hole_picked(idx, pos)

    def _sel_shell(self):
        face = self._sel_face(0)
        n = face.normalAt(face.Center())
        key = None
        for k, v in (("oben (>Z)", (0, 0, 1)), ("unten (<Z)", (0, 0, -1)), ("vorne (<Y)", (0, -1, 0)),
                     ("hinten (>Y)", (0, 1, 0)), ("links (<X)", (-1, 0, 0)), ("rechts (>X)", (1, 0, 0))):
            if abs(n.x - v[0]) + abs(n.y - v[1]) + abs(n.z - v[2]) < 1e-6:
                key = k
        if key is None:
            QMessageBox.information(self, APP, "Wandung geht mit Flächen, die zu einer Hauptebene parallel sind.")
            return
        self._set_selection([])
        f = M.Document.new_feature("Wandung", self.doc.unique_name("Wandung"))
        f["p"]["face"] = key
        self._finish_feature(f)

    def _sel_look(self):
        face = self._sel_face(0)
        c = face.Center()
        n = face.normalAt(c)
        self.viewer.look_at((c.x, c.y, c.z), (n.x, n.y, n.z))

    def _sel_sketch_edge(self):
        edge = self._sel_edge(0)
        adj = [f for f in (self.shape.Faces() if self.shape is not None else [])
               if f.geomType() == "PLANE" and any(edge.isSame(e) for e in f.Edges())]
        ref_n = None
        if adj:
            c = adj[0].Center()
            n = adj[0].normalAt(c)
            ref_n = (n.x, n.y, n.z)
        else:
            t = edge.endPoint() - edge.startPoint()
            for cnd in ((0, 0, 1), (0, 1, 0), (1, 0, 0)):
                if abs(cq.Vector(*cnd).dot(t.normalized())) < 0.9:
                    ref_n = cnd
                    break
        ang, ok = QInputDialog.getDouble(self, "Skizze durch Kante",
                                         "Winkel der Skizzenebene in Grad\n(0 = senkrecht zur Nachbarfläche, 90 = in der Nachbarfläche):",
                                         0.0, -180, 180, 1)
        if not ok:
            return
        plane = SKM.plane_through_edge(edge, ref_n, ang)
        self._set_selection([])
        self._sketch_on_plane(plane, [edge])

    def _sel_sketch_circle(self):
        edge = self._sel_edge(0)
        plane = SKM.plane_of_circle(edge)
        self._set_selection([])
        self._sketch_on_plane(plane, [edge])

    def _sel_edges_feature(self, ftype):
        self._pick_type = ftype
        self._pick_sel = [s[1] for s in self.selection if s[0] == "e"]
        self._set_selection([])
        self._pick_done(True)

    def _sel_measure(self):
        """Measure panel (Inventor): stays open, click faces/edges/corners; the current
        selection is taken over as the first elements."""
        m = getattr(self, "_meas", None)
        if m is not None and m.active():
            m.panel.raise_()
            return
        pre, hl = [], []
        for k, it in enumerate(self.selection[:2]):
            try:
                pos = it[2] if len(it) > 2 else (0, 0, 0)
                if it[0] == "f":
                    pre.append(MEAS.item_face(self._sel_face(k), pos))
                else:
                    pre.append(MEAS.item_edge(self._sel_edge(k), pos))
                hl.append(it)
            except Exception:
                pass
        self._set_selection([])
        self._meas = MEAS.Measure3D(self, self.viewer, "Bauteil", on_end=lambda: self._set_selection([]))
        self._meas.hl = hl
        self._meas.start(pre)
        self._meas._highlight()

    # ---- feature handling
    def _toggle_share(self, i):
        self.snapshot()
        f = self.doc.features[i]
        f["p"]["share"] = "0" if str(f["p"].get("share", "0")) == "1" else "1"
        self.rebuild()

    def _feat_item(self, i):
        root = self.tree.topLevelItem(0)
        if root is None:
            return None
        for k in range(root.childCount()):
            if root.child(k).data(0, Qt.UserRole) == i:
                return root.child(k)
        return None

    def _tree_dbl(self, it, _col=0):
        d = it.data(0, Qt.UserRole)
        if d in ("XY", "XZ", "YZ"):
            self.new_sketch(d)
        elif isinstance(d, int):
            self.edit_feature()

    def _sel_index(self):
        it = self.tree.currentItem()
        if it is None:
            return None
        i = it.data(0, Qt.UserRole)
        return i if isinstance(i, int) else None

    def add_feature(self, ftype, preset=None):
        f = M.Document.new_feature(ftype, self.doc.unique_name(ui(ftype)))
        if preset:
            f["p"].update(preset)
        sks = self.doc.sketch_names()
        if ftype in ("Extrusion", "Drehung"):
            if not sks:
                QMessageBox.information(self, APP, "Dafür wird eine Skizze benötigt.\nZuerst \"Skizze > Neue Skizze ...\" wählen.")
                return
            vis = [x["name"] for x in self.doc.features if x["type"] == "Skizze" and self.builder
                   and any(x["sketch"] is v for v in self.builder.visible_sketches)]
            free = [s for s in sks if s in vis]
            f["p"]["sk"] = (free or sks)[-1]
        if ftype == "Blechteil":
            if not sks:
                QMessageBox.information(self, APP, "Blechteil: zuerst eine Skizze mit der Außenkontur (nur Linien) zeichnen, "
                                        "z.B. Rechteck 300 x 200 - das ist das Außenmaß des fertigen Teils.")
                return
            f["p"]["sk"] = sks[-1]
            mat = str(self.doc.meta.get("werkstoff", ""))
            f["p"]["k"] = "0,45" if mat.startswith("Edelstahl") else ("0,43" if mat.startswith("Aluminium") else "0,44")
        if ftype in ("Sweeping", "Erhebung", "Gestell"):
            need = 1 if ftype == "Gestell" else 2
            if len(sks) < need:
                QMessageBox.information(self, APP, {
                    "Sweeping": "Sweeping braucht zwei Skizzen: das Profil (geschlossen, quer zum Pfadanfang) und den Pfad (Linienzug).",
                    "Erhebung": "Erhebung braucht mindestens zwei Skizzen mit je einer geschlossenen Kontur auf verschiedenen Ebenen.",
                    "Gestell": "Der Gestell-Generator braucht eine Skizze mit Linien als Skelett (z.B. Rahmen, Geländer)."}[ftype])
                return
            if ftype == "Sweeping":
                f["p"]["sk"], f["p"]["path"] = sks[-2], sks[-1]
            elif ftype == "Erhebung":
                f["p"]["skl"] = "; ".join(sks[-2:])
            else:
                f["p"]["sk"] = sks[-1]
                f["p"]["size"] = next((k for k in PROF.flat("Vierkantrohr") if k.endswith("40 x 40 x 3")), "")
        if ftype == "Muster":
            names = self._solid_names()
            if not names:
                QMessageBox.information(self, APP, "Es gibt noch kein Feature, das wiederholt werden kann.")
                return
            f["p"]["ref"] = names[-1]
        dlg = FeatureDialog(self, f, self.env, sks, self._solid_names())
        if self._run_dialog(dlg):
            dlg.apply()
            self.snapshot()
            self.doc.features.append(f)
            self.rebuild()
            self.tree.setCurrentItem(self._feat_item(len(self.doc.features) - 1))
            if len([x for x in self.doc.features if M.FEATURE_TYPES[x["type"]]["solid"]]) == 1:
                self.viewer.view("Iso")

    def edit_feature(self, props=False):
        i = self._sel_index()
        if i is None:
            return
        cur = self.doc.features[i]
        if cur["type"] == "Skizze" and not props:
            self._open_sketch_editor(cur, False)
            return
        f = json.loads(json.dumps(cur))
        dlg = FeatureDialog(self, f, self.env, self.doc.sketch_names(before=i), self._solid_names(before=i))
        if self._run_dialog(dlg, i):
            dlg.apply()
            self.snapshot()
            if f["name"] != cur["name"]:
                for x in self.doc.features:
                    if cur["type"] == "Skizze" and x["type"] in ("Extrusion", "Drehung") and x["p"].get("sk") == cur["name"]:
                        x["p"]["sk"] = f["name"]
                    if x["type"] == "Muster" and x["p"].get("ref") == cur["name"]:
                        x["p"]["ref"] = f["name"]
                    if x["p"].get("body") == cur["name"]:
                        x["p"]["body"] = f["name"]
                    if cur["type"] == "Arbeitsebene":
                        for k in ("base", "base2", "wp"):
                            if x["p"].get(k) == cur["name"]:
                                x["p"][k] = f["name"]
            self.doc.features[i] = f
            self.rebuild()

    def delete_feature(self):
        i = self._sel_index()
        if i is None:
            return
        self.snapshot()
        f = self.doc.features[i]
        if f["type"] == "Skizze":
            names = {c.get("val") for c in f["sketch"]["cons"] if c["t"] in SKM.DIM_TYPES}
            self.doc.params = [p for p in self.doc.params if p["name"] not in names]
        del self.doc.features[i]
        self.rebuild()

    def toggle_suppress(self):
        i = self._sel_index()
        if i is None:
            return
        self.snapshot()
        f = self.doc.features[i]
        f["suppressed"] = not f.get("suppressed")
        self.rebuild()

    def _move(self, d):
        i = self._sel_index()
        if i is None or not (0 <= i + d < len(self.doc.features)):
            return
        self.snapshot()
        fs = self.doc.features
        fs[i], fs[i + d] = fs[i + d], fs[i]
        self.rebuild()
        self.tree.setCurrentItem(self._feat_item(i + d))

    def move_up(self):
        self._move(-1)

    def move_down(self):
        self._move(1)

    def _tree_menu(self, pos):
        m = QMenu(self)
        i = self._sel_index()
        it = self.tree.currentItem()
        if it is not None and it.data(0, Qt.UserRole) in ("XY", "XZ", "YZ"):
            self._act(m, "Neue Skizze", lambda: self.new_sketch(it.data(0, Qt.UserRole)))
            m.exec(self.tree.viewport().mapToGlobal(pos))
            return
        if i is None:
            return
        if self.doc.features[i]["type"] == "Arbeitsebene":
            wn = self.doc.features[i]["name"]
            self._act(m, "Neue Skizze", lambda: self.sketch_on_workplane(wn))
            self._act(m, "Arbeitsebene bearbeiten", self.edit_feature)
            self._act(m, "Neue Arbeitsebene versetzt dazu", lambda: self.new_workplane({"base": wn}))
            self._act(m, "Sichtbarkeit ein/aus", lambda: self._toggle_wp_visible(i))
        elif self.doc.features[i]["type"] == "Skizze":
            self._act(m, "Skizze bearbeiten", self.edit_feature)
            self._act(m, "Eigenschaften (Ebene, Abstand, Name)", lambda: self.edit_feature(True))
            ff = self.doc.features[i]
            sh_on = str(ff["p"].get("share", "0")) == "1"
            self._act(m, ("Gemeinsame Nutzung beenden" if sh_on else "Skizze gemeinsam nutzen (sichtbar lassen)"),
                      lambda: self._toggle_share(i))
        else:
            self._act(m, "Feature bearbeiten", self.edit_feature)
        self._act(m, "Features unterdrücken ein/aus", self.toggle_suppress)
        self._act(m, "Nach oben", self.move_up)
        self._act(m, "Nach unten", self.move_down)
        m.addSeparator()
        self._act(m, "Löschen", self.delete_feature)
        m.exec(self.tree.viewport().mapToGlobal(pos))

    # ---- parameters
    def add_param(self):
        self.snapshot()
        names = {p["name"] for p in self.doc.params}
        i = 1
        while "p%d" % i in names:
            i += 1
        self.doc.params.append({"name": "p%d" % i, "expr": "0", "comment": ""})
        self.rebuild()

    def del_param(self):
        r = self.ptab.currentRow()
        if 0 <= r < len(self.doc.params):
            name = self.doc.params[r]["name"]
            for f in self.doc.features:
                if f["type"] == "Skizze" and any(c.get("val") == name for c in f["sketch"]["cons"]):
                    QMessageBox.information(self, APP, "Der Parameter %s gehört zu einem Maß in \"%s\".\n"
                                            "Bitte das Maß in der Skizze löschen." % (name, f["name"]))
                    return
            self.snapshot()
            del self.doc.params[r]
            self.rebuild()

    def _param_edited(self, item):
        r, c = item.row(), item.column()
        if r >= len(self.doc.params):
            return
        key = {0: "name", 1: "expr", 3: "comment"}.get(c)
        if not key:
            return
        self.snapshot()
        old = self.doc.params[r][key]
        new = item.text().strip()
        self.doc.params[r][key] = new
        if key == "name" and old != new:
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", new) or any(p["name"] == new for i, p in enumerate(self.doc.params) if i != r):
                self.doc.params[r][key] = old
                self.undo_stack.pop()
                QMessageBox.warning(self, APP, "Ungültiger oder doppelter Name: %s\nErlaubt: Buchstaben, Ziffern, _ (nicht am Anfang eine Ziffer)." % new)
                self._fill_params(*[self.doc.eval_params()[i] for i in (1, 2)])
                return
            M.rename_param(self.doc, old, new)
        if key != "comment":
            self.rebuild()

    def analysis(self):
        """Umgebungen > Analyse: frame analysis of the bodies of this part (v7.0.0); assemblies: button Analyse there"""
        if self.shape is None:
            QMessageBox.information(self, APP, "Kein Körper vorhanden. Für eine Baugruppe: Umgebungen > Baugruppe, dort 'Analyse'.")
            return
        import pacad_fea_ui as FEU
        name = self.doc.meta.get("benennung") or "Bauteil"

        def keep(d):
            self.doc.meta["analyse"] = d
        self.fea_win = FEU.AnalysisWindow(self, FEU.bodies_of_part(self.shape, name, self.doc.meta.get("werkstoff", M.DEFAULT_MATERIAL)), M.MATERIALS,
                                          M.DEFAULT_MATERIAL, name, self.doc.meta.get("analyse"), keep)
        self.fea_win.show()

    def _fill_materials(self, current=None):
        """material list of the part panel, grouped by category (v6.0.0)"""
        if M.MAT is not None:
            M.MAT.fill_combo(self.c_mat, M.MATERIALS, current)
        else:
            self.c_mat.blockSignals(True)
            self.c_mat.clear()
            self.c_mat.addItems(list(M.MATERIALS.keys()))
            if current:
                self.c_mat.setCurrentText(current)
            self.c_mat.blockSignals(False)

    def material_library(self):
        """Werkzeuge > Werkstoff-Bibliothek: search, own materials, import / export / update (v6.0.0)"""
        if M.MAT is None:
            QMessageBox.warning(self, APP, "Die Werkstoff-Bibliothek (pacad_mat.py) fehlt - Programm neu installieren oder Update einspielen.")
            return
        cur = self.doc.meta.get("werkstoff", M.DEFAULT_MATERIAL)
        d = M.MAT.MaterialDialog(self, M.MATERIALS, cur)
        self.mat_dlg = d
        d.exec()
        self._fill_materials(cur)
        if d.chosen and d.chosen != cur:
            self.c_mat.setCurrentText(d.chosen)          # -> _meta_changed
        else:
            self.rebuild()                              # values of the current material may have been edited

    def _meta_changed(self):
        if (self.doc.meta.get("benennung"), self.doc.meta.get("zeichnungsnr"), self.doc.meta.get("werkstoff")) != \
                (self.e_ben.text(), self.e_znr.text(), self.c_mat.currentText()):
            self.mark_dirty(True)
        self.doc.meta["benennung"] = self.e_ben.text()
        self.doc.meta["zeichnungsnr"] = self.e_znr.text()
        old = self.doc.meta.get("werkstoff")
        self.doc.meta["werkstoff"] = self.c_mat.currentText()
        if old != self.doc.meta["werkstoff"]:
            self.rebuild()
        else:
            self._fill_tree()

    def _edges_toggled(self, on):
        self.viewer.show_edges = on
        self._redisplay()

    # ---- files
    def _set_doc(self, doc):
        self.doc = doc
        self.dirty = False
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.viewer._first = True
        self.refresh_all()

    # ---- projects (Inventor: Projekte / *.ipj)
    def doc_kind(self):
        feats = [f for f in self.doc.features if not f.get("suppressed")]
        return "skz" if feats and all(f["type"] == "Skizze" for f in feats) else "teil"

    def _can_switch_project(self):
        """Inventor: project can only be changed with all files closed."""
        if self.asm_win is not None and self.asm_win.isVisible() and not self.asm_win.close():
            return False
        if not self.maybe_save():
            return False
        if self.doc.path or self.doc.features:
            d = M.Document()
            d.params = []
            self._set_doc(d)
        return True

    def projects_dialog(self):
        PJ.ProjectsDialog(self, self._can_switch_project).exec()
        self.update_title()
        self.pbrowser.refresh()

    def assign_current(self):
        if not self.doc.path:
            QMessageBox.information(self, APP, "Die Datei ist noch nicht gespeichert. Beim Speichern wird sie "
                                    "automatisch dem aktiven Projekt '%s' zugeordnet." % PRJ.name())
            return
        d = PJ.AssignDialog(self, self.doc.path)
        if d.exec() == QDialog.Accepted:
            pr = d.apply()
            if pr:
                self.statusBar().showMessage("%s dem Projekt '%s' zugeordnet." % (os.path.basename(self.doc.path), pr.name), 5000)
            self.pbrowser.refresh()

    def open_project_file(self, path, drawing=False):
        if not os.path.exists(path):
            QMessageBox.warning(self, APP, "Datei nicht gefunden:\n%s" % path)
            return
        e = IO.ext_of(path)
        if e == ".pdf" or e in (".svg", ".png"):
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))
            return
        if not (self.doc.path and os.path.normcase(os.path.abspath(self.doc.path)) == os.path.normcase(os.path.abspath(path))):
            self.open_path(path)
        if drawing and self.doc.path:
            self.make_drawing()

    def open_project_sketch(self, path, name):
        self.open_project_file(path)
        if not self.doc.path or os.path.normcase(os.path.abspath(self.doc.path)) != os.path.normcase(os.path.abspath(path)):
            return
        for f in self.doc.features:
            if f["type"] == "Skizze" and f.get("name") == name:
                self._open_sketch_editor(f, False)
                return

    def new_sketch_file(self):
        """New 2D sketch file (part with only sketches - shown under 'Skizzen' in the project)."""
        if not self.maybe_save():
            return
        d = M.Document()
        d.params = []
        self._set_doc(d)
        self.new_sketch("XY")

    def ask_project(self):
        """the page of the program start: in which project do I work? -> True if a project was chosen"""
        try:
            ok = PJ.StartProjectDialog(self).exec() == QDialog.Accepted
            if ok:
                self.statusBar().showMessage("Projekt: %s" % PRJ.name(), 8000)
            self.update_title()
            self.pbrowser.refresh()
            return ok
        except Exception as e:
            print("Projektauswahl:", e)
            return False

    def ask_new(self):
        """page of Datei > Neu: project and kind. -> 'part', 'drawing', 'sketch', 'asm', 'none' (project only) or None (cancelled)"""
        try:
            d = PJ.StartProjectDialog(self, new=True)
            ok = d.exec() == QDialog.Accepted
            if ok:
                self.statusBar().showMessage("Projekt: %s" % PRJ.name(), 8000)
            self.update_title()
            self.pbrowser.refresh()
            return (d.kind or "part") if ok else None
        except Exception as e:
            print("Neu:", e)
            return "part"

    def new_doc(self, checked=False, ask=True):
        if ask:                                     # v7.4.2 / 7.4.3: Datei > Neu asks for the project and for what to create
            kind = self.ask_new()
            if kind in (None, "none"):
                return
            if kind == "drawing":
                self.new_drawing()
                return
            if kind == "asm":
                self.open_assembly()
                self.asm_win.new()
                return
            if kind == "sketch":
                self.new_sketch_file()
                return
        if not self.maybe_save():
            return
        d = M.Document()
        d.params = []
        self._set_doc(d)

    def load_example(self):
        if not self.maybe_save():
            return
        self._set_doc(M.example_document())

    def open_doc(self):
        if not self.maybe_save():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Öffnen  [Projekt: %s]" % PRJ.name(), PRJ.active().ws(),
                                              IO.FILTER_ALL_IN + ";;Alle Dateien (*)")
        if path:
            self.open_path(path)

    def open_path(self, path):
        ext = IO.ext_of(path)
        if ext == IPT.EXT_ASM:
            return self.open_inventor_assembly(path)
        if ext in IPT.EXT_REF:
            return self.open_inventor_reference(path)
        if ext not in (ASM.EXT, DRU.ZNG_EXT) and not self.maybe_save():
            return
        stem = os.path.splitext(os.path.basename(path))[0]
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            if ext == IPT.EXT_PART:
                d, rep = IPT.part_document(path)
                self._set_doc(d)
                self._add_recent(path)
                QApplication.restoreOverrideCursor()
                txt = "Inventor-Bauteil geöffnet%s: %d Volumenkörper%s." % (
                    (" (Inventor %s)" % rep["version"]) if rep.get("version") else "", rep["solids"],
                    (", %d offene Flächenkörper" % rep["shells"]) if rep["shells"] else "")
                self.statusBar().showMessage(txt + "  Bearbeiten mit Skizze auf Fläche, Bohrung, Fase ... - "
                                             "Speichern legt eine PA-CAD-Datei an.", 15000)
                if rep["shells"] and not rep["solids"]:
                    QMessageBox.information(self, APP, "Das Bauteil enthält nur offene Flächen (kein geschlossenes Volumen).\n\n"
                                            "Es wird angezeigt und kann exportiert werden; Masse und Volumen-Features "
                                            "sind damit nicht möglich.")
            elif ext == ASM.EXT:
                QApplication.restoreOverrideCursor()
                self.open_assembly(path)
                self._add_recent(path)
            elif ext == ".pacad":
                self._set_doc(M.Document.load(path))
                self._add_recent(path)
            elif ext in IO.IN_3D:
                if ext in IO.MESH_EXT and not self.ask_mesh_units(path):      # v7.4.5: 3DS, OBJ, SketchUp, ArchiCAD
                    return
                shape = IO.import_all_solids(path)
                d = M.Document()
                d.params = []
                f = M.Document.new_feature("Import", "Import " + stem)
                f["p"]["file"] = os.path.basename(path)
                f["brep"] = M.shape_to_b64(shape)
                d.features = [f]
                d.meta["benennung"] = stem
                self._set_doc(d)
            elif ext in IO.IN_2D and self._open_3d_drawing(path, stem):
                pass
            elif ext == DRU.ZNG_EXT:                 # v7.1.0: a drawing of its own
                QApplication.restoreOverrideCursor()
                self.new_drawing(path)
                self._add_recent(path)
            elif ext == IO.PLAN_EXT:
                ddoc, meta = IO.load_plan(path)
                QApplication.restoreOverrideCursor()
                self.open_plan(path, ddoc, off=meta.get("off"))
                self._add_recent(path)
            elif ext in IO.IN_2D:
                # v5.9.0: everything a DWG / DXF holds - 3D solids become a body, the drawing opens in the plan viewer
                info = IO.read_plan(path, self.settings.value("oda_path", "") or None)
                ddoc = info["doc"]
                n3 = [a for a in info["solids"] if a[0] != "REGION"]
                n2 = sum(1 for e in ddoc.modelspace() if e.dxftype() not in IO.ACIS_KINDS)
                got = self._open_dwg_solids(path, stem, n3) if n3 else None
                QApplication.restoreOverrideCursor()
                if got is None or n2 >= 3 or not got[0]:
                    notes = list(info["notes"])
                    if got is not None and got[1]:
                        notes.append(got[1])
                    # SchemaCAD 2.0.1: a DWG with several sheets (layouts) opens as a drawing with all its sheets
                    sheets = DRU.DrawingDialog.plan_sheets(ddoc)
                    if len(sheets) > 1 and self._ask_all_sheets(path, sheets):
                        self._add_recent(path)
                        try:
                            _PLAN_DOCS[(os.path.normpath(os.path.abspath(path)), os.path.getmtime(path))] = ddoc
                        except OSError:
                            pass
                        self._plan_to_drawing(path, "*")
                        return True
                    self.open_plan(path, ddoc, notes=notes)
                if got is not None and got[0]:
                    self.raise_()
                    self.statusBar().showMessage(got[1], 15000)
                self._add_recent(path)
            elif ext in IO.IN_SCHEM or (ext == ".json" and SCHEM.is_schematic_json(path)):     # v7.6.0: plans of PA Schematic
                QApplication.restoreOverrideCursor()
                d = self.new_drawing(run=False)
                if d is not None:
                    if d.open_schematic(path):
                        self._add_recent(path)
                        d.exec()
                    else:
                        d.reject()
            elif ext in IO.IN_PDF:                           # v7.6.0: PDF drawing -> drawing in single elements, sketch or picture
                QApplication.restoreOverrideCursor()
                how = self.ask_pdf_mode(path)
                if how == "skizze":
                    self.pdf_to_sketch(path)
                elif how:
                    d = self.new_drawing(run=False)
                    if d is not None:
                        QApplication.setOverrideCursor(Qt.WaitCursor)
                        try:
                            if how == "bild":
                                d.open_pictures(path)
                            else:
                                QApplication.restoreOverrideCursor()
                                d.open_pdf_vector(path)
                        finally:
                            QApplication.restoreOverrideCursor()
                        self._add_recent(path)
                        d.exec()
            elif ext in IO.IN_IMG:                           # v7.4.5: picture -> drawing
                QApplication.restoreOverrideCursor()
                d = self.new_drawing(run=False)
                if d is not None:
                    QApplication.setOverrideCursor(Qt.WaitCursor)
                    try:
                        d.open_pictures(path)
                    finally:
                        QApplication.restoreOverrideCursor()
                    self._add_recent(path)
                    d.exec()
            else:
                IO.check_supported(path)
                if ext in IO.NEVER_OPEN:
                    raise IO.IOError2("%s ist ein Programm bzw. eine Systemdatei - so etwas öffnet PA CAD aus Sicherheitsgründen nicht." % ext)
                QApplication.restoreOverrideCursor()
                import pacad_viewer as VW                     # v7.4.5: every other file: text editable, tables, content
                VW.FileViewer(self, path).exec()
                self._add_recent(path)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, APP, "Datei konnte nicht geöffnet werden:\n\n%s" % e)
        finally:
            QApplication.restoreOverrideCursor()

    # ---- v7.4.5: unit of a mesh file (3DS / OBJ have none, SketchUp inch, ArchiCAD metre)
    def ask_mesh_units(self, path):
        """asks for the unit, shows the resulting size; sets IO.FREMD_SCALE[path]. False = cancelled"""
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            meshes = IO.read_mesh(path)
        finally:
            QApplication.restoreOverrideCursor()
        size = IO.mesh_size(meshes)
        guess = IO.mesh_units_guess(path, meshes)
        nf = sum(len(m[2]) for m in meshes)
        units = list(IO.MESH_UNITS)
        if all(abs(guess - u) > 1e-9 for _n, u in units):
            units.insert(0, ("aus ArchiCAD-Objekt (%.4g mm)" % guess, guess))
        if getattr(self, "_mesh_auto", False) or os.environ.get("PA_CAD_AUTOQUIT"):
            IO.FREMD_SCALE[path] = guess
            return True
        d = QDialog(self)
        d.setWindowTitle("Einheit der Datei - %s" % os.path.basename(path))
        lay = QVBoxLayout(d)
        lay.addWidget(QLabel("<b>%s</b>: %d %s, %d Flächen.<br>Diese Datei speichert keine oder eine andere Einheit als mm. "
                             "Bitte die Einheit wählen - rechts steht die Größe, die sich daraus ergibt." %
                             (IO.IN_3D.get(IO.ext_of(path), ""), len(meshes), "Körper" if len(meshes) != 1 else "Körper", nf)))
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        grp = QButtonGroup(d)
        for i, (nm, u) in enumerate(units):
            rb = QRadioButton("%-8s   ->   %s mm" % (nm, " × ".join("%.0f" % (x * u) for x in size)))
            rb.setChecked(abs(u - guess) < 1e-9)
            grp.addButton(rb, i)
            lay.addWidget(rb)
        if nf > 60000:
            lay.addWidget(QLabel("Großes Netz: das Umsetzen in einen Körper dauert etwas (etwa %d s)." % max(5, nf // 4000)))
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        lay.addWidget(bb)
        self._units_dlg = (d, grp, units)
        if d.exec() != QDialog.Accepted:
            return False
        IO.FREMD_SCALE[path] = units[max(0, grp.checkedId())][1]
        return True

    # ---- v5.9.0: 3D solids inside a DWG / DXF
    def _open_dwg_solids(self, path, stem, acis):
        """ACIS bodies -> one body in a new part. -> (ok, text)"""
        try:
            shapes, errs = IPT.acis_to_shapes([a[1] for a in acis])
        except Exception as e:
            return False, "Die 3D-Körper der Datei ließen sich nicht umsetzen (%s)." % str(e)[:120]
        good = [s for s in shapes if s is not None]
        if not good:
            return False, "Die Datei enthält %d 3D-Körper, die sich nicht umsetzen ließen." % len(acis)
        import cadquery as cq
        shape = good[0] if len(good) == 1 else cq.Compound.makeCompound(good)
        d = M.Document()
        d.params = []
        f = M.Document.new_feature("Import", "Import " + stem)
        f["p"]["file"] = os.path.basename(path)
        f["brep"] = M.shape_to_b64(shape)
        d.features = [f]
        d.meta["benennung"] = stem
        self._set_doc(d)
        txt = "%d von %d 3D-Körpern aus %s übernommen - bearbeitbar wie ein importiertes Bauteil, Speichern legt eine PA-CAD-Datei an." % (
            len(good), len(acis), os.path.basename(path))
        return True, txt

    # ---- v5.8.0: DWG / DXF plans
    PDF_MODE = None            # tests: "zeichnung" / "skizze" / "bild" without asking

    def ask_pdf_mode(self, path):
        """v7.6.0: how a PDF is opened"""
        if self.PDF_MODE:
            return self.PDF_MODE
        mb = QMessageBox(self)
        mb.setWindowTitle("PDF öffnen")
        mb.setText("Wie soll '%s' geöffnet werden?" % os.path.basename(path))
        mb.setInformativeText("Als Zeichnung: jede Linie, jeder Kreis, jeder Bogen und jeder Text einzeln - verschieben, ändern, löschen, "
                              "messen (Maßstab aus dem Schriftfeld) und mit Maßen ergänzen.\n"
                              "Als Skizze: die Linien in wahrer Größe in eine neue Skizze, mit Abhängigkeiten weiterbearbeiten und daraus 3D.\n"
                              "Als Bild: jede Seite als Bild auf einem Blatt (für Scans und Fotos).")
        b1 = mb.addButton("Als Zeichnung", QMessageBox.AcceptRole)
        b2 = mb.addButton("Als Skizze", QMessageBox.AcceptRole)
        b3 = mb.addButton("Als Bild", QMessageBox.AcceptRole)
        mb.addButton("Abbrechen", QMessageBox.RejectRole)
        mb.setDefaultButton(b1)
        mb.exec()
        c = mb.clickedButton()
        return {b1: "zeichnung", b2: "skizze", b3: "bild"}.get(c)

    def pdf_to_sketch(self, path, page=None, scale=None):
        """v7.6.0: lines, circles and arcs of a PDF page in true size (scale of the drawing) into a new sketch"""
        import pacad_pdfvec as PV
        n = PV.page_count(path)
        if page is None:
            page = 0
            if n > 1:
                val, ok = QInputDialog.getInt(self, "PDF als Skizze", "Welche Seite (1 bis %d)?" % n, 1, 1, n)
                if not ok:
                    return False
                page = val - 1
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            P = PV.read_page(path, page)
        finally:
            QApplication.restoreOverrideCursor()
        if scale is None:
            det = P.scale or (1, 1)
            txt, ok = QInputDialog.getText(self, "PDF als Skizze", "Maßstab der Zeichnung (aus dem Schriftfeld gelesen, ändern wenn nötig):",
                                           text="%g:%g" % (det[0], det[1]))
            if not ok:
                return False
            scale = DR.parse_scale(txt) or det
        k = float(scale[1]) / float(scale[0])               # paper mm -> true mm
        stem = os.path.splitext(os.path.basename(path))[0]
        dxf = os.path.join(os.path.expanduser("~"), ".pa_cad", "pdf_vektor", "%s_Seite%d_Skizze.dxf" % (stem, page + 1))
        os.makedirs(os.path.dirname(dxf), exist_ok=True)
        P.texts = []                                        # texts of the title block are no sketch geometry
        P.fills = []
        PV.to_dxf(P, dxf, k)
        import ezdxf
        doc = ezdxf.readfile(dxf)
        self._plan_to_sketch(path, list(doc.modelspace()))
        self._add_recent(path)
        return True

    def open_plan(self, path, ddoc, notes=None, off=None):
        import pacad_plan as PLAN
        pw = PLAN.PlanWindow(self, path, ddoc, self._plan_to_sketch, notes=notes, off=off)
        pw.to_drawing = self._plan_to_drawing
        try:
            _PLAN_DOCS[(os.path.normpath(os.path.abspath(path)), os.path.getmtime(path))] = ddoc     # no second conversion
        except OSError:
            pass
        self._plans = [p for p in getattr(self, "_plans", []) if p.isVisible()] + [pw]
        pw.show()
        pw.raise_()
        pw.view.fit()
        self.plan_win = pw
        return pw

    def _plan_to_drawing(self, path, layout, run=True):
        """v7.2.0: the sheet shown in the plan viewer becomes a view in a new drawing
        (SchemaCAD 2.0.1: layout '*' = all sheets of the DWG, one sheet of the drawing each)"""
        d = self.new_drawing(run=False)
        if d is None:
            return None
        if layout == "*":
            if not d.insert_plan_all(path):
                d.reject()
                return None
        elif d.insert_plan(path, layout) is None:
            d.reject()
            return None
        if run:
            d.exec()
        return d

    ALL_SHEETS = None                                   # tests: True / False = answer without asking

    def _ask_all_sheets(self, path, sheets):
        if self.ALL_SHEETS is not None:
            return self.ALL_SHEETS
        mb = QMessageBox(self)
        mb.setWindowTitle(APP)
        mb.setIcon(QMessageBox.Question)
        mb.setText("'%s' hat %d Blätter:\n%s%s\n\nAls Zeichnung mit allen %d Blättern öffnen (jedes Blatt eine Seite, mit Rahmen, "
                   "Schriftfeld und Layern) oder im Plan-Betrachter ansehen?"
                   % (os.path.basename(path), len(sheets), ", ".join(sheets[:12]), " ..." if len(sheets) > 12 else "", len(sheets)))
        b_all = mb.addButton("Zeichnung mit allen Blättern", QMessageBox.AcceptRole)
        mb.addButton("Plan-Betrachter", QMessageBox.RejectRole)
        mb.setDefaultButton(b_all)
        mb.exec()
        return mb.clickedButton() is b_all

    def _plan_to_sketch(self, path, ents):
        if not self.maybe_save():
            return
        stem = os.path.splitext(os.path.basename(path))[0]
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            d = M.Document()
            d.params = []
            f = M.Document.new_feature("Skizze", "Skizze " + stem)
            n = SKM.import_dxf_doc(f["sketch"], None, entities=ents)
            d.features = [f]
            d.meta["benennung"] = stem
            self._set_doc(d)
        finally:
            QApplication.restoreOverrideCursor()
        self.raise_()
        self.activateWindow()
        QMessageBox.information(self, APP, "%d Elemente als Skizze auf XY übernommen.\n"
                                "Doppelklick auf die Skizze im Browser öffnet sie; mit \"Extrusion\" wird daraus ein Körper." % n)

    # ---- Autodesk Inventor (read without Inventor)
    def convert_inventor_assembly(self, path, parent=None, use="öffnen"):
        """*.iam -> PA CAD assembly on disk (parts as *.pacad beside it). -> (path, report or None) or None"""
        parent = parent or self
        old = IPT.existing_assembly(path)
        if old:
            mb = QMessageBox(parent)
            mb.setWindowTitle(APP)
            mb.setIcon(QMessageBox.Question)
            mb.setText("Diese Inventor-Baugruppe wurde schon einmal umgewandelt:\n%s\n\n"
                       "Die vorhandene PA-CAD-Baugruppe %s (mit deinen Änderungen) oder neu aus Inventor einlesen?\n"
                       "Beim neuen Einlesen bleiben von dir geänderte Bauteile erhalten; Lage und Abhängigkeiten "
                       "der Baugruppe werden neu geschrieben." % (old, use))
            b_old = mb.addButton("Vorhandene " + use, QMessageBox.AcceptRole)
            b_new = mb.addButton("Neu einlesen", QMessageBox.DestructiveRole)
            mb.addButton("Abbrechen", QMessageBox.RejectRole)
            mb.exec()
            if mb.clickedButton() is b_old:
                return old, None
            if mb.clickedButton() is not b_new:
                return None
        dlg = QProgressDialog("Inventor-Baugruppe wird gelesen ...", "Abbrechen", 0, 0, parent)
        dlg.setWindowTitle(APP)
        dlg.setWindowModality(Qt.WindowModal)
        dlg.setMinimumDuration(0)
        dlg.setMinimumWidth(460)
        dlg.show()
        QApplication.processEvents()

        class Cancel(Exception):
            pass

        def prog(n, total, name):
            dlg.setMaximum(total)
            dlg.setValue(n)
            dlg.setLabelText("Bauteil %d von %d wird umgewandelt:\n%s" % (n + 1, total, name))
            QApplication.processEvents()
            if dlg.wasCanceled():
                raise Cancel()
        try:
            dst, rep = IPT.assembly_document(path, None, prog)
        except Cancel:
            dlg.close()
            return None
        except Exception as e:
            dlg.close()
            QMessageBox.warning(parent, APP, "Inventor-Baugruppe konnte nicht gelesen werden:\n\n%s" % e)
            return None
        dlg.close()
        PRJ.file_saved(dst, "bg")
        return dst, rep

    @staticmethod
    def IPT_report(rep):
        return IPT.report_text(rep)

    def open_inventor_assembly(self, path):
        """*.iam -> PA CAD assembly, opened in the assembly window"""
        res = self.convert_inventor_assembly(path)
        if not res:
            return
        dst, rep = res
        self.open_assembly(dst)
        self._add_recent(dst if rep is None else path)
        if rep is not None:
            QMessageBox.information(self.asm_win or self, APP, IPT.report_text(rep))

    def open_inventor_reference(self, path):
        """*.idw / *.ipn: the sheet itself is not readable - open the model it shows"""
        kind = "Zeichnung" if path.lower().endswith(".idw") else "Präsentation"
        try:
            refs = IPT.referenced_models(path)
        except Exception:
            refs = []
        if not refs:
            QMessageBox.information(self, APP, "Inventor-%s: Die Blätter selbst kann PA CAD nicht lesen, und das "
                                    "dargestellte Modell (IPT/IAM) wurde in der Nähe der Datei nicht gefunden.\n\n"
                                    "Lege die Modelldateien in denselben Ordner oder speichere die %s in Inventor als DWG." % (kind, kind))
            return
        names = [os.path.basename(r) for r in refs]
        if len(refs) > 1:
            name, ok = QInputDialog.getItem(self, APP, "Inventor-%s: Die Blätter selbst kann PA CAD nicht lesen.\n"
                                            "Welches dargestellte Modell soll geöffnet werden?\n"
                                            "(Die Zeichnung wird dann in PA CAD neu abgeleitet.)" % kind, names, 0, False)
            if not ok:
                return
            ref = refs[names.index(name)]
        else:
            ref = refs[0]
            if QMessageBox.question(self, APP, "Inventor-%s: Die Blätter selbst kann PA CAD nicht lesen.\n\n"
                                    "Dargestelltes Modell öffnen?\n%s\n\n(Die Zeichnung wird dann in PA CAD neu abgeleitet.)"
                                    % (kind, names[0])) != QMessageBox.Yes:
                return
        self.open_path(ref)

    def _open_3d_drawing(self, path, stem):
        """DWG/DXF with a 3D model (3D faces / mesh, e.g. saved by PA CAD): open as body.
        Returns False for a normal 2D drawing (opened as sketch)."""
        try:
            ddoc = IO.read_2d(path, self.settings.value("oda_path", "") or None)
        except Exception:
            return False                         # v5.9.0: the plan route has more ways to read a difficult file
        if IO.has_2d(ddoc):
            return False
        shape = IO.mesh_shape_from_dxf(ddoc)
        if shape is None:
            return False
        nat = os.path.splitext(path)[0] + ".pacad"
        if os.path.exists(nat):
            QApplication.restoreOverrideCursor()
            if QMessageBox.question(self, APP, "Zu %s gibt es die bearbeitbare PA-CAD-Datei %s.\n\n"
                                    "Diese öffnen (mit allen Features und Maßen)?" % (os.path.basename(path), os.path.basename(nat))) \
                    == QMessageBox.Yes:
                self._set_doc(M.Document.load(nat))
                self._add_recent(nat)
                return True
        d = M.Document()
        d.params = []
        f = M.Document.new_feature("Import", "Import " + stem)
        f["p"]["file"] = os.path.basename(path)
        f["brep"] = M.shape_to_b64(shape)
        d.features = [f]
        d.meta["benennung"] = stem
        self._set_doc(d)
        self._add_recent(path)
        return True

    def import_body(self):
        path, _ = QFileDialog.getOpenFileName(self, "Körper importieren", PRJ.active().ws(), IO.FILTER_3D_IN)
        if not path:
            return
        try:
            shape = IO.import_all_solids(path)
            f = M.Document.new_feature("Import", self.doc.unique_name("Import"))
            f["p"]["file"] = os.path.basename(path)
            f["brep"] = M.shape_to_b64(shape)
            self.snapshot()
            self.doc.features.append(f)
            self.rebuild()
        except Exception as e:
            QMessageBox.warning(self, APP, str(e))

    def _asm_refresh(self):
        if self.asm_win is not None and self.asm_win.isVisible():
            self.asm_win.refresh()

    def _write_doc(self, path):
        try:
            self.doc.pa_block = LK.kalkulation(self.doc, self.mp)
        except Exception:
            self.doc.pa_block = None
        self.doc.save(path)
        self.dirty = False
        cfg = self.doc.meta.get("pa") or {}
        br = cfg.get("bruecke")
        if cfg.get("auto") and br and os.path.isdir(os.path.dirname(br)):
            try:
                LK.write_bridge(self.doc, self.mp, br)
            except Exception:
                pass
        self.statusBar().showMessage("Gespeichert: %s" % path, 4000)
        self._add_recent(path)
        PRJ.file_saved(path, self.doc_kind())
        self._asm_refresh()
        self.update_title()

    # Inventor-like "Speichern unter" with format choice - DWG is always preselected
    SAVE_FMTS = [("dwg", "AutoCAD DWG - 3D-Modell (*.dwg)"), ("pacad", "PA CAD Bauteil (*.pacad)"),
                 ("step", "STEP (*.step *.stp)"), ("iges", "IGES (*.iges *.igs)"), ("stl", "STL (*.stl)"),
                 ("dxf", "DXF - 3D-Modell (*.dxf)"), ("brep", "BREP (*.brep)"), ("3mf", "3MF (*.3mf)"),
                 ("amf", "AMF (*.amf)"), ("wrl", "VRML (*.wrl)")]

    def save_doc(self):
        if not self.doc.path:
            return self.save_doc_as()
        self._write_doc(self.doc.path)
        exp = self.doc.meta.get("export")
        if exp and self.shape is not None:
            p = os.path.join(os.path.dirname(self.doc.path), exp)
            try:
                IO.write_3d(self.shape, p, self.settings.value("dwg_version", "R2018"), self.settings.value("oda_path", "") or None)
                self.statusBar().showMessage("Gespeichert: %s und %s" % (os.path.basename(p), os.path.basename(self.doc.path)), 5000)
            except Exception as e:
                self.statusBar().showMessage("Gespeichert: %s - %s nicht aktualisiert: %s" % (
                    os.path.basename(self.doc.path), exp, e), 10000)

    def save_doc_as(self):
        flt = ";;".join(t for _k, t in self.SAVE_FMTS)
        stem = os.path.splitext(os.path.basename(self.doc.path))[0] if self.doc.path else \
            (self.doc.meta.get("zeichnungsnr") or "Bauteil")
        folder = os.path.dirname(self.doc.path) if self.doc.path else PRJ.start_dir(self.doc_kind())
        path, sel = QFileDialog.getSaveFileName(self, "Speichern unter - Format wählen  [Projekt: %s]" % PRJ.name(),
                                                os.path.join(folder, stem + ".dwg"),
                                                flt, self.SAVE_FMTS[0][1])
        if not path:
            return
        key = next((k for k, t in self.SAVE_FMTS if t == sel), "dwg")
        ext = IO.ext_of(path).lstrip(".")
        if ext not in [k for k, _t in self.SAVE_FMTS] + ["stp", "igs"]:
            path += "." + key
            ext = key
        if ext == "pacad":
            self.doc.meta.pop("export", None)
            self._write_doc(path)
            return
        if self.shape is None:
            QMessageBox.information(self, APP, "Noch kein Körper vorhanden - gespeichert wird nur das PA-CAD-Bauteil (*.pacad).")
        native = os.path.splitext(path)[0] + ".pacad"
        if os.path.exists(native) and os.path.normcase(native) != os.path.normcase(self.doc.path or ""):
            if QMessageBox.question(self, APP, "%s gibt es schon.\nÜberschreiben? (Das ist die bearbeitbare PA-CAD-Datei "
                                    "zu diesem Modell.)" % os.path.basename(native)) != QMessageBox.Yes:
                return
        written = path
        if self.shape is not None:
            try:
                IO.write_3d(self.shape, path, self.settings.value("dwg_version", "R2018"), self.settings.value("oda_path", "") or None)
            except IO.IOError2 as e:
                if ext != "dwg":
                    QMessageBox.critical(self, APP, str(e))
                    return
                written = os.path.splitext(path)[0] + ".dxf"
                IO.write_3d(self.shape, written)
                QMessageBox.warning(self, "DWG", "%s\n\nStatt DWG wurde %s gespeichert (gleicher Inhalt, öffnet "
                                    "in jedem CAD)."
                                    % (e, os.path.basename(written)))
            except Exception as e:
                QMessageBox.critical(self, APP, str(e))
                return
            self.doc.meta["export"] = os.path.basename(written)
        self._write_doc(native)
        self.statusBar().showMessage("Gespeichert: %s  (dazu %s zum Weiterbearbeiten)"
                                     % (os.path.basename(written), os.path.basename(native)), 8000)

    def export_3d(self):
        if self.shape is None:
            return
        base = (self.doc.meta.get("zeichnungsnr") or "Bauteil") + ".dwg"
        flt = ";;".join(t for k, t in self.SAVE_FMTS if k != "pacad")
        path, sel = QFileDialog.getSaveFileName(self, "Exportieren", base, flt, self.SAVE_FMTS[0][1])
        if path:
            if not IO.ext_of(path):
                path += "." + sel.split("*.")[1].split(" ")[0].rstrip(")")
            try:
                IO.write_3d(self.shape, path, self.settings.value("dwg_version", "R2018"),
                            self.settings.value("oda_path", "") or None)
                self.statusBar().showMessage("Exportiert: %s" % path, 4000)
            except Exception as e:
                QMessageBox.critical(self, APP, str(e))

    # ---- tools
    def unfold_k_dialog(self):
        cur = float(self.settings.value("unfold_k", 0) or 0)
        v, ok = QInputDialog.getDouble(self, "K-Faktor", "K-Faktor für die Abwicklung aus Körper (0 = nach Werkstoff: Stahl 0,44 - "
                                       "Edelstahl 0,45 - Aluminium 0,43):", cur, 0.0, 1.0, 2)
        if ok:
            self.settings.setValue("unfold_k", v)

    def flat_of_body(self, solid=None, name=None, material=None, src=None, run=True):
        """v7.2.0: flat pattern of a sheet body, straight onto a drawing with all dimensions.
        Without arguments: the body of the open part (the one of the selected face, if there are several)."""
        import pacad_unfold as UF
        base_face = None
        if solid is None:
            if self.shape is None:
                QMessageBox.information(self, APP, "Kein Körper vorhanden.")
                return None
            sols = self.shape.Solids()
            if not sols:
                QMessageBox.information(self, APP, "Kein Volumenkörper vorhanden.")
                return None
            solid = max(sols, key=lambda x: x.Volume())
            fsel = [x[1] for x in self.selection if x[0] == "f"]
            if fsel:
                try:
                    base_face = self.viewer.faces[fsel[0]]
                    hit = next((x for x in sols if any(f.wrapped.IsSame(base_face.wrapped) for f in x.Faces())), None)
                    solid = hit or solid
                    if base_face.geomType() != "PLANE":
                        base_face = None
                except Exception:
                    base_face = None
            elif len(sols) > 1:
                names = ["Körper %d  (%s cm³)" % (i + 1, num(x.Volume() / 1000.0, 1)) for i, x in enumerate(sols)]
                n, ok = QInputDialog.getItem(self, "Abwicklung", "Der Bauteil hat mehrere Körper - welcher? (Tipp: vorher eine Fläche anklicken)",
                                             names, sols.index(solid), False)
                if not ok:
                    return None
                solid = sols[names.index(n)]
            name = name or self.doc.meta.get("benennung") or "Bauteil"
            material = material or self.doc.meta.get("werkstoff", "")
            src = src or (getattr(self.doc, "path", None) if len(sols) == 1 else None)
        name = name or "Bauteil"
        k = float(self.settings.value("unfold_k", 0) or 0) or UF.k_for(material)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            try:
                info = UF.unfold(solid, k, base_face)
            except UF.UnfoldError:
                if base_face is None:
                    raise
                info = UF.unfold(solid, k)               # the clicked face was not a sheet face: take the largest one
        except UF.UnfoldError as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Abwicklung", str(e))
            return None
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Abwicklung", "Die Abwicklung ließ sich nicht berechnen:\n%s" % e)
            return None
        safe = "".join(c if c.isalnum() or c in "-_ ." else "_" for c in name).strip().replace(" ", "_") or "Bauteil"
        folder = PJ.PRJ.start_dir("zng")
        try:
            os.makedirs(folder, exist_ok=True)
            test = os.path.join(folder, ".pacad_w")
            open(test, "w").close()
            os.remove(test)
        except Exception:
            folder = tempfile.mkdtemp(prefix="pacad_abw_")
        mpath = os.path.join(folder, safe + "_Abwicklung.step")
        dxf = os.path.join(folder, safe + "_Abwicklung.dxf")
        try:
            cq.exporters.export(cq.Workplane(obj=info["solid"]), mpath)
            UF.export_dxf(info, dxf, name, material)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Abwicklung", "Die Abwicklung ließ sich nicht speichern:\n%s" % e)
            return None
        if src and not os.path.isfile(str(src)):
            src = None
        state, scale = UF.drawing_state(info, mpath, "A3", src if src and str(src).lower().endswith((".pacad", ".step", ".stp", ".ipt")) else None)
        QApplication.restoreOverrideCursor()
        zdoc = DRU.DrawingDoc()
        zdoc.meta.update(benennung="%s - Abwicklung" % name, werkstoff=str(material or "").replace(" (angenommen)", ""),
                         zeichnungsnr=(self.doc.meta.get("zeichnungsnr") or "Z-0001") + "-A")
        zdoc.drawing = state
        self.flat_info = info
        d = DRU.DrawingDialog(self, None, zdoc, {"mass_kg": info["mass_vol"] * 1e-6 * float(M.MATERIALS.get(zdoc.meta["werkstoff"], {}).get("rho", 0) or 0)}
                              if M.MATERIALS.get(zdoc.meta["werkstoff"], {}).get("rho") else None, num, self.dsettings(), [])
        self.zng_dlg = d
        d.hint("Abwicklung %s x %s mm, t = %s mm, K = %s, %d Biegungen.  Zuschnitt 1:1 für den Laser: %s"
               % (num(info["size"][0], 1), num(info["size"][1], 1), num(info["t"], 2), num(info["k"], 2), len(info["bends"]), dxf))
        if info["notes"]:
            QMessageBox.information(d, "Abwicklung", "\n\n".join(info["notes"]))
        if run:
            d.exec()
        return d

    def new_drawing(self, path=None, run=True):
        """v7.1.0: a drawing without an open model - empty sheet with title block; models come from files or it is drawn by hand"""
        if path:
            try:
                zdoc = DRU.DrawingDoc.load(path)
            except Exception as e:
                QMessageBox.warning(self, APP, "Die Zeichnung ließ sich nicht öffnen:\n%s" % e)
                return None
            if zdoc.missing:
                QMessageBox.information(self, APP, "Diese Modelldateien wurden nicht gefunden - ihre Ansichten bleiben leer, bis die Dateien wieder "
                                        "am Ort oder neben der Zeichnung liegen:\n\n" + "\n".join(zdoc.missing[:10]))
        else:
            zdoc = DRU.DrawingDoc()
        d = DRU.DrawingDialog(self, None, zdoc, None, num, self.dsettings(), [])
        self.zng_dlg = d
        if run:
            d.exec()
        return d

    def make_drawing(self):
        if self.shape is None:
            if QMessageBox.question(self, APP, "Es ist kein Körper geöffnet.\n\nEine neue Zeichnung mit leerem Blatt beginnen?") == QMessageBox.Yes:
                self.new_drawing()
            return
        d = DRU.DrawingDialog(self, self.shape, self.doc, self.mp, num, self.dsettings(), self.bom_table(),
                              bom_edit=lambda par: self.edit_bom(par))
        if d.exec() == QDialog.Accepted:
            self.mark_dirty(True)
            self.e_ben.setText(self.doc.meta.get("benennung", ""))
            self.e_znr.setText(self.doc.meta.get("zeichnungsnr", ""))
            self._fill_tree()
            self.ver += 1

    def beam_calc(self):
        BeamDialog(self, self.doc, self.env).exec()

    def pa_dialog(self):
        before = json.dumps(self.doc.meta.get("pa"), sort_keys=True)
        PaDialog(self).exec()
        if json.dumps(self.doc.meta.get("pa"), sort_keys=True) != before:
            self.mark_dirty(True)

    def mobile_dialog(self):
        MobileDialog(self).exec()

    def update_mobile_status(self):
        self.l_mobile.setText("Handy: %s" % self.mobile.url() if self.mobile.running() else "")

    def copy_phys(self):
        if not self.mp:
            return
        mp = self.mp
        txt = ("Werkstoff: %s\nMasse: %s kg\nVolumen: %s cm3\nOberflaeche: %s cm2\n"
               "Schwerpunkt: X %s / Y %s / Z %s mm\n") % (
            self.doc.meta.get("werkstoff"), num(mp["mass_kg"], 3), num(mp["volume_mm3"] / 1000, 2),
            num(mp["area_mm2"] / 100, 2), *[num(v, 2) for v in mp["center"]])
        QApplication.clipboard().setText(txt)
        self.statusBar().showMessage("Physikalische Eigenschaften in Zwischenablage kopiert", 3000)

    def open_manual(self):
        import glob as _g
        bases = [app_dir(), os.path.dirname(os.path.abspath(sys.argv[0])), os.getcwd()]
        if os.environ.get("PA_CAD_STARTER_PFAD"):
            bases.append(os.path.dirname(os.environ["PA_CAD_STARTER_PFAD"]))
        for names in (["PA_SchemaCAD_Handbuch.pdf"], None):              # PA SchemaCAD: one handbook for both parts
            for base in bases:
                cands = [os.path.join(base, n) for n in names] if names else \
                    sorted(_g.glob(os.path.join(base, "PA_SchemaCAD_v*_Handbuch.pdf")), reverse=True)
                for p in cands:
                    if os.path.isfile(p):
                        QDesktopServices.openUrl(QUrl.fromLocalFile(p))
                        return
        QMessageBox.information(self, APP, "Handbuch nicht gefunden:\n%s\nBitte die PDF neben das Programm legen." % HANDBUCH)

    def key_dialog(self):
        # v7.4.0: show / change the licence key
        KEY.dialog(self)
        self._key_status(KEY.text(), KEY.warn())

    def _key_status(self, txt, warn):
        try:
            if getattr(self, "_key_label", None) is None:
                self._key_label = QLabel()
                self.statusBar().addPermanentWidget(self._key_label)
            self._key_label.setText(txt)
            self._key_label.setStyleSheet("color:#ff9f0a;" if (warn or not KEY.armed()) else "")
        except Exception as e:
            print("Lizenzanzeige:", e)

    def about(self):
        QMessageBox.about(self, APP, "<h3>%s %s</h3><p>3D-Konstruktion mit Skizzen, Normzeichnung (DWG/DXF/PDF), "
                          "Schweißbaugruppen mit Stückliste, Physik, Trägerrechner, PA-Rechnung- und Handy-Schnittstelle.</p>"
                          "<p>Kernel: OpenCascade (CadQuery/OCP)</p><p><b>%s</b><br>%s.<br>Nutzung ohne Lizenz ist eine "
                          "Urheberrechtsverletzung und strafbar (§§ 106 ff. UrhG). Wortlaut: Hilfe &gt; Lizenzvertrag.</p><p>%s</p>"
                          % (APP, VERSION, LIZ.COPYRIGHT_UI, LIZ.NOTICE, KEY.text()))

    # ---- phone interface (always called in the GUI thread)
    def mobile_state(self):
        env, values, perr = self.doc.eval_params()
        return {
            "app": VERSION, "ver": self.ver,
            "name": self.doc.meta.get("benennung", ""), "znr": self.doc.meta.get("zeichnungsnr", ""),
            "material": self.doc.meta.get("werkstoff", ""),
            "params": [{"name": p["name"], "expr": p["expr"], "comment": p.get("comment", ""),
                        "value": values.get(p["name"], 0), "error": p["name"] in perr} for p in self.doc.params],
            "features": [{"name": f["name"], "type": ui(f["type"]), "suppressed": bool(f.get("suppressed")),
                          "error": i in self.errors} for i, f in enumerate(self.doc.features)],
            "physics": self.mp, "bom": LK.kalkulation(self.doc, self.mp), "parts": self.bom_rows(),
        }

    def mobile_set_param(self, name, expr):
        for p in self.doc.params:
            if p["name"] == name:
                old = p["expr"]
                try:
                    M.evaluate(expr, {k: v for k, v in self.doc.eval_params()[0].items()})
                except Exception as e:
                    return False, "Ausdruck ungültig: %s" % e
                self.snapshot()
                p["expr"] = expr.strip()
                self.rebuild()
                if self.errors:
                    msg = "; ".join(ui(v) for v in self.errors.values())
                    p["expr"] = old
                    self.rebuild()
                    return False, "Wert nicht möglich: %s" % msg
                return True, ""
        return False, "Parameter nicht gefunden"

    def mobile_drawing(self, kind):
        if self.shape is None:
            raise ValueError("kein Körper")
        st = copy.deepcopy(self.doc.drawing) if self.doc.drawing else DR.new_state()
        if not st.get("views"):
            DR.auto_layout(self.shape, st)
        info = dict(st.get("tb") or {})
        info.update({"benennung": self.doc.meta.get("benennung", ""), "zeichnungsnr": self.doc.meta.get("zeichnungsnr", ""),
                     "werkstoff": self.doc.meta.get("werkstoff", ""),
                     "masse": (num(self.mp["mass_kg"], 2) + " kg") if self.mp else "", "bom": self.bom_table()})
        sheet = DR.build_sheet(self.shape, st, info)
        bio = io.BytesIO()
        if kind == "pdf":
            DR.export_pdf(sheet, bio)
        else:
            DR.export_png(sheet, bio, 110)
        return bio.getvalue()

    def mobile_model(self, ext):
        if self.shape is None:
            raise ValueError("kein Körper")
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "m." + ext)
            IO.write_3d(self.shape, p)
            with open(p, "rb") as fh:
                return fh.read()

    def closeEvent(self, ev):
        if self.asm_win is not None and self.asm_win.isVisible() and not self.asm_win.close():
            ev.ignore()
            return
        if not self.maybe_save():
            ev.ignore()
            return
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("state", self.saveState(STATE_VER))
        self.settings.setValue("state_ver", STATE_VER)
        try:
            self.mobile.stop()
        except Exception:
            pass
        super().closeEvent(ev)


def note_kernel():
    """v5.4.0: tell PA Rechnung where the starter is (Dokumente/PA CAD/Programm/kern.json)"""
    try:
        sp = os.environ.get("PA_CAD_STARTER_PFAD", "")
        if not sp:
            return
        data = {"starter": sp, "python": "" if getattr(sys, "frozen", False) else sys.executable,
                "version": VERSION, "stand": __import__("time").strftime("%Y-%m-%d %H:%M")}
        p = os.path.join(UPD.home_dir(), "kern.json")
        with open(p + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1)
        os.replace(p + ".tmp", p)
    except Exception:
        pass


def main():
    print("INIT %s v%s gestartet (%s)" % (APP, VERSION, UPD.origin()))
    note_kernel()
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(APP)
    try:
        from PySide6.QtCore import QTranslator, QLibraryInfo, QLocale
        tr = QTranslator(app)
        if tr.load(QLocale("de_DE"), "qtbase", "_", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
            app.installTranslator(tr)
    except Exception:
        pass
    for ico_dir in (os.path.dirname(os.environ.get("PA_CAD_STARTER_PFAD", "") or os.path.abspath(__file__)),
                    os.path.dirname(os.path.abspath(__file__))):
        ico = os.path.join(ico_dir, "PA_SchemaCAD.ico")
        if os.path.isfile(ico):
            app.setWindowIcon(QIcon(ico))
            break
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PfeifferAudio.PACAD")   # own taskbar icon
    except Exception:
        pass
    INV.apply_theme(app)
    SKU.apply_theme()
    DRU.apply_theme()
    BOM.install_global(app)          # right click on any table: Excel / PDF / CSV
    os.environ.setdefault("PA_CAD_VERSION", VERSION)
    print(LIZ.COPYRIGHT + " Nutzung nur mit Lizenz von T. Pfeiffer.")
    LIZ.write_text(os.path.dirname(os.path.abspath(__file__)))
    if not LIZ.accepted() and not os.environ.get("PA_CAD_AUTOQUIT", "").isdigit():      # v7.3.2: first start - accept the terms or leave
        if _SPLASH is not None:
            _SPLASH.hide()
        if not LIZ.dialog(None, ask=True):
            sys.exit(0)
        if _SPLASH is not None:
            _SPLASH.show()
            app.processEvents()
    if not KEY.gate(_SPLASH):            # v7.4.0: no valid licence key - PA CAD does not start
        sys.exit(0)
    app.processEvents()
    w = MainWindow()
    w.setAcceptDrops(True)
    w.show()
    try:                                 # v7.4.6: Strg + Tab + Mausrad = Oberflaeche groesser / kleiner
        INV.install_ui_zoom(app, lambda m_: w.statusBar().showMessage(m_, 4000))
        if abs(INV.ui_scale() - 1.0) > 1e-6:
            INV.apply_theme(app)
    except Exception:
        pass
    KEY.watch(w, w._key_status)          # hourly check, key text in the status bar
    w.viewer.start()
    if _SPLASH is not None:
        _SPLASH.finish(w)
    QTimer.singleShot(3000, UPD.mark_ok)
    with_file = len(sys.argv) > 1 and os.path.isfile(sys.argv[1])
    auto = os.environ.get("PA_CAD_AUTOQUIT", "").isdigit()

    def ask_project():
        # v5.5.0: in which project do I work? (not when a file was opened by double click)
        try:
            if not with_file and not auto and PRJ.ask_at_start():
                if PJ.StartProjectDialog(w).exec() == QDialog.Accepted:
                    w.statusBar().showMessage("Projekt: %s" % PRJ.name(), 8000)
                w.update_title()
                w.pbrowser.refresh()
        except Exception as e:
            print("Projektauswahl:", e)
        QTimer.singleShot(1200, lambda: UPD.startup_check(w))
    QTimer.singleShot(250, ask_project)
    if os.environ.get("PA_CAD_AUTOQUIT", "").isdigit():          # only for automatic tests
        QTimer.singleShot(int(os.environ["PA_CAD_AUTOQUIT"]), lambda: (w.mark_dirty(False), app.quit()))
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) and sys.argv[1].lower().endswith(".pcupdate"):
        # double click on an update file (setup file association)
        d = M.Document()
        d.params = []
        w._set_doc(d)
        QTimer.singleShot(600, lambda: UPD.make_dialog(w).install(sys.argv[1]))
    elif len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        w.open_path(sys.argv[1])
    else:
        # start with an empty part (example only via Erste Schritte > Beispiel)
        d = M.Document()
        d.params = []
        w._set_doc(d)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
