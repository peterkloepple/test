# -*- coding: utf-8 -*-
# ==========================================================================
# PA SchemaCAD - pacad_key.py
# Version : 7.4.1
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : licence key check of the Pfeiffer licence system (format v1, module 1.1.1).
#           Without a valid key PA SchemaCAD does not start; a running program is checked
#           again every hour (expiry over midnight).
#           v7.4.1: only modules that every built PA_CAD.exe contains (own HMAC on hashlib,
#           no hmac / uuid import at module level) - an older EXE lacks parts of the standard library.
#
# Key      : Name|Ablauf|Produkt|Bindung|Signatur
#   Name     : name or e-mail address of the licensee (e-mail compared in lower case)
#   Ablauf   : YYYY-MM-DD, 9999-12-31 = unlimited
#   Produkt  : PY-SCHEMACAD
#   Bindung  : "*" = none, otherwise MAC address of this computer (aa:bb:cc:dd:ee:ff)
#   Signatur : HMAC-SHA256(product key, "Name|Ablauf|Produkt|Bindung") as hex
#
# PRODUCT KEY: comes from Pfeiffer_Lizenz_Keygen (--produktkey PY-SCHEMACAD), cut into
#   four parts of 16 characters (A B C D), stored below in mixed order.
#   As long as the parts are the placeholder zeros the check is NOT armed:
#   PA SchemaCAD then starts without a key and says so (Hilfe > Lizenzschluessel).
#   Entwicklung\Produktkey_eintragen.bat writes the parts, rebuilds the update file, gives the setup in the
#   delivery folder the key (PA_SchemaCAD_Setup_v<version>.exe) and patches an existing installation.
# ==========================================================================
import os
import re
import sys
import hashlib
import datetime

MODULE_VERSION = "1.1.1"
PRODUKT_ID = "PY-SCHEMACAD"
KEY_PARTS = [
    "0000000000000000",   # part C
    "0000000000000000",   # part A
    "0000000000000000",   # part D
    "0000000000000000",   # part B
]
KEY_ORDER = [2, 4, 1, 3]  # positions of A, B, C, D (1-based)

UNLIMITED = "9999-12-31"
WARN_DAYS = 30
RECHECK_MS = 3600 * 1000

_state = {"ok": False, "text": "nicht geprueft", "info": {}}


# ---------------------------------------------------------------- core
def _product_key():
    return "".join(KEY_PARTS[i - 1] for i in KEY_ORDER)


def armed():
    """False while the product key is still the placeholder"""
    return bool(_product_key().strip("0"))


def _hmac_sha256_hex(key, msg):
    """HMAC-SHA256 (RFC 2104) on hashlib alone - the module hmac is missing in some built EXE files"""
    if len(key) > 64:
        key = hashlib.sha256(key).digest()
    key = key + b"\x00" * (64 - len(key))
    inner = hashlib.sha256(bytes(b ^ 0x36 for b in key) + msg).digest()
    return hashlib.sha256(bytes(b ^ 0x5C for b in key) + inner).hexdigest()


def _sign(name, ablauf, pid, bindung):
    msg = "|".join([name, ablauf, pid, bindung]).encode("utf-8")
    return _hmac_sha256_hex(_product_key().encode("utf-8"), msg)


_MACS = None


def local_macs():
    """MAC addresses of this computer, lower case with colons"""
    global _MACS
    if _MACS is not None:
        return _MACS
    macs = []
    try:
        import uuid
        n = uuid.getnode()
        if (n >> 40) % 2 == 0:                # not a random value
            macs.append(":".join("%02x" % ((n >> (8 * i)) & 0xFF) for i in reversed(range(6))))
    except Exception:
        pass
    if os.name == "nt":
        try:
            import subprocess
            out = subprocess.run(["getmac", "/fo", "csv", "/nh"], capture_output=True, text=True, timeout=8,
                                 creationflags=0x08000000).stdout          # no console window
            for m in re.findall(r"(?:[0-9A-Fa-f]{2}-){5}[0-9A-Fa-f]{2}", out):
                m = m.lower().replace("-", ":")
                if m not in macs:
                    macs.append(m)
        except Exception:
            pass
    _MACS = macs
    return macs


