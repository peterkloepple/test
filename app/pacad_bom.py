# -*- coding: utf-8 -*-
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# ============================================================================
#  PA CAD - pacad_bom.py
#  Version 5.0.0  -  Autor: T. Pfeiffer
#  Stueckliste frei bearbeiten (wie Inventor: Stuecklisten-Editor) und
#  Export als Excel (.xlsx, ohne Zusatzpaket) und PDF (Qt PDF-Writer).
#  - Ueberschriebene Werte bleiben erhalten, auch wenn sich das Modell aendert
#  - eigene Zeilen und Spalten, Spalten umbenennen / ausblenden / verschieben
#  - Zeilen ausblenden, verschieben, sortieren, Pos. neu nummerieren
#  - JEDE Tabelle im Programm: Rechtsklick -> Excel / PDF / CSV
# ============================================================================
import os
import re
import csv
import copy
import datetime
import zipfile
from xml.sax.saxutils import escape

from PySide6.QtCore import Qt, QObject, QEvent, QMarginsF, QRectF
from PySide6.QtGui import (QColor, QBrush, QFont, QPainter, QPdfWriter, QPageSize, QPageLayout, QPen,
                           QFontMetricsF, QTextDocument)
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QToolButton,
                               QHeaderView, QLabel, QCheckBox, QMenu, QFileDialog, QMessageBox, QInputDialog,
                               QDialogButtonBox, QAbstractItemView, QApplication, QLineEdit, QComboBox,
                               QAbstractSpinBox, QTextEdit, QTextBrowser, QWidget)

VERSION = "5.0.0"

# base columns: key, title, weight on the drawing sheet, right aligned
COLS_PART = [("pos", "Pos", 12, True), ("qty", "Stk", 12, True), ("name", "Benennung", 52, False),
             ("descr", "Abmessung / Profil", 58, False), ("length", "Länge", 22, True), ("mass", "kg", 24, True)]
COLS_ASM = [("pos", "Pos", 12, True), ("qty", "Stk", 12, True), ("name", "Benennung", 50, False),
            ("descr", "Zeichnungsnr. / Werkstoff", 52, False), ("file", "Datei", 40, False),
            ("length", "Länge", 20, True), ("mass", "kg", 22, True)]
NUM_KEYS = ("pos", "qty", "length", "mass")


def _num(v, nd=2):
    try:
        s = ("%%.%df" % nd) % float(v)
    except (TypeError, ValueError):
        return str(v)
    if "." in s:
        s = s.rstrip("0").rstrip(".") if nd > 0 else s
    return s.replace(".", ",")


def parse_number(s):
    """'1.234,5' / '1234.5' / '12 kg' -> float or None"""
    if s is None:
        return None
    t = str(s).strip().replace(" ", "").replace(" ", "")
    t = re.sub(r"[A-Za-z°%€]+$", "", t)
    if not t or not re.fullmatch(r"[-+]?[0-9.,]+", t):
        return None
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif t.count(".") > 1:
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


def base_cols(kind):
    return COLS_ASM if kind == "asm" else COLS_PART


def row_key(r, kind):
    if kind == "asm":
        return "F:" + str(r.get("file", ""))
    return "B:%s|%s" % (r.get("name", ""), r.get("descr", ""))


def auto_cells(r, kind, num=_num):
    c = {"pos": str(r.get("pos", "")), "qty": str(r.get("qty", "")), "name": str(r.get("name", "")),
         "descr": str(r.get("descr", "")).strip(),
         "length": num(r["length"], 1) if r.get("length") else "",
         "mass": num(float(r.get("mass", 0.0)) * float(r.get("qty", 1) or 1), 2)}
    if kind == "asm":
        c["file"] = str(r.get("file", ""))
    return c


def empty_model():
    return {"cols": [], "cells": {}, "extra": [], "hide": [], "order": [], "renumber": True, "sum": True}


def normalize(model, kind):
    m = copy.deepcopy(model) if model else empty_model()
    for k, v in empty_model().items():
        m.setdefault(k, copy.deepcopy(v))
    have = [c["key"] for c in m["cols"]]
    for key, title, _w, _r in base_cols(kind):
        if key not in have:
            m["cols"].append({"key": key, "title": title, "hide": False})
    return m


def col_info(kind, key):
    for k, t, w, r in base_cols(kind):
        if k == key:
            return t, w, r
    return key, 30, False


def merge(auto_rows, model, kind, num=_num, with_hidden=False):
    """auto rows (builder / assembly) + user edits -> list of rows.
    row = {"_key", "_auto"(bool), "_hidden"(bool), "_avals"(dict), "_unit", colkey: text}"""
    m = normalize(model, kind)
    rows = {}
    auto_order = []
    for r in auto_rows:
        k = row_key(r, kind)
        if k in rows:          # same key twice -> make it unique
            i = 2
            while "%s#%d" % (k, i) in rows:
                i += 1
            k = "%s#%d" % (k, i)
        av = auto_cells(r, kind, num)
        row = dict(av)
        row.update({"_key": k, "_auto": True, "_avals": av, "_unit": float(r.get("mass", 0.0) or 0.0)})
        rows[k] = row
        auto_order.append(k)
    for x in m["extra"]:
        row = {c["key"]: "" for c in m["cols"]}
        row.update({kk: vv for kk, vv in x.items() if not kk.startswith("_")})
        row.update({"_key": x["_key"], "_auto": False, "_avals": {}, "_unit": None})
        rows[x["_key"]] = row
    order = [k for k in m["order"] if k in rows]
    for k in auto_order + [x["_key"] for x in m["extra"]]:
        if k not in order:
            order.append(k)
    out = []
    for k in order:
        row = rows[k]
        ed = m["cells"].get(k, {}) if row["_auto"] else {}
        for ck, v in ed.items():
            row[ck] = v
        # quantity changed by the user, mass not -> recompute row mass
        if row["_auto"] and "qty" in ed and "mass" not in ed and row["_unit"] is not None:
            q = parse_number(ed["qty"])
            if q is not None:
                row["mass"] = num(row["_unit"] * q, 2)
        for c in m["cols"]:
            row.setdefault(c["key"], "")
        row["_hidden"] = k in m["hide"]
        row["_edited"] = set(ed.keys())
        if row["_hidden"] and not with_hidden:
            continue
        out.append(row)
    if m.get("renumber", True):
        n = 0
        for row in out:
            if row["_hidden"]:
                continue
            n += 1
            if "pos" not in row["_edited"] and not (not row["_auto"] and str(row.get("pos", "")).strip()):
                row["pos"] = str(n)
    return out


