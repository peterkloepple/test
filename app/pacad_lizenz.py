# -*- coding: utf-8 -*-
# PA CAD - pacad_lizenz.py
# Version : 7.6.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : licence contract (EULA of T. Pfeiffer for all his software, version 1.1.0), copyright notice,
#           acceptance at the first start
import os
import json

HOLDER = "T. Pfeiffer"
YEAR = "2026"
COPYRIGHT = "Copyright (c) %s %s. Alle Rechte vorbehalten." % (YEAR, HOLDER)
COPYRIGHT_UI = "© %s %s · Alle Rechte vorbehalten" % (YEAR, HOLDER)
NOTICE = "Lizenzpflichtige Software · Nutzung nur mit Lizenz von %s" % HOLDER
TERMS_VERSION = "1.1.0"
TERMS_DATE = "04.12.2026"

TERMS = u"""LIZENZVERTRAG (EULA) - Fassung 1.1.0
Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.

NUTZUNG NUR MIT EINER VON T. PFEIFFER ERTEILTEN LIZENZ.
Unerlaubte Nutzung ist eine Urheberrechtsverletzung und strafbar (§§ 106, 108a UrhG).

PRÄAMBEL
Diese Software sowie sämtliche zugehörigen Bestandteile (Programmcode in Quell- und Objektform, Starter, Update-Dateien, Setup-Programme, Benutzerhandbücher, Grafiken, Vorlagen, Bibliotheken und Datenformate) sind urheberrechtlich geschützt. Alleiniger Urheber und Inhaber sämtlicher Rechte ist T. Pfeiffer. Dieser Lizenzvertrag gilt für alle Programme, die T. Pfeiffer als Urheber ausweisen.

§ 1 RECHTEINHABER
(1) Sämtliche Urheber-, Nutzungs- und Verwertungsrechte an der Software liegen ausschließlich bei T. Pfeiffer.
(2) Die Software wird nicht verkauft, sondern lizenziert. Dies gilt auch für Plugins, Skripte und Module (z.B. Q-SYS-Plugins, Lua-Skripte, SIMPL+-Module).
(3) Eigentum oder Rechte an der Software gehen durch Weitergabe, Download oder Installation nicht über.

§ 2 NUTZUNG NUR MIT LIZENZ
(1) Jede Nutzung der Software ist nur erlaubt, wenn T. Pfeiffer dem Nutzer vorher eine Lizenz ausdrücklich erteilt hat (schriftlich oder in Textform, z.B. Lizenzurkunde, Rechnung mit Lizenzangabe, E-Mail).
(2) Als Nutzung gilt insbesondere das Installieren, Kopieren, Starten, Laden in den Arbeitsspeicher und Ausführen der Software (§ 69c Nr. 1 UrhG).
(3) Wer keine Lizenz von T. Pfeiffer erhalten hat, hat keinerlei Recht zur Nutzung. Der bloße Besitz einer Kopie, ein Download oder eine Weitergabe durch Dritte begründet kein Nutzungsrecht.

§ 3 UMFANG EINER ERTEILTEN LIZENZ
(1) Eine Lizenz ist einfach (nicht ausschließlich), nicht übertragbar (vorbehaltlich Abs. 4) und nicht unterlizenzierbar, soweit in der Lizenz nichts anderes vereinbart ist.
(2) Anzahl der Arbeitsplätze, Dauer, Programm und Version ergeben sich aus der jeweiligen Lizenz. Fehlt eine Angabe, gilt die Lizenz für einen Arbeitsplatz, eine natürliche Person und die erworbene Version.
(3) Der berechtigte Nutzer darf eine Sicherungskopie anlegen, soweit sie für die künftige Benutzung erforderlich ist (§ 69d Abs. 2 UrhG). Weitere Kopien sind unzulässig.
(4) Eine gegen Einmalzahlung unbefristet erworbene Lizenz darf nur so weitergegeben werden, wie es das Gesetz zwingend erlaubt (§ 69c Nr. 3 Satz 2 UrhG): vollständig, unter Löschung aller eigenen Kopien und unter Weitergabe dieses Vertrags. T. Pfeiffer ist der neue Inhaber in Textform mitzuteilen.
(5) Eine Lizenz erlischt automatisch, wenn der Lizenznehmer gegen diesen Vertrag verstößt. Danach sind alle Kopien zu löschen.

§ 4 VERBOTE
Ohne ausdrückliche Zustimmung von T. Pfeiffer ist untersagt:
a) die Software zu kopieren, zu installieren oder auszuführen, ohne Lizenz;
b) die Software oder Teile davon weiterzugeben, zu verkaufen, zu vermieten, zu verleihen oder öffentlich zugänglich zu machen (z.B. Upload, Netzlaufwerk, Download-Link);
c) die Software zu bearbeiten, zu übersetzen, zu dekompilieren oder zurückzuentwickeln, soweit dies nicht nach § 69e UrhG zwingend erlaubt ist;
d) Urheber- und Copyright-Vermerke, Lizenzprüfungen oder Schutzmechanismen zu entfernen, zu verändern oder zu umgehen;
e) aus der Software abgeleitete Werke zu erstellen oder zu verbreiten;
f) Lizenzschlüssel weiterzugeben, zu veröffentlichen oder gemeinsam mit anderen zu nutzen;
g) die Software Dritten als Dienstleistung, über Netzwerk, Terminalserver oder Cloud zur Nutzung bereitzustellen, soweit die Lizenz dies nicht ausdrücklich erlaubt;
h) Teile der Software (Code, Bibliotheken, Symbole, Vorlagen, Datenformate) in eigene oder fremde Produkte zu übernehmen.

§ 5 RECHTSFOLGEN BEI NUTZUNG OHNE LIZENZ
(1) Wer die Software ohne Lizenz nutzt, verletzt das Urheberrecht von T. Pfeiffer.
(2) Zivilrechtlich kann T. Pfeiffer insbesondere Unterlassung, Beseitigung, Auskunft, Vernichtung der Kopien sowie Schadensersatz verlangen (§§ 97, 98, 101 UrhG). Der Schadensersatz kann nach der Höhe einer angemessenen Lizenzgebühr berechnet werden (§ 97 Abs. 2 UrhG). Die Kosten der Rechtsverfolgung, einschließlich Abmahnkosten, trägt der Verletzer (§ 97a UrhG).
(3) Strafrechtlich wird die unerlaubte Vervielfältigung und Verbreitung urheberrechtlich geschützter Werke nach § 106 UrhG mit Freiheitsstrafe bis zu drei Jahren oder mit Geldstrafe bestraft, bei gewerbsmäßigem Handeln nach § 108a UrhG mit Freiheitsstrafe bis zu fünf Jahren. Bereits der Versuch ist strafbar. Zur Vervielfältigung zählt auch das Installieren und das Laden in den Arbeitsspeicher. T. Pfeiffer behält sich vor, in jedem Fall Strafantrag zu stellen (§ 109 UrhG).
(4) Die Haftung trifft auch Unternehmen, deren Mitarbeiter oder Beauftragte die Software ohne Lizenz nutzen (§ 99 UrhG).
(5) Unwissenheit schützt nicht: Unterlassungs- und Beseitigungsansprüche bestehen auch ohne Verschulden. Auch wer eine Kopie von Dritten erhalten hat, erwirbt dadurch kein Nutzungsrecht.

§ 5A SCHUTZMASSNAHMEN UND URHEBERVERMERKE
(1) Die Software kann Lizenzschlüssel, Aktivierungen und andere technische Schutzmaßnahmen enthalten. Deren Umgehung, Deaktivierung oder Manipulation sowie das Verbreiten von Schlüsselgeneratoren, Cracks oder Patches ist untersagt (§§ 69f Abs. 2, 95a UrhG) und kann nach § 108b UrhG strafbar sein.
(2) Das Entfernen oder Verändern von Urheber-, Copyright- und Lizenzvermerken ist untersagt (§ 95c UrhG) und kann ebenfalls nach § 108b UrhG strafbar sein.
(3) Rechtswidrig hergestellte oder verbreitete Kopien sowie Mittel zur Umgehung kann T. Pfeiffer vernichten lassen (§§ 69f, 98 UrhG).

§ 5B AUSKUNFT, BESICHTIGUNG UND NACHLIZENZIERUNG
(1) Bei konkreten Anhaltspunkten für eine Nutzung über den lizenzierten Umfang hinaus ist der Lizenznehmer verpflichtet, T. Pfeiffer auf Verlangen innerhalb von 14 Tagen schriftlich mitzuteilen, auf wie vielen Geräten und von wie vielen Personen die Software genutzt wird.
(2) Gesetzliche Ansprüche auf Auskunft (§ 101 UrhG) sowie auf Vorlage und Besichtigung zur Beweissicherung (§ 101a UrhG) bleiben unberührt.
(3) Wird eine Übernutzung festgestellt, hat der Lizenznehmer für jede nicht lizenzierte Nutzung die zum Zeitpunkt der Feststellung gültige Lizenzgebühr nachzuzahlen. Weitergehende Ansprüche, insbesondere auf Schadensersatz, bleiben vorbehalten. Die Kosten der Feststellung trägt der Lizenznehmer, wenn die Übernutzung mehr als 5 % beträgt.

§ 5C VERTRAGSSTRAFE (NUR GEGENÜBER UNTERNEHMERN)
(1) Verletzt ein Lizenznehmer, der Unternehmer im Sinne von § 14 BGB ist, schuldhaft § 4 dieses Vertrags, zahlt er für jeden Fall der Zuwiderhandlung eine Vertragsstrafe, deren Höhe T. Pfeiffer nach billigem Ermessen bestimmt und die im Streitfall vom zuständigen Gericht überprüft werden kann (§ 315 BGB).
(2) Die Vertragsstrafe wird auf einen Schadensersatz angerechnet. Weitere Ansprüche bleiben unberührt.

§ 6 GEWÄHRLEISTUNG UND HAFTUNG
(1) Die Software wird in dem Zustand lizenziert, in dem sie sich bei Übergabe befindet. Für Schäden haftet T. Pfeiffer nur bei Vorsatz und grober Fahrlässigkeit sowie bei Verletzung von Leben, Körper und Gesundheit. Zwingende gesetzliche Haftung, insbesondere nach dem Produkthaftungsgesetz, bleibt unberührt.
(2) Der Nutzer ist für die Sicherung seiner Daten selbst verantwortlich.

§ 7 FREMDKOMPONENTEN
Die Software kann Bestandteile Dritter enthalten (z.B. Python, Qt/PySide6, Bibliotheken). Diese unterliegen ausschließlich ihren eigenen Lizenzen, die der Software beiliegen. Dieser Vertrag schränkt Rechte, die diese Lizenzen gewähren, nicht ein.

§ 8 SCHLUSSBESTIMMUNGEN
(1) Es gilt das Recht der Bundesrepublik Deutschland unter Ausschluss des UN-Kaufrechts.
(2) Ist der Nutzer Kaufmann, juristische Person des öffentlichen Rechts oder hat er keinen allgemeinen Gerichtsstand in Deutschland, ist Gerichtsstand der Wohnsitz von T. Pfeiffer.
(3) Sollte eine Bestimmung unwirksam sein, bleibt der übrige Vertrag wirksam. Änderungen bedürfen der Textform.

ANLAGE ZU § 7 - FREMDKOMPONENTEN IN PA SCHEMACAD
Mit PA SchemaCAD werden folgende Bestandteile Dritter ausgeliefert, an denen T. Pfeiffer keine ausschließlichen Rechte beansprucht: Python (PSF-Lizenz), Qt / PySide6 (LGPL v3), VTK (BSD), OpenCascade / OCP (LGPL v2.1), CadQuery (Apache 2.0), ezdxf (MIT), NumPy (BSD), matplotlib (PSF-ähnlich), olefile (BSD), zstandard (BSD), InventorLoader von Jens M. Plonka im Ordner ivl\\loader (GNU GPL v2) und GNU LibreDWG im Ordner dwg (GNU GPL v3, eigenständige Programme). Die Lizenztexte liegen in den jeweiligen Ordnern.
"""


