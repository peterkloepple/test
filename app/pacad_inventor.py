# ==========================================================================
# PA CAD - pacad_inventor.py
# Version : 5.5.0
# Autor   : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Inhalt  : Inventor-Bedienung - Tastenkuerzel (anpassbar), Farbschema
#           Dunkel (Standard) / Inventor hell, Markierungsmenue (Rechtsklick + Gesten),
#           Navigations- und Anwendungsoptionen
# ==========================================================================
import math

from PySide6.QtCore import Qt, QPointF, QRectF, QSettings, QTimer, QObject, QEvent
from PySide6.QtGui import (QPainter, QPen, QColor, QFont, QKeySequence, QPalette, QBrush,
                           QPainterPath)
from PySide6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, QTableWidget,
                               QTableWidgetItem, QKeySequenceEdit, QPushButton, QLabel,
                               QHeaderView, QMessageBox, QComboBox, QCheckBox, QFormLayout,
                               QDialogButtonBox, QApplication, QLineEdit, QMenu)

VERSION = "5.5.0"
ORG = ("PA", "PA CAD")

# --------------------------------------------------------------------------
# Command table: id, context, name (Inventor German), default key, note
# --------------------------------------------------------------------------
COMMANDS = [
    # general
    ("new", "Allgemein", "Neu", "Ctrl+N", ""),
    ("open", "Allgemein", "Öffnen", "Ctrl+O", ""),
    ("save", "Allgemein", "Speichern", "Ctrl+S", ""),
    ("saveas", "Allgemein", "Speichern unter", "", "Strg+Umschalt+S ist in Inventor Sweeping"),
    ("undo", "Allgemein", "Rückgängig", "Ctrl+Z", ""),
    ("redo", "Allgemein", "Wiederherstellen", "Ctrl+Y", ""),
    ("help", "Allgemein", "Hilfe (Handbuch)", "F1", ""),
    ("delete", "Allgemein", "Löschen", "Del", ""),
    ("cancel", "Allgemein", "Befehl abbrechen / Auswahl aufheben", "Esc", ""),
    ("repeat", "Allgemein", "Letzten Befehl wiederholen", "Space", "Markierungsmenü: Wiederholen"),
    ("keys", "Allgemein", "Tastatur anpassen", "", "Werkzeuge > Anpassen"),
    ("update", "Allgemein", "Info und Update (neue Version einspielen)", "F12", "Hilfe"),
    # view / navigation
    ("pan", "Ansicht", "Pan (gedrückt halten + linke Maustaste)", "F2", "Mittlere Maustaste ziehen"),
    ("zoom", "Ansicht", "Zoom (gedrückt halten + linke Maustaste)", "F3", "Mausrad"),
    ("orbit", "Ansicht", "Freier Orbit (gedrückt halten + linke Maustaste)", "F4", "Umschalt + mittlere Maustaste"),
    ("prev_view", "Ansicht", "Vorherige Ansicht", "F5", ""),
    ("next_view", "Ansicht", "Nächste Ansicht", "Shift+F5", ""),
    ("home_view", "Ansicht", "Ausgangsansicht (Home)", "F6", ""),
    ("zoom_all", "Ansicht", "Alles zoomen", "Home", ""),
    ("zoom_sel", "Ansicht", "Auswahl zoomen", "End", ""),
    ("look_at", "Ansicht", "Ansicht auf Fläche (Look at)", "PgUp", ""),
    ("v_front", "Ansicht", "Ansicht Vorne", "Ctrl+1", "ViewCube: VORNE"),
    ("v_top", "Ansicht", "Ansicht Oben", "Ctrl+2", "ViewCube: OBEN"),
    ("v_left", "Ansicht", "Ansicht Links", "Ctrl+3", "ViewCube: LINKS"),
    ("v_right", "Ansicht", "Ansicht Rechts", "Ctrl+4", "ViewCube: RECHTS"),
    ("v_back", "Ansicht", "Ansicht Hinten", "Ctrl+5", "ViewCube: HINTEN"),
    ("v_bottom", "Ansicht", "Ansicht Unten", "Ctrl+6", "ViewCube: UNTEN"),
    ("v_iso", "Ansicht", "Isometrische Ansicht", "Ctrl+0", "ViewCube: Ecke"),
    # part
    ("sketch", "Bauteil", "2D-Skizze erstellen", "S", "Ebene/Fläche wählen"),
    ("extrude", "Bauteil", "Extrusion", "E", ""),
    ("revolve", "Bauteil", "Drehung", "R", ""),
    ("sweep", "Bauteil", "Sweeping", "Ctrl+Shift+S", ""),
    ("loft", "Bauteil", "Erhebung", "Ctrl+Shift+L", ""),
    ("frame", "Bauteil", "Gestell einfügen (Gestell-Generator)", "", "Reiter Gestell"),
    ("sheet", "Bauteil", "Blechteil (Fläche + Laschen)", "", "Reiter Blech"),
    ("flat", "Bauteil", "Abwicklung", "", "Reiter Blech"),
    ("hole", "Bauteil", "Bohrung", "H", ""),
    ("fillet", "Bauteil", "Rundung", "F", ""),
    ("chamfer", "Bauteil", "Fase", "Ctrl+Shift+K", ""),
    ("shell", "Bauteil", "Wandung", "", ""),
    ("mirror", "Bauteil", "Spiegeln", "Ctrl+Shift+M", ""),
    ("color", "Bauteil", "Farbe (Körper, Flächen, Kanten)", "", "Auswahlleiste: Farbe"),
    ("rect_pat", "Bauteil", "Rechteckige Anordnung", "Ctrl+Shift+R", ""),
    ("circ_pat", "Bauteil", "Runde Anordnung", "Ctrl+Shift+O", ""),
    ("measure", "Bauteil", "Messen", "M", ""),
    ("pushpull", "Bauteil", "Fläche verschieben (Drücken/Ziehen)", "Q", ""),
    ("drawing", "Bauteil", "Zeichnung erstellen", "Ctrl+D", ""),
    ("assembly", "Bauteil", "Baugruppe", "Ctrl+B", ""),
    ("phys", "Bauteil", "iProperties / Physikalisch", "", ""),
    ("workplane", "Bauteil", "Arbeitsebene", "]", ""),
    # sketch
    ("sk_line", "Skizze", "Linie", "L", ""),
    ("sk_circle", "Skizze", "Kreis (Mittelpunkt)", "C", ""),
    ("sk_arc", "Skizze", "Bogen", "A", ""),
    ("sk_rect", "Skizze", "Rechteck (zwei Punkte)", "R", ""),
    ("sk_point", "Skizze", "Punkt", "", ""),
    ("sk_poly", "Skizze", "Polygon", "", ""),
    ("sk_slot", "Skizze", "Langloch", "", ""),
    ("sk_fillet", "Skizze", "Rundung", "F", ""),
    ("sk_trim", "Skizze", "Stutzen", "X", ""),
    ("sk_extend", "Skizze", "Dehnen", "", ""),
    ("sk_offset", "Skizze", "Versatz", "O", ""),
    ("sk_mirror", "Skizze", "Spiegeln", "", ""),
    ("sk_rpattern", "Skizze", "Rechteckige Anordnung", "", ""),
    ("sk_cpattern", "Skizze", "Runde Anordnung", "", ""),
    ("sk_dim", "Skizze", "Bemaßung", "D", ""),
    ("sk_cons", "Skizze", "Konstruktion", "", ""),
    ("sk_finish", "Skizze", "Skizze fertig stellen", "Ctrl+Return", "Markierungsmenü"),
    ("sk_show_cons", "Skizze", "Alle Abhängigkeiten anzeigen", "F8", ""),
    ("sk_hide_cons", "Skizze", "Alle Abhängigkeiten ausblenden", "F9", ""),
    ("sk_fit", "Skizze", "Alles zoomen", "Home", ""),
    ("sk_measure", "Skizze", "Messen", "M", ""),
    # assembly
    ("as_place", "Baugruppe", "Platzieren", "P", ""),
    ("as_create", "Baugruppe", "Erstellen (neues Bauteil)", "N", ""),
    ("as_constrain", "Baugruppe", "Abhängig machen", "C", ""),
    ("as_move", "Baugruppe", "Komponente frei verschieben", "V", ""),
    ("as_rotate", "Baugruppe", "Komponente frei drehen", "G", ""),
    ("as_ground", "Baugruppe", "Fixieren (Grounded)", "", ""),
    ("as_pattern", "Baugruppe", "Komponente anordnen (Muster)", "", ""),
    ("as_drive", "Baugruppe", "Abhängigkeit antreiben", "", ""),
    ("as_edit", "Baugruppe", "Bearbeiten", "", "Doppelklick"),
    ("as_interf", "Baugruppe", "Kollisionsanalyse", "", ""),
    ("as_drawing", "Baugruppe", "Zeichnung erstellen", "Ctrl+D", ""),
    ("as_measure", "Baugruppe", "Messen", "M", ""),
    # drawing
    ("dr_dim", "Zeichnung", "Bemaßung", "D", ""),
    ("dr_balloon", "Zeichnung", "Positionsnummer", "B", ""),
    ("dr_text", "Zeichnung", "Text", "T", ""),
    ("dr_line", "Zeichnung", "Linie", "L", ""),
    ("dr_cline", "Zeichnung", "Mittellinie", "", ""),
    ("dr_select", "Zeichnung", "Auswählen", "", ""),
    ("dr_fit", "Zeichnung", "Alles zoomen", "Home", ""),
    ("dr_edit_view", "Zeichnung", "Ansicht bearbeiten", "", "Doppelklick auf Ansicht"),
    ("dr_measure", "Zeichnung", "Messen", "M", ""),
    ("dr_detail", "Zeichnung", "Detailansicht", "", ""),
]
_CMD = {c[0]: c for c in COMMANDS}