def visible_cols(model, kind):
    m = normalize(model, kind)
    return [c for c in m["cols"] if not c.get("hide")]


def table(auto_rows, model, kind, num=_num):
    """-> (titles, keys, rows as list of str lists, sum text or '')"""
    m = normalize(model, kind)
    cols = visible_cols(m, kind)
    rows = merge(auto_rows, m, kind, num)
    data = [[str(r.get(c["key"], "")) for c in cols] for r in rows]
    total = ""
    if m.get("sum", True):
        tot = 0.0
        ok = False
        for r in rows:
            v = parse_number(r.get("mass"))
            if v is not None:
                tot += v
                ok = True
        if ok:
            total = num(tot, 2)
    return [c["title"] for c in cols], [c["key"] for c in cols], data, total


def drawing_table(auto_rows, model, kind, num=_num):
    """table for the parts list on the drawing sheet: {"cols":[(title, weight, right)], "rows":[[str]]}"""
    titles, keys, data, _tot = table(auto_rows, model, kind, num)
    cols = []
    for t, k in zip(titles, keys):
        _t, w, r = col_info(kind, k)
        cols.append((t, w, r))
    return {"cols": cols, "rows": data}


def legacy_table(rows, num=_num):
    """old style list of dicts (part rows) -> drawing table"""
    return drawing_table(rows, None, "part", num)


# ---------------------------------------------------------------------------
#  Excel (.xlsx) - written directly (Office Open XML), no extra package
# ---------------------------------------------------------------------------
def _col_letter(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _sheet_name(t):
    t = re.sub(r"[\[\]\*\?/\\:]", "_", t or "Tabelle").strip() or "Tabelle"
    return t[:31]


def write_xlsx(path, title, headers, rows, info=(), total=None, numeric_cols=None):
    """headers: list of str, rows: list of list of str, info: [(label, value)]
    numeric_cols: indices written as numbers if parsable (None = auto detect per cell)"""
    lines = []          # (row index, xml)
    r = 1

    def cell(ci, ri, val, style, force_text=False):
        ref = "%s%d" % (_col_letter(ci), ri)
        if not force_text:
            num = parse_number(val)
            if num is not None and str(val).strip() != "" and (numeric_cols is None or ci in numeric_cols):
                return '<c r="%s" s="%d"><v>%s</v></c>' % (ref, style if style != 3 else 4, repr(num))
        return '<c r="%s" s="%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (
            ref, style, escape(str(val)))
    out = []
    out.append('<row r="%d" ht="22" customHeight="1">%s</row>' % (r, cell(0, r, title, 1, True)))
    r += 1
    for lab, val in info:
        out.append('<row r="%d">%s%s</row>' % (r, cell(0, r, lab, 5, True), cell(1, r, val, 0, True)))
        r += 1
    r += 1
    head_row = r
    out.append('<row r="%d">%s</row>' % (r, "".join(cell(i, r, h, 2, True) for i, h in enumerate(headers))))
    r += 1
    for row in rows:
        out.append('<row r="%d">%s</row>' % (r, "".join(cell(i, r, v, 3) for i, v in enumerate(row))))
        r += 1
    if total is not None and total != "" and headers:
        n = len(headers)
        out.append('<row r="%d">%s%s</row>' % (r, cell(max(0, n - 2), r, "Summe", 6, True), cell(n - 1, r, total, 6)))
        r += 1
    widths = []
    for i, h in enumerate(headers):
        w = max([len(str(h))] + [len(str(x[i])) for x in rows if i < len(x)] + [4])
        widths.append(min(60, w + 3))
    if widths:
        widths[0] = max(widths[0], min(40, max([len(str(lab)) for lab, _v in info] + [0]) + 2))
    cols_xml = "<cols>%s</cols>" % "".join('<col min="%d" max="%d" width="%d" customWidth="1"/>' % (i + 1, i + 1, w)
                                           for i, w in enumerate(widths)) if widths else ""
    last = _col_letter(max(0, len(headers) - 1))
    sheet = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
             '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
             '<sheetViews><sheetView workbookViewId="0"><pane ySplit="%d" topLeftCell="A%d" activePane="bottomLeft" '
             'state="frozen"/></sheetView></sheetViews>'
             '<sheetFormatPr defaultRowHeight="15"/>%s<sheetData>%s</sheetData>'
             '<autoFilter ref="A%d:%s%d"/>'
             '<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>'
             '<pageSetup paperSize="9" orientation="%s" fitToWidth="1" fitToHeight="0"/>'
             '</worksheet>') % (head_row, head_row + 1, cols_xml, "".join(out), head_row, last,
                                max(head_row, head_row + len(rows)), "landscape" if len(headers) > 6 else "portrait")
    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
              '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
              '<numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.###"/></numFmts>'
              '<fonts count="4"><font><sz val="10"/><name val="Arial"/></font>'
              '<font><b/><sz val="14"/><color rgb="FF3C4860"/><name val="Arial"/></font>'
              '<font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Arial"/></font>'
              '<font><b/><sz val="10"/><name val="Arial"/></font></fonts>'
              '<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
              '<fill><patternFill patternType="solid"><fgColor rgb="FF3C4860"/><bgColor indexed="64"/></patternFill></fill>'
              '<fill><patternFill patternType="solid"><fgColor rgb="FFF2F2F7"/><bgColor indexed="64"/></patternFill></fill></fills>'
              '<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>'
              '<border><left style="thin"><color rgb="FFD1D1D6"/></left><right style="thin"><color rgb="FFD1D1D6"/></right>'
              '<top style="thin"><color rgb="FFD1D1D6"/></top><bottom style="thin"><color rgb="FFD1D1D6"/></bottom><diagonal/></border></borders>'
              '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
              '<cellXfs count="7">'
              '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
              '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
              '<xf numFmtId="0" fontId="2" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>'
              '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>'
              '<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>'
              '<xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
              '<xf numFmtId="164" fontId="3" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>'
              '</cellXfs><cellStyles count="1"><cellStyle name="Standard" xfId="0" builtinId="0"/></cellStyles>'
              '</styleSheet>')
    sname = _sheet_name(title)
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
          '<sheets><sheet name="%s" sheetId="1" r:id="rId1"/></sheets>'
          '<definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">\'%s\'!$A$%d:$%s$%d</definedName>'
          '</definedNames></workbook>') % (escape(sname), escape(sname).replace("'", "''"), head_row, last,
                                           max(head_row, head_row + len(rows)))
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            '</Relationships>')
    wrels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
             '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
             '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
             '</Relationships>')
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>%s</dc:title><dc:creator>PA CAD</dc:creator>'
            '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created></cp:coreProperties>') % (escape(title), now)
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("docProps/core.xml", core)
        z.writestr("xl/workbook.xml", wb)
        z.writestr("xl/_rels/workbook.xml.rels", wrels)
        z.writestr("xl/styles.xml", styles)
        z.writestr("xl/worksheets/sheet1.xml", sheet)
    os.replace(tmp, path)