def check(lic):
    """check a key -> (ok, text, info); sets the module state"""
    lic = (lic or "").strip().lstrip("﻿")
    info = {}
    if not lic:
        return _apply(False, "Kein Lizenzschlüssel eingetragen", info)
    parts = lic.split("|")
    if len(parts) != 5:
        return _apply(False, "Lizenzschlüssel hat das falsche Format", info)
    name, ablauf, pid, bindung, sig = [x.strip() for x in parts]
    is_mail = "@" in name
    if is_mail:
        name = name.lower()
    info = {"name": name, "ablauf": ablauf, "produkt": pid, "bindung": bindung,
            "art": "email" if is_mail else "name"}
    if pid != PRODUKT_ID:
        return _apply(False, "Der Schlüssel gehört zu einem anderen Produkt (%s)" % pid, info)
    if _sign(name, ablauf, pid, bindung) != sig.lower():
        return _apply(False, "Lizenzschlüssel ist ungültig (Signatur stimmt nicht)", info)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ablauf):
        return _apply(False, "Ablaufdatum im Schlüssel ist ungültig", info)
    try:
        exp = datetime.date.fromisoformat(ablauf)
    except ValueError:
        return _apply(False, "Ablaufdatum im Schlüssel ist ungültig", info)
    rest = (exp - datetime.date.today()).days
    info["tage"] = rest
    if rest < 0:
        return _apply(False, "Die Lizenz ist am %s abgelaufen" % _de(ablauf), info)
    if bindung != "*" and bindung.lower() not in local_macs():
        return _apply(False, "Die Lizenz ist an einen anderen Rechner gebunden (%s)" % bindung, info)
    if ablauf == UNLIMITED:
        txt = "Lizenz: %s (unbegrenzt)" % name
    elif rest <= WARN_DAYS:
        txt = "Lizenz: %s - läuft in %d Tagen ab (%s)" % (name, rest, _de(ablauf))
    else:
        txt = "Lizenz: %s bis %s" % (name, _de(ablauf))
    return _apply(True, txt, info)


def _de(iso):
    try:
        return datetime.date.fromisoformat(iso).strftime("%d.%m.%Y")
    except ValueError:
        return iso


def _apply(ok, txt, info):
    _state.update(ok=ok, text=txt, info=info)
    print("[LIZENZ] %s | %s" % ("OK" if ok else "GESPERRT", txt))
    return ok, txt, info


# ---------------------------------------------------------------- state / storage
def _file():
    return os.path.join(os.path.expanduser("~"), ".pa_cad", "schluessel_schemacad.txt")


def load():
    try:
        with open(_file(), encoding="utf-8-sig") as fh:
            return fh.read().strip()
    except Exception:
        return ""


def save(lic):
    try:
        os.makedirs(os.path.dirname(_file()), exist_ok=True)
        with open(_file(), "w", encoding="utf-8") as fh:
            fh.write((lic or "").strip() + "\n")
        return True
    except Exception as e:
        print("Lizenzschluessel:", e)
        return False


def valid():
    """True if PA SchemaCAD may run: check not armed, or the stored key is valid"""
    if not armed():
        return True
    return _state["ok"]


def warn():
    """True if the key is valid but expires within WARN_DAYS"""
    i = _state["info"]
    return bool(armed() and _state["ok"] and i.get("ablauf") != UNLIMITED and i.get("tage", 9999) <= WARN_DAYS)


def text():
    if not armed():
        return "Lizenzprüfung noch nicht aktiviert (Produkt-Key fehlt)"
    return _state["text"]


def recheck():
    """check the stored key again -> valid()"""
    if armed():
        check(load())
    return valid()