def settings():
    return QSettings(*ORG)


def key(cid):
    """Current key string of a command (user override or Inventor default)."""
    s = settings().value("keys/" + cid)
    if s is None:
        return _CMD[cid][3] if cid in _CMD else ""
    return str(s)


def name(cid):
    return _CMD[cid][2] if cid in _CMD else cid


def bind(action, cid, tip=None):
    """Assign the configured shortcut to a QAction and put it into the tooltip."""
    k = key(cid)
    action.setShortcut(QKeySequence(k) if k else QKeySequence())
    t = tip or action.toolTip() or name(cid)
    if k:
        t = "%s  (%s)" % (t.split("  (")[0], QKeySequence(k).toString(QKeySequence.NativeText))
    action.setToolTip(t)
    return action


def key_text(cid):
    k = key(cid)
    return QKeySequence(k).toString(QKeySequence.NativeText) if k else ""


# --------------------------------------------------------------------------
# Navigation options (Inventor: Anwendungsoptionen > Anzeige)
# --------------------------------------------------------------------------
def nav_opt(name_, default):
    v = settings().value("nav/" + name_)
    if v is None:
        return default
    if isinstance(default, bool):
        return str(v).lower() in ("1", "true", "yes")
    return type(default)(v)


def zoom_factor(delta_y):
    """Mouse wheel -> zoom factor (>1 = closer). Inventor default: wheel forward = zoom out."""
    rev = nav_opt("zoom_reverse", False)
    fwd = delta_y > 0
    closer = (not fwd) if not rev else fwd
    return 1.2 if closer else 1 / 1.2