def write_csv(path, headers, rows, total=None):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(headers)
        for r in rows:
            w.writerow(r)
        if total:
            w.writerow([""] * max(0, len(headers) - 2) + ["Summe", total])


# ---------------------------------------------------------------------------
#  PDF - table on A4 (portrait or landscape), header repeated on each page
# ---------------------------------------------------------------------------
HAUS = QColor("#3C4860")
BLAU = QColor("#0A84FF")


def write_pdf(path, title, headers, rows, info=(), total=None, right_cols=None, subtitle=""):
    if right_cols is None:
        right_cols = set()
        for i in range(len(headers)):
            vals = [r[i] for r in rows if i < len(r) and str(r[i]).strip()]
            if vals and all(parse_number(v) is not None for v in vals):
                right_cols.add(i)
    pw = QPdfWriter(path)
    pw.setResolution(300)
    pw.setTitle(title)
    pw.setCreator("PA CAD %s" % VERSION)
    # width estimate decides orientation
    est = sum(min(45, max([len(str(h))] + [len(str(r[i])) for r in rows if i < len(r)] + [3])) + 2
              for i, h in enumerate(headers))
    land = est > 95
    pw.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Landscape if land else QPageLayout.Portrait,
                                 QMarginsF(0, 0, 0, 0), QPageLayout.Millimeter))
    p = QPainter(pw)
    try:
        dpm = 300 / 25.4
        W = (297.0 if land else 210.0) * dpm
        H = (210.0 if land else 297.0) * dpm
        M = 15 * dpm
        f_title = QFont("Arial")
        f_title.setPointSizeF(16)
        f_title.setBold(True)
        f_sub = QFont("Arial")
        f_sub.setPointSizeF(9.5)
        f_head = QFont("Arial")
        f_head.setPointSizeF(8.5)
        f_head.setBold(True)
        f_cell = QFont("Arial")
        f_cell.setPointSizeF(8.5)
        f_foot = QFont("Arial")
        f_foot.setPointSizeF(7.5)
        fm = QFontMetricsF(f_cell, pw)
        fmh = QFontMetricsF(f_head, pw)
        # column widths: by content, then scaled to the page
        avail = W - 2 * M
        nat = []
        for i, h in enumerate(headers):
            w = fmh.horizontalAdvance(str(h))
            for r in rows:
                if i < len(r):
                    w = max(w, fm.horizontalAdvance(str(r[i])))
            nat.append(min(w, avail * 0.45) + 3.5 * dpm)
        tot_nat = sum(nat) or 1
        cw = [x * avail / tot_nat for x in nat] if tot_nat > avail or len(headers) > 3 else nat
        if tot_nat <= avail and len(headers) > 3:
            # spread the spare width over the text columns
            spare = avail - tot_nat
            txt = [i for i in range(len(headers)) if i not in right_cols] or list(range(len(headers)))
            cw = list(nat)
            for i in txt:
                cw[i] += spare / len(txt)
        rh = 6.2 * dpm
        page = [1]
        today = datetime.date.today().strftime("%d.%m.%Y")

        def band():
            p.fillRect(QRectF(0, 0, W, 24 * dpm), HAUS)
            p.fillRect(QRectF(0, 24 * dpm, W, 0.8 * dpm), BLAU)
            p.setPen(QColor("white"))
            p.setFont(f_title)
            p.drawText(QRectF(M, 4 * dpm, W - 2 * M, 11 * dpm), Qt.AlignLeft | Qt.AlignVCenter, title)
            p.setFont(f_sub)
            p.drawText(QRectF(M, 14 * dpm, W - 2 * M, 7 * dpm), Qt.AlignLeft | Qt.AlignVCenter,
                       subtitle or "Erstellt mit PA CAD")
            p.drawText(QRectF(M, 14 * dpm, W - 2 * M, 7 * dpm), Qt.AlignRight | Qt.AlignVCenter, today)

        def footer():
            p.setPen(QColor("#6E6E73"))
            p.setFont(f_foot)
            p.drawLine(QRectF(M, H - 11 * dpm, W - 2 * M, 0).topLeft(), QRectF(M, H - 11 * dpm, W - 2 * M, 0).topRight())
            p.drawText(QRectF(M, H - 10 * dpm, W - 2 * M, 6 * dpm), Qt.AlignLeft | Qt.AlignVCenter, "PA CAD %s" % VERSION)
            p.drawText(QRectF(M, H - 10 * dpm, W - 2 * M, 6 * dpm), Qt.AlignRight | Qt.AlignVCenter, "Seite %d" % page[0])

        def head_row(y):
            x = M
            p.fillRect(QRectF(M, y, sum(cw), rh), HAUS)
            p.fillRect(QRectF(M, y + rh - 0.5 * dpm, sum(cw), 0.5 * dpm), BLAU)
            p.setPen(QColor("white"))
            p.setFont(f_head)
            for i, h in enumerate(headers):
                al = (Qt.AlignRight if i in right_cols else Qt.AlignLeft) | Qt.AlignVCenter
                p.drawText(QRectF(x + 1.5 * dpm, y, cw[i] - 3 * dpm, rh), al,
                           fmh.elidedText(str(h), Qt.ElideRight, cw[i] - 3 * dpm))
                x += cw[i]
            return y + rh

        band()
        footer()
        y = 30 * dpm
        if info:
            p.setFont(f_sub)
            p.setPen(QColor("#1C1C1E"))
            lw = max(QFontMetricsF(f_sub, pw).horizontalAdvance(str(a)) for a, _b in info) + 4 * dpm
            for a, b in info:
                p.setPen(QColor("#6E6E73"))
                p.drawText(QRectF(M, y, lw, 5.5 * dpm), Qt.AlignLeft | Qt.AlignVCenter, str(a))
                p.setPen(QColor("#1C1C1E"))
                p.drawText(QRectF(M + lw, y, W - 2 * M - lw, 5.5 * dpm), Qt.AlignLeft | Qt.AlignVCenter, str(b))
                y += 5.5 * dpm
            y += 3 * dpm
        y = head_row(y)
        line = QPen(QColor("#D1D1D6"))
        line.setWidthF(0.25 * dpm)
        allrows = list(rows)
        if total not in (None, ""):
            allrows.append(None)
        for n, r in enumerate(allrows):
            if y + rh > H - 14 * dpm:
                pw.newPage()
                page[0] += 1
                band()
                footer()
                y = head_row(30 * dpm)
            if r is None:
                p.fillRect(QRectF(M, y, sum(cw), rh), QColor("#E5E5EA"))
                p.setPen(QColor("#1C1C1E"))
                p.setFont(f_head)
                xs = M + sum(cw[:-1])
                p.drawText(QRectF(M, y, sum(cw[:-1]) - 1.5 * dpm, rh), Qt.AlignRight | Qt.AlignVCenter, "Summe")
                p.drawText(QRectF(xs + 1.5 * dpm, y, cw[-1] - 3 * dpm, rh), Qt.AlignRight | Qt.AlignVCenter, str(total))
                y += rh
                continue
            if n % 2:
                p.fillRect(QRectF(M, y, sum(cw), rh), QColor("#F2F2F7"))
            p.setPen(QColor("#1C1C1E"))
            p.setFont(f_cell)
            x = M
            for i in range(len(headers)):
                v = str(r[i]) if i < len(r) else ""
                al = (Qt.AlignRight if i in right_cols else Qt.AlignLeft) | Qt.AlignVCenter
                p.drawText(QRectF(x + 1.5 * dpm, y, cw[i] - 3 * dpm, rh), al,
                           fm.elidedText(v, Qt.ElideRight, cw[i] - 3 * dpm))
                x += cw[i]
            p.setPen(line)
            p.drawLine(QRectF(M, y + rh, sum(cw), 0).topLeft(), QRectF(M, y + rh, sum(cw), 0).topRight())
            y += rh
    finally:
        p.end()


