# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# ---------------------------------------------------------------------------
# PA CAD - pacad_viewer.py
# Version : 7.4.5
# Autor   : T. Pfeiffer
# Inhalt  : Datei-Betrachter fuer alle Dateien ohne eigene Ansicht: Textdateien bearbeitbar,
#           CAD4U-Tabellen (Stifte, Layer, Schriften, Bibliothek) als Tabelle, sonst Inhalt als
#           Text und Hex. Programme (EXE, DLL ...) werden nie geoeffnet.
# ---------------------------------------------------------------------------
import os
import struct
import re

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QTabWidget,
                               QTableWidget, QTableWidgetItem, QMessageBox, QAbstractItemView)

TEXT_EXT = (".txt", ".log", ".lsy", ".siz", ".lst", ".map", ".ini", ".cfg", ".csv", ".xml", ".json", ".htm", ".html", ".rtf",
            ".txs", ".pll", ".ctt", ".pcl", ".plw", ".lpw", ".md", ".gdl")
KIND = {".pen": "CAD4U-Stifttabelle", ".lft": "CAD4U-Layertabelle", ".ffg": "CAD4U-Schriftentabelle", ".dim": "CAD4U-Bemaßungsstil",
        ".net": "CAD4U-Bibliotheksnetz", ".dat": "CAD4U-Bibliothek", ".sys": "CAD4U-Bibliotheksinfo", ".siz": "CAD4U-Größentabelle",
        ".lsy": "CAD4U-Liniensymbol", ".txs": "CAD4U-Textstil", ".pll": "CAD4U-Plotliste", ".ctt": "CAD4U-Papiertabelle",
        ".pcl": "CAD4U-Plotkonfiguration", ".plw": "CAD4U-Plotfenster", ".lpw": "CAD4U-Einstellungen", ".map": "Zuordnung",
        ".lst": "Liste", ".log": "Protokoll", ".txt": "Text", ".rtf": "RTF-Text", ".bin": "Binärdaten"}


def decode_text(b):
    """-> (text, encoding) or (None, None) when the file is not text"""
    if not b:
        return "", "utf-8"
    sample = b[:8192]
    bad = sum(1 for c in sample if c < 9 or (13 < c < 32 and c != 27))
    if bad > len(sample) * 0.02:
        return None, None
    if sum(1 for c in sample if c >= 0x80) > len(sample) * 0.3:       # mostly high bytes: binary
        return None, None
    for enc in ("utf-8", "cp1252"):
        try:
            return b.decode(enc), enc
        except UnicodeDecodeError:
            pass
    return b.decode("cp850", "replace"), "cp850"


def table_rows(path, b):
    """known CAD4U tables -> (headers, rows) or None"""
    e = os.path.splitext(path)[1].lower()
    try:
        if e == ".pen":                                          # name, number, line width (double), ...
            rows = []
            for m in re.finditer(rb"([A-Za-z][\x20-\x7e]{0,30})\x00(\d{1,3})\x00(.{8})", b, re.S):
                w = struct.unpack("<d", m.group(3))[0]
                rows.append([m.group(2).decode(), m.group(1).decode("cp850", "replace"), ("%.2f mm" % w) if 0 < w < 10 else ""])
            return (["Stift", "Name", "Strichstärke"], rows) if rows else None
        if e == ".lft":
            rows = []
            for m in re.finditer(rb"([\x20-\xfe]{2,31})\x00", b):
                t_ = m.group(1).decode("cp850", "replace")
                if sum(1 for c in t_ if c.isalnum() or c in " -_./") >= 0.8 * len(t_) and any(c.isalpha() for c in t_):
                    rows.append([str(len(rows) + 1), t_])
            return (["Nr.", "Layer"], rows) if rows else None
        if e == ".ffg":
            rows = [[str(i + 1), m.group(1).decode("cp850")] for i, m in enumerate(re.finditer(rb"([A-Z][A-Z0-9_]{2,})\x00", b))]
            return (["Nr.", "Schrift"], rows) if rows else None
        if e in (".sys", ".dat"):
            rows = []
            for m in re.finditer(rb"(\d\d\.\d\d\.\d\d)\x00.{3}([\x20-\xfe]{3,})", b):
                rows.append([m.group(1).decode(), m.group(2).decode("cp850", "replace").strip()])
            return (["Stand", "Eintrag"], rows) if rows else None
        if e == ".dim":
            nm = re.findall(rb"([A-Z][A-Z0-9_ ]{2,})\x00", b)
            return (["Bemaßungsstil"], [[x.decode("cp850")] for x in nm]) if nm else None
    except Exception:
        return None
    return None