# --------------------------------------------------------------------------
# Colour schemes
# --------------------------------------------------------------------------
SCHEMES = {
    "Inventor hell": {
        "dark": False,
        "window": "#f0f0f0", "base": "#ffffff", "alt": "#f5f7fa", "text": "#1e1e1e",
        "button": "#e9e9e9", "border": "#c4c4c4", "muted": "#6a6a6a", "accent": "#0a84ff",
        "ribbon_bg": "#f5f5f5", "ribbon_tab": "#e3e3e3", "ribbon_txt": "#1e1e1e",
        "dock_title": "#dfe3e8", "icon_fg": "#2b2f36", "tooltip_bg": "#ffffe1",
        "view_top": (1.0, 1.0, 1.0), "view_bottom": (0.70, 0.76, 0.84),
        "edge": (0.08, 0.08, 0.08), "model": (0.78, 0.79, 0.80),
        "canvas": "#a9b0ba", "canvas_shadow": "#6f7782",
        "sk_bg": "#fbfcfd", "sk_grid": "#eceff3", "sk_grid2": "#d7dce3",
        "sk_geo": "#1d5fc4", "sk_full": "#111111", "sk_sel": "#ff7a00", "sk_cons": "#b07a2a",
        "sk_ref": "#8a4fa8", "sk_dim": "#111111", "sk_drv": "#7a7a7a", "sk_txt": "#333333",
        "sk_glyph_bg": "#f3f5f8", "sk_glyph_fg": "#8a93a3", "status": "#333333",
        "selbar": "#dbe9fb", "selbar_txt": "#0b3d78",
        "mm_bg": "#fafafa", "mm_txt": "#1e1e1e", "mm_line": "#7a8699", "mm_sep": "#c4c4c4",
        "rb_hover": "#d6e8fb", "rb_hover_b": "#7fb3ea", "cube": (0.93, 0.94, 0.96), "cube_txt": (0.20, 0.22, 0.26),
        "cube_edge": (0.55, 0.58, 0.63), "house": (0.25, 0.28, 0.33),
    },
    "Dunkel": {
        "dark": True,
        "window": "#232a38", "base": "#1b202b", "alt": "#2a3242", "text": "#e8ecf3",
        "button": "#323b4d", "border": "#46506a", "muted": "#8e96a6", "accent": "#0a84ff",
        "ribbon_bg": "#232a38", "ribbon_tab": "#1b202b", "ribbon_txt": "#e8ecf3",
        "dock_title": "#3c4860", "icon_fg": "#e8ecf3", "tooltip_bg": "#3c4860",
        "view_top": (0.22, 0.27, 0.36), "view_bottom": (0.09, 0.11, 0.15),
        "edge": (0.05, 0.06, 0.08), "model": (0.74, 0.78, 0.84),
        "canvas": "#1b202b", "canvas_shadow": "#0d1016",
        "sk_bg": "#1b202b", "sk_grid": "#262d3b", "sk_grid2": "#323b4d",
        "sk_geo": "#6cb6ff", "sk_full": "#eef2f8", "sk_sel": "#ff9f0a", "sk_cons": "#d8a657",
        "sk_ref": "#b48ead", "sk_dim": "#30d158", "sk_drv": "#8e8e93", "sk_txt": "#c7ccd6",
        "sk_glyph_bg": "#3c4860", "sk_glyph_fg": "#55607a", "status": "#c7ccd6",
        "selbar": "#0a3a6b", "selbar_txt": "#ffffff",
        "mm_bg": "#2a3242", "mm_txt": "#e8ecf3", "mm_line": "#55607a", "mm_sep": "#46506a",
        "rb_hover": "#3c4860", "rb_hover_b": "#55607a", "cube": (0.30, 0.35, 0.45), "cube_txt": (0.91, 0.93, 0.95),
        "cube_edge": (0.55, 0.62, 0.75), "house": (0.80, 0.84, 0.90),
    },
}
T = dict(SCHEMES["Dunkel"])