def text_to_pdf(path, title, html):
    """QTextBrowser content (e.g. Physik / iProperties) as PDF"""
    pw = QPdfWriter(path)
    pw.setResolution(300)
    pw.setTitle(title)
    pw.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(15, 15, 15, 15),
                                 QPageLayout.Millimeter))
    doc = QTextDocument()
    doc.setHtml("<h2 style='color:#3C4860'>%s</h2>%s" % (escape(title), html))
    doc.print_(pw)


# ---------------------------------------------------------------------------
#  export dialogs
# ---------------------------------------------------------------------------
_last_dir = [""]


def _ask_path(parent, title, fmt, stem, folder=""):
    flt = {"xlsx": "Excel-Arbeitsmappe (*.xlsx)", "pdf": "PDF (*.pdf)", "csv": "CSV für Excel (*.csv)"}[fmt]
    stem = re.sub(r'[<>:"/\\|?*]+', "_", stem or "Tabelle").strip() or "Tabelle"
    start = os.path.join(folder or _last_dir[0] or os.path.expanduser("~"), stem + "." + fmt)
    p, _ = QFileDialog.getSaveFileName(parent, title, start, flt)
    if not p:
        return None
    if not p.lower().endswith("." + fmt):
        p += "." + fmt
    _last_dir[0] = os.path.dirname(p)
    return p


def export(parent, fmt, title, headers, rows, info=(), total=None, stem=None, folder="", open_after=True):
    """fmt 'xlsx' | 'pdf' | 'csv' - asks for the file name, writes, reports"""
    p = _ask_path(parent, "%s exportieren" % title, fmt, stem or title, folder)
    if not p:
        return None
    try:
        if fmt == "xlsx":
            write_xlsx(p, title, headers, rows, info, total)
        elif fmt == "pdf":
            sub = "  ·  ".join("%s %s" % (a, b) for a, b in info[:2]) if info else ""
            write_pdf(p, title, headers, rows, info, total, subtitle=sub)
        else:
            write_csv(p, headers, rows, total)
    except PermissionError:
        QMessageBox.warning(parent, "Export", "%s ist gesperrt - ist die Datei noch in Excel / im PDF-Viewer offen?" % p)
        return None
    except Exception as e:
        QMessageBox.critical(parent, "Export", "Export fehlgeschlagen:\n%s" % e)
        return None
    if open_after and parent is not None:
        try:
            win = parent.window()
            if hasattr(win, "statusBar"):
                win.statusBar().showMessage("Exportiert: %s" % p, 6000)
        except Exception:
            pass
    return p


# ---------------------------------------------------------------------------
#  any QTableWidget -> rows
# ---------------------------------------------------------------------------
def _cell_text(t, r, c):
    w = t.cellWidget(r, c)
    if w is not None:
        if isinstance(w, QLineEdit):
            return w.text()
        if isinstance(w, QComboBox):
            return w.currentText()
        if isinstance(w, QAbstractSpinBox):
            return w.text().strip()
        if hasattr(w, "isChecked"):
            return "ja" if w.isChecked() else "nein"
        if hasattr(w, "text"):
            return w.text()
    it = t.item(r, c)
    if it is None:
        return ""
    if it.flags() & Qt.ItemIsUserCheckable and not it.text():
        return "ja" if it.checkState() == Qt.Checked else "nein"
    return it.text()