# ---------------------------------------------------------------- Qt
def dialog(parent=None, must=False):
    """enter / show the licence key.
    must=True: PA SchemaCAD may not run without a valid key - accept only with a valid key, else leave.
    -> True if a valid key is stored afterwards (or the check is not armed)"""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton,
                                   QApplication)
    d = QDialog(parent)
    d.setWindowTitle("PA SchemaCAD - Lizenzschlüssel")
    d.resize(680, 420)
    lay = QVBoxLayout(d)
    lay.addWidget(QLabel("<b style='font-size:15px'>PA SchemaCAD</b> &nbsp; Produkt %s<br>"
                         "Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.<br>"
                         "<span style='color:#ff9f0a'>Nutzung nur mit einem Lizenzschlüssel von T. Pfeiffer.</span>"
                         % PRODUKT_ID))
    lay.addWidget(QLabel("Lizenzschlüssel (so einfügen, wie er geliefert wurde):"))
    ed = QPlainTextEdit(load())
    ed.setPlaceholderText("Name oder E-Mail|JJJJ-MM-TT|%s|*|Signatur" % PRODUKT_ID)
    ed.setFixedHeight(90)
    lay.addWidget(ed)
    st = QLabel()
    st.setWordWrap(True)
    lay.addWidget(st)
    macs = local_macs()
    mac = QLabel("Rechner-Kennung für eine gebundene Lizenz (MAC): <b>%s</b>" % (", ".join(macs) or "nicht ermittelbar"))
    mac.setWordWrap(True)
    mac.setTextInteractionFlags(Qt.TextSelectableByMouse)
    lay.addWidget(mac)
    lay.addStretch(1)
    row = QHBoxLayout()
    cp = QPushButton("Kennung kopieren")
    cp.setEnabled(bool(macs))
    cp.clicked.connect(lambda: QApplication.clipboard().setText(macs[0] if macs else ""))
    ok = QPushButton("Prüfen und speichern")
    ok.setDefault(True)
    no = QPushButton("PA SchemaCAD beenden" if must else "Schließen")
    row.addWidget(cp)
    row.addStretch(1)
    row.addWidget(no)
    row.addWidget(ok)
    lay.addLayout(row)

    def show(good, txt):
        st.setText("<span style='color:%s'>&#9679;</span> %s" % ("#30d158" if good else "#ff453a", txt))

    def show_now():
        if not armed():
            st.setText("<span style='color:#ff9f0a'>&#9679;</span> %s. PA SchemaCAD läuft im Moment ohne Schlüssel." % text())
        elif warn():
            st.setText("<span style='color:#ff9f0a'>&#9679;</span> %s" % text())
        else:
            show(_state["ok"], _state["text"])

    def try_key():
        if not armed():
            show_now()
            return
        good, txt, _i = check(ed.toPlainText())
        if good:
            save(ed.toPlainText())
            if must:
                d.accept()
                return
        else:
            check(load())                      # keep the state of the stored key
            show(False, txt)
            return
        show_now()

    ok.clicked.connect(try_key)
    no.clicked.connect(d.reject)
    if armed():
        check(load())
    show_now()
    d._ed, d._ok, d._st, d._no = ed, ok, st, no
    d.exec()
    return valid()


def gate(splash=None):
    """at program start, after the licence contract: PA SchemaCAD only goes on with a valid key.
    -> True to go on, False to leave"""
    if not armed():
        print("[LIZENZ] WARNUNG: Produkt-Key steht noch auf Platzhalter - Lizenzpruefung nicht aktiv")
        return True
    if recheck():
        return True
    if splash is not None:
        splash.hide()
    good = dialog(None, must=True)
    if good and splash is not None:
        splash.show()
    return good


def watch(win, on_text=None):
    """hourly check while the program runs. An expired key asks for a new one; without it PA SchemaCAD closes
    (the window's own close handling asks to save changed documents first)."""
    from PySide6.QtCore import QTimer

    def tick():
        if not recheck():
            if not dialog(win, must=True):
                win.close()
                return
        if on_text:
            on_text(text(), warn())
    t = QTimer(win)
    t.timeout.connect(tick)
    t.start(RECHECK_MS)
    win._key_timer = t
    if on_text:
        on_text(text(), warn())
    return t