def scheme_name():
    n = settings().value("ui/scheme", "Dunkel")
    return n if n in SCHEMES else "Dunkel"


def apply_theme(app):
    """Set palette + global stylesheet for the configured scheme."""
    T.clear()
    T.update(SCHEMES[scheme_name()])
    app.setStyle("Fusion")
    p = QPalette()
    c = lambda k: QColor(T[k])
    p.setColor(QPalette.Window, c("window"))
    p.setColor(QPalette.WindowText, c("text"))
    p.setColor(QPalette.Base, c("base"))
    p.setColor(QPalette.AlternateBase, c("alt"))
    p.setColor(QPalette.ToolTipBase, c("tooltip_bg"))
    p.setColor(QPalette.ToolTipText, c("text"))
    p.setColor(QPalette.Text, c("text"))
    p.setColor(QPalette.Button, c("button"))
    p.setColor(QPalette.ButtonText, c("text"))
    p.setColor(QPalette.BrightText, QColor("#ff453a"))
    p.setColor(QPalette.Link, c("accent"))
    p.setColor(QPalette.Highlight, QColor("#2f7fe0" if not T["dark"] else "#0a84ff"))
    p.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    p.setColor(QPalette.PlaceholderText, c("muted"))
    for role in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        p.setColor(QPalette.Disabled, role, QColor("#9a9a9a" if not T["dark"] else "#6e7686"))
    app.setPalette(p)
    sc = ui_scale()                                  # v7.4.6: whole interface larger / smaller (Strg + Tab + Mausrad)
    global _BASE_PT
    if _BASE_PT is None:
        _BASE_PT = app.font().pointSizeF() if app.font().pointSizeF() > 0 else 9.0
    f = app.font()
    f.setPointSizeF(round(_BASE_PT * sc, 1))
    app.setFont(f)
    qss = """
        QToolTip { color:%(text)s; background:%(tooltip_bg)s; border:1px solid %(border)s; }
        QDockWidget::title { background:%(dock_title)s; padding:5px; }
        QGroupBox { border:1px solid %(border)s; border-radius:4px; margin-top:10px; padding-top:6px; }
        QGroupBox::title { subcontrol-origin: margin; left:8px; padding:0 4px; color:%(muted)s; }
        QToolBar { spacing:4px; border:0; }
        QToolBar QToolButton { padding:5px 8px; border-radius:3px; }
        QToolBar QToolButton:checked { background:%(accent)s; color:white; }
        QToolBar QToolButton:hover { background:%(border)s; }
        QPushButton { padding:5px 10px; border-radius:3px; border:1px solid %(border)s; background:%(button)s; }
        QPushButton:hover { background:%(border)s; }
        QHeaderView::section { background:%(dock_title)s; color:%(text)s; padding:4px; border:0;
                               border-right:1px solid %(border)s; }
        QMenu::item:selected { background:%(accent)s; color:white; }
        QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox { padding:3px; border:1px solid %(border)s;
                               border-radius:3px; background:%(base)s; }
        QTreeWidget, QTableWidget { border:1px solid %(border)s; }
    """ % T
    if abs(sc - 1.0) > 1e-6:
        import re as _re
        qss = _re.sub(r"(\d+(?:\.\d+)?)px", lambda m_: m_.group(0) if float(m_.group(1)) <= 1 else "%dpx" % max(2, round(float(m_.group(1)) * sc)), qss)
    app.setStyleSheet(qss)
    _scale_icons(app, sc)
    for fn in list(ON_SCALE):
        try:
            fn(sc)
        except Exception:
            pass