def table_data(t):
    cols = [c for c in range(t.columnCount()) if not t.isColumnHidden(c)]
    order = sorted(cols, key=lambda c: t.horizontalHeader().visualIndex(c))
    headers = []
    for c in order:
        h = t.horizontalHeaderItem(c)
        headers.append(h.text().replace("\n", " ") if h is not None else str(c + 1))
    rows = [[_cell_text(t, r, c) for c in order] for r in range(t.rowCount()) if not t.isRowHidden(r)]
    return headers, rows


def table_title(t):
    """best guess: dock title, group box title or window title"""
    w = t.parentWidget()
    while w is not None:
        if hasattr(w, "windowTitle") and w.isWindow():
            return w.windowTitle() or "Tabelle"
        if w.metaObject().className() == "QDockWidget":
            return w.windowTitle()
        if w.metaObject().className() == "QGroupBox" and w.title():
            return w.title()
        w = w.parentWidget()
    return "Tabelle"


def export_table(t, fmt, title=None):
    headers, rows = table_data(t)
    title = title or getattr(t, "export_title", None) or table_title(t)
    info = getattr(t, "export_info", None)
    info = info() if callable(info) else (info or ())
    return export(t, fmt, title, headers, rows, info)


def add_export_actions(menu, t, title=None):
    menu.addAction("Tabelle als Excel exportieren ...", lambda: export_table(t, "xlsx", title))
    menu.addAction("Tabelle als PDF exportieren ...", lambda: export_table(t, "pdf", title))
    menu.addAction("Tabelle als CSV exportieren ...", lambda: export_table(t, "csv", title))
    menu.addAction("Tabelle kopieren (für Excel)", lambda: copy_table(t))


def copy_table(t):
    headers, rows = table_data(t)
    QApplication.clipboard().setText("\n".join("\t".join(r) for r in [headers] + rows))


class _GlobalExport(QObject):
    """Right click on ANY table / text view in the program: Excel / PDF export
    (only where the widget has no own context menu)."""

    def eventFilter(self, obj, ev):
        if ev.type() != QEvent.ContextMenu:
            return False
        try:
            par = obj.parentWidget() if isinstance(obj, QWidget) else None
        except RuntimeError:
            return False
        if isinstance(par, QTableWidget) and par.viewport() is obj:
            if par.contextMenuPolicy() != Qt.DefaultContextMenu or getattr(par, "no_export_menu", False):
                return False
            m = QMenu(par)
            extra = getattr(par, "extra_menu", None)
            if callable(extra):
                extra(m)
                m.addSeparator()
            add_export_actions(m, par)
            m.exec(ev.globalPos())
            return True
        if isinstance(par, QTextBrowser) and par.viewport() is obj and getattr(par, "export_title", None):
            m = par.createStandardContextMenu()
            m.addSeparator()
            m.addAction("Als PDF exportieren ...", lambda: _export_text(par))
            m.exec(ev.globalPos())
            return True
        return False


def _export_text(tb):
    p = _ask_path(tb, "%s als PDF" % tb.export_title, "pdf", tb.export_title)
    if p:
        try:
            text_to_pdf(p, tb.export_title, tb.toHtml())
        except Exception as e:
            QMessageBox.critical(tb, "Export", str(e))


_filter = []


def install_global(app):
    if not _filter:
        f = _GlobalExport(app)
        app.installEventFilter(f)
        _filter.append(f)


# ---------------------------------------------------------------------------
#  Stuecklisten-Editor
# ---------------------------------------------------------------------------
EDIT_FG = QColor("#ffb340")        # overridden value (like Inventor: shown differently)
EXTRA_FG = QColor("#6cb6ff")       # own row
HIDDEN_FG = QColor("#6e7686")