def _file():
    return os.path.join(os.path.expanduser("~"), ".pa_cad", "lizenz.json")


def accepted():
    """True if this user has accepted the current terms on this computer"""
    try:
        with open(_file(), encoding="utf-8") as fh:
            return json.load(fh).get("fassung") == TERMS_VERSION
    except Exception:
        return False


def set_accepted():
    """remember the acceptance. Must never stop the start: only modules every starter carries (v7.3.4 - the
    starter EXE has no 'getpass', the program was locked after 'Annehmen')"""
    try:
        import time
        user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
        os.makedirs(os.path.dirname(_file()), exist_ok=True)
        with open(_file(), "w", encoding="utf-8") as fh:
            json.dump({"fassung": TERMS_VERSION, "angenommen": time.strftime("%d.%m.%Y %H:%M"), "benutzer": user}, fh, ensure_ascii=False)
    except Exception as e:
        try:
            print("Lizenz:", e)
        except Exception:
            pass


def write_text(folder):
    """LIZENZ.txt beside the program (always the current terms)"""
    try:
        p = os.path.join(folder, "LIZENZ.txt")
        with open(p, "w", encoding="utf-8-sig", newline="\r\n") as fh:
            fh.write(TERMS)
        return p
    except Exception:
        return None


def dialog(parent=None, ask=False):
    """show the terms. ask=True: first start - accept or leave. -> True if accepted (or only shown)"""
    from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QCheckBox
    d = QDialog(parent)
    d.setWindowTitle("PA SchemaCAD - Lizenzvertrag (EULA)")
    d.resize(760, 640)
    lay = QVBoxLayout(d)
    head = QLabel("<b style='font-size:15px'>PA SchemaCAD</b><br>%s<br><span style='color:#ff9f0a'>%s</span>" % (COPYRIGHT_UI, NOTICE))
    lay.addWidget(head)
    ed = QPlainTextEdit(TERMS)
    ed.setReadOnly(True)
    lay.addWidget(ed, 1)
    row = QHBoxLayout()
    if ask:
        cb = QCheckBox("Ich habe eine Lizenz von %s und erkenne den Lizenzvertrag an." % HOLDER)
        lay.addWidget(cb)
        ok = QPushButton("Annehmen und starten")
        ok.setEnabled(False)
        cb.toggled.connect(ok.setEnabled)
        no = QPushButton("Ablehnen und beenden")
        ok.clicked.connect(d.accept)
        no.clicked.connect(d.reject)
        row.addStretch(1)
        row.addWidget(no)
        row.addWidget(ok)
        d._cb, d._ok = cb, ok
    else:
        cl = QPushButton("Schließen")
        cl.clicked.connect(d.accept)
        row.addStretch(1)
        row.addWidget(cl)
    lay.addLayout(row)
    d._ed = ed
    if not ask:
        d.exec()
        return True
    if d.exec() == QDialog.Accepted:
        set_accepted()
        return True
    return False