_BASE_PT = None
UI_MIN, UI_MAX = 0.7, 2.0
ON_SCALE = []                # windows that size their own parts (menu band)


def ui_scale():
    """size of the interface (1.0 = 100 %), kept in the settings"""
    try:
        return min(UI_MAX, max(UI_MIN, float(settings().value("ui/scale", "1") or 1)))
    except (TypeError, ValueError):
        return 1.0


def _scale_icons(app, sc):
    """icons of tool bars and tool buttons grow with the interface (their first size is remembered)"""
    from PySide6.QtWidgets import QToolBar, QToolButton, QTabBar
    from PySide6.QtCore import QSize
    for w in app.allWidgets():
        if isinstance(w, (QToolBar, QToolButton, QTabBar)):
            try:
                b = w.property("pa_icon0")
                if not b:
                    sz = w.iconSize()
                    b = "%d,%d" % (sz.width(), sz.height())
                    w.setProperty("pa_icon0", b)
                bw, bh = [int(x) for x in str(b).split(",")]
                if bw > 0 and bh > 0:
                    w.setIconSize(QSize(max(8, round(bw * sc)), max(8, round(bh * sc))))
            except Exception:
                pass


_UIZ = {"timer": None, "msg": None}


def ui_zoom(step, msg=None):
    """+1 larger, -1 smaller, 0 back to 100 % - applied shortly after the last step (turning the wheel quickly)"""
    from PySide6.QtWidgets import QApplication
    s_ = 1.0 if step == 0 else min(UI_MAX, max(UI_MIN, round(ui_scale() + 0.1 * step, 1)))
    settings().setValue("ui/scale", "%.1f" % s_)
    cb = msg or _UIZ.get("msg")
    if cb:
        try:
            cb("Oberfläche %d %%   (Strg + Tab + Mausrad; Ansicht > Oberfläche > 100 %% setzt zurück)" % round(s_ * 100))
        except Exception:
            pass
    app = QApplication.instance()
    if _UIZ["timer"] is None:
        _UIZ["timer"] = QTimer()
        _UIZ["timer"].setSingleShot(True)
        _UIZ["timer"].timeout.connect(lambda: apply_theme(QApplication.instance()))
    _UIZ["timer"].start(180)
    return s_