class BomEditor(QDialog):
    """auto_rows: rows from the model / assembly, model: stored edits (doc meta 'bom_edit')
    info: [(label, value)] for the export header"""

    def __init__(self, parent, auto_rows, model, kind="part", title="Stückliste", info=(), num=_num, folder=""):
        super().__init__(parent)
        self.setWindowTitle("Stückliste bearbeiten - %s" % title)
        self.auto, self.kind, self.title, self.info, self.num, self.folder = auto_rows, kind, title, list(info), num, folder
        self.m = normalize(model, kind)
        self.resize(1100, 620)
        v = QVBoxLayout(self)
        bar = QHBoxLayout()

        def tb(text, fn, tip):
            b = QToolButton()
            b.setText(text)
            b.setToolTip(tip)
            b.setToolButtonStyle(Qt.ToolButtonTextOnly)
            b.clicked.connect(fn)
            bar.addWidget(b)
            return b
        tb("+ Zeile", self.add_row, "Eigene Zeile einfügen (z. B. Normteil, Schrauben, Zukaufteil) - Einfg")
        tb("Zeile aus/ein", self.toggle_rows, "Modell-Zeile ausblenden bzw. wieder einblenden, eigene Zeile löschen - Entf")
        tb("▲", lambda: self.move_rows(-1), "Zeile nach oben (Strg+Pfeil hoch)")
        tb("▼", lambda: self.move_rows(1), "Zeile nach unten (Strg+Pfeil runter)")
        tb("Sortieren", self.sort_by_col, "Nach der aktuellen Spalte sortieren (nochmal = absteigend)")
        bar.addSpacing(12)
        tb("+ Spalte", self.add_col, "Eigene Spalte anlegen (z. B. Werkstoff, Norm, Lieferant, Bemerkung)")
        tb("Spalte umbenennen", self.rename_col, "Überschrift der aktuellen Spalte ändern (auch: Doppelklick auf die Überschrift)")
        tb("◀", lambda: self.move_col(-1), "Spalte nach links")
        tb("▶", lambda: self.move_col(1), "Spalte nach rechts")
        self.b_cols = QToolButton()
        self.b_cols.setText("Spalten ▾")
        self.b_cols.setToolTip("Spalten ein- und ausblenden, eigene Spalten löschen")
        self.b_cols.setPopupMode(QToolButton.InstantPopup)
        self.b_cols.setMenu(QMenu(self.b_cols))
        self.b_cols.menu().aboutToShow.connect(self._cols_menu)
        bar.addWidget(self.b_cols)
        bar.addSpacing(12)
        tb("Zurücksetzen", self.reset_cells, "Markierte Zellen auf den Wert aus dem Modell zurücksetzen")
        tb("Alles zurücksetzen", self.reset_all, "Alle Änderungen verwerfen - Stückliste wieder wie aus dem Modell")
        bar.addStretch(1)
        tb("Excel ...", lambda: self.export("xlsx"), "Als Excel-Arbeitsmappe (.xlsx) speichern")
        tb("PDF ...", lambda: self.export("pdf"), "Als PDF speichern (A4, quer bei vielen Spalten)")
        tb("CSV ...", lambda: self.export("csv"), "Als CSV (Semikolon, für Excel / ERP) speichern")
        v.addLayout(bar)
        opt = QHBoxLayout()
        self.cb_ren = QCheckBox("Positionen automatisch fortlaufend nummerieren")
        self.cb_ren.setChecked(bool(self.m.get("renumber", True)))
        self.cb_ren.toggled.connect(self._opt)
        self.cb_sum = QCheckBox("Summenzeile Masse beim Export")
        self.cb_sum.setChecked(bool(self.m.get("sum", True)))
        self.cb_sum.toggled.connect(self._opt)
        opt.addWidget(self.cb_ren)
        opt.addWidget(self.cb_sum)
        opt.addStretch(1)
        leg = QLabel("<span style='color:#ffb340'>■</span> geändert &nbsp; <span style='color:#6cb6ff'>■</span> eigene "
                     "Zeile &nbsp; <span style='color:#6e7686'>■</span> ausgeblendet &nbsp;&nbsp; Doppelklick = "
                     "Zelle bearbeiten, Rechtsklick = mehr")
        opt.addWidget(leg)
        v.addLayout(opt)
        self.t = QTableWidget()
        self.t.no_export_menu = True
        self.t.setSelectionBehavior(QAbstractItemView.SelectItems)
        self.t.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.t.verticalHeader().setVisible(False)
        self.t.setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed |
                               QAbstractItemView.AnyKeyPressed)
        self.t.itemChanged.connect(self._edited)
        self.t.horizontalHeader().sectionDoubleClicked.connect(lambda c: self.rename_col(c))
        self.t.setContextMenuPolicy(Qt.CustomContextMenu)
        self.t.customContextMenuRequested.connect(self._ctx)
        v.addWidget(self.t, 1)
        self.l_sum = QLabel()
        v.addWidget(self.l_sum)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText("Übernehmen")
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self._sort = (None, False)
        self.fill()

    # -- data -------------------------------------------------------------
    def cols(self):
        return [c for c in self.m["cols"] if not c.get("hide")]

    def rows(self):
        return merge(self.auto, self.m, self.kind, self.num, with_hidden=True)

    def result(self):
        return copy.deepcopy(self.m)

    def fill(self, keep=None):
        cols = self.cols()
        rows = self.rows()
        self._rows = rows
        self._cols = cols
        self.t.blockSignals(True)
        self.t.clear()
        self.t.setColumnCount(len(cols))
        self.t.setRowCount(len(rows))
        self.t.setHorizontalHeaderLabels([c["title"] for c in cols])
        for r, row in enumerate(rows):
            for c, col in enumerate(cols):
                k = col["key"]
                it = QTableWidgetItem(str(row.get(k, "")))
                tip = ""
                if row["_hidden"]:
                    it.setForeground(QBrush(HIDDEN_FG))
                    f = it.font()
                    f.setStrikeOut(True)
                    it.setFont(f)
                    tip = "ausgeblendet - erscheint nicht in Zeichnung und Export"
                elif not row["_auto"]:
                    it.setForeground(QBrush(EXTRA_FG))
                    tip = "eigene Zeile"
                elif k in row["_edited"] or (k == "mass" and "qty" in row["_edited"]):
                    it.setForeground(QBrush(EDIT_FG))
                    f = it.font()
                    f.setBold(True)
                    it.setFont(f)
                    tip = "geändert - Wert aus dem Modell: %s" % row["_avals"].get(k, "")
                if k == "pos" and self.m.get("renumber", True) and "pos" not in row["_edited"]:
                    tip = (tip + "\n" if tip else "") + "wird automatisch nummeriert"
                if tip:
                    it.setToolTip(tip)
                if k in NUM_KEYS:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                it.setData(Qt.UserRole, (row["_key"], k))
                self.t.setItem(r, c, it)
        self.t.resizeColumnsToContents()
        for c in range(len(cols)):
            self.t.setColumnWidth(c, min(max(self.t.columnWidth(c) + 16, 60), 360))
        self.t.horizontalHeader().setStretchLastSection(False)
        self.t.blockSignals(False)
        if keep:
            kr = [i for i, row in enumerate(rows) if row["_key"] in keep[0]]
            for i in kr:
                c = min(keep[1], len(cols) - 1) if cols else 0
                self.t.setCurrentCell(i, c, )
            if kr:
                self.t.clearSelection()
                for i in kr:
                    for c2 in range(len(cols)):
                        if c2 == min(keep[1], len(cols) - 1):
                            self.t.item(i, c2).setSelected(True)
        vis = [r for r in rows if not r["_hidden"]]
        tot = 0.0
        for r in vis:
            x = parse_number(r.get("mass"))
            tot += x or 0.0
        self.l_sum.setText("%d Positionen  ·  Masse gesamt %s kg%s" % (
            len(vis), self.num(tot, 2), ("  ·  %d ausgeblendet" % (len(rows) - len(vis))) if len(rows) != len(vis) else ""))

    def _sel_rows(self):
        rs = sorted({i.row() for i in self.t.selectedItems()} | ({self.t.currentRow()} if self.t.currentRow() >= 0 else set()))
        return [self._rows[r] for r in rs if 0 <= r < len(self._rows)]

    def _keep(self, keys):
        return (keys, max(0, self.t.currentColumn()))

    # -- edits ------------------------------------------------------------
    def _edited(self, it):
        key, ck = it.data(Qt.UserRole)
        val = it.text()
        row = next(r for r in self._rows if r["_key"] == key)
        if row["_auto"]:
            ed = self.m["cells"].setdefault(key, {})
            if val == row["_avals"].get(ck) and ck != "pos":
                ed.pop(ck, None)
            elif ck == "pos" and self.m.get("renumber", True) and val == row.get("pos"):
                pass
            else:
                ed[ck] = val
            if not ed:
                self.m["cells"].pop(key, None)
        else:
            for x in self.m["extra"]:
                if x["_key"] == key:
                    x[ck] = val
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, lambda: self.fill(self._keep([key])))

    def _order(self):
        return [r["_key"] for r in self.rows()]

    def add_row(self):
        n = 1
        keys = {x["_key"] for x in self.m["extra"]}
        while "X:%d" % n in keys:
            n += 1
        k = "X:%d" % n
        self.m["extra"].append({"_key": k, "qty": "1", "name": "Neue Position"})
        order = self._order()
        cur = self._sel_rows()
        if cur:
            i = order.index(cur[-1]["_key"]) + 1
            order.insert(i, k)
        else:
            order.append(k)
        self.m["order"] = list(dict.fromkeys(order))
        self.fill(self._keep([k]))
        r = next(i for i, row in enumerate(self._rows) if row["_key"] == k)
        c = next((i for i, col in enumerate(self._cols) if col["key"] == "name"), 0)
        self.t.setCurrentCell(r, c)
        self.t.editItem(self.t.item(r, c))

    def toggle_rows(self):
        sel = self._sel_rows()
        if not sel:
            return
        for row in sel:
            k = row["_key"]
            if not row["_auto"]:
                self.m["extra"] = [x for x in self.m["extra"] if x["_key"] != k]
                self.m["order"] = [o for o in self.m["order"] if o != k]
            elif k in self.m["hide"]:
                self.m["hide"].remove(k)
            else:
                self.m["hide"].append(k)
        self.fill(self._keep([r["_key"] for r in sel]))

    def move_rows(self, d):
        sel = self._sel_rows()
        if not sel:
            return
        order = self._order()
        keys = [r["_key"] for r in sel]
        idx = sorted(order.index(k) for k in keys)
        if (d < 0 and idx[0] == 0) or (d > 0 and idx[-1] == len(order) - 1):
            return
        for i in (idx if d < 0 else reversed(idx)):
            order[i], order[i + d] = order[i + d], order[i]
        self.m["order"] = order
        self.fill(self._keep(keys))

    def sort_by_col(self):
        c = self.t.currentColumn()
        if c < 0 or c >= len(self._cols):
            return
        ck = self._cols[c]["key"]
        desc = self._sort == (ck, False)
        self._sort = (ck, desc)
        rows = self.rows()

        def key(r):
            v = str(r.get(ck, ""))
            n = parse_number(v)
            return (0, n, "") if n is not None else (1, 0, v.lower())
        rows.sort(key=key, reverse=desc)
        self.m["order"] = [r["_key"] for r in rows]
        self.fill(self._keep([]))

    def add_col(self):
        t, ok = QInputDialog.getText(self, "Neue Spalte", "Überschrift der neuen Spalte:", text="Bemerkung")
        if not ok or not t.strip():
            return
        n = 1
        keys = {c["key"] for c in self.m["cols"]}
        while "c%d" % n in keys:
            n += 1
        col = {"key": "c%d" % n, "title": t.strip(), "hide": False, "own": True}
        cur = self.t.currentColumn()
        vis = self.cols()
        if 0 <= cur < len(vis):
            i = self.m["cols"].index(vis[cur]) + 1
            self.m["cols"].insert(i, col)
        else:
            self.m["cols"].append(col)
        self.fill()

    def rename_col(self, c=None):
        if c is None or c is False:
            c = self.t.currentColumn()
        if c < 0 or c >= len(self._cols):
            return
        col = self._cols[c]
        t, ok = QInputDialog.getText(self, "Spalte umbenennen", "Überschrift:", text=col["title"])
        if ok and t.strip():
            col["title"] = t.strip()
            self.fill()

    def move_col(self, d):
        c = self.t.currentColumn()
        vis = self.cols()
        if c < 0 or c >= len(vis) or not (0 <= c + d < len(vis)):
            return
        a, b = self.m["cols"].index(vis[c]), self.m["cols"].index(vis[c + d])
        self.m["cols"][a], self.m["cols"][b] = self.m["cols"][b], self.m["cols"][a]
        r = self.t.currentRow()
        self.fill()
        self.t.setCurrentCell(max(0, r), c + d)

    def _cols_menu(self):
        m = self.b_cols.menu()
        m.clear()
        for col in self.m["cols"]:
            a = m.addAction(col["title"])
            a.setCheckable(True)
            a.setChecked(not col.get("hide"))
            a.toggled.connect(lambda on, cc=col: self._show_col(cc, on))
        own = [c for c in self.m["cols"] if c.get("own")]
        if own:
            m.addSeparator()
            for col in own:
                m.addAction("Spalte \"%s\" löschen" % col["title"], lambda cc=col: self._del_col(cc))

    def _show_col(self, col, on):
        if not on and len(self.cols()) <= 1:
            return
        col["hide"] = not on
        self.fill()

    def _del_col(self, col):
        self.m["cols"] = [c for c in self.m["cols"] if c is not col]
        for ed in self.m["cells"].values():
            ed.pop(col["key"], None)
        for x in self.m["extra"]:
            x.pop(col["key"], None)
        self.fill()

    def reset_cells(self):
        keys = []
        for it in self.t.selectedItems():
            key, ck = it.data(Qt.UserRole)
            keys.append(key)
            ed = self.m["cells"].get(key)
            if ed:
                ed.pop(ck, None)
                if not ed:
                    self.m["cells"].pop(key, None)
        self.fill(self._keep(keys))

    def reset_all(self):
        if QMessageBox.question(self, "Stückliste", "Alle Änderungen an der Stückliste verwerfen?\n"
                                "(eigene Zeilen und Spalten, geänderte Werte, Reihenfolge)") != QMessageBox.Yes:
            return
        self.m = normalize(None, self.kind)
        self.cb_ren.setChecked(True)
        self.cb_sum.setChecked(True)
        self.fill()

    def _opt(self, _on=None):
        self.m["renumber"] = self.cb_ren.isChecked()
        self.m["sum"] = self.cb_sum.isChecked()
        self.fill()

    def _ctx(self, pos):
        m = QMenu(self)
        m.addAction("Zelle bearbeiten", lambda: self.t.editItem(self.t.currentItem()) if self.t.currentItem() else None)
        m.addAction("Zeile einfügen", self.add_row)
        m.addAction("Zeile ausblenden / einblenden / löschen", self.toggle_rows)
        m.addAction("Nach oben", lambda: self.move_rows(-1))
        m.addAction("Nach unten", lambda: self.move_rows(1))
        m.addSeparator()
        m.addAction("Wert für alle markierten Zellen ...", self.fill_selected)
        m.addAction("Auf Modellwert zurücksetzen", self.reset_cells)
        m.addSeparator()
        m.addAction("Spalte einfügen ...", self.add_col)
        m.addAction("Spalte umbenennen ...", self.rename_col)
        m.addSeparator()
        m.addAction("Kopieren (für Excel)", self.copy_sel)
        m.addAction("Einfügen aus Excel", self.paste)
        m.exec(self.t.viewport().mapToGlobal(pos))

    def fill_selected(self):
        its = self.t.selectedItems()
        if not its:
            return
        t, ok = QInputDialog.getText(self, "Wert setzen", "Wert für %d Zellen:" % len(its), text=its[0].text())
        if not ok:
            return
        self.t.blockSignals(True)
        for it in its:
            it.setText(t)
        self.t.blockSignals(False)
        for it in its:
            self._store(it)
        self.fill(self._keep([it.data(Qt.UserRole)[0] for it in its]))

    def _store(self, it):
        key, ck = it.data(Qt.UserRole)
        row = next(r for r in self._rows if r["_key"] == key)
        val = it.text()
        if row["_auto"]:
            ed = self.m["cells"].setdefault(key, {})
            if val == row["_avals"].get(ck) and ck != "pos":
                ed.pop(ck, None)
            else:
                ed[ck] = val
            if not ed:
                self.m["cells"].pop(key, None)
        else:
            for x in self.m["extra"]:
                if x["_key"] == key:
                    x[ck] = val

    def copy_sel(self):
        its = self.t.selectedItems()
        if not its:
            return
        rs = sorted({i.row() for i in its})
        cs = sorted({i.column() for i in its})
        txt = "\n".join("\t".join(self.t.item(r, c).text() if self.t.item(r, c) and self.t.item(r, c).isSelected() else ""
                                  for c in cs) for r in rs)
        QApplication.clipboard().setText(txt)

    def paste(self):
        txt = QApplication.clipboard().text()
        if not txt:
            return
        r0, c0 = max(0, self.t.currentRow()), max(0, self.t.currentColumn())
        lines = [ln.split("\t") for ln in txt.rstrip("\n").split("\n")]
        need = r0 + len(lines) - self.t.rowCount()
        for _ in range(max(0, need)):
            self.add_row()
        self.fill()
        self.t.blockSignals(True)
        changed = []
        for i, ln in enumerate(lines):
            for j, val in enumerate(ln):
                it = self.t.item(r0 + i, c0 + j)
                if it is not None:
                    it.setText(val.strip())
                    changed.append(it)
        self.t.blockSignals(False)
        for it in changed:
            self._store(it)
        self.fill()

    def keyPressEvent(self, ev):
        if self.t.state() != QAbstractItemView.EditingState:
            if ev.key() == Qt.Key_Insert:
                self.add_row()
                return
            if ev.key() == Qt.Key_Delete:
                self.toggle_rows()
                return
            if ev.modifiers() & Qt.ControlModifier and ev.key() in (Qt.Key_Up, Qt.Key_Down):
                self.move_rows(-1 if ev.key() == Qt.Key_Up else 1)
                return
            if ev.matches(ev.StandardKey.Copy) if hasattr(ev, "StandardKey") else False:
                self.copy_sel()
                return
            if ev.key() == Qt.Key_V and ev.modifiers() & Qt.ControlModifier:
                self.paste()
                return
            if ev.key() == Qt.Key_C and ev.modifiers() & Qt.ControlModifier:
                self.copy_sel()
                return
        if ev.key() in (Qt.Key_Return, Qt.Key_Enter):
            return                      # Enter edits, never closes the editor
        super().keyPressEvent(ev)

    def export(self, fmt):
        titles, _keys, data, total = table(self.auto, self.m, self.kind, self.num)
        export(self, fmt, self.title, titles, data, self.info, total if self.m.get("sum", True) else None,
               stem=self.title.replace(" ", "_"), folder=self.folder)


def export_bom(parent, fmt, auto_rows, model, kind, title, info=(), num=_num, folder=""):
    titles, _keys, data, total = table(auto_rows, model, kind, num)
    m = normalize(model, kind)
    return export(parent, fmt, title, titles, data, info, total if m.get("sum", True) else None,
                  stem=title.replace(" ", "_"), folder=folder)


def fill_widget(t, auto_rows, model, kind, num=_num):
    """show the edited parts list in a dock table (read only)"""
    titles, keys, data, _tot = table(auto_rows, model, kind, num)
    rows = merge(auto_rows, model, kind, num)
    t.setColumnCount(len(titles))
    t.setHorizontalHeaderLabels(titles)
    t.setRowCount(len(data))
    for r, (vals, row) in enumerate(zip(data, rows)):
        for c, (k, v) in enumerate(zip(keys, vals)):
            it = QTableWidgetItem(v)
            if k in NUM_KEYS:
                it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if not row["_auto"]:
                it.setForeground(QBrush(EXTRA_FG))
            elif k in row["_edited"]:
                it.setForeground(QBrush(EDIT_FG))
            t.setItem(r, c, it)
    t.resizeColumnsToContents()