def hexdump(b, limit=65536):
    out = []
    for k in range(0, min(len(b), limit), 16):
        h = b[k:k + 16]
        out.append("%08X  %-48s  %s" % (k, h.hex(" "), "".join(chr(c) if 32 <= c < 127 else "." for c in h)))
    if len(b) > limit:
        out.append("... (%d Bytes, gezeigt die ersten %d)" % (len(b), limit))
    return "\n".join(out)


def strings_of(b, n=4):
    return "\n".join(m.group().decode("cp850", "replace") for m in re.finditer(rb"[\x20-\x7e\x80-\xfe]{%d,}" % n, b[:2000000]))


class FileViewer(QDialog):
    """shows any file; text files can be edited and saved"""

    def __init__(self, parent, path):
        super().__init__(parent)
        self.path = path
        e = os.path.splitext(path)[1].lower()
        with open(path, "rb") as f:
            self.raw = f.read()
        self.setWindowTitle("Datei - %s" % os.path.basename(path))
        self.resize(1000, 700)
        lay = QVBoxLayout(self)
        kind = KIND.get(e, (e[1:].upper() + "-Datei") if e else "Datei")
        info = QLabel("<b>%s</b> &nbsp; %s &nbsp; (%s Bytes)" % (os.path.basename(path), kind, format(len(self.raw), ",").replace(",", ".")))
        lay.addWidget(info)
        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)
        mono = QFont("Consolas")
        mono.setStyleHint(QFont.Monospace)
        self.text, self.enc = decode_text(self.raw)
        self.edit = None
        tr = table_rows(path, self.raw)
        if tr:
            tw = QTableWidget(len(tr[1]), len(tr[0]))
            tw.setHorizontalHeaderLabels(tr[0])
            tw.setEditTriggers(QAbstractItemView.NoEditTriggers)
            for i, r in enumerate(tr[1]):
                for j, v in enumerate(r):
                    tw.setItem(i, j, QTableWidgetItem(v))
            tw.horizontalHeader().setStretchLastSection(True)
            self.tabs.addTab(tw, "Tabelle")
        if self.text is not None:
            self.edit = QPlainTextEdit(self.text)
            self.edit.setFont(mono)
            self.tabs.addTab(self.edit, "Text (bearbeitbar)")
        else:
            st = QPlainTextEdit(strings_of(self.raw))
            st.setReadOnly(True)
            st.setFont(mono)
            self.tabs.addTab(st, "Texte in der Datei")
        hx = QPlainTextEdit(hexdump(self.raw))
        hx.setReadOnly(True)
        hx.setFont(mono)
        hx.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.tabs.addTab(hx, "Hex")
        hb = QHBoxLayout()
        note = QLabel("Textdatei: ändern und speichern." if self.edit is not None else
                      "Binärdatei: Inhalt wird angezeigt; geändert werden kann sie nur im Programm, das sie geschrieben hat.")
        note.setWordWrap(True)
        hb.addWidget(note, 1)
        if self.edit is not None:
            b1 = QPushButton("Speichern")
            b1.clicked.connect(self.save)
            hb.addWidget(b1)
            b2 = QPushButton("Speichern unter ...")
            b2.clicked.connect(lambda: self.save(True))
            hb.addWidget(b2)
        b3 = QPushButton("Schließen")
        b3.clicked.connect(self.reject)
        hb.addWidget(b3)
        lay.addLayout(hb)

    def save(self, ask=False):
        from PySide6.QtWidgets import QFileDialog
        path = self.path
        if ask:
            path, _ = QFileDialog.getSaveFileName(self, "Speichern unter", self.path)
            if not path:
                return False
        try:
            data = self.edit.toPlainText()
            if "\r\n" in self.text:
                data = data.replace("\r\n", "\n").replace("\n", "\r\n")
            with open(path, "wb") as f:
                f.write(data.encode(self.enc or "utf-8", "replace"))
            self.text = data
            self.path = path
            return True
        except Exception as ex:
            QMessageBox.warning(self, "Speichern", "Die Datei ließ sich nicht speichern:\n%s" % ex)
            return False