class UiZoomFilter(QObject):
    """Strg + Tab gedrueckt halten und am Mausrad drehen: die ganze Oberflaeche groesser oder kleiner -
    egal, ueber welchem Fenster die Maus steht. Solange Strg + Tab gehalten wird, schaltet Tab nichts um."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.tab = False

    def eventFilter(self, o, e):
        t = e.type()
        if t == QEvent.Wheel:
            if self.tab and (e.modifiers() & Qt.ControlModifier):
                dy = e.angleDelta().y() or e.angleDelta().x()
                if dy:
                    ui_zoom(1 if dy > 0 else -1)
                return True
        elif t in (QEvent.KeyPress, QEvent.ShortcutOverride):
            if e.key() in (Qt.Key_Tab, Qt.Key_Backtab) and (e.modifiers() & Qt.ControlModifier):
                self.tab = True
                if t == QEvent.ShortcutOverride:
                    e.accept()
                return True
        elif t == QEvent.KeyRelease:
            if e.key() in (Qt.Key_Tab, Qt.Key_Backtab):
                if self.tab:
                    if not e.isAutoRepeat():
                        self.tab = False
                    return True
            elif e.key() == Qt.Key_Control:
                self.tab = False
        elif t == QEvent.ApplicationDeactivate:
            self.tab = False
        return False


def install_ui_zoom(app, msg=None):
    if msg:
        _UIZ["msg"] = msg
    if getattr(app, "_pa_uizoom", None) is None:
        app._pa_uizoom = UiZoomFilter(app)
        app.installEventFilter(app._pa_uizoom)
    return app._pa_uizoom


def qc(k):
    return QColor(T[k])


# --------------------------------------------------------------------------
# Marking menu (Inventor: right click = radial menu, drag = gesture)
# --------------------------------------------------------------------------
DIRS = ["N", "NO", "O", "SO", "S", "SW", "W", "NW"]
MENU_STYLES = ["Markierungsmenü", "Kontextmenü (Standard)"]


def menu_style():
    v = settings().value("nav/menu_style", MENU_STYLES[0])
    return v if v in MENU_STYLES else MENU_STYLES[0]


def context_menu(parent, slots, overflow, gpos):
    """Classic right-click menu (Inventor: Anpassen > Markierungsmenü > Kontextmenü verwenden).
    Repeat entry first, then the 8 slot commands, then the rest."""
    m = QMenu(parent)
    over = [o for o in overflow]
    if over and over[0] and over[0][0].startswith("Wiederholen"):
        m.addAction(over[0][0], over[0][1])
        m.addSeparator()
        over = over[1:]
        if over and over[0] is None:
            over = over[1:]
    for d in DIRS:
        if slots.get(d):
            m.addAction(slots[d][0], slots[d][1])
    if over:
        m.addSeparator()
        for o in over:
            if o is None:
                m.addSeparator()
            else:
                m.addAction(o[0], o[1])
    m.exec(gpos.toPoint() if hasattr(gpos, "toPoint") else gpos)


class MarkingMenu(QWidget):
    """Radial menu with 8 slots and an overflow list underneath.
    slots: dict dir -> (text, fn); overflow: list of (text, fn) or None (separator)."""
    R = 92

    def __init__(self, parent, slots, overflow=()):
        super().__init__(parent, Qt.Popup | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setMouseTracking(True)
        self.slots = {d: v for d, v in slots.items() if v}
        self.overflow = list(overflow)
        self.hot = None
        self.font_ = QFont("Segoe UI", 9)
        self.W = 2 * self.R + 320
        self.oh = 22
        self.H = 2 * self.R + 60 + len(self.overflow) * self.oh
        self.resize(self.W, self.H)
        self.c = QPointF(self.W / 2, self.R + 30)

    def popup_at(self, gpos):
        self.move(int(gpos.x() - self.c.x()), int(gpos.y() - self.c.y()))
        self.show()

    def _slot_rect(self, d):
        a = DIRS.index(d) * math.pi / 4
        x = self.c.x() + math.sin(a) * self.R
        y = self.c.y() - math.cos(a) * self.R * 0.78
        w, h = 150, 22
        if d in ("N", "S"):
            return QRectF(x - w / 2, y - h / 2, w, h)
        if d in ("NO", "O", "SO"):
            return QRectF(x - 20, y - h / 2, w, h)
        return QRectF(x - w + 20, y - h / 2, w, h)

    def _over_rect(self, i):
        y0 = self.c.y() + self.R * 0.78 + 26
        return QRectF(self.c.x() - 90, y0 + i * self.oh, 180, self.oh)

    def item_at(self, pos):
        for d in self.slots:
            if self._slot_rect(d).contains(pos):
                return ("s", d)
        for i, it in enumerate(self.overflow):
            if it and self._over_rect(i).contains(pos):
                return ("o", i)
        return None

    def mouseMoveEvent(self, ev):
        h = self.item_at(ev.position())
        if h != self.hot:
            self.hot = h
            self.update()

    def mouseReleaseEvent(self, ev):
        h = self.item_at(ev.position())
        if h is None:
            if not self.rect().contains(ev.position().toPoint()):
                self.close()
            return
        fn = self.slots[h[1]][1] if h[0] == "s" else self.overflow[h[1]][1]
        self.close()
        QTimer.singleShot(0, fn)

    def mousePressEvent(self, ev):
        if not self.rect().contains(ev.position().toPoint()) or self.item_at(ev.position()) is None:
            if not self.rect().contains(ev.position().toPoint()):
                self.close()

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Escape:
            self.close()

    def paintEvent(self, _e):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.Antialiasing)
        qp.setFont(self.font_)
        qp.setPen(QPen(QColor(0, 0, 0, 90), 1))
        qp.setBrush(QColor(255, 255, 255, 60))
        qp.drawEllipse(self.c, 9, 9)
        for d, (text, _fn) in self.slots.items():
            r = self._slot_rect(d)
            hot = self.hot == ("s", d)
            qp.setPen(QPen(qc("mm_line"), 1))
            qp.setBrush(QColor("#0a84ff") if hot else qc("mm_bg"))
            qp.drawRoundedRect(r, 3, 3)
            qp.setPen(QColor("#ffffff") if hot else qc("mm_txt"))
            qp.drawText(r, Qt.AlignCenter, text)
        if self.overflow:
            r0 = self._over_rect(0)
            box = QRectF(r0.x(), r0.y(), r0.width(), self.oh * len(self.overflow))
            qp.setPen(QPen(qc("mm_line"), 1))
            qp.setBrush(qc("mm_bg"))
            qp.drawRect(box)
            for i, it in enumerate(self.overflow):
                r = self._over_rect(i)
                if it is None:
                    qp.setPen(QPen(qc("mm_sep"), 1))
                    qp.drawLine(QPointF(r.x() + 6, r.center().y()), QPointF(r.right() - 6, r.center().y()))
                    continue
                hot = self.hot == ("o", i)
                if hot:
                    qp.fillRect(r.adjusted(1, 1, -1, -1), QColor("#0a84ff"))
                qp.setPen(QColor("#ffffff") if hot else qc("mm_txt"))
                qp.drawText(r.adjusted(10, 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, it[0])
        qp.end()


class GestureTracker:
    """Right button handling like Inventor: click -> marking menu,
    press + drag in a direction + release -> run that slot directly."""

    def __init__(self, widget, menu_fn):
        self.w = widget
        self.menu_fn = menu_fn       # () -> (slots, overflow)
        self.p0 = None

    def press(self, pos):
        self.p0 = QPointF(pos)

    def release(self, pos, gpos):
        if self.p0 is None:
            return False
        dx, dy = pos.x() - self.p0.x(), pos.y() - self.p0.y()
        self.p0 = None
        slots, overflow = self.menu_fn()
        if menu_style() != MENU_STYLES[0]:
            context_menu(self.w, slots, overflow, gpos)
            return True
        if math.hypot(dx, dy) > 35:
            a = (math.degrees(math.atan2(dx, -dy)) + 360 + 22.5) % 360
            d = DIRS[int(a // 45)]
            if slots.get(d):
                slots[d][1]()
                return True
        MarkingMenu(self.w, slots, overflow).popup_at(gpos)
        return True


# --------------------------------------------------------------------------
# Keyboard customization dialog (Inventor: Werkzeuge > Anpassen > Tastatur)
# --------------------------------------------------------------------------
class KeyDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Anpassen - Tastatur")
        self.resize(820, 640)
        v = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(QLabel("Kategorie:"))
        self.cat = QComboBox()
        self.cat.addItems(["Alle"] + sorted({c[1] for c in COMMANDS}, key=lambda s: [
            "Allgemein", "Ansicht", "Bauteil", "Skizze", "Baugruppe", "Zeichnung"].index(s)))
        self.cat.currentTextChanged.connect(self._filter)
        top.addWidget(self.cat)
        top.addWidget(QLabel("  Suchen:"))
        self.find = QLineEdit()
        self.find.textChanged.connect(self._filter)
        top.addWidget(self.find, 1)
        v.addLayout(top)
        self.tab = QTableWidget(len(COMMANDS), 4)
        self.tab.setHorizontalHeaderLabels(["Kategorie", "Befehl", "Tastenkürzel", "Inventor-Standard"])
        self.tab.verticalHeader().setVisible(False)
        self.tab.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.edits = {}
        for r, (cid, ctx, nm, dflt, note) in enumerate(COMMANDS):
            self.tab.setItem(r, 0, QTableWidgetItem(ctx))
            it = QTableWidgetItem(nm + (("   - " + note) if note else ""))
            it.setData(Qt.UserRole, cid)
            self.tab.setItem(r, 1, it)
            e = QKeySequenceEdit(QKeySequence(key(cid)))
            try:
                e.setClearButtonEnabled(True)
            except Exception:
                pass
            self.tab.setCellWidget(r, 2, e)
            self.edits[cid] = e
            self.tab.setItem(r, 3, QTableWidgetItem(QKeySequence(dflt).toString(QKeySequence.NativeText)))
            for c in (0, 1, 3):
                self.tab.item(r, c).setFlags(Qt.ItemIsEnabled)
        self.tab.setColumnWidth(0, 100)
        self.tab.setColumnWidth(2, 170)
        self.tab.setColumnWidth(3, 130)
        v.addWidget(self.tab, 1)
        hint = QLabel("Kürzel gelten je Umgebung (Bauteil, Skizze, Baugruppe, Zeichnung). "
                      "Änderungen wirken in neu geöffneten Fenstern bzw. nach Neustart.")
        hint.setWordWrap(True)
        v.addWidget(hint)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        b = bb.addButton("Alle auf Inventor-Standard", QDialogButtonBox.ResetRole)
        b.clicked.connect(self._reset)
        bb.accepted.connect(self._ok)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)

    def _filter(self, *_):
        cat, txt = self.cat.currentText(), self.find.text().lower()
        for r, c in enumerate(COMMANDS):
            show = (cat == "Alle" or c[1] == cat) and (not txt or txt in c[2].lower()
                                                       or txt in self.edits[c[0]].keySequence().toString().lower())
            self.tab.setRowHidden(r, not show)

    def _reset(self):
        for cid, e in self.edits.items():
            e.setKeySequence(QKeySequence(_CMD[cid][3]))

    def _ok(self):
        seen = {}
        for cid, e in self.edits.items():
            k = e.keySequence().toString()
            if not k:
                continue
            ctx = _CMD[cid][1]
            for c2 in ({ctx, "Allgemein", "Ansicht"} if ctx not in ("Allgemein", "Ansicht") else
                       {"Allgemein", "Ansicht", "Bauteil", "Skizze", "Baugruppe", "Zeichnung"}):
                other = seen.get((c2, k))
                if other and (c2 == ctx or _CMD[other][1] == ctx):
                    QMessageBox.warning(self, "Tastatur", "'%s' ist doppelt vergeben:\n%s\n%s" % (
                        k, name(other), name(cid)))
                    return
            seen[(ctx, k)] = cid
        s = settings()
        for cid, e in self.edits.items():
            k = e.keySequence().toString()
            if k == _CMD[cid][3]:
                s.remove("keys/" + cid)
            else:
                s.setValue("keys/" + cid, k)
        self.accept()


class OptionsDialog(QDialog):
    """Anwendungsoptionen: Farbschema, Zoomverhalten."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Anwendungsoptionen")
        f = QFormLayout(self)
        self.sch = QComboBox()
        self.sch.addItems(list(SCHEMES))
        self.sch.setCurrentText(scheme_name())
        f.addRow("Farbschema", self.sch)
        self.rev = QCheckBox("Richtung umkehren (Mausrad vor = vergrößern)")
        self.rev.setChecked(nav_opt("zoom_reverse", False))
        f.addRow("Zoomverhalten", self.rev)
        self.cur = QCheckBox("Auf Cursor zoomen")
        self.cur.setChecked(nav_opt("zoom_cursor", True))
        f.addRow("", self.cur)
        self.mst = QComboBox()
        self.mst.addItems(MENU_STYLES)
        self.mst.setCurrentText(menu_style())
        self.mst.setToolTip("Markierungsmenü: Kreismenü mit Gesten (Inventor-Standard).\n"
                            "Kontextmenü: normale Liste untereinander, wie Inventor mit 'Kontextmenü verwenden'.")
        f.addRow("Rechtsklick-Menü", self.mst)
        self.lorb = QCheckBox("Linke Maustaste ziehen = Drehen (Klick wählt weiter aus)")
        self.lorb.setChecked(nav_opt("left_orbit", True))
        f.addRow("Drehen", self.lorb)
        self.cube = QCheckBox("ViewCube anzeigen")
        self.cube.setChecked(nav_opt("viewcube", True))
        f.addRow("Navigation", self.cube)
        self.askp = QCheckBox("Beim Programmstart fragen, in welchem Projekt gearbeitet wird")
        self.askp.setChecked(str(QSettings("PA", "PA CAD").value("ask_project", True)).lower() not in ("false", "0"))
        f.addRow("Projekt", self.askp)
        lab = QLabel("Standard ist Dunkel. Farbschema und ViewCube wirken nach dem Neustart, alles andere sofort.")
        lab.setStyleSheet("color:%s" % T["muted"])
        f.addRow(lab)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self._ok)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def _ok(self):
        s = settings()
        s.setValue("ui/scheme", self.sch.currentText())
        s.setValue("nav/zoom_reverse", self.rev.isChecked())
        s.setValue("nav/zoom_cursor", self.cur.isChecked())
        s.setValue("nav/viewcube", self.cube.isChecked())
        s.setValue("nav/left_orbit", self.lorb.isChecked())
        s.setValue("nav/menu_style", self.mst.currentText())
        QSettings("PA", "PA CAD").setValue("ask_project", self.askp.isChecked())
        self.accept()
